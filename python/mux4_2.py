"""sky130_fd_sc_hs__mux4_2 of sky130_faster B2.5: a transmission-gate multiplexer with gate-only inputs, pins widened in B2.4 and put on the routing grid in B2.5.

B2.5 cleanup (the default; `build(**B24)` rebuilds the B2.4 cell, checked against the release GDS): the li1 pads
of the outer data pins A0 and A2 are shifted 20 nm outwards and 40 nm narrower on the inside, and the S0 pad
starts 40 nm earlier. A0 and A2 then hold the met2 tracks x = 240 and 10320 and S0 the track x = 720: on-grid via
landings A0 2, A2 2, S0 3 (B2.4: none on any pin). Nothing else changes; A1 and A3 cannot reach a track (li1
spacing to their drain strips). The cell was not redrawn beyond that (6 instances in maf32; the S feed limit
found in mux2i applies).

A transmission-gate tree behind input inverters, so every input drives transistor gates only; same
name, pins, logic function and footprint (22 sites) as SkyWater's cell. The release layout is the
drawing plus two npc tabs at the side edges (NPC_EDGE_TABS below). B2.4 widens the data and S0 pins for router
pin access (`pin_access=1` in SIZES; `pin_access=0` draws the B2.3 cell): legal via positions A0 816, A1 576,
A2 816, A3 720, S0 1,476 (B2.3: 48, 48, 48, 48, 20; SkyWater's mux4_2: 357, 306, 1,188, 306, 3,650); S1 is on met1.

Against SkyWater: 32 transistors (stock 28), total W 23.4 um (stock 24.4 um).

Devices of this cell (its CDL; d / g / s nets, W and L in um):

    MN0   nfet_01v8_lvt  d=d0     g=A0     s=VGND   W=0.64   L=0.15
    MN1   nfet_01v8_lvt  d=VGND   g=S0     s=s0b_0  W=0.42   L=0.15
    MP0   pfet_01v8      d=d0     g=A0     s=VPWR   W=1.02   L=0.15
    MP1   pfet_01v8      d=VPWR   g=S0     s=s0b_0  W=0.42   L=0.15
    MN2   nfet_01v8_lvt  d=d0     g=s0b_0  s=m0n    W=0.52   L=0.15
    MN3   nfet_01v8_lvt  d=m0n    g=S0     s=d1     W=0.52   L=0.15
    MN4   nfet_01v8_lvt  d=d1     g=A1     s=VGND   W=0.52   L=0.15
    MN5   nfet_01v8_lvt  d=VGND   g=S1     s=s1b    W=0.52   L=0.15
    MP2   pfet_01v8      d=d0     g=S0     s=m0p    W=1.02   L=0.15
    MP3   pfet_01v8      d=m0p    g=s0b_0  s=d1     W=1.02   L=0.15
    MP4   pfet_01v8      d=d1     g=A1     s=VPWR   W=1.02   L=0.15
    MP5   pfet_01v8      d=VPWR   g=S1     s=s1b    W=0.92   L=0.15
    MN6   nfet_01v8_lvt  d=s0b_1  g=S0     s=VGND   W=0.42   L=0.15
    MN7   nfet_01v8_lvt  d=VGND   g=A2     s=d2     W=0.64   L=0.15
    MP6   pfet_01v8      d=s0b_1  g=S0     s=VPWR   W=0.65   L=0.15
    MP7   pfet_01v8      d=VPWR   g=A2     s=d2     W=1.02   L=0.15
    MN8   nfet_01v8_lvt  d=VGND   g=A3     s=d3     W=0.52   L=0.15
    MN9   nfet_01v8_lvt  d=d3     g=S0     s=m1n    W=0.52   L=0.15
    MN10  nfet_01v8_lvt  d=m1n    g=s0b_1  s=d2     W=0.52   L=0.15
    MP8   pfet_01v8      d=VPWR   g=A3     s=d3     W=1.02   L=0.15
    MP9   pfet_01v8      d=d3     g=s0b_1  s=m1p    W=1.02   L=0.15
    MP10  pfet_01v8      d=m1p    g=S0     s=d2     W=1.02   L=0.15
    MN11  nfet_01v8_lvt  d=m0n    g=s1b    s=n      W=0.52   L=0.15
    MN12  nfet_01v8_lvt  d=n      g=S1     s=m1n    W=0.52   L=0.15
    MP11  pfet_01v8      d=m1p    g=s1b    s=n      W=1.02   L=0.15
    MP12  pfet_01v8      d=n      g=S1     s=m0p    W=1.02   L=0.15
    MN13  nfet_01v8_lvt  d=VGND   g=n      s=X      W=0.63   L=0.15
    MN14  nfet_01v8_lvt  d=X      g=n      s=VGND   W=0.63   L=0.15
    MN15  nfet_01v8_lvt  d=VGND   g=n      s=X      W=0.63   L=0.15
    MP13  pfet_01v8      d=VPWR   g=n      s=X      W=0.84   L=0.15
    MP14  pfet_01v8      d=X      g=n      s=VPWR   W=0.84   L=0.15
    MP15  pfet_01v8      d=VPWR   g=n      s=X      W=0.84   L=0.15

Generate it:  python python/mux4_2.py --out DIR [--compare RELEASE_DIR] [--check]   (see _cells.py)

Design notes
------------

MUX4, drive 2, gate-only data pins: X = A[S1 S0], 30 transistors.

    dk  = !Ak                         four data inverters (their n and p drains tied: d nodes are restored)
    m0n = d0 or d1 through one NMOS each, gated s0b / S0;  m0p the same through PMOS gated S0 / s0b
    m1n, m1p the same for d2, d3
    n   = m0 or m1 through a second level gated by S1 (n path through NMOS, p path through PMOS)
    X   = !n                          output inverter, three fingers

The first level is the transmission-gate pair of mux2.py, but its output is left as two nodes, m0n
on the NMOS side and m0p on the PMOS side: the NMOS path passes lows and the PMOS path passes highs,
so neither needs the other, and each carries half the junction capacitance. A schematic scan puts this at 591 ps against 670 ps with the nodes tied, at SS -40 C. The data
inverter outputs stay tied (untying them gives 799 ps). Every gate node is still a full-swing
static node: dk, s0b, s1b and n are driven to a rail in every state; m0n/m1n only feed NMOS and
m0p/m1p only feed PMOS, which pass their rail level fully.

Pins: A0..A3, S0 and S1 drive gates only.

    left half      d0' [A0] VGND/VPWR [S0a] s0b_a | d0 [Ta] m0 [Tb] d1 [A1] rail [S1] s1b
    middle                                           | L [C1] n [C2] R | rail [O1] X [O2] rail [O3] X
    right half     mirror of the left half without S1: d2' [A2] rail [S0b] s0b_b | d2 [Tc] m1 [Td] d3 [A3] rail

    Ta: n gate s0b, p gate S0 (passes d0 when S0 = 0); Tb: n S0, p s0b (d1); Tc, Td the same for d2, d3
    C1: s1b on both rows: NMOS m0n -> n, PMOS m1p -> n;  C2: S1: NMOS m1n -> n, PMOS m0p -> n

Routing: S0 is one poly bar under the n row from S0a to S0b, which reaches Tb-n and Td-n, plus a
poly bridge under the p row from each S0 inverter to its pair (Ta-p, Tc-p). Each s0b is a li1
track to a contact on Ta-n (Tc-n) whose poly jogs over to Tb-p (Td-p), as in mux2.py. d0 and d2
are met1: the A0 drain strip reaches the pair's d0 junctions on two met1 lines, with one met1 tie
between the n and p junctions at the pair. m0n, m0p, m1n, m1p are met1 lines to the junctions of
C1 and C2. s1b is a li1 track to C1; S1 reaches C2 on met1. n is a li1 track to the output gates.
Dimensions are integer nm.

What sets the numbers (uniform extraction, SS -40 C):

  input charge   A diffusion licon 50 nm from a gate couples about 0.08 fF to it, and on an inverter's
                 own drain that counts twice. With three p licons on every signal junction the data pins
                 took 3.2-3.5 fF, S0 14.9 and S1 7.5 (stock 3.0-3.2, 11.9, 6.9). SIZES keeps one licon
                 per row on each signal junction and puts the drain contacts of A0, A2 and X 90 nm from
                 their gates. The supply junctions keep theirs.
  X rising       is three 0.52 um NMOS in series (stock: three 0.74). No n channel over the S0 bar can
                 be wider than 520 (bar, 210 nm, 130 nm endcap, channel from 615, contact row 275 nm above
                 it). A0 and A2 lie outside the bar and grow downwards from 370 (`wn_a`).
  X falling      is the PMOS path; the data inverter's PMOS is the device that matters most (0.88 um
                 costs 44 ps, 1.255 um gains 31 ps and 0.3 fF on the pin).
  S0 arcs        The bar is 4.4-6.3 kohm of poly from the S0 pin (on the left S0 inverter) to the gates
                 of the right half; with that resistance removed the slowest S0 arc drops by 70 ps. The
                 right pair is therefore the slow one, and its S0 inverter (`wp_s_right`) is the one
                 worth its gate width. `riser=1` feeds the bar from its middle instead: 2.3-4.4 kohm to
                 every gate, 9 ps on the slowest arc, and it uses the 205 nm that the contact spacing
                 needs, so it is not the default. A metal S0 line cannot leave the left half: the d0
                 junctions and their two met1 lines enclose the S0 inverter.
"""

