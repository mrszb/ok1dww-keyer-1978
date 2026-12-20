"""Find overlapping parts and crowded labels in ok1dww-keyer-1978.qsch."""
import re, itertools
from common import SCHEMATIC
s = SCHEMATIC.read_bytes().decode("latin-1")
boxes = []
for c in re.finditer(r"\xabcomponent \((-?\d+),(-?\d+)\) \d+ \d+\n(.*?)\n  \xbb", s, re.S):
    X, Y = int(c.group(1)), int(c.group(2)); body = c.group(3)
    ref = re.findall(r'\xabtext \([^)]*\)[^"]*"([^"]*)"', body)[0]
    pts = [(int(a), int(b)) for a, b in re.findall(r"\((-?\d+),(-?\d+)\)", body)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    boxes.append((ref, X + min(xs) - 200, Y + min(ys) - 200, X + max(xs) + 200, Y + max(ys) + 200))  # + stub
ov = [(a[0], b[0]) for a, b in itertools.combinations(boxes, 2)
      if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]]
print(f"{len(boxes)} parts, {len(ov)} overlapping pairs (outline + pin stubs):")
for a, b in ov: print("  ", a, "<->", b)
labels = [(int(x), int(y), n) for x, y, n in re.findall(r'\xabnet \((-?\d+),(-?\d+)\) [^"]*"([^"]*)"', s)]
close = [(a, b) for a, b in itertools.combinations(labels, 2) if a[2] != b[2] and abs(a[0]-b[0]) < 300 and abs(a[1]-b[1]) < 150]
print(f"{len(labels)} labels, {len(close)} pairs of different nets closer than 300x150:")
for a, b in close[:40]: print("  ", a, b)
