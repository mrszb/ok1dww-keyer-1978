"""Draw ok1dww-keyer-1978.qsch from the parts list in keyer_parts.py.

Parts use QSPICE's own symbols (copied from its install and example files) and
sit near their position on the article's schematic (Obr. 2). Signal nets are
routed as real wires on QSPICE's 100-unit grid; only +5 V and ground use net
labels, as in the original drawing.

Routing rules keep the drawing electrically exact (QSPICE connects by geometry
only): a wire leaves a pin outward; it never enters a part, another net's pin,
or another net's bend, end or junction; it shares a grid cell with another net
only by crossing it straight through (QSPICE does not join crossing wires).
Every branch point is a wire end with a junction dot.
"""
import heapq
import re
import sys
from common import SCHEMATIC, qspice_dir
from keyer_parts import PARTS, PANEL, FIXTURES, DIRECTIVES, expand

QS = qspice_dir()
L, R = "\xab", "\xbb"                     # QSPICE item markers
GRID = 100
SCALE = 25                                # scan pixel -> QSPICE units
POWER = {"vcc": "+5V", "0": "GND"}        # nets drawn as labels
NAMED = ["1K1", "3K1", "4K1", "5K1", "6K1", "7K1", "8K1", "9K1", "10K1", "stop_H", "h7b",
         "pdash", "pdot"]                  # routed nets that also get a name label (connector pins etc.)


# ----------------------------------------------------------------- templates
def comp_block(path, type_tag):
    s = path.read_bytes().decode("latin-1")
    i = s.find(f"{L}type: {type_tag}{R}")
    j = s.rfind(f"{L}symbol", 0, i); j = s.rfind("\n", 0, j) + 1
    k = s.find(f"\n    {R}", i)
    return s[j:k + 6].split("\n")


def qsym_block(path):
    s = path.read_bytes().decode("latin-1").replace("\r\n", "\n")
    lines = s[s.find(L):].rstrip("\n").split("\n")
    return ["    " + ln for ln in lines]


EX = QS / "Examples"
T = {
    "R": comp_block(EX / "AudioAmp.qsch", "R"), "C": comp_block(EX / "AudioAmp.qsch", "C"),
    "D": comp_block(EX / "AudioAmp.qsch", "D"), "V": comp_block(EX / "AudioAmp.qsch", "V"),
    "QN": comp_block(EX / "AudioAmp.qsch", "QN"), "QP": comp_block(EX / "AudioAmp.qsch", "QP"),
    "S": comp_block(EX / "BodePlot.qsch", "S"),
    "NAND2": qsym_block(QS / "Behavioral" / "gates" / "AND2_Q.qsym"),
    "NAND3": qsym_block(QS / "Behavioral" / "gates" / "AND3_Q.qsym"),
    "INV": qsym_block(QS / "Behavioral" / "gates" / "INV.qsym"),
    "DFF": qsym_block(QS / "Behavioral" / "flops" / "D-flop.qsym"),
}
VALUE = {"NAND2": "AND TD=15n", "NAND3": "AND TD=15n", "INV": "OR TD=1n", "DFF": "D-FLOP TD=25n"}
COORD = re.compile(r"\((-?\d+),(-?\d+)\)")


def pins_of(block):
    return [(int(m.group(1)), int(m.group(2)), m.group(3))
            for m in re.finditer(r'pin \((-?\d+),(-?\d+)\) \([^)]*\)[^"]*"([^"]*)"', "\n".join(block))]


