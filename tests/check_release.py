#!/usr/bin/env python3
"""Consistency checks of the library (pure Python; gdstk for the GDS step; no Cadence tools).

  python3 tests/check_release.py [--release DIR] [steps ...]
  python3 tests/check_release.py --write-manifest     rewrites MANIFEST.sha256 (every file tracked by git)
  steps: manifest liberty lef gds cdl oa links digest   (default: all)

manifest  every line of MANIFEST.sha256 matches its file, and every file of the repository is listed
liberty   every Liberty file parses (groups, attributes, numeric tables of the declared size); the cell set of
          the sky130_fd_sc_hs files is the LEF macro set minus the 14 physical-only cells
lef       the cell LEF parses (END structure); one SIZE per macro; LEF pins = Liberty pins = CDL ports per cell
gds       each gds/cells/<cell>.gds has one top cell of that name whose cell boundary (areaid.sc, 81/4) is the
          LEF SIZE; the merged library GDS holds the same 392 structures with the same shapes per layer
cdl       one .subckt per LEF macro
oa        a layout and a symbol view for every cell in cadence/oa/sky130_fd_sc_hs
links     every relative link and image of every Markdown file in the repository resolves
digest    the timing groups and all non-power content of every cell in the five sky130_fd_sc_hs Liberty files of
          lib/ equal the digests recorded from release 2026.12.05-B2.6 (tests/data/liberty_digest_B2.6.json), except
          the cells listed there as re-characterized since, and the cell set is B2.6's plus the cells listed there as
          added. B2.6 replaced every measured number (Spectre-referenced Liberty), so the reference moved from B2.2
          to B2.6. Also: every cell group of those files says where its values come from (a B2.6 Spectre note), except
          the cells the file header lists as keeping SkyWater's shipped data; and no input pin repeats a
          capacitance attribute

  python3 tests/check_release.py --write-digest DIR   writes that digest file from DIR/lib (maintainers)

Exits 1 on any failure.
"""
import argparse
import gzip
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = 'sky130_fd_sc_hs__'
PHYSICAL_ONLY = {'fill_1', 'fill_2', 'fill_4', 'fill_8', 'fill_diode_2', 'fill_diode_4', 'fill_diode_8',
                 'tap_1', 'tap_2', 'tapmet1_2', 'tapvgnd2_1', 'tapvgnd_1', 'tapvpwrvgnd_1'}
FDSC_LIBS = ['lib/sky130_fd_sc_hs__ff_n40C_1v95_ccsnoise.lib.gz', 'lib/sky130_fd_sc_hs__ss_100C_1v60.lib.gz',
             'lib/sky130_fd_sc_hs__ss_150C_1v60.lib.gz', 'lib/sky130_fd_sc_hs__ss_n40C_1v60_ccsnoise.lib.gz',
             'lib/sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz']
DIGEST = ROOT / 'tests/data/liberty_digest_B2.6.json'
# B2.6 cell notes: the 34 cells ('sky130_faster ... absolute Spectre'), SkyWater's cells ('SkyWater cell ... absolute
# Spectre'), diode_2 (its B2.3 Spectre note)
SPECTRE_NOTE = re.compile(r'/\* (sky130_faster [^*]*absolute Spectre|SkyWater cell [^*]*absolute Spectre|sky130_faster '
                          r'2026-11-29: stock antenna-diode cell)')
POWER_GROUPS = {'internal_power', 'leakage_power'}
# Known differences of the base kit (2026.11.18 on), not of this library: the merged library GDS carries xor3_1
# before its met1 fix (docs/patches/cell-fixes.txt); gds/cells and the LEF have the fixed cell.
KNOWN_GDS_DIFF = {'sky130_fd_sc_hs__xor3_1': 'library GDS has the cell before the kit fix of its met1 strap'}
# SkyWater's own views disagree here (upstream, unchanged): the CDL of tapmet1_2 has no VNB port
KNOWN_PORT_DIFF = {'sky130_fd_sc_hs__tapmet1_2': 'CDL subckt has no VNB (upstream)'}
POWER_ATTRS = {'cell_leakage_power'}
errors = []


