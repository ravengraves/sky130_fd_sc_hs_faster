"""sky130_fd_sc_hs__a222oi_1 of sky130_faster B2.3: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M0 (p, gate B1) 1 -> 1.135
    M4 (p, gate A1) 1 -> 1.135
    M7 (p, gate C1) 1 -> 1.135
    M8 (p, gate C2) 1 -> 1.135
    M9 (p, gate A2) 1 -> 1.135
    M11 (p, gate B2) 1 -> 1.135

Against SkyWater: 12 transistors (stock 12), total W 10.65 um (stock 9.84 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    pfet_01v8      d=a_116_392# g=B1     s=a_369_392# W=1.135  L=0.15
    M1    nfet_01v8_lvt  d=a_697_74# g=A2     s=VGND   W=0.64   L=0.15
    M2    nfet_01v8_lvt  d=Y      g=A1     s=a_697_74# W=0.64   L=0.15
    M3    nfet_01v8_lvt  d=VGND   g=B2     s=a_461_74# W=0.64   L=0.15
    M4    pfet_01v8      d=a_369_392# g=A1     s=VPWR   W=1.135  L=0.15
    M5    nfet_01v8_lvt  d=a_119_74# g=C2     s=VGND   W=0.64   L=0.15
    M6    nfet_01v8_lvt  d=Y      g=C1     s=a_119_74# W=0.64   L=0.15
    M7    pfet_01v8      d=Y      g=C1     s=a_116_392# W=1.135  L=0.15
    M8    pfet_01v8      d=a_116_392# g=C2     s=Y      W=1.135  L=0.15
    M9    pfet_01v8      d=VPWR   g=A2     s=a_369_392# W=1.135  L=0.15
    M10   nfet_01v8_lvt  d=a_461_74# g=B1     s=Y      W=0.64   L=0.15
    M11   pfet_01v8      d=a_369_392# g=B2     s=a_116_392# W=1.135  L=0.15

Generate it:  python python/a222oi_1.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

a222oi_1 tuned on the stock masks: see `_retune.variant` for the options.
"""

from _retune import variant

build = variant("a222oi_1")


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "a222oi_1", RELEASED)
