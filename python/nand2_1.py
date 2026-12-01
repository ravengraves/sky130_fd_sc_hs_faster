"""sky130_fd_sc_hs__nand2_1 of sky130_faster B2.3: hand-drawn layout in place of SkyWater's.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (3 sites, 1.44 x 3.33 um), so it abuts every library cell.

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


def build(name="sky130_fd_sc_hs__nand2_1", *, wn=740, wp=1255, jy=270, enc=40, ny=1, nv=3, nn=2, nyn=2):
    """Sizes in nm.

    jy   junction between the two columns (Y on the p row, bare on the n row)
    enc  active past the end contacts; the gate-to-contact spacing takes the room left
    ny   licons on the p-row Y junction; nv on each VPWR junction
    nn   licons on the VGND junction; nyn on the n-row Y junction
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
    b.rect("npc", 0, PAD_Y - 85 - 100, WIDTH, PAD_Y + 85 + 100)   # the contact row is 130 below the default one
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
    c.strip("n", 0, packed(N0 + edge, top - edge, nn), rail=True, x=x_end[0])
    yn = packed(N0 + edge, top - edge, nyn)
    bar = (yn[-1] - 85, yn[-1] + 85)
    c.strip("n", 2, yn, x=x_end[1], y1=bar[1])
    b.rect("li1", mid - 85, bar[0], x_end[1] + 165, bar[1])

    # p row: one Y strip in the middle running down to the bar, supply strips to the rail
    ys = spread(p0 + 125, P1 - 125, 3)
    yp = [ys[1]] if ny == 1 else spread(p0 + 125, P1 + 235 - 85 - 170 - 165, ny)
    c.strip("p", 1, yp, y0=bar[0], y1=max(yp[-1] + 165, TRACKS[-1] + 85))
    for y in TRACKS:
        b.pin("Y", "li1", (mid - 85, y - 85, mid + 85, y + 85))
    for x in x_end:
        c.strip("p", 0, spread(p0 + edge, P1 - edge, nv), rail=True, x=x)

    # gate contacts outside each column, on the stock pin positions
    for i, x in ((0, 240), (1, WIDTH - 240)):
        box = c.pad(i, dx=x - c.cx(i), y=PAD_Y)
        b.rect("li1", x - 135, PIN_Y - 85 - 20, x + 195 if i == 0 else x + 135, box[3])
        b.rect("li1", x - 195 if i else x - 135, PIN_Y - 85 - 20, x + 135, box[3])
        b.pin("BA"[i], "li1", (x - 85, PIN_Y - 85, x + 85, PIN_Y + 85))
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "nand2_1", RELEASED)
