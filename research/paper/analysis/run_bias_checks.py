# -*- coding: utf-8 -*-
"""
run_bias_checks.py — the closed-form biases of the half-height estimator, separated from the estimator's own baseline
(review R7), and the differential bias that explains Δf_A − Δf_P on the data.

    python run_bias_checks.py

1. Analytic test. Noise-free rotated Lorentzians (G_off = 0.1 mS, A = 1 mS, window −12…+6 kHz about f_res) on grids
   of 1, 0.5 and 0.1 Hz. Half-height crossings at G_off + (G_peak − G_off)/2 with the TRUE G_off, linear
   interpolation: Γ_hh/Γ must tend to √(1 + 2 tan²(φ/2)) and the midpoint to 2Γ tan(φ/2). Cases with a single
   crossing inside the window are flagged, not averaged.
2. Operational estimator. The same curves through qcmchain.argmax_halfheight, whose baseline is the mean of the first
   100 samples. Its error against the closed form is reported with the baseline it estimated: on a wide resonance the
   dispersive tail (A/Δ)·sin φ lifts the first samples above G_off, which is what moves Γ_hh, not a lost crossing.
3. Data. Per dataset, liquid and overtone (v0.4 per-sweep tables, as-is): Δf_A − Δf_P against the difference of the
   mean Γ·tan(φ/2) between liquid and air (each product formed sweep by sweep), and Δf_P − Δf_KG (water, isopropanol),
   which the bias law does not explain.
Outputs: results/v2/review/bias_checks.csv (1–2), bias_differential.csv (3), bias_checks.md.
"""
import os

import numpy as np
import pandas as pd

import qcmchain as q

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
OUT = os.path.join(R, "v2", "review")
G_OFF, AMP = 1e-4, 1e-3


def halfheight_known(f, G, g_off):
    """Γ_hh and midpoint with the half level referred to the known G_off; (nan, nan, k) with k crossings if not two."""
    g = G - g_off
    i = int(np.argmax(g)); half = g[i] / 2.0
    left = np.where(g[:i] < half)[0]; right = np.where(g[i:] < half)[0]
    if not len(left) or not len(right):
        return np.nan, np.nan, int(bool(len(left))) + int(bool(len(right)))
    k = left[-1]; fl = f[k] + (half - g[k]) * (f[k + 1] - f[k]) / (g[k + 1] - g[k])
    k = i + right[0]; fr = f[k - 1] + (half - g[k - 1]) * (f[k] - f[k - 1]) / (g[k] - g[k - 1])
    return (fr - fl) / 2.0, (fr + fl) / 2.0, 2


def closed_forms():
    rows = []
    fres = 10e6
    for phi in (0, -5, -8, -15, -20, -25, -28, -40):
        for gamma in (65.0, 1600.0):
            hh_th, mid_th = float(q.halfheight_width_factor(phi)), float(q.midpoint_bias(gamma, phi))
            for step in (1.0, 0.5, 0.1):
                f = np.arange(fres - 12000, fres + 6000 + step / 2, step)
                G = q.rotated_lorentzian(f, fres, gamma, phi, AMP, G_OFF)
                ghh, fmid, ncross = halfheight_known(f, G, G_OFF)
                row = dict(phi=phi, gamma=gamma, step_Hz=step, hh_th=hh_th, mid_th=mid_th,
                           hh_known=ghh / gamma, mid_known=fmid - fres, crossings_known=ncross,
                           err_hh_known=ghh / gamma - hh_th, err_mid_known_Hz=fmid - fres - mid_th)
                if step == 1.0:
                    e = q.argmax_halfheight(f, G, n_base=q.BASELINE_SAMPLES)
                    row.update(baseline_est_mS=1e3 * e["baseline"], baseline_true_mS=1e3 * G_OFF,
                               hh_operational=e["gamma_hh"] / gamma, mid_operational=e["f_mid"] - fres,
                               one_sided=e["one_sided"], err_hh_operational=e["gamma_hh"] / gamma - hh_th,
                               err_mid_operational_Hz=e["f_mid"] - fres - mid_th)
                rows.append(row)
    return pd.DataFrame(rows)


