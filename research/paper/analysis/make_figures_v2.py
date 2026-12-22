# -*- coding: utf-8 -*-
"""
make_figures_v2.py — figures of manuscript v2 (main text: ../figures_v2/figN_*.png|pdf; SI: ../figures_v2/si/figSN_*).
Main text v0.4: Figs. 2-4 here, Figs. 5-8 by make_figures_v2b.py (called from __main__ below); Fig. 1 is drawn in Inkscape.
Inputs: results/v2/asis/*.csv (run_v2.py), results/sweeps_asis.csv, results/glucose_sweeps_asis.csv, the raw dumps,
the datalogs, results/forward_model.csv. Provenance: results/v2/figure_provenance_v2.md.
Templates: T4 = time traces, two stacked panels, Δf_n/n (top) and ΔΓ_n/n (bottom), one curve per overtone;
           T5 = Δf_n/n and ΔΓ_n/n against n with the Kanazawa–Gordon curves. KG-1 = ΔΓ_n/(−Δf_n) against n.
"""
import os, json, math
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import qcmchain as q, data
import make_figures_v2b as v2b   # Figs. 5-8
from palette import FC, GC, BLUE, BROWN, MED, EST_C, N, TXT, TXT2
import make_figures as mf          # v1 figure functions reused for the SI (raw sweeps, G/B locus, fits, repeatability, forward model)

HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "results"); V2 = os.path.join(R, "v2", "asis")
FIG = os.path.normpath(os.path.join(HERE, "..", "figures_v2")); SI = os.path.join(FIG, "si"); os.makedirs(SI, exist_ok=True)
MEDL = {"air": "air", "water": "water", "ipa": "isopropanol", "gluc05": "glucose 5 % w/v", "gluc075": "glucose 7.5 % w/v", "gluc10": "glucose 10 % w/v"}
PROV = []

PH = pd.read_csv(os.path.join(V2, "phases.csv")); SH = pd.read_csv(os.path.join(V2, "shifts.csv")); K2 = pd.read_csv(os.path.join(V2, "kg2_slopes.csv"))
BIAS = pd.read_csv(os.path.join(V2, "bias_per_overtone.csv")); PHI = pd.read_csv(os.path.join(V2, "phi_all.csv"))
XR = pd.read_csv(os.path.join(V2, "glucose_xrel.csv")); RES = pd.read_csv(os.path.join(V2, "glucose_resolution.csv")); XC = pd.read_csv(os.path.join(V2, "glucose_xrel_vs_conc.csv"))
T4D = pd.read_csv(os.path.join(V2, "t4_ds2_datalog.csv")); T4P = pd.read_csv(os.path.join(V2, "t4_sweep_points.csv"))
SW2 = pd.read_csv(os.path.join(R, "sweeps_asis.csv")); SW3 = pd.read_csv(os.path.join(R, "glucose_sweeps_asis.csv"))
SUMM = json.load(open(os.path.join(V2, "summary.json")))
KGC = SUMM["kg_coef"]; SQ = SUMM["sqrt_rhoeta"]


def save(fig, name, source, params, si=False):
    d = SI if si else FIG
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(d, "%s.%s" % (name, ext)), bbox_inches="tight")
    plt.close(fig)
    PROV.append(dict(figure=("si/" if si else "") + name, source=source, script="research/paper/analysis/make_figures_v2.py", params=params))
    print("wrote", name)


def sel(ds, liq, est):
    return SH[(SH.dataset == ds) & (SH.liquid == liq) & (SH.estimator == est)].sort_values("n")


