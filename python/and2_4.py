"""sky130_fd_sc_hs__and2_4 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, pin A widened in B2.4 for router pin access.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (9 sites, 4.32 x 3.33 um), so it abuts every library cell.
B2.5 (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * The poly that joins the four inverter gate columns is a 330 nm plate up to 80 nm below the PMOS row
    (B2.4: a 170 nm bar): the outer columns are fed through 2.1 squares of poly instead of 4.1. A plate over the
    whole space between the rows was slower on the fast arcs (more poly on the internal node). (The cleanup pass
    took the plate's top 5 nm down, which keeps B2.4's poly-to-diffusion slack; no measurable delay change.)
  * The two B contact pads are flush with the inner edge of their columns (an L instead of a cross: eight
    poly corners fewer).
  * Two contacts instead of three on every p-row junction that lies between two gates: the two junctions of
    the internal node M (between the A and B gates; M carries only the four inverter gates) and the two X
    junctions of the output inverter (as in inv_4). One contact less beside a gate takes about 0.07 fF of
    gate-to-junction capacitance away; at this cell's loads (20 / 35 fF, two X junctions) that outweighs the
    100 ohm. Every such junction still has a redundant contact.
  * The internal node M reaches the inverter gate contact along the space between the rows: one met1 bar from
    the riser (x = 2160) to the contact at x = 3120, y = 1515. B2.4 went on over the p row to x = 3120 and dropped
    there: 0.76 um more met1 on M. Found with SolfEDA's maze router run as a checker with a capacitance cost
    (`scripts/route_check.py`: 4.6 um for the router's route against 6.3 um drawn); measured another -0.2 to
    -0.3 % on every arc. Pin access is unchanged (A 693, B 184 via positions; X on met1 with three met2 tracks).
  * Everything else (transistors, n-row contacts, the pins) is B2.4's.
The output strap is also drawn on the met1 pin purpose (the `mark_x_met1=True` default).
B2.4 widens pin A for router pin access (the `pin_access=True` default): legal via positions
A 693, B 178 (B2.3: 17, 178; SkyWater's and2_4: 289, 918); X is on met1.

Against SkyWater: 16 transistors (stock 16), total W 15.56 um (stock 13.36 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=VGND   g=B      s=s1     W=0.64   L=0.15
    MN1   nfet_01v8_lvt  d=s1     g=A      s=M      W=0.64   L=0.15
    MN2   nfet_01v8_lvt  d=M      g=A      s=s2     W=0.64   L=0.15
    MN3   nfet_01v8_lvt  d=s2     g=B      s=VGND   W=0.64   L=0.15
    MN4   nfet_01v8_lvt  d=VGND   g=M      s=X      W=0.74   L=0.15
    MN5   nfet_01v8_lvt  d=X      g=M      s=VGND   W=0.74   L=0.15
    MN6   nfet_01v8_lvt  d=VGND   g=M      s=X      W=0.74   L=0.15
    MN7   nfet_01v8_lvt  d=X      g=M      s=VGND   W=0.74   L=0.15
    MP0   pfet_01v8      d=VPWR   g=B      s=M      W=1.255  L=0.15
    MP1   pfet_01v8      d=M      g=A      s=VPWR   W=1.255  L=0.15
    MP2   pfet_01v8      d=VPWR   g=A      s=M      W=1.255  L=0.15
    MP3   pfet_01v8      d=M      g=B      s=VPWR   W=1.255  L=0.15
    MP4   pfet_01v8      d=VPWR   g=M      s=X      W=1.255  L=0.15
    MP5   pfet_01v8      d=X      g=M      s=VPWR   W=1.255  L=0.15
    MP6   pfet_01v8      d=VPWR   g=M      s=X      W=1.255  L=0.15
    MP7   pfet_01v8      d=X      g=M      s=VPWR   W=1.255  L=0.15

Generate it:  python python/and2_4.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

AND2 drive 4 redrawn for delay.

The stock cell is limited by its first stage: two 0.84 um PMOS per input pull
the NAND output M up against four inverter gates. Here the NAND PMOS use the
full 1.255 um row and the NAND output has one shared n drain. Columns are
B A A B g g g g at the 0.48 um site pitch. Dimensions are integer nm.

By default X's met1 strap is also marked as pin (68/16 and a 68/5 label); without the
marking, Abstract turns the strap into an obstruction over the li1 pin. This is the cell of
Library B2. `mark_x_met1=False` rebuilds the unmarked cell of the earlier libraries byte for byte.

By default (`pin_access=True`, Library B2.4) the li1 of pin A is widened between the B pads and up to
170 nm below the p-row strips, where a router's met1 landing clears the M wire over the p row; it stays off
the B gates. `pin_access=False` rebuilds the B2.3 cell (A: 17 landing sites on its 0.33 um pad).
"""


