"""sky130_fd_sc_hs__mux2_2 of sky130_faster B2.3: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M1 (p, gate S) 1 -> 1.135
    M5 (p, gate S) 0.84 -> 1.255
    M9 (p, gate A1) 1 -> 1.255
    M11 (p, gate a_459_48#) 1 -> 1.135

Against SkyWater: 14 transistors (stock 14), total W 13.01 um (stock 12.07 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    pfet_01v8      d=a_27_368# g=A0     s=a_116_368# W=1      L=0.15
    M1    pfet_01v8      d=a_27_368# g=S      s=VPWR   W=1.135  L=0.15
    M2    nfet_01v8_lvt  d=X      g=a_116_368# s=VGND   W=0.74   L=0.15
    M3    nfet_01v8_lvt  d=VGND   g=a_116_368# s=X      W=0.74   L=0.15
    M4    nfet_01v8_lvt  d=VGND   g=a_459_48# s=a_38_74# W=0.74   L=0.15
    M5    pfet_01v8      d=a_459_48# g=S      s=VPWR   W=1.255  L=0.15
    M6    pfet_01v8      d=X      g=a_116_368# s=VPWR   W=1.12   L=0.15
    M7    nfet_01v8_lvt  d=a_270_74# g=S      s=VGND   W=0.74   L=0.15
    M8    nfet_01v8_lvt  d=a_459_48# g=S      s=VGND   W=0.55   L=0.15
    M9    pfet_01v8      d=a_116_368# g=A1     s=a_206_368# W=1.255  L=0.15
    M10   pfet_01v8      d=VPWR   g=a_116_368# s=X      W=1.12   L=0.15
    M11   pfet_01v8      d=VPWR   g=a_459_48# s=a_206_368# W=1.135  L=0.15
    M12   nfet_01v8_lvt  d=a_38_74# g=A0     s=a_116_368# W=0.74   L=0.15
    M13   nfet_01v8_lvt  d=a_116_368# g=A1     s=a_270_74# W=0.74   L=0.15

Generate it:  python python/mux2_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

mux2_2 tuned on the stock masks: see `_retune.variant` for the options.
"""

from _retune import variant

build = variant("mux2_2")


RELEASED = {'keep': 'M6+M10+M0'}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "mux2_2", RELEASED)
