# -*- coding: utf-8 -*-
"""
run_frequency_grid.py — the frequency steps the DDS really makes, and what they do to the estimates.

    python run_frequency_grid.py

The host asks for 1 Hz steps, but the firmware of both instruments (0.1.5 and 0.1.5a–d, SetFreq()) computes the 32-bit
tuning word of the AD9851, FTW = f·2^32/125 MHz, in a single-precision float: 24 significant bits, so the word moves in
steps of 16 to 128 and the synthesised frequency in steps of 0.47 to 3.73 Hz, growing with the overtone. The files store
the requested frequency. Every one of the 120 sweeps goes through the chain twice: as stored, and with each raw sample
moved from the synthesised to the requested frequency along the local slope of the smoothed signal, before the smoothing.
A (maximum of G, half-height width) and P (phase-shifted Lorentzian) are compared per sweep and on the liquid − air shifts
of the plateau means. The correction assumes a reading that follows every step completely, so it is an upper bound (see
the gain below). Two wrong ways, for the record: relabelling the axis after the smoothing (the smoothed samples already
sit at the requested frequency), and interpolating on a new grid (it reshuffles the noise).
The rounding is also looked for in the raw data. It repeats every `step` Hz on the absolute frequency axis, so it leaves on
the raw voltages a ripple slope × (synthesised − requested) at the spatial frequency 1/step: ripple() demodulates the
residuals of V_MAG and V_PHS there, coherently over the sweeps, and compares the line with the neighbouring frequencies
and with the step a 180 MHz clock would give.
Outputs: results/v2/review/frequency_grid.csv (per sweep), frequency_grid_shifts.csv, frequency_grid_ripple.csv,
frequency_grid.md.
"""
import os

import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

import qcmchain as q
from run_detector_levels import sweeps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "v2", "review")
F_CLOCK = 125e6          # REFCLK of the firmware; the ×6 multiplier is off
LSB = F_CLOCK / 2 ** 32  # 0.0291 Hz, the step of the DDS itself


def synthesised(f):
    """The frequency produced for a requested integer frequency: double product, float storage, truncation to integer."""
    ftw = np.float32(np.rint(np.asarray(f, float)) * 2.0 ** 32 / F_CLOCK).astype(np.int64)
    return ftw * LSB


def step(f, clock=F_CLOCK):
    """Spacing [Hz] of the synthesised frequencies around f."""
    return float(np.spacing(np.float32(f * 2.0 ** 32 / clock))) * clock / 2 ** 32


def to_requested(f, v):
    """The samples v, taken at synthesised(f), moved to the requested f along the local slope."""
    v = np.asarray(v, float)
    return v - np.gradient(savgol_filter(v, q.SG_WINDOW, q.SG_ORDER), f) * (synthesised(f) - f)


def estimates(f, vm, vp):
    c = q.chain(f, vm, vp)
    a = q.argmax_halfheight(c["f"], c["G"])
    f0 = c["f"][a["i_max"]]
    p = q.fit_psl(c["f"], c["G"], f0, a["gamma_hh"], mask=q.fit_window(c["f"], f0, a["gamma_hh"]))
    return dict(A_f=f0, A_G=a["gamma_hh"], P_f=p["fres"], P_G=p["gamma"], P_phi=p["phi_deg"]), c["fold"]