def err(msg):
    errors.append(msg)
    print('FAIL', msg, flush=True)


def read(p):
    return gzip.open(p, 'rt').read() if str(p).endswith('.gz') else Path(p).read_text()


# ------------------------------------------------------------------------------------------- Liberty
GROUP = re.compile(r'^([A-Za-z_][\w.]*)\s*\(([^)]*)\)\s*\{$')
SIMPLE = re.compile(r'^([A-Za-z_][\w.]*)\s*:\s*(.+?)\s*;?$')
COMPLEX = re.compile(r'^([A-Za-z_][\w.]*)\s*\((.*)\)\s*;$', re.S)


STMT = re.compile(r'(?:"[^"]*"|[^"{};])*(?:[{};]|$)')


def statements(text):
    """(line number, statement): one per line as the files are written; a line holding several statements
    (`group (x) { a : 1; b : 2; }`) is split, quotes respected."""
    for n, raw in enumerate(text.split('\n'), 1):
        line = raw.strip()
        if not line:
            continue
        if line.count(';') + line.count('{') + line.count('}') <= 1 or (line.endswith(';') and '{' not in line
                                                                       and '}' not in line and line.count(';') == 1):
            yield n, line
            continue
        for m in STMT.finditer(line):
            s = m.group(0).strip()
            if s:
                yield n, s


def nums(s):
    return [float(x) for x in s.replace('"', ' ').replace(',', ' ').split()]


def parse_liberty(path):
    """Validate one Liberty file. Returns {cell: {'pins': set, 'timing': digest, 'nonpower': digest}}.

    timing: SHA-256 over the text of every timing group of the cell, in order; nonpower: over the whole cell
    without its internal_power / leakage_power groups and cell_leakage_power. Comments are ignored."""
    text = re.sub(r'/\*.*?\*/', '', read(path), flags=re.S)
    text = text.replace('\\\n', ' ')
    stack, cells, cur, dims = [], {}, None, {}
    for n, line in statements(text):
        b = line.encode() + b'\n'
        if line in ('}', '};'):
            if not stack:
                err('%s:%d: unmatched }' % (path, n))
                return cells
            kind = stack.pop()
            dims = {}
            if cur is not None and kind == 'pin' and len(stack) == 2 and cur.get('dir') == 'internal':
                cur['pins'].discard(cur['lastpin'])
            if cur is not None:
                if cur['tbuf'] is not None:
                    cur['tbuf'].append(b)
                    if kind == 'timing':
                        cur['th'].update(b''.join(cur['tbuf']))
                        cur['tbuf'] = None
                if not cur['power']:
                    cur['nh'].update(b)
                if kind in POWER_GROUPS:
                    cur['power'] -= 1
                if kind == 'cell':
                    cur['timing'], cur['nonpower'] = cur.pop('th').hexdigest(), cur.pop('nh').hexdigest()
                    for k in ('tbuf', 'power', 'lastpin', 'dir'):
                        cur.pop(k, None)
                    cur = None
            continue
        m = GROUP.match(line)
        if m:
            kind, arg = m.group(1), m.group(2).strip().strip('"')
            stack.append(kind)
            dims = {}
            if len(stack) == 1 and kind != 'library':
                err('%s:%d: top-level group %s' % (path, n, kind))
            if kind == 'cell' and len(stack) == 2:
                cur = cells[arg] = {'pins': set(), 'power': 0, 'tbuf': None, 'th': hashlib.sha256(),
                                    'nh': hashlib.sha256()}
            elif cur is not None:
                if kind in ('pin', 'pg_pin') and len(stack) == 3:
                    cur['pins'].add(arg)
                    cur['lastpin'], cur['dir'] = arg, None
                if kind in POWER_GROUPS:
                    cur['power'] += 1
                if kind == 'timing':
                    cur['tbuf'] = []
            if cur is not None:
                if not cur['power']:
                    cur['nh'].update(b)
                if cur['tbuf'] is not None:
                    cur['tbuf'].append(b)
            continue
        m = COMPLEX.match(line)
        if m:
            name = m.group(1)
            if name in ('index_1', 'index_2', 'index_3'):
                try:
                    dims[name] = len(nums(m.group(2)))
                except ValueError:
                    err('%s:%d: non-numeric %s' % (path, n, name))
            elif name == 'values':
                try:
                    v = nums(m.group(2))
                except ValueError:
                    err('%s:%d: non-numeric values' % (path, n))
                    v = []
                if stack[-1] not in ('lu_table_template', 'power_lut_template', 'vector') and 'index_3' not in dims:
                    want = dims.get('index_1', 1) * dims.get('index_2', 1)
                    if len(v) not in (want, 1):
                        err('%s:%d: %d values for a %d-point table' % (path, n, len(v), want))
                dims = {}
        elif not SIMPLE.match(line):
            err('%s:%d: cannot parse %r' % (path, n, line[:80]))
            continue
        if cur is not None:
            name = re.match(r'[\w.]+', line).group(0)
            if name == 'direction' and len(stack) == 3:
                cur['dir'] = line.split(':')[1].strip(' ;"')
            if not cur['power'] and name not in POWER_ATTRS:
                cur['nh'].update(b)
            if cur['tbuf'] is not None:
                cur['tbuf'].append(b)
    if stack:
        err('%s: %d unclosed groups (%s)' % (path, len(stack), stack[-1]))
    return cells


