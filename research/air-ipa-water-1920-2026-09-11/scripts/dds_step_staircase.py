"""The real frequency axis of a sweep acquired with firmware up to 0.1.5d, and what it does to f_res and Gamma.

    cd software && PYTHONPATH=. python ../research/air-ipa-water-1920-2026-09-11/scripts/dds_step_staircase.py

Up to 0.1.5d the firmware kept the AD9851 tuning word, f * 2^32 / 125 MHz, in a 32-bit float (24 significant
bits), so the DDS output sat on a grid of 0.47 to 3.73 Hz while the host labelled every point with the commanded
frequency, 1 Hz apart (HANDOFF section 3, "Firmware 0.1.5e"). real_axis() is that arithmetic: it gives the frequency
at which each stored sample was taken, on any dump of a 125 MHz board, and is what an offline correction needs.

Table 1: the grid and the steps, per overtone. Table 2: the 45 sweeps of the set through the instrument's chain
(MultiscanProcess: SG + spline, fold, exact inversion, both estimators) as stored and with every sample moved from
its real frequency to the commanded one along the local slope: largest change over the nine sweeps of each overtone.
An upper bound: the crystal's response time smooths part of the staircase, and here it is corrected in full. The
samples are not interpolated on a new grid on purpose: that reshuffles their noise, and the smoothing spline answers
with changes that have nothing to do with the axis (up to 43 Hz on the maximum of G at n = 9). The carry-over of
0.1.5c is left in both.
"""
import os, sys
import numpy as np
from scipy.interpolate import UnivariateSpline
HERE = os.path.dirname(os.path.abspath(__file__)); SW = os.path.normpath(os.path.join(HERE, "..", "..", "..", "software")); sys.path.insert(0, SW)
from openQCM.core.constants import Constants
from openQCM.core import lorentzian, resonance
from openQCM.processors.Multiscan import MultiscanProcess

REFCLK = 125e6                                     # Hz, DDS system clock of the board
N = (1, 3, 5, 7, 9); SETS = ["%s_%d" % (p, k) for p in ("air", "wat", "ipa") for k in (0, 1, 2)]

def real_axis(f_cmd):
    """Output frequency (Hz) of a DDS commanded at f_cmd (Hz) by firmware <= 0.1.5d."""
    word = (np.trunc(np.asarray(f_cmd, dtype=np.float64)) * 2.0 ** 32 / REFCLK).astype(np.float32)
    return word.astype(np.float64) * REFCLK / 2.0 ** 32

def to_commanded(f_cmd, y):
    """The samples y, taken at real_axis(f_cmd), moved to f_cmd along the local slope of the smoothed signal."""
    smooth = resonance.savitzky_golay(y, window_size=Constants.SG_WINDOW_SIZE, order=Constants.SG_order)
    return y - np.gradient(smooth, f_cmd) * (real_axis(f_cmd) - f_cmd)

def estimate(proc, f, v_mag, v_phs):
    """(argmax f, half-height Gamma, fit f, fit Gamma) of one sweep, as the instrument computes them."""
    x = np.arange(len(f))
    sm = lambda v: UnivariateSpline(x, resonance.savitzky_golay(v, window_size=Constants.SG_WINDOW_SIZE, order=Constants.SG_order), s=Constants.SPLINE_FACTOR_G)(x)
    vm = sm(v_mag); r = proc._phase_raw_V_phase(sm(v_phs))
    fold, _ = proc._phase_fold_decision(f, vm, r)
    G = proc._G_exact(*proc._RX_exact(vm, r - np.nanmin(r) if fold else r))
    _, f_arg, band = proc.parameters_finder_impedance_exact(f, G); gam = abs(band.bandwidth)
    pub, _ = lorentzian.publish(f, G, float(f_arg), float(gam), estimator="lorentzian")
    return np.array([f_arg, gam, pub.fres, pub.gamma]), bool(fold), pub.source

if __name__ == "__main__":
    Z = np.load(os.path.join(HERE, "..", "data", "sweep_dumps_2026-09-11.npz")); proc = MultiscanProcess(None)
    print("| n | grid [Hz] | steps between consecutive points [Hz] | distinct frequencies of 18 001 | max error [Hz] |\n|---|---|---|---|---|")
    for n in N:
        f = Z["air_0/g%d" % n][:, 0]; fr = real_axis(f); d, c = np.unique(np.round(np.diff(fr), 2), return_counts=True)
        grid = float(np.spacing(np.float32(f[0] * 2.0 ** 32 / REFCLK))) * REFCLK / 2.0 ** 32
        print("| %d | %.2f | %s | %d | %.2f |" % (n, grid, ", ".join("%.2f (%.0f %%)" % (a, 100.0 * b / c.sum()) for a, b in zip(d, c)), len(np.unique(fr)), abs(fr - f).max()))
    print("\n| n | max of G: f [Hz] | half-height Γ [Hz] | PS Lorentzian: f [Hz] | PS Lorentzian: Γ [Hz] | fold or source changed |\n|---|---|---|---|---|---|")
    for n in N:
        D = []; flips = 0
        for s in SETS:
            f, vm, vp = Z["%s/g%d" % (s, n)].T
            a, fa, sa = estimate(proc, f, vm, vp); b, fb, sb = estimate(proc, f, to_commanded(f, vm), to_commanded(f, vp))
            D.append(np.abs(b - a)); flips += (fa != fb) or (sa != sb)
        print("| %d | %.0f | %.2f | %.2f | %.2f | %d of 9 |" % ((n,) + tuple(np.max(D, axis=0)) + (flips,)))
