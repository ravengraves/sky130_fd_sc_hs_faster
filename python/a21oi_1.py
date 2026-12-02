"""sky130_fd_sc_hs__a21oi_1 of sky130_faster B2.5: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M1 (p, gate A2) 1.12 -> 1.255
    M2 (p, gate A1) 1.12 -> 1.255
    M4 (p, gate B1) 1.12 -> 1.255

Against SkyWater: 6 transistors (stock 6), total W 5.985 um (stock 5.58 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    nfet_01v8_lvt  d=Y      g=B1     s=VGND   W=0.74   L=0.15
    M1    pfet_01v8      d=a_29_368# g=A2     s=VPWR   W=1.255  L=0.15
    M2    pfet_01v8      d=VPWR   g=A1     s=a_29_368# W=1.255  L=0.15
    M3    nfet_01v8_lvt  d=VGND   g=A2     s=a_117_74# W=0.74   L=0.15
    M4    pfet_01v8      d=a_29_368# g=B1     s=Y      W=1.255  L=0.15
    M5    nfet_01v8_lvt  d=a_117_74# g=A1     s=Y      W=0.74   L=0.15

Generate it:  python python/a21oi_1.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

a21oi_1 tuned on the stock masks: see `_retune.variant` for the options.
"""

from _retune import variant

build = variant("a21oi_1")


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "a21oi_1", RELEASED)