# ------------------------------------------------------------------ Fig 2 (v0.3): raw readings and reconstructed G and B (Fig. 1 is the circuit, drawn in Inkscape)
def fig2_raw_admittance():
    from matplotlib.gridspec import GridSpec
    dumps, _ = data.dumps_0911()
    fig = plt.figure(figsize=(7.2, 5.0))
    gs = GridSpec(2, 2, figure=fig, hspace=0.6, wspace=0.75)
    for j, (s, n, ph) in enumerate((("air_1", 5, "air"), ("wat_1", 5, "water"))):
        f, vm, vp = dumps[(s, n)]
        c = q.chain(f, vm, vp); e = q.argmax_halfheight(c["f"], c["G"]); p = q.fit_psl(c["f"], c["G"], e["f_max"], e["gamma_hh"])
        x = (f - p["fres"]) / 1e3
        ab = fig.add_subplot(gs[0, j])
        ab.plot(x, vm, color=BLUE, lw=0.8); ab.set_ylabel("$V_\\mathrm{MAG}$ [V]", color=BLUE); ab.tick_params(axis="y", colors=BLUE)
        a2 = ab.twinx(); a2.plot(x, vp, color=BROWN, lw=0.8); a2.grid(False); a2.spines["right"].set_visible(True)
        a2.axhline(q.V_PHS_ZERO, color=BROWN, lw=0.7, ls="--"); a2.set_ylim(top=q.V_PHS_ZERO + 0.12)
        a2.text(0.03, (q.V_PHS_ZERO - a2.get_ylim()[0]) / (a2.get_ylim()[1] - a2.get_ylim()[0]) + 0.02, "$V_\\mathrm{PHS}$ = 1.8 V: 0°",
                transform=a2.transAxes, fontsize=6.5, color=BROWN, va="bottom")
        a2.set_ylabel("$V_\\mathrm{PHS}$ [V]", color=BROWN); a2.tick_params(axis="y", colors=BROWN)
        ab.set_xlabel("$f - f_\\mathrm{res}$ [kHz]")
        ab.set_title("(%s)  %s, n = %d, detector outputs" % ("ab"[j], ph, n), loc="left", fontsize=8.5)
        w = np.abs(c["f"] - e["f_max"]) <= 4 * e["gamma_hh"]; xg = (c["f"][w] - p["fres"]) / 1e3
        ag = fig.add_subplot(gs[1, j])
        ag.plot(xg, 1e3 * c["G"][w], color=BLUE, label="$G$"); ag.plot(xg, 1e3 * c["B"][w], color=BROWN, label="$B$")
        ag.axhline(0, color=TXT2, lw=0.5)
        ag.set_xlabel("$f - f_\\mathrm{res}$ [kHz]"); ag.set_ylabel("$G$, $B$ [mS]")
        ag.set_title("(%s)  %s, n = %d, admittance" % ("cd"[j], ph, n), loc="left", fontsize=8.5)
        if j == 0: ag.legend(loc="upper left", fontsize=7.5)
    save(fig, "fig02_raw_admittance", "sweep_dumps_2026-09-11.npz (air_1/g5, wat_1/g5)",
         "raw V_MAG (attenuator removed by the instrument, g<n> files) and V_PHS on the full sweep, dashed V_PHS = 1.8 V (0°); G, B from the chain (SG 51/3 + spline, fold rule, exact inversion) on ±4 Γ_hh; x relative to f_res of P")


