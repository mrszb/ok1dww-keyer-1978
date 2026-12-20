"""Parts list and reference netlist of the OK1DWW electronic keyer (1978) (QSPICE syntax).

Source: B. Kacirek OK1DWW, Moderni poloautomaticke klice, Amaterske radio A/2 1978.

The single source of truth for the circuit: build_schematic.py draws the schematic
from the same PARTS list, and the QUX netlist of that schematic is compared
against this one.
"""
# 7474: QSPICE D-FLOP has active-HIGH PRE/CLR; the 7474's are active-LOW.
# Driven S/R inputs therefore get an inverter (Ux) in front, unused ones -> 0.

PARTS = [
    # --- supply (2K1 = +5 V, 11K1/12K1 = ground)
    ("V", "VCC", ["vcc", "0"], "5"),
    ("C", "C1", ["vcc", "0"], "50u"), ("C", "C10", ["vcc", "0"], "50u"),
    ("C", "C11", ["vcc", "0"], "50u"), ("C", "C16", ["vcc", "0"], "50u"),
    ("C", "C7", ["vcc", "0"], "22n"), ("C", "C8", ["vcc", "0"], "22n"),
    # --- paddle inputs: 6K1 = dash contact, 3K1 = dot contact (to ground)
    ("R", "R5", ["vcc", "6K1"], "3.9K"), ("R", "R3", ["6K1", "dash_in"], "100"), ("C", "C6", ["dash_in", "0"], "3.3n"),
    ("R", "R4", ["vcc", "3K1"], "3.9K"), ("R", "R2", ["3K1", "dot_in"], "100"), ("C", "C2", ["dot_in", "0"], "3.3n"),
    # --- 1st memories (RS latches) and blocked inputs / stop-overwrite gates
    ("NAND2", "H3A", ["dash_in", "h3b"], "h3a"),
    ("NAND2", "H3B", ["h3a", "h1a_q"], "h3b"),
    ("NAND2", "H2A", ["dot_in", "h2b"], "h2a"),
    ("NAND2", "H2B", ["h2a", "h1b_q"], "h2b"),
    ("NAND2", "H3C", ["h3a", "h2b"], "h3c"),
    ("NAND2", "H2C", ["h3b", "h2a"], "h2c"),
    ("NAND2", "H3D", ["h3a", "stop_H"], "h3d"),
    ("NAND2", "H2D", ["h2a", "stop_H"], "h2d"),
    ("R", "R8", ["h3d", "r1a"], "10"), ("C", "C4", ["r1a", "0"], "68p"),
    ("R", "R7", ["h2d", "r1b"], "150"), ("C", "C3", ["r1b", "0"], "2.2n"),
    # --- 2nd memories: DFF (D, CLK, Sbar, Rbar) -> (Q, Qbar)
    ("DFF", "H1A", ["h3c", "h5a_qn", "vcc", "r1a"], ["h1a_q", "h1a_qn"]),
    ("DFF", "H1B", ["h2c", "h5a_qn", "vcc", "r1b"], ["h1b_q", "h1b_qn"]),
    # --- end circuits
    ("NAND2", "H4C", ["h1a_q", "h1b_q"], "5K1"),          # H4C output = connector 5K1
    ("NAND2", "H4D", ["5K1", "5K1"], "h4d"),
    ("DFF", "H5B", ["5K1", "h6a_q", "h4d", "4K1"], ["h5b_q", "stop_H"]),
    # --- shaping circuits (unit counter)
    ("DFF", "H5A", ["h7a", "7K1", "vcc", "h5b_q"], ["h5a_q", "h5a_qn"]),
    ("DFF", "H6A", ["h6a_qn", "7K1", "vcc", "h5a_q"], ["h6a_q", "h6a_qn"]),
    ("DFF", "H6B", ["h6b_qn", "h6a_qn", "vcc", "h5a_q"], ["h6b_q", "h6b_qn"]),
    ("NAND2", "H4A", ["h1a_qn", "h6b_qn"], "h4a"),
    ("NAND2", "H4B", ["h1b_qn", "h5a_qn"], "h4b"),
    ("NAND3", "H7A", ["h4a", "5K1", "h4b"], "h7a"),
    ("NAND3", "H7B", ["h4a", "1K1", "h4b"], "h7b"),
    ("R", "R1", ["vcc", "1K1"], "3.3K"), ("C", "C13", ["1K1", "0"], "10n"),
    # --- clock oscillator (T3/T4 complementary pair), clock line = 7K1
    ("R", "R20", ["vcc", "t3b"], "47K"), ("R", "R17", ["t3b", "7K1"], "18K"), ("C", "C14", ["t3b", "7K1"], "6.8n"),
    ("QN", "T3", ["t3c", "t3b", "t3e"], "2N3904"),
    ("R", "R18", ["vcc", "t3c"], "27K"),
    ("QP", "T4", ["7K1", "t3c", "t4e"], "2N3906"),
    ("R", "R13", ["vcc", "t4e"], "22"),
    ("R", "R11", ["7K1", "0"], "82"),
    ("C", "C12", ["t3e", "0"], "3.3u"),
    ("R", "R10", ["8K1", "t3e"], "3.3K"),
    ("D", "D1", ["stop_H", "t3e"], "1N4148"),
    # --- keying output: T1 open collector on 10K1
    ("R", "R19", ["h7b", "d2a"], "6.8K"), ("D", "D2", ["d2a", "t1b"], "1N4148"),
    ("R", "R6", ["t1b", "0"], "100K"),
    ("QN", "T1", ["10K1", "t1b", "0"], "2N3904"),
    # --- sidetone multivibrator T6/T2, switched by T5, out on 9K1
    ("R", "R16", ["h7b", "d3a"], "6.8K"), ("D", "D3", ["d3a", "t5b"], "1N4148"),
    ("QN", "T5", ["osc_e", "t5b", "0"], "2N3904"),
    ("R", "R15", ["vcc", "t6c"], "1K"), ("R", "R9", ["vcc", "t2c"], "1K"),
    ("R", "R21", ["vcc", "r21"], "{TONE}"),                # tone pot (rheostat)
    ("R", "R12", ["r21", "t6b"], "18K"), ("R", "R14", ["r21", "t2b"], "18K"),
    ("C", "C15", ["t6c", "t2b"], "33n"), ("C", "C9", ["t2c", "t6b"], "33n"),
    ("QN", "T6", ["t6c", "t6b", "osc_e"], "2N3904"),
    ("QN", "T2", ["t2c", "t2b", "osc_e"], "2N3904"),
    ("C", "C5", ["t2c", "9K1"], "0.22u"),
]

