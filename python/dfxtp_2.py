"""sky130_fd_sc_hs__dfxtp_2 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, CLK and D re-drawn in B2.4 for router pin access, gate plate and plain met1 legs in B2.5.

B2.5 cleanup (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS). The cell is
not faster (CLK to Q within +0.07 % at every corner); the changes are for quality and to match dfxtp_4:
  * The poly that joins the two Q-driver gates is a plate from the contact pad's lower edge (y = 1350) up to
    75 nm below the PMOS row (B2.4: a 170 nm bar).
  * The met1 legs of the nodes m, s and c are as wide as their contact pads (230 nm): plain rectangles instead of
    140 nm legs with pads at the ends (513 -> 493 on the vertex count with the Q pad below). The mb leg keeps its
    140 nm: wide, it would be 170 nm from the pad of the master-inverter gate contact instead of 215 nm.
  * An li1 pad 170 nm tall on the Q strip reaches the met2 track x = 7920 on the met1 track y = 1665: Q has one
    on-grid via landing (B2.4: none).

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (18 sites, 8.64 x 3.33 um), so it abuts every library cell.
The fast variant (`conservative=False`).
B2.4 re-draws the CLK and D pins for router pin access (the `pin_access=True` default of _dfxtp.build_flop):
legal via positions CLK 442, D 612 (B2.3: 17, 17; SkyWater's dfxtp_2: 704, 753).

Against SkyWater: 26 transistors (stock 26), total W 18.92 um (stock 16.9 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=CLK    s=cb     W=0.74   L=0.15
    MP0   pfet_01v8      d=VPWR   g=CLK    s=cb     W=0.84   L=0.15
    MN1   nfet_01v8_lvt  d=c      g=cb     s=VGND   W=0.64   L=0.15
    MP1   pfet_01v8      d=c      g=cb     s=VPWR   W=1.255  L=0.15
    MN2   nfet_01v8_lvt  d=VGND   g=D      s=db     W=0.64   L=0.15
    MP2   pfet_01v8      d=VPWR   g=D      s=db     W=1.255  L=0.15
    MN3   nfet_01v8_lvt  d=db     g=cb     s=M      W=0.42   L=0.15
    MP3   pfet_01v8      d=db     g=c      s=M      W=0.6    L=0.15
    MN4   nfet_01v8_lvt  d=M      g=c      s=yn     W=0.42   L=0.15
    MP4   pfet_01v8      d=M      g=cb     s=yp     W=0.42   L=0.15
    MN5   nfet_01v8_lvt  d=yn     g=mb     s=VGND   W=0.42   L=0.15
    MP5   pfet_01v8      d=yp     g=mb     s=VPWR   W=0.42   L=0.15
    MN6   nfet_01v8_lvt  d=VGND   g=M      s=mb     W=0.64   L=0.15
    MP6   pfet_01v8      d=VPWR   g=M      s=mb     W=1.255  L=0.15
    MN7   nfet_01v8_lvt  d=mb     g=c      s=S      W=0.64   L=0.15
    MP7   pfet_01v8      d=mb     g=cb     s=S      W=1      L=0.15
    MN8   nfet_01v8_lvt  d=S      g=cb     s=zn     W=0.42   L=0.15
    MP8   pfet_01v8      d=S      g=c      s=zp     W=0.42   L=0.15
    MN9   nfet_01v8_lvt  d=zn     g=sb     s=VGND   W=0.42   L=0.15
    MP9   pfet_01v8      d=zp     g=sb     s=VPWR   W=0.42   L=0.15
    MN10  nfet_01v8_lvt  d=VGND   g=S      s=sb     W=0.645  L=0.15
    MP10  pfet_01v8      d=VPWR   g=S      s=sb     W=1      L=0.15
    MN11  nfet_01v8_lvt  d=VGND   g=sb     s=Q      W=0.74   L=0.15
    MP11  pfet_01v8      d=VPWR   g=sb     s=Q      W=1.255  L=0.15
    MN12  nfet_01v8_lvt  d=Q      g=sb     s=VGND   W=0.74   L=0.15
    MP12  pfet_01v8      d=Q      g=sb     s=VPWR   W=1.255  L=0.15

Generate it:  python python/dfxtp_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

D flip-flop drive 2 redrawn for clock-to-Q plus setup. See _dfxtp.py for the drawing.

`build()` is the fast cell. `build(conservative=True)` narrows the D inverter PMOS
from 1.255 to 0.47 um, which keeps every hold time within 20 ps of the stock cell
and the D pin charge within 4 % of it, for about half of the speed gain.
"""


from _dfxtp import build_flop


# B2.5 cleanup (phase 2, the same treatment as dfxtp_4): a plate on the Q-driver gates, the met1 legs of the nodes
# m, s and c as wide as their contact pads, and an li1 pad that takes the Q strip to the met2 track x = 7920.
# The mb leg stays 140 nm: as wide as its pads it would be 170 nm from the next met1 instead of 215 nm.
B25 = dict(o_plate=(1350, 1765), strap=("m", "s", "c"), q_pad=(1580, 1750))
# the B2.4 drawing: build(**B24)
B24 = dict(o_plate=None, s_plate=None, strap=(), mf_riser=False, clk_dx=0, d_dx=0, q_bar=(1680, 1850), q_pad=None)


def build(name=None, *, conservative=False, **options):
    if conservative:
        options = {"wp_d": 470, **B24, **options}
    name = name or ("hand_dfxtp_2_hold" if conservative else "sky130_fd_sc_hs__dfxtp_2")
    return build_flop(name, 8640, outputs=2, slave=1, **{"og": 130, **B25, **options})


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "dfxtp_2", RELEASED)
