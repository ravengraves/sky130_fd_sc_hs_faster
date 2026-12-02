"""Wide NAND2 (drive 12, 16 and up): the nand2_8 columns on a long cell with every pin on met1.

The transistors are those of the shrunk nand2_8 (`nand2_8.py`): alternating
A/B columns, one NMOS and one PMOS finger per column, a bare series node inside each stack.

    gates      A   B   A   B   A   B  ...
    n row  VGND  .   Y   .  VGND .   Y  ...
    p row  VPWR  Y  VPWR Y  VPWR Y  VPWR ...

What changes is the wiring, because the cell is two to four times as long:

* Inputs. In nand2_8 each input is an li1 bar (12.8 ohm per square, 170 nm wide) with a pin box on
  every routing track. On a 14 um cell that bar is about 1 kohm from end to end, and a route that
  lands on one end charges 40 fF of gate through it. Here each input also has a met1 trunk over its
  li1 bar, joined by an mcon at every gate contact, and the trunk is the pin. The trunk is a few
  ohms long, so the delay does not depend on where the router lands.
* Output. nand2_8 runs a met1 leg from every n-row output junction to the met1 bar over the p row,
  and those legs cut the tracks the trunks need. Here the n-row junctions share a second met1 bar
  over the n row, and only `legs` of them (default 2, the outermost) keep a leg between the bars.
  The trunks run between the legs; the columns outside them are fed by the li1 bars.
* The n-row output contacts sit at y = 540 instead of 555 and the bar over them is 140 nm wide
  between its mcon landings. A via1 pad (260 nm tall) centred on the A track then keeps 140 nm to
  the landings, and the A trunk couples less to the output.

Measured on the 28-column cell with the `uniform` profile (SS -40 C, 60 ps, 20 fF, slowest arc):

    li1 pins (trunk=0), route lands anywhere (expectation)   95.7 ps    A 39.5 fF, B 39.1 fF
    li1 pins, one landing in the middle of the bars          93.1 ps
    li1 pins, one landing at the end of the bars            100.6 ps
    met1 trunks, 230 nm output bar over the n row            92.5 ps    A 42.1 fF, B 40.3 fF
    the same with the pin cut to 290 nm at the trunk's end   92.6 ps
    met1 trunks, 140 nm output bar (the default)             91.9 ps    A 41.5 fF, B 40.3 fF

Tried and left out: 140 nm trunks (0.3 fF and 0.2 ps), two licons on each p-row Y junction
(+2.4 ps), four legs (+2.6 ps: they split each trunk into three pins) and 520 nm NMOS (9.7 ps
faster at 200 fF, 1.3 ps slower at 20 fF, 2.5 % more input charge; `wn` is there for it).

`trunk=0` draws the nand2_8 wiring (li1 pins, a leg at every junction), exactly the nand2_8 drawing. Dimensions are integer nm.

Used by nand2_12.py and nand2_16.py (sky130_faster B2.5).
"""
from solfeda import CellBuilder
from solfeda.process.sky130.columns import Columns

N0 = 370       # n-active bottom: lvtn starts at 190 and must pass an n gate by 180
P1 = 3095      # highest p-active top: the poly endcap then ends 105 from the row edge
ROW_B = 1665   # B poly contact row, under the B bar
BAR_A = 925    # met1 track of the A bar and trunk
BAR_B = 1665   # met1 track of the B bar and trunk
BAR_Y = 2405   # met1 track of the output bar over the p row
LEG_Y = 555    # n-row output landings of the nand2_8 wiring (trunk=0)
LEG_N = 540    # n-row output contacts and bar with trunks: 155 nm below the A trunk
PIN = (68, 16)  # met1 pin purpose


