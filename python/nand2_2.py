"""sky130_fd_sc_hs__nand2_2 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, inputs re-drawn on the routing grid in B2.5.

B2.5 cleanup (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS). The cell is
not faster on every arc; the changes are for router access, simplicity and one redundant contact:
  * Inputs A and B are plain U shapes on the routing grid: a bar on a met1 track with one leg per contact, the
    first A leg and the last B stub widened to rectangles that reach the outer met2 tracks (x = 240 and 2160).
    On-grid via landings: A 3 (B2.4: 1), B 3 (B2.4: 1); met2 tracks 2 each (1 each); via positions A 1,260
    (644), B 985 (1,013). B2.4's stubs with heads and its added access pads are gone (175 -> 169 on the vertex
    count, 33 -> 30 bends of poly + li1).
  * The VGND junction beside B (the one the A bar does not reach) has two contacts instead of one, 205 nm apart:
    the falling output is 0.2 to 0.5 % faster and that supply junction is no longer a single cut.
  * Cost in context (nand2_2 driver, 11.1 / 19.3 fF, five corners): slowest arc -0.26 to +0.10 %, mean over the
    arcs -0.02 to -0.13 %, single rising arcs up to +0.16 % (the inputs carry a little more li1).
  * Transistors, the output, the supply straps on the p row and the gate contacts are B2.4's.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (5 sites, 2.4 x 3.33 um), so it abuts every library cell.
B2.4 adds li1 to pins A and B for router pin access (the `pin_access=True` default; PIN_ACCESS below):
legal via positions A 644, B 1,013 (B2.3: 92, 59; SkyWater's nand2_2: 459, 1,485); Y is on met1.
`pin_access=False` rebuilds the B2.3 cell byte for byte.

Against SkyWater: 8 transistors (stock 8), total W 7.74 um (stock 7.44 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=A      s=x0     W=0.68   L=0.15
    MP0   pfet_01v8      d=VPWR   g=A      s=Y      W=1.255  L=0.15
    MN1   nfet_01v8_lvt  d=x0     g=B      s=Y      W=0.68   L=0.15
    MP1   pfet_01v8      d=Y      g=B      s=VPWR   W=1.255  L=0.15
    MN2   nfet_01v8_lvt  d=Y      g=A      s=x1     W=0.68   L=0.15
    MP2   pfet_01v8      d=VPWR   g=A      s=Y      W=1.255  L=0.15
    MN3   nfet_01v8_lvt  d=x1     g=B      s=VGND   W=0.68   L=0.15
    MP3   pfet_01v8      d=Y      g=B      s=VPWR   W=1.255  L=0.15

Generate it:  python python/nand2_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

NAND2 drive 2 redrawn for delay at the stock input charge.

The stock cell puts both B fingers on the left and both A fingers on the right,
so the node between the series NMOS is three contacted junctions strapped on
li1 across the cell, and the B input, next to ground in both stacks, has the
slowest arc. Here the four columns alternate A, B, A, B:

    n row:  VGND | A | . | B | Y | A | . | B | VGND
    p row:  VPWR | A | Y | B | VPWR | A | Y | B | VPWR

The series node is bare shared diffusion, each input is next to Y in one stack
and next to ground in the other, and no supply or output junction is shared by
two fingers of the same input. The PMOS takes the full row height. A and B run
on li1 bars on the two met1 tracks between the rows and Y is a met1 bar over
the p row with one leg down to the n-row output junction. The drawing is
`alternating` below (the 17-site hand nand2_8 used it too). Dimensions are integer nm.

The alternating drawing:

NAND2 drawn as alternating columns with bare series nodes, for any even number of columns.

Every column carries one NMOS and one PMOS finger and the columns alternate
between the two inputs:

    gates      A   B   A   B   A   B  ...
    n row  VGND  .   Y   .  VGND .   Y  ...
    p row  VPWR  Y  VPWR Y  VPWR Y  VPWR ...

The node between the series NMOS is bare shared diffusion inside each stack.
Each input is next to the output in one stack and next to ground in the
following one, and no supply or output junction is shared by two fingers of the
same input. Supply junctions that are wide enough carry two columns of contacts.

One input runs on an li1 bar on the met1 track just above the n row and the
other on one just below the p row, each with a stub to a poly contact on every
column. Y is on met1: a bar over the p row that lands on every p-row output
junction, with one leg down to each n-row output junction.
`nand2_2.py` and `nand2_8.py` call `alternating` with their footprint and sizes.
Dimensions are integer nm.
"""
from solfeda import CellBuilder
from solfeda.process.sky130.columns import Columns