# ------------------------------------------------------------------ Figs. 3-4 (v0.3): phase-shifted Lorentzian on G; displacement of the maximum
def fig3_psl_fit(out="fig03_psl_fit"):
    from matplotlib.gridspec import GridSpec
    dumps, _ = data.dumps_0911()
    fig = plt.figure(figsize=(7.55, 3.6))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[2.2, 1], hspace=0.12, wspace=0.28)
    for j, (s, n, ph) in enumerate((("air_1", 5, "air"), ("wat_1", 5, "water"))):
        f, vm, vp = dumps[(s, n)]
        c = q.chain(f, vm, vp); e = q.argmax_halfheight(c["f"], c["G"]); p = q.fit_psl(c["f"], c["G"], e["f_max"], e["gamma_hh"])
        idx = p["idx"]; F = c["f"][idx]; x = (F - p["fres"]) / 1e3; k = lambda v: (v - p["fres"]) / 1e3
        at = fig.add_subplot(gs[0, j]); ar = fig.add_subplot(gs[1, j], sharex=at)
        at.plot(x, 1e3 * c["G"][idx], ".", ms=1.5, color=TXT2, label="reconstructed $G$")
        at.plot(x, 1e3 * q.rotated_lorentzian(F, p["fres"], p["gamma"], p["phi_deg"], p["gmax"], p["g_off"]), color=BLUE, lw=1.2, label="fit, Eq. (4)")
        at.axvline(0, color=BLUE, lw=0.8); at.axvline(k(e["f_max"]), color=TXT, lw=0.9, ls=":", label="maximum of $G$")
        fe = np.array([p["fres"] - p["gamma"], p["fres"] + p["gamma"]])       # f_res ± Γ, marked on the fitted curve
        ge = 1e3 * q.rotated_lorentzian(fe, p["fres"], p["gamma"], p["phi_deg"], p["gmax"], p["g_off"])
        y0 = at.get_ylim()[0]; ya = y0 + 0.08 * (at.get_ylim()[1] - y0)
        at.vlines(k(fe), ya, ge, color=BLUE, lw=0.7, ls=(0, (1, 1.5)))
        at.plot(k(fe), ge, "o", ms=3.5, mfc="white", mec=BLUE, mew=1.0, label="$f_\\mathrm{res} \\pm \\Gamma$ on the fit")
        at.annotate("", xy=(k(fe[0]), ya), xytext=(k(fe[1]), ya), arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.1, shrinkA=0, shrinkB=0))
        at.annotate("2Γ", xy=(0, ya), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7, color=BLUE,
                    bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"))
        yh = 1e3 * (e["baseline"] + e["g_peak"] / 2)                   # half height read on the measured curve
        at.plot([k(e["f_left"]), k(e["f_right"])], [yh, yh], color=TXT, lw=1.0, ls=(0, (2, 1.5)), label="half-height width of $G$, $2\\Gamma_\\mathrm{hh}$")
        at.set_title("(%s)  %s, n = %d" % ("ab"[j], ph, n), loc="left", fontsize=8.5)
        at.text(0.03, 0.96, "Γ = %.0f Hz\nφ = %.1f°\nΓ$_\\mathrm{hh}$ = %.0f Hz" % (p["gamma"], p["phi_deg"], e["gamma_hh"]),
                transform=at.transAxes, ha="left", va="top", fontsize=7, color=TXT2)
        plt.setp(at.get_xticklabels(), visible=False)
        if j == 1: fig.legend(*at.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=5, columnspacing=1.6, fontsize=7)
        ar.plot(x, 100 * p["residual"], color=BLUE, lw=0.9); ar.axhline(0, color=TXT2, lw=0.6); ar.set_ylim(-4, 4)
        ar.set_xlabel("$f - f_\\mathrm{res}$ [kHz]")
        if j == 0:
            at.set_ylabel("$G$ [mS]"); ar.set_ylabel("residual [%]")
    save(fig, out, "sweep_dumps_2026-09-11.npz (air_1/g5, wat_1/g5)",
         "fit of Eq. (4) on ±3 Γ_hh around max G; residual in % of the range of G; circles = f_res ± Γ on the fitted curve, arrow = 2Γ; dashed = half-height crossings of G (baseline = first samples)")


def fig4_psl_bias():
    fig, (ab, ar) = plt.subplots(2, 1, figsize=(3.6, 4.2), sharex=True, gridspec_kw={"height_ratios": [2.4, 1]})
    pp = pd.concat([SW2.assign(dataset="DS-2"), SW3.assign(dataset="DS-3")]); pp = pp[pp.estimator == "psl"]
    for ds, mk in (("DS-2", "o"), ("DS-3", "s")):
        for ph in ("air", "water", "ipa", "gluc05", "gluc075", "gluc10"):
            t = pp[(pp.dataset == ds) & (pp.phase == ph)]
            if t.empty: continue
            kw = dict(ms=4.5, color=MED[ph], mec="white", mew=0.5) if ds == "DS-2" else dict(ms=4.3, color=MED[ph], mfc="none", mew=0.8)
            x = np.tan(np.radians(t.phi_deg) / 2); y = t.bias_meas / t.gamma
            ab.plot(x, y, mk, **kw); ar.plot(x, y - x, mk, **kw)
    lim = [-0.32, 0.08]; ab.plot(lim, lim, color=TXT2, lw=0.8); ab.set_xlim(lim); ab.set_ylim(lim)
    ar.axhline(0, color=TXT2, lw=0.8); ar.set_ylim(-0.15, 0.15)
    ab.set_ylabel("$(f_{G\\max} - f_\\mathrm{res})/\\Gamma$"); ar.set_ylabel("residual$/\\Gamma$"); ar.set_xlabel("$\\tan(\\varphi/2)$")
    for ph in ("air", "water", "ipa", "gluc05", "gluc075", "gluc10"): ab.plot([], [], "s", color=MED[ph], label=MEDL[ph])
    ab.plot([], [], "o", color=TXT, label="first instrument"); ab.plot([], [], "s", mfc="none", color=TXT, label="second instrument")
    ab.legend(fontsize=6.2, loc="lower right", borderaxespad=0.3, handlelength=1)
    fig.tight_layout()
    save(fig, "fig04_psl_bias", "results/sweeps_asis.csv, results/glucose_sweeps_asis.csv (psl rows)",
         "y = (f_Gmax − f_res(P))/Γ_P against x = tan(φ_P/2), identity = Eq. (5); residual y − x below; one point per sweep")


# Figs. 5-8: make_figures_v2b.py


# ------------------------------------------------------------------ SI figures
def si_kg2():
    fig, ax = plt.subplots(1, 3, figsize=(7.4, 4.2))
    panels = (("DS-2", "water", "DS-2 water"), ("DS-2", "ipa", "DS-2 isopropanol"), ("DS-3", "water", "DS-3 water"))
    for k, (ds, liq, title) in enumerate(panels):
        a = ax[k]; keys = []
        for est, mk, mfc in (("argmax_hh", "v", "none"), ("psl", "o", None)):
            s = sel(ds, liq, est)
            a.plot(s.n, -s.df_over_n, mk, color=BLUE, mfc=mfc if mfc else BLUE, ms=4.5, mew=0.9); a.plot(s.n, s.dG_over_n, mk, color=BROWN, mfc=mfc if mfc else BROWN, ms=4.5, mew=0.9)
            r = K2[(K2.dataset == ds) & (K2.liquid == liq) & (K2.estimator == est) & (K2.fit == "n=3-9")].iloc[0]
            nn = np.array([2.5, 10.0])
            a.plot(nn, 10 ** (r.b_df * np.log10(nn) + (np.log10(-s[s.n == 3].df_over_n.iloc[0]) - r.b_df * np.log10(3))), ls=("--" if est == "psl" else ":"), color=BLUE, lw=0.8)
            a.plot(nn, 10 ** (r.b_dG * np.log10(nn) + (np.log10(s[s.n == 3].dG_over_n.iloc[0]) - r.b_dG * np.log10(3))), ls=("--" if est == "psl" else ":"), color=BROWN, lw=0.8)
            for col, sym, b in ((BLUE, "−Δf", r.b_df), (BROWN, "ΔΓ", r.b_dG)):
                keys.append(plt.Line2D([], [], color=col, marker=mk, mfc=mfc if mfc else col, ms=4.5, mew=0.9, lw=0.8, ls=("--" if est == "psl" else ":"),
                                       label=("%s, %s:  %.2f" % ("P" if est == "psl" else "A", sym, b)).replace("-", "−")))
        s0 = sel(ds, liq, "psl"); a.plot(s0.n, -s0.df_KG / s0.n, color=TXT, lw=0.9); keys.append(plt.Line2D([], [], color=TXT, lw=0.9, label="KG:  −0.50"))
        a.set_xscale("log"); a.set_yscale("log"); a.set_xticks(N); a.set_xticklabels([str(n) for n in N]); a.set_xlabel("overtone order n"); a.set_title(title, fontsize=8.5)
        a.legend(handles=keys, fontsize=8.5, title="slope, n = 3–9", title_fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.17), handlelength=2.6, labelspacing=0.3)
    ax[0].set_ylabel("−Δf$_n$/n (blue), ΔΓ$_n$/n (brown) [Hz]")
    fig.tight_layout()
    save(fig, "figS_kg2_loglog", "results/v2/asis/shifts.csv, kg2_slopes.csv", "log–log OLS on n = 3–9; lines drawn through the n = 3 point", si=True)


