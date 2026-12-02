"""sky130_fd_sc_hs__inv_4 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's (the B2.4 drawing).

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (5 sites, 2.4 x 3.33 um), so it abuts every library cell.
B2.5 keeps the B2.4 drawing (the default, = `build(**B24)`). A B2.5 drawing with the gate contact in the middle
of the plate (`build(**B25_TRIAL)`) was 0.3 to 0.6 % faster in context and simpler (130 -> 126 on the vertex
count), but leaves pin A one on-grid landing instead of two; the user decided that pin access is worth more
(2026-12-02). The trial, for the record:
  * The poly contact sits on the plate in the middle of the cell (x = 1200, y = 1465), between the two
    output columns, instead of on a poly tab left of the first column: the four gates are fed from the
    centre (the two outer columns are 0.65 um of plate away instead of up to 1.46 um).
  * Pin A is a 340 x 340 nm li1 rectangle over that contact, on the met2 track x = 1200 with a landing on
    the met1 track y = 1295 (B2.4: a 330 x 590 nm pad at x = 240 with two landings).
  * The li1 bar that joins the two output columns is 170 nm tall, above the A pad (B2.4: 460 nm tall,
    lying on the poly plate).
  * Measured (DESIGN_NOTES.md): a third p-row drain contact or a second n-row one costs delay at the cell's
    loads (21 / 38 fF).

Against SkyWater: 8 transistors (stock 8), total W 7.58 um (stock 7.44 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MP0   pfet_01v8      d=Y      g=A      s=VPWR   W=1.255  L=0.15
    MN0   nfet_01v8_lvt  d=Y      g=A      s=VGND   W=0.64   L=0.15
    MP1   pfet_01v8      d=VPWR   g=A      s=Y      W=1.255  L=0.15
    MN1   nfet_01v8_lvt  d=VGND   g=A      s=Y      W=0.64   L=0.15
    MP2   pfet_01v8      d=Y      g=A      s=VPWR   W=1.255  L=0.15
    MN2   nfet_01v8_lvt  d=Y      g=A      s=VGND   W=0.64   L=0.15
    MP3   pfet_01v8      d=VPWR   g=A      s=Y      W=1.255  L=0.15
    MN3   nfet_01v8_lvt  d=VGND   g=A      s=Y      W=0.64   L=0.15

Generate it:  python python/inv_4.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

INV drive 4 redrawn for delay at about the stock input charge.

Four fingers per row on the stock 2.40 um footprint, sources at the two cell
edges and in the middle, the two drains shared by neighbouring fingers, as in
the stock cell:

    gates       A      A      A      A
    p row  VPWR    Y    VPWR    Y    VPWR
    n row  VGND    Y    VGND    Y    VGND

What differs from stock, and why:

  * PMOS fingers are 1.255 um instead of 1.12 um, the tallest the row allows.
    The pull-up is the slowest arc at every corner.
  * The NMOS fingers are narrower than stock (`wn`), which pays back the gate
    charge of the taller PMOS; the pull-down has the margin.
  * Each output column goes straight from its n-row drain to its p-row drain
    on li1, and one li1 bar between the rows joins the two columns. The stock
    cell takes the output around the right end of the cell.
  * The drain gaps (350 nm) are wider than the middle source gap (310 nm), so
    the drain contacts sit 90 nm from the gates. Each p-row drain has two
    contacts (stock: three) and each n-row drain one (stock: two): less
    output capacitance and A-Y coupling.
  * Every supply junction has three p-row and two n-row contacts (stock: 3, 2, 2
    and 2, 1, 1). At 600 ohm per P+ contact the PMOS source contacts are the
    largest parasitic resistance of the pull-up; the p-row supply straps are
    widened towards the gates.
  * The poly contact sits beside the left column under an li1 pad, and the four
    columns join through a 615 nm poly plate filling the space between the
    rows; a narrower plate measured slower (gate resistance).
  * Everything stays on li1. `supply_met1=2` adds met1 over the p-row supply
    straps (about 0.5% faster, 0.83 um2 of met1 inside the cell).

Every dimension is an argument so that neighbouring designs can be measured.
Dimensions are integer nm.
"""


from solfeda import CellBuilder

WIDTH = 2400
EDGE = 135                       # active to the cell edge: half the 0.27 um diffusion spacing
LENGTH = 150
N_BOTTOM = 370                   # stock; lvtn at y = 190 then encloses the n gates by 180 nm
P_FLOOR, P_TOP = 1840, 3095      # nwell edge + 180; row edge - 105 (half poly spacing) - 130 (endcap)
PAD_Y = 1465                     # poly contact centre: its top stays 110 nm below psdm at y = 1660


