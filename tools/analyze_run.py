# /// script
# requires-python = ">=3.11"
# dependencies = ["spicelib"]
# ///
"""Summarise a keyer simulation: clock, paddle presses, keyed elements, sidetone.

Usage: analyze_run.py [file.qraw]   (default: ok1dww-keyer-1978.qraw next to the schematic)

How the keyer shows up in the waveforms
---------------------------------------
7K1     clock pulses from the T3/T4 oscillator. One clock period = one Morse *unit*
        (dot length). The oscillator only runs while the keyer is sending.
pdash,  control voltages of the test-fixture switches that close the dash/dot paddle
pdot    contacts (5 V = paddle pressed). Defined by PWL sources in keyer_parts.py.
stop_H  Q-bar of H5B, the start/stop flip-flop: HIGH = keyer idle, clock stopped.
H7B     output gate: HIGH = key down. It drives T1 (keying output) and T5 (sidetone).
10K1    T1's open collector, pulled up to +5 V by a 1 kOhm test load: ~0 V = keyed.
9K1     sidetone output (T6/T2 multivibrator, only runs while H7B is high).

Two simulation artefacts are separated from the real elements:

* Power-up element. At t = 0 every flip-flop starts in whatever state the simulator
  picks, so the keyer may send one element before any paddle is touched. Anything
  that starts before the first paddle press is reported as "power-up" and left out
  of the element statistics.
* Glitches. When the keyer stops, several gates switch on the same clock edge and
  H7B can spike for a few nanoseconds (a race set by the gate delays, TD=, in the
  model). Pulses shorter than MIN_PULSE are listed as glitches, together with how
  long the T1 collector was pulled below 2.5 V around them. T1's storage time stretches
  a ~25 ns logic spike to a few hundred ns on the key line -- far too short to key a
  transmitter, whose keying input reacts in milliseconds.
"""
import sys

import numpy as np
from spicelib import RawRead

from common import SCHEMATIC

MIN_PULSE = 0.1e-3   # H7B pulses shorter than this (seconds) are treated as glitches
LOGIC_HIGH = 2.5     # threshold for reading a 0..5 V logic net as 1
KEY_LINE_LOW = 2.5   # T1 collector below this voltage = key line pulled low

# --- load the run --------------------------------------------------------------
raw = RawRead(sys.argv[1] if len(sys.argv) > 1 else str(SCHEMATIC.with_suffix(".qraw")))
names = {x.lower(): x for x in raw.get_trace_names()}    # QSPICE names are case-insensitive
t = np.abs(raw.get_trace(names["time"]).get_wave())       # abs(): some raws store -t flags


def v(net):
    """Voltage of a net as a numpy array, e.g. v("7k1")."""
    return raw.get_trace(names[f"v({net})"]).get_wave()


def intervals(wave, threshold, high=True):
    """(start, end) times where wave is above (high=True) or below the threshold."""
    on = wave > threshold if high else wave < threshold
    out, start = [], (t[0] if on[0] else None)
    for j in np.where(on[1:] != on[:-1])[0]:   # j = last sample before a transition
        if on[j + 1]:
            start = t[j + 1]
        elif start is not None:
            out.append((start, t[j + 1]))
            start = None
    if start is not None:                       # still on at the end of the run
        out.append((start, t[-1]))
    return out


def ms(x):
    return f"{x * 1e3:.1f}"


def spans(iv):
    return ", ".join(f"{ms(a)}-{ms(b)}" for a, b in iv) or "none"


# --- clock: rising edges of 7K1, median period = one Morse unit ----------------------
clock = [a for a, _ in intervals(v("7k1"), 2.0)]
print(f"clock: {len(clock)} pulses at", ", ".join(ms(x) for x in clock), "ms")
unit = None
if len(clock) > 2:
    # The longest spacing is a pause while the keyer was stopped, so the median is the
    # running period.
    d = np.diff(clock)
    unit = float(np.median(d))
    print(f"unit (clock period while running): {unit * 1e3:.2f} ms")

