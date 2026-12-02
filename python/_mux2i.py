"""Transmission-gate MUX2I with gate-only inputs: Y = !(S ? A1 : A0), 18 transistors at drive 2.

    sb = !S                          select inverter, `ms` fingers
    d0 = !A0, d1 = !A1               data inverters, `mi` fingers each
    Y  = d0 when S = 0               transmission gate T0 (n gate sb, p gate S), `m` fingers
    Y  = d1 when S = 1               transmission gate T1 (n gate S, p gate sb), `m` fingers

Every pin drives gates only. The transmission gates are drawn "swapped": in
the n row the junctions read d0 Y d1 Y d0 ... and in the p row d1 Y d0 Y d1 ..., so the n device of T0
and the p device of T1 share one full-height poly column (sb), and so do the n device of T1 and the
p device of T0 (S). Columns run sb S S sb sb S S sb ...; no poly crossing is needed.

    island     select        A0 inverters          transmission gates (m = 2)          A1 inverters
    n row   VGND [S] sb | d0 [A0] VGND [A0] d0 | d0 [sb] Y [S] d1 [S] Y [sb] d0 | d1 [A1] VGND [A1] d1
    p row   VPWR [S] sb | d0 [A0] VPWR [A0] d0 | d1 [sb] Y [S] d0 [S] Y [sb] d1 | d1 [A1] VPWR [A1] d1

Routing. S: poly bar under the n row from the select inverter to every S column (the other n channels
start at 615 nm, above it). sb: contacts at YL on the sb columns (one pad per adjacent sb pair and at
the island ends), joined on met1 at YL and taken to the select inverter's drain over the A0 inverters at
1950 nm. Y: full-height li1 strips joined by li1 at YH = YL + 340 (the pin). d0: the n-row d0 junctions
and the right d0 strip of the A0 inverters on a li1 track under the n contacts (255-425 nm), the p-row d0
junctions and every A0-inverter d0 strip on met1 at 2400 nm. d1: the p-row d1 junctions and the left d1
strip of the A1 inverters on a li1 track over the p contacts (2905-3075 nm), the n-row d1 junctions and
every A1-inverter d1 strip on met1 at 760 nm. Data inverter gates are joined by poly bridges at YL and
contacted once (the pin). Dimensions are integer nm.

Used by mux2i_2.py and mux2i_4.py (sky130_faster B2.5); `mux2i` is the drawing.
"""
from _ptl import BAR, L, PT, Row, ladder

NB1 = 615                    # n channel bottom over the S bar
NB2 = 370                    # select inverter n channel bottom (lvtn from 190: row.flip)
YL = 1410                    # contact row; with the S pad's band, npc at the left edge spans 1225-1700
YH = YL + 340                # Y join (li1)
Y_SB = 1950                  # sb met1 over the A0 inverters (clear of the A0 pin's access)
Y_D0 = 2400                  # d0 met1
Y_D1 = 760                   # d1 met1
LI_D0 = (255, 425)           # d0 li1 under the n contacts
LI_D1 = (2905, 3075)         # d1 li1 over the p contacts
PITCH = L + 270              # gate pitch across a contacted junction

SIZES = dict(wn_s=740, wp_s=1255, wn_i=520, wp_i=1255, wn_t=520, wp_t=1255)


B24 = dict(s_bar=None, bridge_h=85, s_track=False, m1_plain=False)     # the B2.4 drawing


