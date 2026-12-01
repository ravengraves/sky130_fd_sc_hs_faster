"""sky130_fd_sc_hs__mux2i_1 of sky130_faster B2.3: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M0 (n, gate A0) 0.74 -> 0.64
    M1 (n, gate a_114_74#) 0.74 -> 0.64
    M2 (p, gate S) 0.84 -> 0.975
    M3 (p, gate A0) 1.12 -> 1.255
    M4 (p, gate S) 1.12 -> 1.255
    M5 (n, gate A1) 0.74 -> 0.64
    M6 (p, gate A1) 1.12 -> 1.255
    M7 (p, gate a_114_74#) 1.12 -> 1.255
    M8 (n, gate S) 0.74 -> 0.64
    M9 (n, gate S) 0.55 -> 0.64

Against SkyWater: 10 transistors (stock 10), total W 9.195 um (stock 8.83 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    nfet_01v8_lvt  d=a_426_74# g=A0     s=Y      W=0.64   L=0.15
    M1    nfet_01v8_lvt  d=VGND   g=a_114_74# s=a_426_74# W=0.64   L=0.15
    M2    pfet_01v8      d=VPWR   g=S      s=a_114_74# W=0.975  L=0.15
    M3    pfet_01v8      d=a_223_368# g=A0     s=Y      W=1.255  L=0.15
    M4    pfet_01v8      d=a_223_368# g=S      s=VPWR   W=1.255  L=0.15
    M5    nfet_01v8_lvt  d=Y      g=A1     s=a_225_74# W=0.64   L=0.15
    M6    pfet_01v8      d=Y      g=A1     s=a_399_368# W=1.255  L=0.15
    M7    pfet_01v8      d=VPWR   g=a_114_74# s=a_399_368# W=1.255  L=0.15
    M8    nfet_01v8_lvt  d=a_225_74# g=S      s=VGND   W=0.64   L=0.15
    M9    nfet_01v8_lvt  d=VGND   g=S      s=a_114_74# W=0.64   L=0.15

Generate it:  python python/mux2i_1.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

mux2i_1 tuned on the stock masks: see `_retune.variant` for the options.
"""

from _retune import variant

# Every PMOS to the full row (3095 nm top), the select inverter NMOS 0.55 -> 0.64 um and the four stack NMOS
# 0.74 -> 0.64 um. tune_ext.py on the extracted cell asked for 0.74 and 0.42 um: 0.74 runs into the S contact
# (licon.14) and below 0.64 um the shrunk channels lose the stock contacts of Y and the stack nodes.
build = variant("mux2i_1", M9=640, M0=640, M1=640, M5=640, M8=640)


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "mux2i_1", RELEASED)