def si_estimator_errors():
    ests = ["mag_argmax", "argmax_hh", "midpoint", "sym_lin", "circle", "psl"]
    labs = {"mag_argmax": "M", "argmax_hh": "A", "midpoint": "MP", "sym_lin": "S+", "circle": "C", "psl": "P"}
    fig, ax = plt.subplots(1, 3, figsize=(7.4, 3.0))
    for k, (col, lab, ref) in enumerate((("eps_f", "Δf / Δf$_\\mathrm{KG}$ − 1 (water, isopropanol)", 0), ("eps_G", "ΔΓ / ΔΓ$_\\mathrm{KG}$ − 1", 0), ("r_KG1", "ΔΓ / (−Δf), all liquids", 1))):
        a = ax[k]; a.axhline(ref, color=TXT2, lw=0.8)
        for i, est in enumerate(ests):
            for ds, mk, off in (("DS-2", "o", -0.15), ("DS-3", "s", 0.15)):
                s = SH[(SH.dataset == ds) & (SH.estimator == est) & (SH.n >= 3)]
                if col != "r_KG1": s = s[s.liquid.isin(("water", "ipa"))]
                a.plot(np.full(len(s), i) + off, s[col], mk, ms=3.8, color=EST_C[est], mew=0.4 if ds == "DS-2" else 0.9, mec="white" if ds == "DS-2" else EST_C[est], mfc=EST_C[est] if ds == "DS-2" else "none")
        a.set_xticks(range(len(ests))); a.set_xticklabels([labs[e] for e in ests]); a.set_ylabel(lab)
    ax[0].set_ylim(-0.2, 1.3); ax[1].set_ylim(-0.2, 0.6); ax[2].set_ylim(0.4, 1.3)
    ax[2].plot([], [], "o", color=TXT2, label="DS-2 (filled)"); ax[2].plot([], [], "s", mfc="none", color=TXT2, label="DS-3 (open)"); ax[2].legend(fontsize=6.5)
    fig.tight_layout()
    save(fig, "figS_estimator_errors", "results/v2/asis/shifts.csv", "n = 3–9; M's Γ = half of its −3 dB width where it exists (off scale)", si=True)


