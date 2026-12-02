"""sky130_fd_sc_hs__dfxtp_4 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, CLK and D re-drawn in B2.4 for router pin access, gate plates and plain met1 legs in B2.5.

B2.5 (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * The poly that joins the four Q-driver gates and the poly that joins the two slave-inverter gates are plates
    from the contact pad's lower edge (y = 1350) up to 75 nm below the PMOS row (B2.4: 170 nm bars): the far
    columns are fed through fewer squares of poly. CLK to Q is 0.2 to 0.4 % faster in context.
  * The met1 legs of the nodes m, s, mb and c are as wide as their contact pads (230 nm): plain rectangles
    instead of 140 nm legs with pads at the ends (549 -> 517 on the vertex count; with the legs CLK to Q is
    still 0.1 to 0.4 % faster). The mb leg is then 170 nm from the pad of the master-inverter gate contact
    (B2.4: 215 nm; the rule is 140 nm).
  * Bends of poly + li1 are unchanged (105), so this is not "simpler" by the strict gate of the first pass; the
    user adopted it on 2026-12-02.
  * Cleanup: the CLK pin is 5 nm wider on the left and the D pin 5 nm wider on the right, which puts the met2
    tracks x = 240 and x = 2160 inside them, and the li1 bar that joins the two Q strips sits on the met1 track
    y = 1665 (B2.4: 100 nm higher). Each pin now has one on-grid via landing (B2.4: none; Q also 1,467 via
    positions instead of 557). No measurable delay change. Transistors and everything else are B2.4's.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (20 sites, 9.6 x 3.33 um), so it abuts every library cell.
The fast variant (`conservative=False`).
B2.4 re-draws the CLK and D pins for router pin access (the `pin_access=True` default of _dfxtp.build_flop):
legal via positions CLK 442, D 612 (B2.3: 17, 17; SkyWater's dfxtp_4: 704, 1,310).

Against SkyWater: 32 transistors (stock 31), total W 24.3 um (stock 21.4 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=CLK    s=cb     W=0.74   L=0.15
    MP0   pfet_01v8      d=VPWR   g=CLK    s=cb     W=0.84   L=0.15
    MN1   nfet_01v8_lvt  d=c      g=cb     s=VGND   W=0.64   L=0.15
    MP1   pfet_01v8      d=c      g=cb     s=VPWR   W=1      L=0.15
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
    MN11  nfet_01v8_lvt  d=sb     g=S      s=VGND   W=0.645  L=0.15
    MP11  pfet_01v8      d=sb     g=S      s=VPWR   W=1      L=0.15
    MN12  nfet_01v8_lvt  d=VGND   g=sb     s=Q      W=0.74   L=0.15
    MP12  pfet_01v8      d=VPWR   g=sb     s=Q      W=1.255  L=0.15
    MN13  nfet_01v8_lvt  d=Q      g=sb     s=VGND   W=0.74   L=0.15
    MP13  pfet_01v8      d=Q      g=sb     s=VPWR   W=1.255  L=0.15
    MN14  nfet_01v8_lvt  d=VGND   g=sb     s=Q      W=0.74   L=0.15
    MP14  pfet_01v8      d=VPWR   g=sb     s=Q      W=1.255  L=0.15
    MN15  nfet_01v8_lvt  d=Q      g=sb     s=VGND   W=0.74   L=0.15
    MP15  pfet_01v8      d=Q      g=sb     s=VPWR   W=1.255  L=0.15

Generate it:  python python/dfxtp_4.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

D flip-flop drive 4 redrawn for clock-to-Q plus setup. See _dfxtp.py for the drawing.

Two slave inverter fingers and four Q driver fingers. `build()` is the fast cell.
`build(conservative=True)` narrows the D inverter PMOS from 1.255 to 0.46 um, which
keeps every hold time within 20 ps of the stock cell and the D pin charge within
5 % of it, for about half of the speed gain.
"""


from _dfxtp import build_flop


# B2.5 (the user's decision of 2026-12-02): plates on the Q-driver and slave-inverter gates, and the met1 legs of the
# nodes m, s, mb and c as wide as their contact pads (plain rectangles)
# Phase 2 cleanup on top: the CLK and D pins 5 nm wider and the li1 bar between the Q strips on the met1 track
# y = 1665, so that each pin has an on-grid via landing (B2.4: none).
B25 = dict(o_plate=(1350, 1765), s_plate=(1350, 1765), strap=("m", "s", "mb", "c"), clk_dx=5, d_dx=5,
           q_bar=(1580, 1750))
# the B2.4 drawing: build(**B24)
B24 = dict(o_plate=None, s_plate=None, strap=(), mf_riser=False, clk_dx=0, d_dx=0, q_bar=(1680, 1850), q_pad=None)


def build(name=None, *, conservative=False, **options):
    if conservative:
        options = {"wp_d": 460, "og": 90, **B24, **options}
    name = name or ("hand_dfxtp_4_hold" if conservative else "sky130_fd_sc_hs__dfxtp_4")
    return build_flop(name, 9600, outputs=4, slave=2, **{"og": 70, "wp_cb": 1000, **B25, **options})


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "dfxtp_4", RELEASED)