from solfeda import CellBuilder
from solfeda.process.sky130.columns import N_BOTTOM, N_CUT, N_CUT2, Columns


B24 = dict(plate=None, flush=0, m_cuts=3, x_cuts=3, m_mid=False)     # the B2.4 drawing: build(**B24)


def build(name="sky130_fd_sc_hs__and2_4", *, wn_nand=640, wn_inv=740, wp=1255, mark_x_met1=True, pin_access=True,
          plate=(1430, 1760), flush=60, m_cuts=2, x_cuts=2, m_mid=True):
    """B2.5 by default; `build(**B24)` gives the B2.4 cell.

    plate  the poly that joins the four inverter gate columns, (bottom, top): B2.5 (1430, 1765), from the
           bottom of the contact row to 75 nm below the PMOS; "tall" = from 75 nm above the inverter NMOS (more
           poly on the internal node: measured slower on the fast arcs); None = B2.4's 170 nm bar with a
           330 nm pad at the contact
    m_cuts contacts on each of the two p-row junctions of the internal node M (between the A and B gates):
           3 (B2.4) or 2 (the outer two: less gate-to-M capacitance on a node that carries only the inverter gates)
    x_cuts contacts on each of the two p-row junctions of X (between two inverter gates): 3 (B2.4) or 2
    flush  offset of the two B contact pads away from the A columns: 60 puts each pad flush with the inner edge
           of its column (eight poly corners fewer); 0 = B2.4's centred pads
    """
    b = CellBuilder(name, width_nm=4320, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "X"))
    b.frame(implants=False)
    c = Columns(b, count=8, pitch=480, p=(3095 - wp, wp))
    c.diffusion("n", 0, 3, w=wn_nand, right=165)
    c.diffusion("n", 4, 7, w=wn_inv, left=165)
    # poly.7: the taller inverter active must reach 250 nm left of its first gate above the NAND active
    if wn_inv > wn_nand:
        b.rect("diff", c.xs[4] - 250, N_BOTTOM + wn_nand, c.xs[4] - 165, N_BOTTOM + wn_inv)
    c.diffusion("p")
    c.implants()
    for i in range(8):
        c.column(i)
    # n row: VGND | B | s1 | A | M | A | s2 | B | VGND | g | X | g | VGND | g | X | g | VGND
    for i, (left, gate, right) in enumerate([
        ("VGND", "B", "s1"), ("s1", "A", "M"), ("M", "A", "s2"), ("s2", "B", "VGND"),
        ("VGND", "M", "X"), ("X", "M", "VGND"), ("VGND", "M", "X"), ("X", "M", "VGND"),
    ]):
        c.fet("n", i, f"MN{i}", left, gate, right)
    # p row: VPWR | B | M | A | VPWR | A | M | B | VPWR | g | X | g | VPWR | g | X | g | VPWR
    for i, (left, gate, right) in enumerate([
        ("VPWR", "B", "M"), ("M", "A", "VPWR"), ("VPWR", "A", "M"), ("M", "B", "VPWR"),
        ("VPWR", "M", "X"), ("X", "M", "VPWR"), ("VPWR", "M", "X"), ("X", "M", "VPWR"),
    ]):
        c.fet("p", i, f"MP{i}", left, gate, right)
    p_ys = [2015, 2460, 2905]
    low = [N_CUT]                     # one n cut: a second (N_CUT2) would bring the strip within 170 nm of the B wire
    inv = [N_CUT, N_BOTTOM + wn_inv - 145]
    # supplies
    c.strip("n", 0, low, rail=True, flat_top=True)
    c.strip("n", 4, low, rail=True, flat_top=True)
    c.strip("n", 6, inv, rail=True)
    c.strip("n", 8, inv, rail=True)
    for k in (0, 2, 4, 6, 8):
        c.strip("p", k, p_ys, rail=True)
    # X: two li1 strips from n drain to p drain, tied on met1 over the p row
    for k in (5, 7):
        c.strip("n", k, inv, y1=p_ys[0])
        c.strip("p", k, p_ys if x_cuts == 3 else [p_ys[0], p_ys[2]], y1=p_ys[-1] + 165)
        c.mcon(c.sx(k), p_ys[1])
    strap = (c.sx(5) - 145, p_ys[1] - 115, c.sx(7) + 145, p_ys[1] + 115)
    b.rect("met1", *strap)
    b.pin("X", "li1", (c.sx(7) - 85, 1430, c.sx(7) + 85, 1600))
    if mark_x_met1:
        b.pin("X", "met1", strap)
    # M: shared n drain, two p drains, then the four bridged inverter gates
    c.strip("n", 2, low, flat_top=True)
    m_ys = p_ys if m_cuts == 3 else [p_ys[0], p_ys[2]]      # (B2.5) two contacts on each p-row M junction
    c.strip("p", 1, m_ys, y1=p_ys[-1] + 165)
    c.strip("p", 3, m_ys, y1=p_ys[-1] + 165)
    if plate is None:
        c.bridge(4, 7)
    else:
        y0, y1 = (N_BOTTOM + wn_inv + 75, 3095 - wp - 75) if plate == "tall" else plate
        c.bridge(4, 7, y0=y0, y1=y1)
    g = c.bridge_pad(5, 6)
    gx = (g[0] + g[2]) // 2
    c.mcon(c.sx(2), 500)
    b.rect("met1", c.sx(2) - 145, 385, c.sx(4) + 70, 615)        # along the n row
    b.rect("met1", c.sx(4) - 70, 385, c.sx(4) + 70, p_ys[0] + 115)  # up between B and g
    for k in (1, 3):
        c.mcon(c.sx(k), p_ys[0])
    if m_mid:
        # (B2.5, from the router check scripts/route_check.py) the riser reaches the gate contact along the
        # space between the rows; the bar over the p row ends at the riser and the drop at x = gx is gone
        b.rect("met1", c.sx(1) - 145, p_ys[0] - 115, c.sx(4) + 70, p_ys[0] + 115)
        c.mcon(gx, 1515, along="x")
        b.rect("met1", c.sx(4) - 70, 1515 - 115, gx + 145, 1515 + 115)
    else:
        b.rect("met1", c.sx(1) - 145, p_ys[0] - 115, gx + 115, p_ys[0] + 115)
        c.mcon(gx, 1515, along="y")
        b.rect("met1", gx - 115, 1370, gx + 115, p_ys[0] + 115)
    # A: bridged centre pair with one contact between the columns
    a = c.bridge_pad(1, 2, tall=False)
    b.pin("A", "li1", a)
    if pin_access:
        # widened between the B pads and up to 170 nm below the p strips: landing sites clear of the M met1
        # over the p row; it stays off the B gates
        block = (c.cx(0) + 85 + 170, a[1], c.cx(3) - 85 - 170, p_ys[0] - 165 - 170)
        b.rect("li1", *block)
        b.rect((67, 16), *block)
    # B: outer pair, joined by li1 above the n row
    left = c.pad(0, dx=-flush)       # (B2.5) flush with the inner edge of its column: an L instead of a cross
    right = c.pad(3, dx=flush)
    b.rect("li1", left[0], 1090, right[2], 1260)
    b.rect("li1", left[0], 1090, left[2], left[1])
    b.rect("li1", right[0], 1090, right[2], right[1])
    b.pin("B", "li1", left)
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "and2_4", RELEASED)