from solfeda import CellBuilder

from _ptl import BAR, E, L, NB1, PT, Row, ladder

# The first draft (2026-11-28 02:00): every signal junction fully contacted at the minimum gate
# pitch. 728.9 ps, with 3.2-3.5 fF on the data pins, 14.9 fF on S0 and 7.5 fF on S1. build(**DRAFT_A).
DRAFT_A = dict(wn_d=520, wp_d=1020, wn_s=520, wp_s=1020, wn_t=520, wp_t=1020, wn_u=520, wp_u=1020,
               wn_s1=520, wp_s1=1020,
               wp_s_left=None, wp_s_right=None,    # p width of each S0 inverter when they differ (else wp_s)
               wn_o=630, wp_o=840, n_out=3,                            # wp_o at most 900 under the n contact
               wn_a=520,    # n width of the two outer data inverters (A0, A2), which the S0 bar does not pass
                            # under: above 520 their channel starts at NB_A instead of NB1
               gd=135,      # gate edge to drain contact centre of the outer data inverters
               jd=270,      # width of the d1/d3 junction between Tb (Td) and the inner data inverter
               gs=135,      # gate edge to s0b contact centre of the S0 inverters
               gs1=135,     # the same for the S1 inverter
               gx=135,      # gate edge to X contact centre of the output
               kp=3,        # p licons on a signal junction that leaves on met1 (d, m, the second level)
               kt=3,        # p licons on a junction that only ties its n and p halves (d1, d3, s0b, s1b)
               kxn=2, kxp=2,    # n and p licons on each X strip
               riser=0,     # 1: the S0 pin is a poly riser from the middle of the S0 bar, between the second
                            # level and the output, instead of a contact on the left S0 inverter
               pa_outer=(120, 40),   # growth of the outer data pad to the outside / inside (see PIN_ACCESS below)
               pin_access=0,    # 1 (B2.4): the data pins widened along x and the S0 pin widened and lengthened
                                # (PIN_ACCESS), for router landing sites: 48 / 20 in B2.3
               tall=0)      # 1: the li1 of the data pins and of the S0 pin is lengthened along y to TALL where
                            # its neighbours allow, so a via fits on the met1 tracks at 1295 and 1665;
                            # 0: the 170 x 330 contact pads (each 110 nm of li1 beside a drain strip adds charge)
