#!/usr/bin/env python3
"""Tables and the summary figure of the maf32 comparison (README.md, "Results") from runs.json.

  python3 docs/maf32/make_tables.py                   Markdown tables on stdout (stock against B2.6, both with Spectre
                                                        Liberty), docs/maf32/maf32_summary.png
  python3 docs/maf32/make_tables.py --history [B25|B24|B2]  the same tables for an earlier release's runs (SkyWater's
                                                        shipped stock Liberty against B2.5 (default), B2.4 or B2.3; no
                                                        figure). Those Liberty files were referenced to SkyWater's
                                                        shipped tables, about 30 % optimistic against Spectre.

B2.6: both libraries are synthesized once at 7.0 ns; the summary compares the place-and-route trials at that common
7.0 ns target; the minimum-period table adds the trials at tighter targets (the same netlist, the clock latencies of the
schedule moved with the target).

runs.json holds one record per place-and-route trial (written from the flow's reports): the library, the target
period, the floorplan utilization, setup WNS / TNS per view, hold WNS, the achieved period (target - worst setup
WNS), checks, areas, instance counts and power per view with each run's own Liberty ("own") and re-powered with the
physical Liberty ("physical"). Needs matplotlib and Pillow for the figure only.
"""
import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIEWS = [('fdsc_cold_view', 'SS 1.60 V -40 C'), ('fdsc_slow_view', 'SS 1.60 V 150 C'), ('fdsc_typ_view', 'TT 1.80 V 25 C')]
NAMES = {'stock': 'Stock (SkyWater)', 'B2': 'sky130_faster B2.3', 'B24': 'sky130_faster B2.4', 'B25': 'sky130_faster B2.5',
         'stockSp': 'Stock (Spectre)', 'B26': 'sky130_faster B2.6'}
LIBS = [('stockSp', NAMES['stockSp']), ('B26', NAMES['B26'])]
HISTORY = {k: [('stock', NAMES['stock']), (k, NAMES[k])] for k in ('B25', 'B24', 'B2')}
COMMON = 7.0                                  # B2.6: the common target of both libraries' summary, ns


def f(x, fmt):
    return '-' if x is None else fmt.format(x)


def mm(vals, fmt):
    v = [x for x in vals if x is not None]
    if not v:
        return '-'
    return (fmt + ' ({} to {})').format(st.mean(v), fmt.format(min(v)), fmt.format(max(v)))


def mmb(vals, fmt):
    """mm() with the mean in bold."""
    v = [x for x in vals if x is not None]
    if not v:
        return '-'
    return ('**' + fmt + '** ({} to {})').format(st.mean(v), fmt.format(min(v)), fmt.format(max(v)))


def lk(x):
    return '-' if x is None else ('{:.2f}'.format(x) if x >= 0.1 else '{:.2g}'.format(x))


def energy(r, kind, view='fdsc_typ_view'):
    p = r['power'][kind].get(view)
    return None if not p or p['total_mW'] is None else p['total_mW'] * r['period_ns']


def total(r, kind, key='total_mW', view='fdsc_typ_view'):
    p = r['power'][kind].get(view)
    return None if not p else p[key]


def summary(runs):
    rows = []
    rows.append('| | ' + ' | '.join(name for _, name in LIBS) + ' |')
    rows.append('|---|' + '---:|' * len(LIBS))
    by = {k: [r for r in runs if r['library'] == k] for k, _ in LIBS}

    def line(label, fn):
        rows.append('| %s | %s |' % (label, ' | '.join(fn(by[k]) for k, _ in LIBS)))
    line('Target clock period (synthesis and place and route)', lambda rs: '%.1f ns' % rs[0]['period_ns'])
    line('Trials / clean', lambda rs: '%d / %d' % (len(rs), sum(r['clean'] for r in rs)))
    line('**Achieved period**, best clean trial', lambda rs: f(min((r['achieved_ns'] for r in rs if r['clean']),
                                                                   default=None), '**{:.3f} ns**'))
    line('**Achieved period**, best trial', lambda rs: '**%.3f ns**' % min(r['achieved_ns'] for r in rs))
    line('Achieved period, mean (min to max)', lambda rs: mm([r['achieved_ns'] for r in rs], '{:.3f}') + ' ns')
    for v, name in VIEWS:
        line('Worst setup slack, %s' % name, lambda rs, v=v: mm([r['setup'][v]['wns_ns'] for r in rs], '{:+.3f}') + ' ns')
    line('Worst hold slack, FF 1.95 V -40 C (the hold view)', lambda rs: mm([r['hold_wns_ns'] for r in rs], '{:+.3f}') + ' ns')
    line('Cell area (standard cells without fill and taps)', lambda rs: mm([r['cell_area_um2'] for r in rs], '{:,.0f}') + ' um2')
    line('Core area', lambda rs: mm([r['core_area_um2'] for r in rs], '{:,.0f}') + ' um2')
    line('Cell instances (without fill and taps)', lambda rs: mm([r['instances'] for r in rs], '{:,.0f}'))
    line('**Total power, TT, physical Liberty**', lambda rs: mmb([total(r, 'physical') for r in rs], '{:.1f}') + ' mW')
    line('**Energy per cycle, TT, physical Liberty**', lambda rs: mmb([energy(r, 'physical') for r in rs], '{:.0f}') + ' pJ')
    if any(r['power']['own'] != r['power']['physical'] for r in runs):
        line('Total power, TT, each run\'s own Liberty', lambda rs: mm([total(r, 'own') for r in rs], '{:.1f}') + ' mW')
        line('Energy per cycle, TT, own Liberty', lambda rs: mm([energy(r, 'own') for r in rs], '{:.0f}') + ' pJ')
    line('Pegasus DRC / full-chip LVS', lambda rs: '%s / %s' % (
        'all 0' if all(r['pegasus_drc'] == '0' for r in rs) else ', '.join(r['pegasus_drc'] for r in rs),
        'all MATCH' if all(r['lvs'] == 'MATCH' for r in rs) else ', '.join(r['lvs'] for r in rs)))
    line('Innovus verify_drc / process antenna', lambda rs: '%s / %s' % (
        ', '.join(str(r['innovus_verify_drc']) for r in rs), ', '.join(str(r['innovus_antenna']) for r in rs)))
    return '\n'.join(rows)