def lib_files(rel):
    return sorted(p for p in rel.rglob('*.lib*') if (p.name.endswith('.lib') or p.name.endswith('.lib.gz'))
                  and p.name != 'cds.lib')


# ---------------------------------------------------------------------------------------------- LEF
def parse_lef(path):
    macros, stack, cur = {}, [], None
    for n, raw in enumerate(Path(path).read_text().splitlines(), 1):
        line = raw.split('#')[0].strip()
        if not line:
            continue
        w = line.split()
        if w[0] == 'MACRO':
            cur = w[1]
            macros[cur] = {'pins': set(), 'size': None}
            stack.append(('MACRO', cur))
        elif w[0] == 'PIN' and cur:
            stack.append(('PIN', w[1]))
            macros[cur]['pins'].add(w[1])
        elif w[0] in ('PORT', 'OBS'):
            stack.append((w[0], None))
        elif w[0] == 'SIZE' and cur:
            if macros[cur]['size']:
                err('%s:%d: second SIZE in %s' % (path, n, cur))
            macros[cur]['size'] = (float(w[1]), float(w[3]))
        elif w[0] == 'END':
            if len(w) > 1 and w[1] == 'LIBRARY':
                continue
            if not stack:
                err('%s:%d: END without an open block' % (path, n))
                continue
            kind, name = stack.pop()
            if name is not None and (len(w) < 2 or w[1] != name):
                err('%s:%d: END %s closes %s %s' % (path, n, ' '.join(w[1:]), kind, name))
            if kind == 'MACRO':
                cur = None
    if stack:
        err('%s: unclosed blocks %s' % (path, stack))
    for m, d in macros.items():
        if not d['size']:
            err('%s: macro %s has no SIZE' % (path, m))
    return macros


def parse_cdl(path):
    subs = {}
    for line in Path(path).read_text().splitlines():
        t = line.split()
        if t and t[0].lower() == '.subckt':
            if t[1] in subs:
                err('%s: two subckts %s' % (path, t[1]))
            subs[t[1]] = set(t[2:])
    return subs


