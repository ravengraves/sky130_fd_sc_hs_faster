"""sky130_fd_sc_hs__nand2_1 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, simplified in B2.5.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (3 sites, 1.44 x 3.33 um), so it abuts every library cell.
B2.5 (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * Pins A and B are plain li1 rectangles, 250 x 540 nm, centred on the met2 tracks x = 1200 and 240 and
    covering the met1 tracks y = 1295 and 1665: two on-grid landings each (B2.4: one, on 330 x 360 nm pads).
    The VPWR straps start 100 nm higher to keep 170 nm from the pads.
  * The li1 on the n-row Y junction is as wide as the end of the Y bar (250 nm) instead of a 170 nm strip
    that the bar passed by 80 nm: two corners fewer on Y and less resistance from the n-row output contacts.
  * The poly contacts sit 65 nm higher (y = 1450): 255 nm from the n row and 175 nm below psdm instead of
    the 190 nm licon.14 minimum, and nearer the wider PMOS gates.
  * Transistors and contact counts are those of B2.4. Measured alternatives that lost (DESIGN_NOTES.md): a
    second contact on the p-row Y junction (+2 % delay at 5 fF: it sits 50 nm from both gates), a wider
    junction between the columns (the supply contacts then sit 50 nm from the gates: +3.9 % input capacitance).

Against SkyWater: 4 transistors (stock 4), total W 3.99 um (stock 3.72 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=B      s=x0     W=0.74   L=0.15
    MP0   pfet_01v8      d=VPWR   g=B      s=Y      W=1.255  L=0.15
    MN1   nfet_01v8_lvt  d=x0     g=A      s=Y      W=0.74   L=0.15
    MP1   pfet_01v8      d=Y      g=A      s=VPWR   W=1.255  L=0.15

Generate it:  python python/nand2_1.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

NAND2 drive 1 redrawn for delay at the stock input charge.

Two straight columns, B then A, on the stock three sites:

    n row:  VGND | B | . | A | Y
    p row:  VPWR | B | Y | A | VPWR

The stock cell already shares bare diffusion between the series NMOS. What
changes is the PMOS, which takes the full row height (1.255 um against 1.12),
one contact instead of three on the p-row output junction, more room between
the supply contacts and the gates, and a narrower NMOS to hold the input
charge. All routing is li1 and the pins sit where the stock pins are.
Dimensions are integer nm.
"""


from solfeda import CellBuilder
from solfeda.process.sky130.columns import Columns

WIDTH = 1440
N0 = 370      # n-active bottom: lvtn starts at 190 and must pass an n gate by 180
P1 = 3095     # p-active top: the poly endcap then ends 105 from the row edge
PAD_Y = 1385  # poly contact row, as in the stock cell
PIN_Y = 1295  # met1 track of the A and B pin boxes
TRACKS = (1295, 1665, 2035, 2405)  # met1 tracks the Y strip crosses


def packed(lo, hi, count=None):
    """Licon centres from lo upward at the 340 nm minimum pitch, at most `count`, none past hi."""
    ys = list(range(lo, hi + 1, 340))
    return ys[:count] if count else ys


