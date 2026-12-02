"""sky130_fd_sc_hs__inv_2 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, simplified in B2.5.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (3 sites, 1.44 x 3.33 um), so it abuts every library cell.
B2.5 (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * Y is one plain li1 strip, 170 nm wide, centred on the met2 track x = 720 and crossing six met1
    tracks. B2.4's 330 x 480 nm landing pad between the rows is gone: it gave off-grid via positions only
    and put li1 over the poly plate (A to Y coupling).
  * Pin A is one li1 rectangle, 280 x 540 nm (B2.4: 330 x 480), that covers the met1 tracks y = 1295 and
    1665 on the met2 track x = 240: two on-grid landings instead of one, with less li1 on the input.
  * Transistors, contacts and poly are those of B2.4. Measured alternatives that lost (DESIGN_NOTES.md):
    a lower or shorter poly plate (gate resistance), a wider Y strip (coupling to the gates), a wider NMOS
    (the rise becomes the slowest arc in context at 20 fF), more drain contacts.

Against SkyWater: 4 transistors (stock 4), total W 3.99 um (stock 3.72 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    M0    pfet_01v8      d=Y      g=A      s=VPWR   W=1.255  L=0.15
    M1    pfet_01v8      d=VPWR   g=A      s=Y      W=1.255  L=0.15
    M2    nfet_01v8_lvt  d=VGND   g=A      s=Y      W=0.74   L=0.15
    M3    nfet_01v8_lvt  d=Y      g=A      s=VGND   W=0.74   L=0.15

Generate it:  python python/inv_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

INV drive 2 redrawn for delay at no more than the stock input charge.

Two fingers per row with the sources at the cell edges and one shared drain in
the middle, as in the stock cell. What differs, and why:

  * PMOS fingers are 1.255 um instead of 1.12 um, the tallest the row allows
    (nwell edge + 0.18 um up to the poly endcap 0.105 um below the row edge).
  * The poly columns are 350 nm apart instead of 300 nm (p) and 280 nm (n), so
    the drain contacts sit 90 nm from each gate instead of 65 and 55 nm. The
    contacts between the gates are most of the wire capacitance from A to Y,
    which slows both edges and which the output swing doubles in the input
    charge. The end regions shrink to the 260 nm a contacted source needs, so
    the footprint is unchanged.
  * The drain has two contacts in the p row and one in the n row instead of
    three and two, for the same reason. `p_drain=3` puts the third one back:
    lower resistance into loads above 20 fF, more input charge.
  * The columns join through a poly plate that reaches 75 nm below the p row,
    and the poly contact sits beside the left column instead of 150 nm away.
  * Supply straps are 240 nm wide. The Y strip is 170 nm wide with a landing
    pad between the rows for pin access. Everything stays on li1.

The lower input charge pays for the taller PMOS with the NMOS left at its
stock width. `wn`, `wp`, the drain contact counts and `supply_met1` are
arguments so that neighbouring designs can be measured. Dimensions are integer nm.
"""


from solfeda import CellBuilder

WIDTH = 1440
EDGE = 135                       # active to the cell edge: half the 0.27 um diffusion spacing
END = 260                        # active past an end gate: contact 50 nm from the gate, 40 nm of active outside it
LENGTH = 150
N_BOTTOM = 370                   # stock; lvtn at y = 190 then encloses the n gates by 180 nm
P_FLOOR, P_TOP = 1840, 3095      # nwell edge + 180; row edge - 105 (half poly spacing) - 130 (endcap)
PAD_Y = 1465                     # poly contact centre: its top stays 110 nm below psdm at y = 1660
# PLATE: poly joining the columns; the top is 75 nm below the p row
B25_A_PAD = (155, 1210, 435, 1750)   # li1 of pin A: covers the met1 tracks y = 1295 and 1665 on the met2 track x = 240
B25_PLATE = (1300, 1765)
Y_PAD = (635, 1300, 965, 1780)   # li1 landing on the Y strip between the rows
STOCK_Y_PINS = [(635, 470 + 370 * k, 805, 640 + 370 * k) for k in range(7)]


