#!/usr/bin/env python3
"""Figures and the cell table of the sky130_faster README: stock SkyWater cells against this library's cells.

  python3 docs/figures/make_cell_figures.py --stock STOCK_RELEASE [--release RELEASE] [--out DIR] [--cells a,b,...]

STOCK_RELEASE is a release folder of the unmodified sky130_fd_sc_hs Cadence kit 2026.11.27 (its tech/ and library/).
RELEASE is this library (default: the repository root, two levels above this script). Needs numpy, matplotlib and Pillow.

For each of the 34 cells (32 replaced cells against their stock cell; nand2_12 and nand2_16 against stock nand2_8,
the nearest stock cell) it writes into DIR (default: this script's folder). Timing and input capacitance compare
RELEASE/lib/ (our cells, Spectre) with the stock cells' Spectre Liberty RELEASE/lib/stock_spectre/ (`--stock-lib`),
both from Spectre on Quantus extractions with settle-window pin capacitance; schematics and sizes come from STOCK:

  schematic/<cell>.png                                transistor schematics from the CDL, stock above, ours below,
                                                      at most 640 px wide; schematic/full/<cell>.png full size
  schematic/<cell>_new.png                            for the new cells (nand2_12, nand2_16): their schematic alone,
                                                      at most 1600 px (also `--new-schematics`, which needs no stock)
  cells.json                                          per cell: sites, area, devices, delay and input-capacitance
                                                      changes (below)

The layout pictures (layout/) and the pin-access counts (pin_access.json) come from SolfEDA's renderer,
`python/render_cells.py` of the repository; SolfEDA has no schematic renderer, so the schematics are drawn here
with matplotlib. `--readme-table` prints the README's cell table and its 'Cell layouts' section and writes the detail page `../cell_specs.md`
(every pin's capacitance and access, slowest arcs, picture links) from cells.json and pin_access.json.

Schematics: the devices of each cell, read from the CDL, are grouped into channel-connected stages (devices joined
through source / drain, supplies excluded), and each stage is reduced to series / parallel networks between its
nodes: pull-up networks from VPWR above each node, pull-down networks to VGND below it, pass networks (for example
a transmission gate) between two nodes. Parallel fingers with the same gate and the same source / drain nets are
drawn once, labelled with their count and width (`2x0.74` = two fingers of W = 0.74 um; L = 0.15 um unless a
device is labelled W/L). Internal nets get short names (n1, n2, ...) unless the CDL already has one. Orange marks a
device (after merging fingers) whose size differs from its counterpart in the other cell or which has no
counterpart; devices are paired by their place in the circuit (gate net, source / drain nets, refined until
stable), not by their names.

Delay: from the TT 25 C, 1.80 V and SS -40 C, 1.60 V Liberty files of each release, every timing arc's
cell_rise / cell_fall interpolated bilinearly at an input slew of SLEW and an output load of LOAD (below). An arc is
(related pin, pin, edge, `when`); the arcs of a cell and its stock cell are the same. "mean" is the mean over the
arcs of (ours / stock - 1); "slowest" is the change of the largest delay over all arcs (flip-flops: CLK -> Q).
Input capacitance: the `capacitance` of each input pin in the TT file, ours / stock - 1.
"""
import argparse
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Circle

HERE = Path(__file__).resolve().parent
PREFIX = 'sky130_fd_sc_hs__'
REPLACED = ['inv_2', 'inv_4', 'nand2_1', 'nand2_2', 'nand2_8', 'nand3_2', 'nand4_2', 'and2_2', 'and2_4', 'xor2_1',
            'xor2_2', 'xor2_4', 'xnor2_1', 'xnor2_2', 'mux2_1', 'mux2_2', 'mux2i_1', 'mux2i_2', 'mux2i_4', 'mux4_2',
            'a21oi_1', 'a21oi_2', 'a22oi_1', 'a22oi_2', 'a222oi_1', 'a222oi_2', 'o21ai_1', 'o21ai_2', 'o22ai_1',
            'o22ai_2', 'dfxtp_2', 'dfxtp_4']
NEW = {'nand2_12': 'nand2_8', 'nand2_16': 'nand2_8'}       # new cell -> the stock cell it is compared with
CELLS = REPLACED + list(NEW)
KIND = {**{c: 'hand-drawn' for c in ('inv_2', 'inv_4', 'nand2_1', 'nand2_2', 'nand3_2', 'nand4_2', 'and2_2', 'and2_4',
                                     'xor2_2', 'xor2_4', 'dfxtp_2', 'dfxtp_4')},
        'nand2_8': 'hand-drawn, narrower',
        **{c: 'stock circuit, resized' for c in ('xor2_1', 'xnor2_1', 'xnor2_2', 'mux2_1', 'mux2_2', 'mux2i_1', 'a21oi_1',
                                                  'a21oi_2', 'a22oi_1', 'a22oi_2', 'a222oi_1', 'a222oi_2', 'o21ai_1',
                                                  'o21ai_2', 'o22ai_1', 'o22ai_2')},
        'mux2i_2': 'input inverters + transmission gates', 'mux2i_4': 'input inverters + transmission gates',
        'mux4_2': 'transmission-gate tree', 'nand2_12': 'new, hand-drawn', 'nand2_16': 'new, hand-drawn'}
