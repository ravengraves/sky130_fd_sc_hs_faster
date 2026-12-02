"""sky130_fd_sc_hs__and2_2 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, re-drawn in B2.3 for router pin access, simplified in B2.5.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (5 sites, 2.4 x 3.33 um), so it abuts every library cell.
B2.5 (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * X is one plain li1 strip, 170 nm wide, on the met2 track x = 1680, with five on-grid landings. B2.4's
    two widenings between the inverter gates are gone (off-grid via positions; li1 over the gate poly of
    the output stage).
  * The poly that joins the two inverter gate columns is 380 nm tall (110 nm from both rows) instead of a
    170 nm bar: the far column is fed through 0.8 squares of poly instead of 1.9. (The first B2.5 drawing had it
    450 nm tall, at the 75 nm poly-to-diffusion limit; the cleanup pass of 2026-12-02 gave B2.4's 110 nm back
    for 0.1 to 0.15 % of the gain.)
  * The met1 riser of the internal node at the left edge is as wide as its contact pad (230 nm): a plain
    rectangle, no minimum-width met1 left in the cell.
  * Two contacts instead of three on the two p-row junctions that lie between two gates (the internal node M
    between the A and B gates, and X between the two inverter gates): less gate-to-junction capacitance on a
    node that carries only the inverter gates, and on an output loaded with 9 to 20 fF; each keeps a redundant
    contact.
  * Everything else (transistors, n-row contacts, the met1 route of the internal node, pins A and B) is B2.4's.
B2.3 re-draws it for router pin access (the `pin_access=True` default): legal via positions
A 774, B 1272, X 1584 (B2.2: 17, 17, 115; SkyWater's and2_2: 544, 1024, 1344).

Against SkyWater: 8 transistors (stock 8), total W 8.5 um (stock 7.2 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=M      g=A      s=n1     W=0.87   L=0.15
    MN1   nfet_01v8_lvt  d=n1     g=B      s=VGND   W=0.87   L=0.15
    MN2   nfet_01v8_lvt  d=VGND   g=M      s=X      W=0.87   L=0.15
    MN3   nfet_01v8_lvt  d=X      g=M      s=VGND   W=0.87   L=0.15
    MP0   pfet_01v8      d=VPWR   g=A      s=M      W=1.255  L=0.15
    MP1   pfet_01v8      d=M      g=B      s=VPWR   W=1.255  L=0.15
    MP2   pfet_01v8      d=VPWR   g=M      s=X      W=1.255  L=0.15
    MP3   pfet_01v8      d=X      g=M      s=VPWR   W=1.255  L=0.15

Generate it:  python python/and2_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

AND2 drive 2 redrawn for delay: full-height devices, every junction strapped.

Columns A B g g at the 0.48 um site pitch. X is one li1 strip from the n drain
to the p drain. Dimensions are integer nm.

By default (`pin_access=True`) the cell is drawn for router pin access (Library B2.3). The NAND output M reaches the
inverter gates on met1 that stays clear of the pins: from the n drain up a 0.14 um line
0.2 um inside the left edge, across the p row 0.17 um above B (taking the p drain on the
way) and down the right edge to a poly contact right of the last column. The pins grow on
li1 into free space: A over the n row between its gate columns, B into the bottom of the
p row (the VPWR contacts between B and the inverter move up), X to 0.33 um between the
inverter gates in the n row and above the met1 in the p row. Devices, nets and footprint
are those of the original; the pin extensions are sized for at least the stock cell's
access points at little added capacitance.
`pin_access=False` rebuilds the original cell (Libraries B1 and B2 to B2.2) byte for byte: there M runs up a leg at the left edge,
across the bottom of the p row and down to the poly contact, within 0.1 um of where a
router lands on A, B and X.
"""


from solfeda import CellBuilder
from solfeda.process.sky130.columns import N_BOTTOM, N_CUT, N_CUT2, Columns