# The cell: input charge at the stock cell's level. One licon per row on every signal junction, the
# contacts of the outer data inverters and of X 90 nm from their gates, 0.64 um NMOS on the two data
# inverters the S0 bar does not pass under, and S0 and S1 inverters no larger than their load needs.
# The S0 inverter beside the pin is the smaller one: the right pair sees S0 through the bar and is
# the slow one, so at equal S0 charge 0.42/0.65 um is 20 ps faster than 0.56/0.56.
SIZES = dict(DRAFT_A, wn_a=640, wn_s=420, wp_s_left=420, wp_s_right=650, wp_s1=920, gd=175, gx=175,
             kp=1, kt=1, kxn=1, kxp=1, tall=1, pin_access=1, pa_outer=(140, 0))
TALL = (1160, 1800)
# pin_access (nm, in half coordinates): the outer data pad grows 120 to the outside and 40 to the inside, the inner one
# 140 away from its inverter's drain strip; the S0 pad grows 170 short of the outer data pad and up to S0_TOP, where
# a landing still clears the met1 line over the p row
PIN_ACCESS = dict(outer=(120, 40), inner=140, s0_top=2190)
# B2.5 cleanup, `pa_outer` in SIZES: the outer data pad grows 140 to the outside and 0 to the inside instead. Its
# outer edge then holds the met2 track x = 240 (10320 in the right half) and the S0 pad, which starts 170 nm from
# it, holds the track x = 720: A0, A2 and S0 get on-grid via landings (B2.4: none). `pa_outer=(120, 40)` is B2.4.
B24 = dict(pa_outer=(120, 40))     # the B2.4 drawing: build(**B24)
NB_A = 370                     # n channel bottom of the outer data inverters when wider than 520 (lvtn from 190)
N_CUT = 515                    # first n licon of a channel that starts at 370 (licon.5c), as solfeda.process.sky130.columns
YL = 1410                      # contact row of the pads (190 nm above 1135)
YJ = 1475                      # s0b poly jog
YB = 1835                      # S0 bridge under the p row
YN = 1830                      # li1 track of n, 170 nm above the 1575 top of the S1 contact
Y_N1 = 760                     # met1 lines on the n row
Y_P1, Y_P2 = 2430, 2800        # met1 lines on the p row


