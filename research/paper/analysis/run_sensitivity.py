# -*- coding: utf-8 -*-
"""
run_sensitivity.py — how much the published shifts depend on the analysis choices (review R4).

    python run_sensitivity.py            (~2 min, all cores)

The v0.4 pipeline makes a handful of choices with no physical reference: the fold threshold (depth ≥ 0.88 of the
way from the off-resonance reading to 0°), the fit window (±3 Γ_hh about the maximum of G, clipped by the sweep edge
on one side), the baseline of the half-height estimator (mean of the first 100 samples), the smoothing, the firmware
variant, and the 300-point thinning of the instrument's fit. This script reruns A (maximum of G + half-height width)
and P (phase-shifted Lorentzian) on all 120 sweeps of DS-2 and DS-3 under one change at a time, keeps the v0.4 run as
the reference, and reports what moves. Nothing is chosen by closeness to Kanazawa–Gordon.

Scenarios ("rule" = a defensible alternative setting; "forced" = the two extreme fold assignments, a diagnostic):
    base        v0.4: threshold 0.88, ±3 Γ_hh window, 100-sample baseline, SG 51/3 + spline, as-is, full grid
    thr087 / thr089                 fold threshold 0.87 / 0.89                                      (rule)
    win_clipsym                     symmetric window of radius min(3 Γ_hh, distance to either edge)  (rule)
    win_2p5 / win_2                 ±2.5 Γ_hh / ±2 Γ_hh                                             (rule)
    nbase50 / nbase200              baseline from the first 50 / 200 samples (A, and the seed of P)  (rule)
    nosmooth                        raw samples, no SG / spline                                      (rule)
    fwfix                           firmware carry undone                                            (rule)
    dec300                          P fitted on 300 points, as the instrument does                    (rule)
    fold_all / fold_none            every sweep folded / none folded                                  (forced)

Outputs in results/v2/review/:
    sensitivity_sweeps.csv   scenario × sweep × estimator: fold decision, depth, margin to the threshold, distance of
                             the reading's minimum from the maximum of G (Γ_hh), window available on each side (Γ_hh),
                             f, Γ, φ, rms, gate result (the fallback reason, if any)
    sensitivity_shifts.csv   scenario × dataset × liquid × n × estimator: Δf, ΔΓ, ε_f, ε_Γ (water, isopropanol), KG-1,
                             KG-3 ratios to water and their deviation from the tabulated √(ρη) ratio, fold counts
    sensitivity_range.csv    dataset × liquid × n (P and A): v0.4 value, min/max over the rule scenarios and over all,
                             number of sweep fold decisions that differ from v0.4
    sensitivity_checks.csv   per scenario, the paper's aggregate statements (water: mean |ε| for A and P, P better in
                             k of 8; KG-1 range; KG-3 isopropanol and glucose deviations)
    sensitivity.md           the same as tables
"""
import os
import math
import multiprocessing as mp

import numpy as np
import pandas as pd

import qcmchain as q
import data
from run_glucose_kg3 import crc_reference, LIQ as GLUC_LIQ

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "v2", "review")
N = (1, 3, 5, 7, 9)
SCEN = {
    "base":        dict(kind="base"),
    "thr087":      dict(kind="rule", thr=0.87),
    "thr089":      dict(kind="rule", thr=0.89),
    "win_clipsym": dict(kind="rule", clip=True),
    "win_2p5":     dict(kind="rule", band=2.5),
    "win_2":       dict(kind="rule", band=2.0),
    "nbase50":     dict(kind="rule", nbase=50),
    "nbase200":    dict(kind="rule", nbase=200),
    "nosmooth":    dict(kind="rule", smooth=False),
    "fwfix":       dict(kind="rule", fix=True),
    "dec300":      dict(kind="rule", mp=300),
    "fold_all":    dict(kind="forced", fold=True),
    "fold_none":   dict(kind="forced", fold=False),
}
DEFAULT = dict(thr=q.FOLD_DEPTH_MIN, band=q.PSL_BAND_GAMMA, clip=False, nbase=q.BASELINE_SAMPLES, smooth=True, fix=False,
               mp=None, fold=None)


def sweeps():
    """[(dataset, set, phase, n, f, V_MAG, V_PHS)] for the 45 + 75 sweeps."""
    out = []
    d2, _ = data.dumps_0911()
    for (s, n), (f, vm, vp) in sorted(d2.items()):
        out.append(("DS-2", s, {"air": "air", "wat": "water", "ipa": "ipa"}[s[:3]], n, f, vm, vp))
    d3, _ = data.glucose_0529()
    for (s, n), (f, vm, vp) in sorted(d3.items()):
        out.append(("DS-3", s, s.rsplit("_", 1)[0], n, f, vm, vp))
    return out


