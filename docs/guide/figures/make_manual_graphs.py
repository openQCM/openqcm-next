"""
Graphs of the software manual (docs/guide/manual.html): path, shifts, gallery, average (.svg).

path and shifts are drawn from sweeps MEASURED on 2026-09-11, a 5 MHz crystal in air, water and isopropanol at 25 degC, through the
processing of the program (core/resonance.py). The dump folder is the one of docs/figures/make_readme_figures.py: Calibration_5MHz.txt
and air_0 ... ipa_2 with 1.txt ... 9.txt. The data are in the branch impedance-analysis, research/air-ipa-water-1920-2026-09-11/.
gallery is drawn from the electrical model of the crystal and average from the average of the program: their captions say so.
The script prints the numbers quoted in the text.
Two colours, those of the interface, and greys.

    cd software
    python ../docs/guide/figures/make_manual_graphs.py <dump folder>
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "software")))

from openQCM.core import resonance                        # noqa: E402
from openQCM.core.averaging import robust_mean            # noqa: E402
from openQCM.core.constants import Constants as C         # noqa: E402

BLUE, BROWN, INK, GREY, PALE = "#008EC0", "#DD8E6B", "#222222", "#8A8A8A", "#D9D9D9"
N = (1, 3, 5, 7, 9)
LIQUIDS = {"wat": (997.05, 0.890e-3), "ipa": (781., 2.04e-3)}    # density (kg/m3), viscosity (Pa s) at 25 degC
RHO_Q, MU_Q = 2648., 2.947e10                                    # AT-cut quartz

plt.rcParams.update({
    "font.family": "Arial", "font.size": 8, "svg.fonttype": "path", "mathtext.fontset": "custom", "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic", "axes.edgecolor": GREY, "axes.labelcolor": INK, "text.color": INK, "xtick.color": "#555555",
    "ytick.color": "#555555", "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7, "axes.spines.top": False,
    "axes.spines.right": False, "lines.linewidth": 1.6, "axes.titlesize": 9, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def measure(f, amplitude):
    """(fine axis, fitted curve, band) of a baseline-corrected sweep, as the acquisition computes them."""
    return resonance.analyze_sweep(f, amplitude, C.SG_WINDOW_SIZE, C.SG_order, C.SPLINE_FACTOR, int(f[-1] - f[0]) + 1, C.THRESHOLD_DB)


def save(fig, name):
    fig.savefig(os.path.join(HERE, name), facecolor="white")
    plt.close(fig)
    print("wrote", name)


def path(folder, baseline):
    """One sweep, from the amplitude received to frequency and band: 5th overtone in water."""
    f, raw, _ = np.loadtxt(os.path.join(folder, "wat_1", "5.txt"), unpack=True)
    base = np.polyval(baseline, f)
    fine, fit, band = measure(f, raw - base)
    x, xf = (f - band.peak_frequency) / 1e3, (fine - band.peak_frequency) / 1e3
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.9, 2.5))
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.17, top=0.88, wspace=0.2)
    a.plot(x, raw, color=BLUE)
    a.plot(x, base, color=BROWN)
    a.text(-7.5, raw[4000] + 0.6, "amplitude", ha="center")
    a.text(-7.5, base[-1] - 0.25, "baseline", ha="center", va="top")
    a.set(title="(a)  Amplitude received and baseline", xlabel="frequency − f (kHz)", ylabel="amplitude (dB)")
    near = np.abs(xf) < 2.6
    b.plot(x[np.abs(x) < 2.6], (raw - base)[np.abs(x) < 2.6], color=PALE, lw=5)
    b.plot(xf[near], fit[near], color=BLUE)
    left, right = (band.leading_frequency - band.peak_frequency) / 1e3, (band.trailing_frequency - band.peak_frequency) / 1e3
    level = band.peak_value - C.THRESHOLD_DB
    b.axvline(0, color=BROWN, lw=1.2)
    b.annotate("", (left, level), (right, level), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9, shrinkA=0, shrinkB=0))
    b.text((left + right) / 2 - 0.05, level - 0.1, "W", ha="right", va="top", fontweight="bold")
    b.text(0.08, fit[near].min(), "f", fontweight="bold")
    b.text(1.8, level + C.THRESHOLD_DB / 2, "%g dB" % C.THRESHOLD_DB, va="center")
    b.plot([0, 1.7], [band.peak_value] * 2, color=GREY, lw=0.6)
    b.plot([right, 1.7], [level] * 2, color=GREY, lw=0.6)
    b.set(title="(b)  Corrected amplitude", xlabel="frequency − f (kHz)", ylabel="amplitude (dB)",
          ylim=(None, band.peak_value + 0.35))
    save(fig, "path.svg")
    print("path: f_res %.0f Hz, W %.1f Hz" % (band.peak_frequency, band.bandwidth))


def shifts(folder, baseline):
    """Shifts of frequency and band of the five overtones, mean of three sweeps, with the theory of a Newtonian liquid."""
    value = {}
    for medium in ("air", "wat", "ipa"):
        for n in N:
            bands = []
            for k in range(3):
                f, raw, _ = np.loadtxt(os.path.join(folder, "%s_%d" % (medium, k), "%d.txt" % n), unpack=True)
                bands.append(measure(f, raw - np.polyval(baseline, f))[2])
            value[medium, n] = np.mean([(b.peak_frequency, b.bandwidth) for b in bands], axis=0)
    f0 = value["air", 1][0]
    fig, axes = plt.subplots(1, 2, figsize=(6.9, 2.5), sharey=True)
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.17, top=0.88, wspace=0.08)
    for ax, medium, name in zip(axes, ("wat", "ipa"), ("(a)  Water", "(b)  Isopropanol")):
        rho, eta = LIQUIDS[medium]
        theory = f0 ** 1.5 * np.sqrt(rho * eta / (np.pi * RHO_Q * MU_Q))
        shift = np.array([value[medium, n] - value["air", n] for n in N])
        fine = np.linspace(0.6, 9.6, 80)
        ax.plot(fine, theory * np.sqrt(fine) / 1e3, color=GREY, lw=1.1, zorder=1)
        ax.plot(np.array(N) - 0.13, -shift[:, 0] / 1e3, "o", color=BLUE, ms=6.5, mec="white", mew=1)
        ax.plot(np.array(N) + 0.13, shift[:, 1] / 1e3, "s", color=BROWN, ms=6, mec="white", mew=1)
        ax.set(title=name, xlabel="overtone order n", xticks=N, ylim=(0, 7), xlim=(0.4, 9.8))
        print(medium, "df", np.round(shift[:, 0]), "dW", np.round(shift[:, 1]), "measured / theory",
              np.round(-shift[:, 0] / (theory * np.sqrt(N)), 2))
    axes[0].set_ylabel("shift from air (kHz)")
    axes[0].plot([], [], "o", color=BLUE, label="−Δf, measured")
    axes[0].plot([], [], "s", color=BROWN, label="ΔW, measured")
    axes[0].plot([], [], color=GREY, lw=1.1, label="−Δf, theory")
    axes[0].legend(frameon=False, loc="upper left")
    save(fig, "shifts.svg")


def gallery():
    """Four amplitude curves drawn from the electrical model, 5th overtone, measured with the code of the program."""
    f0, L1, C0, R = 24.96e6, 0.035, 14e-12, 52.3
    offset = np.arange(-12000., 6001.)

    def curve(*branches):
        w = 2 * np.pi * (f0 + offset)
        y = 1j * w * C0
        for shift, gamma, weight in branches:
            y = y + weight / (4 * np.pi * L1 * (gamma + 1j * (offset - shift)))
        off = R / (R + 1 / (1j * w * C0))                 # without the crystal: what the baseline removes
        return 20 * np.log10(np.abs(R / (R + 1 / y)) / np.abs(off))

    cases = (("(a)  Air", ((0, 50, 1),)), ("(b)  Liquid", ((1450, 1650, 1),)),
             ("(c)  Two resonances", ((900, 700, 1), (-2300, 600, 0.6))), ("(d)  Truncated band", ((2500, 14000, 1),)))
    fig, axes = plt.subplots(1, 4, figsize=(6.9, 1.75))
    fig.subplots_adjust(left=0.07, right=0.995, top=0.86, bottom=0.23, wspace=0.32)
    for k, (ax, (name, branches)) in enumerate(zip(axes, cases)):
        fine, fit, band = measure(f0 + offset, curve(*branches))
        ax.axvspan((max(band.leading_frequency, fine[0]) - f0) / 1e3, (min(band.trailing_frequency, fine[-1]) - f0) / 1e3,
                   color=PALE, lw=0)
        ax.plot((fine - f0) / 1e3, fit, color=BLUE if k < 2 else BROWN)
        ax.set_title(name)
        ax.set_xlabel("frequency (kHz)")
        print("gallery", name, "W %.0f truncated %d%d height %.2f" % (band.bandwidth, band.err_left, band.err_right, np.ptp(fit)))
    axes[0].set_ylabel("amplitude (dB)")
    save(fig, "gallery.svg")


def displacement():
    """Print the distance of the amplitude maximum from the series resonance, in the electrical model with the damping of water."""
    offset = np.arange(-12000., 6001.)
    for n, gamma in ((1, 740.), (9, 2250.)):
        f_s = n * 5e6
        f = f_s + offset
        motional = 4 * np.pi * 0.035 * (gamma + 1j * (f - f_s ** 2 / f) / 2)
        for c0 in (14e-12, 0.):
            total = 52.3 + 1 / (1 / motional + 2j * np.pi * f * c0)
            print("n = %d, C0 = %2.0f pF: maximum at %+.0f Hz from the series resonance" % (n, c0 * 1e12, offset[np.argmin(np.abs(total))]))


def average():
    """The published value after a sudden change, computed with the average of the program."""
    size = C.environment
    values = [robust_mean([0.] * (size - k) + [1.] * k, C.trim_mean_proportiontocut) for k in range(size + 1)]
    fig, ax = plt.subplots(figsize=(4.7, 1.75))
    fig.subplots_adjust(left=0.115, right=0.985, bottom=0.24, top=0.95)
    ax.step([-2, 0.5, 0.5, 10], [0, 0, 100, 100], color=PALE, lw=3)
    ax.plot(np.arange(-2, size + 3), np.array([0, 0] + values + [1, 1]) * 100, "o-", color=BLUE, ms=5, mec="white", mew=0.8)
    ax.set(xlabel="sweeps after the change", ylabel="% of the change", xticks=range(-2, 11, 2), yticks=(0, 50, 100))
    save(fig, "average.svg")
    print("average:", np.round(values, 3))


if __name__ == "__main__":
    dumps = sys.argv[1]
    f_wide, wide, _ = np.loadtxt(os.path.join(dumps, "Calibration_5MHz.txt"), unpack=True)
    survey = np.polyfit(f_wide, wide, C.BASELINE_POLY_ORDER)
    path(dumps, survey)
    shifts(dumps, survey)
    gallery()
    displacement()
    average()
