"""sky130_fd_sc_hs__xor2_1 of sky130_faster B2.3: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M0 (p, gate a_194_125#) 1.12 -> 1.255
    M1 (n, gate a_194_125#) 0.74 -> 0.42
    M2 (p, gate A) 1 -> 1.135
    M5 (p, gate A) 1.12 -> 1.255
    M6 (n, gate B) 0.74 -> 0.42
    M7 (p, gate B) 1.12 -> 1.255
    M8 (n, gate A) 0.74 -> 0.42
    M9 (p, gate B) 1 -> 1.135

Against SkyWater: 10 transistors (stock 10), total W 8.395 um (stock 8.68 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    pfet_01v8      d=a_355_368# g=a_194_125# s=X      W=1.255  L=0.15
    M1    nfet_01v8_lvt  d=X      g=a_194_125# s=VGND   W=0.42   L=0.15
    M2    pfet_01v8      d=VPWR   g=A      s=a_158_392# W=1.135  L=0.15
    M3    nfet_01v8_lvt  d=VGND   g=A      s=a_194_125# W=0.55   L=0.15
    M4    nfet_01v8_lvt  d=a_194_125# g=B      s=VGND   W=0.55   L=0.15
    M5    pfet_01v8      d=a_355_368# g=A      s=VPWR   W=1.255  L=0.15
    M6    nfet_01v8_lvt  d=a_455_87# g=B      s=X      W=0.42   L=0.15
    M7    pfet_01v8      d=VPWR   g=B      s=a_355_368# W=1.255  L=0.15
    M8    nfet_01v8_lvt  d=VGND   g=A      s=a_455_87# W=0.42   L=0.15
    M9    pfet_01v8      d=a_158_392# g=B      s=a_194_125# W=1.135  L=0.15

Generate it:  python python/xor2_1.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

xor2_1 tuned on the stock masks.

Stock limit: X rising through two series 1.12 um PMOS at SS -40 C. The three PMOS of the output
stage go to the full row (1.255 um). `wn` trims the three output-stage NMOS from the top (their
upper licon on X is dropped); it takes junction and Miller load off the slow rising X.
"""

from _retune import retune


def build(name="sky130_fd_sc_hs__xor2_1", *, wn=740, stretch=3095):
    fets, drop = {}, []
    if wn != 740:
        fets = {k: dict(w=wn) for k in ("M1", "M6", "M8")}
        drop = [(2805, 985)]
    return retune("xor2_1", name=name, stretch_p=stretch, fets=fets, drop_licons=drop)


RELEASED = {'wn': 420}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "xor2_1", RELEASED)
