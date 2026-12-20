# /// script
# requires-python = ">=3.11"
# dependencies = ["spicelib"]
# ///
"""Print every change of the keyer's logic signals between two times.

Usage: trace_logic.py START_MS END_MS [file.qraw]
(default: the reference run ok1dww-keyer-1978_ref.qraw -- the internal nets only have
these names in the reference netlist; in the schematic run most of them are N##)

Example: trace_logic.py 150 230     # one dash, starting at the dash paddle press

The first line shows the state of every signal; after that only the signals that
change are printed, as name:0>1 or name:1>0. Read the output with the signal list
below. Polarities to keep in mind:
  * paddles and the 1st-memory latch inputs are active LOW (contact to ground),
  * the 2nd memories H1A/H1B are active LOW too: Q = 0 means "send this element",
  * H7B is active HIGH: 1 = key down.
"""
import sys

import numpy as np
from spicelib import RawRead

from common import REFERENCE

# (net, meaning) in signal-flow order: paddle -> 1st memory -> 2nd memory -> start/stop
# -> clock and element shaping -> output.
SIGNALS = [
    ("dash_in", "dash paddle contact after the RC filter (0 = pressed)"),
    ("dot_in", "dot paddle contact after the RC filter (0 = pressed)"),
    ("h3a", "dash 1st memory (R/S latch H3A/H3B): 1 = dash stored"),
    ("h2a", "dot 1st memory (R/S latch H2A/H2B): 1 = dot stored"),
    ("h3c", "dash blocked-input gate -> D of H1A (0 = load a dash at the next transfer)"),
    ("h2c", "dot blocked-input gate -> D of H1B (0 = load a dot at the next transfer)"),
    ("r1a", "dash stop-overwrite (clears H1A directly while the keyer is idle)"),
    ("r1b", "dot stop-overwrite (clears H1B directly while the keyer is idle)"),
    ("h1a_q", "dash 2nd memory H1A: 0 = dash being sent / queued"),
    ("h1b_q", "dot 2nd memory H1B: 0 = dot being sent / queued"),
    ("5k1", "H4C: 1 = some element is in a 2nd memory (starts the keyer)"),
    ("stop_h", "H5B Q-bar: 1 = keyer idle, clock stopped"),
    ("7k1", "clock pulse from T3/T4 (1 = pulse); one period = one unit"),
    ("h5a_qn", "H5A Q-bar: its 0>1 edge is the transfer pulse into the 2nd memories"),
    ("h6a_q", "H6A: dash unit counter, first stage"),
    ("h6b_qn", "H6B Q-bar: dash unit counter, second stage (ends the dash)"),
    ("h4a", "H4A: 0 while a dash is being keyed"),
    ("h4b", "H4B: 0 while a dot is being keyed"),
    ("h7b", "H7B output gate: 1 = KEY DOWN (drives T1 and the sidetone)"),
]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    raw = RawRead(sys.argv[3] if len(sys.argv) > 3 else str(REFERENCE.with_suffix(".qraw")))
    names = {x.lower(): x for x in raw.get_trace_names()}
    t = np.abs(raw.get_trace(names["time"]).get_wave())
    t0, t1 = float(sys.argv[1]) * 1e-3, float(sys.argv[2]) * 1e-3

    # Skip nets missing from this raw file (e.g. a schematic run with N## names).
    present = [(n, d) for n, d in SIGNALS if f"v({n})" in names]
    missing = [n for n, _ in SIGNALS if f"v({n})" not in names]
    if missing:
        print("not in this run (unnamed nets):", ", ".join(missing))

    # Read each analogue waveform as logic: above 2.5 V = 1.
    logic = {n: raw.get_trace(names[f"v({n})"]).get_wave() > 2.5 for n, _ in present}

    print("signals:")
    for n, d in present:
        print(f"  {n:7s} {d}")
    print()

    prev = None
    for i in np.where((t >= t0) & (t <= t1))[0]:
        state = {n: int(logic[n][i]) for n, _ in present}
        if prev is None:          # first sample in the window: full state
            print(f"{t[i] * 1e3:11.5f} ms  " + " ".join(f"{n}={s}" for n, s in state.items()))
        elif state != prev:       # afterwards: only what changed
            changes = [f"{n}:{prev[n]}>{s}" for n, s in state.items() if s != prev[n]]
            print(f"{t[i] * 1e3:11.5f} ms  " + "  ".join(changes))
        prev = state


if __name__ == "__main__":
    main()
