"""sky130_fd_sc_hs__nand4_2 of sky130_faster B2.5: a hand-drawn layout on SkyWater's 10 sites, re-drawn in B2.4.

B2.5 (`RELEASED`; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * Two contacts instead of three on each of the four p-row Y junctions. Every one lies between two gates, and
    the cell's typical load is 10 fF over four junctions: a contact there costs more in gate-to-output
    capacitance than its 100 ohm saves. Measured in context (nand2_8 driver, 9.9 / 19.1 fF): slowest arc -0.3 to
    -1.2 %, mean -0.7 to -1.0 %, every arc faster. One contact per junction (`y_cuts=1`, as the NAND2 cells have)
    is -0.8 to -3.5 % but leaves four single-cut junctions; B2.5 keeps the pair.
  * The six contact pads of A, B and C are flush with the edge of their column that faces the cell centre (an L
    instead of a cross: 24 poly corners fewer); the A met1 bar ends 60 nm farther from the Y legs.
  * Everything else (transistors, the 10-site footprint, the two-column supply junction, the pins) is B2.4's.

Two mirrored four-high stacks on 10 sites (4.80 x 3.33 um, SkyWater's footprint). Same name, pins and logic
function. B2.4 re-draws the B2.3 cell (9 sites, 4.32 um) in two ways:
- pin D: its escape is widened for router pin access (the `pin_access=True` default): legal via positions D 232
  (B2.3: 1; SkyWater's nand4_2: 2,160); A, B, C and Y are on met1;
- speed: the B2.3 cell's slowest arc, D->Y rise, was slower than SkyWater's (+2 to +5 % at SS); both D PMOS
  share the centre supply junction, which had two licons. On 10 sites that junction is 0.61 um wide and carries
  two columns of licons on the PMOS side (`gaps="3:760"`, `centre_cols=2`, `centre_cols_n=1`), and the slowest
  arc is faster than SkyWater's at every corner.
`build(sites=9, a_inset=140, pin_access=False)` rebuilds the B2.3 cell byte for byte.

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

NAND4 drive 2: the hand drawing of NAND3 / NAND4 with width and pitch (B2 to B2.3: on 9 sites; B2.4: on 10 sites
with a wider centre junction, below).

`nand.build` centres eight columns at the 0.48 um pitch; they span 4.30 um with the active margins,
so the hand cell's 10-site footprint has 0.5 um to spare and the same drawing fits 9 sites. On 9
sites the outer (A) columns come 240 nm closer to the Y legs at the cell edges, and the A met1 bar
then ends 140 nm from them. Tighter `gaps` next to the bridged D pair (the only columns without
a gate pad beside a neighbour's) keep the outer columns farther in, and `a_inset` moves the A
met1 landings inward along li1 on their track, so the A bar ends farther from the legs. `draw` is
the hand drawing with `width` and `pitch` arguments; with the defaults it draws the 10-site hand cell. Dimensions are integer nm.

B2.4 goes back to 10 sites for speed: the slowest arc of a NAND4 is the rise from the input next to ground (D here),
which must also charge the stack's inner nodes, and here both D PMOS take their current through the one supply
junction between them. With `gaps="3:760"` that junction is 0.61 um wide and `centre_x` puts two columns of licons
in it (`centre_cols=2`, 50 nm from each D gate); the NMOS side keeps one (`centre_cols_n=1`: two would add D input
charge for the fall arcs, which are fast already). The 0.48 um of the tenth site leave the outer columns 110 nm
farther from the Y legs than the 10-site hand cell (no `a_inset` needed).
"""


from solfeda import CellBuilder
from solfeda.process.sky130.columns import N_BOTTOM, N_CUT, N_CUT2, Columns

WIDTH = {3: 3360, 4: 4800}


