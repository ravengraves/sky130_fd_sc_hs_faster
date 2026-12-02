"""sky130_fd_sc_hs__nand2_12 of sky130_faster B2.5: a new hand-drawn cell (no SkyWater counterpart).

B2.5 cleanup (`RELEASED`; with `B24` on top the B2.4 cell, checked against the release GDS): the poly contact
pads are flush with the inner edge of their columns (an L instead of a cross; `pad_in=0`), except on the first, seventh, eleventh and fifteenth
columns (`pad_keep`), where a flush pad would bring an li1 corner or an input contact nearer to its neighbour.
555 -> 491 on the vertex count, 132 -> 100 bends of poly + li1; pin access and every rule slack unchanged. The price is
the pad's overhang over the contacted junction: +0.3 % input capacitance and +0.1 to +0.2 % delay in context at
every corner. Two VPWR contacts per column instead of three (`nv=2`) were 0.3 to 0.8 % slower and were not taken.

A two-input NAND of drive 12 on 21 sites (10.08 x 3.33 um); its name follows SkyWater's scheme, and its
footprint, pins and Liberty attributes those of nand2_8.

Against SkyWater (compared with stock nand2_8, the nearest stock cell): 40 transistors (stock 24), total W 31.3 um (stock 20.8 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=A      s=x0     W=0.475  L=0.15
    MP0   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN1   nfet_01v8_lvt  d=x0     g=B      s=Y      W=0.475  L=0.15
    MP1   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN2   nfet_01v8_lvt  d=Y      g=A      s=x1     W=0.475  L=0.15
    MP2   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN3   nfet_01v8_lvt  d=x1     g=B      s=VGND   W=0.475  L=0.15
    MP3   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN4   nfet_01v8_lvt  d=VGND   g=A      s=x2     W=0.475  L=0.15
    MP4   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN5   nfet_01v8_lvt  d=x2     g=B      s=Y      W=0.475  L=0.15
    MP5   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN6   nfet_01v8_lvt  d=Y      g=A      s=x3     W=0.475  L=0.15
    MP6   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN7   nfet_01v8_lvt  d=x3     g=B      s=VGND   W=0.475  L=0.15
    MP7   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN8   nfet_01v8_lvt  d=VGND   g=A      s=x4     W=0.475  L=0.15
    MP8   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN9   nfet_01v8_lvt  d=x4     g=B      s=Y      W=0.475  L=0.15
    MP9   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN10  nfet_01v8_lvt  d=Y      g=A      s=x5     W=0.475  L=0.15
    MP10  pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN11  nfet_01v8_lvt  d=x5     g=B      s=VGND   W=0.475  L=0.15
    MP11  pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN12  nfet_01v8_lvt  d=VGND   g=A      s=x6     W=0.475  L=0.15
    MP12  pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN13  nfet_01v8_lvt  d=x6     g=B      s=Y      W=0.475  L=0.15
    MP13  pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN14  nfet_01v8_lvt  d=Y      g=A      s=x7     W=0.475  L=0.15
    MP14  pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN15  nfet_01v8_lvt  d=x7     g=B      s=VGND   W=0.475  L=0.15
    MP15  pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN16  nfet_01v8_lvt  d=VGND   g=A      s=x8     W=0.475  L=0.15
    MP16  pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN17  nfet_01v8_lvt  d=x8     g=B      s=Y      W=0.475  L=0.15
    MP17  pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN18  nfet_01v8_lvt  d=Y      g=A      s=x9     W=0.475  L=0.15
    MP18  pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN19  nfet_01v8_lvt  d=x9     g=B      s=VGND   W=0.475  L=0.15
    MP19  pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15

Generate it:  python python/nand2_12.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

NAND2 drive 12: ten sevenths of the shrunk nand2_8 on 21 sites, every pin on met1.

Twenty alternating A/B columns: ten 1.09 um PMOS fingers and ten stacks of 0.475 um NMOS per input,
against seven of each in our nand2_8 and fourteen in `nand2_16.py`, so the three cells step by a
factor of about 1.4 (drive 8, 11.4 and 16). There is no stock nand2_12. The drawing is
`_nand2_wide.wide`; see it for the met1 input trunks and the two output bars.
"""


from _nand2_wide import wide

WIDTH = 21 * 480


def build(name="sky130_fd_sc_hs__nand2_12", *, sites=21, cols=20, **sizes):
    """`sizes` are the other arguments of `_nand2_wide.wide` (wn, wp, jy, jc, jb, end, trunk, legs, ...)."""
    return wide(name, width=480 * sites, cols=cols, **sizes)


RELEASED = {'pad_in': 0, 'pad_keep': (0, 6, 10, 14)}  # B2.5: the options that give the cell (flush contact pads)
B24 = {'pad_in': 60, 'pad_keep': ()}       # the B2.4 drawing: build(**{**RELEASED, **B24})

if __name__ == "__main__":
    from _cells import main

    main(build, "nand2_12", RELEASED)