# ------------------------------------------------------------------------------------------- steps
def repo_files(R):
    """The files of the repository: tracked or untracked but not ignored (git), else every file under R."""
    out = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=R, capture_output=True)
    if out.returncode == 0:
        return sorted(f for f in out.stdout.decode().split('\0') if f and (R / f).is_file())
    return sorted(str(p.relative_to(R)) for p in R.rglob('*') if p.is_file() and '.git' not in p.parts)


def write_manifest(R):
    files = [f for f in repo_files(R) if f != 'MANIFEST.sha256']
    with open(R / 'MANIFEST.sha256', 'w') as fh:
        for f in files:
            fh.write('%s  %s\n' % (hashlib.sha256((R / f).read_bytes()).hexdigest(), f))
    print('MANIFEST.sha256: %d files' % len(files))


def step_manifest(R, ctx):
    lines = (R / 'MANIFEST.sha256').read_text().splitlines()
    listed = set()
    bad = 0
    for line in lines:
        h, name = line.split(None, 1)
        name = name.lstrip('*')
        listed.add(name)
        p = R / name
        if not p.is_file():
            err('manifest: missing %s' % name)
            bad += 1
        elif hashlib.sha256(p.read_bytes()).hexdigest() != h:
            err('manifest: checksum mismatch %s' % name)
            bad += 1
    files = set(repo_files(R)) - {'MANIFEST.sha256'}
    for f in sorted(files - listed):
        err('manifest: file not listed %s' % f)
    print('manifest: %d entries, %d bad, %d unlisted files' % (len(lines), bad, len(files - listed)))


def step_liberty(R, ctx):
    lef = set(m[len(PREFIX):] for m in ctx['lef'] if m.startswith(PREFIX))
    for p in lib_files(R / 'lib'):
        cells = parse_liberty(p)
        rel = str(p.relative_to(R))
        ctx['lib'][rel] = cells
        msg = '%s: %d cells' % (rel, len(cells))
        if rel in FDSC_LIBS:
            names = {c[len(PREFIX):] for c in cells}
            if names != lef - PHYSICAL_ONLY:
                err('%s: cells differ from LEF minus physical-only: missing %s, extra %s'
                    % (rel, sorted(lef - PHYSICAL_ONLY - names)[:8], sorted(names - lef)[:8]))
        print('liberty', msg, flush=True)


def step_lef(R, ctx):
    tt = ctx['lib'].get('lib/sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz')
    cdl = ctx['cdl']
    n = 0
    for m, d in ctx['lef'].items():
        if m in cdl and d['pins'] != cdl[m] and m not in KNOWN_PORT_DIFF:
            err('lef: %s pins %s != CDL ports %s' % (m, sorted(d['pins']), sorted(cdl[m])))
        if tt and m in tt and d['pins'] != tt[m]['pins']:
            err('lef: %s pins %s != Liberty pins %s' % (m, sorted(d['pins']), sorted(tt[m]['pins'])))
        n += 1
    print('lef: %d macros, pins checked against CDL%s' % (n, ' and TT Liberty' if tt else ''))


def step_cdl(R, ctx):
    lef, cdl = set(ctx['lef']), set(ctx['cdl'])
    if lef != cdl:
        err('cdl: subckts != LEF macros: missing %s extra %s' % (sorted(lef - cdl)[:8], sorted(cdl - lef)[:8]))
    print('cdl: %d subckts' % len(cdl))


