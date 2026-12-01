"""sky130_fd_sc_hs__a21oi_2 of sky130_faster B2.3: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M2 (p, gate A2) 1.12 -> 1.255
    M3 (p, gate A1) 1.12 -> 1.255
    M4 (p, gate B1) 1.12 -> 1.255
    M6 (p, gate A2) 1.12 -> 1.255
    M8 (p, gate A1) 1.12 -> 1.255
    M9 (p, gate B1) 1.12 -> 1.255

Against SkyWater: 11 transistors (stock 11), total W 11.23 um (stock 10.42 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    nfet_01v8_lvt  d=Y      g=A1     s=a_280_107# W=0.74   L=0.15
    M1    nfet_01v8_lvt  d=a_280_107# g=A1     s=Y      W=0.74   L=0.15
    M2    pfet_01v8      d=VPWR   g=A2     s=a_131_368# W=1.255  L=0.15
    M3    pfet_01v8      d=VPWR   g=A1     s=a_131_368# W=1.255  L=0.15
    M4    pfet_01v8      d=a_131_368# g=B1     s=Y      W=1.255  L=0.15
    M5    nfet_01v8_lvt  d=VGND   g=B1     s=Y      W=0.74   L=0.15
    M6    pfet_01v8      d=a_131_368# g=A2     s=VPWR   W=1.255  L=0.15
    M7    nfet_01v8_lvt  d=a_280_107# g=A2     s=VGND   W=0.74   L=0.15
    M8    pfet_01v8      d=a_131_368# g=A1     s=VPWR   W=1.255  L=0.15
    M9    pfet_01v8      d=Y      g=B1     s=a_131_368# W=1.255  L=0.15
    M10   nfet_01v8_lvt  d=VGND   g=A2     s=a_280_107# W=0.74   L=0.15

Generate it:  python python/a21oi_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

a21oi_2 tuned on the stock masks: see `_retune.variant` for the options.
"""

from _retune import variant

build = variant("a21oi_2")


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "a21oi_2", RELEASED)
