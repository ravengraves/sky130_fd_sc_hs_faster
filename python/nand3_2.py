"""sky130_fd_sc_hs__nand3_2 of sky130_faster B2.4: hand-drawn layout in place of SkyWater's.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (7 sites, 3.36 x 3.33 um), so it abuts every library cell.
The balanced column order (`balanced=True`).

Against SkyWater: 12 transistors (stock 12), total W 11.97 um (stock 11.16 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=Y      g=A      s=n1     W=0.74   L=0.15
    MP0   pfet_01v8      d=VPWR   g=A      s=Y      W=1.255  L=0.15
    MN1   nfet_01v8_lvt  d=n1     g=B      s=n2     W=0.74   L=0.15
    MP1   pfet_01v8      d=Y      g=B      s=VPWR   W=1.255  L=0.15
    MN2   nfet_01v8_lvt  d=n2     g=C      s=VGND   W=0.74   L=0.15
    MP2   pfet_01v8      d=VPWR   g=C      s=Y      W=1.255  L=0.15
    MN3   nfet_01v8_lvt  d=VGND   g=A      s=n4     W=0.74   L=0.15
    MP3   pfet_01v8      d=Y      g=A      s=VPWR   W=1.255  L=0.15
    MN4   nfet_01v8_lvt  d=n4     g=B      s=n5     W=0.74   L=0.15
    MP4   pfet_01v8      d=VPWR   g=B      s=Y      W=1.255  L=0.15
    MN5   nfet_01v8_lvt  d=n5     g=C      s=Y      W=0.74   L=0.15
    MP5   pfet_01v8      d=Y      g=C      s=VPWR   W=1.255  L=0.15

Generate it:  python python/nand3_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

NAND3 drive 2 with unstrapped, balanced stacks:

Two-finger NAND3 and NAND4 redrawn for delay with unstrapped series stacks.

The stock cells strap every internal stack node between the two fingers with
contacts and li1, so the input next to ground has to charge all of it. Here
the two stacks are mirrored about a shared ground contact and their internal
nodes are bare shared diffusion:

    n row:  Y | A | . | B | . | C | VGND | C | . | B | . | A | Y

Only the centre pair of columns is adjacent, so the other inputs are tied on
met1: one bar above the n row, one through the contact row and, for NAND4, one
over the n row. Y is a met1 bar over the p row with a leg down each cell edge.

`balanced=True` (NAND3 only) repeats the column order instead of mirroring it:

    n row:  Y | A | . | B | . | C | VGND | A | . | B | . | C | Y

Each input is then next to Y in one stack and next to ground in the other, so
no single input has to charge every internal node. Dimensions are integer nm.
"""
from solfeda import CellBuilder
from solfeda.process.sky130.columns import N_BOTTOM, N_CUT, N_CUT2, Columns

WIDTH = {3: 3360, 4: 4800}


def _build(inputs=3, name=None, *, wn=870, wp=1255, balanced=False, n0=N_BOTTOM):
    if balanced and inputs != 3:
        raise ValueError("the balanced column order needs one met1 track per input: NAND3 only")
    pins = "ABCD"[:inputs]
    name = name or f"hand_nand{inputs}_2"
    b = CellBuilder(name, width_nm=WIDTH[inputs],
                    ports=(*pins, "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame(implants=False)
    count = 2 * inputs
    c = Columns(b, count=count, pitch=480, n=(n0, wn), p=(3095 - wp, wp))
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
        ends = []
        for pad, column in zip(pads, (first, second)):
            x = (pad[0] + pad[2]) // 2
            if y < pad[1]:
                b.rect("li1", pad[0], y - 85, pad[2], pad[1])
            b.cut("mcon", x, y)
            # Beside a Y leg the bar stops 30 nm past the cut and is thickened there instead.
            beside_leg = column in (0, count - 1)
            if beside_leg:
                b.rect("met1", pad[0] - 30, y - 145, pad[2] + 30, y + 145)
            ends.append(30 if beside_leg else 60)
        x0, x1 = pads[0][0] - ends[0], pads[1][2] + ends[1]
        b.rect("met1", x0, y - 115, x1, y + 115)
        middle = (x0 + x1) // 2 // 5 * 5
        b.pin(pins[pair], "met1", (middle - 115, y - 115, middle + 115, y + 115))
    return b.build()


def build(name="sky130_fd_sc_hs__nand3_2", *, wn=740, wp=1255, balanced=True):
    return _build(3, name, wn=wn, wp=wp, balanced=bool(balanced))


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "nand3_2", RELEASED)