def differential():
    sw = pd.concat([pd.read_csv(os.path.join(R, "sweeps_asis.csv")).assign(dataset="DS-2"),
                    pd.read_csv(os.path.join(R, "glucose_sweeps_asis.csv")).assign(dataset="DS-3")], ignore_index=True)
    p = sw[sw.estimator == "psl"]
    g = p.groupby(["dataset", "phase", "n"]).agg(bias_meas=("bias_meas", "mean"), bias_pred=("bias_pred", "mean"),
                                                 bias_meas_sd=("bias_meas", "std")).reset_index().set_index(["dataset", "phase", "n"])
    sh = pd.read_csv(os.path.join(R, "v2", "asis", "shifts.csv"))
    shp = sh[sh.estimator == "psl"].set_index(["dataset", "liquid", "n"])
    sha = sh[sh.estimator == "argmax_hh"].set_index(["dataset", "liquid", "n"])
    rows = []
    for (ds, liq, n), r in shp.iterrows():
        meas = g.loc[(ds, liq, n), "bias_meas"] - g.loc[(ds, "air", n), "bias_meas"]
        pred = g.loc[(ds, liq, n), "bias_pred"] - g.loc[(ds, "air", n), "bias_pred"]
        rows.append(dict(dataset=ds, liquid=liq, n=n, dfA_minus_dfP=sha.loc[(ds, liq, n), "df"] - r.df,
                         d_bias_meas=meas, d_bias_pred=pred, residual_Hz=meas - pred, residual_over_dG=(meas - pred) / r.dG,
                         dfP_minus_dfKG=r.df - r.df_KG if np.isfinite(r.df_KG) else np.nan))
    return pd.DataFrame(rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    cf = closed_forms(); df = differential()
    cf.to_csv(os.path.join(OUT, "bias_checks.csv"), index=False)
    df.to_csv(os.path.join(OUT, "bias_differential.csv"), index=False)
    L = ["# Bias law: analytic test, operational estimator, data (review R7)\n",
         "Generated by `run_bias_checks.py`. Rotated Lorentzian, A = 1 mS, G_off = 0.1 mS, window −12…+6 kHz.\n",
         "## Known baseline: convergence with the grid\n",
         "| φ [°] | Γ [Hz] | grid [Hz] | Γ_hh/Γ − theory | midpoint − theory [Hz] | crossings |\n|---|---|---|---|---|---|"]
    for _, r in cf.iterrows():
        L.append("| %d | %.0f | %.1f | %+.2e | %+.3f | %d |" % (r.phi, r.gamma, r.step_Hz, r.err_hh_known, r.err_mid_known_Hz, r.crossings_known))
    L.append("\n## Operational estimator (baseline = mean of the first 100 samples), 1 Hz grid\n")
    L.append("| φ [°] | Γ [Hz] | baseline est. [mS] (true 0.100) | Γ_hh/Γ op. / theory | midpoint op. / theory [Hz] | one-sided |\n|---|---|---|---|---|---|")
    for _, r in cf[cf.step_Hz == 1.0].iterrows():
        L.append("| %d | %.0f | %.4f | %.5f / %.5f | %.2f / %.2f | %s |" % (r.phi, r.gamma, r.baseline_est_mS, r.hh_operational, r.hh_th,
                                                                    r.mid_operational, r.mid_th, r.one_sided))
    L.append("\n## Data: Δf_A − Δf_P against the change of Γ·tan(φ/2) between liquid and air (P fits, as-is)\n")
    L.append("| dataset | liquid | n | Δf_A − Δf_P [Hz] | Δ(f_Gmax − f_res) measured [Hz] | Δ(Γ tan(φ/2)) predicted [Hz] | residual [Hz] | residual / ΔΓ | Δf_P − Δf_KG [Hz] |\n|---|---|---|---|---|---|---|---|---|")
    for _, r in df.iterrows():
        L.append("| %s | %s | %d | %+.1f | %+.1f | %+.1f | %+.1f | %+.4f | %s |" % (r.dataset, r.liquid, r.n, r.dfA_minus_dfP, r.d_bias_meas, r.d_bias_pred,
                                                                          r.residual_Hz, r.residual_over_dG,
                                                                          "%+.1f" % r.dfP_minus_dfKG if np.isfinite(r.dfP_minus_dfKG) else "n/a"))
    open(os.path.join(OUT, "bias_checks.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