LI_PIN = (67, 16)


B24 = dict(x_pads=True, bridge=None, m_cuts=3, x_cuts=3, riser=70)     # the B2.4 drawing: build(**B24)


def build(name="sky130_fd_sc_hs__and2_2", *, wn=870, wp=1255, wn_inv=None, wp_inv=None, pin_access=True,
          x_pads=False, bridge=(1350, 1730), m_cuts=2, x_cuts=2, riser=115):
    """B2.5 by default; `build(**B24)` gives the B2.4 cell.

    x_pads  True: B2.4's two li1 widenings of the X strip between the inverter gates (off-grid via positions)
    bridge  (bottom, top) of the poly that joins the two inverter gate columns; None: B2.4's 170 nm bar
    m_cuts, x_cuts  contacts on the p-row junction of the internal node M (between the A and B gates) and on the
            p-row junction of X (between the two inverter gates): 2 (B2.5: the outer two) or 3 (B2.4)
    """
    b = CellBuilder(name, width_nm=2400, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "X"))
    b.frame(implants=False)
    c = Columns(b, count=4, pitch=480, n=(N_BOTTOM, wn), p=(3095 - wp, wp))
    c.diffusion("n")
    c.diffusion("p")
    c.implants()
    for i in range(4):
        c.column(i)
    # n row: M | A | n1 | B | VGND | g | X | g | VGND
    c.fet("n", 0, "MN0", "M", "A", "n1")
    c.fet("n", 1, "MN1", "n1", "B", "VGND")
    c.fet("n", 2, "MN2", "VGND", "M", "X")
    c.fet("n", 3, "MN3", "X", "M", "VGND")
    # p row: VPWR | A | M | B | VPWR | g | X | g | VPWR
    c.fet("p", 0, "MP0", "VPWR", "A", "M")
    c.fet("p", 1, "MP1", "M", "B", "VPWR")
    c.fet("p", 2, "MP2", "VPWR", "M", "X")
    c.fet("p", 3, "MP3", "X", "M", "VPWR")
    # Strips beside a poly contact stay 170 nm clear of its li1 pad (1350..1680).
    n_ys = [N_CUT, min(1015, N_BOTTOM + wn - 145)]
    p_ys = [max(2015, 3095 - wp + 145), 2460, 2905]
    if not pin_access:
        _original(b, c, n_ys, p_ys)
        return b.build()
    top = 3095 - 190                          # highest p licon: 105 nm of active above it
    p_high = [top - 680, top - 340, top]      # three licons at the 340 nm pitch, as high as they go
    # supplies; the VPWR strip between B and the inverter sits on the high contacts
    c.strip("n", 2, n_ys, rail=True)
    c.strip("n", 4, n_ys, rail=True)
    c.strip("p", 0, p_ys, rail=True)
    c.strip("p", 2, p_high, rail=True)
    c.strip("p", 4, p_ys, rail=True)
    s2p = p_high[0] - 165                     # bottom of that strip
    # B: its poly contact, widened right to 170 nm from X and up into the p row below that strip
    x = c.sx(3)
    bp = c.pad(1)
    b_top = s2p - 170
    b_rects = [(bp[0], bp[1], x - 85 - 170, bp[3]), (c.sx(1) + 85 + 170, bp[3], x - 85 - 170, b_top)]
    # M: n drain at the left end, p drain between A and B, inverter gates on the right; on met1 a
    # line up the left edge, a bar across the p row as low as a landing on B's top row allows
    # (0.14 um above its 0.03 um enclosure) and a drop at the right edge to the gate contact
    c.strip("n", 0, n_ys)
    c.strip("p", 1, p_ys if m_cuts == 3 else [p_ys[0], p_ys[2]], y1=p_ys[-1] + 165)
    if bridge is None:
        c.bridge(2, 3)
    else:
        c.bridge(2, 3, y0=bridge[0], y1=bridge[1])
    g = c.pad(3, dx=120)
    gm = (g[0], g[1], g[2] + 90, g[3])        # li1 pad widened right: its mcon sits 175 nm from X
    b.rect("li1", *gm)
    gx = gm[2] - 85
    ym = b_top + 30 + 140 + 115               # centre of the bar
    c.mcon(c.sx(0), 1010, along="y")
    c.mcon(c.sx(1), ym)
    c.mcon(gx, 1515, along="y")
    # up from the n drain, 0.2 um inside the edge (`riser` = half width: 115 makes it as wide as its contact pad)
    b.rect("met1", c.sx(0) - riser, 865, c.sx(0) + riser, ym + 115)
    b.rect("met1", c.sx(0) - 70, ym - 115, gx + 115, ym + 115)     # across the p row
    b.rect("met1", gx - 115, 1370, gx + 115, ym + 115)             # down the right edge to the gate contact
    # X: one li1 strip from the n drain to the p drain, widened between the inverter gates (off the
    # poly) in the n row and in the p row above the bar, where a landing clears it
    xn = c.strip("n", 3, n_ys, y1=p_ys[0])
    xp = c.strip("p", 3, p_ys if x_cuts == 3 else [p_ys[0], p_ys[2]], y1=p_ys[-1] + 165)
    left, right = c.xs[2] + c.length, c.xs[3]
    x_rects = [(left, xn[1], right, 1180), (left, ym + 115 + 70, right, xp[3])] if x_pads else []
    # A: its poly contact, widened right and joined to a block over the n row between columns 0
    # and 1, 170 nm from the M and VGND strips; the block's lower part (below 0.7 um) is left out:
    # it adds capacitance but few access points that A needs
    a = c.pad(0)
    sa = c.sx(0) + 85 + 170
    a_rects = [(a[0], a[1], sa + 170, a[3]), (sa, 1180, sa + 170, a[1]), (sa, 700, c.sx(2) - 85 - 170, 1180)]
    for pin, box, rects in (("A", a, a_rects), ("B", bp, b_rects), ("X", (x - 85, 1430, x + 85, 1600), x_rects)):
        b.rects("li1", rects)
        b.pin(pin, "li1", box)
        b.rects(LI_PIN, rects)
    b.rects(LI_PIN, [xn, xp])
    return b.build()


