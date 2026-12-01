"""sky130_fd_sc_hs__mux2i_2 of sky130_faster B2.3: a transmission-gate multiplexer with gate-only inputs.

A different circuit from SkyWater's: input inverters and a transmission-gate pair, so every input
drives transistor gates only; 2 transmission-gate fingers (`_mux2i.py`). Same name, pins, logic
function and footprint (13 sites) as SkyWater's cell.

Against SkyWater: 18 transistors (stock 18), total W 16.195 um (stock 16.52 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=S      s=sb     W=0.74   L=0.15
    MP0   pfet_01v8      d=VPWR   g=S      s=sb     W=1.255  L=0.15
    MN1   nfet_01v8_lvt  d=d0     g=A0     s=VGND   W=0.52   L=0.15
    MN2   nfet_01v8_lvt  d=VGND   g=A0     s=d0     W=0.52   L=0.15
    MP1   pfet_01v8      d=d0     g=A0     s=VPWR   W=1.255  L=0.15
    MP2   pfet_01v8      d=VPWR   g=A0     s=d0     W=1.255  L=0.15
    MN3   nfet_01v8_lvt  d=d1     g=A1     s=VGND   W=0.52   L=0.15
    MN4   nfet_01v8_lvt  d=VGND   g=A1     s=d1     W=0.52   L=0.15
    MP3   pfet_01v8      d=d1     g=A1     s=VPWR   W=1.255  L=0.15
    MP4   pfet_01v8      d=VPWR   g=A1     s=d1     W=1.255  L=0.15
    MN5   nfet_01v8_lvt  d=d0     g=sb     s=Y      W=0.52   L=0.15
    MN6   nfet_01v8_lvt  d=Y      g=S      s=d1     W=0.52   L=0.15
    MN7   nfet_01v8_lvt  d=d1     g=S      s=Y      W=0.52   L=0.15
    MN8   nfet_01v8_lvt  d=Y      g=sb     s=d0     W=0.52   L=0.15
    MP5   pfet_01v8      d=d1     g=sb     s=Y      W=1.255  L=0.15
    MP6   pfet_01v8      d=Y      g=S      s=d0     W=1.255  L=0.15
    MP7   pfet_01v8      d=d0     g=S      s=Y      W=1.255  L=0.15
    MP8   pfet_01v8      d=Y      g=sb     s=d1     W=1.255  L=0.15

Generate it:  python python/mux2i_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)
"""

from _mux2i import mux2i


def build(name="sky130_fd_sc_hs__mux2i_2", *, m=2, **options):
    """`options` are the other arguments of `_mux2i.mux2i` (mi, ms, width, ox and the SIZES widths)."""
    return mux2i(name, m=m, **options)


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "mux2i_2", RELEASED)