def spread(y0, y1, count, margin):
    """`count` contact centres between y0 and y1 with `margin` nm of active past the outer cuts."""
    low, high = y0 + margin + 85, y1 - margin - 85
    if count == 1 or high - low < 340:
        return [(low + high) // 2 // 5 * 5]
    return [int(round((low + (high - low) * i / (count - 1)) / 5)) * 5 for i in range(count)]


B24 = dict(a_pad=(135, 1300, 465, 1780), plate=(1300, 1765), y_pad=True)   # the B2.4 drawing: build(**B24)


def build(name="sky130_fd_sc_hs__inv_2", *, wn=740, wp=1255, p_drain=2, n_drain=1, supply_met1=0,
          a_pad=B25_A_PAD, plate=B25_PLATE, y_pad=False, ystrip=170, tab=None):
    """B2.5 by default; `build(**B24)` gives the B2.4 cell (checked against the release GDS).

    a_pad   li1 rectangle of pin A over the poly contact
    plate   (bottom, top) of the poly joining the two columns
    y_pad   True adds B2.4's li1 landing pad on the Y strip between the rows
    ystrip  width of the Y strip
    tab     (bottom, top) of the poly tab under the contact; default 165 nm above and below PAD_Y
    """
    if not 420 <= wn <= 820 or not 1000 <= wp <= P_TOP - P_FLOOR:
        raise ValueError("wn must be 420..820 nm and wp 1000..1255 nm")
    A_PAD, PLATE = tuple(a_pad), tuple(plate)
    tab = (PAD_Y - 165, PAD_Y + 165) if tab is None else tuple(tab)
    half = ystrip // 2
    b = CellBuilder(name, width_nm=WIDTH, ports=("A", "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame()
    xl, xr = EDGE + END, WIDTH - EDGE - END - LENGTH          # column left edges: 395 and 895
    gap = xr - xl - LENGTH                                    # 350 between the gates
    xd = xl + LENGTH + gap // 2                               # drain contacts: 720
    xs = (xl - 50 - 85, xr + LENGTH + 50 + 85)                # source contacts: 260 and 1180
    n_top, p_bottom = N_BOTTOM + wn, P_TOP - wp
    # instance, model, drain, gate, source, body; the columns of the two rows meet at PAD_Y
    b.fet("M0", "pfet_01v8", "Y", "A", "VPWR", "VPB", x=xl, y=p_bottom, w=wp,
          sd=(END, gap // 2), poly=(p_bottom - PAD_Y, 130))
    b.fet("M1", "pfet_01v8", "VPWR", "A", "Y", "VPB", x=xr, y=p_bottom, w=wp,
          sd=(gap // 2, END), poly=(p_bottom - PAD_Y, 130))
    b.fet("M2", "nfet_01v8_lvt", "VGND", "A", "Y", "VNB", x=xl, y=N_BOTTOM, w=wn,
          sd=(END, gap // 2), poly=(130, PAD_Y - n_top))
    b.fet("M3", "nfet_01v8_lvt", "Y", "A", "VGND", "VNB", x=xr, y=N_BOTTOM, w=wn,
          sd=(gap // 2, END), poly=(130, PAD_Y - n_top))
    b.rect("lvtn", 190, 190, WIDTH - 190, n_top + 190)
    b.rect("npc", 0, 1230, WIDTH, 1700)
    # A: plate between the columns, contact beside the left column, pad as large as the stock one
    xa = A_PAD[2] - 85
    b.rect("poly", xl, PLATE[0], xr + LENGTH, PLATE[1])
    b.rect("poly", xa - 165, tab[0], xl, tab[1])
    b.cut("licon", xa, PAD_Y)
    b.rect("li1", *A_PAD)
    b.pin("A", "li1", (xa - 85, PAD_Y - 85, xa + 85, PAD_Y + 85))
    # contact rows: 60 nm of active above and below every source contact (licon.5c); the straps
    # end 170 nm below and above the A pad
    n_ys = spread(N_BOTTOM, min(n_top, A_PAD[1] - 190), 2, 60)
    p_ys = spread(p_bottom, P_TOP, 3, max(60, A_PAD[3] + 170 + 165 - 85 - p_bottom))
    p_drain_ys = {3: p_ys, 2: spread(p_bottom, P_TOP, 2, wp // 4 - 85), 1: p_ys[1:2]}[p_drain]
    n_drain_ys = n_ys if n_drain == 2 else n_ys[-1:]
    # supplies: 240 nm straps that widen away from the gates
    for x, (x0, x1) in zip(xs, ((xs[0] - 155, xs[0] + 85), (xs[1] - 85, xs[1] + 155))):
        b.cuts("licon", [(x, y) for y in n_ys + p_ys])
        b.rect("li1", x0, 85, x1, n_ys[-1] + 165)
        b.rect("li1", x0, p_ys[0] - 165, x1, 3330 - 85)
        if supply_met1:
            # Not the default: met1 over the straps takes about 35 ohm out of each p source path
            # and 30 ohm out of each n source path, and blocks met1 over the sources.
            middle = (p_ys[0] + p_ys[-1]) // 2 // 5 * 5
            m_ys = [min(p_ys[0], middle - 360), middle, max(p_ys[-1], middle + 360)]
            b.cuts("mcon", [(x, y) for y in m_ys + [n_ys[0], n_ys[-1]][: len(n_ys)]])
            b.rect("met1", x - 115, m_ys[0] - 145, x + 115, 3330)
            b.rect("met1", x - 115, 0, x + 115, n_ys[-1] + 145)
    # Y: one 170 nm strip over the drain contacts, a landing pad and the stock pin squares it covers
    b.cuts("licon", [(xd, y) for y in n_drain_ys + p_drain_ys])
    strip = (xd - half, n_drain_ys[0] - 165, xd + half, p_drain_ys[-1] + 165)
    b.rect("li1", *strip)
    if y_pad:
        b.rect("li1", *Y_PAD)
    for pin in STOCK_Y_PINS:
        if strip[1] <= pin[1] and pin[3] <= strip[3]:
            b.pin("Y", "li1", pin)
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "inv_2", RELEASED)
