# -*- coding: utf-8 -*-
"""
make_figures_v2b.py — Figs. 5-8 of manuscript v0.4 (time traces, estimators in water, Kanazawa–Gordon validation,
rotation angle; Python 3.9.12, numpy 1.21.5, pandas 1.4.2, matplotlib 3.5.1).
Called by make_figures_v2.py, which draws Figs. 2-4 and the SI; can also be run alone:
    python make_figures_v2b.py [--out DIR]          (default ../figures_v2)
Inputs: results/v2/asis/{shifts,t4_sweep_points,t4_ds2_datalog,phi_all,glucose_xrel,glucose_kg3_crc}.csv, summary.json,
and the two plot palettes of the instrument software (software/openQCM/core/constants.py, read as literals, no Qt import).
plus results/v2/review/kg_scenarios.csv (effect of 2 K on the temperature of one liquid: reference bands and bars).
Reads results only: no fit, no refit. Lines joining points are guides to the eye. All shifts are relative to the air of
the same dataset. Fig. 5 shades only the time between the first and the last saved sweep of a medium: the changes of
medium were not timed. The ring in Fig. 5 and the asterisk in Figs. 6-7 mark DS-2, water, n = 3, whose third replica sits on the fold threshold. Fig. 7 (c) divides each liquid shift by the water shift of the same instrument at the SAME overtone
and plots it against the tabulated sqrt(rho*eta) relative to water (CRC table for glucose, run_glucose_kg3.py); no regression.
"""
from pathlib import Path
import ast
import json
import argparse

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = HERE / 'results/v2/asis'
OUT = (HERE / '../figures_v2').resolve()
N = [1, 3, 5, 7, 9]
# Read literal palette assignments without importing the application or Qt.
tree = ast.parse((ROOT / 'software/openQCM/core/constants.py').read_text())
palettes = {}
for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id in ('plot_color_multi', 'plot_color_multi_diss'):
                palettes[target.id] = ast.literal_eval(node.value)
FC = dict(zip(N, [tuple(v / 255 for v in c) for c in palettes['plot_color_multi']]))
GC = dict(zip(N, [tuple(v / 255 for v in c) for c in palettes['plot_color_multi_diss']]))
MED = dict(air='#929292', water='#2a78d6', ipa='#159570', gluc05='#ca9500', gluc075='#d66a35', gluc10='#99468c')
ML = dict(air='Air', water='Water', ipa='Isopropanol', gluc05='Glucose 5%', gluc075='Glucose 7.5%', gluc10='Glucose 10%')
MK = dict(water='o', ipa='s', gluc05='s', gluc075='D', gluc10='^')
SH = pd.read_csv(DATA / 'shifts.csv')
PTS = pd.read_csv(DATA / 't4_sweep_points.csv')
PHI = pd.read_csv(DATA / 'phi_all.csv')
XR = pd.read_csv(DATA / 'glucose_xrel.csv').query("estimator == 'psl'").set_index('liquid')
_sc = pd.read_csv(HERE / 'results/v2/review/kg_scenarios.csv').query("scenario == 'one liquid'")
DT2 = {c.split()[0]: abs(v) for c, v in zip(_sc.case, _sc.effect_pct)}      # % of the reference shift for 2 K, per liquid
SUMMARY = json.loads((DATA / 'summary.json').read_text())
STYLE = {
    'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.titlesize': 12,
    'axes.titleweight': 'semibold', 'axes.labelsize': 11, 'axes.labelpad': 8,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#555555',
    'axes.axisbelow': True, 'axes.grid': True, 'grid.color': '#e4e7eb',
    'grid.linewidth': .6, 'xtick.color': '#444444', 'ytick.color': '#444444',
    'legend.frameon': False, 'legend.fontsize': 9, 'savefig.dpi': 200,
    'pdf.fonttype': 42, 'lines.linewidth': 1.2,
}
CAPTIONS = {}
CHECKS = []
SOURCES = {
    'fig05_time_traces': 'results/v2/asis/t4_sweep_points.csv (PSL, 45 sweeps DS-2 + 75 DS-3); t4_ds2_datalog.csv (time origin of DS-2 only)',
    'fig06_water_estimators': 'results/v2/asis/shifts.csv (DS-2 and DS-3, water, estimators argmax_hh and psl; eps_f, eps_G, r_KG1 and their replica sd); results/v2/review/kg_scenarios.csv (reference band)',
    'fig07_kg_validation': 'results/v2/asis/shifts.csv (DS-2 water and isopropanol, DS-3 water and glucose, psl); summary.json (tabulated sqrt(rho*eta)); glucose_kg3_crc.csv (glucose ratios and CRC reference); results/v2/review/kg_scenarios.csv (reference bars)',
    'fig08_phi': 'results/v2/asis/phi_all.csv',
}