# --- paddles and the start/stop flip-flop -------------------------------------------
dash = intervals(v("pdash"), LOGIC_HIGH)
dot = intervals(v("pdot"), LOGIC_HIGH)
print("dash paddle pressed:", spans(dash), "ms")
print("dot paddle pressed :", spans(dot), "ms")
print("keyer running (stop_H low):", spans(intervals(v("stop_h"), LOGIC_HIGH, high=False)), "ms")
first_press = min([a for a, _ in dash + dot], default=t[-1])

# --- key-down pulses on H7B, sorted into power-up / glitch / real element ------------
collector = v("10k1")
pulses = intervals(v("h7b"), LOGIC_HIGH)
glitches = [(a, b) for a, b in pulses if b - a < MIN_PULSE]
elements = [(a, b) for a, b in pulses if b - a >= MIN_PULSE]
powerup = [(a, b) for a, b in elements if a < first_press]
elements = [(a, b) for a, b in elements if a >= first_press]

for a, b in powerup:
    print(f"power-up element (before the first paddle press): {ms(a)}-{ms(b)} ms, "
          f"len {ms(b - a)} ms -- initial flip-flop state, not keyer behaviour")

print("keyed elements (H7B high), T1 collector V(10K1) while keyed:")
for a, b in elements:
    inside = (t > a + 1e-3) & (t < b - 1e-3)        # skip the switching edges
    vce = collector[inside].mean() if inside.any() else float("nan")
    kind = ""
    if unit:
        units = (b - a) / unit
        # Dots last 1 unit, dashes 3 units; anything else is shown as "?".
        kind = "dot " if units < 2 else "dash" if units < 4.5 else "?   "
        kind += f" ({units:.1f} units)"
    print(f"  {a * 1e3:7.1f} - {b * 1e3:7.1f} ms  len {(b - a) * 1e3:6.1f} ms  {kind:16s} "
          f"V(10K1) = {vce:.2f} V")

if len(elements) > 1:
    gaps = [elements[i + 1][0] - elements[i][1] for i in range(len(elements) - 1)]
    text = ", ".join(ms(g) + (f" ({g / unit:.1f}u)" if unit else "") for g in gaps)
    print("gaps between elements:", text, "ms")
    print("  (1 unit between elements of a character; longer gaps = paddle released, or the")
    print("   automatic 3-unit character space when MEZERA=1)")

# --- glitches: did a nanosecond spike on H7B reach the output? ----------------------
if glitches:
    print(f"glitches on H7B (shorter than {MIN_PULSE * 1e3:.1f} ms, not real elements):")
    for a, b in glitches:
        near = (t > a - 50e-6) & (t < b + 50e-6)      # +-50 us around the spike
        low = t[near][collector[near] < KEY_LINE_LOW]  # samples with the key line low
        held = (low.max() - low.min()) if len(low) else 0.0
        lowest = collector[near].min() if near.any() else float("nan")
        print(f"  {a * 1e3:9.4f} ms  logic spike {(b - a) * 1e9:5.1f} ns  ->  key line below "
              f"{KEY_LINE_LOW} V for {held * 1e6:.2f} us (min {lowest:.2f} V)")

# --- sidetone: frequency and amplitude on 9K1 during the first real element ----------
if elements:
    a, b = elements[0]
    inside = (t > a + 2e-3) & (t < b)                # let the multivibrator start first
    w, tt = v("9k1")[inside], t[inside]
    w = w - w.mean()                                  # 9K1 is AC-coupled; centre it at 0
    rising = tt[1:][(w[:-1] < 0) & (w[1:] >= 0)]      # upward zero crossings
    if len(rising) > 2:
        print(f"sidetone: {1 / np.median(np.diff(rising)):.0f} Hz, "
              f"{w.max() - w.min():.2f} Vpp on 9K1")
