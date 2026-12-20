# /// script
# requires-python = ">=3.11"
# dependencies = ["spicelib"]
# ///
"""Summarise a keyer run: clock period, key-down intervals, sidetone.

Usage: analyze_run.py [file.qraw]   (default: ok1dww-keyer-1978.qraw next to the schematic)
"""
import sys
import numpy as np
from spicelib import RawRead

from common import SCHEMATIC
r = RawRead(sys.argv[1] if len(sys.argv) > 1 else str(SCHEMATIC.with_suffix(".qraw")))
n = {x.lower(): x for x in r.get_trace_names()}
t = np.abs(r.get_trace(n["time"]).get_wave())
v = lambda k: r.get_trace(n[f"v({k})"]).get_wave()

def edges(w, th, kind):
    s = w > th
    i = np.where(s[1:] != s[:-1])[0]
    return [(t[j + 1], "up" if s[j + 1] else "down") for j in i]

def intervals(w, th, on_high=True):
    s = (w > th) if on_high else (w < th)
    out, start = [], (t[0] if s[0] else None)
    for j in np.where(s[1:] != s[:-1])[0]:
        if s[j + 1]: start = t[j + 1]
        elif start is not None: out.append((start, t[j + 1])); start = None
    if start is not None: out.append((start, t[-1]))
    return out

ck = [e[0] for e in edges(v("7k1"), 2.0, None) if e[1] == "up"]
print(f"clock rising edges: {len(ck)}", ", ".join(f"{x*1e3:.1f}" for x in ck[:40]), "ms")
if len(ck) > 2:
    d = np.diff(ck); print(f"clock period: median {np.median(d)*1e3:.2f} ms (min {d.min()*1e3:.2f}, max {d.max()*1e3:.2f})")
for name, k in (("dash paddle", "pdash"), ("dot paddle", "pdot")):
    print(f"{name:12s}:", ", ".join(f"{a*1e3:.1f}-{b*1e3:.1f}" for a, b in intervals(v(k), 2.5)))
print("stop H low  :", ", ".join(f"{a*1e3:.1f}-{b*1e3:.1f}" for a, b in intervals(v("stop_h"), 2.5, on_high=False)))
key = intervals(v("h7b"), 2.5)
print("key down (H7B high) and T1 collector:")
for a, b in key:
    m = (t > a + 1e-3) & (t < b - 1e-3)
    print(f"  {a*1e3:7.1f} - {b*1e3:7.1f} ms  len {(b-a)*1e3:6.1f} ms   V(10K1) during = {v('10k1')[m].mean() if m.any() else float('nan'):.2f} V")
if len(key) > 1:
    gaps = [key[i+1][0] - key[i][1] for i in range(len(key) - 1)]
    print("gaps:", ", ".join(f"{g*1e3:.1f}" for g in gaps), "ms")
# sidetone frequency during first key-down
if key:
    a, b = key[0]
    m = (t > a + 2e-3) & (t < b)
    w = v("9k1")[m]; tt = t[m]
    z = tt[1:][(w[:-1] < 0) & (w[1:] >= 0)]
    if len(z) > 2: print(f"sidetone: {1/np.median(np.diff(z)):.0f} Hz, {w.max()-w.min():.2f} Vpp on 9K1")
