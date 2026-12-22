# -*- coding: utf-8 -*-
"""
run_kg_uncertainty.py — uncertainty of the Kanazawa–Gordon comparisons at the scale actually measured (review R5).

    python run_kg_uncertainty.py

Inputs: the v0.4 per-sweep tables (results/sweeps_asis.csv, glucose_sweeps_asis.csv), estimators A and P, overtones
1–9. Every plateau has three sweeps; plateau means are taken as independent between plateaus (different sweeps),
while f and Γ of the same sweep come from the same fit and are correlated.

KG-3  R = (L − A₀)/(W − A₀), L, W, A₀ the plateau means of liquid, water and air (f or Γ). Gradient
      ∂R/∂L = 1/(W − A₀), ∂R/∂W = −R/(W − A₀), ∂R/∂A₀ = (R − 1)/(W − A₀): the air reference does not cancel.
      Standard uncertainty from the standard errors of the three means (sd/√3).
KG-1  r = (Γ_L − Γ_A)/(f_A − f_L), with and without the f–Γ covariance of each plateau (estimated from three sweeps:
      fragile, shown for its effect only).
Both: leave-one-replica-out — each of the nine sweeps (three plateaus × three) dropped in turn, range of the result.
KG-2  per dataset, liquid, estimator, n = 3–9: free slope of log10(−Δf_n/n) and log10(ΔΓ_n/n) on log10 n with its OLS
      standard error (2 degrees of freedom), the slope on the modulus (+0.5 expected), the residuals of the model with
      the slope fixed at −0.5, and the range of the slope when each n is left out.
Scenarios (not confidence intervals): liquid temperature (SI S2 coefficients: d ln√(ρη)/dT = −1.15 %/K water,
      −1.6 %/K isopropanol) on the isopropanol/water ratio and on one liquid alone (the reference bands and bars of
      Figs. 6-7), and a finite air load (air at 25 °C, ρ = 1.184 kg m⁻³,
      η = 18.5 µPa s) on ε and on the KG-3 ratios: shifts are measured from air, not from vacuum.
Outputs: results/v2/review/kg_uncertainty.csv (KG-1 and KG-3), kg2_robust.csv, kg_uncertainty.md.
"""
import os
import itertools
import math

import numpy as np
import pandas as pd

import qcmchain as q
from run_glucose_kg3 import crc_reference, LIQ as GLUC_LIQ

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
OUT = os.path.join(R, "v2", "review")
N = (1, 3, 5, 7, 9)
DLN_T = {"water": -0.0115, "ipa": -0.016}
AIR = dict(rho=1.184, eta=18.5e-6)


def load():
    a = pd.read_csv(os.path.join(R, "sweeps_asis.csv")).assign(dataset="DS-2")
    b = pd.read_csv(os.path.join(R, "glucose_sweeps_asis.csv")).assign(dataset="DS-3")
    return pd.concat([a, b], ignore_index=True)


def x_tab(liq):
    w = q.LIQUIDS["water"]
    if liq == "water":
        return 1.0
    if liq == "ipa":
        i = q.LIQUIDS["ipa"]
        return math.sqrt(i["rho"] * i["eta"] / (w["rho"] * w["eta"]))
    return float(crc_reference(GLUC_LIQ[liq])[3])


def ratio_and_u(L, W, A):
    """R and its standard uncertainty from three independent samples per plateau."""
    l, w, a = np.mean(L), np.mean(W), np.mean(A)
    r = (l - a) / (w - a)
    se = lambda x: np.std(x, ddof=1) / math.sqrt(len(x))
    g = np.array([1 / (w - a), -r / (w - a), (r - 1) / (w - a)])
    u = math.sqrt(float(np.sum((g * np.array([se(L), se(W), se(A)])) ** 2)))
    return r, u, abs(g[2] * se(A)) / u if u > 0 else np.nan


def kg1_and_u(Lq, Aq):
    """r = (Γ_L − Γ_A)/(f_A − f_L) from the (f, Γ) pairs of the liquid and air sweeps, with its standard uncertainty
    without and with the per-plateau f–Γ covariance (standard errors of the means)."""
    df = Aq[:, 0].mean() - Lq[:, 0].mean(); dG = Lq[:, 1].mean() - Aq[:, 1].mean()
    r = dG / df
    var = cov = 0.0
    for P, sign in ((Lq, 1.0), (Aq, -1.0)):
        gf, gG = sign * r / df, sign / df                        # ∂r/∂f_plateau, ∂r/∂Γ_plateau
        C = np.cov(P[:, 0], P[:, 1]) / len(P)
        var += gf * gf * C[0, 0] + gG * gG * C[1, 1]
        cov += 2 * gf * gG * C[0, 1]
    return r, math.sqrt(var), math.sqrt(max(var + cov, 0.0))