class Side:
    """Drawing in left-half coordinates; a mirrored side maps x to width - x and swaps junction order."""

    def __init__(self, r, width, mirror):
        self.r, self.w, self.mirror = r, width, mirror

    def x(self, v):
        return self.w - v if self.mirror else v

    def xs(self, a, b):
        return (self.w - b, self.w - a) if self.mirror else (a, b)

    def rect(self, layer, x0, y0, x1, y1):
        a, b = self.xs(x0, x1)
        self.r.b.rect(layer, a, y0, b, y1)

    def poly(self, x0, y0, x1, y1):
        self.rect("poly", x0, y0, x1, y1)

    def li(self, x0, y0, x1, y1):
        self.rect("li1", x0, y0, x1, y1)

    def m1(self, x0, y0, x1, y1):
        self.rect("met1", x0, y0, x1, y1)

    def island(self, row, gates, left, right):
        """gates: [(left poly edge, y0, y1, (left net, gate, right net))] in half coordinates."""
        if self.mirror:
            gates = [(self.w - x - L, y0, y1, (n[2], n[1], n[0])) for x, y0, y1, n in gates]
            left, right = self.w - right, self.w - left
        self.r.island(row, gates, left=left, right=right)

    def strip(self, x, ys, y0=None, y1=None):
        return self.r.strip(self.x(x), ys, y0, y1)

    def pad(self, x, y, poly, li):
        px = self.xs(poly[0], poly[2])
        lx = self.xs(li[0], li[2])
        return self.r.pad(self.x(x), y, (px[0], poly[1], px[1], poly[3]), (lx[0], li[1], lx[1], li[3]))

    def mcon(self, x, y, along="y"):
        self.r.mcon(self.x(x), y, along)

    def pin(self, name, layer, x0, y0, x1, y1):
        a, b = self.xs(x0, x1)
        self.r.b.pin(name, layer, (a, y0, b, y1))


def near(ys, y, count):
    """The `count` licon positions of a ladder nearest to y (a met1 landing), in order."""
    return sorted(sorted(ys, key=lambda v: abs(v - y))[:count])


def strip_to(s, x, ys, ym, **ends):
    """A licon strip whose li1 also covers a met1 landing at ym."""
    y0 = ends.pop("y0", min(min(ys) - 165, ym - 85))
    y1 = ends.pop("y1", max(max(ys) + 165, ym + 85))
    return s.strip(x, ys, y0=y0, y1=y1)