def _original(b, c, n_ys, p_ys):
    """The cell of Libraries B1 and B2 to B2.2 (M on met1 beside the pins)."""
    # supplies
    c.strip("n", 2, n_ys, rail=True)
    c.strip("n", 4, n_ys, rail=True)
    for k in (0, 2, 4):
        c.strip("p", k, p_ys, rail=True)
    # X: one li1 strip from the n drain through the contact row to the p drain
    x = c.sx(3)
    c.strip("n", 3, n_ys, y1=p_ys[0])
    c.strip("p", 3, p_ys)
    b.pin("X", "li1", (x - 85, 1430, x + 85, 1600))
    # M: n drain at the left end, p drain between A and B, inverter gates on the right
    c.strip("n", 0, n_ys)
    c.strip("p", 1, p_ys)
    c.bridge(2, 3)
    g = c.pad(3, dx=120)
    gx = (g[0] + g[2]) // 2
    c.mcon(c.sx(0), 760, along="y")
    b.rect("met1", 85, 615, 225, 2100)                 # leg up the left edge
    b.rect("met1", 85, 615, c.sx(0) + 115, 905)
    c.mcon(c.sx(1), p_ys[0])
    b.rect("met1", 85, p_ys[0] - 115, gx + 115, 2100)  # bar over the bottom of the p row
    c.mcon(gx, 1515, along="y")
    b.rect("met1", gx - 115, 1370, gx + 115, 2100)     # drop to the gate contact
    # inputs
    for i, pin in enumerate("AB"):
        b.pin(pin, "li1", c.pad(i))


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "and2_2", RELEASED)
