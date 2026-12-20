# /// script
# requires-python = ">=3.11"
# dependencies = ["spicelib"]
# ///
"""Print every change of the keyer's logic signals between two times.

Usage: trace_logic.py START_MS END_MS [file.qraw]
(default: the reference run ok1dww-keyer-1978_ref.qraw -- internal nets are only named there)
"""
import sys
import numpy as np
from spicelib import RawRead
from common import REFERENCE
r = RawRead(sys.argv[3] if len(sys.argv) > 3 else str(REFERENCE.with_suffix(".qraw"))); n = {x.lower(): x for x in r.get_trace_names()}
t = np.abs(r.get_trace(n["time"]).get_wave())
t0, t1 = float(sys.argv[1]) * 1e-3, float(sys.argv[2]) * 1e-3
nets = ["7k1", "h5a_q", "h5a_qn", "h6a_q", "h6b_qn", "h1a_q", "h1a_qn", "h1b_q", "h1b_qn", "h2a", "h2c", "h3a", "h3b", "h4a", "h4b", "5k1", "h7a", "h7b", "stop_h", "r1b", "h1b_clr"]
W = {k: r.get_trace(n[f"v({k})"]).get_wave() > 2.5 for k in nets}
m = np.where((t >= t0) & (t <= t1))[0]
prev = None
for i in m:
    st = "".join("1" if W[k][i] else "0" for k in nets)
    if st != prev:
        print(f"{t[i]*1e3:10.5f} ms  " + " ".join(f"{k}={int(W[k][i])}" for k in nets))
        prev = st
