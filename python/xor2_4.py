"""sky130_fd_sc_hs__xor2_4 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's, A wire lowered in B2.4 for router pin access, gate plates in B2.5.

B2.5 cleanup (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * The poly that joins each pair of G columns and B's columns 3 and 4 is a plate as tall as its contact pad
    (y = 1350 to 1680) instead of a 170 nm bar beside the pad: each pad disappears into its plate (503 -> 491 on
    the vertex count, 124 -> 118 bends of poly + li1, 11 fewer edges at a rule value), as in xor2_2. The plate
    stays 160 nm below the PMOS row, so the poly-to-diffusion slack of B2.4 is kept.
  * Speed in context: -0.01 to -0.04 % (unchanged). The cell already has two contacts per p-row strip.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (18 sites, 8.64 x 3.33 um), so it abuts every library cell.
B2.4 runs the A wire 50 nm lower for router pin access (the `pin_access=True` default): legal via positions
A 617, B 436 (B2.3: 88, 436; SkyWater's xor2_4: 5,154, 6,545); X is on met1. `pin_access=False` rebuilds
the B2.3 cell byte for byte.

Against SkyWater: 34 transistors (stock 30), total W 34.03 um (stock 27.8 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MP0   pfet_01v8      d=G      g=B      s=m1     W=1.255  L=0.15
    MP1   pfet_01v8      d=m1     g=A      s=VPWR   W=1.255  L=0.15
    MP2   pfet_01v8      d=VPWR   g=A      s=m2     W=1.255  L=0.15
    MP3   pfet_01v8      d=m2     g=B      s=G      W=1.255  L=0.15
    MP4   pfet_01v8      d=G      g=B      s=m3     W=1.255  L=0.15
    MP5   pfet_01v8      d=m3     g=A      s=VPWR   W=1.255  L=0.15
    MP6   pfet_01v8      d=VPWR   g=B      s=t1     W=1.255  L=0.15
    MP7   pfet_01v8      d=t1     g=B      s=VPWR   W=1.255  L=0.15
    MP8   pfet_01v8      d=VPWR   g=A      s=t1     W=1.255  L=0.15
    MP9   pfet_01v8      d=t1     g=G      s=X      W=1.255  L=0.15
    MP10  pfet_01v8      d=X      g=G      s=t1     W=1.255  L=0.15
    MP11  pfet_01v8      d=t1     g=A      s=VPWR   W=1.255  L=0.15
    MP12  pfet_01v8      d=VPWR   g=B      s=t2     W=1.255  L=0.15
    MP13  pfet_01v8      d=t2     g=B      s=VPWR   W=1.255  L=0.15
    MP14  pfet_01v8      d=VPWR   g=A      s=t2     W=1.255  L=0.15
    MP15  pfet_01v8      d=t2     g=G      s=X      W=1.255  L=0.15
    MP16  pfet_01v8      d=X      g=G      s=t2     W=1.255  L=0.15
    MP17  pfet_01v8      d=t2     g=A      s=VPWR   W=1.255  L=0.15
    MN0   nfet_01v8_lvt  d=VGND   g=B      s=G      W=0.64   L=0.15
    MN1   nfet_01v8_lvt  d=G      g=A      s=VGND   W=0.64   L=0.15
    MN2   nfet_01v8_lvt  d=VGND   g=A      s=G      W=0.64   L=0.15
    MN3   nfet_01v8_lvt  d=G      g=B      s=VGND   W=0.64   L=0.15
    MN5   nfet_01v8_lvt  d=VGND   g=A      s=s1a    W=0.74   L=0.15
    MN6   nfet_01v8_lvt  d=s1a    g=B      s=X      W=0.74   L=0.15
    MN7   nfet_01v8_lvt  d=X      g=B      s=s1b    W=0.74   L=0.15
    MN8   nfet_01v8_lvt  d=s1b    g=A      s=VGND   W=0.74   L=0.15
    MN9   nfet_01v8_lvt  d=VGND   g=G      s=X      W=0.74   L=0.15
    MN10  nfet_01v8_lvt  d=X      g=G      s=VGND   W=0.74   L=0.15
    MN11  nfet_01v8_lvt  d=VGND   g=A      s=s2a    W=0.74   L=0.15
    MN12  nfet_01v8_lvt  d=s2a    g=B      s=X      W=0.74   L=0.15
    MN13  nfet_01v8_lvt  d=X      g=B      s=s2b    W=0.74   L=0.15
    MN14  nfet_01v8_lvt  d=s2b    g=A      s=VGND   W=0.74   L=0.15
    MN15  nfet_01v8_lvt  d=VGND   g=G      s=X      W=0.74   L=0.15
    MN16  nfet_01v8_lvt  d=X      g=G      s=VGND   W=0.74   L=0.15

Generate it:  python python/xor2_4.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

XOR2 drive 4 redrawn for delay.

X = not(A*B + nor(A, B)). In the stock cell two 1.0 um PMOS per input in
series pull the NOR output G up against twelve gates. Here that stack has
three full-height fingers per input, and the output stage is two copies of the
XOR2 drive 2 unit:

    column   0 1 2 3 4 5 | 6 7 8 9 10 11 | 12 13 14 15 16 17
    gate     B A A B B A | B B A G  G  A |  B  B  A  G  G  A
    p row    G B m A VPWR A m B G B m A VPWR | B t B VPWR A t G X G t A VPWR | same
    n row    VGND B G A VGND A G B VGND ... | A s B X B s A VGND G X G VGND | same

Columns 4 and 17 carry only a PMOS. Series nodes are bare shared diffusion and
each output unit keeps its own pull-up node t. A runs on li1 above the n row,
B on li1 below the p row, G on met1 through the contact row, X on met1 over
both rows with one leg at the right. Dimensions are integer nm.
"""