N0 = 370       # n-active bottom: lvtn starts at 190 and must pass an n gate by 180
P1 = 3095      # highest p-active top: the poly endcap then ends 105 from the row edge
ROW_B = 1515   # upper poly contact row; its licons stay 60 inside nsdm
BAR_A = 925    # met1 track of the A bar
BAR_B = 1665   # met1 track of the B bar
BAR_Y = 2405   # met1 track of the output bar
LEG_Y = 555    # met1 track of the n-row output landings


def spread(lo, hi, count):
    """`count` licon centres evenly spaced from lo to hi."""
    if count == 1:
        return [(lo + hi) // 10 * 5]
    return [lo + round(k * (hi - lo) / (count - 1) / 5) * 5 for k in range(count)]


def contact_columns(left, right, *, outer=None, double=True):
    """Licon centre x positions on a junction between gate edges `left` and `right`.

    Two columns when 610 nm fits them 50 nm from each gate, else one in the middle.
    For an end junction pass the gate edge as `left` or `right` and the active edge
    as `outer`: the outer column keeps 60 nm of active outside it.
    """
    if outer is not None:
        gate, sign = (right, -1) if left is None else (left, 1)
        room = abs(outer - gate)
        if double and room >= 50 + 170 + 170 + 170 + 60:
            g = min((room - 570) // 2 // 5 * 5 + 50, 90)
            return sorted((gate + sign * (g + 85), outer - sign * (60 + 85)))
        return [outer - sign * (60 + 85)]
    room = right - left
    if double and room >= 610:
        g = (room - 510) // 2 // 5 * 5
        return [left + g + 85, right - g - 85]
    return [(left + right) // 2]


def alternating(name, *, width, cols, wn, wp, p1=P1, jy=300, jc=None, jb=None,
                end=None, nv=3, nyn=1, double=1, swap=1, style="b24", a_track=True, b_track=True, ng=2, fat=True, vfull=True,
                vg2=False, b_low=0, ng_pitch=340):
    """Draw a NAND2 of `cols` alternating columns on a cell `width` nm wide. Sizes in nm.

    cols  poly columns, alternating between the inputs; two columns make one series stack
    jy    junction inside a stack (Y on the p row, bare on the n row)
    jc    junction with Y on the n row and VPWR on the p row
    jb    junction with VGND on the n row and VPWR on the p row
    end   active past the two end gates
    Widths left as None share the room the cell has left.
    nv    licons in each column of VPWR contacts
    nyn   licons on each n-row Y junction: 1 in the middle or 2 beside the gates
    double  0 keeps every junction to one column of contacts
    swap  1 starts with an A column: B is next to Y in the first stack and A in the second
    style "b24": the B2.4 li1 of the inputs (stubs with heads); "b25": plain legs and bars, see `build`
    a_track, b_track  (b25) run the A bar left to the met2 track x = 240 and the B bar right to the last track
    ng    (b25) licons on a VGND junction whose strap is clear of the A bar (the others keep one)
    vg2   (b24) a second licon on the last VGND junction, which the A island does not reach
    ng_pitch  pitch of the two licons of such a junction: 340 is the minimum (170 nm between them); 375 is the
          most that leaves the strap 170 nm below the B stub when `b_low` = 140
    b_low (b25) nm by which the last B stub starts lower: 140 puts the met1 track y = 1295 inside it
    vfull (b25) the VPWR strap left of the B bar spreads its contacts over the whole junction
    fat   (b25) the first A leg and the last B stub are rectangles out to the ends of their bars (the pin
          landings on the outer met2 tracks), so each input is a plain U: fewer corners, more via positions;
          "a" or "b": only that input's
    """
    b = CellBuilder(name, width_nm=width, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame(implants=False)
    n_top, p0 = N0 + wn, p1 - wp
    row_a = n_top + 190 + 85          # lower poly contact row, 190 above the n-active
    # The A stubs end 80 nm past their licon, or flush under a wider head when that would reach the B bar.
    flat = row_a + 165 > BAR_B - 85 - 170
    if row_a + 85 > BAR_B - 85 - 170:
        raise ValueError("n-active too tall: the A contacts would reach the B bar")
    if p0 - 125 < ROW_B + 85 + 110 or p0 < BAR_B + 85:
        raise ValueError("p-active too low for the upper gate contact row")
    kinds = ["y" if k % 2 else ("c" if k % 4 == 2 else "b") for k in range(1, cols)]
    fixed = dict(y=jy, c=jc, b=jb)
    room = width - 270 - 150 * cols - sum(fixed[t] for t in kinds if fixed[t] is not None)
    if end is not None:
        room -= 2 * end
    free = [t for t in kinds if fixed[t] is None] + ([] if end is not None else ["end", "end"])
    share = room // len(free) // 10 * 10 if free else 0
    widths = [fixed[t] if fixed[t] is not None else share for t in kinds]
    end = share if end is None else end
    span = 2 * end + 150 * cols + sum(widths)
    if span > width - 270 or min(widths) < 270 or end < 280:
        raise ValueError(f"junctions {sorted(set(widths))}, ends {end}: {span} nm of {width - 270}")
    x = (width - span) // 2 // 5 * 5 + end
    xs = []
    for i in range(cols):
        xs.append(x)
        x += 150 + (widths[i] if i < cols - 1 else 0)
    c = Columns(b, xs=xs, n=(N0, wn), p=(p0, wp))
    c.diffusion("n", left=end, right=end)
    c.diffusion("p", left=end, right=end)
    w = width
    b.rect("nsdm", 0, -190, w, 1660)
    b.rect("psdm", 0, ROW_B + 85 + 110, w, 3330 + 190)
    b.rect("npc", 0, row_a - 85 - 100, w, ROW_B + 85 + 100)
    b.rect("lvtn", 190, 190, w - 190, n_top + 180)

    gates = [("AB" if swap else "BA")[i % 2] for i in range(cols)]
    n_nets = [f"x{k // 2}" if k % 2 else ("Y" if k % 4 == 2 else "VGND") for k in range(cols + 1)]
    p_nets = ["Y" if k % 2 else "VPWR" for k in range(cols + 1)]
    for i, gate in enumerate(gates):
        c.column(i)
        c.fet("n", i, f"MN{i}", n_nets[i], gate, n_nets[i + 1])
        c.fet("p", i, f"MP{i}", p_nets[i], gate, p_nets[i + 1])

    # x of every poly contact (left column of a stack: the pad reaches left; right column: right)
    a = max(0, min(60, (jy - 210) // 2 // 5 * 5))
    contact_x = [xs[i] - (120 - a) + 135 if i % 2 == 0 else xs[i] + 150 + (120 - a) - 135 for i in range(cols)]
    ax = [x for x, g in zip(contact_x, gates) if g == "A"]
    bx = [x for x, g in zip(contact_x, gates) if g == "B"]
    # (b25) x range of the A bar: from its first leg, or from a landing on the met2 track x = 240, to its last leg
    # (165 nm past the last contact: that leg is as wide as a contact head, because it ends under the B bar)
    a_span = (min(ax[0] - 85, 240 - 85) if a_track else ax[0] - 85, ax[-1] + 165) if style == "b25" else (0, 0)

    def columns_at(k):
        if k == 0:
            return contact_columns(None, xs[0], outer=xs[0] - end, double=double)
        if k == cols:
            return contact_columns(xs[-1] + 150, None, outer=xs[-1] + 150 + end, double=double)
        return contact_columns(xs[k - 1] + 150, xs[k], double=double)

    def strap(columns, ys, y_from, y_to):
        """Licons at each column and y under one li1 shape from y_from to y_to."""
        b.cuts("licon", [(x, y) for x in columns for y in ys])
        b.rect("li1", columns[0] - 85, y_from, columns[-1] + 85, y_to)

    # n row: one row of contacts below the A bar; ground to the rail, Y to a met1 leg
    legs = []
    ys_v = spread(max(p0 + 125, BAR_B + 85 + 170 + 165), p1 - 125, nv)
    lands = []
    for k in range(0, cols + 1, 2):
        xk = columns_at(k)
        if n_nets[k] == "VGND":
            # (b25) a second contact where the strap does not have to stop under the A bar
            clear = style == "b25" and (xk[0] - 85 - 170 >= a_span[1] or xk[-1] + 85 + 170 <= a_span[0])
            # (phase 2 trial, B2.4 style, `vg2`) a second contact on the last VGND junction, which the A island
            # does not reach
            clear = clear or (style == "b24" and vg2 and k == cols)
            ys_g = ([N0 + 130, N0 + 130 + ng_pitch] if clear and ng == 2 and N0 + 130 + ng_pitch + 85 + 60 <= n_top
                    else [N0 + 130])
            strap(xk, ys_g, 85, ys_g[-1] + 165)
        else:
            if nyn == 1 or len(xk) == 1:
                xk = [(xk[0] + xk[-1]) // 10 * 5]
            mid = (xk[0] + xk[-1]) // 10 * 5
            b.cuts("licon", [(x, LEG_Y) for x in xk])
            b.cut("mcon", mid, LEG_Y)
            b.rect("li1", min(xk[0], mid) - 165, LEG_Y - 85, max(xk[-1], mid) + 165, LEG_Y + 85)
            legs.append(mid)
        # p row above the same junction: VPWR to the rail
        cols_v = columns_at(k)
        if style == "b25" and vfull and cols_v[-1] + 85 + 170 <= bx[0] - 85:
            # a VPWR strap left of the B bar need not stop above it: its contacts spread over the whole junction
            ys_f = spread(p0 + 125, p1 - 125, nv)
            strap(cols_v, ys_f, ys_f[0] - 165, 3330 - 85)
        else:
            strap(cols_v, ys_v, ys_v[0] - 165, 3330 - 85)
    # p row: one licon under the output bar on each Y junction
    for k in range(1, cols, 2):
        x = c.sx(k)
        b.cut("licon", x, BAR_Y)
        b.cut("mcon", x, BAR_Y)
        b.rect("li1", x - 85, BAR_Y - 165, x + 85, BAR_Y + 165)
        lands.append(x)
    bar = (min(lands[0], legs[0]) - 145, BAR_Y - 115, max(lands[-1], legs[-1]) + 145, BAR_Y + 115)
    b.rect("met1", *bar)
    b.pin("Y", "met1", bar)
    for x in legs:
        b.rect("met1", x - 115, LEG_Y - 145, x + 115, BAR_Y + 115)

    # gates: a poly contact on every column, pushed away from its stack partner
    bars = {"A": [], "B": []}
    if style == "b25":
        for i, gate in enumerate(gates):
            row = ROW_B if gate == "B" else row_a
            x0, x1 = (xs[i] - (120 - a), xs[i] + 150 + a) if i % 2 == 0 else (xs[i] - a, xs[i] + 150 + (120 - a))
            b.rect("poly", x0, row - 165, x1, row + 165)
            b.cut("licon", contact_x[i], row)
        # A: a bar on its met1 track over the n row with one leg up to each contact. A leg left of the B bar
        # passes its contact by 80 nm; a leg under the B bar ends at the contact and is 330 nm wide instead.
        b_left = bx[0] - 85
        for k, x in enumerate(ax):
            if k == 0 and a_track and fat in (True, 1, "a"):
                # one rectangle from the track landing to the contact: the bar and this leg make a plain corner
                b.rect("li1", a_span[0], BAR_A + 85, x + 85, row_a + 85 + (80 if x + 85 + 170 <= b_left else 0))
            elif x + 85 + 170 <= b_left:
                b.rect("li1", x - 85, BAR_A + 85, x + 85, row_a + 85 + 80)
            else:
                b.rect("li1", x - 165, BAR_A + 85, x + 165, row_a + 85)
        b.rect("li1", a_span[0], BAR_A - 85, a_span[1], BAR_A + 85)
        # B: a bar on its met1 track below the p row with one stub down to each contact
        last = 240 + 480 * ((width - 240 - 85 - 85) // 480)
        b_span = (bx[0] - 85, max(bx[-1] + 85, last + 85) if b_track else bx[-1] + 85)
        for k, x in enumerate(bx):
            if k == len(bx) - 1 and b_track and fat in (True, 1, "b"):
                # the last stub is one rectangle out to the end of the bar; `b_low` nm lower it also covers the
                # met1 track below the bar's (a second met1 track for B, as the B2.4 pin has)
                b.rect("li1", x - 85, ROW_B - 165 - b_low, b_span[1], BAR_B - 85)
            else:
                b.rect("li1", x - 85, ROW_B - 165, x + 85, BAR_B - 85)
        b.rect("li1", b_span[0], BAR_B - 85, b_span[1], BAR_B + 85)
        for net, y, (x0, x1) in (("A", BAR_A, a_span), ("B", BAR_B, b_span)):
            for x in range(240, width, 480):
                if x0 <= x - 85 and x + 85 <= x1 and all(abs(x - leg) >= 115 + 140 + 160 for leg in legs):
                    b.pin(net, "li1", (x - 85, y - 85, x + 85, y + 85))
        return b.build()
    for i, gate in enumerate(gates):
        row = ROW_B if gate == "B" else row_a
        if i % 2 == 0:   # left column of its stack: the pad reaches left
            x0, x1 = xs[i] - (120 - a), xs[i] + 150 + a
            x = x0 + 135
        else:
            x0, x1 = xs[i] - a, xs[i] + 150 + (120 - a)
            x = x1 - 135
        b.rect("poly", x0, row - 165, x1, row + 165)
        b.cut("licon", x, row)
        if gate == "A" and flat:
            b.rect("li1", x - 85, BAR_A + 85, x + 85, row + 85)
            b.rect("li1", x - 165, row - 85, x + 165, row + 85)
        elif gate == "A":
            b.rect("li1", x - 85, BAR_A + 85, x + 85, row + 165)
        else:
            b.rect("li1", x - 85, row - 165, x + 85, BAR_B - 85)
        bars[gate].append(x)
    for net, y in (("A", BAR_A), ("B", BAR_B)):
        x0, x1 = bars[net][0] - 85, bars[net][-1] + 85
        b.rect("li1", x0, y - 85, x1, y + 85)
        # pin boxes on the 480 nm track grid, clear of the met1 legs
        for x in range(240, width, 480):
            if x0 <= x - 85 and x + 85 <= x1 and all(abs(x - leg) >= 115 + 140 + 145 for leg in legs):
                b.pin(net, "li1", (x - 85, y - 85, x + 85, y + 85))
    return b.build()


WIDTH = 2400


# Pin access (B2.4): li1 added to the A and B islands where a router's met1 landing clears the Y met1 (the leg
# down the middle and the bar over the p row). A: between its left stub and B's left pad, 170 nm from that pad.
# B: its right pad widened to 170 nm from A's right pad and towards the cell edge, between the rows.
PIN_ACCESS = {"A": [(565, 1010, 705, 1410)], "B": [(1775, 1180, 2175, 1750)]}


B24 = dict(style="b24", pin_access=True)     # the B2.4 drawing: build(**B24)


# the B2.5 drawing's options of `alternating` (the default of `build`)
B25 = dict(ng=2, vfull=False, b_low=140, ng_pitch=375)


def build(name="sky130_fd_sc_hs__nand2_2", *, cols=4, wn=680, wp=1255, jy=270, jc=390, pin_access=False,
          style="b25", **sizes):
    """Two 0.68 um NMOS stacks and two 1.255 um PMOS fingers per input.

    `sizes` are the other arguments of `alternating`. The default is the B2.5 cleanup drawing (`style="b25"` with
    the options `B25`); `build(**B24)` is the B2.4 cell and `build(style="b24", pin_access=False)` the cell of B1
    to B2.3.
    """
    if style == "b25":
        sizes = {**B25, **sizes}
    cell = alternating(name, width=WIDTH, cols=cols, wn=wn, wp=wp, jy=jy, jc=jc, style=style, **sizes)
    if not pin_access:
        return cell
    if (cols, wn, wp, jy, jc, {k: v for k, v in sizes.items() if k != "vg2"}, style) != (4, 680, 1255, 270, 390, {}, "b24"):
        raise ValueError("the pin-access additions are placed for the released drawing")
    b = CellBuilder.from_cell(cell)
    for rects in PIN_ACCESS.values():
        b.rects("li1", rects)
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "nand2_2", RELEASED)