def half(s, k, sz, *, s1=True, gap_s=400, s0pad=None):
    """One side: data inverters A(2k), A(2k+1), select inverter, first-level pair. Returns positions."""
    a, b = f"A{2 * k}", f"A{2 * k + 1}"
    da, db, sb, mn, mp = f"d{2 * k}", f"d{2 * k + 1}", f"s0b_{k}", f"m{k}n", f"m{k}p"
    wn_d, wp_d, wn_s, wp_s, wn_t, wp_t = (sz[q] for q in ("wn_d", "wp_d", "wn_s", "wp_s", "wn_t", "wp_t"))
    wn_a, gd, jd, gs, kp, kt = (sz[q] for q in ("wn_a", "gd", "jd", "gs", "kp", "kt"))
    s0pad = s1 if s0pad is None else s0pad
    nb_a = NB1 if wn_a <= YL - 275 - NB1 else NB_A                    # a wider outer inverter grows downwards
    ya = nb_a + 145                                                    # its n licon (515 when it starts at 370)
    nt, pb = NB1 + wn_t, PT - wp_t
    if max(wn_t, wn_s, wn_d) > YL - 85 - 190 - NB1 or nb_a + wn_a > YL - 275:
        raise ValueError(f"n widths at most {YL - 275 - NB1} nm under the contact row ({YL - 275 - NB_A} for wn_a)")
    if min(pb, PT - wp_s) < YB + 150 + 75:
        raise ValueError(f"wp_t and wp_s at most {PT - YB - 225} nm under the S0 bridge")
    p_d = ladder(PT - wp_d, PT, first=175 if wp_d >= 1240 else 145, pitch=445 if wp_d >= 1240 else 340)
    p_t = ladder(pb, PT)
    p_s = ladder(PT - wp_s, PT)
    yn = NB1 + 145
    # ---- x positions -------------------------------------------------------------------------
    x_dd = 135 + E + 85                           # drain of the A(2k) inverter, outer end
    c_a = x_dd + gd
    c_s = c_a + L + gap_s                         # S0 inverter
    x_r = (c_a + L + c_s) // 2 // 5 * 5           # shared supply junction
    x_sb = c_s + L + gs
    i1r = x_sb + 85 + E
    x_d = i1r + 270 + E + 85                      # open junction of the pair
    c_ta = x_d + 135
    x_m = c_ta + L + 135
    c_tb = c_ta + L + 270
    x_d1 = c_tb + L + 135
    c_b = c_tb + L + max(jd, 270 if wp_d <= wp_t else 325)         # a taller A inverter keeps 250 nm of its own
    x_r1 = c_b + L + (135 if not s1 else (590 // 2))
    pos = dict(x_dd=x_dd, c_a=c_a, c_s=c_s, x_r=x_r, x_sb=x_sb, x_d=x_d, c_ta=c_ta, x_m=x_m, c_tb=c_tb,
               x_d1=x_d1, c_b=c_b)

    # ---- transistors -------------------------------------------------------------------------
    s.island("n", [(c_a, nb_a, nb_a + wn_a, (da, a, "VGND")), (c_s, NB1, NB1 + wn_s, ("VGND", "S0", sb))],
             left=135, right=i1r)
    s.island("p", [(c_a, PT - wp_d, PT, (da, a, "VPWR")), (c_s, PT - wp_s, PT, ("VPWR", "S0", sb))],
             left=135, right=i1r)
    tail_n = [(c_b, NB1, NB1 + wn_d, (db, b, "VGND"))]
    tail_p = [(c_b, PT - wp_d, PT, (db, b, "VPWR"))]
    if s1:
        c_s1 = c_b + L + 590
        pos["c_s1"] = c_s1
        x_s1b = c_s1 + L + sz["gs1"]
        pos["x_s1b"] = x_s1b
        tail_n.append((c_s1, NB1, NB1 + sz["wn_s1"], ("VGND", "S1", "s1b")))
        tail_p.append((c_s1, PT - sz["wp_s1"], PT, ("VPWR", "S1", "s1b")))
        end = x_s1b + 85 + E
        x_r1 = c_b + L + 295
    else:
        end = c_b + L + 135 + 85 + E
        x_r1 = c_b + L + 135
    pos.update(x_r1=x_r1, end=end)
    s.island("n", [(c_ta, NB1, nt, (da, sb, mn)), (c_tb, NB1, nt, (mn, "S0", db))] + tail_n,
             left=x_d - 85 - E, right=end)
    s.island("p", [(c_ta, pb, PT, (da, "S0", mp)), (c_tb, pb, PT, (mp, sb, db))] + tail_p,
             left=x_d - 85 - E, right=end)

    # ---- poly --------------------------------------------------------------------------------
    s.poly(c_a, nb_a - 130, c_a + L, PT + 130)                         # A(2k)
    s.poly(c_s, BAR[0], c_s + L, PT + 130)                             # S0 inverter, from the bar
    s.poly(c_tb, BAR[0], c_tb + L, nt + 130)                           # Tb-n, S0, from the bar
    s.poly(c_s, YB, c_ta + L, YB + 150)                                # S0 bridge to Ta-p
    s.poly(c_ta, YB, c_ta + L, PT + 130)
    s.poly(c_ta, NB1 - 130, c_ta + L, YJ + 150)                        # Ta-n, s0b
    s.poly(c_ta, YJ, c_tb + L, YJ + 150)                               # s0b jog to Tb-p
    s.poly(c_tb, YJ, c_tb + L, PT + 130)
    s.poly(c_b, NB1 - 130, c_b + L, PT + 130)                          # A(2k+1)
    if s1:
        s.poly(c_s1, NB1 - 130, c_s1 + L, PT + 130)                    # S1 inverter

    # ---- pads --------------------------------------------------------------------------------
    xp = c_a - 55                                                      # A(2k) over its drain junction
    s.pad(xp, YL, (xp - 135, YL - 165, c_a + L, YL + 165), (xp - 85, YL - 165, xp + 85, YL + 165))
    # npc out to the cell's side edge, as the stock cells have it: stopping 155-195 nm short leaves
    # less than npc.2's 270 nm to the npc of an abutting cell (row.side)
    s.rect("npc", 0, YL - 185, xp - 185, YL + 185)
    if sz["tall"]:                                                     # 170 nm clear of the d' strips
        lo = max(max(ya + 165, Y_N1 + 85) + 170, TALL[0])
        hi = min(min(near(p_d, Y_P1, kp)[0] - 165, Y_P1 - 85) - 170, TALL[1])
        s.li(xp - 85, lo, xp + 85, hi)
        s.pin(a, "li1", xp - 85, lo, xp + 85, hi)
        if sz["pin_access"]:
            wide = (xp - 85 - sz["pa_outer"][0], lo, xp + 85 + sz["pa_outer"][1], hi)
            s.li(*wide)
            s.rect((67, 16), *wide)
    else:
        s.pin(a, "li1", xp - 85, YL - 165, xp + 85, YL + 165)
    if s0pad:                                                          # S0 pin over the supply junction
        xq = c_s - 55
        s.pad(xq, YL, (xq - 135, YL - 165, c_s + L, YL + 165), (xq - 85, YL - 165, xq + 85, YL + 165))
        lo = YL - 165
        if sz["tall"]:                                                 # down to the 1295 track, clear of x_r
            lo = min(lo, max((N_CUT + 340 if nb_a != NB1 and gap_s >= 400 else yn) + 165 + 170, 1210))
            s.li(xq - 85, lo, xq + 85, YL + 165)
        s.pin("S0", "li1", xq - 85, lo, xq + 85, YL + 165)
        if sz["pin_access"]:
            wide = (xp + 85 + sz["pa_outer"][1] + 170, lo, xq + 85, PIN_ACCESS["s0_top"])
            s.li(*wide)
            s.rect((67, 16), *wide)
        s.rect("npc", xp + 185, YL - 185, xq - 185, YL + 185)           # one npc over both pads
    xc = c_ta - 55                                                     # s0b contact on Ta-n
    s.pad(xc, YL, (xc - 135, YL - 165, c_ta + L, YL + 165), (xc - 85, YL - 165, xc + 85, YL + 165))
    s.li(x_sb - 85, YL - 85, xc + 85, YL + 85)
    xb = c_b + L + 55                                                  # A(2k+1) over its supply junction
    s.pad(xb, YL, (c_b, YL - 165, xb + 135, YL + 165), (xb - 85, YL - 165, xb + 85, YL + 165))
    if sz["tall"]:                                                     # 170 nm clear of the supply strips
        lo, hi = max(yn + 165 + 170, TALL[0]), min(ladder(PT - wp_d, PT, first=400)[0] - 165 - 170, TALL[1])
        s.li(xb - 85, lo, xb + 85, hi)
        s.pin(b, "li1", xb - 85, lo, xb + 85, hi)
        if sz["pin_access"]:
            s.li(xb - 85, lo, xb + 85 + PIN_ACCESS["inner"], hi)
            s.rect((67, 16), xb - 85, lo, xb + 85 + PIN_ACCESS["inner"], hi)
    else:
        s.pin(b, "li1", xb - 85, YL - 165, xb + 85, YL + 165)

    # ---- diffusion contacts ------------------------------------------------------------------
    # A licon next to a gate couples about 0.08 fF to it, and twice that in effect on an inverter's
    # own drain, so the signal junctions carry no more licons than their current needs (kp, kt).
    y_pm = Y_P2 if k else Y_P1                                         # where m(k)p leaves on met1
    s.strip(x_dd, [ya], y1=max(ya + 165, Y_N1 + 85))                   # d' split around the A pad
    strip_to(s, x_dd, near(p_d, Y_P1, kp), Y_P1)
    # supply junction: two licons under the taller outer inverter where the junction is wide enough
    # for its diffusion to pass them (the 400 nm junction that also holds the S0 pad)
    s.strip(x_r, [yn] if nb_a == NB1 or gap_s < 400 else [N_CUT, N_CUT + 340], y0=85)
    s.strip(x_r, ladder(PT - min(wp_d, wp_s), PT, first=400) or ladder(PT - min(wp_d, wp_s), PT)[-1:], y1=3245)
    s.strip(x_sb, [yn] + p_s[:kt])                                     # s0b
    s.strip(x_d, [yn])                                                 # d, split around the s0b track
    strip_to(s, x_d, near(p_t, Y_P1, kp), Y_P1)
    s.strip(x_m, [yn])                                                 # m n and m p, apart
    strip_to(s, x_m, near(p_t, y_pm, kp), y_pm)
    s.strip(x_d1, [yn] + p_t[:kt])                                     # d(2k+1), tied
    s.strip(x_r1, [yn], y0=85)
    # beside the pad row the supply strip is 295 nm from the A gate; at the half's end it is 50 nm
    # from it, where one licon is enough for one finger and halves the pin's coupling to the rail
    s.strip(x_r1, ladder(PT - wp_d, PT, first=400)[:None if s1 or kp > 1 else 1], y1=3245)
    if s1:
        s.strip(pos["x_s1b"], [yn] + ladder(PT - sz["wp_s1"], PT)[:kt])   # s1b

    # ---- met1: d(2k) from the inverter drain to the pair, tied at the pair ---------------------
    for y in (Y_N1, Y_P1):
        s.mcon(x_dd, y)
        s.mcon(x_d, y)
        s.m1(x_dd - 115, y - 70, x_d + 115, y + 70)
    s.m1(x_d - 115, Y_N1 - 145, x_d + 115, Y_P1 + 145)
    # m(k)n and m(k)p leave the pair on met1
    s.mcon(x_m, Y_N1)
    s.mcon(x_m, y_pm)
    return pos


def draw(name="sky130_fd_sc_hs__mux4_2", *, width=10560, **sizes):
    sz = {**SIZES, **sizes}
    r = Row(name, width, ("A0", "A1", "A2", "A3", "S0", "S1", "VGND", "VNB", "VPB", "VPWR", "X"))
    b = r.b
    szl = dict(sz, wp_s=sz["wp_s_left"] or sz["wp_s"])
    szr = dict(sz, wp_s=sz["wp_s_right"] or sz["wp_s"])
    riser = sz["riser"]

    def gap(q):                                                        # a step between the inverters needs 325
        return 270 if q["wn_s"] == q["wn_a"] and q["wp_s"] == q["wp_d"] else 325

    left = half(Side(r, width, False), 0, szl, s1=True, s0pad=not riser, gap_s=gap(szl) if riser else 400)
    kp, gx = sz["kp"], sz["gx"]
    right = half(Side(r, width, True), 1, szr, s1=False, gap_s=gap(szr))
    yn = NB1 + 145
    r.poly(left["c_s"], BAR[0], width - right["c_s"], BAR[1])         # the S0 bar from S0a to S0b
    # ---- second level: L [C1] n [C2] R ----------------------------------------------------------
    wn_u, wp_u = sz["wn_u"], sz["wp_u"]
    x_l = left["end"] + 270 + E + 85
    c1 = x_l + 135
    x_n = c1 + L + 135
    c2 = c1 + L + 270
    x_rr = c2 + L + 135
    l2r = x_rr + 85 + E
    r.island("n", [(c1, NB1, NB1 + wn_u, ("m0n", "s1b", "n")), (c2, NB1, NB1 + wn_u, ("n", "S1", "m1n"))],
             left=x_l - 85 - E, right=l2r)
    r.island("p", [(c1, PT - wp_u, PT, ("m1p", "s1b", "n")), (c2, PT - wp_u, PT, ("n", "S1", "m0p"))],
             left=x_l - 85 - E, right=l2r)
    r.poly(c1, NB1 - 130, c1 + L, PT + 130)
    r.poly(c2, NB1 - 130, c2 + L, PT + 130)
    p_u = ladder(PT - wp_u, PT, first=175 if wp_u >= 1240 else 145, pitch=445 if wp_u >= 1240 else 340)
    r.strip(x_l, [yn])
    strip_to(r, x_l, near(p_u, Y_P2, kp), Y_P2)
    r.strip(x_n, [yn] + p_u[:kp])
    r.strip(x_rr, [yn])
    # R p: contacts from 175 nm into the channel span; the top one widened on li1 instead of
    # extended, so the n track at YN passes 170 nm below the strip
    r_p = [max(PT - wp_u + 175, YN + 85 + 170 + 165) + k * 340 for k in range(min(kp, 3) if kp > 1 else 2)]
    for y in r_p:
        b.cut("licon", x_rr, y)
    r.li(x_rr - 85, r_p[0] - 165, x_rr + 85, r_p[-1] + 85)
    r.li(x_rr - 165, r_p[-1] - 85, x_rr + 165, r_p[-1] + 85)
    xc = c1 - 55                                                       # s1b contact on C1 over L
    r.pad(xc, YL, (xc - 135, YL - 165, c1 + L, YL + 165), (xc - 85, YL - 165, xc + 85, YL + 165))
    r.li(left["x_s1b"] - 85, YL - 85, xc + 85, YL + 85)
    xs = c2 + L + 55                                                   # S1 contact on C2 over R
    r.pad(xs, YL, (c2, YL - 165, xs + 135, YL + 165), (xs - 85, YL - 165, xs + 85, YL + 165))
    # ---- output: rail [O1] X [O2] rail [O3] X ---------------------------------------------------
    n_out, wn_o, wp_o = sz["n_out"], sz["wn_o"], sz["wp_o"]
    # With the riser the gap holds the S0 pad: 210 nm of poly spacing to the S1 pad on C2 and to the
    # output gate pad puts its centre 275 nm from each island.
    o_l = l2r + (550 if riser else 270)
    if riser:
        xg = l2r + 275
        r.poly(xg - 75, BAR[0], xg + 75, YL - 165)
        r.pad(xg, YL, (xg - 135, YL - 165, xg + 135, YL + 165), (xg - 85, YL - 165, xg + 85, YL + 165))
        lo = Y_N1 + 70 + 140 + 60 if sz["tall"] else YL - 165         # a via there clears the m1n line
        r.li(xg - 85, lo, xg + 85, YL + 165)
        b.pin("S0", "li1", (xg - 85, lo, xg + 85, YL + 165))
    x_s = o_l + E + 85
    outs, jx = [x_s + 135], []                                         # X junctions (even) are 2 gx wide
    for k in range(n_out):
        jx.append(outs[-1] + L + (gx if k % 2 == 0 else 135))
        outs.append(jx[-1] + (gx if k % 2 == 0 else 135))
    outs.pop()
    o_r = jx[-1] + 85 + E

    gn, gp = [], []
    for k, x in enumerate(outs):
        left_net = "VGND" if k % 2 == 0 else "X"
        right_net = "X" if k % 2 == 0 else "VGND"
        gn.append((x, NB1, NB1 + wn_o, (left_net, "n", right_net)))
        gp.append((x, PT - wp_o, PT, (left_net.replace("VGND", "VPWR"), "n", right_net.replace("VGND", "VPWR"))))
        r.poly(x, NB1 - 130, x + L, PT + 130)
    r.island("n", gn, left=o_l, right=o_r)
    r.island("p", gp, left=o_l, right=o_r)
    if n_out > 1:
        r.poly(outs[0], YN - 75, outs[-1] + L, YN + 75)
    n_o = ladder(NB1, NB1 + wn_o)
    p_o = ladder(PT - wp_o, PT)
    r.strip(x_s, n_o[:1], y0=85)
    r.strip(x_s, p_o, y1=3245)
    for k, x in enumerate(jx):
        if k % 2 == 0:
            r.strip(x, n_o[:sz["kxn"]] + p_o[:sz["kxp"]])
            b.pin("X", "li1", (x - 85, 1450, x + 85, 2050))
        else:
            r.strip(x, n_o[:1], y0=85)
            r.strip(x, p_o, y1=3245)
    r.li(jx[0] - 85, YL - 85, jx[-1] + 85, YL + 85)                    # the X strips joined on li1
    xo = outs[0] - 55                                                  # n contact on the output gates
    r.pad(xo, YN, (xo - 135, YN - 165, outs[0] + L, YN + 165), (xo - 85, YN - 165, xo + 85, YN + 165))
    r.li(x_n - 85, YN - 85, xo + 85, YN + 85)
    if o_r + 270 > width - right["end"]:
        raise ValueError(f"output ends at {o_r}, right half starts at {width - right['end']}: "
                         f"{o_r + 270 - width + right['end']} nm too wide")
    # ---- met1 links -----------------------------------------------------------------------------
    xm0, xm1 = left["x_m"], width - right["x_m"]
    r.mcon(x_l, yn)
    r.m1(xm0 - 115, Y_N1 - 70, x_l + 115, Y_N1 + 70)                  # m0n -> C1 n
    r.mcon(x_rr, Y_P1)
    r.m1(xm0 - 115, Y_P1 - 70, x_rr + 115, Y_P1 + 70)                 # m0p -> C2 p
    r.mcon(x_rr, yn)
    r.m1(x_rr - 115, Y_N1 - 70, xm1 + 115, Y_N1 + 70)                 # m1n -> C2 n
    r.mcon(x_l, Y_P2)
    r.m1(x_l - 115, Y_P2 - 70, xm1 + 115, Y_P2 + 70)                  # m1p -> C1 p
    # S1: S1 inverter pad -> C2 pad
    xs1 = left["c_s1"] - 55
    r.pad(xs1, YL, (xs1 - 135, YL - 165, left["c_s1"] + L, YL + 165), (xs1 - 85, YL - 165, xs1 + 85, YL + 165))
    b.pin("S1", "li1", (xs1 - 85, YL - 165, xs1 + 85, YL + 165))
    xa1 = left["c_b"] + L + 55
    r.npc.append((xa1 + 185, YL - 185, xs1 - 185, YL + 185))          # one npc over the A1 and S1 pads
    r.mcon(xs1, YL)
    r.mcon(xs, YL, along="x")
    r.m1(xs1 - 115, YL - 115, xs + 145, YL + 115)
    # The S1 net is on met1 here, over its li1 pad: without a met1 pin shape and label an abstract
    # generator files this met1 under obstructions and no route can reach S1.
    b.pin("S1", "met1", (xs1 - 115, YL - 115, xs + 145, YL + 115))
    b.rect((68, 16), xs1 - 115, YL - 145, xs1 + 115, YL + 145)        # and the taller landing at its left end
    wide_a = sz["wn_a"] > YL - 275 - NB1
    if riser:                                                          # one npc over the S1, S0 and n pads
        r.npc.append((xs + 185, YL - 185, xg - 185, YL + 185))
        r.npc.append((xg - 185, YL + 185, xg + 185, YN + 185))
        r.npc.append((xg + 185, YN - 185, xo - 185, YN + 185))
    r.implants(n_top=NB1 + max(sz["wn_t"], sz["wn_d"], wn_u, wn_o), n_bottom=NB_A if wide_a else NB1,
               notches=[(xo - 85 - 110, xo + 85 + 110, YN + 85 + 110)])
    return r.build()


# npc band fix (2026-11-28): the first layout carried npc to its side edges at y 1.225 to 1.595 um only.
# Next to cells whose npc band crosses the edge at 1.330 to 1.700 um the merged npc then had a 0.265 um
# neck (Pegasus npc.1). Two tabs make the band at both edges run from 1.225 to 1.700 um; nothing else changes.
NPC_EDGE_TABS = [(0, 1595, 270, 1700), (10290, 1595, 10560, 1700)]


def build(name="sky130_fd_sc_hs__mux4_2", *, npc_band=True, **sizes):
    """The drawing (`draw`) plus the npc tabs at the side edges (`npc_band=False` leaves them out)."""
    cell = draw(name, **sizes)
    if not npc_band:
        return cell
    if cell.width_nm != 10560:
        raise ValueError("NPC_EDGE_TABS are placed for the 10.56 um cell")
    b = CellBuilder.from_cell(cell)
    b.rects("npc", NPC_EDGE_TABS)
    return b.build()


RELEASED = {}  # the options that give the cell in the release

if __name__ == "__main__":
    from _cells import main

    main(build, "mux4_2", RELEASED)