def si_hh_width():
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    for ds, mk in (("DS-2", "o"), ("DS-3", "s")):
        for ph in ("air", "water", "ipa", "gluc05", "gluc075", "gluc10"):
            s = BIAS[(BIAS.dataset == ds) & (BIAS.phase == ph)]
            if s.empty: continue
            ax.plot(s.hh_pred, s.hh_meas, mk, ms=5, color=MED[ph], mfc=(MED[ph] if ds == "DS-2" else "none"), mew=0.9, label="%s %s" % (ds, MEDL[ph]))
    ax.plot([0.99, 1.09], [0.99, 1.09], color=TXT2, lw=0.8); ax.set_xlabel("√(1 + 2 tan²(φ/2))"); ax.set_ylabel("Γ$_\\mathrm{hh}$ / Γ$_P$"); ax.legend(fontsize=7, loc="center left", bbox_to_anchor=(1.0, 0.5))
    fig.tight_layout()
    save(fig, "figS_halfheight_width", "results/v2/asis/bias_per_overtone.csv", "mean of three sweeps per medium and overtone", si=True)


def si_datalogs():
    imp, amp = data.datalogs_0911()
    t = (imp.t - imp.t.iloc[0]).dt.total_seconds() / 60; ta = (amp.t - amp.t.iloc[0]).dt.total_seconds() / 60
    fig, ax = plt.subplots(2, 2, figsize=(7.4, 4.8), sharex=True)
    for k in range(5):
        n = 2 * k + 1
        f = imp["Frequency_%d" % k]; D = imp["Dissipation_%d" % k]; f_air = f[(t > 27) & (t < 37)].mean()
        ax[0, 0].plot(t, (f - f_air) / n, ".", ms=2, color=FC[n], label="n = %d" % n); ax[1, 0].plot(t, D, ".", ms=2, color=GC[n], label="n = %d" % n)
        fa = amp["Frequency_%d" % k]; w = amp["Dissipation_%d" % k] * 1e6; fa_air = fa[(ta > 27) & (ta < 37)].mean()
        ax[0, 1].plot(ta, (fa - fa_air) / n, ".", ms=2, color=FC[n]); ax[1, 1].plot(ta, w, ".", ms=2, color=GC[n])
    for x0, x1, ph in ((0, 37.2, "air"), (37.3, 61.0, "water"), (61.1, 75.3, "ipa")):
        for a in ax.flat: a.axvspan(x0, x1, color=MED[ph], alpha=0.08, lw=0)
    ax[0, 0].set_title("impedance chain (this work): A live", fontsize=8.5); ax[0, 1].set_title("production magnitude chain, same instants", fontsize=8.5)
    ax[0, 0].set_ylabel("(f$_n$ − f$_{n,\\mathrm{air}}$)/n [Hz]"); ax[1, 0].set_ylabel("D [10⁻⁶]"); ax[1, 1].set_ylabel("width at −0.3 dB [Hz]"); ax[1, 0].set_xlabel("time [min]"); ax[1, 1].set_xlabel("time [min]")
    ax[0, 0].legend(fontsize=7, loc="lower left", markerscale=4); ax[1, 0].legend(fontsize=7, loc="upper left", markerscale=4); ax[1, 1].set_yscale("log")
    fig.tight_layout()
    save(fig, "figS_datalogs_0911", "2026-09-11_12-14-42_multi.csv and _multi_amplitude.csv", "as logged; f_air = mean over 27–37 min", si=True)


