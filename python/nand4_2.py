"""sky130_fd_sc_hs__nand4_2 of sky130_faster B2.3: a hand-drawn layout on 9 sites instead of 10.

Two mirrored four-high stacks on 9 sites (4.32 x 3.33 um; SkyWater's nand4_2 has 10 sites). Same name,
pins and logic function; the Liberty area follows the width (14.3856 um2).

Against SkyWater: 16 transistors (stock 16), total W 17 um (stock 14.88 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=Y      g=A      s=n1     W=0.87   L=0.15
    MP0   pfet_01v8      d=VPWR   g=A      s=Y      W=1.255  L=0.15
    MN1   nfet_01v8_lvt  d=n1     g=B      s=n2     W=0.87   L=0.15
    MP1   pfet_01v8      d=Y      g=B      s=VPWR   W=1.255  L=0.15
    MN2   nfet_01v8_lvt  d=n2     g=C      s=n3     W=0.87   L=0.15
    MP2   pfet_01v8      d=VPWR   g=C      s=Y      W=1.255  L=0.15
    MN3   nfet_01v8_lvt  d=n3     g=D      s=VGND   W=0.87   L=0.15
    MP3   pfet_01v8      d=Y      g=D      s=VPWR   W=1.255  L=0.15
    MN4   nfet_01v8_lvt  d=VGND   g=D      s=n5     W=0.87   L=0.15
    MP4   pfet_01v8      d=VPWR   g=D      s=Y      W=1.255  L=0.15
    MN5   nfet_01v8_lvt  d=n5     g=C      s=n6     W=0.87   L=0.15
    MP5   pfet_01v8      d=Y      g=C      s=VPWR   W=1.255  L=0.15
    MN6   nfet_01v8_lvt  d=n6     g=B      s=n7     W=0.87   L=0.15
    MP6   pfet_01v8      d=VPWR   g=B      s=Y      W=1.255  L=0.15
    MN7   nfet_01v8_lvt  d=n7     g=A      s=Y      W=0.87   L=0.15
    MP7   pfet_01v8      d=Y      g=A      s=VPWR   W=1.255  L=0.15

Generate it:  python python/nand4_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

NAND4 drive 2 on fewer sites: the hand drawing of NAND3 / NAND4 with width and pitch.

`nand.build` centres eight columns at the 0.48 um pitch; they span 4.30 um with the active margins,
so the hand cell's 10-site footprint has 0.5 um to spare and the same drawing fits 9 sites. On 9
sites the outer (A) columns come 240 nm closer to the Y legs at the cell edges, and the A met1 bar
then ends 140 nm from them. Tighter `gaps` next to the bridged D pair (the only columns without
a gate pad beside a neighbour's) keep the outer columns farther in, and `a_inset` moves the A
met1 landings inward along li1 on their track, so the A bar ends farther from the legs. `draw` is
the hand drawing with `width` and `pitch` arguments; with the defaults it draws the 10-site hand cell. Dimensions are integer nm.
"""


from solfeda import CellBuilder
from solfeda.process.sky130.columns import N_BOTTOM, N_CUT, N_CUT2, Columns

WIDTH = {3: 3360, 4: 4800}


def build(name="sky130_fd_sc_hs__nand4_2", *, sites=9, pitch=480, gaps=None, a_inset=0, **sizes):
    """`gaps`: "i:nm,..." pitch between column i and i+1 where it differs from `pitch`."""
    table = dict((int(k), int(v)) for k, v in (item.split(":") for item in gaps.split(","))) if gaps else None
    return draw(4, name, width=480 * sites, pitch=pitch, gaps=table, a_inset=a_inset, **sizes)