def build(name="sky130_fd_sc_hs__nand4_2", *, sites=9, pitch=480, gaps=None, a_inset=0, pin_access=True, centre_cols=1,
          centre_cols_n=None, **sizes):
    """`gaps`: "i:nm,..." pitch between column i and i+1 where it differs from `pitch`."""
    table = dict((int(k), int(v)) for k, v in (item.split(":") for item in gaps.split(","))) if gaps else None
    return draw(4, name, width=480 * sites, pitch=pitch, gaps=table, a_inset=a_inset, pin_access=pin_access,
                centre_cols=centre_cols, centre_cols_n=centre_cols_n, **sizes)



def centre_x(c, inputs, cols):
    """Contact columns of the centre junction (the shared supply of the bridged pair): one in the middle, or two, each
    50 nm from its gate, when the junction is wide enough (`gaps` of 610 nm or more between the pair)."""
    if cols == 1:
        return [c.sx(inputs)]
    left, right = c.xs[inputs - 1] + c.length, c.xs[inputs]
    if right - left < 610:
        raise ValueError("two contact columns need a 610 nm centre junction")
    return [left + 50 + 85, right - 50 - 85]

def draw(inputs=3, name=None, *, wn=870, wp=1255, balanced=False, n0=N_BOTTOM, width=None, pitch=480, gaps=None, a_inset=0,
         pin_access=False, centre_cols=1, centre_cols_n=None, pad_dx=0, y_cuts=3):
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
        for x in centre_x(c, inputs, centre_cols if centre_cols_n is None else centre_cols_n):
            c.strip("n", inputs, [N_CUT, min(1015, n0 + wn - 145)], rail=True, x=x)
    for k in range(count + 1):
        ys = p_ys[1:] if k == inputs and not balanced else p_ys
        if k % 2 and y_cuts < 3:       # (B2.5) fewer contacts on the p-row Y junctions, which sit between two gates
            ys = [p_ys[1]] if y_cuts == 1 else [p_ys[0], p_ys[2]]
        for x in (centre_x(c, inputs, centre_cols) if k == inputs and not balanced else [c.sx(k)]):
            c.strip("p", k, ys, rail=k % 2 == 0, x=x)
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
        if pin_access and not balanced:
            # the escape runs up to 170 nm below the centre p strip and widens to 170 nm from the p strips
            # beside it, above where a router's met1 pad clears the met1 bar in the contact row: a block
            # of landing sites between that bar and the Y bar over the p row
            x, top = c.sx(inputs), p_ys[1] - 165 - 170
            half = min(c.sx(inputs) - c.sx(inputs - 1), c.sx(inputs + 1) - c.sx(inputs), 480) - 85 - 170
            b.rect("li1", centre[0], centre[1], centre[2], top)
            b.rect("li1", x - half, 1880, x + half, top)
            b.pin(pins[-1], "li1", (x - half, 1880, x + half, top))
        else:
            b.rect("li1", centre[0], centre[1], centre[2], 2050)
            b.pin(pins[-1], "li1", (centre[0], 1880, centre[2], 2050))
        order = [0, 2, 1] if inputs == 4 else [0, 1]  # pair -> track; pair 0 is the outer one
        pairs = [(k, count - 1 - k, order[k]) for k in range(inputs - 1)]
    # other inputs: a contact on each column and one met1 bar per input
    for pair, (first, second, track) in enumerate(pairs):
        y = tracks[track]
        # (B2.5, pad_dx = 60) each pad flush with the outer edge of its column, towards the cell centre
        pads = [c.pad(first, dx=pad_dx), c.pad(second, dx=-pad_dx)]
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


B24 = dict(sites=10, gaps="3:760", a_inset=0, centre_cols=2, centre_cols_n=1, pad_dx=0, y_cuts=3)   # the B2.4 drawing
# B2.5: contact pads flush with their columns, two contacts per p-row Y junction ('y_cuts': 1 is 2 % faster still, with single cuts)
RELEASED = {'sites': 10, 'gaps': '3:760', 'a_inset': 0, 'centre_cols': 2, 'centre_cols_n': 1, 'pad_dx': 60, 'y_cuts': 2}

if __name__ == "__main__":
    from _cells import main

    main(build, "nand4_2", RELEASED)