# Front panel, from the article's external wiring diagram (konektor klice K1)
PANEL = [
    ("R", "R22", ["8K1", "7K1"], "{SPEED}"),             # "rychlost": speed rheostat 8K1-7K1
    # M "mezera" (space), SPDT, common 5 = 4K1: 5-6 -> 5K1 (H4C out), 5-4 -> 1K1
    ("S", "SM56", ["4K1", "5K1", "m56", "0"], "PANEL"),
    ("S", "SM54", ["4K1", "1K1", "m54", "0"], "PANEL"),
    ("V", "VM56", ["m56", "0"], "{5*(1-MEZERA)}"),
    ("V", "VM54", ["m54", "0"], "{5*MEZERA}"),
    # T "test": 2-3 grounds 1K1 -> continuous key-down; 2-1 open
    ("S", "ST", ["1K1", "0", "tst", "0"], "PANEL"),
    ("V", "VT", ["tst", "0"], "{5*TEST}"),
]

# Test fixtures (not on the original drawing)
FIXTURES = [
    ("R", "RLOAD10", ["vcc", "10K1"], "1K"),     # key line pull-up, to see T1 switch
    ("R", "RLOAD9", ["9K1", "0"], "1K"),         # sidetone load
    ("S", "SDASH", ["6K1", "0", "pdash", "0"], "PADDLE"),
    ("S", "SDOT", ["3K1", "0", "pdot", "0"], "PADDLE"),
    ("V", "VPDASH", ["pdash", "0"], "PWL(0 0 150m 0 150.1m 5 170m 5 170.1m 0 400m 0 400.1m 5 420m 5 420.1m 0)"),
    ("V", "VPDOT", ["pdot", "0"], "PWL(0 0 250m 0 250.1m 5 360m 5 360.1m 0 410m 0 410.1m 5 430m 5 430.1m 0)"),
]

