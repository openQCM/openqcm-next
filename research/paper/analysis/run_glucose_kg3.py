# -*- coding: utf-8 -*-
"""
run_glucose_kg3.py — KG-3 test of the glucose series against tabulated density and viscosity.

    python run_glucose_kg3.py [asis] [fwfix]          (default: both variants)

Reference: CRC Handbook of Chemistry and Physics, 84th ed. (2003–2004), "Concentrative properties of aqueous
solutions", p. 8-64, D-glucose at 20 °C (mass %, c in mol/L, ρ, η); water at 20 °C: ρ = 0.9982 g/cm³, η = 1.002 mPa s.
Solutions in % w/v (g/100 mL) are placed on the table through its c column (M = 180.16 g/mol). The 5 and 10 % w/v
solutions were commercial; 7.5 % w/v is their 1:1 volume mix (Marco, 2026-12-18).
Cross-check: Bredee & de Booys, Kolloid-Z. 91, 39 (1940), relative viscosity at 25 °C in g/100 mL, with the density
formula of NBS Sci. Paper 293 (1916); both as reproduced in the Corn Refiners Association Critical Data Tables, pp. 99, 160.

Under Kanazawa–Gordon (Eq. 4) the shift of a solution divided by the water shift at the same overtone is
√(ρη)/√(ρη)_water for both Δf and ΔΓ. Input: results/v2/<variant>/glucose_ratios_to_water.csv (estimator P,
written by run_v2.py).
Output: results/v2/<variant>/glucose_kg3_crc.csv and a printed summary.
"""
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
M_GLC = 180.16
# CRC 84th ed. p. 8-64, D-glucose, 20 °C: mass %, c [mol/L], rho [g/cm3], eta [mPa s]; first row: water at 20 °C
CRC = np.array([[0.0, 0.0, 0.9982, 1.002], [0.5, 0.028, 1.0001, 1.010], [1.0, 0.056, 1.0020, 1.021], [2.0, 0.112, 1.0058, 1.052],
                [3.0, 0.168, 1.0097, 1.083], [4.0, 0.225, 1.0136, 1.113], [5.0, 0.282, 1.0175, 1.145],
                [6.0, 0.340, 1.0214, 1.179], [7.0, 0.398, 1.0254, 1.214], [8.0, 0.457, 1.0294, 1.250],
                [9.0, 0.516, 1.0334, 1.289], [10.0, 0.576, 1.0375, 1.330], [12.0, 0.697, 1.0457, 1.416]])
RHO_W20, ETA_W20 = 0.9982, 1.002
LIQ = {"gluc05": 5.0, "gluc075": 7.5, "gluc10": 10.0}


def crc_reference(c_wv):
    """% w/v -> (mass %, rho/rho_w, eta/eta_w, sqrt(rho eta) relative to water), CRC at 20 °C."""
    cm = 10.0 * c_wv / M_GLC
    p, r, e = (np.interp(cm, CRC[:, 1], CRC[:, k]) for k in (0, 2, 3))
    return p, r / RHO_W20, e / ETA_W20, np.sqrt(r / RHO_W20 * e / ETA_W20)


def bredee_reference(c_wv):
    """Cross-check: viscosity at 25 °C (Bredee & de Booys 1940), density 20/4 (NBS 1916)."""
    cv = np.array([10.02, 20.07, 30.20]); er = np.array([1.307, 1.770, 2.49])
    a, b = np.linalg.lstsq(np.vstack([cv, cv ** 2]).T, np.log(er), rcond=None)[0]
    rho = lambda p: 0.99840 + 0.003788 * p + 1.412e-5 * p * p
    p = c_wv
    for _ in range(50):
        p = c_wv / rho(p)
    return np.sqrt(rho(p) / 0.99840 * np.exp(a * c_wv + b * c_wv ** 2))


def run(variant="asis"):
    d = os.path.join(HERE, "results", "v2", variant)
    rt = pd.read_csv(os.path.join(d, "glucose_ratios_to_water.csv"))
    rows = []
    for liq, c in LIQ.items():
        p, rr, er, x = crc_reference(c)
        for _, r in rt[rt.liquid == liq].iterrows():
            rows.append(dict(liquid=liq, conc_wv=c, mass_pct=p, rho_rel=rr, eta_rel=er, x_crc=x,
                             x_bredee25=bredee_reference(c), n=int(r.n), R_f=r.R_f, R_Gamma=r.R_Gamma,
                             dev_f=r.R_f / x - 1, dev_G=r.R_Gamma / x - 1,
                             incr_f=(r.R_f - 1) / (x - 1), incr_G=(r.R_Gamma - 1) / (x - 1)))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(d, "glucose_kg3_crc.csv"), index=False)
    for liq, g in out.groupby("liquid", sort=False):
        g3 = g[g.n >= 3]
        print(f"{g.conc_wv.iloc[0]:4} % w/v ({g.mass_pct.iloc[0]:.2f} %): x_CRC = {g.x_crc.iloc[0]:.4f} "
              f"(Bredee 25 °C {g.x_bredee25.iloc[0]:.4f}); n=3-9 mean R_f {g3.R_f.mean():.4f} "
              f"({100 * (g3.R_f.mean() / g.x_crc.iloc[0] - 1):+.1f} %), R_G {g3.R_Gamma.mean():.4f} "
              f"({100 * (g3.R_Gamma.mean() / g.x_crc.iloc[0] - 1):+.1f} %); per n dev_f "
              f"{100 * g3.dev_f.min():+.1f}…{100 * g3.dev_f.max():+.1f} %, dev_G "
              f"{100 * g3.dev_G.min():+.1f}…{100 * g3.dev_G.max():+.1f} %; increment captured f "
              f"{(g3.R_f.mean() - 1) / (g.x_crc.iloc[0] - 1):.2f}, G {(g3.R_Gamma.mean() - 1) / (g.x_crc.iloc[0] - 1):.2f}")
    return out


if __name__ == "__main__":
    for v in (sys.argv[1:] or ("asis", "fwfix")):
        print("==", v)
        run(v)