def loo(values_by_plateau, fun):
    """Results with each single sweep dropped in turn (one plateau at a time)."""
    out = []
    for k, v in values_by_plateau.items():
        for i in range(len(v)):
            d = dict(values_by_plateau); d[k] = np.delete(v, i, axis=0)
            out.append(fun(d))
    return np.array(out)


def kg_rows(sw):
    rows = []
    for (ds, est), t in sw[sw.estimator.isin(["argmax_hh", "psl"])].groupby(["dataset", "estimator"]):
        for liq in sorted(set(t.phase) - {"air"}):
            for n in N:
                sel = lambda ph, col: t[(t.phase == ph) & (t.n == n)][col].values
                fA, gA, fW, gW, fL, gL = sel("air", "fres"), sel("air", "gamma"), sel("water", "fres"), sel("water", "gamma"), sel(liq, "fres"), sel(liq, "gamma")
                row = dict(dataset=ds, estimator=est, liquid=liq, n=n, x_tab=x_tab(liq))
                Lq, Aq = np.column_stack([fL, gL]), np.column_stack([fA, gA])
                r1, u1, u1c = kg1_and_u(Lq, Aq)
                l1 = loo(dict(L=Lq, A=Aq), lambda d: kg1_and_u(d["L"], d["A"])[0])
                row.update(KG1=r1, u_KG1=u1, u_KG1_cov=u1c, KG1_loo_min=l1.min(), KG1_loo_max=l1.max())
                if liq != "water":
                    for ch, (L, W, A) in (("f", (fL, fW, fA)), ("G", (gL, gW, gA))):
                        r, u, share_air = ratio_and_u(L, W, A)
                        lo = loo(dict(L=L, W=W, A=A), lambda d: ratio_and_u(d["L"], d["W"], d["A"])[0])
                        row.update({"R_%s" % ch: r, "u_R_%s" % ch: u, "air_share_u_%s" % ch: share_air,
                                    "R_%s_loo_min" % ch: lo.min(), "R_%s_loo_max" % ch: lo.max(),
                                    "dev_%s" % ch: r / row["x_tab"] - 1, "u_dev_%s" % ch: u / row["x_tab"]})
                rows.append(row)
    return pd.DataFrame(rows)


def kg2_rows():
    sh = pd.read_csv(os.path.join(R, "v2", "asis", "shifts.csv"))
    rows = []
    for (ds, liq, est), s in sh[sh.estimator.isin(["argmax_hh", "psl"]) & (sh.n >= 3)].groupby(["dataset", "liquid", "estimator"]):
        s = s.sort_values("n"); x = np.log10(s.n.values.astype(float))
        for ch, y in (("f", -s.df.values / s.n.values), ("G", s.dG.values / s.n.values)):
            z = np.log10(y)
            A = np.column_stack([x, np.ones_like(x)])
            sol, res, *_ = np.linalg.lstsq(A, z, rcond=None)
            dof = len(z) - 2
            s2 = float(np.sum((A @ sol - z) ** 2)) / dof
            se = math.sqrt(s2 / float(np.sum((x - x.mean()) ** 2)))
            fixed = z - (-0.5 * x); c = fixed.mean()
            resid = z - (-0.5 * x + c)
            loo_b = [np.polyfit(np.delete(x, i), np.delete(z, i), 1)[0] for i in range(len(x))]
            rows.append(dict(dataset=ds, liquid=liq, estimator=est, channel=ch, slope_per_n=sol[0], se=se,
                             slope_modulus=sol[0] + 1.0, t_vs_half=(sol[0] + 0.5) / se,
                             resid_fixed_max_pct=100 * float(np.max(np.abs(10 ** resid - 1))),
                             loo_min=min(loo_b), loo_max=max(loo_b)))
    return pd.DataFrame(rows)