def draw(inputs=3, name=None, *, wn=870, wp=1255, balanced=False, n0=N_BOTTOM, width=None, pitch=480, gaps=None, a_inset=0):
    if balanced and inputs != 3:
        raise ValueError("the balanced column order needs one met1 track per input: NAND3 only")
    pins = "ABCD"[:inputs]
    name = name or f"hand_nand{inputs}_2"
    b = CellBuilder(name, width_nm=width or WIDTH[inputs],
                    ports=(*pins, "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame(implants=False)
    count = 2 * inputs
    if gaps:
        steps = [gaps.get(i, pitch) for i in range(count - 1)]
        span = 2 * 260 + count * 150 + sum(step - 150 for step in steps)
        xs = [(b.width_nm - span) // 2 // 5 * 5 + 260]
        for step in steps:
            xs.append(xs[-1] + step)
        c = Columns(b, xs=xs, n=(n0, wn), p=(3095 - wp, wp))
    else:
        c = Columns(b, count=count, pitch=pitch, n=(n0, wn), p=(3095 - wp, wp))
    c.diffusion("n")
    c.diffusion("p")
    c.implants()
    nets = [pins[i % inputs] if balanced or i < inputs else pins[count - 1 - i]
            for i in range(count)]
    for i in range(count):
        c.column(i)
    # n row: Y, internal nodes, VGND in the middle, mirrored
    def n_region(k):
        if k in (0, count):
            return "Y"
        if k == inputs:
            return "VGND"
        return f"n{k}"

    for i, gate in enumerate(nets):
        c.fet("n", i, f"MN{i}", n_region(i), gate, n_region(i + 1))
        left, right = ("VPWR", "Y") if i % 2 == 0 else ("Y", "VPWR")
        c.fet("p", i, f"MP{i}", left, gate, right)
    p_ys = [2015, 2460, 2905]
    width = b.width_nm
    # supplies and the p side of Y; the centre p strip starts above the centre input pin
    if balanced:
        c.strip("n", inputs, [N_CUT, N_CUT2], rail=True, flat_top=True)
    else:
        c.strip("n", inputs, [N_CUT, min(1015, n0 + wn - 145)], rail=True)
    for k in range(count + 1):
        ys = p_ys[1:] if k == inputs and not balanced else p_ys
        c.strip("p", k, ys, rail=k % 2 == 0)
        if k % 2:
            c.mcon(c.sx(k), p_ys[1])
    # Y: n drains at both ends, a leg up each edge and a bar over the p row
    bar = (p_ys[1] - 115, p_ys[1] + 115)
    b.rect("met1", 85, bar[0], width - 85, bar[1])
    for k, edge in ((0, 85), (count, width - 225)):
        c.strip("n", k, [N_CUT, N_CUT2], flat_top=True)
        c.mcon(c.sx(k), 530, along="y")
        b.rect("met1", min(edge, c.sx(k) - 115), 385, max(edge + 140, c.sx(k) + 115), 675)
        b.rect("met1", edge, 385, edge + 140, bar[1])
    b.pin("Y", "met1", (width // 2 - 115, bar[0], width // 2 + 115, bar[1]))
    tracks = [1195, 1595, 755]  # mcon y of the bar above the n row (li1 from 1110, 170 nm above the n strips), in the contact row, over the n row
    if balanced:
        # A beside a strip on both columns, B over bare junctions, C through the contact row
        pairs = [(0, 3, 0), (1, 4, 2), (2, 5, 1)]
    else:
        # centre input: bridged pair, pin escapes upward clear of the met1 bars
        centre = c.bridge_pad(inputs - 1, inputs)
        b.rect("li1", centre[0], centre[1], centre[2], 2050)
        b.pin(pins[-1], "li1", (centre[0], 1880, centre[2], 2050))
        order = [0, 2, 1] if inputs == 4 else [0, 1]  # pair -> track; pair 0 is the outer one
        pairs = [(k, count - 1 - k, order[k]) for k in range(inputs - 1)]
    # other inputs: a contact on each column and one met1 bar per input
    for pair, (first, second, track) in enumerate(pairs):
        y = tracks[track]
        pads = [c.pad(first), c.pad(second)]
        ends, lands = [], []
        for pad, column in zip(pads, (first, second)):
            x = (pad[0] + pad[2]) // 2
            if y < pad[1]:
                b.rect("li1", pad[0], y - 85, pad[2], pad[1])
            # Beside a Y leg the bar stops 30 nm past the cut and is thickened there instead.
            beside_leg = column in (0, count - 1)
            xm = x
            if beside_leg and a_inset:
                # the met1 landing moves `a_inset` nm inward along li1 on the track, away from the leg
                xm = x + a_inset if column == 0 else x - a_inset
                b.rect("li1", min(x, xm) - 85, y - 85, max(x, xm) + 85, y + 85)
            b.cut("mcon", xm, y)
            if beside_leg:
                b.rect("met1", xm - 115, y - 145, xm + 115, y + 145)
            ends.append(30 if beside_leg else 60)
            lands.append(xm)
        x0, x1 = lands[0] - 85 - ends[0], lands[1] + 85 + ends[1]
        b.rect("met1", x0, y - 115, x1, y + 115)
        middle = (x0 + x1) // 2 // 5 * 5
        b.pin(pins[pair], "met1", (middle - 115, y - 115, middle + 115, y + 115))
    return b.build()


RELEASED = {'sites': 9, 'a_inset': 140}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "nand4_2", RELEASED)
