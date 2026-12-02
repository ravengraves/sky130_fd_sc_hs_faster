"""Positive-edge D flip-flop (dfxtp) redrawn for clock-to-Q plus setup.

Same circuit as the stock cell: clock inverters CLK -> cb -> c, a D inverter
and transmission gate into the master node M, master inverter M -> mb with a
clocked feedback, transmission gate into the slave node S, slave inverter
S -> sb with a clocked feedback, and the Q driver on sb.

    column  ck  cb  d   t1  f1  mf  mi  t2  f2  sf  si  o..
    p gate  CLK cb  D   c   cb  mb  M   cb  c   sb  S   sb
    n gate  CLK cb  D   cb  c   mb  M   c   cb  sb  S   sb
    p row   VPWR . cb | c . VPWR . db . M . yp . VPWR . mb . S . zp . VPWR . sb | VPWR . Q . VPWR
    n row   the same with VGND, yn and zn

What is different from the stock drawing:

* Sizes. The stock D inverter and master pass gate use 0.42 um PMOS, which at
  SS -40 C sets a 440 ps falling-data setup. Here the D inverter, the master
  inverter and the second clock inverter have full-height PMOS (1.255 um); the
  feedback devices stay at 0.42 um. Wider or doubled devices elsewhere did not
  pay: clock-to-Q rise and fall trade against each other through the load on S
  and sb.
* One diffusion strip per row for the whole latch pair, with each storage node
  a single shared junction and the stack nodes yp, yn, zp, zn bare.
* Contacts stand back from the gates whose coupling to them costs delay: 130 nm
  around the Q driver gates and the supply side of the two inverters, 150 nm on
  the sb side of the slave inverter, and the mb contacts sit against the slave
  pass gate rather than the master inverter. mb has one p contact and sb two.
* cb is poly only: the cb inverter gate runs down into a bar under the n row
  (the n channels above it start at y = 595 nm), and the bar feeds the n pass
  gate of the master and the n feedback gate of the slave, each of which jogs
  through the contact row to the p gate of its neighbour. c is one li1 rail
  above the n row with a riser at each end to the two p gates it drives; the
  p drain of the c inverter reaches the rail along a second track under the p
  row.
* The four storage nodes cross the c rail on met1 legs; M and S reach their
  inverter gates on met1 stubs. Everything else, pins included, is li1.
* The db leg stands 235 nm to the right of its two contacts in the fast cells,
  clear of a via and its met1 pad anywhere on the D pin (17 mcon positions, as
  on CLK). Over the contacts it left none: a routed block had a met1 spacing
  error or short on every dfxtp_2 D pin. The conservative cells (0.47 um D
  PMOS) have no room for the shifted leg and still have that problem.

`build_flop` takes the transistor widths of `SIZES` and the spacings below as
keyword arguments; the two cell files hold the choices that were verified.
Dimensions are integer nm.

Pin access (B2.4, `pin_access=True`, the default): the CLK pad is grown along y between the supply strips
(CLK_Y). The c inverter's p drain reaches its n drain and the c rail on a met1 strap over its own contact column,
instead of the li1 track under the p row that ran from it to the master pass gate just above the D pad; the D pad then
grows up to 170 nm below the supply contacts of the D inverter (D_TOP). CLK and D get a few hundred landing sites each
instead of 17.
`pin_access=False` draws the cell of Libraries B1 to B2.3.

Used by dfxtp_2.py and dfxtp_4.py (sky130_faster B2.5).
"""
from solfeda import CellBuilder
from solfeda import Mos

NMOS, PMOS = "nfet_01v8_lvt", "pfet_01v8"
PT = 3095                 # top of every p channel
YR, YS = 595, 370         # bottom of the n channels over the cb bar, and of the others
BAR = (105, 255)          # cb poly bar under the n row
T1 = (1090, 1260)         # li1 rail of c
A_Y, B_Y = 1290, 1515     # centres of the two poly-contact rows
JM, JS = (1665, 1815), (1860, 2010)     # poly jogs of the master and slave cb pairs
CM, CS = 2160, 2355       # centres of the p-side contacts of c (master, slave)
HC = (1770, 1940)         # li1 track under the p row: c to the master pass gate, mb and sb to their feedback gates
# Pin access (B2.4, `pin_access=True`): c from the p drain of its inverter to its n drain on a met1 strap (C_MCON: the
# two landings) instead of the li1 track HC to the master pass gate, so the D pin grows up to 170 nm below the supply
# strip beside it (to D_TOP); the CLK pin grows along y between the supply strips (CLK_Y). Each then has a few hundred
# landing sites instead of 17.
C_MCON = (T1[0] + 85, HC[0] + 85)
D_TOP = 2290 - 165 - 170
CLK_Y = (1350, 1770)