def body_of(block):
    pts = []
    for ln in block:
        if f"{L}text" in ln or f"{L}pin" in ln:
            continue
        pts += [(int(a), int(b)) for a, b in COORD.findall(ln)]
    pts += [(x, y) for x, y, _ in pins_of(block)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def net_map(kind, a, b):
    if kind == "R": return {"1": a[0], "2": a[1]}
    if kind in ("C", "V"): return {"+": a[0], "-": a[1]}
    if kind == "D": return {"A": a[0], "K": a[1]}
    if kind in ("QN", "QP"): return {"C": a[0], "B": a[1], "E": a[2]}
    if kind == "S": return {"1": a[0], "2": a[1], "+": a[2], "-": a[3]}
    m = {"Vdd": "vcc", "Vss": "0"}
    if kind in ("NAND2", "NAND3", "INV"):
        m["\xacQ"] = b
        m.update({f"b{i}": n for i, n in enumerate(a)})
    elif kind == "DFF":
        m.update(dict(zip(["D", "CLK", "PRE", "CLR"], a)))
        m["Q"], m["\xacQ"] = b
    return m


# ----------------------------------------------------------------- placement
# position of each part on the article's schematic (scan pixels, y down)
POS = {
    "R3": (150, 205), "C6": (195, 205), "R5": (150, 300), "R2": (150, 455), "C2": (215, 435), "R4": (150, 560),
    "H3A": (310, 172), "H3B": (310, 290), "H2A": (310, 410), "H2B": (310, 530),
    "H3C": (600, 160), "H3D": (600, 290), "H2C": (600, 410), "H2D": (600, 530),
    "R8": (735, 300), "C4": (790, 330), "R7": (735, 550), "C3": (790, 580),
    "H1A": (840, 190), "H1B": (840, 435), "UH1AR": (930, 285), "UH1BR": (930, 520),
    "H4C": (1075, 330), "H4D": (1200, 345), "H5B": (1250, 200), "UH5BS": (1170, 95), "UH5BR": (1330, 290),
    "H6A": (530, 735), "H6B": (790, 735), "H5A": (530, 885), "UH6AR": (630, 800), "UH6BR": (880, 800), "UH5AR": (630, 960),
    "H4A": (1075, 745), "H4B": (1075, 885), "H7A": (1220, 815), "H7B": (1390, 815), "R1": (1470, 890), "C13": (1420, 960),
    "R20": (190, 655), "R18": (265, 650), "R13": (340, 650), "T3": (245, 790), "T4": (325, 735), "C14": (150, 815), "R17": (195, 820),
    "R10": (230, 905), "C12": (340, 935), "R11": (420, 930), "D1": (455, 640),
    "R15": (1195, 500), "R12": (1260, 500), "R14": (1305, 500), "R21": (1350, 445), "R9": (1410, 500),
    "C15": (1235, 560), "C9": (1355, 585), "C5": (1475, 585), "T6": (1210, 625), "T2": (1370, 625), "T5": (1400, 765), "D3": (1475, 745), "R16": (1530, 790),
    "T1": (1500, 365), "R6": (1555, 305), "D2": (1555, 455), "R19": (1555, 525),
    "VCC": (1385, 175), "C16": (1450, 160), "C11": (1490, 160), "C10": (1530, 160), "C1": (1570, 160), "C7": (1450, 235), "C8": (1495, 235),
    # front panel (article's Obr. 5) and test bench, below the drawing
    "R22": (700, 1120), "VM56": (850, 1120), "SM56": (920, 1120), "VM54": (1020, 1120), "SM54": (1090, 1120),
    "VT": (1190, 1120), "ST": (1260, 1120),
    "VPDASH": (150, 1120), "SDASH": (250, 1120), "VPDOT": (400, 1120), "SDOT": (500, 1120), "RLOAD10": (1550, 1120), "RLOAD9": (1450, 1120),
}


def place(px, py):
    return round(px * SCALE, -2), round(-py * SCALE, -2)


# ------------------------------------------------------------------- the grid
class Grid:
    DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]          # E N W S ; orientation = d % 2 (0 = H, 1 = V)

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0 // GRID - 2, y0 // GRID - 2
        self.W, self.H = (x1 - x0) // GRID + 5, (y1 - y0) // GRID + 5
        n = self.W * self.H
        self.blocked = bytearray(n)
        self.cost = [0.0] * n
        self.pin = {}                                    # cell -> net
        self.node = {}                                   # cell -> net (wire end, bend, junction, label)
        self.use = [{}, {}]                              # orientation -> {cell: net}

    def cell(self, x, y):
        return (y // GRID - self.y0) * self.W + (x // GRID - self.x0)

    def xy(self, c):
        return ((c % self.W) + self.x0) * GRID, ((c // self.W) + self.y0) * GRID

    def step(self, c, d):
        dx, dy = self.DIRS[d]
        x, y = c % self.W + dx, c // self.W + dy
        if 0 <= x < self.W and 0 <= y < self.H:
            return y * self.W + x
        return None

    def other_use(self, c, net):
        return any(u.get(c, net) != net for u in self.use)

    def route(self, net, start, start_dir, tree, tree_pins):
        """A* from a pin (leaving in start_dir) to any cell of the net's tree."""
        tx = [self.xy(c) for c in tree]
        bx0, bx1 = min(p[0] for p in tx) // GRID, max(p[0] for p in tx) // GRID
        by0, by1 = min(p[1] for p in tx) // GRID, max(p[1] for p in tx) // GRID

        def h(c):
            x, y = self.xy(c); x //= GRID; y //= GRID
            return max(bx0 - x, 0, x - bx1) + max(by0 - y, 0, y - by1)

        first = self.step(start, start_dir)
        if first is None or not self.enter_ok(first, start_dir, net, tree, tree_pins):
            return None
        open_ = [(h(first) + 1, 1, first, start_dir)]
        came = {(first, start_dir): (start, start_dir)}
        best = {(first, start_dir): 1}
        while open_:
            f, g, c, d = heapq.heappop(open_)
            if best.get((c, d), 1e18) < g:
                continue
            if c in tree and self.arrive_ok(c, d, tree_pins):
                path = [(c, d)]
                while path[-1][0] != start:
                    path.append(came[path[-1]])
                return path[::-1]
            if c in tree_pins and c not in tree:           # never run through own pins
                continue
            for nd in range(4):
                if nd == (d + 2) % 4:
                    continue
                if nd != d and (self.other_use(c, net) or c in tree_pins):
                    continue                               # no bend on a crossing or a pin
                n = self.step(c, nd)
                if n is None or not self.enter_ok(n, nd, net, tree, tree_pins):
                    continue
                g2 = g + 1 + (4 if nd != d else 0) + self.cost[n] + (3 if self.other_use(n, net) else 0)
                if g2 < best.get((n, nd), 1e18):
                    best[(n, nd)] = g2
                    came[(n, nd)] = (c, d)
                    heapq.heappush(open_, (g2 + h(n), g2, n, nd))
        return None

    def enter_ok(self, n, d, net, tree, tree_pins):
        if self.blocked[n]:
            return False
        if self.pin.get(n, net) != net or self.node.get(n, net) != net:
            return False
        if self.use[d % 2].get(n, net) != net:            # no overlap with another net
            return False
        if n in tree_pins and n not in tree:
            return False
        return True

    def arrive_ok(self, c, d, tree_pins):
        if c in tree_pins:                                # reach a pin only head-on
            return d == tree_pins[c]
        return True

    def commit(self, net, path):
        cells = [c for c, _ in path]
        for (c0, _), (c1, d) in zip(path, path[1:]):
            self.use[d % 2][c0] = net
            self.use[d % 2][c1] = net
        for i, (c, d) in enumerate(path):
            if i in (0, len(path) - 1) or path[i + 1][1] != d:
                self.node[c] = net                        # ends and bends
        return cells


# ------------------------------------------------------------------ assemble
elements = expand(PARTS) + PANEL + FIXTURES
comps, pins = [], {}                                      # pins: net -> [(x, y, outward dir)]
for kind, ref, a, b in elements:
    X, Y = place(*POS[ref])
    block = list(T[kind])
    texts = [i for i, ln in enumerate(block) if f"{L}text (" in ln]
    val = VALUE.get(kind, b if isinstance(b, str) else "")
    block[texts[0]] = re.sub(r'"[^"]*"(?=' + R + ')', f'"{ref}"', block[texts[0]])
    block[texts[1]] = re.sub(r'"[^"]*"(?=' + R + ')', f'"{val}"', block[texts[1]])
    bx0, by0, bx1, by1 = body_of(block)
    nm = net_map(kind, a, b)
    plist = []
    for x, y, name in pins_of(block):
        if name not in nm:
            continue
        if x in (bx0, bx1) and abs(x) >= abs(y) or y not in (by0, by1):
            d = 0 if x == bx1 else 2
        else:
            d = 1 if y == by1 else 3
        plist.append((X + x, Y + y, d, nm[name]))
    comps.append((X, Y, block, (X + bx0, Y + by0, X + bx1, Y + by1), plist,
                  [(X + int(m[0]), Y + int(m[1]), m[2]) for m in re.findall(r'\xabtext \((-?\d+),(-?\d+)\)[^"]*"([^"]*)"', "\n".join(block))]))
    for x, y, d, net in plist:
        pins.setdefault(net, []).append((x, y, d))

allx = [v for c in comps for v in (c[3][0], c[3][2])]
ally = [v for c in comps for v in (c[3][1], c[3][3])]


def new_grid():
    G = Grid(min(allx) - 3000, min(ally) - 3000, max(allx) + 3000, max(ally) + 3000)
    for X, Y, block, (bx0, by0, bx1, by1), plist, texts in comps:
        for gx in range(bx0 + GRID, bx1, GRID):          # part interiors are solid
            for gy in range(by0 + GRID, by1, GRID):
                G.blocked[G.cell(gx, gy)] = 1
        for x, y, d, net in plist:
            G.pin[G.cell(x, y)] = net
        for tx, ty, s_ in texts:                          # keep wires off component text
            for k in range(max(1, len(s_))):
                for dy in (0, GRID):
                    c = G.cell(tx + k * 60 // GRID * GRID, ty + dy)
                    if 0 <= c < len(G.cost):
                        G.cost[c] += 2
    return G


def stub(G, net, x, y, d, label, wires, labels):
    """Short wire from a pin to a label, only over free cells."""
    for length in (2, 3, 4, 1, 5, 6):
        dx, dy = Grid.DIRS[d]
        cells = [G.cell(x + dx * k * GRID, y + dy * k * GRID) for k in range(length + 1)]
        if all(G.enter_ok(c, d, net, set(), {}) and not G.other_use(c, net) for c in cells[1:]):
            for c in cells:
                G.use[d % 2][c] = net
            G.node[cells[0]] = G.node[cells[-1]] = net
            G.pin[cells[-1]] = net                        # nothing may touch the label
            x1, y1 = x + dx * length * GRID, y + dy * length * GRID
            wires.append((x, y, x1, y1)); labels.append((x1, y1, label, d))
            return True
    return False


def route_all(order):
    G = new_grid()
    wires, labels, edges, failed = [], [], {}, []
    for net, label in POWER.items():                      # power: stub + label at every pin
        for x, y, d in pins.get(net, []):
            if not stub(G, net, x, y, d, label, wires, labels):
                sys.exit(f"no room for a {label} label at {x},{y}")
    for net in order:
        pl = pins[net]
        if len(pl) < 2:
            continue                                      # single pin: left unconnected
        tree_pins = {G.cell(x, y): (d + 2) % 4 for x, y, d in pl}
        first = pl[0]
        tree = {G.cell(first[0], first[1])}
        rest = sorted(pl[1:], key=lambda p: abs(p[0] - first[0]) + abs(p[1] - first[1]))
        snap = ({k: dict(v) for k, v in enumerate(G.use)}, dict(G.node))
        net_edges = set()
        for x, y, d in rest:
            path = G.route(net, G.cell(x, y), d, tree, tree_pins)
            if path is None:
                break
            tree |= set(G.commit(net, path))
            net_edges |= {(min(c0, c1), max(c0, c1)) for (c0, _), (c1, _) in zip(path, path[1:])}
        else:
            edges[net] = net_edges
            continue
        G.use = [snap[0][0], snap[0][1]]; G.node = snap[1]   # undo the partial route
        failed.append(net)
    return G, wires, labels, edges, failed


signal = sorted((n for n in pins if n not in POWER), key=lambda n: (len(pins[n]),
                max(p[0] for p in pins[n]) - min(p[0] for p in pins[n]) + max(p[1] for p in pins[n]) - min(p[1] for p in pins[n])))
order = list(signal)
for attempt in range(8):
    G, wires, labels, edges, fallback = route_all(order)
    print(f"  routing pass {attempt + 1}: {len(fallback)} net(s) unrouted {fallback}")
    if not fallback:
        break
    order = fallback + [n for n in order if n not in fallback]
for net in fallback:                                      # last resort: checked label stubs
    for x, y, d in pins[net]:
        if not stub(G, net, x, y, d, net, wires, labels):
            sys.exit(f"cannot place a label for net {net} at {x},{y}")
junctions = []

# edges -> straight segments split at every bend, branch and pin
for net, es in edges.items():
    adj = {}
    for a, b in es:
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    pinc = {G.cell(x, y) for x, y, _ in pins[net]}

    def is_node(c):
        nb = adj[c]
        if len(nb) != 2 or c in pinc:
            return True
        (ax, ay), (bx, by), (cx, cy) = G.xy(nb[0]), G.xy(nb[1]), G.xy(c)
        return not (ax == bx == cx or ay == by == cy)

    seen = set()
    for c in adj:
        if not is_node(c):
            continue
        if len(adj[c]) >= 3:
            junctions.append(G.xy(c))
        for n in adj[c]:
            if (c, n) in seen:
                continue
            prev, cur = c, n
            while not is_node(cur):
                nxt = [m for m in adj[cur] if m != prev][0]
                prev, cur = cur, nxt
            seen.add((c, n)); seen.add((cur, prev))
            (x0, y0), (x1, y1) = G.xy(c), G.xy(cur)
            wires.append((x0, y0, x1, y1))

# name labels on selected nets: at a bend or end of the net's own wire, not on a pin
for net in NAMED:
    if net not in edges:
        continue
    pinc = {G.cell(x, y) for x, y, _ in pins[net]}
    deg = {}
    for a, b in edges[net]:
        deg[a] = deg.get(a, 0) + 1; deg[b] = deg.get(b, 0) + 1
    spots = [c for c in deg if c not in pinc and G.node.get(c) == net]
    spots = spots or [c for c in deg if c not in pinc]
    x, y = G.xy(sorted(spots)[0])
    labels.append((x, y, net, 0))

# ------------------------------------------------------------------- write
out = ["\xff\xd8\xff\xdb" + L + "schematic"]
for X, Y, block, *_ in comps:
    out += [f"  {L}component ({X},{Y}) 0 0"] + block + [f"  {R}"]
for x0, y0, x1, y1 in wires:
    out.append(f'  {L}wire ({x0},{y0}) ({x1},{y1}) ""{R}')
for x, y in sorted(set(junctions)):
    out.append(f"  {L}junction ({x},{y}){R}")
for x, y, n, d in labels:
    out.append(f'  {L}net ({x},{y}) 1 {14 if d % 2 == 0 else 13} 0 "{n}"{R}')


def text(px, py, s, comment=True, size=1):
    x, y = place(px, py)
    s = s.replace("\n", "\\n")
    out.append(f'  {L}text ({x},{y}) {size} 7 {1 if comment else 0} 0x1000000 -1 -1 "{s}"{R}')


text(80, 40, "Electronic keyer (article name IMK 0) -- B. Kacirek OK1DWW, Moderni poloautomaticke klice (Modern electronic keyers), "
     "Amaterske radio A/2 1978, pp. 51-55 -- redrawn for QSPICE\n"
     "Values from the article's parts list; 7400/7410/7474 as QSPICE digital gates (TD = typical TTL delay); T1-T6 2N3904/2N3906; D1-D3 1N4148\n"
     "7474 S/R are active-low, QSPICE D-FLOP PRE/CLR active-high: the U..S / U..R inverters are part of each 7474\n"
     "Front panel (Obr. 5): R22 rychlost (speed) 8K1-7K1, M mezera (character space), T test.  nK1 = connector K1 pin n\n"
     ".param MEZERA=0: M 5-6 (4K1-5K1, no automatic space)   MEZERA=1: M 5-4 (4K1-1K1, automatic character space)   TEST=1: key held down", size=1.2)
for px, py, s in [
    (230, 130, "1. pamet carky (H3A, H3B) / 1st dash memory"), (230, 378, "1. pamet tecky (H2A, H2B) / 1st dot memory"),
    (545, 105, "blokovany vstup H3C, H2C / blocked inputs"), (545, 245, "stop prepis H3D, H2D / stop overwrite"),
    (790, 120, "2. pamet carky H1A / 2nd dash memory"), (790, 380, "2. pamet tecky H1B / 2nd dot memory"),
    (1030, 280, "obvody ukonceni (H5B, H4C, H4D) / end circuits"),
    (470, 680, "tvarovaci obvody (H6A, H6B, H5A, H7A) / shaping circuits"),
    (1030, 700, "odbaveni carky H4A / dash dispatch"), (1030, 960, "odbaveni tecky H4B / dot dispatch"),
    (1340, 870, "vystupni hradlo H7B / output gate"),
    (120, 600, "generator hod. impulsu T3, T4 / clock generator; hod. impulsy (clock) = 7K1"),
    (1160, 420, "klicovaci obvod / keying circuit: sidetone T6/T2 (R21), switched by T5 -> 9K1 monitor"),
    (1470, 330, "T1 open collector -> 10K1 vystup klice (key output)"),
    (1400, 120, "napajeni / supply: 2K1 = +5 V, 11K1 + 12K1 = ground"),
    (640, 1060, "PANEL (Obr. 5): R22 rychlost, M mezera (SM56/SM54), T test (ST); positions via .param"),
    (100, 1060, "TEST BENCH (not in the article): paddle contacts, output loads"),
]:
    text(px, py, s)
text(80, 1200, "\xef\xbb\xbf.param SPEED=1.7K TONE=5K MEZERA=0 TEST=0\n.tran 0 0.6 0 20u", comment=False)
text(80, 1250, "\xef\xbb\xbf.model PADDLE SW(Ron=1 Roff=1G Vt=2.5 Vh=0.2)\n.model PANEL SW(Ron=0.1 Roff=1G Vt=2.5 Vh=0.2)", comment=False)
for k, d in enumerate([d for d in DIRECTIVES if d.startswith(".model 2N")]):
    text(80, 1290 + 18 * k, "\xef\xbb\xbf" + d, comment=False, size=0.6)
out.append(R)
SCHEMATIC.write_bytes(("\n".join(out) + "\n").encode("latin-1"))
n_routed = len([n for n in signal if n not in fallback])
print(f"wrote {SCHEMATIC.name}: {len(comps)} parts, {n_routed}/{len(signal)} signal nets wired, "
      f"{len(wires)} wire segments, {len(set(junctions))} junctions, labels for power"
      + (f" and fallback nets {fallback}" if fallback else ""))