def si_glucose_lines():
    g = PH[(PH.dataset == "DS-3")]
    fig, ax = plt.subplots(1, 3, figsize=(7.4, 4.0))
    conc = {"water": 0.0, "gluc05": 5.0, "gluc075": 7.5, "gluc10": 10.0}
    for n in N:
        w = g[(g.phase == "water") & (g.n == n) & (g.estimator == "psl")].iloc[0]
        for j, (col, lab) in enumerate((("fres", "Δf vs water [Hz]"), ("gamma", "ΔΓ vs water [Hz]"), ("D_ppm", "ΔD vs water [10⁻⁶]"))):
            x, y = [], []
            for liq, c in conc.items():
                r = g[(g.phase == liq) & (g.n == n) & (g.estimator == "psl")].iloc[0]; x.append(c); y.append(r[col] - w[col])
            x = np.array(x); y = np.array(y); A = np.column_stack([x, np.ones_like(x)]); sol, *_ = np.linalg.lstsq(A, y, rcond=None)
            shade = (FC if col == "fres" else GC)[n]; ax[j].plot(x, y, "o", ms=4, color=shade, mec="#414141", mew=0.4, zorder=3, label=("n = %d:  %+.1f" % (n, sol[0])).replace("-", "−")); xx = np.array([0, 10.5]); ax[j].plot(xx, sol[0] * xx + sol[1], color=shade, lw=1.1)
            ax[j].set_xlabel("glucose [% w/v]"); ax[j].set_ylabel(lab)
    for a, unit in zip(ax, ("Hz", "Hz", "10⁻⁶")):
        a.legend(fontsize=8.5, title="slope [%s per %% w/v]" % unit, title_fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), handletextpad=0.3, labelspacing=0.3)
    fig.tight_layout()
    save(fig, "figS_glucose_lines", "results/v2/asis/phases.csv (DS-3, P)", "shifts relative to the water plateau; OLS with intercept on 0, 5, 7.5, 10 % w/v", si=True)