def analyse(item):
    ds, s, ph, n, f, vm, vp = item
    chains = {}

    def chain(fix, smooth, fold):
        key = (fix, smooth, fold)
        if key not in chains:
            chains[key] = q.chain(f, vm, vp, smoothing=smooth, firmware_fix=fix, fold=fold)
        return chains[key]

    rows = []
    for name, sc in SCEN.items():
        p = dict(DEFAULT, **sc)
        ref = chain(p["fix"], p["smooth"], None)                 # the rule's diagnostics for this preprocessing
        info = ref["fold_info"]
        if p["fold"] is not None:
            fold = p["fold"]
        else:
            fold = bool(np.isfinite(info["depth"]) and info["depth"] >= p["thr"] and info["off_gamma"] <= q.FOLD_PEAK_MAX_GAMMA)
        c = ref if fold == ref["fold"] else chain(p["fix"], p["smooth"], fold)
        F, G = c["f"], c["G"]
        e = q.argmax_halfheight(F, G, n_base=p["nbase"])
        f0, g0 = e["f_max"], e["gamma_hh"]
        if p["clip"]:
            half = min(p["band"] * g0, F[-1] - f0, f0 - F[0])
            mask = np.abs(F - f0) <= half
        else:
            mask = q.fit_window(F, f0, g0, p["band"])
        fit = q.fit_psl(F, G, f0, g0, mask=mask, max_points=p["mp"])
        ok, reason = q.psl_gate(fit, g0, float(F[mask].min()), float(F[mask].max()))
        common = dict(scenario=name, kind=p["kind"], dataset=ds, set=s, phase=ph, n=n, fold=fold, depth=info["depth"],
                      depth_margin=info["depth"] - p["thr"], r_min_off_gamma=info["off_gamma"],
                      window_left_gamma=(f0 - F[0]) / g0, window_right_gamma=(F[-1] - f0) / g0,
                      window_used_left=(f0 - F[mask].min()) / g0, window_used_right=(F[mask].max() - f0) / g0)
        rows.append(dict(common, estimator="argmax_hh", fres=f0, gamma=g0, phi_deg=np.nan, rms_rel=np.nan, gate_ok=True, gate_reason=""))
        rows.append(dict(common, estimator="psl", fres=fit["fres"], gamma=fit["gamma"], phi_deg=fit["phi_deg"],
                         rms_rel=fit["rms_rel"], gate_ok=ok, gate_reason=reason, n_fit=fit["n_fit"]))
    return rows


def shifts(sw):
    """Plateau means over the three replicas, shifts against the air of the same dataset and scenario."""
    g = sw.groupby(["scenario", "kind", "dataset", "phase", "n", "estimator"]).agg(
        fres=("fres", "mean"), fres_sd=("fres", "std"), gamma=("gamma", "mean"), gamma_sd=("gamma", "std"),
        folds=("fold", "sum")).reset_index()
    x_ipa = math.sqrt(q.LIQUIDS["ipa"]["rho"] * q.LIQUIDS["ipa"]["eta"] / (q.LIQUIDS["water"]["rho"] * q.LIQUIDS["water"]["eta"]))
    x_tab = dict(water=1.0, ipa=x_ipa, **{liq: float(crc_reference(c)[3]) for liq, c in GLUC_LIQ.items()})
    rows = []
    for (sc, kind, ds, est), t in g.groupby(["scenario", "kind", "dataset", "estimator"]):
        t = t.set_index(["phase", "n"])
        f0 = float(g[(g.scenario == sc) & (g.dataset == ds) & (g.phase == "air") & (g.n == 1) & (g.estimator == "psl")].fres.iloc[0])
        for liq in sorted({p for p, _ in t.index} - {"air"}):
            kg = q.kanazawa_gordon(f0, N, **q.LIQUIDS[liq]) if liq in q.LIQUIDS else [np.nan] * len(N)
            for i, n in enumerate(N):
                a, l, w = t.loc[("air", n)], t.loc[(liq, n)], t.loc[("water", n)]
                df, dG = l.fres - a.fres, l.gamma - a.gamma
                dfw, dGw = w.fres - a.fres, w.gamma - a.gamma
                Rf, RG = df / dfw, dG / dGw
                rows.append(dict(scenario=sc, kind=kind, dataset=ds, liquid=liq, n=n, estimator=est, df=df, dG=dG,
                                 eps_f=df / kg[i] - 1, eps_G=dG / -kg[i] - 1, r_KG1=dG / -df,
                                 R_f=Rf, R_Gamma=RG, x_tab=x_tab[liq], dev_f=Rf / x_tab[liq] - 1, dev_G=RG / x_tab[liq] - 1,
                                 folds_air=int(a.folds), folds_liq=int(l.folds)))
    return pd.DataFrame(rows)