def sel(ds, liq, est='psl'):
    return SH[(SH.dataset == ds) & (SH.liquid == liq) & (SH.estimator == est)].sort_values('n')

def point(ax, x, y, color, marker='o', filled=True, err=None, size=6, **kw):
    return ax.errorbar(x, y, yerr=err, fmt=marker, linestyle='none', ms=size,
                       mfc=color if filled else 'none', mec='#414141' if filled else color,
                       mew=.45 if filled else 1.2, ecolor=color, elinewidth=1,
                       capsize=2.2 if err is not None else 0, zorder=4, **kw)

def handle(color, label, marker='o', filled=True):
    return Line2D([], [], marker=marker, ls='none', ms=6, color=color,
                  mfc=color if filled else 'none', mec='#414141' if filled else color,
                  mew=.45 if filled else 1.2, label=label)

def nlegend(ax, colors, y=1.015):
    ax.legend(handles=[handle(colors[n], f'$n={n}$') for n in N], loc='lower left',
              bbox_to_anchor=(0, y, 1, .08), mode='expand', ncol=5,
              borderaxespad=0, handletextpad=.35, columnspacing=.7, fontsize=9)

def panel(ax, letter, title):
    ax.set_title(f'({letter})  {title}', loc='left', pad=13)

def save(fig, name, caption):
    fig.canvas.draw()
    # Check text stays inside the exported canvas (legends included).
    renderer = fig.canvas.get_renderer()
    outside = []
    ticks = set()
    def collect_ticks(a):
        for axis in (a.xaxis, a.yaxis):
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                ticks.update((tick.label1, tick.label2))
        for child in a.child_axes: collect_ticks(child)
    for a in fig.axes: collect_ticks(a)
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_visible() or not t.get_text():
            continue
        box = t.get_window_extent(renderer)
        # Invisible/out-of-range tick labels are not drawn by Matplotlib.
        if t in ticks:
            continue
        if box.x0 < -2 or box.y0 < -2 or box.x1 > fig.bbox.width + 2 or box.y1 > fig.bbox.height + 2:
            outside.append(t.get_text())
    CHECKS.append({'figure': name, 'text_outside_canvas': outside})
    for ext in ('png', 'pdf'):
        fig.savefig(OUT / f'{name}.{ext}', facecolor='white', bbox_inches='tight', pad_inches=0.15)
    plt.close(fig)
    CAPTIONS[name] = caption
    print(name, 'saved', flush=True)

RED = '#c0392b'                             # DS-2, water, n = 3: a replica on the fold threshold

def ring(ax, x, y):
    ax.plot(x, y, 'o', ms=13, mfc='none', mec=RED, mew=1.3, zorder=5)

def star(ax, x, y):
    ax.text(x, y, '*', color=RED, fontsize=15, fontweight='bold', ha='center', va='center', zorder=5)