def spread(lo, hi, count, pitch=340):
    """Up to `count` contact centres from lo to hi on a 5 nm grid, at least `pitch` apart (one: the middle)."""
    while count > 1 and (hi - lo) < pitch * (count - 1):
        count -= 1
    if count == 1:
        return [(lo + hi) // 2 // 5 * 5]
    return [int(round((lo + (hi - lo) * i / (count - 1)) / 5)) * 5 for i in range(count)]


B24 = dict(a_mid=0, bar=(1190, 1650), a_pad=None, a_y=None, band=False)    # the B2.4 drawing: build(**B24)
# the B2.5 trial that the user declined (pin A: one on-grid landing): build(**B25_TRIAL)
B25_TRIAL = dict(a_mid=1, bar=(1720, 1890), a_pad=(1030, 1210, 1370, 1550), a_y=1465, band=True)


def build(name="sky130_fd_sc_hs__inv_4", *, wn=640, wp=1255, end=260, gd=350, p_drain=2, n_drain=1,
          p_src=3, n_src=2, plate=(1150, 1765), bar=(1190, 1650), y_pin="bar", ystrip=170,
          a_pad=None, supply_met1=0, strap_p=140, strap_n=0, a_mid=0, a_y=None, band=False):
    """Four-finger inverter. Sizes in nm.

    wn, wp     NMOS and PMOS finger widths
    end        active past each end gate
    gd         gap between the gates on each side of an output junction; the middle
               (source) gap takes what is left of the footprint
    p_drain, n_drain   licons on each output junction in the p and n rows
    p_src, n_src       licons on each supply junction in the p and n rows
    plate      (bottom, top) of the poly plate joining the four columns, kept 75 nm from both rows
    bar        (bottom, top) of the li1 bar joining the two output columns
    y_pin      where the single Y pin label sits: "bar" (middle of the bar), "p" or "n"
    ystrip     width of the li1 output columns
    a_pad      li1 pad over the poly contact; default from x = 135 to 170 nm short of the output
               column and from y = 1190 (170 nm above the ground strap) to 1780
    supply_met1  1 adds met1 over the supply straps, 2 over the p-row straps only
    a_mid      1 puts the poly contact (2: two contacts) between the output columns, under the
               output bar (which then belongs above it, e.g. bar=(1540, 1710)), at height a_y
               (default: 190 nm of licon.14 spacing above the n row)
    strap_p, strap_n   extra li1 width of the supply straps towards the gates, at most up to
               170 nm from the output columns
    """
    gs = WIDTH - 2 * EDGE - 2 * end - 4 * LENGTH - 2 * gd
    if gs < 270 or end < 260:
        raise ValueError(f"source gap {gs} nm or end {end} nm too small for a contact")
    if not 420 <= wn <= 900 or not 800 <= wp <= P_TOP - P_FLOOR:
        raise ValueError("wn must be 420..900 nm and wp 800..1255 nm")
    b = CellBuilder(name, width_nm=WIDTH, ports=("A", "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame()
    xs = [EDGE + end]
    for gap in (gd, gs, gd):
        xs.append(xs[-1] + LENGTH + gap)
    # contact centres of the five junctions: sources 50 nm from the end gates, the rest centred
    jx = [xs[0] - 50 - 85, xs[0] + LENGTH + gd // 2, xs[1] + LENGTH + gs // 2,
          xs[2] + LENGTH + gd // 2, xs[3] + LENGTH + 50 + 85]
    n_top, p_bottom = N_BOTTOM + wn, P_TOP - wp
    plate = (max(plate[0], n_top + 75), min(plate[1], p_bottom - 75))   # 75 nm poly to diffusion
    gaps = (end, gd, gs, gd, end)
    nets_p = ["VPWR", "Y", "VPWR", "Y", "VPWR"]
    nets_n = ["VGND", "Y", "VGND", "Y", "VGND"]
    for i, x in enumerate(xs):
        sd = (gaps[i] if i == 0 else gaps[i] // 2, gaps[i + 1] if i == 3 else gaps[i + 1] // 2)
        b.fet(f"MP{i}", "pfet_01v8", nets_p[i + 1], "A", nets_p[i], "VPB", x=x, y=p_bottom, w=wp,
              sd=sd, poly=(p_bottom - plate[0], 130))
        b.fet(f"MN{i}", "nfet_01v8_lvt", nets_n[i + 1], "A", nets_n[i], "VNB", x=x, y=N_BOTTOM, w=wn,
              sd=sd, poly=(130, plate[1] - n_top))
    b.rect("lvtn", 190, 190, WIDTH - 190, n_top + 190)
    b.rect("npc", 0, min(1230, a_y - 185) if band and a_mid else 1230, WIDTH, 1700)
    half = ystrip // 2
    if a_mid:
        a_y = n_top + 190 + 85 if a_y is None else a_y
        # A: contacts on the plate between the output columns, an li1 pad over them
        if a_pad is None:
            a_pad = (jx[1] + half + 170, a_y - 85, jx[3] - half - 170, a_y + 85)
        cxs = spread(a_pad[0] + 85 + 80, a_pad[2] - 85 - 80, a_mid)
        b.rect("poly", xs[0], plate[0], xs[3] + LENGTH, plate[1])
        for cx in cxs:
            if not band:           # B2.5 (band): the contact sits on the plate under one npc band, no extra shapes
                b.rect("poly", cx - 165, a_y - 135, cx + 165, a_y + 135)
                b.rect("npc", cx - 185, a_y - 185, cx + 185, 1230)
            b.cut("licon", cx, a_y)
        b.rect("li1", *a_pad)
        xm = cxs[len(cxs) // 2]
        b.pin("A", "li1", (xm - 85, a_y - 85, xm + 85, a_y + 85))
    else:
        if a_pad is None:
            a_pad = (135, 1190, jx[1] - half - 170, 1780)
        # A: poly plate across the columns, contact beside the left column under the li1 pad
        xa = a_pad[2] - 85
        b.rect("poly", xs[0], plate[0], xs[3] + LENGTH, plate[1])
        b.rect("poly", xa - 165, PAD_Y - 165, xs[0], PAD_Y + 165)
        b.cut("licon", xa, PAD_Y)
        b.rect("li1", *a_pad)
        b.pin("A", "li1", (xa - 85, PAD_Y - 85, xa + 85, PAD_Y + 85))
    # contact rows: licon.5c wants 60 nm of active above and below every outer contact
    n_lo, n_hi = N_BOTTOM + 60 + 85, n_top - 60 - 85
    p_lo, p_hi = p_bottom + 60 + 85, P_TOP - 60 - 85
    # supply straps stop 170 nm short of the A pad (left end) and of the output bar
    # (with the contact in the middle and band=True the end straps are clear of the bar and run full height)
    p_low_a = p_lo if (a_mid and band) else max(p_lo, (bar[1] if a_mid else a_pad[3]) + 170 + 165)
    p_low_bar = max(p_lo, bar[1] + 170 + 165)
    n_high_bar = min(n_hi, bar[0] - 170 - 165)
    for k in (0, 2, 4):
        x = jx[k]
        x0, x1 = (x - 85 - (70 if k == 0 else 0), x + 85 + (70 if k == 4 else 0))
        lim0 = jx[k - 1] + half + 170 if k else x0
        lim1 = jx[k + 1] - half - 170 if k < 4 else x1
        wide = {e: (max(lim0, min(x0, x - 85 - e)), min(lim1, max(x1, x + 85 + e))) for e in (strap_p, strap_n)}
        pys = spread(p_low_a if (k == 0 or (k == 4 and a_mid and band)) else p_low_bar, p_hi, p_src)
        under_pad = (k == 0) != bool(a_mid)       # the A pad lies over the n strap of this junction
        nys = spread(n_lo, min(n_high_bar, a_pad[1] - 170 - 165) if under_pad else n_high_bar, n_src)
        b.cuts("licon", [(x, y) for y in nys + pys])
        b.rect("li1", *wide[strap_n][:1], 85, wide[strap_n][1], nys[-1] + 165)
        b.rect("li1", wide[strap_p][0], pys[0] - 165, wide[strap_p][1], 3330 - 85)
        if supply_met1:
            b.cuts("mcon", [(x, y) for y in spread(pys[0], pys[-1], 3, 360)])
            b.rect("met1", x - 115, pys[0] - 145, x + 115, 3330)
        if supply_met1 == 1:
            b.cuts("mcon", [(x, y) for y in spread(nys[0], nys[-1], 2, 360)])
            b.rect("met1", x - 115, 0, x + 115, nys[-1] + 145)
    # Y: a column on each output junction from the n-row contacts to the p-row contacts, joined by a bar
    # the output columns end 170 nm below the li1 rail
    pdys = (spread(p_bottom + wp // 4, P_TOP - wp // 4, p_drain) if p_drain < 3
            else spread(p_lo, min(p_hi, 3330 - 85 - 170 - 165), 3))
    ndys = spread(n_lo, n_hi, n_drain) if n_drain > 1 else [n_hi]
    for k in (1, 3):
        x = jx[k]
        b.cuts("licon", [(x, y) for y in ndys + pdys])
        b.rect("li1", x - half, ndys[0] - 165, x + half, pdys[-1] + 165)
    b.rect("li1", jx[1] - half, bar[0], jx[3] + half, bar[1])
    if y_pin == "bar":
        xm = (jx[1] + jx[3]) // 2
        ym = (bar[0] + bar[1]) // 2
        at = (xm - 85, ym - 85, xm + 85, ym + 85)
    elif y_pin == "p":
        at = (jx[3] - 85, pdys[0] - 85, jx[3] + 85, pdys[0] + 85)
    else:
        at = (jx[3] - 85, ndys[-1] - 85, jx[3] + 85, ndys[-1] + 85)
    b.pin("Y", "li1", at)
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "inv_4", RELEASED)
