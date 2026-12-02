"""sky130_fd_sc_hs__mux2_1 of sky130_faster B2.5: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M0 (p, gate S) 0.84 -> 1.255
    M1 (p, gate A1) 1 -> 1.255
    M4 (p, gate S) 1 -> 1.255
    M6 (p, gate a_27_112#) 1 -> 1.255
    M9 (p, gate A0) 1 -> 1.255

Against SkyWater: 12 transistors (stock 12), total W 11.645 um (stock 10.21 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    pfet_01v8      d=a_27_112# g=S      s=VPWR   W=1.255  L=0.15
    M1    pfet_01v8      d=a_304_74# g=A1     s=a_524_368# W=1.255  L=0.15
    M2    nfet_01v8_lvt  d=a_443_74# g=a_27_112# s=VGND   W=0.74   L=0.15
    M3    nfet_01v8_lvt  d=a_226_74# g=A1     s=a_304_74# W=0.74   L=0.15
    M4    pfet_01v8      d=VPWR   g=S      s=a_223_368# W=1.255  L=0.15
    M5    nfet_01v8_lvt  d=VGND   g=S      s=a_226_74# W=0.74   L=0.15
    M6    pfet_01v8      d=a_524_368# g=a_27_112# s=VPWR   W=1.255  L=0.15
    M7    nfet_01v8_lvt  d=a_27_112# g=S      s=VGND   W=0.55   L=0.15
    M8    nfet_01v8_lvt  d=VGND   g=a_304_74# s=X      W=0.74   L=0.15
    M9    pfet_01v8      d=a_223_368# g=A0     s=a_304_74# W=1.255  L=0.15
    M10   nfet_01v8_lvt  d=a_304_74# g=A0     s=a_443_74# W=0.74   L=0.15
    M11   pfet_01v8      d=VPWR   g=a_304_74# s=X      W=1.12   L=0.15

Generate it:  python python/mux2_1.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

mux2_1 tuned on the stock masks: see `_retune.variant` for the options.
"""

from _retune import variant

build = variant("mux2_1")


RELEASED = {'keep': 'M11'}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "mux2_1", RELEASED)