def time_traces():
    fig, axs = plt.subplots(2, 2, figsize=(12.8, 8.5), sharex='col')
    fig.subplots_adjust(left=.09, right=.985, top=.84, bottom=.085, hspace=.28, wspace=.19)
    backgrounds = dict(air='#f2f3f4', water='#eaf2fb', ipa='#e6f3eb', gluc05='#faf1d7', gluc075='#f7dfca', gluc10='#e5d8f0')
    datalog_t0 = pd.to_datetime(pd.read_csv(DATA / 't4_ds2_datalog.csv').t).min()
    for col, ds in enumerate(('DS-2', 'DS-3')):
        pts = PTS[(PTS.dataset == ds) & (PTS.estimator == 'psl')].copy()
        t0 = datalog_t0 if ds == 'DS-2' else pd.to_datetime(pts.mtime).min()
        pts['tm'] = (pd.to_datetime(pts.mtime) - t0).dt.total_seconds() / 60
        assert len(pts) == (45 if ds == 'DS-2' else 75)
        for row, (field, colors) in enumerate((('df_over_n', FC), ('dG_over_n', GC))):
            a = axs[row, col]
            for n in N:
                for medium, s in pts[pts.n == n].sort_values('tm').groupby('phase', sort=False):
                    a.plot(s.tm, s[field], color=colors[n], lw=1.1, zorder=3)      # joined within a medium only
                    point(a, s.tm, s[field], colors[n], size=5.4)
                    if (ds, medium, n) == ('DS-2', 'water', 3): ring(a, s.tm.iloc[-1], s[field].iloc[-1])
            nlegend(a, colors)
            a.set_ylabel(r'$\Delta f_n/n$ [Hz]' if row == 0 else r'$\Delta\Gamma_n/n$ [Hz]')
            a.margins(y=.2)
            if row == 1: a.set_xlabel('Time [min]')
        span = pts.groupby('phase').tm.agg(['min', 'max']).sort_values('min')
        bands = [(lo - 1, hi + 1, medium) for medium, lo, hi in span.itertuples()]      # first to last sweep, 1 min of margin
        for lo, hi, medium in bands:
            for a in axs[:, col]:
                a.axvspan(lo, hi, color=backgrounds[medium], lw=0, zorder=0)
            lab = ML[medium].replace('Glucose ', 'Glc ')
            axs[0,col].text((lo+hi)/2, .975, lab, transform=axs[0,col].get_xaxis_transform(),
                            ha='center', va='top', fontsize=9, color='#333333')
            for k, t in enumerate(sorted(pts[(pts.phase == medium) & (pts.n == 5)].tm)):      # set number, lower panels
                axs[1,col].text(t, .955, str(k + 1), transform=axs[1,col].get_xaxis_transform(),
                                ha='center', va='top', fontsize=8.5, color='#555555')
        for a in axs[:, col]: a.set_xlim(bands[0][0]-1, bands[-1][1]+1)
    fig.text(.31, .893, '(a) first instrument', ha='center', fontweight='semibold', fontsize=12)
    fig.text(.785, .893, '(b) second instrument', ha='center', fontweight='semibold', fontsize=12)
    save(fig, 'fig05_time_traces', 'PSL only; Δf_n/n and ΔΓ_n/n relative to the mean of the three air sweeps of the same dataset; DS-2 time origin = start of its datalog; time = writing of the sweep file; lines join the sweeps of one overtone within a medium (guide to the eye); shaded: first to last saved sweep of each medium with 1 min of margin, the change of medium falls in the unshaded gaps and was not timed; 1-3: sweep set; ring: DS-2, water, n = 3, third set (fold threshold); palettes plot_color_multi (Δf) and plot_color_multi_diss (ΔΓ) of the instrument software')

EST = (('argmax_hh', 'v', False, '--'), ('psl', 'o', True, '-'))

def series(ax, x, y, color, marker, filled, ls, err=None, size=7):
    ax.plot(x, y, color=color, lw=.8, alpha=.6, ls=ls, zorder=3)
    point(ax, x, y, color, marker, filled, err, size)

