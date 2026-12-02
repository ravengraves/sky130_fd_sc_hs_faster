"""sky130_fd_sc_hs__xor2_2 of sky130_faster B2.5: hand-drawn layout in place of SkyWater's.

Drawn from scratch by the generator below; same name, pins, logic function and footprint as SkyWater's
cell (10 sites, 4.8 x 3.33 um), so it abuts every library cell.
B2.5 (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS):
  * The poly that joins the two NOR-gated output columns (G) and the poly that joins B's columns 1 and 2 are
    plates as tall as their contact pads (y = 1350 to 1680) instead of 170 nm bars: the far column of each pair
    is fed through half the squares of poly and each pad disappears into its plate. (The first B2.5 drawing had
    the plates 85 nm higher, up to the 75 nm poly-to-diffusion limit; the cleanup pass of 2026-12-02 lowered them
    to regain B2.4's slack of that rule and to match xor2_4, for 0.05 to 0.14 % of the gain.)
  * Two contacts instead of three on the p-row junction of G (the NOR output, between the two B gates; G carries
    only the two output-stage gates) and on the p-row junction of X (between the two G gates). The junctions of
    the pull-up node t keep three: they carry the output current in series and two were up to 2 % slower.
  * Everything else is B2.4's.

Against SkyWater: 18 transistors (stock 15), total W 18.09 um (stock 13.7 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MP0   pfet_01v8      d=VPWR   g=A      s=m1     W=1.255  L=0.15
    MP1   pfet_01v8      d=m1     g=B      s=G      W=1.255  L=0.15
    MP2   pfet_01v8      d=G      g=B      s=m2     W=1.255  L=0.15
    MP3   pfet_01v8      d=m2     g=A      s=VPWR   W=1.255  L=0.15
    MP4   pfet_01v8      d=VPWR   g=B      s=t      W=1.255  L=0.15
    MP5   pfet_01v8      d=t      g=B      s=VPWR   W=1.255  L=0.15
    MP6   pfet_01v8      d=VPWR   g=A      s=t      W=1.255  L=0.15
    MP7   pfet_01v8      d=t      g=G      s=X      W=1.255  L=0.15
    MP8   pfet_01v8      d=X      g=G      s=t      W=1.255  L=0.15
    MP9   pfet_01v8      d=t      g=A      s=VPWR   W=1.255  L=0.15
    MN0   nfet_01v8_lvt  d=VGND   g=A      s=G      W=0.87   L=0.15
    MN1   nfet_01v8_lvt  d=G      g=B      s=VGND   W=0.87   L=0.15
    MN3   nfet_01v8_lvt  d=VGND   g=A      s=s2     W=0.74   L=0.15
    MN4   nfet_01v8_lvt  d=s2     g=B      s=X      W=0.74   L=0.15
    MN5   nfet_01v8_lvt  d=X      g=B      s=s1     W=0.74   L=0.15
    MN6   nfet_01v8_lvt  d=s1     g=A      s=VGND   W=0.74   L=0.15
    MN7   nfet_01v8_lvt  d=VGND   g=G      s=X      W=0.42   L=0.15
    MN8   nfet_01v8_lvt  d=X      g=G      s=VGND   W=0.42   L=0.15

Generate it:  python python/xor2_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

XOR2 drive 2 redrawn for delay.

X = not(A*B + nor(A, B)). The stock cell is limited by its first stage: one
1.0 um PMOS per input in series pulls the NOR output up against the gates of
the output stage. Here that stack has two full-height fingers per input and
every PMOS uses the full 1.255 um row, which needs ten poly columns:

    column   0  1  2  3  4  5  6  7  8  9
    gate     A  B  B  A  B  B  A  G  G  A          (G = NOR output)
    p row  VPWR A m B G B m' A VPWR B t B VPWR A t G X G t A VPWR
    n row  VGND A G B VGND ... VGND A s2 B X B s1 A VGND G X G VGND

Columns 2 and 9 carry only a PMOS. The series nodes m, m', s1 and s2 are bare
shared diffusion. The NOR pull-down is wide and the two NOR-gated NMOS are
narrow, so the NOR output falls quickly into a light load. A is tied by a li1 wire above the n row, B by met1 through
the contact row. G, X and the pull-up node t each use one met1 track.
Dimensions are integer nm.
"""


