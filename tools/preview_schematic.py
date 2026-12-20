# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""Quick preview of a .qsch: symbol outlines, wires, net labels, refs, texts.

Usage: preview_schematic.py file.qsch out.png
"""
import re, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle, Ellipse
s = open(sys.argv[1], "rb").read().decode("latin-1")
fig, ax = plt.subplots(figsize=(36, 26)); ax.set_aspect("equal"); ax.axis("off")
P = lambda t: [tuple(map(int, p)) for p in re.findall(r"\((-?\d+),(-?\d+)\)", t)]
for comp in re.finditer(r"\xabcomponent \((-?\d+),(-?\d+)\) \d+ \d+\n(.*?)\n  \xbb", s, re.S):
    X, Y = int(comp.group(1)), int(comp.group(2)); body = comp.group(3)
    texts = re.findall(r'\xabtext \((-?\d+),(-?\d+)\)[^"]*"([^"]*)"', body)
    for kind, pts in re.findall(r"\xab(line|rect|zigzag|ellipse|arc3p|triangle) ([^\xbb]*)", body):
        p = P(pts)
        if kind == "line": ax.plot([X+p[0][0], X+p[1][0]], [Y+p[0][1], Y+p[1][1]], "b-", lw=0.8)
        elif kind in ("rect", "zigzag"):
            (x0, y0), (x1, y1) = p[:2]; ax.add_patch(Rectangle((X+min(x0,x1), Y+min(y0,y1)), abs(x1-x0), abs(y1-y0), fill=False, ec="b", lw=0.8))
        elif kind == "ellipse":
            (x0, y0), (x1, y1) = p[:2]; ax.add_patch(Ellipse((X+(x0+x1)/2, Y+(y0+y1)/2), abs(x1-x0), abs(y1-y0), fill=False, ec="b", lw=0.8))
        elif kind == "arc3p":
            import math; (sx, sy), (ex, ey), (cx, cy) = p[:3]; r = math.hypot(sx-cx, sy-cy)
            a1, a2 = math.degrees(math.atan2(sy-cy, sx-cx)), math.degrees(math.atan2(ey-cy, ex-cx))
            ax.add_patch(Arc((X+cx, Y+cy), 2*r, 2*r, theta1=a1, theta2=a2, ec="b", lw=0.8))
        elif kind == "triangle": ax.fill([X+q[0] for q in p[:3]], [Y+q[1] for q in p[:3]], "b")
    if body.count("pin (") == 2 and "type: R" in body: ax.plot([X, X], [Y-180, Y+180], "b-", lw=0.6)
    if body.count("pin (") >= 2 and "type: C" in body:
        ax.plot([X-80, X+80], [Y+40, Y+40], "b-", lw=1.4); ax.plot([X-80, X+80], [Y-40, Y-40], "b-", lw=1.4)
    if texts:
        ax.text(X + int(texts[0][0]), Y + int(texts[0][1]), texts[0][2], fontsize=6.5, color="k", weight="bold")
        if len(texts) > 1 and texts[1][2] not in ("AND TD=15n", "OR TD=1n", "D-FLOP TD=25n"):
            ax.text(X + int(texts[1][0]), Y + int(texts[1][1]), texts[1][2][:14], fontsize=5.5, color="0.3")
for x0, y0, x1, y1 in re.findall(r"\xabwire \((-?\d+),(-?\d+)\) \((-?\d+),(-?\d+)\)", s):
    ax.plot([int(x0), int(x1)], [int(y0), int(y1)], "g-", lw=0.8)
for x, y, n in re.findall(r'\xabnet \((-?\d+),(-?\d+)\) [^"]*"([^"]*)"', s):
    ax.plot(int(x), int(y), "s", ms=2, color="r"); ax.text(int(x) + 30, int(y) + 30, n, fontsize=5, color="r")
for x, y, c, t in re.findall(r'\n  \xabtext \((-?\d+),(-?\d+)\) [\d.]+ \d+ (\d) [^"]*"([^"]*)"', s):
    ax.text(int(x), int(y), t.replace("\\n", "\n")[:900], fontsize=7 if c == "1" else 5, color="purple" if c == "1" else "darkorange", va="top")
ax.autoscale(); plt.tight_layout(); plt.savefig(sys.argv[2], dpi=110)
