"""sky130_fd_sc_hs__xnor2_2 of sky130_faster B2.3: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M1 (p, gate B) 1.12 -> 1.255
    M4 (p, gate a_133_368#) 1.12 -> 1.255
    M5 (p, gate A) 1.12 -> 1.255
    M10 (p, gate A) 1.12 -> 1.255
    M11 (p, gate B) 1.12 -> 1.255
    M12 (p, gate a_133_368#) 1.12 -> 1.255

Against SkyWater: 16 transistors (stock 16), total W 15.45 um (stock 14.64 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    nfet_01v8_lvt  d=VGND   g=A      s=a_340_107# W=0.74   L=0.15
    M1    pfet_01v8      d=Y      g=B      s=a_638_368# W=1.255  L=0.15
    M2    nfet_01v8_lvt  d=a_151_74# g=B      s=a_133_368# W=0.74   L=0.15
    M3    nfet_01v8_lvt  d=a_340_107# g=B      s=VGND   W=0.74   L=0.15
    M4    pfet_01v8      d=Y      g=a_133_368# s=VPWR   W=1.255  L=0.15
    M5    pfet_01v8      d=a_638_368# g=A      s=VPWR   W=1.255  L=0.15
    M6    nfet_01v8_lvt  d=Y      g=a_133_368# s=a_340_107# W=0.74   L=0.15
    M7    pfet_01v8      d=VPWR   g=A      s=a_133_368# W=1      L=0.15
    M8    nfet_01v8_lvt  d=a_340_107# g=A      s=VGND   W=0.74   L=0.15
    M9    nfet_01v8_lvt  d=VGND   g=B      s=a_340_107# W=0.74   L=0.15
    M10   pfet_01v8      d=VPWR   g=A      s=a_638_368# W=1.255  L=0.15
    M11   pfet_01v8      d=a_638_368# g=B      s=Y      W=1.255  L=0.15
    M12   pfet_01v8      d=VPWR   g=a_133_368# s=Y      W=1.255  L=0.15
    M13   pfet_01v8      d=a_133_368# g=B      s=VPWR   W=1      L=0.15
    M14   nfet_01v8_lvt  d=VGND   g=A      s=a_151_74# W=0.74   L=0.15
    M15   nfet_01v8_lvt  d=a_340_107# g=a_133_368# s=Y      W=0.74   L=0.15

Generate it:  python python/xnor2_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

xnor2_2 tuned on the stock masks.

Stock limit: Y rising through the series PMOS at SS -40 C. Every PMOS that reaches the stock 2960 nm top goes to the full row. `wp_g`
sets the NAND-gated PMOS (M4 M12), `wn` the four parallel NMOS (M0 M8 M3 M9) and `wn_g` the NAND-gated NMOS (M6 M15); these shrink from the top and
lose the licons that no longer land on active. Widths in nm; None keeps the stretched stock value.
"""

from _retune import retune

GROUPS = dict(wp_g=('M4', 'M12'), wn=('M0', 'M8', 'M3', 'M9'), wn_g=('M6', 'M15'))


def build(name="sky130_fd_sc_hs__xnor2_2", *, stretch=3095, wp_g=None, wn=None, wn_g=None, top="", full=""):
    """`top` names the groups that shrink from the bottom instead (keeping their top edge and upper
    licons); `full` names groups of PMOS drawn from 1840 nm to the row top."""
    fets = {}
    for key, value in (("wp_g", wp_g), ("wn", wn), ("wn_g", wn_g)):
        if value:
            fets.update({instance: dict(w=value, keep_top=key in top.split("+")) for instance in GROUPS[key]})
    for key in filter(None, full.split("+")):
        fets.update({instance: dict(y=1840, w=1255) for instance in GROUPS[key]})
    return retune("xnor2_2", name=name, stretch_p=stretch, fets=fets, auto_drop=True)


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "xnor2_2", RELEASED)