def step_gds(R, ctx):
    import gdstk
    lef = ctx['lef']
    files = sorted((R / 'gds/cells').glob('*.gds'))
    if {p.stem for p in files} != set(lef):
        err('gds: gds/cells files != LEF macros')
    per = {}
    for p in files:
        lib = gdstk.read_gds(str(p), unit=1e-6)
        tops = lib.top_level()
        if [c.name for c in tops] != [p.stem]:
            err('gds: %s top cells %s' % (p.name, [c.name for c in tops]))
            continue
        c = tops[0]
        boxes = [q.bounding_box() for q in c.polygons if (q.layer, q.datatype) == (81, 4)]
        size = lef.get(p.stem, {}).get('size')
        if len(boxes) != 1 or size is None:
            err('gds: %s has %d areaid.sc boxes' % (p.name, len(boxes)))
        else:
            (x0, y0), (x1, y1) = boxes[0]
            if max(abs(x0), abs(y0), abs(x1 - size[0]), abs(y1 - size[1])) > 1e-6:
                err('gds: %s boundary %s != LEF SIZE %s' % (p.name, boxes[0], size))
        per[p.stem] = signature(c)
    lib = gdstk.read_gds(str(R / 'gds/sky130_fd_sc_hs.gds'), unit=1e-6)
    names = {c.name: c for c in lib.cells}
    if set(names) != set(lef):
        err('gds: library GDS structures != LEF macros')
    diff = [n for n in per if n in names and signature(names[n]) != per[n] and n not in KNOWN_GDS_DIFF]
    for n in diff:
        err('gds: library structure %s differs from gds/cells' % n)
    print('gds: %d cell files, library %d structures, %d differ' % (len(per), len(names), len(diff)))


def signature(cell):
    d = defaultdict(float)
    for q in cell.polygons:
        d[(q.layer, q.datatype)] += round(q.area(), 6)
    return {k: round(v, 5) for k, v in d.items()}, sorted((l.text, l.layer, l.texttype) for l in cell.labels)


def step_oa(R, ctx):
    lib = R / 'cadence/oa/sky130_fd_sc_hs'
    missing = [m for m in ctx['lef'] if not ((lib / m / 'layout').is_dir() and (lib / m / 'symbol').is_dir())]
    for m in missing:
        err('oa: %s lacks a layout or symbol view' % m)
    print('oa: %d cells checked, %d missing views' % (len(ctx['lef']), len(missing)))


def step_links(R, ctx):
    out = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '*.md'], cwd=ROOT, capture_output=True,
                         text=True).stdout.split()
    n = 0
    for md in out:
        p = ROOT / md
        text = re.sub(r'```.*?```', '', p.read_text(), flags=re.S)
        text = re.sub(r'`[^`\n]*`', '', text)
        for m in re.finditer(r'!?\[[^\]]*\]\(([^)\s]+)\)|<img[^>]+src="([^"]+)"|<a[^>]+href="([^"]+)"', text):
            t = m.group(1) or m.group(2) or m.group(3)
            if re.match(r'[a-z]+:', t) or t.startswith('#'):
                continue
            n += 1
            if not (p.parent / t.split('#')[0]).exists():
                err('links: %s -> %s does not resolve' % (md, t))
    print('links: %d relative links in %d Markdown files' % (n, len(out)))


