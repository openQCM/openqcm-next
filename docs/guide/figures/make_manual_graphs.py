"""
Graphs of the software manual (docs/guide/manual.html): path, shifts, methods, gallery, average (.svg).

Most of them are drawn from sweeps MEASURED on board 1920 on 2026-09-11, a 5 MHz crystal in air, water and isopropanol at 25 degC
(research/air-ipa-water-1920-2026-09-11/), through the chain and the fit of the program. The others are drawn from the electrical
model or from a formula, and their caption says so. Two colours, those of the interface, and greys.

    cd software
    PYTHONPATH=. python ../docs/guide/figures/make_manual_graphs.py
"""

import importlib.util
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(ROOT, "research", "air-ipa-water-1920-2026-09-11")
OUT = HERE
BLUE, BROWN, INK, GREY, PALE = "#008EC0", "#DD8E6B", "#222222", "#8A8A8A", "#D9D9D9"
N = (1, 3, 5, 7, 9)

spec = importlib.util.spec_from_file_location("psl_lib", os.path.join(DATA, "scripts", "psl_lib.py"))
psl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(psl)

plt.rcParams.update({
    "font.family": "Arial", "font.size": 8, "svg.fonttype": "path", "mathtext.fontset": "custom", "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic", "axes.edgecolor": GREY, "axes.labelcolor": INK, "text.color": INK, "xtick.color": "#555555",
    "ytick.color": "#555555", "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7, "axes.spines.top": False,
    "axes.spines.right": False, "lines.linewidth": 1.6, "axes.titlesize": 9, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def sweeps():
    """{(medium, n): chain and fit} of the middle one of the three sweeps of every medium."""
    dumps = np.load(os.path.join(DATA, "data", "sweep_dumps_2026-09-11.npz"))
    out = {}
    for medium, key in (("air", "air_1"), ("water", "wat_1"), ("ipa", "ipa_1")):
        for n in N:
            raw = dumps["%s/g%d" % (key, n)]
            chain = psl.chain(raw)
            chain.update(fit=psl.psl_G(chain["fr"], chain["G"]), raw=raw)
            out[medium, n] = chain
    return out


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), facecolor="white")
    plt.close(fig)
    print("wrote", name)


def path(data):
    """One sweep, from the two voltages to frequency and half bandwidth: 5th overtone in water."""
    s = data["water", 5]
    fit = s["fit"]
    x = (s["fr"] - fit["fres"]) / 1e3
    G, B = s["G"] * 1e3, s["B"] * 1e3
    fig = plt.figure(figsize=(6.9, 2.5))
    grid = fig.add_gridspec(2, 3, left=0.085, right=0.99, bottom=0.17, top=0.88, wspace=0.42, hspace=0.18)
    volts = fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[1, 0])
    volts[0].plot(x, (s["Vm"] - 0.9) / 0.03, color=BLUE)
    volts[1].plot(x, (1.8 - s["Vp"]) / 0.01, color=BROWN)
    volts[0].set(title="(a)  Detector readings", ylabel="|H| (dB)", xticklabels=[])
    volts[1].set(xlabel="f − f$_{res}$ (kHz)", ylabel="|θ| (°)")
    fig.align_ylabels(volts)
    ax = [None, fig.add_subplot(grid[:, 1]), fig.add_subplot(grid[:, 2])]
    a = ax[1]
    a.plot(x, G, color=BLUE)
    a.plot(x, B, color=BROWN)
    a.text(1.1, 0.72, "G", fontweight="bold")
    a.text(3.6, 0.47, "B", fontweight="bold")
    a.set(title="(b)  Admittance", xlabel="f − f$_{res}$ (kHz)", ylabel="G, B (mS)")
    a = ax[2]
    g = fit["gamma"] / 1e3
    p = fit["p"]
    keep = np.abs(x) < 3.2 * g
    a.plot(x[keep], G[keep], color=PALE, lw=5, solid_capstyle="round")
    model = psl.model(p, s["fr"][keep], fit["f_arg"])[0]
    a.plot(x[keep], model, color=BLUE)
    a.axvline(0, color=BROWN, lw=1.2)
    level = np.interp([-g, g], x, G)
    y = level.mean()
    a.annotate("", (-g, y), (0, y), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9, shrinkA=0, shrinkB=0))
    a.text(-g / 2, y + 0.02, "Γ", ha="center", va="bottom", fontweight="bold")
    a.text(0.15, model.min(), "f$_{res}$", color=INK)
    a.set(title="(c)  Fit of G", xlabel="f − f$_{res}$ (kHz)", ylabel="G (mS)")
    save(fig, "path.svg")
    print("path: f_res %.1f gamma %.1f D %.2f phi %.1f argmax-fres %.0f" % (
        fit["fres"], fit["gamma"], 2e6 * fit["gamma"] / fit["fres"], fit["phi_deg"], fit["f_arg"] - fit["fres"]))