SIZES = dict(
    wp_ck=840, wn_ck=740,      # CLK -> cb
    wp_cb=1255, wn_cb=640,     # cb -> c
    wp_d=1255, wn_d=640,       # D inverter
    wp_t1=600,                 # master pass gate (n is 420)
    wp_mi=1255, wn_mi=640,     # master inverter
    wp_t2=1000, wn_t2=640,     # slave pass gate
    wp_si=1000, wn_si=645,     # slave inverter
    wp_o=1255, wn_o=740,       # Q driver
)
WF = 420                       # feedback devices and n pass gates


def build_flop(name, width, *, outputs=2, slave=1, shift=None, og=130, sg=150, ig=130, mg=400, mb_cuts=1, sb_cuts=2,
               pin_access=True, o_plate=None, s_plate=None, strap=(), mf_riser=False, clk_dx=0, d_dx=0,
               q_bar=(1680, 1850), q_pad=None, **sizes):
    """Spacings in nm: `og` gate to contact in the Q driver, `sg` slave inverter gate to its sb
    contacts, `ig` master and slave inverter gates to their supply contacts, `mg` master inverter
    gate to the slave pass gate (the mb contacts sit against the pass gate). `mb_cuts` and
    `sb_cuts` are the number of p contacts on those two inverter drains. `pin_access=False` draws the cell of
    Libraries B1 to B2.3 (CLK and D pins of 17 landing sites each)."""
    s = {**SIZES, **sizes}
    b = CellBuilder(name, width_nm=width, ports=("CLK", "D", "VGND", "VNB", "VPB", "VPWR", "Q"))
    b.frame(implants=False)
    rect = b.rect

    # ---- columns: left poly edges ------------------------------------------------------
    order = ["ck", "cb", "d", "t1", "f1", "mf", "mi", "t2", "f2", "sf"]
    order += [f"si{k}" for k in range(slave)] + [f"o{k}" for k in range(outputs)]
    same = s["wp_cb"] == s["wp_d"] and s["wn_cb"] == s["wn_d"]
    # The psdm notch around the c contact of the master pass gate must stay 125 nm from a D
    # channel that reaches below it; a short D channel lets the two gates move together.
    low_d = PT - s["wp_d"] < CM + 195 + 125
    gap = dict(cb=340 + 270 + 280, d=270 if same else 355, t1=495 if low_d else 325, f1=330, mf=270,
               mi=max(410, ig + 305), t2=mg, f2=325, sf=470, si0=max(430, ig + 305))
    for k in range(1, slave):
        gap[f"si{k}"] = 170 + 2 * sg
    gap["o0"] = (sg + 250) + 270 + (230 + og) if slave == 1 else max(500, 230 + og + 220)
    for k in range(1, outputs):
        gap[f"o{k}"] = 170 + 2 * og
    span = 280 + 150 * len(order) + sum(gap.values()) + 230 + og
    if shift is None:
        shift = (width - span) // 2 // 5 * 5
    if shift < 135:                                    # half the 270 nm junction spacing to the next cell
        raise ValueError(f"the drawing needs {span + 270} nm")
    X, x = {}, shift + 280
    for key in order:
        x += gap.get(key, 0)
        X[key] = x
        x += 150
    ck, cb, d, t1, f1, mf, mi, t2, f2, sf = (X[k] for k in order[:10])
    si, so = [X[f"si{k}"] for k in range(slave)], [X[f"o{k}"] for k in range(outputs)]

    def licon(x, y):
        b.cut("licon", x, y)

    def strip(x, ys, y0=None, y1=None):
        """Diffusion licons under a 170 nm li1 strip; ends default to 80 nm past the cuts."""
        for y in ys:
            licon(x, y)
        y0 = min(ys) - 165 if y0 is None else y0
        y1 = max(ys) + 165 if y1 is None else y1
        rect("li1", x - 85, y0, x + 85, y1)

    def gate_contact(x, y, poly, li=None):
        licon(x, y)
        rect("poly", *poly)
        rect("li1", *(li or (x - 165, y - 85, x + 165, y + 85)))

    def mcon(x, y, along="y"):
        b.cut("mcon", x, y)
        a, c = (115, 145) if along == "y" else (145, 115)
        rect("met1", x - a, y - c, x + a, y + c)

    # ---- transistors --------------------------------------------------------------------
    wn = dict(ck=s["wn_ck"], cb=s["wn_cb"], d=s["wn_d"], mi=s["wn_mi"], t2=s["wn_t2"])
    wp = dict(ck=s["wp_ck"], cb=s["wp_cb"], d=s["wp_d"], t1=s["wp_t1"], mi=s["wp_mi"], t2=s["wp_t2"])
    for k in range(slave):
        wn[f"si{k}"], wp[f"si{k}"] = s["wn_si"], s["wp_si"]
    for k in range(outputs):
        wn[f"o{k}"], wp[f"o{k}"] = s["wn_o"], s["wp_o"]
    raised = set(order[1:10])
    nspan = {k: ((YR if k in raised else YS), (YR if k in raised else YS) + wn.get(k, WF)) for k in order}
    pspan = {k: (PT - wp.get(k, WF), PT) for k in order}

    p_nets = dict(ck=("VPWR", "CLK", "cb"), cb=("c", "cb", "VPWR"), d=("VPWR", "D", "db"),
                  t1=("db", "c", "M"), f1=("M", "cb", "yp"), mf=("yp", "mb", "VPWR"),
                  mi=("VPWR", "M", "mb"), t2=("mb", "cb", "S"), f2=("S", "c", "zp"), sf=("zp", "sb", "VPWR"))
    n_nets = dict(ck=("VGND", "CLK", "cb"), cb=("c", "cb", "VGND"), d=("VGND", "D", "db"),
                  t1=("db", "cb", "M"), f1=("M", "c", "yn"), mf=("yn", "mb", "VGND"),
                  mi=("VGND", "M", "mb"), t2=("mb", "c", "S"), f2=("S", "cb", "zn"), sf=("zn", "sb", "VGND"))
    for k in range(slave):
        side = ("{}", "sb") if k % 2 == 0 else ("sb", "{}")
        p_nets[f"si{k}"] = (side[0].format("VPWR"), "S", side[1].format("VPWR"))
        n_nets[f"si{k}"] = (side[0].format("VGND"), "S", side[1].format("VGND"))
    for k in range(outputs):
        side = ("{}", "Q") if k % 2 == 0 else ("Q", "{}")
        p_nets[f"o{k}"] = (side[0].format("VPWR"), "sb", side[1].format("VPWR"))
        n_nets[f"o{k}"] = (side[0].format("VGND"), "sb", side[1].format("VGND"))
    for i, key in enumerate(order):
        left, gate, right = n_nets[key]
        b.device(Mos(f"MN{i}", NMOS, left, gate, right, "VNB", nspan[key][1] - nspan[key][0]))
        left, gate, right = p_nets[key]
        b.device(Mos(f"MP{i}", PMOS, left, gate, right, "VPB", pspan[key][1] - pspan[key][0]))

    # ---- diffusion: three islands per row; a taller channel carries its full height 250 nm
    # (280 nm next to a contact) to each side ----------------------------------------------
    islands = [["ck"], order[1:10] + [f"si{k}" for k in range(slave)], []]
    if slave == 1:
        islands[2] = [f"o{k}" for k in range(outputs)]
    else:
        islands[1] += [f"o{k}" for k in range(outputs)]

    def covers(a, c):
        return a[0] <= c[0] and a[1] >= c[1]

    for spans in (nspan, pspan):
        for island in filter(None, islands):
            first, last = island[0], island[-1]
            left = X[first] - (230 + og if first == "o0" else 280)
            right = X[last] + 150 + (340 if first == "ck" else sg + 250 if last.startswith("si") else 230 + og)
            for i, key in enumerate(island):
                a, c = left, right
                if i:
                    before = island[i - 1]
                    room = X[key] - X[before] - 150
                    reach = 230 + og if key == "o0" else 230 + ig if key in ("mi", "si0") else 280
                    a = X[before] + 150 if covers(spans[before], spans[key]) else X[key] - min(reach, room - 75)
                if i < len(island) - 1:
                    after = island[i + 1]
                    room = X[after] - X[key] - 150
                    reach = 250 if key == "d" and low_d else 280    # psdm stays 125 nm clear of the D channel
                    c = X[after] if covers(spans[after], spans[key]) else X[key] + 150 + min(reach, room - 75)
                rect("diff", a, spans[key][0], c, spans[key][1])
            # the height every channel shares joins the island end to end
            rect("diff", left, max(spans[k][0] for k in island), right, min(spans[k][1] for k in island))

    # ---- implants -----------------------------------------------------------------------
    rect("nsdm", 0, -190, width, 1660)
    notches = [(t1 + 75 - 195, t1 + 75 + 195, CM + 195), (f2 + 245 - 195, f2 + 245 + 195, CS + 195)]
    top = max(n[2] for n in notches)
    rect("psdm", 0, top, width, 3520)
    edge = 0
    for x0, x1, y in notches:
        rect("psdm", edge, 1710, x0, top)
        if y < top:
            rect("psdm", x0, y, x1, top)
        edge = x1
    rect("psdm", edge, 1710, width, top)
    rect("lvtn", 190, 190, width - 190, max(v[1] for v in nspan.values()) + 180)
    rect("npc", 0, B_Y - 185, width, B_Y + 185)
    rect("npc", f1 - 170, A_Y - 185, f1 + 200, A_Y + 185)
    rect("npc", t1 - 110, CM - 185, t1 + 260, CM + 185)
    rect("npc", f2 + 60, CS - 185, f2 + 430, CS + 185)

    # ---- poly ---------------------------------------------------------------------------
    for key in order:
        if key in ("t1", "f1", "t2", "f2"):
            continue
        bottom = BAR[0] if key == "cb" else nspan[key][0] - 130
        rect("poly", X[key], bottom, X[key] + 150, PT + 130)
    rect("poly", cb, BAR[0], f2 + 150, BAR[1])                       # cb bar
    rect("poly", t1, BAR[0], t1 + 150, JM[1])                         # master n pass gate, cb
    rect("poly", t1, JM[0], f1 + 150, JM[1])
    rect("poly", f1, JM[0], f1 + 150, PT + 130)                       # master p feedback gate, cb
    rect("poly", f2, BAR[0], f2 + 150, JS[1])                         # slave n feedback gate, cb
    rect("poly", t2, JS[0], f2 + 150, JS[1])
    rect("poly", t2, JS[0], t2 + 150, PT + 130)                       # slave p pass gate, cb
    rect("poly", t1, CM - 135, t1 + 150, PT + 130)                    # master p pass gate, c
    rect("poly", f1, YR - 130, f1 + 150, A_Y + 165)                   # master n feedback gate, c
    rect("poly", t2, YR - 130, t2 + 150, B_Y + 135)                   # slave n pass gate, c
    rect("poly", f2, CS - 135, f2 + 150, PT + 130)                    # slave p feedback gate, c

    # ---- supplies -----------------------------------------------------------------------
    def supply(x, n_ys, p_ys):
        strip(x, n_ys, y0=85)
        strip(x, p_ys, y1=3245)

    std_n, std_p = [495, 835], [2970, 2630, 2290]
    supply(ck - 135, std_n, [2970, 2630])
    supply(cb + 285, [720], std_p)
    supply(mi - 85 - ig, [720], std_p)
    supply(si[0] - 85 - ig, std_n, std_p)
    for k in range(1, slave, 2):
        if k < slave - 1:
            supply(si[k] + 235 + sg, std_n, std_p)
    supply(so[0] - 85 - og, std_n, std_p)
    for k in range(1, outputs, 2):
        supply(so[k] + 235 + og, std_n, std_p)

    # ---- cb: CLK inverter drain to the cb inverter gate; the rest of cb is poly ----------
    x_cb = ck + 150 + 175
    strip(x_cb, std_n, y1=2740)
    for y in (2905, 2565):
        licon(x_cb, y)
    rect("li1", x_cb - 85, 2400, x_cb + 85, 3070)
    rect("li1", x_cb - 85, B_Y - 85, cb + 180, B_Y + 85)
    gate_contact(cb + 15, B_Y, (cb - 120, B_Y - 165, cb + 150, B_Y + 165))

    # ---- CLK and D pins -----------------------------------------------------------------
    # (B2.5 cleanup: `clk_dx` nm more on the left of the CLK pin and `d_dx` nm more on the right of the D pin put a
    # met2 track inside the pin, so that a stacked via lands on the routing grid; B2.4: 0)
    gate_contact(ck - 100, B_Y, (ck - 235, B_Y - 165, ck + 150, B_Y + 165))
    b.pin("CLK", "li1", (ck - 265 - clk_dx, B_Y - 85, ck + 65, B_Y + 85))
    gate_contact(d + 105, B_Y, (d - 30, B_Y - 165, d + 240, B_Y + 165))
    b.pin("D", "li1", (d - 60, B_Y - 85, d + 270 + d_dx, B_Y + 85))
    if pin_access:
        for box in ((ck - 265 - clk_dx, CLK_Y[0], ck + 65, CLK_Y[1]), (d - 60, B_Y - 85, d + 270 + d_dx, D_TOP)):
            rect("li1", *box)
            rect((67, 16), *box)

    # ---- c: n drain into the rail, p drain along the top to the master pass gate ---------
    x_c = cb - 135
    strip(x_c, [720, 1060], y1=T1[1])
    strip(x_c, [2905, 2565, 2225], y0=HC[0])
    x_r = f2 + 245                                                    # riser to the slave p feedback gate
    rect("li1", x_c - 85, T1[0], x_r + 85, T1[1])
    if pin_access:     # the p drain to the n drain and the c rail on met1, over the cb wire between them
        for y in C_MCON:
            mcon(x_c, y)
        half = 115 if "c" in strap else 70
        rect("met1", x_c - half, C_MCON[0], x_c + half, C_MCON[1])
    else:              # the p drain to the master pass gate on li1, under the p row above the D pad
        rect("li1", x_c - 85, HC[0], t1 + 160, HC[1])
    gate_contact(t1 + 75, CM, (t1 - 90, CM - 135, t1 + 240, CM + 135),
                 li=(t1 - 10, T1[0], t1 + 160, CM + 165))             # riser to the master p pass gate
    gate_contact(f1 + 15, A_Y, (f1 - 120, A_Y - 165, f1 + 150, A_Y + 165),
                 li=(f1 - 70, T1[0], f1 + 100, A_Y + 165))
    gate_contact(t2 + 75, B_Y, (t2 - 90, B_Y - 135, t2 + 240, B_Y + 135))
    rect("li1", t2 - 10, T1[0], t2 + 160, B_Y + 85)
    rect("li1", x_r - 85, T1[0], x_r + 85, CS + 85)
    gate_contact(x_r, CS, (f2, CS - 135, f2 + 410, CS + 135))

    # ---- storage nodes: one n and one p junction each, joined on met1 across the c rail ---
    def node(x, p_ys, p_mcon, *, p_y0=None, p_y1=None, leg=0, tag=None):
        """`leg` nm moves the met1 leg to the right of the two contacts; a 140 nm bar along the
        inner edge of each contact pad joins it."""
        strip(x, [720])
        strip(x, p_ys, y0=p_y0, y1=p_y1)
        mcon(x, 720)
        mcon(x, p_mcon)
        if not leg:
            # (B2.5, `strap`: the leg as wide as its two contact pads, one rectangle; B2.4: a 140 nm leg between them)
            half = 115 if tag in strap else 70
            rect("met1", x - half, 720, x + half, p_mcon)
            return
        rect("met1", x - 115, 725, x + leg + 70, 865)
        rect("met1", x - 115, p_mcon - 145, x + leg + 70, p_mcon - 5)
        rect("met1", x + leg - 70, 725, x + leg + 70, p_mcon - 5)

    x_db, x_m, x_mb, x_s = (d + 150 + 155 if low_d else t1 - 135), t1 + 150 + 165, t2 - 135, t2 + 150 + 160
    # The db leg must leave room for a router's via on the D pin: the last mcon centre is 85 nm
    # inside the pin's right edge, the via's met1 pad reaches 145 nm from it (L1M1_PR) and met1
    # spacing is 140 nm. With the leg over its contacts no position on the pin was legal. Only
    # the fast cells (`low_d`) have the room; the conservative ones keep the leg over the contacts.
    db_leg = (d + 270 - 85) + 145 + 140 + 70 - x_db if low_d else 0
    node(x_db, [2905], 2620, p_y0=2500, p_y1=3070, leg=db_leg, tag="db")
    node(x_m, [2885], 2700, p_y0=2615, p_y1=3050, tag="m")
    mb_ys = [2225, 2565, 2905][:mb_cuts]
    node(x_mb, mb_ys, 2225 if mb_cuts == 1 else 2450, p_y0=HC[0], p_y1=max(mb_ys) + 165, tag="mb")
    node(x_s, [2885], 2700, p_y0=2615, p_y1=3050, tag="s")

    # M to the master inverter gate, S to the slave inverter gate: met1 through the contact row
    x_mg = mi + 15
    gate_contact(x_mg, B_Y, (mi - 120, B_Y - 165, mi + 150, B_Y + 165))
    mcon(x_mg, B_Y)
    rect("met1", x_m - 70, B_Y - 70, x_mg + 115, B_Y + 70)
    x_sg = si[0] - 85
    gate_contact(x_sg, B_Y, (x_sg - 135, B_Y - 165, si[0] + 150, B_Y + 165))
    mcon(x_sg, B_Y)
    rect("met1", x_s - 70, B_Y - 70, x_sg + 115, B_Y + 70)
    if slave > 1:
        # (B2.5: s_plate = (bottom, top) of this poly; B2.4: a 170 nm bar) the poly that joins the slave inverter gates
        rect("poly", si[0], *((s_plate[0], si[-1] + 150, s_plate[1]) if s_plate else (B_Y - 85, si[-1] + 150, B_Y + 85)))

    # mb to the master feedback gate: li1 under the p row, over the master inverter
    # (B2.5, `mf_riser`: the riser passes the contact by 80 nm, as the sb riser does; B2.4: a 330 nm pad under it)
    gate_contact(mf + 75, B_Y, (mf - 60, B_Y - 165, mf + 210, B_Y + 165),
                 li=(mf - 10, B_Y - 165, mf + 160, HC[1]) if mf_riser else None)
    rect("li1", mf - 10, B_Y - 85, mf + 160, HC[1])
    rect("li1", mf - 10, HC[0], x_mb + 85, HC[1])

    # ---- sb: slave inverter drain, slave feedback gate and the Q driver gates ------------
    x_sb = si[0] + 235 + sg
    gate_contact(sf + 15, B_Y, (sf - 120, B_Y - 165, sf + 150, B_Y + 165),
                 li=(sf - 70, B_Y - 165, sf + 100, HC[1]))
    rect("li1", sf - 70, HC[0], x_sb + 85, HC[1])
    sb_ys = [2225, 2565, 2905][:sb_cuts]
    strip(x_sb, sb_ys, y0=HC[0], y1=max(sb_ys) + 165)
    strip(x_sb, std_n[:max(1, sb_cuts - 1)], y1=1085)
    x_o = so[0] - 135                                                 # Q driver gate contact
    rect("li1", x_sb - 85, 915, x_sb + 85, HC[1])
    rect("li1", x_sb - 85, B_Y - 85, x_o + 165, B_Y + 85)
    gate_contact(x_o, B_Y, (x_o - 135, B_Y - 165, so[0] + 150, B_Y + 165))
    if outputs > 1:
        # (B2.5: o_plate = (bottom, top) of this poly; B2.4: a 170 nm bar) the poly that joins the Q driver gates
        rect("poly", so[0], *((o_plate[0], so[-1] + 150, o_plate[1]) if o_plate else (B_Y - 85, so[-1] + 150, B_Y + 85)))

    # ---- Q ------------------------------------------------------------------------------
    pins = []
    for k in range(0, outputs, 2):
        x_q = so[k] + 235 + og
        strip(x_q, std_n, y1=2400)
        for y in (2905, 2565, 2225):
            licon(x_q, y)
        rect("li1", x_q - 85, 2060, x_q + 85, 3070)
        pins.append(x_q)
    if len(pins) > 1:
        # (B2.5 cleanup: `q_bar` = (bottom, top) of the li1 bar that joins the Q strips; from 1580 it covers the
        # met1 track y = 1665 where it crosses a met2 track. B2.4: (1680, 1850))
        rect("li1", pins[0] - 85, q_bar[0], pins[-1] + 85, q_bar[1])
    if q_pad:
        # (B2.5 cleanup, `q_pad` = (bottom, top)) the last Q strip is on no met2 track: an li1 pad from the strip
        # to the next met2 track on its right (x = 240 + 480 k), over one met1 track, so that a stacked via lands
        # on the routing grid
        track = 240 + 480 * -(-(pins[-1] - 240) // 480)
        box = (pins[-1] - 85, q_pad[0], track + 85, q_pad[1])
        rect("li1", *box)
        rect((67, 16), *box)
    b.pin("Q", "li1", (pins[-1] - 85, 1800, pins[-1] + 85, 2400))
    return b.build()
