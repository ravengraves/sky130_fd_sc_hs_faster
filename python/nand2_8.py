"""sky130_fd_sc_hs__nand2_8 of sky130_faster B2.5: a hand-drawn layout on 15 sites instead of 17.

B2.5 cleanup (`RELEASED`; with `B24` on top the B2.4 cell, checked against the release GDS): the poly contact
pads are flush with the inner edge of their columns (an L instead of a cross; `pad_in=0`), except on the first
column (`pad_keep`), where a flush pad would bring an li1 corner or an input contact nearer to its neighbour.
395 -> 343 on the vertex count, 92 -> 66 bends of poly + li1; pin access and every rule slack unchanged. The price is
the pad's overhang over the contacted junction: +0.3 % input capacitance and +0.1 to +0.2 % delay in context at
every corner. Two VPWR contacts per column instead of three (`nv=2`) were 0.3 to 0.8 % slower and were not taken.

Fourteen alternating A / B columns on 15 sites (7.20 x 3.33 um; SkyWater's nand2_8 has 17 sites).
Same name, pins and logic function; the Liberty area follows the width (23.976 um2).

Against SkyWater: 28 transistors (stock 24), total W 21.91 um (stock 20.8 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=A      s=x0     W=0.475  L=0.15
    MP0   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN1   nfet_01v8_lvt  d=x0     g=B      s=Y      W=0.475  L=0.15
    MP1   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN2   nfet_01v8_lvt  d=Y      g=A      s=x1     W=0.475  L=0.15
    MP2   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN3   nfet_01v8_lvt  d=x1     g=B      s=VGND   W=0.475  L=0.15
    MP3   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN4   nfet_01v8_lvt  d=VGND   g=A      s=x2     W=0.475  L=0.15
    MP4   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN5   nfet_01v8_lvt  d=x2     g=B      s=Y      W=0.475  L=0.15
    MP5   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN6   nfet_01v8_lvt  d=Y      g=A      s=x3     W=0.475  L=0.15
    MP6   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN7   nfet_01v8_lvt  d=x3     g=B      s=VGND   W=0.475  L=0.15
    MP7   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN8   nfet_01v8_lvt  d=VGND   g=A      s=x4     W=0.475  L=0.15
    MP8   pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN9   nfet_01v8_lvt  d=x4     g=B      s=Y      W=0.475  L=0.15
    MP9   pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN10  nfet_01v8_lvt  d=Y      g=A      s=x5     W=0.475  L=0.15
    MP10  pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN11  nfet_01v8_lvt  d=x5     g=B      s=VGND   W=0.475  L=0.15
    MP11  pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15
    MN12  nfet_01v8_lvt  d=VGND   g=A      s=x6     W=0.475  L=0.15
    MP12  pfet_01v8      d=VPWR   g=A      s=Y      W=1.09   L=0.15
    MN13  nfet_01v8_lvt  d=x6     g=B      s=Y      W=0.475  L=0.15
    MP13  pfet_01v8      d=Y      g=B      s=VPWR   W=1.09   L=0.15

Generate it:  python python/nand2_8.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

NAND2 drive 8 on fewer sites: the hand cell's alternating columns on a narrower footprint.

The hand cell is fourteen alternating A/B columns on the stock
17 sites: 300 nm junctions inside each stack, 460 nm between stacks and at the ends. The drawing is
`alternating` below, which draws the hand cell's masks by default and exposes the gate-contact pads (`pad_in`) and the B contact row (`row_b`, `bar_b`),
which set how narrow a junction can be. This script gives it a narrower `width` and, optionally,
other junction widths or fewer, taller columns.

    build(sites=15, jy=270, pad_in=30, jc=390, jb=390)
    build(sites=14, jy=270, jc=300, jb=300, row_b=1665, bar_b=1665)

Sizes in nm; see `alternating` for jy, jc, jb, end, nv, nyn, double and swap.

The alternating drawing (`alternating` below) has the gate-contact geometry exposed, for narrower
junctions; with the default arguments it draws the masks of the 17-site hand nand2_8. Two things limit how narrow a junction can be in that drawing:

* The poly contact pads. Each pad is 270 nm wide on a 150 nm column, so it sticks out 120 nm in
  total: `a` nm into the junction inside its stack and 120 - a into the junction to the next
  stack. Every junction has an A pad on one side and a B pad on the other, and the two contact
  rows are only 60 nm apart vertically, so poly.2 (210 nm) needs j >= 210 + 2a inside a stack and
  j >= 450 - 2a between stacks. `a` is `pad_in`; the hand cell takes it from `jy`.
* The B contact row at `ROW_B` = 1515 nm. Moving it up (`row_b`) to 540 nm above the A row puts
  the two rows of pads 210 nm apart, so they may overlap in x and only the 270 nm contacted
  junction is left. The p active must then start 320 nm above it (psdm 110 nm past the licon and
  125 nm past the active), which needs `wp` <= 1100 nm or so. `bar_b` moves the B li1 bar with it.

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


def alternating(name, *, width, cols, wn, wp, p1=P1, jy=300, jc=None, jb=None, end=None, nv=3, nyn=1,
                double=1, swap=1, pad_in=None, pad_keep=(), row_b=ROW_B, bar_b=BAR_B, min_end=280):
    """The hand drawing with `pad_in`, `row_b`, `bar_b` and `min_end` exposed (explained above)."""
    b = CellBuilder(name, width_nm=width, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame(implants=False)
    n_top, p0 = N0 + wn, p1 - wp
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

    legs = []
    ys_v = spread(max(p0 + 125, bar_b + 85 + 170 + 165), p1 - 125, nv)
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
        strap(columns_at(k), ys_v, ys_v[0] - 165, 3330 - 85)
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
        for x in range(240, width, 480):
            if x0 <= x - 85 and x + 85 <= x1 and all(abs(x - leg) >= 115 + 140 + 145 for leg in legs):
                b.pin(net, "li1", (x - 85, y - 85, x + 85, y + 85))
    return b.build()



def build(name="sky130_fd_sc_hs__nand2_8", *, sites=15, cols=14, wn=480, wp=1100, **sizes):
    return alternating(name, width=480 * sites, cols=cols, wn=wn, wp=wp, **sizes)


RELEASED = {'sites': 15, 'jy': 300, 'jc': 360, 'jb': 360, 'row_b': 1665, 'bar_b': 1665, 'pad_in': 0, 'wp': 1090, 'wn': 475, 'end': 285, 'pad_keep': (0,)}  # B2.5: the options that give the cell (flush contact pads)
B24 = {'pad_in': 60, 'pad_keep': ()}       # the B2.4 drawing: build(**{**RELEASED, **B24})

if __name__ == "__main__":
    from _cells import main

    main(build, "nand2_8", RELEASED)