def overtone_axis(ax):
    # The fundamental is shown but excluded from the summary ranges: grey band.
    ax.set_xticks(N); ax.set_xlim(.5, 9.5); ax.axvspan(.5, 2, color='#f1f1f1', lw=0, zorder=0)

def water_comparison():
    fig, ax = plt.subplots(2, 2, figsize=(10, 5.6), sharex=True, sharey='row', gridspec_kw={'height_ratios': [1.7, 1]})
    for c, ds in enumerate(('DS-2', 'DS-3')):
        a = ax[0, c]; a.axhline(0, color='#555555', lw=.9); overtone_axis(a)
        a.axhspan(-DT2['water'], DT2['water'], color='#f0dfb4', lw=0, zorder=1)
        for field, color in (('eps_f', FC[3]), ('eps_G', GC[3])):
            for est, mk, filled, ls in EST:
                s = sel(ds, 'water', est)
                kg = s.df_KG if field == 'eps_f' else s.dG_KG
                series(a, s.n, 100 * s[field], color, mk, filled, ls, 100 * (s.df_sd if field == 'eps_f' else s.dG_sd) / kg.abs())
        a.set_title(f'({chr(97 + c)})  ' + ('first instrument' if c == 0 else 'second instrument'), loc='left')
        b = ax[1, c]; b.axhline(1, color='#555555', ls='--', lw=.9); overtone_axis(b)
        for est, mk, filled, ls in EST:
            s = sel(ds, 'water', est)
            series(b, s.n, s.r_KG1, '#444444', mk, filled, ls, s.r_KG1_sd, 6)
        b.set_xlabel('Overtone order $n$')
    star(ax[0, 0], 3, 32); star(ax[1, 0], 3, 1.12)
    ax[0, 0].set_ylabel('error vs Kanazawa–Gordon [%]'); ax[1, 0].set_ylabel(r'$\Delta\Gamma_n/(-\Delta f_n)$')
    ax[1, 0].set_ylim(.65, 1.35)
    fig.legend(handles=[handle('#555555', 'A: maximum of G + half-height width', 'v', False), handle('#555555', 'P: phase-shifted Lorentzian'),
                        Line2D([], [], color=FC[3], lw=2, label=r'frequency shift $\Delta f_n$'),
                        Line2D([], [], color=GC[3], lw=2, label=r'half-bandwidth shift $\Delta\Gamma_n$'),
                        Rectangle((0, 0), 1, 1, color='#f0dfb4', label='reference, $\\pm$2 K on the water'),
                        Line2D([], [], marker='$*$', ls='none', ms=8, color=RED, label='one replica on the fold threshold')],
               loc='upper center', ncol=3, bbox_to_anchor=(.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, .895))
    save(fig, 'fig06_water_estimators', 'water, both instruments; top: ε_f = Δf_n/Δf_KG − 1 and ε_Γ = ΔΓ_n/ΔΓ_KG − 1 in % (KG for water at 25 °C, measured air fundamental), estimators A = argmax_hh (open ▽, dashed) and P = psl (filled ○, solid); bottom: r_n = ΔΓ_n/(−Δf_n), dashed y = 1, error bars, both rows: replica sd of liquid and air in quadrature (KG value exact); beige: change of the KG shift for ±2 K on the water (kg_scenarios.csv, a scenario, not an uncertainty); asterisk: DS-2, n = 3, third replica on the fold threshold; grey band: n = 1, excluded from the summary ranges')

NM = {3: 'o', 5: 's', 7: 'D', 9: '^'}      # overtone markers of Fig. 7c