def checks(sh):
    rows = []
    for sc, t in sh.groupby("scenario", sort=False):
        w = t[(t.liquid == "water") & (t.n >= 3)].pivot_table(index=["dataset", "n"], columns="estimator", values=["eps_f", "eps_G"])
        p3 = t[(t.estimator == "psl") & (t.n >= 3)]
        ipa = p3[p3.liquid == "ipa"]; glc = p3[p3.liquid.str.startswith("gluc")]
        rows.append(dict(scenario=sc, kind=t.kind.iloc[0],
                         water_mean_abs_eps_f_A=100 * w["eps_f"]["argmax_hh"].abs().mean(), water_mean_abs_eps_f_P=100 * w["eps_f"]["psl"].abs().mean(),
                         water_P_better_f=int((w["eps_f"]["psl"].abs() < w["eps_f"]["argmax_hh"].abs()).sum()),
                         water_mean_abs_eps_G_A=100 * w["eps_G"]["argmax_hh"].abs().mean(), water_mean_abs_eps_G_P=100 * w["eps_G"]["psl"].abs().mean(),
                         water_P_better_G=int((w["eps_G"]["psl"].abs() < w["eps_G"]["argmax_hh"].abs()).sum()),
                         KG1_P_min=p3.r_KG1.min(), KG1_P_max=p3.r_KG1.max(),
                         ipa_dev_f_mean=100 * ipa.dev_f.mean(), ipa_dev_G_mean=100 * ipa.dev_G.mean(),
                         gluc_dev_f_mean=100 * glc.dev_f.mean(), gluc_dev_G_mean=100 * glc.dev_G.mean(),
                         gluc_dev_f_min=100 * glc.dev_f.min(), gluc_dev_f_max=100 * glc.dev_f.max()))
    return pd.DataFrame(rows)


def ranges(sh, sw):
    base = sh[sh.scenario == "base"].set_index(["dataset", "liquid", "n", "estimator"])
    bf = sw[(sw.scenario == "base") & (sw.estimator == "psl")].set_index(["dataset", "set", "n"]).fold
    changed = {}
    for sc, t in sw[(sw.estimator == "psl") & (sw.scenario != "base")].groupby("scenario"):
        d = t.set_index(["dataset", "set", "n"]).fold != bf
        changed[sc] = d
    rows = []
    for key, b in base.iterrows():
        ds, liq, n, est = key
        sel = sh[(sh.dataset == ds) & (sh.liquid == liq) & (sh.n == n) & (sh.estimator == est)]
        rule = sel[sel.kind != "forced"]
        row = dict(dataset=ds, liquid=liq, n=n, estimator=est)
        for col in ("df", "dG", "eps_f", "eps_G", "r_KG1", "dev_f", "dev_G"):
            row[col + "_base"] = b[col]
            row[col + "_rule_min"], row[col + "_rule_max"] = rule[col].min(), rule[col].max()
            row[col + "_all_min"], row[col + "_all_max"] = sel[col].min(), sel[col].max()
        sets = [s for s in sw[(sw.dataset == ds) & (sw.phase.isin(["air", liq])) & (sw.n == n)].set.unique()]
        row["fold_changes_rule"] = int(sum(changed[sc].loc[[(ds, s, n) for s in sets]].sum()
                                           for sc in changed if SCEN[sc]["kind"] == "rule"))
        row["rule_scenario_extreme_dG"] = ", ".join(sorted({rule.loc[rule.dG.idxmin(), "scenario"], rule.loc[rule.dG.idxmax(), "scenario"]}))
        rows.append(row)
    return pd.DataFrame(rows)