DIRECTIVES = [
    ".param SPEED=1.7K TONE=5K MEZERA=0 TEST=0",
    ".model PANEL SW(Ron=0.1 Roff=1G Vt=2.5 Vh=0.2)",
    ".model PADDLE SW(Ron=1 Roff=1G Vt=2.5 Vh=0.2)",
    ".model 2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)",
    ".model 2N3906 PNP(Is=1.41f Xti=3 Eg=1.11 Vaf=18.7 Bf=180.7 Ne=1.5 Ise=0 Ikf=80m Xtb=1.5 Br=4.977 Nc=2 Isc=0 Ikr=0 Rc=2.5 Cjc=9.728p Mjc=.5776 Vjc=.75 Fc=.5 Cje=8.063p Mje=.3677 Vje=.75 Tr=33.42n Tf=179.3p Itf=.4 Vtf=4 Xtf=6 Rb=10)",
    ".lib \"C:\\Program Files\\QSPICE\\Diode.txt\"",
    ".tran 0 0.6 0 20u",
]

def inverter_nets(ref, which, src):
    """7474 active-low input -> QSPICE active-high input via an inverter."""
    return f"{ref.lower()}_{which}"

def expand(parts):
    """Turn PARTS into concrete elements, adding the 7474 S/R inverters."""
    out = []
    for kind, ref, a, b in parts:
        if kind == "DFF":
            d, clk, sbar, rbar = a
            pre = "0" if sbar == "vcc" else f"{ref.lower()}_pre"
            clr = "0" if rbar == "vcc" else f"{ref.lower()}_clr"
            if pre != "0":
                out.append(("INV", f"U{ref}S", [sbar], pre))
            if clr != "0":
                out.append(("INV", f"U{ref}R", [rbar], clr))
            out.append(("DFF", ref, [d, clk, pre, clr], b))
        else:
            out.append((kind, ref, a, b))
    return out

def netlist(with_fixtures=True):
    L = ["* OK1DWW electronic keyer (1978) -- reference netlist (tools/keyer_parts.py)"]
    for kind, ref, a, b in expand(PARTS) + PANEL + (FIXTURES if with_fixtures else []):
        if kind in ("R", "C", "D", "V"):
            L.append(f"{ref} {a[0]} {a[1]} {b}")
        elif kind in ("QN", "QP"):
            name = ref if ref.upper().startswith("Q") else f"Q\xb4{ref}"   # T1 -> Q´T1, as QSPICE writes it
            L.append(f"{name} {a[0]} {a[1]} {a[2]} {b}")
        elif kind == "S":
            L.append(f"{ref} {' '.join(a)} {b}")
        elif kind in ("NAND2", "NAND3"):
            ins = a + ["\xa5"] * (12 - len(a))
            L.append(f"\xa5\xb4{ref} vcc 0 \xa5 {b} {' '.join(ins)} AND TD=15n")
        elif kind == "INV":
            ins = a + ["\xa5"] * 11
            L.append(f"\xa5\xb4{ref} vcc 0 \xa5 {b} {' '.join(ins)} OR TD=1n")
        elif kind == "DFF":
            q, qn = b
            L.append(f"\xa5\xb4{ref} vcc 0 {q} {qn} {' '.join(a)} " + " ".join(["\xa5"] * 8) + " D-FLOP TD=25n")
    return L + DIRECTIVES + [".end"]

if __name__ == "__main__":
    from common import REFERENCE
    REFERENCE.write_bytes("\r\n".join(netlist()).encode("latin-1") + b"\r\n")
    print(len(expand(PARTS)) + len(PANEL), "circuit + panel elements written to", REFERENCE.name)