def si_fwfix():
    a = pd.read_csv(os.path.join(R, "v2", "asis", "shifts.csv")); f = pd.read_csv(os.path.join(R, "v2", "fwfix", "shifts.csv"))
    m = a.merge(f, on=["dataset", "liquid", "n", "estimator"], suffixes=("_asis", "_fwfix")); m = m[m.estimator.isin(("argmax_hh", "psl"))]
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for est, mk in (("argmax_hh", "v"), ("psl", "o")):
        s = m[m.estimator == est]
        ax[0].plot(s.df_asis, s.df_fwfix - s.df_asis, mk, ms=4, color=EST_C[est], mec="white", mew=0.4, label=mf.EST_L[est]); ax[1].plot(s.dG_asis, s.dG_fwfix - s.dG_asis, mk, ms=4, color=EST_C[est], mec="white", mew=0.4)
    ax[0].set_xlabel("Δf as acquired [Hz]"); ax[0].set_ylabel("Δf(corrected) − Δf(as acquired) [Hz]"); ax[1].set_xlabel("ΔΓ as acquired [Hz]"); ax[1].set_ylabel("ΔΓ(corrected) − ΔΓ(as acquired) [Hz]"); ax[0].legend(fontsize=6.5)
    fig.suptitle("Effect of undoing the firmware carry-over (1/500 of the previous point) on the shifts, both datasets", fontsize=8)
    fig.tight_layout()
    save(fig, "figS_firmware_correction", "results/v2/asis/shifts.csv, results/v2/fwfix/shifts.csv", "difference of the shifts between the two variants", si=True)


def si_phi_vs_frequency():
    fig, ax = plt.subplots(figsize=(5.8, 3.0))
    for ds, mk, lab, col in (("DS-2", "o", "first instrument", BLUE), ("DS-3", "s", "second instrument", BROWN)):      # as in Fig. 8
        for med in ("air", "water"):
            s = PHI[(PHI.dataset == ds) & (PHI.medium == med)].sort_values("n")
            ax.plot(s.f_MHz, s.phi, mk, ms=5, mew=0.9, color=col, mfc="none" if med == "air" else col, label="%s, %s" % (lab, med))
    f = np.linspace(3, 48, 50)
    for tau, ls in ((0.74, ":"), (1.10, "--")): ax.plot(f, -360 * f * 1e6 * tau * 1e-9, color=TXT2, lw=0.8, ls=ls, label="pure delay, τ = %.2f ns" % tau)
    ax.set_xlabel("frequency [MHz]"); ax.set_ylabel("φ [°]"); ax.legend(fontsize=7, loc="center left", bbox_to_anchor=(1.0, 0.5)); ax.set_ylim(-35, 5)
    fig.tight_layout()
    save(fig, "figS_phi_vs_frequency", "results/v2/asis/phi_all.csv; bias_theory.md (delays)", "φ against frequency with the phase of a pure delay for the two delays measured on the short / 50 Ω standards of 2026-09-03", si=True)


if __name__ == "__main__":
    fig2_raw_admittance(); fig3_psl_fit(); fig4_psl_bias()
    import make_figures_v2b
    PROV.extend(make_figures_v2b.main(FIG)); PROV.sort(key=lambda p: p["figure"])
    # SI: v1 functions redirected to the SI folder
    mf.FIG = SI; mf.PROV.clear()
    mf.fig_raw(); mf.fig_GB(); mf.fig_fits(); mf.fig_repeat(); mf.fig_forward()
    for p in mf.PROV:
        p["figure"] = "si/" + p["figure"]; PROV.append(p)
    si_kg2(); si_estimator_errors(); si_hh_width(); si_datalogs(); si_glucose_lines(); si_fwfix(); si_phi_vs_frequency()
    L = ["# Figure provenance — manuscript v2\n", "| figure | source dataset | script | parameters |", "|---|---|---|---|"]
    for p in PROV:
        L.append("| %s | %s | %s | %s |" % (p["figure"], p["source"], p["script"], p["params"]))
    open(os.path.join(R, "v2", "figure_provenance_v2.md"), "w").write("\n".join(L) + "\n")
    # Fig. 1 is hand-drawn: ../figures_v2/fig01_measurement_circuit.svg is the source (since 2026-10-16; before, the v1
    # copy in ../figures/ was copied here). PNG and PDF are exported with Inkscape, not by this script:
    #   inkscape fig01_measurement_circuit.svg --export-type=pdf --export-filename=fig01_measurement_circuit.pdf
    #   inkscape fig01_measurement_circuit.svg --export-type=png --export-dpi=300 --export-filename=fig01_measurement_circuit.png