def report(sw, sh, rg, ck):
    L = ["# Sensitivity of the shifts to the analysis choices (review R4)\n",
         "Generated by `run_sensitivity.py`. v0.4 = scenario `base`. \"rule\" scenarios are alternative settings of the "
         "same rule; \"forced\" ones assign the fold to every sweep or to none (diagnostic extremes). P unless stated.\n",
         "## Sweeps near the fold threshold (base)\n",
         "| dataset | set | n | depth | margin to 0.88 | fold |\n|---|---|---|---|---|---|"]
    b = sw[(sw.scenario == "base") & (sw.estimator == "psl")]
    for _, r in b[b.depth_margin.abs() < 0.02].sort_values(["dataset", "n", "set"]).iterrows():
        L.append("| %s | %s | %d | %.5f | %+.5f | %s |" % (r.dataset, r.set, r.n, r.depth, r.depth_margin, r.fold))
    L.append("\n## Right edge of the sweep inside the ±3 Γ_hh window (base)\n")
    cl = b[b.window_right_gamma < 3]
    L.append("%d of %d sweeps: %s.\n" % (len(cl), len(b), "; ".join("%s %s n=%d (%d)" % (k[0], k[1], k[2], len(v)) for k, v in cl.groupby(["dataset", "phase", "n"]))))
    L.append("## Aggregate statements per scenario\n")
    L.append("| scenario | kind | water mean \\|ε_f\\| A / P [%] | P better (f) | water mean \\|ε_Γ\\| A / P [%] | P better (Γ) | KG-1 P, n ≥ 3 | IPA KG-3 dev f / Γ [%] | glucose KG-3 dev f / Γ [%] |\n|---|---|---|---|---|---|---|---|---|")
    for _, r in ck.iterrows():
        L.append("| %s | %s | %.2f / %.2f | %d/8 | %.2f / %.2f | %d/8 | %.3f–%.3f | %+.2f / %+.2f | %+.2f / %+.2f |" % (
            r.scenario, r.kind, r.water_mean_abs_eps_f_A, r.water_mean_abs_eps_f_P, r.water_P_better_f, r.water_mean_abs_eps_G_A,
            r.water_mean_abs_eps_G_P, r.water_P_better_G, r.KG1_P_min, r.KG1_P_max, r.ipa_dev_f_mean, r.ipa_dev_G_mean,
            r.gluc_dev_f_mean, r.gluc_dev_G_mean))
    L.append("\n## Per dataset × liquid × n (P): v0.4 value and range over the rule scenarios\n")
    L.append("| dataset | liquid | n | Δf v0.4 [Hz] | rule range | ΔΓ v0.4 [Hz] | rule range | ε_Γ v0.4 [%] | rule range | KG-1 v0.4 | rule range | fold decisions changed | extremes of ΔΓ |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in rg[rg.estimator == "psl"].iterrows():
        eg = ("%+.1f | %+.1f…%+.1f" % (100 * r.eps_G_base, 100 * r.eps_G_rule_min, 100 * r.eps_G_rule_max)) if np.isfinite(r.eps_G_base) else "n/a | n/a"
        L.append("| %s | %s | %d | %.1f | %.1f…%.1f | %.1f | %.1f…%.1f | %s | %.3f | %.3f…%.3f | %d | %s |" % (
            r.dataset, r.liquid, r.n, r.df_base, r.df_rule_min, r.df_rule_max, r.dG_base, r.dG_rule_min, r.dG_rule_max, eg,
            r.r_KG1_base, r.r_KG1_rule_min, r.r_KG1_rule_max, r.fold_changes_rule, r.rule_scenario_extreme_dG))
    gates = sw[(sw.estimator == "psl") & ~sw.gate_ok]
    L.append("\n## Gate rejections (fallback) over all scenarios: %d of %d fits%s\n" % (
        len(gates), int((sw.estimator == "psl").sum()), (": " + "; ".join("%s %s %s n=%d (%s)" % (r.scenario, r.dataset, r.set, r.n, r.gate_reason) for _, r in gates.iterrows())) if len(gates) else ""))
    return "\n".join(L) + "\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    items = sweeps()
    with mp.Pool() as pool:
        sw = pd.DataFrame([r for rows in pool.map(analyse, items) for r in rows])
    sh = shifts(sw); ck = checks(sh); rg = ranges(sh, sw)
    sw.to_csv(os.path.join(OUT, "sensitivity_sweeps.csv"), index=False)
    sh.to_csv(os.path.join(OUT, "sensitivity_shifts.csv"), index=False)
    rg.to_csv(os.path.join(OUT, "sensitivity_range.csv"), index=False)
    ck.to_csv(os.path.join(OUT, "sensitivity_checks.csv"), index=False)
    open(os.path.join(OUT, "sensitivity.md"), "w").write(report(sw, sh, rg, ck))
    print(ck.to_string(index=False))


if __name__ == "__main__":
    main()
