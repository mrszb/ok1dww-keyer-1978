# /// script
# requires-python = ">=3.11"
# dependencies = ["spicelib", "matplotlib"]
# ///
"""Show why the first clock step after idle depends on the logic family.

Usage: first_step_test.py            (writes docs/first_step.png and prints a table)

What it does
------------
While the keyer is idle, H5B's Q-bar (net stop_H) pre-charges the clock capacitor C12
through D1. When a paddle is pressed, C12 discharges until T3/T4 fire; after that T3
recharges C12 itself, so only the *first* step starts from the gate's output level.

This script makes four copies of the reference netlist that differ only in that
pre-charge path, simulates each (one dash pressed from idle at 150 ms), and measures:

  base        model as drawn: QSPICE gates swing rail-to-rail, like 74HCT
  ttl         gate output scaled to a TTL-like 3.4 V (VCVS, gain 0.68), then D1
  plus1diode  rail-to-rail gate + D1 + one extra 1N4148 in series
  plus2diode  rail-to-rail gate + D1 + two extra 1N4148 in series

The variant netlists and their .qraw files go to build/first_step/ (git-ignored).
The repository schematic itself is never changed: it keeps the article's single D1.
"""
import subprocess

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from spicelib import RawRead

from common import REFERENCE, ROOT, qspice_dir

BUILD = ROOT / "build" / "first_step"
PNG = ROOT / "docs" / "first_step.png"
D1 = b"D1 stop_H t3e 1N4148"          # the line every variant replaces
PRESS_MS = 150.05                     # dash paddle closes here (PWL in keyer_parts.py)
T0, T1 = 140, 232                     # plotted window, ms

VARIANTS = {   # name: (replacement for the D1 line, label, colour or None = table only)
    "base": (D1, "model as drawn (HCT-like, 1 diode)", "#257de0"),
    "ttl": (b"Ettl ttl 0 stop_H 0 0.68\r\nD1 ttl t3e 1N4148",
            "TTL output level, 1 diode", "#f47230"),
    "plus1diode": (b"D1 stop_H dx 1N4148\r\nD1B dx t3e 1N4148",
                   "HCT-like + 1 extra diode", None),
    "plus2diode": (b"D1 stop_H dx 1N4148\r\nD1B dx dy 1N4148\r\nD1C dy t3e 1N4148",
                   "HCT-like + 2 extra diodes", "#00b894"),
}


def simulate():
    """Write each variant netlist and run QSPICE on it; return {name: raw file path}."""
    BUILD.mkdir(parents=True, exist_ok=True)
    ref = REFERENCE.read_bytes()
    assert D1 in ref, "D1 line not found in the reference netlist"
    qspice = qspice_dir() / "QSPICE64.exe"
    raws = {}
    for name, (line, _, _) in VARIANTS.items():
        cir = BUILD / f"{name}.cir"
        cir.write_bytes(ref.replace(D1, line))
        subprocess.run([str(qspice), str(cir)], check=True, capture_output=True)
        raws[name] = cir.with_suffix(".qraw")
    return raws


def load(path):
    """Time (ms) and the four nets of interest, cut to the plotted window."""
    raw = RawRead(str(path))
    names = {x.lower(): x for x in raw.get_trace_names()}
    t = np.abs(raw.get_trace(names["time"]).get_wave()) * 1e3
    m = (t >= T0) & (t <= T1)
    get = lambda net: raw.get_trace(names[f"v({net})"]).get_wave()[m]
    return t[m], get("t3e"), get("7k1"), get("h7b")


def rising(t, w, th=2.5):
    """Times where w crosses th upwards (clock pulses)."""
    s = w > th
    return t[1:][~s[:-1] & s[1:]]


def high_spans(t, w, th=2.5, min_len=0.1):
    """(start, end) of stretches above th, ignoring glitches shorter than min_len ms."""
    s = w > th
    edges = np.r_[0, np.flatnonzero(np.diff(s.astype(int))) + 1, len(s)]
    return [(t[a], t[b - 1]) for a, b in zip(edges[:-1], edges[1:])
            if s[a] and t[b - 1] - t[a] >= min_len]