def spread(lo, hi, count):
    """`count` licon centres evenly spaced from lo to hi."""
    if count == 1:
        return [(lo + hi) // 10 * 5]
    return [lo + round(k * (hi - lo) / (count - 1) / 5) * 5 for k in range(count)]


def contact_columns(left, right, *, outer=None, double=True):
    """Licon centre x positions on a junction between gate edges `left` and `right`."""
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


def wide(name, *, width, cols, wn=475, wp=1090, p1=P1, jy=300, jc=360, jb=360, end=285, nv=3, nyn=1,
         nyp=1, double=1, swap=1, pad_in=60, pad_keep=(), row_b=ROW_B, bar_b=BAR_B, min_end=280, trunk=1, legs=2,
         leg_n=None, trunk_w=230, low_w=140, pin_spot=None):
    """Draw a NAND2 of `cols` alternating columns on a cell `width` nm wide. Sizes in nm.

    cols  poly columns, alternating between the inputs; two columns make one series stack
    wn, wp  finger widths; jy, jc, jb, end, nv, nyn, double, swap, pad_in, row_b, bar_b as in
          `nand2_8.alternating` (the defaults are the accepted 15-site nand2_8)
    nyp   licons on each p-row Y junction: 1 under the output bar or 2 beside it
    trunk 1 puts A, B and Y on met1 as described above; 0 draws the nand2_8 wiring
    legs  met1 legs between the two output bars (with trunk=1), spread over the n-row Y junctions
    leg_n y of the n-row output contacts (default 540 with trunks, 555 without)
    trunk_w  width of the A and B trunks between their mcon landings (230 x 290 nm each)
    low_w    width of the output bar over the n row between its mcon landings, kept at the bar's
             lower edge; narrower trunks and bar couple A to Y less
    pin_spot what-if only: mark just 290 nm of each trunk as its pin, this many percent along it
             (0 the left end, 50 the middle), to time a route that lands there
    """
    b = CellBuilder(name, width_nm=width, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame(implants=False)
    n_top, p0 = N0 + wn, p1 - wp
    leg_n = (LEG_N if trunk else LEG_Y) if leg_n is None else leg_n
    row_a = n_top + 190 + 85          # lower poly contact row, 190 above the n-active
    flat = row_a + 165 > bar_b - 85 - 170
    if row_a + 85 > bar_b - 85 - 170:
        raise ValueError("n-active too tall: the A contacts would reach the B bar")
    if p0 - 125 < row_b + 85 + 110 or p0 < bar_b + 85:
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
    if span > width - 270 or min(widths) < 270 or end < min_end:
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
    b.rect("psdm", 0, row_b + 85 + 110, w, 3330 + 190)
    b.rect("npc", 0, row_a - 85 - 100, w, row_b + 85 + 100)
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
        b.cuts("licon", [(x, y) for x in columns for y in ys])
        b.rect("li1", columns[0] - 85, y_from, columns[-1] + 85, y_to)

    # n row: ground to the rail, Y to met1; p row above the same junction: VPWR to the rail
    lands_n = []
    ys_v = spread(max(p0 + 125, bar_b + 85 + 170 + 165), p1 - 125, nv)
    for k in range(0, cols + 1, 2):
        xk = columns_at(k)
        if n_nets[k] == "VGND":
            strap(xk, [N0 + 130], 85, N0 + 130 + 165)
        else:
            if nyn == 1 or len(xk) == 1:
                xk = [(xk[0] + xk[-1]) // 10 * 5]
            mid = (xk[0] + xk[-1]) // 10 * 5
            b.cuts("licon", [(x, leg_n) for x in xk])
            b.cut("mcon", mid, leg_n)
            b.rect("li1", min(xk[0], mid) - 165, leg_n - 85, max(xk[-1], mid) + 165, leg_n + 85)
            lands_n.append(mid)
        strap(columns_at(k), ys_v, ys_v[0] - 165, 3330 - 85)
    # p row: licons on each Y junction, one mcon under the output bar
    lands = []
    for k in range(1, cols, 2):
        x = c.sx(k)
        if nyp == 1:
            b.cut("licon", x, BAR_Y)
            b.rect("li1", x - 85, BAR_Y - 165, x + 85, BAR_Y + 165)
        else:
            b.cuts("licon", [(x, BAR_Y - 170), (x, BAR_Y + 170)])
            b.rect("li1", x - 85, BAR_Y - 335, x + 85, BAR_Y + 335)
        b.cut("mcon", x, BAR_Y)
        lands.append(x)
    if trunk:
        count = max(1, min(legs, len(lands_n)))
        pick = sorted({round(i * (len(lands_n) - 1) / max(count - 1, 1)) for i in range(count)})
        leg_xs = [lands_n[i] for i in pick]
    else:
        leg_xs = lands_n
    bar = (min(lands[0], leg_xs[0]) - 145, BAR_Y - 115, max(lands[-1], leg_xs[-1]) + 145, BAR_Y + 115)
    b.rect("met1", *bar)
    b.pin("Y", "met1", bar)
    for x in leg_xs:
        leg = (x - 115, leg_n - 145, x + 115, BAR_Y + 115)
        b.rect("met1", *leg)
        if trunk:
            b.rect(PIN, *leg)
    if trunk:
        low = (lands_n[0] - 145, leg_n - 115, lands_n[-1] + 145, leg_n - 115 + low_w)
        for box in (low, *((x - 145, leg_n - 115, x + 145, leg_n + 115) for x in lands_n)):
            b.rect("met1", *box)
            b.rect(PIN, *box)

    # gates: a poly contact on every column, pushed away from its stack partner
    a_all = max(0, min(60, (jy - 210) // 2 // 5 * 5)) if pad_in is None else pad_in
    bars = {"A": [], "B": []}
    for i, gate in enumerate(gates):
        row = row_b if gate == "B" else row_a
        # (B2.5 cleanup) `pad_keep`: the columns that keep the centred pad (a = 60) when the others are flush
        a = 60 if i in pad_keep else a_all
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
        elif row == bar_b:
            pass                       # the B bar itself covers the licon
        elif row < bar_b:
            b.rect("li1", x - 85, row - 165, x + 85, bar_b - 85)
        else:
            b.rect("li1", x - 85, bar_b - 85, x + 85, row + 165)
        bars[gate].append(x)
    for net, y in (("A", BAR_A), ("B", bar_b)):
        x0, x1 = bars[net][0] - 85, bars[net][-1] + 85
        if net == "B" and row_b == bar_b:
            x0, x1 = x0 - 80, x1 + 80   # li.5: the bar ends 80 nm past its end licons
        b.rect("li1", x0, y - 85, x1, y + 85)
        if not trunk:
            for x in range(240, width, 480):
                if x0 <= x - 85 and x + 85 <= x1 and all(abs(x - leg) >= 115 + 140 + 145 for leg in leg_xs):
                    b.pin(net, "li1", (x - 85, y - 85, x + 85, y + 85))
            continue
        # met1 trunk between each pair of legs, with an mcon at every gate contact it can enclose
        half = trunk_w // 2
        stops = [None, *leg_xs, None]
        for left, right in zip(stops, stops[1:]):
            taps = [x for x in bars[net]
                    if (left is None or x - left >= 115 + 140 + 145) and (right is None or right - x >= 115 + 140 + 145)]
            if len(taps) < 2:
                continue               # a column or two outside the legs: the li1 bar feeds them
            b.cuts("mcon", [(x, y) for x in taps])
            box = (taps[0] - 145, y - half, taps[-1] + 145, y + half)
            b.rect("met1", *box)
            if pin_spot is None:
                b.pin(net, "met1", box)
            else:
                x = (box[0] + (box[2] - box[0] - 290) * pin_spot // 100) // 5 * 5
                b.pin(net, "met1", (x, box[1], x + 290, box[3]))
            if trunk_w < 230:
                for x in taps:
                    b.rect("met1", x - 145, y - 115, x + 145, y + 115)
                    b.rect(PIN, x - 145, y - 115, x + 145, y + 115)
    return b.build()