from solfeda import CellBuilder
from solfeda.process.sky130.columns import N_BOTTOM, N_CUT, N_CUT2, Columns

GATES = "ABBABBAGGA"


B24 = dict(g_plate=None, b_plate=None, gp_cuts=3, t_cuts=3, xp_cuts=3)     # the B2.4 drawing: build(**B24)


def build(name="sky130_fd_sc_hs__xor2_2", *, wn_nor=870, wn=740, wn_g=420, wp=1255, g_plate=(1350, 1680),
          b_plate=(1350, 1680), gp_cuts=2, t_cuts=3, xp_cuts=2):
    """B2.5 by default; `build(**B24)` gives the B2.4 cell. `g_plate` / `b_plate` = (bottom, top) of the poly
    that joins the two G columns (7, 8) / the two B columns 1 and 2: B2.5 a 335 nm plate up to 75 nm below the
    PMOS row, B2.4 (None) a 170 nm bar through the contact row. `gp_cuts`, `t_cuts`, `xp_cuts`: contacts on the
    p-row junctions of G, of the pull-up node t and of X (3 in B2.4; B2.5: G 2, t 3, X 2)."""
    b = CellBuilder(name, width_nm=4800, ports=("A", "B", "VGND", "VNB", "VPB", "VPWR", "X"))
    b.frame(implants=False)
    gaps = [270, 270, 270, 270, 270, 270, 350, 270, 270]
    xs = [395]
    for gap in gaps:
        xs.append(xs[-1] + 150 + gap)
    c = Columns(b, xs=xs, p=(3095 - wp, wp))
    middle = (xs[1] + 150 + xs[3]) // 2 // 5 * 5       # split of the wide ground region under column 2
    c.diffusion("n", 0, 1, w=wn_nor, right=middle - xs[1] - 150)
    half = gaps[6] // 2
    c.diffusion("n", 3, 6, w=wn, left=xs[3] - middle, right=half)
    c.diffusion("n", 7, 8, w=wn_g, left=half)
    # poly.7: the taller active of column 6 must reach 250 nm right of its gate above the narrow pair
    if wn > wn_g:
        b.rect("diff", xs[7] - half, N_BOTTOM + wn_g, xs[6] + 150 + 250, N_BOTTOM + wn)
    c.diffusion("p")
    c.implants()
    net = {"A": "A", "B": "B", "G": "G"}
    for i in range(10):
        if i in (2, 9):
            c.column(i, y0=1430)                         # PMOS only: starts in the contact row
        else:
            c.column(i)
    p_nets = ["VPWR", "m1", "G", "m2", "VPWR", "t", "VPWR", "t", "X", "t", "VPWR"]
    for i, gate in enumerate(GATES):
        c.fet("p", i, f"MP{i}", p_nets[i], net[gate], p_nets[i + 1])
    n_nets = {0: ("VGND", "G"), 1: ("G", "VGND"), 3: ("VGND", "s2"), 4: ("s2", "X"),
              5: ("X", "s1"), 6: ("s1", "VGND"), 7: ("VGND", "X"), 8: ("X", "VGND")}
    for i, (left, right) in n_nets.items():
        c.fet("n", i, f"MN{i}", left, net[GATES[i]], right)
    p_ys = [2015, 2460, 2905]
    # One n cut per strip: a second (N_CUT2) ends its li1 150 nm below the A wire at 1090.
    two, one = [N_CUT], [N_CUT]
    g_cuts = two if wn_g >= 610 else one               # the narrow NOR-gated NMOS fit one cut
    # ---- supplies -------------------------------------------------------------------------
    c.strip("n", 0, two, rail=True, flat_top=True)
    left, right = c.strip("n", 2, two, rail=True, y1=920), c.strip("n", 3, two, rail=True, y1=920)
    b.rect("li1", left[0], 750, right[2], 920)           # one ground landing under column 2
    c.strip("n", 7, one, rail=True)
    c.strip("n", 9, one, rail=True)
    for k in (0, 4, 6, 10):
        c.strip("p", k, p_ys, rail=True)
    # ---- G: NOR output. n drain, p drain between the B fingers, gates of columns 7 and 8 --
    c.strip("n", 1, one)
    c.strip("p", 2, p_ys if gp_cuts == 3 else [p_ys[0], p_ys[2]], y1=p_ys[-1] + 165)
    leg = c.cx(0)
    c.mcon(c.sx(1), 530, along="y")
    b.rect("met1", leg - 70, 385, c.sx(1) + 115, 675)
    b.rect("met1", leg - 70, 385, leg + 70, p_ys[0] + 115)
    c.mcon(c.sx(2), p_ys[0])
    g = c.pad(7, tall=False)
    gx = c.cx(7)
    if g_plate:
        c.bridge(7, 8, y0=g_plate[0], y1=g_plate[1])
    else:
        c.bridge(7, 8)
    b.rect("met1", leg - 70, p_ys[0] - 115, gx + 115, p_ys[0] + 115)
    c.mcon(gx, 1515, along="y")
    b.rect("met1", gx - 115, 1370, gx + 115, p_ys[0] + 115)
    # ---- X: two n drains tied over the n row, a leg beside column 8 up to the p drain ----
    c.strip("n", 5, two, y1=920)
    c.strip("n", 8, g_cuts, flat_top=len(g_cuts) == 2, y1=920)
    for k in (5, 8):
        c.mcon(c.sx(k), 755)
    c.strip("p", 8, p_ys if xp_cuts == 3 else [p_ys[0], p_ys[2]], y1=p_ys[-1] + 165)
    c.mcon(c.sx(8), p_ys[1])
    xleg = c.sx(8) + 70
    b.rect("met1", c.sx(5) - 145, 640, xleg + 140, 870)
    b.rect("met1", xleg, 640, xleg + 140, p_ys[1] + 115)
    b.pin("X", "met1", (xleg, 1200, xleg + 140, 1800))
    # ---- t: pull-up node between the input pair and the G pair ---------------------------
    for k in (5, 7, 9):
        c.strip("p", k, p_ys if t_cuts == 3 else [p_ys[0], p_ys[2]], y0=p_ys[0] - 165)
        b.cut("mcon", c.sx(k), 2830)
    b.rect("met1", c.sx(5) - 145, 2715, c.sx(9) + 145, 2945)
    # ---- B: contacts on column 1 (bridged to 2) and between 4 and 5, tied on met1 --------
    if b_plate:
        c.bridge(1, 2, y0=b_plate[0], y1=b_plate[1])
    else:
        c.bridge(1, 2)
    b1 = c.pad(1, tall=False)
    b2 = c.bridge_pad(4, 5, tall=False)
    for x in (c.cx(1), c.sx(5)):
        b.cut("mcon", x, 1515)
    b.rect("met1", c.cx(1) - 145, 1400, c.sx(5) + 145, 1630)
    b.pin("B", "met1", (c.cx(2), 1400, c.cx(2) + 230, 1630))
    # ---- A: contacts on columns 0, 3, 6 and 9, tied by li1 above the n row ---------------
    pads = [c.pad(0, dx=c.sx(0) - c.cx(0), tall=False), c.pad(3, tall=False),
            c.pad(6, tall=False), c.pad(9, dx=c.sx(10) - c.cx(9), tall=False)]
    centres = [c.sx(0), c.cx(3), c.cx(6), c.sx(10)]
    b.rect("li1", centres[0] - 85, 1090, centres[-1] + 85, 1260)
    for x in centres:
        b.rect("li1", x - 85, 1260, x + 85, 1430)
    b.pin("A", "li1", pads[2])
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "xor2_2", RELEASED)