SLEW, LOAD = 0.06, 0.010                                  # ns, pF: the typical point of the timing table
SITE_W, ROW_H = 0.48, 3.33
RAILS = ('VPWR', 'VGND')
# colours (the assignment-report figure palette)
INK, MUTED, HL = '#1d1d1b', '#6b6a64', '#d9661f'
plt.rcParams.update({'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False})


# ------------------------------------------------------------------------------------------------ CDL
class Dev:
    def __init__(self, name, kind, d, g, s, w, l, nf=1, widths=None):
        self.name, self.kind, self.d, self.g, self.s, self.w, self.l, self.nf = name, kind, d, g, s, w, l, nf
        self.widths = widths or [w]
        self.changed = False

    def label(self):
        ws = sorted(set(round(x, 4) for x in self.widths))
        if self.nf > 1 and len(ws) == 1:
            t = '%dx%s' % (self.nf, fmt(ws[0]))
        elif self.nf > 1:
            t = '%s (%d)' % (fmt(self.w), self.nf)
        else:
            t = fmt(self.w)
        if abs(self.l - 0.15) > 1e-6:
            t += '/' + fmt(self.l)
        return t


def fmt(x):
    return ('%.3f' % x).rstrip('0').rstrip('.')


def read_cdl(path, cells):
    want = {PREFIX + c for c in cells}
    out, cur = {}, None
    for line in Path(path).read_text().splitlines():
        t = line.split()
        if not t or t[0].startswith('*'):
            continue
        if t[0].lower() == '.subckt':
            cur = t[1] if t[1] in want else None
            if cur:
                out[cur] = {'ports': t[2:], 'devs': []}
        elif t[0].lower() == '.ends':
            cur = None
        elif cur and t[0][0] in 'Mm':
            kv = dict(x.split('=', 1) for x in t[6:] if '=' in x)
            kind = 'p' if 'pfet' in t[5] else 'n'
            out[cur]['devs'].append(Dev(t[0], kind, t[1], t[2], t[3], float(kv['w']), float(kv['l'])))
    return out


def merge_fingers(devs):
    groups = defaultdict(list)
    for d in devs:
        groups[(d.kind, d.g, frozenset((d.d, d.s)), round(d.l, 4))].append(d)
    out = []
    for (kind, g, sd, l), ds in groups.items():
        a, b = sorted(sd) if len(sd) == 2 else (next(iter(sd)),) * 2
        out.append(Dev(ds[0].name, kind, a, g, b, sum(x.w for x in ds), l, len(ds), [x.w for x in ds]))
    return sorted(out, key=lambda d: d.name)


# ------------------------------------------------------------------- pairing of devices (changed = orange)
def signatures(devs, ports):
    """Structural label of each device: colour refinement on the device / net graph, sizes excluded."""
    nets = {n for d in devs for n in (d.d, d.g, d.s)}
    lab = {('n', n): (n if n in ports else 'int') for n in nets}
    lab.update({('d', i): '%s%.3f' % (d.kind, d.l) for i, d in enumerate(devs)})
    adj = defaultdict(list)
    for i, d in enumerate(devs):
        for role, n in (('g', d.g), ('sd', d.d), ('sd', d.s)):
            adj[('d', i)].append((role, ('n', n)))
            adj[('n', n)].append((role, ('d', i)))
    for _ in range(6):
        new = {k: hashlib.sha1(repr((v, sorted((r, lab[m]) for r, m in adj[k]))).encode()).hexdigest()[:16]
               for k, v in lab.items()}
        lab = new
    return [lab[('d', i)] for i in range(len(devs))]


def mark_changes(a, b):
    """Mark devices of a and b (finger-merged) that have no same-sized counterpart in the other cell."""
    sa, sb = signatures(a['devs'], set(a['ports'])), signatures(b['devs'], set(b['ports']))
    for devs, sigs, odevs, osigs in ((a['devs'], sa, b['devs'], sb), (b['devs'], sb, a['devs'], sa)):
        pool = defaultdict(list)
        for d, s in zip(odevs, osigs):
            pool[s].append(round(d.w, 4))
        for d, s in zip(devs, sigs):
            w = round(d.w, 4)
            if w in pool[s]:
                pool[s].remove(w)
            else:
                d.changed = True


# ----------------------------------------------------------------------- series / parallel reduction
def rev(e):
    if e[0] == 'dev':
        return e
    if e[0] == 's':
        return ('s', [rev(x) for x in reversed(e[1])])
    return ('p', [(rev(x), k) for x, k in e[1]])


def sig(e):
    if e[0] == 'dev':
        d = e[1]
        return ('dev', d.kind, d.g, round(d.w, 4), d.nf, d.changed)
    if e[0] == 's':
        return ('s', tuple(sig(x) for x in e[1]))
    return ('p', tuple(sorted((sig(x), k) for x, k in e[1])))


def gate_key(e):
    if e[0] == 'dev':
        return e[1].g + ':' + e[1].kind
    return '(' + ','.join(gate_key(x if e[0] == 's' else x[0]) for x in e[1]) + ')'


def par(children):
    """Parallel composition; identical branches are drawn once with a count."""
    flat = []
    for c in children:
        if c[0] == 'p':
            flat += [x for x, k in c[1] for _ in range(k)]
        else:
            flat.append(c)
    groups = {}
    for c in flat:
        groups.setdefault(sig(c), [c, 0])[1] += 1
    items = sorted(((c, k) for c, k in groups.values()), key=lambda ck: gate_key(ck[0]))
    return items[0][0] if len(items) == 1 and items[0][1] == 1 else ('p', items)


def reduce_stage(devs, keep):
    """Edges (u, v, expr) between the stage's nodes; nets in keep (rails, ports, gate nets) are never removed."""
    edges = [[d.d, d.s, ('dev', d)] for d in devs]
    while True:
        changed = False
        # parallel
        byp = {}
        for e in edges:
            byp.setdefault(frozenset((e[0], e[1])), []).append(e)
        if any(len(v) > 1 for v in byp.values()):
            edges = []
            for k, es in byp.items():
                u = es[0][0]
                exprs = [x[2] if x[0] == u else rev(x[2]) for x in es]
                edges.append([u, es[0][1], par(exprs) if len(exprs) > 1 else exprs[0]])
            changed = True
        # series
        deg = Counter()
        for u, v, _ in edges:
            deg[u] += 1
            deg[v] += 1
        for n, k in deg.items():
            if k == 2 and n not in keep:
                e1, e2 = [e for e in edges if n in (e[0], e[1])]
                a = e1[0] if e1[1] == n else e1[1]
                b = e2[1] if e2[0] == n else e2[0]
                if a == b:
                    continue
                x1 = e1[2] if e1[1] == n else rev(e1[2])
                x2 = e2[2] if e2[0] == n else rev(e2[2])
                parts = (x1[1] if x1[0] == 's' else [x1]) + (x2[1] if x2[0] == 's' else [x2])
                edges = [e for e in edges if e is not e1 and e is not e2] + [[a, b, ('s', parts)]]
                changed = True
                break
        if not changed:
            return edges


def stages(cell):
    devs, ports = cell['devs'], cell['ports']
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for d in devs:
        nodes = [n for n in (d.d, d.s) if n not in RAILS]
        for n in nodes:
            find(n)
        if len(nodes) == 2:
            parent[find(nodes[0])] = find(nodes[1])
    groups = defaultdict(list)
    for d in devs:
        n = d.d if d.d not in RAILS else d.s
        groups[find(n)].append(d)
    gates = {d.g for d in devs}
    keep = set(RAILS) | set(ports) | gates
    out = []
    for ds in groups.values():
        edges = reduce_stage(ds, keep)
        nodes = sorted({n for u, v, _ in edges for n in (u, v) if n not in RAILS})
        ins = {d.g for d in ds}
        out.append({'devs': ds, 'edges': edges, 'nodes': nodes, 'ins': ins})
    # order the stages by signal flow (inputs first); feedback loops are cut where they close
    order, done, avail = [], set(), set(ports) - set(RAILS)
    rest = list(out)
    while rest:
        ready = [s for s in rest if s['ins'] <= avail | set(s['nodes'])]
        s = min(ready or rest, key=lambda s: (len(s['ins'] - avail - set(s['nodes'])),
                                              -len(s['ins'] & avail), s['nodes']))
        rest.remove(s)
        s['before'] = set(avail)
        order.append(s)
        avail |= set(s['nodes'])
    return order


# --------------------------------------------------------------------------------------- drawing
U = 0.40                       # inches per drawing unit
FS = 7.0                       # font size (pt)
CW = FS * 0.60 / 72 / U        # character width in units
LEAD, CH = 0.38, 0.62          # lead length, channel length: a device is 2 * LEAD + CH long
GAP, BUS = 0.30, 0.22


class Canvas:
    def __init__(self):
        self.lines, self.thick, self.texts, self.circles, self.dots = [], [], [], [], []
        self.xmin = self.ymin = 1e9
        self.xmax = self.ymax = -1e9

    def grow(self, x, y):
        self.xmin, self.xmax = min(self.xmin, x), max(self.xmax, x)
        self.ymin, self.ymax = min(self.ymin, y), max(self.ymax, y)

    def line(self, p, q, color=INK, lw=0.9):
        self.lines.append((p, q, color, lw))
        self.grow(*p)
        self.grow(*q)

    def text(self, x, y, s, ha='left', va='center', color=INK, size=FS, weight='normal', style='normal'):
        self.texts.append((x, y, s, ha, va, color, size, weight, style))
        w = len(s) * CW * size / FS
        x0 = x - w if ha == 'right' else x - w / 2 if ha == 'center' else x
        self.grow(x0, y - 0.18)
        self.grow(x0 + w, y + 0.18)

    def dot(self, x, y):
        self.dots.append((x, y))


def tlen(s):
    return len(s) * CW


def measure(e, orient):
    """(gate-side extent, other-side extent, length) of an expression drawn vertically ('v') or horizontally ('h')."""
    if e[0] == 'dev':
        d = e[1]
        g, w = disp(d.g), d.label()
        if orient == 'v':
            return 0.75 + tlen(g) + 0.08, 0.12 + tlen(w), 2 * LEAD + CH
        return 0.78 + 0.42, 0.16 + 0.40, max(2 * LEAD + CH, tlen(g) + 0.3, tlen(w) + 0.3)
    if e[0] == 's':
        ms = [measure(x, orient) for x in e[1]]
        return max(m[0] for m in ms), max(m[1] for m in ms), sum(m[2] for m in ms)
    ms = [(measure(x, orient), k) for x, k in e[1]]
    width = 0.0
    spines = []
    for i, ((a, b, _), k) in enumerate(ms):
        if i:
            width += a
        spines.append(width)
        width += b + GAP + (tlen('x%d' % k) + 0.1 if k > 1 else 0)
    mid = (spines[0] + spines[-1]) / 2
    left = max(mid - s + m[0] for s, (m, _) in zip(spines, ms))
    right = max(s - mid + m[1] + (tlen('x%d' % k) + 0.15 if k > 1 else 0) for s, (m, k) in zip(spines, ms))
    return left, right, max(m[2] for m, _ in ms) + 2 * BUS


def to_xy(orient, x0, y0, u, v):
    """Local (u across, v along) -> page; v grows downwards ('v') or to the right ('h'); gate side is -u."""
    return (x0 + u, y0 - v) if orient == 'v' else (x0 + v, y0 - u)


def draw(cv, e, orient, x0, y0, v0, length):
    """Draw e with its spine at u = 0, from v0 to v0 + length (wire fills the part it does not need)."""
    m = measure(e, orient)
    pad = (length - m[2]) / 2
    P = lambda u, v: to_xy(orient, x0, y0, u, v)
    if pad > 1e-9:
        cv.line(P(0, v0), P(0, v0 + pad))
        cv.line(P(0, v0 + length - pad), P(0, v0 + length))
    v = v0 + max(pad, 0)
    if e[0] == 'dev':
        device(cv, e[1], orient, x0, y0, v)
    elif e[0] == 's':
        for x in e[1]:
            L = measure(x, orient)[2]
            draw(cv, x, orient, x0, y0, v, L)
            v += L
    else:
        ms = [(measure(x, orient), k) for x, k in e[1]]
        width, spines = 0.0, []
        for i, ((a, b, _), k) in enumerate(ms):
            if i:
                width += a
            spines.append(width)
            width += b + GAP + (tlen('x%d' % k) + 0.1 if k > 1 else 0)
        mid = (spines[0] + spines[-1]) / 2
        spines = [s - mid for s in spines]
        inner = m[2] - 2 * BUS
        cv.line(P(spines[0], v), P(spines[-1], v))
        cv.line(P(spines[0], v + m[2]), P(spines[-1], v + m[2]))
        for s, ((x, k), (mm, _)) in zip(spines, zip(e[1], ms)):
            cv.line(P(s, v), P(s, v + BUS))
            cv.line(P(s, v + m[2] - BUS), P(s, v + m[2]))
            draw_at(cv, x, orient, x0, y0, s, v + BUS, inner)
            if k > 1:
                px, py = P(s + mm[1] + 0.05, v + m[2] / 2)
                if orient == 'v':
                    cv.text(px, py, 'x%d' % k, ha='left', color=MUTED, weight='bold')
                else:
                    cv.text(px, py + 0.05, 'x%d' % k, ha='center', va='bottom', color=MUTED, weight='bold')


def draw_at(cv, e, orient, x0, y0, u, v0, length):
    """draw() with the spine moved to u."""
    if orient == 'v':
        draw(cv, e, orient, x0 + u, y0, v0, length)
    else:
        draw(cv, e, orient, x0, y0 - u, v0, length)


def device(cv, d, orient, x0, y0, v):
    col = HL if d.changed else INK
    lw = 1.5 if d.changed else 0.9
    P = lambda u, vv: to_xy(orient, x0, y0, u, vv)
    a, b = v + LEAD, v + LEAD + CH
    cv.line(P(0, v), P(0, a), col, lw)
    cv.line(P(0, a), P(-0.14, a), col, lw)
    cv.line(P(-0.14, a), P(-0.14, b), col, lw * 1.6)       # channel
    cv.line(P(-0.14, b), P(0, b), col, lw)
    cv.line(P(0, b), P(0, b + LEAD), col, lw)
    cv.line(P(-0.27, a + 0.06), P(-0.27, b - 0.06), col, lw)  # gate plate
    mid = (a + b) / 2
    start = -0.27
    if d.kind == 'p':
        cx, cy = P(-0.335, mid)
        cv.circles.append((cx, cy, 0.065, col, lw))
        start = -0.40
    cv.line(P(start, mid), P(-0.75, mid), col, lw)
    g = disp(d.g)
    gx, gy = P(-0.80, mid)
    wx, wy = P(0.10, mid)
    port = d.g in CUR_PORTS
    if orient == 'v':
        cv.text(gx, gy, g, ha='right', color=col if d.changed else INK, weight='bold' if port else 'normal')
        cv.text(wx, wy, d.label(), ha='left', color=col if d.changed else MUTED, size=FS - 0.5)
    else:
        gx, gy = P(-0.78, mid)
        wx, wy = P(0.16, mid)
        cv.text(gx, gy + 0.02, g, ha='center', va='bottom', color=col if d.changed else INK,
                weight='bold' if port else 'normal')
        cv.text(wx, wy - 0.02, d.label(), ha='center', va='top', color=col if d.changed else MUTED, size=FS - 0.5)


NAMES = {}
CUR_PORTS = set()


def disp(net):
    return NAMES.get(net, net)


def name_nets(cell, order):
    names, k = {}, 1
    ok = re.compile(r'^[A-Za-z][A-Za-z0-9]{0,3}$')
    for s in order:
        for n in s['nodes'] + sorted(s['ins']):
            if n in names or n in RAILS:
                continue
            if n in cell['ports'] or ok.match(n):
                names[n] = n
            else:
                while 'n%d' % k in names.values() or 'n%d' % k in cell['ports']:
                    k += 1
                names[n] = 'n%d' % k
                k += 1
    return names


def layout_stage(s):
    """Columns (node order) and the drawing extents of one stage."""
    up, dn, pas = {}, {}, []
    for u, v, e in s['edges']:
        if u in RAILS and v in RAILS:
            continue
        if u == 'VPWR' or v == 'VPWR':
            n, x = (v, e) if u == 'VPWR' else (u, rev(e))
            up[n] = x
        elif u == 'VGND' or v == 'VGND':
            n, x = (u, e) if v == 'VGND' else (v, rev(e))
            dn[n] = x
        else:
            pas.append((u, v, e))
    nbr = defaultdict(list)
    for u, v, _ in pas:
        nbr[u].append(v)
        nbr[v].append(u)
    def late(n):          # gates of the node's own pull-up / pull-down that are not known before the stage
        gs = set()
        for e in (up.get(n), dn.get(n)):
            stack = [e] if e else []
            while stack:
                x = stack.pop()
                if x[0] == 'dev':
                    gs.add(x[1].g)
                else:
                    stack += [y if x[0] == 's' else y[0] for y in x[1]]
        return len(gs - s.get('before', set())) if gs else 99
    order, seen = [], set()
    for start in sorted(s['nodes'], key=lambda n: (len(nbr[n]) > 1, late(n), n)):
        if start in seen:
            continue
        stack = [start]
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            order.append(n)
            stack += sorted(set(nbr[n]) - seen, reverse=True)
    return order, up, dn, pas


LANE = 1.9                     # distance between the node row and the lanes of pass networks below it


def ext(e, k):
    return measure(e, 'v')[k] if e is not None else 0.2


def render_cell(cell, ax_title):
    """Draw one cell on a fresh Canvas; returns it.

    Each stage is a row of node columns: pull-up network above the node, pull-down below. A pass network between
    two neighbouring columns sits on the node row; one between columns further apart sits on a lane below the node
    row (wires that cross without a dot are not connected)."""
    global NAMES, CUR_PORTS
    order = stages(cell)
    NAMES = name_nets(cell, order)
    CUR_PORTS = set(cell['ports'])
    cv = Canvas()
    plans = []
    for s in order:
        cols, up, dn, pas = layout_stage(s)
        idx = {n: i for i, n in enumerate(cols)}
        near, far, used = [], [], set()
        for a, b, e in pas:
            if idx[a] > idx[b]:
                a, b, e = b, a, rev(e)
            if idx[b] - idx[a] == 1 and (a, b) not in used:
                near.append((a, b, e))
                used.add((a, b))
            else:
                far.append((a, b, e))
        plans.append((cols, up, dn, near, far))
    top = max([measure(x, 'v')[2] for p in plans for x in p[1].values()] + [1.0]) + 0.35
    x = 0.0
    placed = []
    for cols, up, dn, near, far in plans:
        pos, left, right = {}, {}, {}
        longest = max([measure(e, 'h')[2] for *_, e in near + far] + [0])
        for i, n in enumerate(cols):
            left[n] = max(ext(up.get(n), 0), ext(dn.get(n), 0))
            right[n] = max(ext(up.get(n), 1), ext(dn.get(n), 1), tlen(disp(n)) + 0.25)
            if i:
                link = [e for a, b, e in near if b == n and a == cols[i - 1]]
                gap = measure(link[0], 'h')[2] + 0.5 if link else 0.5
                if far:
                    gap = max(gap, longest + 0.6)
                x += gap
            x += left[n]
            pos[n] = x
            x += right[n]
        # lanes for the pass networks between columns that are not neighbours (greedy interval colouring)
        lanes = []
        for a, b, e in sorted(far, key=lambda f: (pos[f[1]] - pos[f[0]], pos[f[0]])):
            iv = (pos[a] - 0.1, pos[b] + 0.1)
            k = 0
            while k < len(lanes) and any(not (iv[1] < o[0] or iv[0] > o[1]) for o in lanes[k]):
                k += 1
            if k == len(lanes):
                lanes.append([])
            lanes[k].append(iv)
            placed.append((a, b, e, k + 1, pos, cols, left, right))
        plans_pos = (pos, len(lanes))
        placed.append(('stage', cols, up, dn, near, plans_pos))
        x += 1.0
    nl = max([p[5][1] for p in placed if p[0] == 'stage'] + [0])
    bot = max([measure(x_, 'v')[2] + 0.35 + LANE * p[5][1] for p in placed if p[0] == 'stage'
               for x_ in p[3].values()] + [1.35 + LANE * nl])
    for p in placed:
        if p[0] != 'stage':
            a, b, e, k, pos, cols, left, right = p
            y = -LANE * k
            L = measure(e, 'h')[2]
            ia, ib = cols.index(a), cols.index(b)
            mid = (ia + ib) / 2
            best = min(range(ia, ib), key=lambda i: abs(i + 0.5 - mid))
            lo, hi = pos[cols[best]] + 0.25, pos[cols[best + 1]] - 0.25
            x0 = (lo + hi - L) / 2
            cv.line((pos[a], 0), (pos[a], y))
            cv.line((pos[a], y), (x0, y))
            draw(cv, e, 'h', 0, y, x0, L)
            cv.line((x0 + L, y), (pos[b], y))
            cv.line((pos[b], y), (pos[b], 0))
            cv.dot(pos[a], y)
            cv.dot(pos[b], y)
            continue
        _, cols, up, dn, near, (pos, _) = p
        for a, b, e in near:
            L = measure(e, 'h')[2]
            x0 = pos[a] + (pos[b] - pos[a] - L) / 2
            cv.line((pos[a], 0), (x0, 0))
            draw(cv, e, 'h', 0, 0, x0, L)
            cv.line((x0 + L, 0), (pos[b], 0))
        for n in cols:
            xc = pos[n]
            if n in up:                     # pull-up network hangs from VPWR
                L = measure(up[n], 'v')[2]
                draw(cv, up[n], 'v', xc, top, 0, L)
                cv.line((xc, top - L), (xc, 0))
            if n in dn:                     # pull-down network stands on VGND
                L = measure(dn[n], 'v')[2]
                draw(cv, dn[n], 'v', xc, -bot + L, 0, L)
                cv.line((xc, 0), (xc, -bot + L))
            cv.dot(xc, 0)
            port = n in cell['ports']
            cv.text(xc + 0.08, 0.16, disp(n), ha='left', va='bottom', weight='bold' if port else 'normal',
                    color=INK if port else MUTED, size=FS + (0.5 if port else 0), style='normal' if port else 'italic')
    x0, x1 = min(cv.xmin, 0) - 0.3, max(cv.xmax, x - 1.0) + 0.3
    cv.line((x0, top), (x1, top), INK, 1.2)
    cv.line((x0, -bot), (x1, -bot), INK, 1.2)
    cv.text(x0 - 0.1, top, 'VPWR', ha='right', weight='bold', size=FS)
    cv.text(x0 - 0.1, -bot, 'VGND', ha='right', weight='bold', size=FS)
    cv.title = ax_title
    # the drawing represents every transistor exactly once (fingers and identical branches counted)
    drawn = sum(fingers(e) for s in order for *_, e in s['edges'])
    if drawn != sum(d.nf for d in cell['devs']):
        raise SystemExit('%s: drawing holds %d transistors, the CDL %d' % (ax_title, drawn,
                                                                         sum(d.nf for d in cell['devs'])))
    return cv


def fingers(e):
    if e[0] == 'dev':
        return e[1].nf
    if e[0] == 's':
        return sum(fingers(x) for x in e[1])
    return sum(fingers(x) * k for x, k in e[1])


def paint(ax, cv, xlim, ylim):
    from matplotlib.collections import LineCollection
    segs = [(p, q) for p, q, c, lw in cv.lines]
    ax.add_collection(LineCollection(segs, colors=[c for *_, c, lw in cv.lines],
                                     linewidths=[lw for *_, lw in cv.lines], capstyle='round'))
    for cx, cy, r, c, lw in cv.circles:
        ax.add_patch(Circle((cx, cy), r, fill=False, edgecolor=c, lw=lw))
    for x, y in cv.dots:
        ax.add_patch(Circle((x, y), 0.06, color=INK))
    for x, y, s, ha, va, c, size, weight, style in cv.texts:
        ax.text(x, y, s, ha=ha, va=va, color=c, fontsize=size, fontweight=weight, fontstyle=style)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.axis('off')


def schematic_pair(name, stock, ours, ref, out_full, out_small):
    mark_changes(stock, ours)
    a = render_cell(stock, 'stock %s (SkyWater)' % ref)
    b = render_cell(ours, '%s, this library' % name)
    note = ('W in um (L = 0.15 um unless W/L); 2x0.74 = two parallel fingers; xN = N identical parallel branches.',
            'Orange: size changed, or no counterpart in the other cell.')
    w = max(a.xmax - a.xmin + 1.6, b.xmax - b.xmin + 1.6, tlen(note[0]) * 1.05 + 0.6,
            (len(a.title) + 40) * CW * (FS + 2) / FS)
    ha, hb = a.ymax - a.ymin + 0.8, b.ymax - b.ymin + 0.8
    tot = ha + hb + 2.0
    fig = plt.figure(figsize=(w * U, tot * U))
    for cv, y0, h, title in ((a, (hb + 1.6) / tot, ha / tot, a.title), (b, 1.0 / tot, hb / tot, b.title)):
        ax = fig.add_axes([0, y0, 1, h])
        xm = (cv.xmin + cv.xmax) / 2
        paint(ax, cv, (xm - w / 2, xm + w / 2), (cv.ymin - 0.4, cv.ymax + 0.4))
        nd = sum(d.nf for d in (stock if cv is a else ours)['devs'])
        wt = sum(d.w for d in (stock if cv is a else ours)['devs'])
        ax.text(0.01, 1.0, '%s: %d transistors, total W %.2f um' % (title, nd, wt), transform=ax.transAxes,
                fontsize=FS + 2, fontweight='bold', va='bottom', color=INK)
    fig.text(0.01, 0.75 / tot, note[0], fontsize=FS, color=MUTED)
    fig.text(0.01, 0.3 / tot, note[1], fontsize=FS, color=HL)
    fig.savefig(out_full, dpi=150, facecolor='white')
    plt.close(fig)
    small_png(out_full, out_small, 640)


def schematic_single(name, cell, out_full, out_small):
    """The schematic of a new cell alone (no stock counterpart), for its README subsection."""
    a = render_cell(cell, '%s, this library (new cell)' % name)
    note = 'W in um (L = 0.15 um unless W/L); 2x0.74 = two parallel fingers; xN = N identical parallel branches.'
    w = max(a.xmax - a.xmin + 1.6, tlen(note) * 1.05 + 0.6, (len(a.title) + 40) * CW * (FS + 2) / FS)
    h = a.ymax - a.ymin + 0.8
    tot = h + 1.4
    fig = plt.figure(figsize=(w * U, tot * U))
    ax = fig.add_axes([0, 0.9 / tot, 1, h / tot])
    xm = (a.xmin + a.xmax) / 2
    paint(ax, a, (xm - w / 2, xm + w / 2), (a.ymin - 0.4, a.ymax + 0.4))
    nd, wt = sum(d.nf for d in cell['devs']), sum(d.w for d in cell['devs'])
    ax.text(0.01, 1.0, '%s: %d transistors, total W %.2f um' % (a.title, nd, wt), transform=ax.transAxes,
            fontsize=FS + 2, fontweight='bold', va='bottom', color=INK)
    fig.text(0.01, 0.35 / tot, note, fontsize=FS, color=MUTED)
    fig.savefig(out_full, dpi=150, facecolor='white')
    plt.close(fig)
    small_png(out_full, out_small, 1600)


def small_png(src, dst, max_side):
    """Longest side at most max_side, 256 colours (as the assignment report's compact figures)."""
    from PIL import Image
    im = Image.open(src).convert('RGB')
    s = max_side / max(im.size)
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(dst, optimize=True)


# ------------------------------------------------------------------------------------ LEF sizes
def read_lef_sizes(path):
    sizes, cur = {}, None
    for line in Path(path).read_text().splitlines():
        t = line.split()
        if t[:1] == ['MACRO']:
            cur = t[1]
        elif t[:1] == ['SIZE'] and cur:
            sizes[cur] = (float(t[1]), float(t[3]))
    return sizes


# -------------------------------------------------------------------------------------- Liberty
def lib_cells(path, names):
    """{cell: text of its group} for the named cells (brace matching on the raw text)."""
    text = gzip.open(path, 'rt').read() if str(path).endswith('.gz') else Path(path).read_text()
    out = {}
    for n in names:
        m = re.search(r'\n\s*cell \("%s"\) \{' % re.escape(n), text)
        if not m:
            continue
        i, depth = m.end(), 1
        while depth:
            j = text.find('}', i)
            k = text.find('{', i)
            if k != -1 and k < j:
                depth += 1
                i = k + 1
            else:
                depth -= 1
                i = j + 1
        out[n] = text[m.start():i]
    return out


def groups(text, kind):
    """Yield (args, body) of every group `kind (...) { ... }` at any depth."""
    for m in re.finditer(r'\b%s\s*\(([^)]*)\)\s*\{' % kind, text):
        i, depth = m.end(), 1
        while depth:
            j = text.find('}', i)
            k = text.find('{', i)
            if k != -1 and k < j:
                depth += 1
                i = k + 1
            else:
                depth -= 1
                i = j + 1
        yield m.group(1).strip().strip('"'), text[m.end():i - 1]


def table(body):
    nums = lambda s: [float(x) for x in s.replace('\\', ' ').replace('"', ' ').replace(',', ' ').split()]
    i1 = nums(re.search(r'index_1\s*\(([^)]*)\)', body).group(1))
    i2 = nums(re.search(r'index_2\s*\(([^)]*)\)', body).group(1))
    v = nums(re.search(r'values\s*\(([^)]*)\)', body).group(1))
    return i1, i2, [v[r * len(i2):(r + 1) * len(i2)] for r in range(len(i1))]


def interp(i1, i2, v, x, y):
    def seg(ax, t):
        for k in range(len(ax) - 1):
            if t <= ax[k + 1] or k == len(ax) - 2:
                return k, (t - ax[k]) / (ax[k + 1] - ax[k])
    a, fa = seg(i1, x)
    b, fb = seg(i2, y)
    return ((1 - fa) * (1 - fb) * v[a][b] + fa * (1 - fb) * v[a + 1][b] + (1 - fa) * fb * v[a][b + 1]
            + fa * fb * v[a + 1][b + 1])


def delays(text):
    """{(related_pin, pin, cell_rise|cell_fall, when): value at (SLEW, LOAD)} of every delay arc."""
    out = {}
    for pin, body in groups(text, 'pin'):
        if 'direction : output' not in body:
            continue
        for _, t in groups(body, 'timing'):
            rp = re.search(r'related_pin\s*:\s*"?([A-Za-z0-9_]+)', t).group(1)
            tt = re.search(r'timing_type\s*:\s*"?([a-z_]+)', t)
            if tt and tt.group(1) not in ('combinational', 'rising_edge', 'falling_edge'):
                continue
            when = re.search(r'\bwhen\s*:\s*"([^"]*)"', t)
            for kind in ('cell_rise', 'cell_fall'):
                for _, tb in groups(t, kind):
                    out[(rp, pin, kind, when.group(1) if when else '')] = interp(*table(tb), SLEW, LOAD)
    return out


def input_caps(text):
    """{input pin: capacitance (pF)} of the cell's signal inputs."""
    out = {}
    for pin, body in groups(text, 'pin'):
        if 'direction : input' in body:
            m = re.search(r'^\s*capacitance\s*:\s*([0-9.eE+-]+)', body, re.M)
            if m:
                out[pin] = float(m.group(1))
    return out


def delay_change(stock, ours):
    """Mean over the matched arcs of (ours / stock - 1), and the slowest arc's change, in %."""
    keys = sorted(set(stock) & set(ours))
    if len(keys) != len(stock) or len(keys) != len(ours):
        raise SystemExit('arcs differ between stock and ours: %s' % sorted(set(stock) ^ set(ours)))
    mean = sum(ours[k] / stock[k] - 1 for k in keys) / len(keys) * 100
    slowest = (max(ours.values()) / max(stock.values()) - 1) * 100
    return round(mean, 2), round(slowest, 2), len(keys)


# ------------------------------------------------------------------------------------ README table
LOW_ACCESS = 32                      # SolfEDA's advisory floor: pins below it are flagged in the table


def pct(x, digits=1):
    return ('%+.' + str(digits) + 'f %%') % x


def _value(d):
    return '%d' % d['points'] if d.get('layer') == 'li1' else 'met1'


def weakest(d):
    li = {p: v['points'] for p, v in d.items() if v['layer'] == 'li1'}
    return min(li.items(), key=lambda kv: (kv[1], kv[0])) if li else None


FLAG = '&#9873;'                     # a flag: fewer than LOW_ACCESS access points


def flag(d):
    return ' ' + FLAG if d['layer'] == 'li1' and d['points'] < LOW_ACCESS else ''


def access_summary(stock, ours):
    """The weakest signal pin, stock -> ours (li1 pins; met1 pins are reached directly)."""
    ws, wo = weakest(stock), weakest(ours)
    left = '%s %d' % ws if ws else 'met1'
    if wo is None:
        right = 'met1'
    else:
        right = ('%d' % wo[1] if ws and wo[0] == ws[0] else '%s %d' % wo) + flag(ours[wo[0]])
    return '%s&rarr;%s' % (left, right)


def access_pins(stock, ours):
    return ', '.join('%s %s&rarr;%s%s' % (p, _value(stock.get(p, {})), _value(ours[p]), flag(ours[p]))
                     for p in sorted(ours))


def readme_specs(c, r, access):
    """(suffix, delay, input cap, pin access, sites) of one cell as the README shows them; suffix is ' (vs <ref>)'
    for the new cells."""
    m = lambda x: ('%+.1f' % x).replace('-', '&minus;')
    caps = r['input_cap_pct']
    pin = max(caps, key=lambda p: (caps[p], p))
    d = r['delay_pct']
    return (' (vs %s)' % r['reference'] if r['reference'] != c else '',
            '%s / %s %%' % (m(d['tt']['slowest']), m(d['ss_n40']['slowest'])),
            '%s %% (%s)' % (m(caps[pin]), pin),
            access_summary(access[c]['stock'], access[c]['ours']) if c in access else 'not measured',
            '%d&rarr;%d' % (r['sites'][0], r['sites'][1]))


def readme_table(rows, access):
    """The README's cell table (rows = cells.json, access = pin_access.json)."""
    out = ['| Cell | &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C) | &Delta; input cap | Pin access | Sites |',
           '|---|---:|---:|---|---:|']
    for c in CELLS:
        if c in rows:
            suffix, delay, cap, acc, sites = readme_specs(c, rows[c], access)
            out.append('| **%s**%s | %s | %s | %s | %s |' % (c, suffix, delay, cap, acc, sites))
    return '\n'.join(out)


def readme_layouts(rows, access, prefix='docs/figures/'):
    """The README's 'Cell layouts' section: the shared legend, then one subsection per cell with its pair picture
    (layout/<cell>_pair.png from python/render_cells.py), linked to the full-size SVG of our cell, and the cell's
    row of the table as a list."""
    out = ['## Cell layouts', '',
           "SkyWater's cell (Original) and ours (New) at one scale, drawn by SolfEDA (`python/render_cells.py`). Magenta:",
           'where a router can land a contact on each li1 signal pin, with the count. Click a picture for the full-size',
           "SVG of our cell; both SVGs are linked under it. &Delta; delay and &Delta; input cap: our cell (`lib/`) against",
           "the stock cell at Spectre values (`lib/stock_spectre/`), both Spectre on Quantus extractions with",
           "settle-window input capacitance; 60 ps / 10 fF, negative is faster.", '',
           '<img src="%slayout/legend.png" width="100%%" alt="layer colours">' % prefix]
    for c in CELLS:
        if c not in rows:
            continue
        suffix, delay, cap, acc, sites = readme_specs(c, rows[c], access)
        out += ['', '### %s%s:' % (c, suffix), '']
        if c in NEW:                 # a new cell: its own layout and schematic first, then the comparison
            out += ['[<img src="%slayout/%s_new.png" width="100%%" alt="%s: layout">](%slayout/full/%s_ours.svg)'
                    % (prefix, c, c, prefix, c), '',
                    '[<img src="%sschematic/%s_new.png" width="100%%" alt="%s: schematic">](%sschematic/full/%s_new.png)'
                    % (prefix, c, c, prefix, c), '',
                    'Compared with stock %s, the nearest stock cell:' % NEW[c], '']
        out += ['[<img src="%slayout/%s_pair.png" width="100%%" alt="%s: stock and new layout">](%slayout/full/%s_ours.svg)'
                % (prefix, c, c, prefix, c),
                'Full size: [stock](%slayout/full/%s_stock.svg), [new](%slayout/full/%s_ours.svg)' % (prefix, c, prefix, c),
                '',
                '- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): %s' % delay,
                '- &Delta; input cap: %s' % cap,
                '- Pin access: %s (weakest pin)' % acc,
                '- Sites: %s' % sites]
    return '\n'.join(out)


def specs_page(rows, access, prefix='figures/'):
    """docs/cell_specs.md: every number behind the README table (paths relative to docs/)."""
    out = ['# Cell specifications: sky130_faster B2.6 against SkyWater\'s cells', '',
           'Generated by `docs/figures/make_cell_figures.py --readme-table` from `figures/cells.json` and',
           '`figures/pin_access.json`; the summary table is in [the README](../README.md#the-34-cells).', '',
           '- **Libraries compared:** ours from `lib/`, stock from `lib/stock_spectre/`. Both are absolute Spectre',
           '  measurements of the drawn layouts (Spectre on Quantus field-solver extractions) with settle-window input',
           '  capacitance on both sides, so the two cells are measured alike. (Up to B2.5 the stock side was SkyWater\'s',
           '  shipped Liberty.)',
           '- **Delay:** the Liberty files at TT 25 &deg;C, 1.80 V and SS &minus;40 &deg;C, 1.60 V; every `cell_rise` /',
           '  `cell_fall` arc at an input slew of 60 ps and a load of 10 fF. "mean" is the mean over the arcs of',
           '  (ours / stock &minus; 1); "slowest" is the change of the cell\'s largest delay (flip-flops: CLK to Q).',
           '- **Input cap:** the `capacitance` of each input pin in the TT Liberty files, ours / stock &minus; 1 (settle',
           '  window on both sides: the input charge until the cell has settled, Miller charge included).',
           '- **Pin access:** for each signal pin on li1, the mcon positions (10 nm grid) where a router can land a',
           '  contact with a met1 pad 0.14 um clear of every other met1 shape; `python/pinaccess.py` on the stock and',
           '  the release cell LEF. "met1": the pin is drawn on met1 and reached directly (SolfEDA reports it as direct,',
           '  with no count). %s below %d points, SolfEDA\'s advisory floor.' % (FLAG, LOW_ACCESS),
           '- **Pictures:** layouts drawn by SolfEDA (`python/render_cells.py`); schematics drawn with matplotlib from',
           '  the CDL (SolfEDA has no schematic renderer).', '',
           '| Cell | Kind | Compared with | &Delta; delay TT: mean / slowest | &Delta; delay SS &minus;40 &deg;C: mean / slowest | '
           '&Delta; input cap (TT) per pin | Pin access per pin, stock &rarr; ours | Sites (area) | Pictures |',
           '|---|---|---|---:|---:|---|---|---|---|']
    for c in CELLS:
        if c not in rows:
            continue
        r = rows[c]
        d = r['delay_pct']
        s = lambda x: pct(x).replace('-', '&minus;')
        caps = ', '.join('%s %s' % (p, s(v)) for p, v in r['input_cap_pct'].items())
        pics = ('[schematics](%sschematic/full/%s.png), layout [stock](%slayout/full/%s_stock.svg) / '
                '[ours](%slayout/full/%s_ours.svg)' % (prefix, c, prefix, c, prefix, c))
        out.append('| %s | %s | stock %s | %s / %s | %s / %s | %s | %s | %d&rarr;%d (%s) | %s |' % (
            c, KIND[c], r['reference'], s(d['tt']['mean']), s(d['tt']['slowest']), s(d['ss_n40']['mean']),
            s(d['ss_n40']['slowest']), caps, access_pins(access[c]['stock'], access[c]['ours']) if c in access else '-',
            r['sites'][0], r['sites'][1], pct((r['sites'][1] / r['sites'][0] - 1) * 100, 0).replace('-', '&minus;'), pics))
    return '\n'.join(out) + '\n'


# ------------------------------------------------------------------------------------------ main
def timing_fields(stock_lib, ours_lib, c, r):
    """The delay and input-capacitance fields of one cell's row (our cell c against stock cell r)."""
    change, absolute = {}, {}
    for k in stock_lib:
        ds, do = delays(stock_lib[k][PREFIX + r]), delays(ours_lib[k][PREFIX + c])
        mean, slowest, arcs = delay_change(ds, do)
        change[k] = {'mean': mean, 'slowest': slowest, 'arcs': arcs}
        absolute[k] = {'slowest_ns': [max(ds.values()), max(do.values())],
                       'mean_ns': [sum(ds.values()) / len(ds), sum(do.values()) / len(do)]}
    cs, co = input_caps(stock_lib['tt'][PREFIX + r]), input_caps(ours_lib['tt'][PREFIX + c])
    return {'delay_pct': change, 'delay_ns': absolute,
            'input_cap_pF': {p: [cs[p], co[p]] for p in sorted(co)},
            'input_cap_pct': {p: round((co[p] / cs[p] - 1) * 100, 2) for p in sorted(co)}}


def timing_only(R, SL, O, cells):
    """Re-measure the timing fields of cells.json (our lib/ against the stock Liberty in SL), keeping the rest."""
    rows = json.loads((O / 'cells.json').read_text())
    refs = {c: NEW.get(c, c) for c in cells}
    files = {'tt': 'sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz', 'ss_n40': 'sky130_fd_sc_hs__ss_n40C_1v60_ccsnoise.lib.gz'}
    stock_lib = {k: lib_cells(SL / f, [PREFIX + c for c in set(refs.values())]) for k, f in files.items()}
    ours_lib = {k: lib_cells(R / 'lib' / f, [PREFIX + c for c in cells]) for k, f in files.items()}
    for c in cells:
        rows[c].update(timing_fields(stock_lib, ours_lib, c, refs[c]))
        d = rows[c]['delay_pct']
        print('%-9s delay TT %+.1f / %+.1f %%, SS-40 %+.1f / %+.1f %%  cap %s' % (
            c, d['tt']['mean'], d['tt']['slowest'], d['ss_n40']['mean'], d['ss_n40']['slowest'],
            rows[c]['input_cap_pct']), flush=True)
    (O / 'cells.json').write_text(json.dumps({k: rows[k] for k in CELLS if k in rows}, indent=1) + '\n')


def new_schematics(R, O, cells):
    """schematic/<cell>_new.png (at most 1600 px) and schematic/full/<cell>_new.png of each new cell, alone."""
    for d in ('schematic', 'schematic/full'):
        (O / d).mkdir(parents=True, exist_ok=True)
    cdl = read_cdl(R / 'cdl/sky130_fd_sc_hs.cdl', cells)
    for c in cells:
        oc = cdl[PREFIX + c]
        schematic_single(c, {'ports': oc['ports'], 'devs': merge_fingers(oc['devs'])},
                         O / 'schematic/full' / (c + '_new.png'), O / 'schematic' / (c + '_new.png'))
        print('schematic of new cell', c, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--stock', help='release folder of the unmodified kit (required unless --readme-table)')
    ap.add_argument('--release', default=str(HERE.parents[1]), help='this library (default: %(default)s)')
    ap.add_argument('--stock-lib', help='folder of the stock cells\' Liberty files (same file names as lib/); default: '
                    'RELEASE/lib/stock_spectre, the stock cells at Spectre values, so that both sides are measured alike')
    ap.add_argument('--out', default=str(HERE))
    ap.add_argument('--cells', default=','.join(CELLS))
    ap.add_argument('--skip-schematic', action='store_true')
    ap.add_argument('--new-schematics', action='store_true',
                    help='only draw schematic/<cell>_new.png of the new cells from this library\'s CDL (no --stock needed)')
    ap.add_argument('--timing-only', action='store_true',
                    help='only re-measure the delay and input-capacitance fields of cells.json from the Liberty files '
                         '(no --stock needed; the other fields are kept)')
    ap.add_argument('--readme-table', action='store_true',
                    help='print the README table and Cell layouts section and write ../cell_specs.md from cells.json and pin_access.json')
    a = ap.parse_args()
    O = Path(a.out)
    if a.readme_table:
        access = json.loads((O / 'pin_access.json').read_text()) if (O / 'pin_access.json').exists() else {}
        rows = json.loads((O / 'cells.json').read_text())
        (O.parent / 'cell_specs.md').write_text(specs_page(rows, access))
        print(readme_table(rows, access))
        print()
        print(readme_layouts(rows, access))
        return
    if a.timing_only:
        timing_only(Path(a.release), Path(a.stock_lib) if a.stock_lib else Path(a.release) / 'lib/stock_spectre', O,
                    a.cells.split(','))
        return
    if a.new_schematics:
        new_schematics(Path(a.release), O, [c for c in a.cells.split(',') if c in NEW])
        return
    S, R = Path(a.stock), Path(a.release)
    cells = a.cells.split(',')
    refs = {c: NEW.get(c, c) for c in cells}
    for d in ('schematic', 'schematic/full'):
        (O / d).mkdir(parents=True, exist_ok=True)
    stock_cdl = read_cdl(S / 'library/sky130_fd_sc_hs.cdl', set(refs.values()))
    ours_cdl = read_cdl(R / 'cdl/sky130_fd_sc_hs.cdl', cells)
    stock_size = read_lef_sizes(S / 'tech/sky130_fd_sc_hs_cells.lef')
    ours_size = read_lef_sizes(R / 'lef/sky130_fd_sc_hs_cells.lef')
    corners = {'tt': 'tech/sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz',
               'ss_n40': 'tech/sky130_fd_sc_hs__ss_n40C_1v60_ccsnoise.lib.gz'}
    ours_corners = {k: 'lib/' + f.split('/')[-1] for k, f in corners.items()}
    SL = Path(a.stock_lib) if a.stock_lib else R / 'lib/stock_spectre'
    stock_lib = {k: lib_cells(SL / f.split('/')[-1], [PREFIX + c for c in set(refs.values())]) for k, f in corners.items()}
    ours_lib = {k: lib_cells(R / f, [PREFIX + c for c in cells]) for k, f in ours_corners.items()}
    rows = {}
    for c in cells:
        r = refs[c]
        sc, oc = stock_cdl[PREFIX + r], ours_cdl[PREFIX + c]
        ss, os_ = stock_size[PREFIX + r], ours_size[PREFIX + c]
        area = lambda t: float(re.search(r'\barea\s*:\s*([0-9.]+)', t).group(1))
        change, absolute = {}, {}
        for k in corners:
            ds, do = delays(stock_lib[k][PREFIX + r]), delays(ours_lib[k][PREFIX + c])
            mean, slowest, arcs = delay_change(ds, do)
            change[k] = {'mean': mean, 'slowest': slowest, 'arcs': arcs}
            absolute[k] = {'slowest_ns': [max(ds.values()), max(do.values())],
                           'mean_ns': [sum(ds.values()) / len(ds), sum(do.values()) / len(do)]}
        cs, co = input_caps(stock_lib['tt'][PREFIX + r]), input_caps(ours_lib['tt'][PREFIX + c])
        row = {'reference': r, 'new_cell': c in NEW,
               'sites': [round(ss[0] / SITE_W), round(os_[0] / SITE_W)], 'width_um': [ss[0], os_[0]],
               'liberty_area_um2': [area(stock_lib['tt'][PREFIX + r]), area(ours_lib['tt'][PREFIX + c])],
               'transistors': [len(sc['devs']), len(oc['devs'])],
               'total_w_um': [round(sum(d.w for d in sc['devs']), 3), round(sum(d.w for d in oc['devs']), 3)],
               'delay_pct': change, 'delay_ns': absolute,
               'input_cap_pF': {p: [cs[p], co[p]] for p in sorted(co)},
               'input_cap_pct': {p: round((co[p] / cs[p] - 1) * 100, 2) for p in sorted(co)},
               'point': {'slew_ns': SLEW, 'load_pF': LOAD}}
        rows[c] = row
        if not a.skip_schematic:
            sc_m = {'ports': sc['ports'], 'devs': merge_fingers(sc['devs'])}
            oc_m = {'ports': oc['ports'], 'devs': merge_fingers(oc['devs'])}
            schematic_pair(c, sc_m, oc_m, r, O / 'schematic/full' / (c + '.png'), O / 'schematic' / (c + '.png'))
            if c in NEW:
                new_schematics(R, O, [c])
        print('%-9s sites %2d -> %2d  delay TT %+.1f / %+.1f %%, SS-40 %+.1f / %+.1f %%  cap %s' % (
            c, *row['sites'], change['tt']['mean'], change['tt']['slowest'], change['ss_n40']['mean'],
            change['ss_n40']['slowest'], row['input_cap_pct']), flush=True)
    prev = json.loads((O / 'cells.json').read_text()) if (O / 'cells.json').exists() else {}
    prev.update(rows)
    (O / 'cells.json').write_text(json.dumps({k: prev[k] for k in CELLS if k in prev}, indent=1) + '\n')


if __name__ == '__main__':
    main()
