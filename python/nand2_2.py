"""sky130_fd_sc_hs__nand2_2 of sky130_faster B2.4: hand-drawn layout in place of SkyWater's, pins A and B grown in B2.4 for router pin access.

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
                end=None, nv=3, nyn=1, double=1, swap=1):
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
            strap(xk, [N0 + 130], 85, N0 + 130 + 165)
        else:
            if nyn == 1 or len(xk) == 1:
                xk = [(xk[0] + xk[-1]) // 10 * 5]
            mid = (xk[0] + xk[-1]) // 10 * 5
            b.cuts("licon", [(x, LEG_Y) for x in xk])
            b.cut("mcon", mid, LEG_Y)
            b.rect("li1", min(xk[0], mid) - 165, LEG_Y - 85, max(xk[-1], mid) + 165, LEG_Y + 85)
            legs.append(mid)
        # p row above the same junction: VPWR to the rail
        strap(columns_at(k), ys_v, ys_v[0] - 165, 3330 - 85)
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
    a = max(0, min(60, (jy - 210) // 2 // 5 * 5))
    bars = {"A": [], "B": []}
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


def build(name="sky130_fd_sc_hs__nand2_2", *, cols=4, wn=680, wp=1255, jy=270, jc=390, pin_access=True, **sizes):
    """Two 0.68 um NMOS stacks and two 1.255 um PMOS fingers per input.

    `sizes` are the other arguments of `alternating`. `pin_access=False` gives the cell of B1 to B2.3.
    """
    cell = alternating(name, width=WIDTH, cols=cols, wn=wn, wp=wp, jy=jy, jc=jc, **sizes)
    if not pin_access:
        return cell
    if (cols, wn, wp, jy, jc, sizes) != (4, 680, 1255, 270, 390, {}):
        raise ValueError("the pin-access additions are placed for the released drawing")
    b = CellBuilder.from_cell(cell)
    for rects in PIN_ACCESS.values():
        b.rects("li1", rects)
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "nand2_2", RELEASED)
