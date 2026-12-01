"""sky130_fd_sc_hs__a222oi_2 of sky130_faster B2.4: SkyWater's layout with resized transistors.

The script starts from SolfEDA's copy of the stock cell (`CellIR.from_library`, no kit needed) and
changes only transistor widths and the contacts that a narrower channel no longer reaches
(`_retune.py`). Same footprint, pins and routing as stock.
Resized (W in um, stock -> this cell):

    M0 (p, gate A2) 1 -> 1.135
    M3 (p, gate A1) 1 -> 1.135
    M4 (p, gate A1) 1 -> 1.135
    M6 (p, gate B1) 1 -> 1.135
    M9 (p, gate B2) 1 -> 1.135
    M10 (p, gate C2) 1 -> 1.135
    M12 (p, gate C2) 1 -> 1.135
    M13 (p, gate B1) 1 -> 1.135
    M14 (p, gate A2) 1 -> 1.135
    M15 (p, gate B2) 1 -> 1.135
    M20 (p, gate C1) 1 -> 1.135
    M23 (p, gate C1) 1 -> 1.135

Against SkyWater: 24 transistors (stock 24), total W 21.3 um (stock 19.68 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    pfet_01v8      d=VPWR   g=A2     s=a_515_392# W=1.135  L=0.15
    M1    nfet_01v8_lvt  d=VGND   g=C2     s=a_137_74# W=0.64   L=0.15
    M2    nfet_01v8_lvt  d=VGND   g=A2     s=a_981_74# W=0.64   L=0.15
    M3    pfet_01v8      d=a_515_392# g=A1     s=VPWR   W=1.135  L=0.15
    M4    pfet_01v8      d=VPWR   g=A1     s=a_515_392# W=1.135  L=0.15
    M5    nfet_01v8_lvt  d=a_137_74# g=C2     s=VGND   W=0.64   L=0.15
    M6    pfet_01v8      d=a_515_392# g=B1     s=a_116_392# W=1.135  L=0.15
    M7    nfet_01v8_lvt  d=Y      g=A1     s=a_981_74# W=0.64   L=0.15
    M8    nfet_01v8_lvt  d=a_981_74# g=A1     s=Y      W=0.64   L=0.15
    M9    pfet_01v8      d=a_515_392# g=B2     s=a_116_392# W=1.135  L=0.15
    M10   pfet_01v8      d=Y      g=C2     s=a_116_392# W=1.135  L=0.15
    M11   nfet_01v8_lvt  d=a_981_74# g=A2     s=VGND   W=0.64   L=0.15
    M12   pfet_01v8      d=a_116_392# g=C2     s=Y      W=1.135  L=0.15
    M13   pfet_01v8      d=a_116_392# g=B1     s=a_515_392# W=1.135  L=0.15
    M14   pfet_01v8      d=a_515_392# g=A2     s=VPWR   W=1.135  L=0.15
    M15   pfet_01v8      d=a_116_392# g=B2     s=a_515_392# W=1.135  L=0.15
    M16   nfet_01v8_lvt  d=VGND   g=B2     s=a_593_74# W=0.64   L=0.15
    M17   nfet_01v8_lvt  d=a_593_74# g=B2     s=VGND   W=0.64   L=0.15
    M18   nfet_01v8_lvt  d=Y      g=C1     s=a_137_74# W=0.64   L=0.15
    M19   nfet_01v8_lvt  d=Y      g=B1     s=a_593_74# W=0.64   L=0.15
    M20   pfet_01v8      d=Y      g=C1     s=a_116_392# W=1.135  L=0.15
    M21   nfet_01v8_lvt  d=a_137_74# g=C1     s=Y      W=0.64   L=0.15
    M22   nfet_01v8_lvt  d=a_593_74# g=B1     s=Y      W=0.64   L=0.15
    M23   pfet_01v8      d=a_116_392# g=C1     s=Y      W=1.135  L=0.15

Generate it:  python python/a222oi_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

a222oi_2 tuned on the stock masks: see `_retune.variant` for the options.
"""

from _retune import variant

build = variant("a222oi_2")


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "a222oi_2", RELEASED)