def main():
    raws = simulate()
    data = {name: load(path) for name, path in raws.items()}

    # --- table: pre-charge level, first step, running unit, dash length --------------
    print(f"{'variant':12s} {'C12 idle':>9s} {'first step':>11s} {'unit':>8s} {'dash':>16s}")
    for name, (t, c12, ck, key) in data.items():
        pulses = rising(t, ck)
        first = pulses[0] - PRESS_MS          # press -> first clock pulse
        unit = np.median(np.diff(pulses))     # running period
        s, e = high_spans(t, key)[0]
        print(f"{name:12s} {c12[0]:8.2f}V {first:8.1f} ms {unit:6.1f} ms "
              f"{e - s:6.1f} ms = {(e - s) / unit:.1f} u")

    # --- chart: the three coloured variants ------------------------------------------
    shown = [(n, lab, c) for n, (_, lab, c) in VARIANTS.items() if c]
    txt, txt2, grid = "#191919", "#666666", "#e6e6e6"
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": txt,
                         "xtick.color": txt2, "ytick.color": txt2})
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(11, 8.6), sharex=True,
                                     gridspec_kw={"height_ratios": [3, 1.2, 1.4], "hspace": 0.18})

    # panel 1: C12 voltage, with the idle region shaded and the two thresholds marked
    a1.axvspan(T0, PRESS_MS, color="#f2f2f2", lw=0)
    a1.text(145, 1.6, "idle\n\nstop_H high,\nD1 conducts,\nholds C12 up", color=txt2,
            ha="center", va="center", fontsize=9)
    a1.text(151.5, 4.75, "dash paddle pressed at 150.1 ms -> stop_H low, D1 turns off, "
            "C12 discharges freely", color=txt2, va="top", fontsize=9)
    a1.axhline(0.83, color="#999999", lw=1, ls=(0, (3, 3)))
    a1.text(T1 - 0.5, 0.74, "firing point 0.83 V: T3/T4 switch on, clock pulse, T3 recharges C12",
            color=txt2, ha="right", va="top", fontsize=9)
    a1.axhline(3.06, color="#999999", lw=1, ls=(0, (3, 3)))
    a1.text(209.5, 3.14, "T3's recharge level 3.06 V", color=txt2, ha="center", va="bottom",
            fontsize=9)
    for name, lab, c in shown:
        t, c12, _, _ = data[name]
        a1.plot(t, c12, color=c, lw=2, label=f"{lab}: idle pre-charge {c12[0]:.2f} V")
    a1.legend(loc="upper right", bbox_to_anchor=(1.0, 0.92), frameon=False, fontsize=9,
              labelcolor=txt, handlelength=1.6)
    a1.set_ylabel("C12 voltage (V)")
    a1.set_ylim(0, 4.9)
    a1.grid(axis="y", color=grid, lw=0.8)
    a1.set_axisbelow(True)
    a1.set_title("Why the first step after idle depends on the logic family "
                 "(dash from idle, SPEED = 1.7 k)", loc="left", color=txt, fontsize=12, pad=10)

    rows = [2, 1, 0]
    ticks = ["as drawn", "TTL level", "+2 diodes"]
    # panel 2: clock pulses, with the first step measured from the paddle press
    for y, (name, _, c) in zip(rows, shown):
        t, _, ck, _ = data[name]
        p = rising(t, ck)
        a2.vlines(p, y - 0.32, y + 0.32, color=c, lw=2.5)
        a2.annotate("", (p[0], y + 0.42), (PRESS_MS, y + 0.42),
                    arrowprops=dict(arrowstyle="<->", color=txt2, lw=0.9))
        a2.text((PRESS_MS + p[0]) / 2, y + 0.44, f"first step {p[0] - PRESS_MS:.1f} ms",
                ha="center", va="bottom", fontsize=8, color=txt)
    a2.set_yticks(rows, ticks)
    a2.set_ylim(-0.6, 2.95)
    a2.set_ylabel("clock\n7K1", rotation=0, ha="right", va="center")
    a2.text(T1 - 0.5, -0.5, "running unit 22.9 ms in every case", ha="right", fontsize=8,
            color=txt2)

    # panel 3: the keyed dash (H7B high)
    for y, (name, _, c) in zip(rows, shown):
        t, _, ck, key = data[name]
        unit = np.median(np.diff(rising(t, ck)))
        for s, e in high_spans(t, key):
            a3.broken_barh([(s, e - s)], (y - 0.3, 0.6), color=c)
            a3.text(e + 0.8, y, f"dash {e - s:.1f} ms = {(e - s) / unit:.1f} units",
                    va="center", fontsize=9, color=txt)
    a3.set_yticks(rows, ticks)
    a3.set_ylim(-0.6, 2.6)
    a3.set_ylabel("key down\nH7B", rotation=0, ha="right", va="center")
    a3.set_xlabel("time (ms)")
    a3.set_xlim(T0, T1)

    for ax in (a1, a2, a3):
        ax.axvline(PRESS_MS, color="#999999", lw=1, ls=(0, (3, 3)))
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.text(0.01, 0.005, "QSPICE, reference netlist; only C12's pre-charge path differs between "
             "the runs. Generated by tools/first_step_test.py.", fontsize=8, color=txt2)
    PNG.parent.mkdir(exist_ok=True)
    fig.savefig(PNG, dpi=130, bbox_inches="tight", facecolor="white")
    print(f"wrote {PNG.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