def kg_validation():
    crc = pd.read_csv(DATA / 'glucose_kg3_crc.csv')
    fig = plt.figure(figsize=(13, 4.8))
    gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 1.25], height_ratios=[2.3, 1], wspace=.3, hspace=.08,
                          left=.06, right=.99, top=.92, bottom=.14)
    a1 = fig.add_subplot(gs[:, 0]); a2 = fig.add_subplot(gs[:, 1], sharey=a1)
    for a, ds, liqs, title in ((a1, 'DS-2', ['water', 'ipa'], '(a)  KG-1, first instrument'),
                               (a2, 'DS-3', ['water', 'gluc05', 'gluc075', 'gluc10'], '(b)  KG-1, second instrument')):
        a.axhline(1, color='#555555', ls='--', lw=.9); overtone_axis(a)
        for liq in liqs:
            s = sel(ds, liq)
            a.plot(s.n, s.r_KG1, color=MED[liq], lw=1)
            point(a, s.n, s.r_KG1, MED[liq], MK[liq], True, s.r_KG1_sd, size=6)
        a.set_xlabel('Overtone order $n$'); a.set_title(title, loc='left')
        a.legend(handles=[handle(MED[l], ML[l], MK[l]) for l in liqs], fontsize=8, loc='upper right', ncol=2)
    a1.set_ylabel(r'$\Delta\Gamma_n/(-\Delta f_n)$'); a1.set_ylim(.8, 1.35); star(a1, 3, 1.062)
    p = fig.add_subplot(gs[0, 2]); d = fig.add_subplot(gs[1, 2], sharex=p)
    water = sel('DS-2', 'water').set_index('n'); ipa = sel('DS-2', 'ipa').set_index('n')
    x_ipa = SUMMARY['sqrt_rhoeta']['ipa'] / SUMMARY['sqrt_rhoeta']['water']
    rows = [(x_ipa, n, ipa.loc[n, 'df'] / water.loc[n, 'df'], ipa.loc[n, 'dG'] / water.loc[n, 'dG']) for n in (3, 5, 7, 9)]
    rows += [(r.x_crc, r.n, r.R_f, r.R_Gamma) for r in crc[crc.n >= 3].itertuples()]
    xx = np.array([.98, 1.4])
    p.plot(xx, xx, color='#555555', lw=.9); d.axhline(0, color='#555555', lw=.9)
    for x, name in [(x_ipa, 'ipa')] + [(v, 'glucose') for v in sorted(set(crc.x_crc[crc.n >= 3]))]:
        dx = x * DT2[name] / 100                                                  # 2 K on that liquid, water unchanged
        p.errorbar(x, x, xerr=dx, fmt='none', ecolor='#b58900', elinewidth=1.6, capsize=3, zorder=2)
        d.add_patch(Rectangle((x - .011, -DT2[name]), .022, 2 * DT2[name], color='#f0dfb4', lw=0, zorder=1))
    for x, n, rf, rg in rows:                                                     # Δf left, ΔΓ right of the tabulated value
        for a, yf, yg in ((p, rf, rg), (d, 100 * (rf / x - 1), 100 * (rg / x - 1))):
            a.plot(x - .005, yf, NM[n], color=FC[3], mec='#414141', mew=.4, ms=5, zorder=4)
            a.plot(x + .005, yg, NM[n], mfc='white', color=GC[3], mew=1.1, ms=5, zorder=4)
    p.plot(1, 1, 'o', color=MED['water'], ms=6, zorder=4)
    p.annotate('water', (1, 1), xytext=(1.0, 1.05), fontsize=8, ha='center')
    p.annotate('glucose\n5, 7.5, 10 % w/v', (1.12, 1.12), xytext=(1.12, 1.22), fontsize=8, ha='center')
    p.annotate('isopropanol', (x_ipa, x_ipa), xytext=(x_ipa - .075, 1.385), fontsize=8, ha='center')
    p.set_xlim(*xx); p.set_ylim(.97, 1.43); plt.setp(p.get_xticklabels(), visible=False)
    p.set_ylabel('shift ratio to water'); p.set_title(r'(c)  KG-3, $n$ = 3–9', loc='left')
    d.set_ylim(-8, 8); d.set_ylabel('deviation [%]'); d.set_xlabel(r'tabulated $\sqrt{\rho\eta}/\sqrt{\rho\eta}_{\rm water}$')
    handles = [handle('#777777', f'$n={n}$', NM[n]) for n in (3, 5, 7, 9)]
    handles += [handle(FC[3], r'$\Delta f_n$', 'o'), Line2D([], [], marker='o', ls='none', ms=6, mfc='white', mec=GC[3], mew=1.1, label=r'$\Delta\Gamma_n$'),
                Line2D([], [], color='#b58900', lw=1.6, label='reference, $\\pm$2 K')]
    p.legend(handles=handles, fontsize=7.5, loc='upper left', ncol=2, columnspacing=1)
    CHECKS.append({'figure': 'fig07_kg_validation', 'kg3_points': 2 * len(rows),
                   'kg3_x_glucose': sorted({round(float(r[0]), 4) for r in rows[4:]}), 'kg3_x_ipa': round(x_ipa, 4)})
    save(fig, 'fig07_kg_validation', '(a, b) r_n = ΔΓ_n/(−Δf_n) per liquid, P, dashed y = 1, grey band n = 1; (c) solution shift / water shift at the same n (P, n = 3–9; isopropanol on the first instrument, glucose on the second) against tabulated √(ρη) relative to water (isopropanol: summary.json, 25 °C; glucose: CRC 84th ed. p. 8-64, 20 °C, glucose_kg3_crc.csv), identity line = KG-3; marker = overtone, Δf points drawn 0.005 to the left and ΔΓ points 0.005 to the right of the tabulated value; ochre bar and beige boxes: ±2 K on that liquid with the water unchanged (kg_scenarios.csv; glucose with the coefficient of water), a scenario, not an uncertainty; below, deviation 100·(ratio/x − 1)')