def mux2i(name=None, *, m=2, mi=None, ms=None, width=None, ox=None, s_bar=None, bridge_h=85, s_track=False,
          m1_plain=False, **sizes):
    """m transmission-gate fingers per gate, mi data-inverter fingers (default m), ms select fingers (1 or 2).

    s_bar     None: B2.4's S poly bar under the n row, 150 nm (105-255). (top_select, top_rest): the bar is taller,
              up to `top_select` under the select inverter (its n channel starts at 370: at most 295) and up to
              `top_rest` under the other islands (their n channels start at 615: at most 540). S reaches the last
              transmission-gate column through this bar: 27 squares of poly in mux2i_2 at 150 nm.
    bridge_h  half height of the poly bridges between the data-inverter gate columns: 85 (B2.4) or 165 (as tall
              as the contact pad: one rectangle less to step around, less resistance)
    """
    # (B2.5 cleanup, `m1_plain`) the contact pads of the met1 bars lie along the bars and the bars reach the pads'
    # ends: plain rectangles instead of bars with pads 30 nm taller. B2.4: pads across the bars.
    # `m1_plain="tall"`: the bars are as tall as the pads instead (290 nm), pads across them as in B2.4.
    AL, E = ("x", 145) if m1_plain is True or m1_plain == 1 else ("y", 115)
    H = 145 if m1_plain == "tall" else 115
    s = {**SIZES, **sizes}
    wn_s, wp_s, wn_i, wp_i, wn_t, wp_t = (s[k] for k in ("wn_s", "wp_s", "wn_i", "wp_i", "wn_t", "wp_t"))
    mi = m if mi is None else mi
    ms = (2 if m >= 4 else 1) if ms is None else ms
    if max(wn_i, wn_t) > YL - 240 - NB1 or wn_s > YL - 240 - NB2:
        raise ValueError("n channels must end 75 nm under the contact pads")
    if ms not in (1, 2):
        raise ValueError("ms is 1 or 2")
    starts, x = [], 260
    for k in (ms, mi, 2 * m, mi):                                      # first junction strip of each island
        starts.append(x)
        x += k * PITCH + 520
    end = starts[-1] + mi * PITCH + 125
    if width is None:
        width = -(-(end + 135) // 480) * 480
    ox = (width - end - 135) // 2 // 5 * 5 if ox is None else ox
    r = Row(name or f"tg_mux2i_{m}", width, ("A0", "A1", "S", "VGND", "VNB", "VPB", "VPWR", "Y"))
    b = r.b
    X = lambda v: v + ox                                               # noqa: E731

    def cols(start, k):
        return [start + 135 + i * PITCH for i in range(k)]

    def juncs(start, k):
        return [start + j * PITCH for j in range(k + 1)]

    def rail(row):
        return "VGND" if row == "n" else "VPWR"

    yn = NB1 + 145
    p_full = ladder(PT - wp_i, PT, first=175 if wp_i >= 1240 else 145, pitch=445 if wp_i >= 1240 else 340)

    # ---- select inverter: RAIL [S] sb ( [S] RAIL ) ------------------------------------------------
    s0 = starts[0]
    n_s = ladder(NB2, NB2 + wn_s)
    p_s = ladder(PT - wp_s, PT, first=175 if wp_s >= 1240 else 145, pitch=445 if wp_s >= 1240 else 340)
    cs, js = cols(s0, ms), juncs(s0, ms)
    snet = ["RAIL", "sb", "RAIL"][: ms + 1]
    for row, y0, y1 in (("n", NB2, NB2 + wn_s), ("p", PT - wp_s, PT)):
        r.island(row, [(X(c), y0, y1, tuple(rail(row) if n == "RAIL" else n for n in (snet[i], "S", snet[i + 1])))
                       for i, c in enumerate(cs)], left=X(s0 - 125), right=X(js[-1] + 125))
    for j, xj in zip(snet, js):
        if j == "RAIL":
            r.strip(X(xj), n_s, y0=85)
            r.strip(X(xj), p_s, y1=3245)
        else:
            r.strip(X(xj), n_s + p_s)
            r.mcon(X(xj), Y_SB, along=AL)
            x_sb = xj
    for c in cs:
        r.poly(X(c), BAR[0], X(c) + L, PT + 130)
    xp = cs[0] - 55                                                    # S pin pad left of the first column
    # S pin li1 grown over the split rail strips (170 nm clear of both) for router access points
    s_li = (X(s0) - 85, n_s[-1] + 165 + 170, X(xp) + 85, p_s[0] - 165 - 170)
    if s_track:
        # (B2.5 cleanup) the pad runs on to the met2 track x = 240, between the rail strips: an on-grid via landing
        s_li = (min(s_li[0], 240 - 85), s_li[1], s_li[2], s_li[3])
    r.pad(X(xp), YL, (X(xp) - 135, YL - 165, X(cs[0]) + L, YL + 165), li=s_li)
    b.pin("S", "li1", s_li)
    # npc out to the left edge and the edge band 1225-1700 (`row.side` in solfeda.process.sky130.periphery), as mux2.py
    r.npc.append((0, YL - 185, X(xp) + 185, YL + 185))
    r.npc.append((0, YL - 185, 270, YL + 290))

    # ---- data inverters ----------------------------------------------------------------------
    def inverter(start, pin, d, last_is_d):
        """mi fingers; junction nets alternate d / RAIL with d at the end facing the gates."""
        c, j = cols(start, mi), juncs(start, mi)
        net = [d if ((mi - k) % 2 == 0) == last_is_d else "RAIL" for k in range(mi + 1)] if last_is_d else \
              [d if k % 2 == 0 else "RAIL" for k in range(mi + 1)]
        for row, y0, y1 in (("n", NB1, NB1 + wn_i), ("p", PT - wp_i, PT)):
            r.island(row, [(X(x), y0, y1, tuple(rail(row) if n == "RAIL" else n for n in (net[i], pin, net[i + 1])))
                           for i, x in enumerate(c)], left=X(start - 125), right=X(j[-1] + 125))
        for x in c:
            r.poly(X(x), NB1 - 130, X(x) + L, PT + 130)
        for i in range(mi - 1):                                        # poly bridges across the gaps at YL
            r.poly(X(c[i]) + L, YL - bridge_h, X(c[i + 1]), YL + bridge_h)
        rails = [k for k, n in enumerate(net) if n == "RAIL"]
        k = rails[len(rails) // 2]                                     # one pad, in a RAIL gap
        if 0 < k < mi:
            xc = j[k]
            poly = (X(c[k - 1]), YL - 165, X(c[k]) + L, YL + 165)
        elif k == 0:
            xc = c[0] - 55
            poly = (X(xc) - 135, YL - 165, X(c[0]) + L, YL + 165)
        else:
            xc = c[-1] + L + 55
            poly = (X(c[-1]), YL - 165, X(xc) + 135, YL + 165)
        li = (X(xc) - 85, YL - 165, X(xc) + 85, YL + 165)
        if 0 < k < mi:                                                 # between two d strips: grow for access
            li = (X(xc) - 165, yn + 165 + 170, X(xc) + 165, p_full[0] - 165 - 170)
        r.pad(X(xc), YL, poly, li=li)
        b.pin(pin, "li1", li)
        strips = {}
        for k, (n, xj) in enumerate(zip(net, j)):
            if n == "RAIL":
                r.strip(X(xj), [yn], y0=85)
                r.strip(X(xj), p_full, y1=3245)
            else:
                strips[k] = xj
        return c, j, net, strips, xc

    c0, j0, net0, d0_strips, xa0 = inverter(starts[1], "A0", "d0", True)
    c1, j1, net1, d1_strips, xa1 = inverter(starts[3], "A1", "d1", False)
    if xa1 + 185 > width - 270 - ox:                                   # pad npc near the right edge: reach it
        r.npc.append((X(xa1) - 185, YL - 185, width, YL + 185))
        r.npc.append((width - 270, YL - 185, width, YL + 290))

    # ---- transmission gates ------------------------------------------------------------------
    st = starts[2]
    ct, jt = cols(st, 2 * m), juncs(st, 2 * m)
    gate = ["sb" if i % 4 in (0, 3) else "S" for i in range(2 * m)]

    def tnet(k, row):
        if k % 2:
            return "Y"
        first = (k % 4 == 0)
        return ("d0" if first else "d1") if row == "n" else ("d1" if first else "d0")

    for row, y0, y1 in (("n", NB1, NB1 + wn_t), ("p", PT - wp_t, PT)):
        r.island(row, [(X(x), y0, y1, (tnet(i, row), gate[i], tnet(i + 1, row))) for i, x in enumerate(ct)],
                 left=X(st - 125), right=X(jt[-1] + 125))
    for x, g in zip(ct, gate):
        r.poly(X(x), BAR[0] if g == "S" else NB1 - 130, X(x) + L, PT + 130)
    last_s = max(x for x, g in zip(ct, gate) if g == "S")
    if s_bar is None:
        r.poly(X(cs[0]), BAR[0], X(last_s) + L, BAR[1])                # S bar
    else:
        split = X(js[-1] + 125) + 75                                   # 75 nm right of the select inverter's n active
        r.poly(X(cs[0]), BAR[0], X(last_s) + L, s_bar[0])
        if s_bar[1] > s_bar[0]:
            r.poly(split, BAR[0], X(last_s) + L, s_bar[1])

    pb = PT - wp_t
    p_y = ladder(pb, PT, first=145, top=2735)                          # Y and d0: under the d1 li1 track
    p_x = ladder(pb, PT, first=330, top=2735)                          # cross junctions: over the Y join
    p_x1 = ladder(pb, PT, first=330, top=LI_D1[1])
    if p_x[0] - 165 < YH + 85 + 170:
        raise ValueError("p cross strips reach the Y join")
    pads, ys = [], []
    for k, xj in enumerate(jt):
        if k % 2:                                                      # Y: full strip
            r.strip(X(xj), [yn] + p_y)
            ys.append(xj)
        elif k % 4 == 0:                                               # n d0 (down to the li1 track), p d1 (up)
            r.strip(X(xj), [yn], y0=LI_D0[0])
            r.strip(X(xj), p_x1, y1=LI_D1[1])
        else:                                                          # n d1 (met1), p d0 (met1)
            r.strip(X(xj), [yn])
            r.mcon(X(xj), Y_D1, along=AL)
            r.strip(X(xj), p_x)
            r.mcon(X(xj), Y_D0, along=AL)
        if k % 4 == 0:                                                 # sb pads at sb-sb gaps and the ends
            left = gate[k - 1] == "sb" if k > 0 else None
            right = gate[k] == "sb" if k < 2 * m else None
            if left and right:
                xc, poly = xj, (X(ct[k - 1]), YL - 165, X(ct[k]) + L, YL + 165)
            elif right and k == 0:                                     # contact over the end junction, clear of Y
                xc = xj
                poly = (X(xc) - 135, YL - 165, X(ct[0]) + L, YL + 165)
            elif left and k == 2 * m:
                xc = xj
                poly = (X(ct[-1]), YL - 165, X(xc) + 135, YL + 165)
            else:
                continue
            r.pad(X(xc), YL, poly, li=(X(xc) - 165, YL - 85, X(xc) + 165, YL + 85))
            r.mcon(X(xc), YL, along="x")
            pads.append(xc)
    b.pin("Y", "li1", (X(ys[0]) - 85, YH + 200, X(ys[0]) + 85, YH + 600))
    if len(ys) > 1:
        r.li(X(ys[0]) - 85, YH - 85, X(ys[-1]) + 85, YH + 85)

    # ---- sb on met1: drain strip -> over the A0 inverters at Y_SB -> down to YL -> the pads ----------
    r.m1(X(x_sb) - E, Y_SB - H, X(pads[0]) + 115, Y_SB + H)
    r.m1(X(pads[0]) - 115, YL - 115, X(pads[0]) + 115, Y_SB + 115)
    r.m1(X(pads[0]) - 145, YL - 115, X(pads[-1]) + 145, YL + 115)

    # ---- d0: li1 under the n contacts, met1 at Y_D0 ---------------------------------------------
    d0_n = [xj for k, xj in enumerate(jt) if k % 4 == 0]
    d0_p = [xj for k, xj in enumerate(jt) if k % 4 == 2]
    a0_last = max(d0_strips.values())
    for xj in d0_strips.values():
        r.strip(X(xj), [yn] + p_full, y0=LI_D0[0] if xj == a0_last else None)
        r.mcon(X(xj), Y_D0, along=AL)
    r.li(X(a0_last) - 85, LI_D0[0], X(d0_n[-1]) + 85, LI_D0[1])
    r.m1(X(min(d0_strips.values())) - E, Y_D0 - H, X(max(d0_p)) + E, Y_D0 + H)

    # ---- d1: li1 over the p contacts, met1 at Y_D1 ----------------------------------------------
    d1_p = [xj for k, xj in enumerate(jt) if k % 4 == 0]
    d1_n = [xj for k, xj in enumerate(jt) if k % 4 == 2]
    a1_first = min(d1_strips.values())
    for xj in d1_strips.values():
        r.strip(X(xj), [yn] + p_full, y1=LI_D1[1] if xj == a1_first else None)
        r.mcon(X(xj), Y_D1, along=AL)
    r.li(X(d1_p[0]) - 85, LI_D1[0], X(a1_first) + 85, LI_D1[1])
    r.m1(X(min(d1_n)) - E, Y_D1 - H, X(max(d1_strips.values())) + E, Y_D1 + H)

    r.implants(n_top=max(NB1 + wn_i, NB1 + wn_t, NB2 + wn_s), n_bottom=NB2)
    return r.build()