def min_period(runs):
    """B2.6: every target tried per library, and the tightest clean target and best clean achieved period."""
    rows = ['| | ' + ' | '.join(name for _, name in LIBS) + ' |', '|---|' + '---:|' * len(LIBS)]
    by = {k: [r for r in runs if r['library'] == k] for k, _ in LIBS}
    targets = sorted({r['period_ns'] for r in runs}, reverse=True)
    for t in targets:
        def cell(rs, t=t):
            x = [r for r in rs if r['period_ns'] == t]
            if not x:
                return '-'
            return '%d / %d clean; best %.3f ns' % (len(x), sum(r['clean'] for r in x), min(r['achieved_ns'] for r in x))
        rows.append('| Target %.1f ns: trials / clean; best achieved | %s |' % (t, ' | '.join(cell(by[k]) for k, _ in LIBS)))
    best = lambda rs: min((r for r in rs if r['clean']), key=lambda r: r['achieved_ns'], default=None)
    rows.append('| **Tightest clean target** | %s |' % ' | '.join(
        f(min((r['period_ns'] for r in by[k] if r['clean']), default=None), '**{:.1f} ns**') for k, _ in LIBS))
    rows.append('| **Best clean achieved period** | %s |' % ' | '.join(
        f(best(by[k])['achieved_ns'] if best(by[k]) else None, '**{:.3f} ns**') + (' (`%s`)' % best(by[k])['run'] if best(by[k]) else '')
        for k, _ in LIBS))
    return '\n'.join(rows)


def open_sta(runs):
    """B2.6: the same routed design re-timed with the open Liberty (lib/open), against lib/."""
    rows = ['| Run | Target ns | Achieved, lib/ ns | Achieved, lib/open ns | open / lib/ |', '|---|---:|---:|---:|---:|']
    for r in runs:
        o = r.get('open_liberty_sta')
        if o:
            rows.append('| `%s` | %.1f | %.3f | %.3f | %.3f |' % (r['run'], r['period_ns'], o['achieved_ns_lib'],
                                                                 o['achieved_ns_open'], o['achieved_ns_open'] / o['achieved_ns_lib']))
    return '\n'.join(rows)


def per_run(runs):
    rows = ['| Library | Run (target) | Util | Achieved ns | Clean | Setup WNS ns: SS -40 / SS 150 / TT | Hold WNS ns | '
            'Cell area um2 | Core area um2 | Instances | Power TT mW: physical (own) | Energy/cycle pJ: physical (own) | '
            'Internal / switching / leakage mW, physical | Pegasus / LVS |',
            '|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|']
    for r in runs:
        ph = r['power']['physical'].get('fdsc_typ_view')
        rows.append('| %s | `%s` (%.1f ns) | %.3f | %.3f | %s | %s | %+.3f | %s | %s | %s | %s (%s) | %s (%s) | %s | %s / %s |' % (
            NAMES[r['library']], r['run'], r['period_ns'], r['util'], r['achieved_ns'], 'yes' if r['clean'] else 'no',
            ' / '.join('%+.3f' % r['setup'][v]['wns_ns'] for v, _ in VIEWS), r['hold_wns_ns'],
            f(r['cell_area_um2'], '{:,.0f}'), f(r['core_area_um2'], '{:,.0f}'), f(r['instances'], '{:,}'),
            f(total(r, 'physical'), '{:.1f}'), f(total(r, 'own'), '{:.1f}'),
            f(energy(r, 'physical'), '{:.0f}'), f(energy(r, 'own'), '{:.0f}'),
            ' / '.join([f(ph['internal_mW'], '{:.2f}'), f(ph['switching_mW'], '{:.2f}'), lk(ph['leakage_mW'])]) if ph else '-',
            r['pegasus_drc'], r['lvs']))
    return '\n'.join(rows)


