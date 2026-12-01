"""sky130_fd_sc_hs__dfxtp_4 of sky130_faster B2.4: hand-drawn layout in place of SkyWater's, CLK and D re-drawn in B2.4 for router pin access.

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


def build(name=None, *, conservative=False, **options):
    if conservative:
        options = {"wp_d": 460, "og": 90, **options}
    name = name or ("hand_dfxtp_4_hold" if conservative else "sky130_fd_sc_hs__dfxtp_4")
    return build_flop(name, 9600, outputs=4, slave=2, **{"og": 70, "wp_cb": 1000, **options})


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "dfxtp_4", RELEASED)