def scenarios():
    rows = []
    for dT_ipa, dT_w, label in ((1, 1, "common +1 K"), (2, 2, "common +2 K"), (-2, -2, "common −2 K"), (2, -2, "IPA +2 K, water −2 K"), (-2, 2, "IPA −2 K, water +2 K")):
        rows.append(dict(scenario="temperature", case=label, effect_pct=100 * (DLN_T["ipa"] * dT_ipa - DLN_T["water"] * dT_w)))
    # one liquid alone, 2 K warmer: the reference bands and bars of main-text Figs. 6-7. The glucose solutions take the
    # coefficient of water, because their ratio to water changes by about 0.1 %/K only (SI S9).
    for liq, name in (("water", "water"), ("water", "glucose"), ("ipa", "ipa")):
        rows.append(dict(scenario="one liquid", case="%s +2 K" % name, effect_pct=200 * DLN_T[liq]))
    sa = math.sqrt(AIR["rho"] * AIR["eta"])
    for liq in ("water", "ipa"):
        sl = math.sqrt(q.LIQUIDS[liq]["rho"] * q.LIQUIDS[liq]["eta"])
        rows.append(dict(scenario="air load", case="ε of %s (shift from air, not vacuum)" % liq, effect_pct=-100 * sa / sl))
    sw_ = math.sqrt(q.LIQUIDS["water"]["rho"] * q.LIQUIDS["water"]["eta"])
    for liq in ("ipa",) + tuple(GLUC_LIQ):
        x = x_tab(liq); sl = x * sw_
        rows.append(dict(scenario="air load", case="KG-3 ratio %s/water" % liq, effect_pct=100 * (((sl - sa) / (sw_ - sa)) / x - 1)))
    return pd.DataFrame(rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    sw = load()
    kg = kg_rows(sw); k2 = kg2_rows(); sc = scenarios()
    kg.to_csv(os.path.join(OUT, "kg_uncertainty.csv"), index=False)
    k2.to_csv(os.path.join(OUT, "kg2_robust.csv"), index=False)
    sc.to_csv(os.path.join(OUT, "kg_scenarios.csv"), index=False)
    L = ["# Kanazawa–Gordon comparisons with their uncertainty (review R5)\n",
         "Generated by `run_kg_uncertainty.py` from the v0.4 per-sweep tables (as-is). u = standard uncertainty from the "
         "standard errors of three-sweep means; loo = range when one sweep is dropped. Three sweeps per plateau: the "
         "uncertainties are indicative, not confidence intervals.\n",
         "## KG-1, P\n", "| dataset | liquid | n | r | u (no cov) | u (with f–Γ cov) | leave-one-out range |\n|---|---|---|---|---|---|---|"]
    p = kg[kg.estimator == "psl"]
    for _, r in p.iterrows():
        L.append("| %s | %s | %d | %.4f | %.4f | %.4f | %.4f…%.4f |" % (r.dataset, r.liquid, r.n, r.KG1, r.u_KG1, r.u_KG1_cov, r.KG1_loo_min, r.KG1_loo_max))
    L.append("\n## KG-3, P: ratio to water against the tabulated √(ρη) ratio\n")
    L.append("| dataset | liquid | n | x_tab | R_f ± u | dev f [%] | share of u from air | loo R_f | R_Γ ± u | dev Γ [%] | loo R_Γ |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in p[p.liquid != "water"].iterrows():
        L.append("| %s | %s | %d | %.4f | %.4f ± %.4f | %+.2f ± %.2f | %.2f | %.4f…%.4f | %.4f ± %.4f | %+.2f ± %.2f | %.4f…%.4f |" % (
            r.dataset, r.liquid, r.n, r.x_tab, r.R_f, r.u_R_f, 100 * r.dev_f, 100 * r.u_dev_f, r.air_share_u_f, r.R_f_loo_min, r.R_f_loo_max,
            r.R_G, r.u_R_G, 100 * r.dev_G, 100 * r.u_dev_G, r.R_G_loo_min, r.R_G_loo_max))
    L.append("\n## KG-2, n = 3–9: slope of log10(shift/n) on log10 n (expected −0.5; +0.5 on the shift itself)\n")
    L.append("| dataset | liquid | estimator | channel | slope ± SE | slope on the shift | (b + 0.5)/SE | max residual of the −0.5 model [%] | leave-one-n-out |\n|---|---|---|---|---|---|---|---|---|")
    for _, r in k2.iterrows():
        L.append("| %s | %s | %s | %s | %.3f ± %.3f | %+.3f | %+.1f | %.2f | %.3f…%.3f |" % (
            r.dataset, r.liquid, r.estimator, r.channel, r.slope_per_n, r.se, r.slope_modulus, r.t_vs_half, r.resid_fixed_max_pct, r.loo_min, r.loo_max))
    L.append("\n## Scenarios (not uncertainties)\n")
    L.append("| scenario | case | effect [%] |\n|---|---|---|")
    for _, r in sc.iterrows():
        L.append("| %s | %s | %+.2f |" % (r.scenario, r.case, r.effect_pct))
    open(os.path.join(OUT, "kg_uncertainty.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