def spread(lo, hi, count=3):
    """`count` licon centres evenly spaced from lo to hi."""
    if count == 1:
        return [(lo + hi) // 10 * 5]
    return [lo + round(k * (hi - lo) / (count - 1) / 5) * 5 for k in range(count)]


# the B2.4 drawing: build(**B24)
B24 = dict(pad_top=None, y_flush=False, pad_w=None, pad_bottom=PIN_Y - 85 - 20, pad_y=PAD_Y, n_top_cut=None)


def build(name="sky130_fd_sc_hs__nand2_1", *, wn=740, wp=1255, jy=270, enc=40, ny=1, nv=3, nn=2, nyn=2,
          pad_top=1750, y_flush="wide", pad_bottom=PIN_Y - 85, pad_w=250, pad_y=1450, n_top_cut=None):
    """Sizes in nm. B2.5 by default; `build(**B24)` gives the B2.4 cell.

    jy   junction between the two columns (Y on the p row, bare on the n row)
    enc  active past the end contacts; the gate-to-contact spacing takes the room left
    ny   licons on the p-row Y junction; nv on each VPWR junction
    nn   licons on the VGND junction; nyn on the n-row Y junction
    pad_top   top of the li1 pads of A and B; 1750 covers the met1 track y = 1665 beside 1295
              (None: the top of the poly pad, as B2.4). The VPWR straps start 170 nm above the pads.
    pad_y     centre of the poly contacts (B2.4: 1385, 190 nm above the n row, the licon.14 minimum)
    n_top_cut  y of the upper contact on the VGND junction (default: 340 nm above the lower one)
    pad_w     width of those pads, centred on the met2 tracks x = 240 and 1200 (None: B2.4's 330 nm, off centre)
    pad_bottom  bottom of those pads (B2.5: 1210, the lower edge of a landing on the track y = 1295)
    y_flush   "wide" (B2.5): the li1 on the n-row Y junction is as wide as the end of the Y bar, 250 nm,
              so the Y shape has two corners fewer and the bar keeps its landing on the track y = 925;
              True: the bar sits 80 nm higher and ends flush with a 170 nm strip instead;
              False: B2.4's 170 nm strip with the bar passing it by 80 nm
    """
    b = CellBuilder(name, width_nm=WIDTH, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame(implants=False)
    mid = WIDTH // 2
    end = (WIDTH - 270 - 300 - jy) // 2 // 5 * 5
    gl = end - 170 - enc
    xs = [mid - jy // 2 - 150, mid + jy // 2]
    p0 = P1 - wp
    c = Columns(b, xs=xs, n=(N0, wn), p=(p0, wp))
    c.diffusion("n", left=end, right=end)
    c.diffusion("p", left=end, right=end)
    c.implants()
    b.rect("npc", 0, pad_y - 85 - 100, WIDTH, pad_y + 85 + 100)   # the contact row is 130 below the default one
    for i, (gate, n_nets, p_nets) in enumerate((("B", ("VGND", "x0"), ("VPWR", "Y")),
                                                ("A", ("x0", "Y"), ("Y", "VPWR")))):
        c.column(i, y1=P1 + 130)
        c.fet("n", i, f"MN{i}", n_nets[0], gate, n_nets[1])
        c.fet("p", i, f"MP{i}", p_nets[0], gate, p_nets[1])
    # A licon with under 60 nm of active outside it needs 60 nm above and below (licon.5c).
    edge = 125 if enc >= 60 else 145
    x_end = (xs[0] - gl - 85, xs[1] + 150 + gl + 85)
    top = N0 + wn

    # n row: ground at the left end, Y at the right end, nothing on the stack node
    ground = packed(N0 + edge, top - edge, nn)
    if n_top_cut and len(ground) == 2:
        ground[1] = n_top_cut           # the upper ground contact, away from the 170 nm licon spacing
    c.strip("n", 0, ground, rail=True, x=x_end[0])
    yn = packed(N0 + edge, top - edge, nyn)
    bar = (yn[-1] - 85, yn[-1] + 85)
    if y_flush == "wide":
        b.cuts("licon", [(x_end[1], y) for y in yn])
        b.rect("li1", x_end[1] - 85, yn[0] - 165, x_end[1] + 165, bar[1])
        b.rect("li1", mid - 85, bar[0], x_end[1] + 165, bar[1])
    elif y_flush:
        # the bar sits 80 nm higher and ends flush with the strip: the top licon has its 80 nm of li1 above and below
        bar = (bar[0] + 80, bar[1] + 80)
        c.strip("n", 2, yn, x=x_end[1], y1=bar[1])
        b.rect("li1", mid - 85, bar[0], x_end[1] + 85, bar[1])
    else:
        c.strip("n", 2, yn, x=x_end[1], y1=bar[1])
        b.rect("li1", mid - 85, bar[0], x_end[1] + 165, bar[1])

    # p row: one Y strip in the middle running down to the bar, supply strips to the rail
    ys = spread(p0 + 125, P1 - 125, 3)
    yp = [ys[1]] if ny == 1 else spread(p0 + 125, P1 + 235 - 85 - 170 - 165, ny)
    c.strip("p", 1, yp, y0=bar[0], y1=max(yp[-1] + 165, TRACKS[-1] + 85))
    for y in TRACKS:
        b.pin("Y", "li1", (mid - 85, y - 85, mid + 85, y + 85))
    low = p0 + edge if pad_top is None else max(p0 + edge, pad_top + 170 + 80 + 85)
    for x in x_end:
        c.strip("p", 0, spread(low, P1 - edge, nv), rail=True, x=x)

    # gate contacts outside each column, on the stock pin positions
    for i, x in ((0, 240), (1, WIDTH - 240)):
        box = c.pad(i, dx=x - c.cx(i), y=pad_y)
        ptop = box[3] if pad_top is None else pad_top
        if pad_w is None:
            b.rect("li1", x - 135, pad_bottom, x + 195 if i == 0 else x + 135, ptop)
            b.rect("li1", x - 195 if i else x - 135, pad_bottom, x + 135, ptop)
        else:
            b.rect("li1", x - pad_w // 2, pad_bottom, x + pad_w - pad_w // 2, ptop)
        b.pin("BA"[i], "li1", (x - 85, PIN_Y - 85, x + 85, PIN_Y + 85))
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "nand2_1", RELEASED)