def shifts(data):
    """Frequency and half bandwidth shifts of the five overtones, measured, with the theory of a Newtonian liquid."""
    fig, axes = plt.subplots(1, 2, figsize=(6.9, 2.5), sharey=True)
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.17, top=0.88, wspace=0.08)
    f0 = data["air", 1]["fit"]["fres"]
    for ax, medium, name in zip(axes, ("water", "ipa"), ("(a)  Water", "(b)  Isopropanol")):
        n = np.linspace(0.6, 9.6, 80)
        ax.plot(n, [-psl.kg_shift(f0, k, medium) / 1e3 for k in n], color=GREY, lw=1.1, zorder=1)
        df = np.array([data[medium, k]["fit"]["fres"] - data["air", k]["fit"]["fres"] for k in N])
        dg = np.array([data[medium, k]["fit"]["gamma"] - data["air", k]["fit"]["gamma"] for k in N])
        ax.plot(np.array(N) - 0.13, -df / 1e3, "o", color=BLUE, ms=6.5, mec="white", mew=1)
        ax.plot(np.array(N) + 0.13, dg / 1e3, "s", color=BROWN, ms=6, mec="white", mew=1)
        ax.set(title=name, xlabel="overtone order n", xticks=N, ylim=(0, 3.4), xlim=(0.4, 9.8))
        print(medium, "df", np.round(df), "dgamma", np.round(dg), "KG", [round(psl.kg_shift(f0, k, medium)) for k in N])
    axes[0].set_ylabel("shift from air (kHz)")
    axes[0].plot([], [], "o", color=BLUE, label="−Δf$_{res}$")
    axes[0].plot([], [], "s", color=BROWN, label="ΔΓ")
    axes[0].plot([], [], color=GREY, lw=1.1, label="Kanazawa–Gordon")
    axes[0].legend(frameon=False, loc="upper left", handletextpad=0.4)
    save(fig, "shifts.svg")


def methods(data):
    """What the three methods read on the same sweep: 9th overtone in water."""
    s = data["water", 9]
    fit = s["fit"]
    x, G = (s["fr"] - fit["fres"]) / 1e3, s["G"] * 1e3
    keep = np.abs(x) < 6.2
    amplitude = (s["Vm"] - 0.9) / 0.03
    f_amp = x[np.argmax(amplitude)]
    f_arg = (fit["f_arg"] - fit["fres"]) / 1e3
    fig, (a, b) = plt.subplots(2, 1, figsize=(4.7, 3.7), sharex=True, gridspec_kw=dict(height_ratios=[1.5, 1]))
    fig.subplots_adjust(left=0.135, right=0.985, bottom=0.11, top=0.97, hspace=0.14)
    a.plot(x[keep], G[keep], color=PALE, lw=5)
    window = np.abs(x) < 3 * fit["gamma"] / 1e3
    window &= keep
    a.plot(x[window], psl.model(fit["p"], s["fr"][window], fit["f_arg"])[0], color=BLUE)
    b.plot(x[keep], amplitude[keep], color=GREY)
    top = G[keep].max()
    for ax in (a, b):
        ax.axvline(0, color=BLUE, lw=1.1)
        ax.axvline(f_arg, color=BROWN, lw=1.1)
        ax.axvline(f_amp, color=GREY, lw=1.1, ls=(0, (4, 2)))
    a.set(ylabel="G (mS)", ylim=(None, top * 1.28))
    for where, label, align in ((0, "A", "left"), (f_arg, "B", "right"), (f_amp, "C", "right")):
        a.text(where + (0.08 if align == "left" else -0.08), top * 1.17, label, ha=align, fontweight="bold", fontsize=10)
    b.set(ylabel="amplitude (dB)", xlabel="f − f$_{res}$ (kHz)")
    save(fig, "methods.svg")
    print("methods: argmax %.0f Hz, amplitude %.0f Hz, phi %.1f, gamma %.0f, half height %.0f" % (
        1e3 * f_arg, 1e3 * f_amp, fit["phi_deg"], fit["gamma"], fit["gam_hh"]))