def power_split(runs):
    """Mean power by component and corner, physical against own Liberty."""
    rows = ['| Library | View | Liberty | Internal mW | Switching mW | Leakage mW | Total mW |',
            '|---|---|---|---:|---:|---:|---:|']
    for k, name in LIBS:
        rs = [r for r in runs if r['library'] == k]
        for v, vname in VIEWS + [('fdsc_fast_view', 'FF 1.95 V -40 C')]:
            for kind in ('physical', 'own'):
                vals = [r['power'][kind].get(v) for r in rs]
                vals = [p for p in vals if p]
                if not vals:
                    continue
                m = lambda key: st.mean(p[key] for p in vals)
                rows.append('| %s | %s | %s | %.2f | %.2f | %s | %.2f |' % (
                    name, vname, kind, m('internal_mW'), m('switching_mW'), lk(m('leakage_mW')), m('total_mW')))
    return '\n'.join(rows)


def figure(runs, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ink, muted, axis, blue = '#0b0b0b', '#52514e', '#c3c2b7', '#2a78d6'
    plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
    names = [name.replace(' (', '\n(').replace('faster ', 'faster\n') for _, name in LIBS]
    allby = [[r for r in runs if r['library'] == k] for k, _ in LIBS]
    by = [[r for r in rs if r['period_ns'] == COMMON] for rs in allby]
    best = lambda rs: min(r['achieved_ns'] for r in rs if r['clean'])
    measures = [
        ('Best clean achieved clock period (ns)', [best(rs) for rs in allby], '{:.3f}'),
        ('Cell area, %.1f ns trials, mean (um2)' % COMMON, [st.mean(r['cell_area_um2'] for r in rs) for rs in by], '{:,.0f}'),
        ('Power at TT, %.1f ns trials, mean (mW)' % COMMON,
         [st.mean(total(r, 'physical') for r in rs) if all(total(r, 'physical') for r in rs) else 0 for rs in by], '{:.1f}'),
        ('Energy/cycle at TT, %.1f ns trials (pJ)' % COMMON,
         [st.mean(energy(r, 'physical') for r in rs) if all(energy(r, 'physical') for r in rs) else 0 for rs in by], '{:.0f}'),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(9, 3.9))
    for ax, (title, values, fmt) in zip(axes.flat, measures):
        top = max(values) or 1
        y = [1, 0]
        ax.barh(y, values, height=0.42, color=blue, linewidth=0)
        for yi, v in zip(y, values):
            ax.text(v + top * 0.02, yi, fmt.format(v), va='center', ha='left', color=ink, fontsize=9)
        ax.set_yticks(y)
        ax.set_yticklabels(names, color=ink, fontsize=8.5)
        ax.set_xlim(0, top * 1.25)
        ax.set_ylim(-0.6, 1.6)
        ax.set_title(title, loc='left', fontsize=10, color=ink, pad=6)
        ax.tick_params(axis='x', colors=muted, labelsize=8, length=0)
        ax.tick_params(axis='y', length=0)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: '{:,.0f}'.format(v) if v >= 10 else '{:g}'.format(v)))
        ax.grid(axis='x', color='#e6e5df', linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ('top', 'right', 'bottom'):
            ax.spines[side].set_visible(False)
        ax.spines['left'].set_color(axis)
    fig.tight_layout(h_pad=1.6, w_pad=2.0)
    full = out.with_name(out.stem + '_full.png')
    fig.savefig(full, dpi=300, facecolor='white')
    plt.close(fig)
    from PIL import Image
    im = Image.open(full).convert('RGB')
    s = 640 / max(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(out, optimize=True)


def main():
    global LIBS
    runs = json.loads((HERE / 'runs.json').read_text())['runs']
    if '--history' in sys.argv:
        i = sys.argv.index('--history')
        LIBS = HISTORY[sys.argv[i + 1] if len(sys.argv) > i + 1 and sys.argv[i + 1] in HISTORY else 'B24']
        sys.argv.append('--no-figure')
    runs = [r for r in runs if r['library'] in dict(LIBS)]
    hist = '--no-figure' in sys.argv and '--history' in sys.argv
    allruns = runs
    if not hist:
        runs = [r for r in runs if r['period_ns'] == COMMON]
        print('### Summary: the trials at the common %.1f ns target\n' % COMMON)
    else:
        print('### Summary\n')
    print(summary(runs))
    if not hist:
        print('\n### Minimum period: every target tried\n')
        print(min_period(allruns))
        print('\n### Same design re-timed with the open Liberty (B2.6: lib/open/; stock: the open stock Liberty) '
              'against the Spectre Liberty it was routed with\n')
        print(open_sta(allruns))
        runs = allruns
    print('\n### Per trial\n')
    print(per_run(runs))
    print('\n### Power by component (means of the trials; the run\'s own clock, vectorless activity)\n')
    print(power_split(runs))
    if '--no-figure' not in sys.argv:
        figure(runs, HERE / 'maf32_summary.png')


if __name__ == '__main__':
    main()
