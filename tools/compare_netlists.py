"""Compare QUX's netlist of ok1dww-keyer-1978.qsch with the reference netlist.

Net names differ (QSPICE names routed nets N01, N02, ...), so nets are matched
by the pins they connect: every reference net must map to exactly one
schematic net and back. A missing wire splits a net, a stray contact merges
two -- both are reported. Values and directives are compared as text.

Usage: compare_netlists.py [schematic.cir] [reference.cir]
"""
import re
import sys
from common import REFERENCE, SCHEMATIC_NETLIST

NODES = {"R": 2, "C": 2, "L": 2, "D": 2, "V": 2, "I": 2, "S": 4, "Q": 3, "\xa5": 16}
UNUSED = "\xa5"


def parse(path):
    els, dirs = {}, set()
    for ln in open(path, "rb").read().decode("latin-1").splitlines():
        ln = ln.strip().replace("\xef\xbb\xbf", "")
        if not ln or ln.startswith("*"):
            continue
        if ln.startswith("."):
            dirs.add(re.sub(r"\s+", " ", ln.lower()))
            continue
        tok = ln.split()
        name = tok[0].upper()
        n = NODES[name[0]]
        nodes = tok[1:1 + n]
        rest = tok[1 + n:]
        if name[0] == "Q" and rest and rest[0] == "[0]":          # QUX: explicit substrate
            rest = rest[1:]
        if name[0] == "Q" and rest and rest[-1].lower() in ("npn", "pnp"):
            rest = rest[:-1]                                       # QUX: explicit polarity
        nodes = [UNUSED if re.fullmatch(UNUSED + r"\d*", x) else ("0" if x.upper() == "GND" else x.lower()) for x in nodes]
        els[name] = (nodes, " ".join(rest).lower())
    count = {}                                         # a net on a single pin is "unconnected"
    for nodes, _ in els.values():
        for x in nodes:
            count[x] = count.get(x, 0) + 1
    for name, (nodes, v) in els.items():
        els[name] = ([UNUSED if count[x] == 1 and x != "0" else x for x in nodes], v)
    return els, dirs


def main():
    sch_path = sys.argv[1] if len(sys.argv) > 1 else SCHEMATIC_NETLIST
    ref_path = sys.argv[2] if len(sys.argv) > 2 else REFERENCE
    ref, dref = parse(ref_path)
    sch, dsch = parse(sch_path)
    ok = True
    missing, extra = sorted(set(ref) - set(sch)), sorted(set(sch) - set(ref))
    for k in missing: print("only in reference:", k.encode("unicode_escape").decode()); ok = False
    for k in extra:   print("only in schematic:", k.encode("unicode_escape").decode()); ok = False
    r2s, s2r = {}, {}
    for name in sorted(set(ref) & set(sch)):
        (rn, rv), (sn, sv) = ref[name], sch[name]
        if rv != sv:
            print(f"value differs {name!r}: ref {rv!r} sch {sv!r}"); ok = False
        for i, (a, b) in enumerate(zip(rn, sn)):
            if a == UNUSED and b == UNUSED:
                continue
            if (a == UNUSED) != (b == UNUSED):
                print(f"pin {i} of {name!r}: ref {a!r} sch {b!r} (one side unconnected)"); ok = False
                continue
            r2s.setdefault(a, set()).add(b)
            s2r.setdefault(b, set()).add(a)
    for a, bs in sorted(r2s.items()):
        if len(bs) > 1:
            print(f"OPEN: reference net {a} is split over schematic nets {sorted(bs)}"); ok = False
    for b, as_ in sorted(s2r.items()):
        if len(as_) > 1:
            print(f"SHORT: schematic net {b} joins reference nets {sorted(as_)}"); ok = False
    if "0" in r2s and r2s["0"] != {"0"}:
        print("ground is not node 0 in the schematic"); ok = False
    if dref != dsch:
        print("directives only in reference:", sorted(dref - dsch))
        print("directives only in schematic:", sorted(dsch - dref)); ok = False
    print(f"{len(ref)} reference elements, {len(sch)} schematic elements, {len(r2s)} nets:",
          "MATCH" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