def phase():
    fig, a = plt.subplots(figsize=(5.2, 3.8))
    for ds, mk, lab, color in (('DS-2', 'o', 'first instrument', MED['water']), ('DS-3', 's', 'second instrument', MED['gluc075'])):
        t = PHI[PHI.dataset == ds]
        air = t[t.medium == 'air'].sort_values('n')
        liq = t[t.medium != 'air'].groupby('n').agg(f=('f_MHz', 'mean'), lo=('phi', 'min'), hi=('phi', 'max'), m=('phi', 'mean')).reset_index()
        a.errorbar(liq.f, liq.m, yerr=[liq.m - liq.lo, liq.hi - liq.m], fmt=mk, color=color, ms=6, capsize=2.5, ls='-', lw=1, label=f'{lab}, liquids')
        a.plot(air.f_MHz, air.phi, mk, mfc='none', color=color, ls='--', lw=1, ms=6, label=f'{lab}, air')
    a.axhline(0, color='#777777', lw=.8)
    a.set_xlabel('Frequency [MHz]'); a.set_ylabel(r'Rotation angle $\varphi$ [°]'); a.set_xticks([5, 15, 25, 35, 45])
    a.legend(fontsize=8, loc='lower left')
    fig.tight_layout()
    save(fig, 'fig08_phi', 'P fit; liquids: mean over the liquids of each instrument, bar = min–max range of the liquid means; air: mean of three sweeps, open / dashed; x = mean resonance frequency of the overtone')

def main(out=None):
    """Draw the four figures into `out` (default ../figures_v2); return provenance rows for figure_provenance_v2.md."""
    global OUT
    if out is not None:
        OUT = Path(out).resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    CAPTIONS.clear(); CHECKS.clear()
    with plt.style.context(['default', STYLE]):      # independent of rcParams set by the caller
        time_traces(); water_comparison(); kg_validation(); phase()
    assert all(not c.get('text_outside_canvas', []) for c in CHECKS), 'Text outside canvas'
    return [dict(figure=name, source=SOURCES[name], script='research/paper/analysis/make_figures_v2b.py', params=CAPTIONS[name])
            for name in CAPTIONS]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument('--out', type=Path, default=None, help='output folder (default ../figures_v2)')
    main(parser.parse_args().out)
    print(json.dumps(CHECKS, indent=2))
