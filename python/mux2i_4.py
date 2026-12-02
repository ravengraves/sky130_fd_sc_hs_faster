"""sky130_fd_sc_hs__mux2i_4 of sky130_faster B2.5: a transmission-gate multiplexer with gate-only inputs, S pin on the routing grid in B2.5.

B2.5 cleanup (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * The li1 pad of pin S runs on to the left, between the two rail strips, so that the met2 track x = 240 lies
    inside it: S has one on-grid via landing (B2.4: none, no met2 track at all) and about 990 via positions
    (294). Delay in context +0.04 % at most.
  * Everything else is B2.4's. The S poly bar under the n row cannot be made taller (poly.2 to the other
    columns' endcaps). Plain met1 bars (`m1_plain`: contact pads along the bars, 36 vertices fewer) were not
    taken: every contact on a bar would then have the 30 nm side enclosure across the bar instead of 60 nm.

A different circuit from SkyWater's: input inverters and a transmission-gate pair, so every input
drives transistor gates only; 4 transmission-gate fingers (`_mux2i.py`). Same name, pins, logic
function and footprint (21 sites) as SkyWater's cell.

Against SkyWater: 36 transistors (stock 35), total W 32.39 um (stock 32.18 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=S      s=sb     W=0.74   L=0.15
    MN1   nfet_01v8_lvt  d=sb     g=S      s=VGND   W=0.74   L=0.15
    MP0   pfet_01v8      d=VPWR   g=S      s=sb     W=1.255  L=0.15
    MP1   pfet_01v8      d=sb     g=S      s=VPWR   W=1.255  L=0.15
    MN2   nfet_01v8_lvt  d=d0     g=A0     s=VGND   W=0.52   L=0.15
    MN3   nfet_01v8_lvt  d=VGND   g=A0     s=d0     W=0.52   L=0.15
    MN4   nfet_01v8_lvt  d=d0     g=A0     s=VGND   W=0.52   L=0.15
    MN5   nfet_01v8_lvt  d=VGND   g=A0     s=d0     W=0.52   L=0.15
    MP2   pfet_01v8      d=d0     g=A0     s=VPWR   W=1.255  L=0.15
    MP3   pfet_01v8      d=VPWR   g=A0     s=d0     W=1.255  L=0.15
    MP4   pfet_01v8      d=d0     g=A0     s=VPWR   W=1.255  L=0.15
    MP5   pfet_01v8      d=VPWR   g=A0     s=d0     W=1.255  L=0.15
    MN6   nfet_01v8_lvt  d=d1     g=A1     s=VGND   W=0.52   L=0.15
    MN7   nfet_01v8_lvt  d=VGND   g=A1     s=d1     W=0.52   L=0.15
    MN8   nfet_01v8_lvt  d=d1     g=A1     s=VGND   W=0.52   L=0.15
    MN9   nfet_01v8_lvt  d=VGND   g=A1     s=d1     W=0.52   L=0.15
    MP6   pfet_01v8      d=d1     g=A1     s=VPWR   W=1.255  L=0.15
    MP7   pfet_01v8      d=VPWR   g=A1     s=d1     W=1.255  L=0.15
    MP8   pfet_01v8      d=d1     g=A1     s=VPWR   W=1.255  L=0.15
    MP9   pfet_01v8      d=VPWR   g=A1     s=d1     W=1.255  L=0.15
    MN10  nfet_01v8_lvt  d=d0     g=sb     s=Y      W=0.52   L=0.15
    MN11  nfet_01v8_lvt  d=Y      g=S      s=d1     W=0.52   L=0.15
    MN12  nfet_01v8_lvt  d=d1     g=S      s=Y      W=0.52   L=0.15
    MN13  nfet_01v8_lvt  d=Y      g=sb     s=d0     W=0.52   L=0.15
    MN14  nfet_01v8_lvt  d=d0     g=sb     s=Y      W=0.52   L=0.15
    MN15  nfet_01v8_lvt  d=Y      g=S      s=d1     W=0.52   L=0.15
    MN16  nfet_01v8_lvt  d=d1     g=S      s=Y      W=0.52   L=0.15
    MN17  nfet_01v8_lvt  d=Y      g=sb     s=d0     W=0.52   L=0.15
    MP10  pfet_01v8      d=d1     g=sb     s=Y      W=1.255  L=0.15
    MP11  pfet_01v8      d=Y      g=S      s=d0     W=1.255  L=0.15
    MP12  pfet_01v8      d=d0     g=S      s=Y      W=1.255  L=0.15
    MP13  pfet_01v8      d=Y      g=sb     s=d1     W=1.255  L=0.15
    MP14  pfet_01v8      d=d1     g=sb     s=Y      W=1.255  L=0.15
    MP15  pfet_01v8      d=Y      g=S      s=d0     W=1.255  L=0.15
    MP16  pfet_01v8      d=d0     g=S      s=Y      W=1.255  L=0.15
    MP17  pfet_01v8      d=Y      g=sb     s=d1     W=1.255  L=0.15

Generate it:  python python/mux2i_4.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)
"""

from _mux2i import mux2i


B25 = dict(s_track=True)     # B2.5 cleanup: the S pin reaches the met2 track x = 240
B24 = dict(s_bar=None, bridge_h=85, s_track=False, m1_plain=False)     # the B2.4 drawing: build(**B24)


def build(name="sky130_fd_sc_hs__mux2i_4", *, m=4, **options):
    """`options` are the other arguments of `_mux2i.mux2i` (mi, ms, width, ox and the SIZES widths)."""
    return mux2i(name, m=m, **{**B25, **options})


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "mux2i_4", RELEASED)