from solfeda import CellBuilder
from solfeda.process.sky130.columns import N_CUT, N_CUT2, Columns

GATES = "BAABBA" + "BBAGGA" * 2


B24 = dict(plate=None)     # the B2.4 drawing: build(**B24)


def build(name="sky130_fd_sc_hs__xor2_4", *, wn_nor=640, wn=740, wn_g=740, wp=1255, pin_access=True,
          plate=(1350, 1680)):
    """`plate` = (bottom, top): the poly bridges of the G pairs (9-10, 15-16) and of B's columns 3-4 as plates
    instead of B2.4's 170 nm bars (None)."""
    b = CellBuilder(name, width_nm=8640, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "X"))
    b.frame(implants=False)
    gaps = [270] * 17
    gaps[8] = gaps[14] = 350                           # room for the A and G contacts side by side
    span = 520 + 18 * 150 + sum(gaps)
    xs = [(8640 - span) // 2 // 5 * 5 + 260]
    for gap in gaps:
        xs.append(xs[-1] + 150 + gap)
    c = Columns(b, xs=xs, p=(3095 - wp, wp))
    middle = (xs[3] + 150 + xs[5]) // 2 // 5 * 5       # split of the wide ground region under column 4
    c.diffusion("n", 0, 3, w=wn_nor, right=middle - xs[3] - 150)
    c.diffusion("n", 5, 8, w=wn, left=xs[5] - middle, right=175)
    c.diffusion("n", 9, 10, w=wn_g, left=175, right=135)
    c.diffusion("n", 11, 14, w=wn, left=135, right=175)
    c.diffusion("n", 15, 16, w=wn_g, left=175)
    c.diffusion("p")
    c.implants()
    for i in range(18):
        if i in (4, 17):
            c.column(i, y0=1430)                         # PMOS only: starts in the contact row
        else:
            c.column(i)
    p_nets = ["G", "m1", "VPWR", "m2", "G", "m3", "VPWR"]
    for unit in "12":
        p_nets += [f"t{unit}", "VPWR", f"t{unit}", "X", f"t{unit}", "VPWR"]
    for i, gate in enumerate(GATES):
        c.fet("p", i, f"MP{i}", p_nets[i], gate, p_nets[i + 1])
    n_nets = {0: ("VGND", "G"), 1: ("G", "VGND"), 2: ("VGND", "G"), 3: ("G", "VGND")}
    for first, unit in ((5, "1"), (11, "2")):
        n_nets.update({
            first: ("VGND", f"s{unit}a"), first + 1: (f"s{unit}a", "X"),
            first + 2: ("X", f"s{unit}b"), first + 3: (f"s{unit}b", "VGND"),
            first + 4: ("VGND", "X"), first + 5: ("X", "VGND"),
        })
    for i, (left, right) in n_nets.items():
        c.fet("n", i, f"MN{i}", left, GATES[i], right)
    p_ys = [2305, 2800]                                 # p cuts start above the B wire
    # One n cut per strip: a second (N_CUT2) ends its li1 150 nm below the A wire at 1090.
    two, one = [N_CUT], [N_CUT]
    # ---- supplies -------------------------------------------------------------------------
    c.strip("n", 0, two, rail=True, flat_top=True)
    c.strip("n", 2, two, rail=True, flat_top=True)
    # pin_access: the A wire runs 50 nm lower (1040-1210), where a router's met1 pad on it clears the G
    # met1 through the contact row (140 nm above) and the X met1 over the n row (140 nm below); the n
    # strips under it then end at 870, 170 nm below it
    a_y, n_top = (1040, 870) if pin_access else (1090, 920)
    left, right = c.strip("n", 4, two, rail=True, y1=n_top), c.strip("n", 5, two, rail=True, y1=n_top)
    b.rect("li1", left[0], n_top - 170, right[2], n_top)  # one ground landing under column 4
    for k in (9, 11, 15, 17):
        c.strip("n", k, one, rail=True)
    for k in (2, 6, 8, 12, 14, 18):
        c.strip("p", k, p_ys, rail=True)
    # ---- G: NOR output on met1 through the contact row -----------------------------------
    for k in (1, 3):
        c.strip("n", k, one)
        c.mcon(c.sx(k), 530, along="y")
    b.rect("met1", c.sx(1) - 115, 385, c.sx(3) + 115, 675)
    b.rect("met1", c.sx(2) - 70, 385, c.sx(2) + 70, 1630)
    for k in (0, 4):
        c.strip("p", k, p_ys)
        c.mcon(c.sx(k), p_ys[0], along="y")
        b.rect("met1", c.sx(k) - 115, 1400, c.sx(k) + 115, p_ys[0] + 145)
    for i in (9, 15):
        c.pad(i, tall=False)
        c.bridge(i, i + 1, **(dict(y0=plate[0], y1=plate[1]) if plate else {}))
        b.cut("mcon", c.cx(i), 1515)
    b.rect("met1", c.sx(0) - 115, 1400, c.cx(15) + 115, 1630)
    b.rect("met1", c.cx(15) - 115, 1370, c.cx(15) + 115, 1660)   # 60 nm past the last cut
    # ---- X: n drains tied over the n row, p drains over the p row, one leg at the right ---
    g_cuts = two if wn_g >= 610 else one               # a narrow NOR-gated NMOS fits one cut
    for k, cuts in ((7, two), (10, g_cuts), (13, two), (16, g_cuts)):
        c.strip("n", k, cuts, flat_top=len(cuts) == 2, y1=n_top)
        c.mcon(c.sx(k), 755)
    for k in (10, 16):
        c.strip("p", k, p_ys)
        c.mcon(c.sx(k), p_ys[0])
    xleg = c.sx(16) + 70
    b.rect("met1", c.sx(7) - 145, 640, xleg + 140, 870)
    b.rect("met1", c.sx(10) - 145, p_ys[0] - 115, xleg + 140, p_ys[0] + 115)
    b.rect("met1", xleg, 640, xleg + 140, p_ys[0] + 115)
    b.pin("X", "met1", (xleg, 1200, xleg + 140, 1800))
    # ---- t: one pull-up node per output unit ---------------------------------------------
    for first in (7, 13):
        for k in (first, first + 2, first + 4):
            c.strip("p", k, p_ys)
            b.cut("mcon", c.sx(k), 2830)
        b.rect("met1", c.sx(first) - 145, 2715, c.sx(first + 4) + 145, 2945)
    # ---- A: li1 above the n row -----------------------------------------------------------
    a_pads = [c.bridge_pad(1, 2, tall=False), c.pad(5, tall=False), c.pad(8, tall=False),
              c.pad(11, tall=False), c.pad(14, tall=False),
              c.pad(17, dx=c.sx(18) - c.cx(17), tall=False)]
    a_xs = [c.sx(2), c.cx(5), c.cx(8), c.cx(11), c.cx(14), c.sx(18)]
    b.rect("li1", a_xs[0] - 85, a_y, a_xs[-1] + 85, a_y + 170)
    for x in a_xs:
        b.rect("li1", x - 85, a_y + 170, x + 85, 1430)
    b.pin("A", "li1", a_pads[-1])
    # ---- B: li1 below the p row -----------------------------------------------------------
    c.pad(0, dx=c.sx(0) - c.cx(0), tall=False)
    c.pad(3, tall=False)
    c.bridge(3, 4, **(dict(y0=plate[0], y1=plate[1]) if plate else {}))
    c.bridge_pad(6, 7, tall=False)
    c.bridge_pad(12, 13, tall=False)
    b_xs = [c.sx(0), c.cx(3), c.sx(7), c.sx(13)]
    b.rect("li1", b_xs[0] - 85, 1800, b_xs[-1] + 85, 1970)
    for x in b_xs:
        b.rect("li1", x - 85, 1600, x + 85, 1800)
    b.pin("B", "li1", (c.sx(2) - 85, 1800, c.sx(2) + 85, 1970))
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "xor2_4", RELEASED)
