"""sky130_fd_sc_hs__nand3_2 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (7 sites, 3.36 x 3.33 um), so it abuts every library cell.
B2.5 (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * Two contacts instead of three on each of the three p-row Y junctions (each lies between two gates; the
    typical load is 14 fF over three junctions). In context (nand2_8 driver, 14.1 / 20.8 fF): slowest arc -0.3 to
    -0.9 %, mean -0.6 to -0.8 %, every arc faster. Every junction keeps a redundant contact.
  * The A bar is 80 nm higher (it now covers the met1 track y = 1295) and the C bar is on the track y = 1665
    (B2.4: both between tracks); the bars keep 160 nm between them (B2.4: 170; m1.2 needs 140).
  * With A's li1 stubs 80 nm higher, the three n-row strips are plain strips that pass their top contact by
    80 nm (B2.4: 330 nm heads, twelve li1 corners more).
  * The four p-row strips beside the C pads start 70 nm higher, 170 nm above the pads that reach the track.
  * Transistors, the column order, the met1 routing of Y and the n-row contacts are B2.4's.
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


def _build(inputs=3, name=None, *, wn=870, wp=1255, balanced=False, n0=N_BOTTOM, tracks=(1195, 1595, 755),
           y_land="y", pad_dx=0, y_cuts=3, flat=True, high=()):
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
        c.strip("n", inputs, [N_CUT, N_CUT2], rail=True, flat_top=flat)
    else:
        c.strip("n", inputs, [N_CUT, min(1015, n0 + wn - 145)], rail=True)
    for k in range(count + 1):
        ys = p_ys[1:] if k == inputs and not balanced else p_ys
        if k % 2 and y_cuts < 3:       # (B2.5) fewer contacts on the p-row Y junctions, which sit between two gates
            ys = [p_ys[1]] if y_cuts == 1 else [2085 if k in high else p_ys[0], p_ys[2]]
        elif k in high:                # (B2.5) a VPWR strip beside a C pad that reaches up to its track starts higher
            ys = [2085, 2495, 2905]
        c.strip("p", k, ys, rail=k % 2 == 0)
        if k % 2:
            c.mcon(c.sx(k), p_ys[1])
    # Y: n drains at both ends, a leg up each edge and a bar over the p row
    bar = (p_ys[1] - 115, p_ys[1] + 115)
    b.rect("met1", 85, bar[0], width - 85, bar[1])
    for k, edge in ((0, 85), (count, width - 225)):
        c.strip("n", k, [N_CUT, N_CUT2], flat_top=flat)
        if y_land == "y":
            c.mcon(c.sx(k), 530, along="y")
            b.rect("met1", min(edge, c.sx(k) - 115), 385, max(edge + 140, c.sx(k) + 115), 675)
            b.rect("met1", edge, 385, edge + 140, bar[1])
        else:
            # (B2.5) the landing has its 60 nm ends along x: 230 nm tall, which leaves the met1 track y = 925 free
            c.mcon(c.sx(k), 530, along="x")
            b.rect("met1", min(edge, c.sx(k) - 145), 415, max(edge + 140, c.sx(k) + 145), 645)
            b.rect("met1", edge, 415, edge + 140, bar[1])
    b.pin("Y", "met1", (width // 2 - 115, bar[0], width // 2 + 115, bar[1]))
    tracks = list(tracks)  # mcon y of the bar above the n row, in the contact row, over the n row (B2.4: 1195, 1595, 755: li1 from 1110, 170 nm above the n strips)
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
        pads = [c.pad(first, dx=pad_dx), c.pad(second, dx=pad_dx)]
        ends = []
        for pad, column in zip(pads, (first, second)):
            x = (pad[0] + pad[2]) // 2
            if y < pad[1]:
                b.rect("li1", pad[0], y - 85, pad[2], pad[1])
            elif y + 85 > pad[3]:
                b.rect("li1", pad[0], pad[3], pad[2], y + 85)      # the pad reaches up to its landing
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


def _build_ymid(name, *, wn=740, wp=1255, tracks=(1295, 1665, 925), pad_dx=120, p_ys=(2015, 2460, 2905),
                p_high=(2085, 2495, 2905), y_w=170):
    """NAND3 drive 2 with the output junction shared in the middle (B2.5).

        n row:  VGND | A | . | B | . | C | Y | A | . | B | . | C | VGND
        p row:  VPWR | A | Y | B | VPWR | C | Y | A | VPWR | B | Y | C | VPWR

    The two stacks meet at one n-row Y junction under the middle p-row Y junction, so Y is one straight li1
    strip from the n contacts to the p contacts on the met2 track x = 1680 (as in an inverter) and its met1 is
    only the bar that ties the three p-row junctions. Ground is contacted at both cell ends. Each input is
    still next to Y in one stack and next to ground in the other. The poly contacts sit beside their columns,
    away from the middle (`pad_dx`), which leaves 190 nm of li1 spacing to the Y strip, and the three input
    bars lie on the met1 tracks y = 1295 (A), 925 (B) and 1665 (C).
    """
    pins = "ABC"
    b = CellBuilder(name, width_nm=WIDTH[3], ports=(*pins, "VGND", "VNB", "VPB", "VPWR", "Y"))
    b.frame(implants=False)
    c = Columns(b, count=6, pitch=480, n=(N_BOTTOM, wn), p=(3095 - wp, wp))
    c.diffusion("n")
    c.diffusion("p")
    c.implants()
    for i in range(6):
        c.column(i)

    def n_region(k):
        return "VGND" if k in (0, 6) else "Y" if k == 3 else f"n{k}"

    for i in range(6):
        c.fet("n", i, f"MN{i}", n_region(i), pins[i % 3], n_region(i + 1))
        left, right = ("VPWR", "Y") if i % 2 == 0 else ("Y", "VPWR")
        c.fet("p", i, f"MP{i}", left, pins[i % 3], right)
    p_ys, p_high = list(p_ys), list(p_high)
    n_ys = [N_CUT, min(N_CUT2, N_BOTTOM + wn - 145)]
    # ground at both ends
    for k in (0, 6):
        c.strip("n", k, n_ys, rail=True)
    # p row: VPWR strips to the rail (the two beside a C pad start 170 nm above it), Y strips under the bar
    for k in range(7):
        if k == 3:
            continue
        c.strip("p", k, p_high if k in (2, 6) else p_ys, rail=k % 2 == 0)
        if k % 2:
            c.mcon(c.sx(k), p_ys[1])
    # Y: one strip from the n contacts to the p contacts in the middle, a met1 bar over the p-row junctions
    x = c.sx(3)
    b.cuts("licon", [(x, y) for y in n_ys + p_ys])
    b.rect("li1", x - y_w // 2, n_ys[0] - 165, x + y_w // 2, p_ys[-1] + 165)
    c.mcon(x, p_ys[1])
    bar = (c.sx(1) - 145, p_ys[1] - 115, c.sx(5) + 145, p_ys[1] + 115)
    b.rect("met1", *bar)
    b.pin("Y", "met1", (x - 115, bar[1], x + 115, bar[3]))
    # inputs: a contact beside each column, away from the middle, and one met1 bar per input on its track
    for pair in range(3):
        y = tracks[pair]
        pads = [c.pad(pair, dx=-pad_dx), c.pad(pair + 3, dx=pad_dx)]
        for pad in pads:
            px = (pad[0] + pad[2]) // 2
            if y - 85 < pad[1]:
                b.rect("li1", pad[0], y - 85, pad[2], pad[1])
            elif y + 85 > pad[3]:
                b.rect("li1", pad[0], pad[3], pad[2], y + 85)
            b.cut("mcon", px, y)
        x0, x1 = pads[0][0] - 60, pads[1][2] + 60
        b.rect("met1", x0, y - 115, x1, y + 115)
        middle = (x0 + x1) // 2 // 5 * 5
        b.pin(pins[pair], "met1", (middle - 115, y - 115, middle + 115, y + 115))
    return b.build()


# the B2.4 drawing: build(**B24)
B24 = dict(tracks=(1195, 1595, 755), y_land="y", pad_dx=0, y_mid=False, y_cuts=3, flat=True, high=())


def build(name="sky130_fd_sc_hs__nand3_2", *, wn=740, wp=1255, balanced=True, tracks=(1275, 1665, 755), y_land="y",
          pad_dx=0, y_mid=False, y_cuts=2, flat=False, high=(2, 3, 5, 6), **more):
    """B2.5 by default; `build(**B24)` gives the B2.4 cell.

    tracks   mcon y of the A, C and B met1 bars. B2.5: A at 1275 (it covers the met1 track y = 1295), C on the
             track 1665, B at 755 as before; B2.4: 1195, 1595, 755
    y_cuts   contacts on each of the three p-row Y junctions (each lies between two gates): 2 in B2.5, 3 in B2.4
             (1 is another 1.5 % faster and leaves three single-cut junctions)
    flat     True (B2.4): the n-row strips end at their top contact with a 330 nm head, to stay 170 nm below
             the A stubs; with A 80 nm higher (B2.5) they pass the contact by 80 nm and are plain strips
    high     p-row junctions whose strips start 70 nm higher (lowest contact at 2085), 170 nm above the C pads
             that reach up to the track 1665
    Tried and rejected (DESIGN_NOTES.md): all three bars on met1 tracks (`tracks=(1295, 1665, 925)`: 140 nm
    between the bars over 2 um), flush contact pads (`pad_dx=60`: 80 nm from the Y leg at the cell edge), the
    output junction shared in the middle (`y_mid=True`: 40 nm short of the li1 spacing at the 480 nm pitch).
    """
    if y_mid:
        return _build_ymid(name, wn=wn, wp=wp, tracks=tracks, pad_dx=pad_dx, **more)
    return _build(3, name, wn=wn, wp=wp, balanced=bool(balanced), tracks=tracks, y_land=y_land, pad_dx=pad_dx,
                  y_cuts=y_cuts, flat=bool(flat), high=tuple(high))


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "nand3_2", RELEASED)