def step_digest(R, ctx):
    ref = json.loads(DIGEST.read_text())
    skip = set(ref.get('recharacterized_since', {}))
    added = set(ref.get('added_since', {}))
    bad = 0
    for f in FDSC_LIBS:
        cells = ctx['lib'].get(f) or parse_liberty(R / f)
        extra = {c[len(PREFIX):] for c in cells} - {c[len(PREFIX):] for c in ref['files'][f]}
        if extra != added:
            err('digest: %s cells added since B2.6: %s, expected %s' % (f, sorted(extra), sorted(added)))
            bad += 1
        for c, d in ref['files'][f].items():
            if c[len(PREFIX):] in skip:
                continue
            if c not in cells:
                err('digest: %s %s missing' % (f, c))
                bad += 1
            elif cells[c]['timing'][:len(d['timing'])] != d['timing']:
                err('digest: %s %s timing groups differ from B2.6' % (f, c))
                bad += 1
            elif cells[c]['nonpower'][:len(d['nonpower'])] != d['nonpower']:
                err('digest: %s %s non-power content differs from B2.6' % (f, c))
                bad += 1
    print('digest: %d files, cells other than %s: %d differ from B2.6; added: %s'
          % (len(FDSC_LIBS), sorted(skip) or '-', bad, sorted(added) or '-'))
    for f in FDSC_LIBS:
        text = read(R / f)
        head = re.search(r'keep SkyWater\'s shipped data, because they were not characterized \([^)]*\): ([^.]*)\.', text)
        shipped = set(head.group(1).split(', ')) if head else set()
        starts = [(m.start(), m.group(1)) for m in re.finditer(r'\n  cell \("%s(\w+)"\)' % PREFIX, text)]
        noted, missing = 0, []
        for k, (pos, c) in enumerate(starts):
            body = text[pos:starts[k + 1][0] if k + 1 < len(starts) else len(text)]
            first = re.search(r'/\*.*?\*/', body[:4000], re.S)
            if first and SPECTRE_NOTE.match(first.group(0)):
                noted += 1
            elif c not in shipped:
                missing.append(c)
        if missing or noted + len(shipped) != len(starts):
            err('reference: %s: %d cells without a B2.6 Spectre note and not listed as shipped: %s'
                % (f, len(missing), missing[:8]))
        print('reference: %s: %d cells with a Spectre note, %d listed as SkyWater shipped data' % (f, noted, len(shipped)))
        dup = 0
        for pin in re.split(r'\n    pin \(', text)[1:]:
            pin = pin.split('\n    }', 1)[0]
            for attr in ('capacitance', 'rise_capacitance', 'fall_capacitance'):
                dup += len(re.findall(r'\n      %s :' % attr, pin)) > 1
        if dup:
            err('reference: %s: %d pins repeat a capacitance attribute (the last one would win)' % (f, dup))


def write_digest(libdir, recharacterized, added):
    out = {'source': 'release 2026.12.05-B2.6', 'recharacterized_since': recharacterized, 'added_since': added,
           'files': {}}
    for f in FDSC_LIBS:
        cells = parse_liberty(Path(libdir) / f)
        out['files'][f] = {c: {'timing': d['timing'][:24], 'nonpower': d['nonpower'][:24]} for c, d in sorted(cells.items())}
        print('digest of', f, len(cells), 'cells', flush=True)
    DIGEST.parent.mkdir(parents=True, exist_ok=True)
    DIGEST.write_text(json.dumps(out, indent=0, sort_keys=True) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--release', default=str(ROOT))
    ap.add_argument('--write-manifest', action='store_true')
    ap.add_argument('--write-digest', metavar='RELEASE_DIR')
    ap.add_argument('--recharacterized', default='', help='with --write-digest: cells changed since (a,b)')
    ap.add_argument('--added', default='', help='with --write-digest: cells added since (a,b)')
    ap.add_argument('steps', nargs='*')
    a = ap.parse_args()
    if a.write_digest:
        write_digest(a.write_digest, {c: 'timing and power re-characterized after B2.6'
                                      for c in a.recharacterized.split(',') if c},
                     {c: 'Liberty group added after B2.6' for c in a.added.split(',') if c})
        return
    R = Path(a.release)
    if a.write_manifest:
        write_manifest(R)
        return
    steps = a.steps or ['manifest', 'liberty', 'lef', 'cdl', 'gds', 'oa', 'links', 'digest']
    ctx = {'lef': parse_lef(R / 'lef/sky130_fd_sc_hs_cells.lef'), 'cdl': parse_cdl(R / 'cdl/sky130_fd_sc_hs.cdl'),
           'lib': {}}
    if 'lef' in steps and 'liberty' not in steps:
        ctx['lib']['lib/sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz'] = parse_liberty(
            R / 'lib/sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz')
    for s in ['manifest', 'liberty', 'lef', 'cdl', 'gds', 'oa', 'links', 'digest']:
        if s in steps:
            globals()['step_' + s](R, ctx)
    print('check_release: %d failures' % len(errors))
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