def ripple(group):
    """The line at 1/step in the raw residuals of a list of sweeps (f, V_MAG, V_PHS) of one overtone.
    gain and lag: measured line over the one expected from slope × (synthesised − requested); snr: line over the
    incoherent sum; local_max: largest snr within ±0.01 per Hz; snr_180: snr at the step of a 180 MHz clock."""
    parts = []
    for f, vm, vp in group:
        f = np.rint(np.asarray(f, float))
        for v in (np.asarray(vm, float), np.asarray(vp, float)):
            r = (v - savgol_filter(v, 51, 3))[60:-60]
            d = savgol_filter(v, 101, 3, deriv=1)[60:-60]
            s = 1.4826 * np.median(np.abs(r))
            parts.append((f[60:-60], np.clip(r / s, -5, 5) * d / s, (d / s) ** 2 * (synthesised(f) - f)[60:-60]))
    norm = np.sqrt(sum(np.sum(x * x) for _, x, _ in parts))

    def line(nu, k=1):
        return sum(np.sum(p[k] * np.exp(-2j * np.pi * ((p[0] * nu) % 1.0))) for p in parts)
    nu, nu180 = 1 / step(parts[0][0][0]), 1 / step(parts[0][0][0], 180e6)
    m = 1 << 17                                            # zero-padded FFT, bins of 8e-6 per Hz, phase referred to f = 0
    k = np.arange(m // 2 + 1)
    spec = np.abs(sum(np.fft.rfft(x, m) * np.exp(-2j * np.pi * ((k * (int(f[0]) % m)) % m) / m) for f, x, _ in parts)) / norm
    alias = abs((nu + 0.5) % 1.0 - 0.5)                    # 1/step above 0.5 per Hz folds on the 1 Hz sampling
    near = spec[(np.abs(k / m - alias) > 2e-4) & (np.abs(k / m - alias) <= 1e-2)]
    h = line(nu) / line(nu, 2)
    return dict(step_Hz=1 / nu, snr=abs(line(nu)) / norm, local_max=float(near.max()), snr_180=abs(line(nu180)) / norm,
                gain=abs(h), lag_deg=-np.degrees(np.angle(h)), sweeps=len(group))


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, groups = [], {}
    for ds, s, ph, n, f, vm, vp in sweeps():
        if n >= 5:                                         # below, the step is under 1 Hz and the ripple cannot be sampled
            groups.setdefault((ds, "air" if ph == "air" else "liquid", n), []).append((f, vm, vp))
        f = np.asarray(f, float)
        fe = synthesised(f)
        e0, fold0 = estimates(f, vm, vp)
        e1, fold1 = estimates(f, to_requested(f, vm), to_requested(f, vp))
        rows.append(dict(dataset=ds, set=s, phase=ph, n=n, step_Hz=step(f[0]), max_err_Hz=float(np.max(np.abs(fe - f))),
                         mean_err_Hz=float(np.mean(fe - f)), distinct=int(len(np.unique(fe))), points=len(f), fold_changed=fold0 != fold1,
                         **e0, **{k.replace("_", "_d", 1): e1[k] - e0[k] for k in e0}))
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "frequency_grid.csv"), index=False)

    m = t.groupby(["dataset", "phase", "n"])[["A_f", "A_df", "A_G", "A_dG", "P_f", "P_df", "P_G", "P_dG"]].mean()
    sh = []
    for (ds, ph, n), r in m.iterrows():
        if ph == "air":
            continue
        air = m.loc[(ds, "air", n)]
        sh.append(dict(dataset=ds, liquid=ph, n=n, **{"%s_shift_%s" % (e, k): r["%s_%s" % (e, k)] - air["%s_%s" % (e, k)] for e in "AP" for k in "fG"},
                       **{"%s_change_%s" % (e, k): r["%s_d%s" % (e, k)] - air["%s_d%s" % (e, k)] for e in "AP" for k in "fG"}))
    sh = pd.DataFrame(sh)
    sh.to_csv(os.path.join(OUT, "frequency_grid_shifts.csv"), index=False)

    L = ["# Frequency steps of the DDS\n", "Generated by `run_frequency_grid.py`. The requested step is 1 Hz; the tuning word is computed in "
         "single precision (firmware 0.1.5 and 0.1.5a–d). Changes of the estimates when the raw samples are moved to the requested frequency "
         "(full correction, upper bound): maximum over the 24 sweeps of each overtone. Fold decisions changed: %d of %d.\n" % (t.fold_changed.sum(), len(t)),
         "| n | step [Hz] | max error on f [Hz] | mean error [Hz] | distinct frequencies per sweep | P: \\|δf\\| [Hz] | P: \\|δΓ\\| [Hz] | P: \\|δφ\\| [°] | A: \\|δf\\| [Hz] | A: \\|δΓ\\| [Hz] |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for n, g in t.groupby("n"):
        L.append("| %d | %.2f | %.2f | %.4f | %d–%d of %d | %.2f | %.2f | %.3f | %.0f | %.2f |" % (
            n, g.step_Hz.max(), g.max_err_Hz.max(), g.mean_err_Hz.abs().max(), g.distinct.min(), g.distinct.max(), g.points.iloc[0],
            g.P_df.abs().max(), g.P_dG.abs().max(), g.P_dphi.abs().max(), g.A_df.abs().max(), g.A_dG.abs().max()))
    s3 = sh[sh.n >= 3]
    L += ["", "On the liquid − air shifts of the plateau means (all n): P moves by at most %.2f Hz in Δf and %.2f Hz in ΔΓ; A by at most "
          "%.2f and %.2f Hz. On n = 3–9 the A change is at most %.3f %% of the shift, the P change %.3f %%." % (
              sh.P_change_f.abs().max(), sh.P_change_G.abs().max(), sh.A_change_f.abs().max(), sh.A_change_G.abs().max(),
              100 * (s3.A_change_f / s3.A_shift_f).abs().max(), 100 * (s3.P_change_f / s3.P_shift_f).abs().max())]
    rp = pd.DataFrame([dict(dataset=k[0], medium=k[1], n=k[2], **ripple(g)) for k, g in sorted(groups.items())])
    rp.to_csv(os.path.join(OUT, "frequency_grid_ripple.csv"), index=False)
    L += ["", "## The rounding in the raw data\n", "Line at 1/step in the residuals of V_MAG and V_PHS, against the largest value at the "
          "neighbouring frequencies (within ±0.01 per Hz) and at the step of a 180 MHz clock. Gain 1 and lag 0 would be a reading that "
          "follows every step completely.\n",
          "| dataset | medium | n | sweeps | step [Hz] | line | neighbours, max | 180 MHz | gain | lag [°] |", "|---|---|---|---|---|---|---|---|---|---|"]
    L += ["| %s | %s | %d | %d | %.3f | %.1f | %.1f | %.1f | %.2f | %.0f |" % (r.dataset, r.medium, r.n, r.sweeps, r.step_Hz, r.snr, r.local_max,
          r.snr_180, r.gain, r.lag_deg) for r in rp.itertuples()]
    with open(os.path.join(OUT, "frequency_grid.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