def gallery():
    """Four conductance peaks drawn from the electrical model, 5th overtone: two accepted and two rejected cases."""
    f = np.arange(-9000., 9001., 5.)
    f0, L1, C0 = 24.96e6, 0.035, 14e-12

    def admittance(*branches):
        w = 2 * np.pi * (f0 + f)
        total = 1j * w * C0
        for shift, gamma, weight in branches:
            total = total + weight / (4 * np.pi * L1 * (gamma + 1j * (f - shift)))
        return total * 1e3

    cases = (("(a)  Accepted, air", admittance((0, 100, 1))), ("(b)  Accepted, liquid", admittance((0, 1650, 1))),
             ("(c)  Two resonances", admittance((-700, 900, 1), (1900, 800, 0.55))), ("(d)  Over-damped", admittance((0, 7500, 1))))
    fig, axes = plt.subplots(2, 4, figsize=(6.9, 3.1))
    fig.subplots_adjust(left=0.05, right=0.995, top=0.93, bottom=0.07, wspace=0.28, hspace=0.42)
    for k, (name, y) in enumerate(cases):
        colour = BLUE if k < 2 else BROWN
        axes[0, k].plot(f / 1e3, y.real, color=colour)
        axes[0, k].set(title=name, ylim=(0, None))
        axes[1, k].plot(y.real, y.imag, color=colour)
        axes[1, k].set_aspect("equal", adjustable="datalim")
        for ax in axes[:, k]:
            ax.set(xticks=[], yticks=[])
        axes[0, k].set_xlabel("frequency", fontsize=7.5)
        axes[1, k].set_xlabel("G", fontsize=7.5)
    axes[0, 0].set_ylabel("G")
    axes[1, 0].set_ylabel("B")
    save(fig, "gallery.svg")


def average():
    """The published value after a sudden change, computed with the average of the program."""
    from openQCM.core.averaging import robust_mean
    from openQCM.core.constants import Constants
    cut = getattr(Constants, "trim_proportion", 0.1)
    values = [robust_mean([0.] * (8 - k) + [1.] * k, cut) for k in range(9)]
    fig, ax = plt.subplots(figsize=(4.7, 1.75))
    fig.subplots_adjust(left=0.115, right=0.985, bottom=0.24, top=0.95)
    x = np.arange(-2, 11)
    y = [0, 0] + values + [1, 1]
    ax.step([-2, 0.5, 0.5, 10], [0, 0, 100, 100], color=PALE, lw=3)
    ax.plot(x, np.array(y) * 100, "o-", color=BLUE, ms=5, mec="white", mew=0.8)
    ax.set(xlabel="sweeps after the change", ylabel="% of the change", xticks=range(-2, 11, 2), yticks=(0, 50, 100))
    save(fig, "average.svg")
    print("average:", np.round(values, 3))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    measured = sweeps()
    path(measured)
    shifts(measured)
    methods(measured)
    gallery()
    average()
