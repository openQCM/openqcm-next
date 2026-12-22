"""
openQCM NEXT -- the circle drawn over an admittance locus. DISPLAY ONLY.

Shared by the main-window impedance panel and the live fit window, so the two
views draw the SAME circle for the same sweep and the rule of what is drawn
lives in one place:

  PS Lorentzian run the phase-shifted Lorentzian written for the complex
                    admittance, with f_res and Γ of the process's fit:
                        G + jB = C·Γ/(Γ − j(f_res − f)) + Y_off
                    which IS a circle of diameter |C|, tilted by arg C, passing
                    through Y_off. C and Y_off are the only unknowns and enter
                    linearly: one least-squares solution, on all the points of G
                    and B in the window the process fits (±PSL_BAND_GAMMA·Γ).

                    ⚠️ Not the circle of the published G_max, φ and G_off. The
                    process fits G alone, so that circle had no vertical position:
                    it was read off ONE point, B at f_res, which in air sits on the
                    step the phase detector leaves at B = 0. On the 45 sweeps of
                    2026-09-11 it missed the points by 18-28 % of the radius (rms)
                    in air and 11-29 % in liquid; this one by 2-8 % and 6-22 %.
                    Its diameter is smaller than the published G_max, by 5-16 %
                    in air: the points span less in B than in G, and one circle
                    has to fit both.

  other methods     there is no model. A circle is fitted HERE, on the ±Γ core
                    of the measured locus, in closed form (Taubin). It is drawn
                    and labelled as fitted here; nothing is published from it.

⚠️ Neither branch feeds back into the acquisition: f_res, Γ and D are what the
process shipped in the G/B message, always.

Also here: the framing rule for an aspect-locked locus view (LocusFramer), for
the same reason -- one behaviour, two windows.
"""
import numpy as np

from openQCM.core.constants import Constants

# radians around the circle for the polyline
_THETA = np.linspace(0.0, 2.0 * np.pi, 361)

# the colour of what comes from the fit in the live fit window. The circle over a
# locus is not in it: theme.PLOT["circle"], black on light and white on dark.
FIT_COLOUR = "#f44336"

KIND_LORENTZIAN = "lorentzian"    # PS Lorentzian on G and B, f_res and Γ of the fit
KIND_FITTED = "fitted"            # Taubin on the measured core, standard run


def finite(x):
    try:
        return x is not None and np.isfinite(float(x))
    except (TypeError, ValueError):
        return False


def taubin_circle(x, y):
    """Algebraic circle through a point cloud, closed form (Taubin). DISPLAY ONLY.

    Returns (xc, yc, r) or None when fewer than 8 finite points or degenerate.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    keep = np.isfinite(x) & np.isfinite(y)
    x, y = x[keep], y[keep]
    if len(x) < 8:
        return None
    mx, my = x.mean(), y.mean()
    u, v = x - mx, y - my
    z = u * u + v * v
    Muu, Mvv, Muv = (u * u).mean(), (v * v).mean(), (u * v).mean()
    Muz, Mvz = (u * z).mean(), (v * z).mean()
    cov = Muu * Mvv - Muv * Muv
    if abs(cov) < 1e-30:
        return None
    xc = (Muz * Mvv - Mvz * Muv) / cov / 2.0
    yc = (Mvz * Muu - Muz * Muv) / cov / 2.0
    r2 = xc * xc + yc * yc + Muu + Mvv
    if not np.isfinite(r2) or r2 <= 0:
        return None
    return xc + mx, yc + my, float(np.sqrt(r2))


# the measurement methods that run no fit: "argmax" (maximum of G) and
# "legacy" (main's amplitude peak, 2026-12-17)
NO_FIT_MODES = ("argmax", "legacy")


def no_fit_mode(fit):
    """True when the fit dict comes from a run whose method fits nothing."""
    return bool(fit) and fit.get("mode") in NO_FIT_MODES


def has_lorentzian(fit):
    """True when the fit dict carries the f_res and Γ of a phase-shifted Lorentzian."""
    return (bool(fit) and not no_fit_mode(fit)
            and all(finite(fit.get(k)) for k in ("fres", "gamma")) and fit["gamma"] > 0)


def lorentzian_circle(f, g, b, fres, gamma):
    """The circle of G + jB = C·Γ/(Γ − j(f_res − f)) + Y_off, C and Y_off by linear
    least squares. Returns (xc, yc, r, tilt in degrees). DISPLAY ONLY."""
    h = gamma / (gamma - 1j * (fres - f))
    y = g + 1j * b
    dh = h - h.mean()
    C = np.vdot(dh, y - y.mean()) / np.vdot(dh, dh).real
    centre = y.mean() - C * h.mean() + 0.5 * C
    return centre.real, centre.imag, 0.5 * abs(C), float(np.degrees(np.angle(C)))


def circle_for(fit, f, g, b, f_pub):
    """The circle to draw over the locus (g, b) of one overtone.

    fit    the worker's fit dict for the overtone (get_fit_G_buffer), or None
    f, g   shipped frequency axis and conductance (G baseline-removed, mS)
    b      shipped susceptance (as computed, mS)
    f_pub  the published resonance frequency, Hz

    Returns None, or a dict with
      kind   KIND_LORENTZIAN | KIND_FITTED
      xc, yc, r
      x, y   the polyline of the circle, ready for setData
      label  one line saying which circle this is, for a title
      rms    radial residual of the points the circle was taken on, % of r
    """
    f = np.asarray(f, dtype=float)
    g = np.asarray(g, dtype=float)
    b = np.asarray(b, dtype=float)
    if len(f) < 8 or len(g) != len(f) or len(b) != len(f):
        return None

    if has_lorentzian(fit):
        fres, gam = float(fit["fres"]), float(fit["gamma"])
        used = np.isfinite(g) & np.isfinite(b)
        inside = used & (np.abs(f - fres) <= Constants.PSL_BAND_GAMMA * gam)
        if inside.sum() >= 8:
            used = inside
        if used.sum() < 8:
            return None
        xc, yc, r, tilt = lorentzian_circle(f[used], g[used], b[used], fres, gam)
        if not r > 0:
            return None
        rms = 100.0 * float(np.sqrt(np.mean((np.hypot(g[used] - xc, b[used] - yc) - r) ** 2))) / r
        out = dict(kind=KIND_LORENTZIAN, xc=xc, yc=yc, r=r, rms=rms,
                   label="circle: R1 %.0f Ω | φ %+.1f° | residual %.1f %%"
                         % (1e3 / (2.0 * r), tilt, rms))
    else:
        gam = None if not fit else fit.get("gamma_hh")
        core = np.ones(len(f), dtype=bool)
        if finite(gam) and gam > 0:
            sel = np.abs(f - f_pub) <= gam
            if sel.sum() >= 12:
                core = sel
        circ = taubin_circle(g[core], b[core])
        if circ is None:
            return None
        xc, yc, r = circ
        rad = np.hypot(g[core] - xc, b[core] - yc)
        rms = 100.0 * float(np.sqrt(np.mean((rad - r) ** 2)) / r) if r else float("nan")
        out = dict(kind=KIND_FITTED, xc=xc, yc=yc, r=r, rms=rms,
                   label=("circle fitted HERE on the ±Γ core (display only): "
                          "R1 = %.0f Ω, residual %.1f %% of r"
                          % (1e3 / (2.0 * r) if r else float("inf"), rms)))
    out["x"] = xc + r * np.cos(_THETA)
    out["y"] = yc + r * np.sin(_THETA)
    return out


def union_bounds(*xy_pairs):
    """(xmin, xmax, ymin, ymax) over any number of (x, y) arrays; None if empty."""
    xs = [np.asarray(x, dtype=float) for x, _ in xy_pairs if x is not None and len(x)]
    ys = [np.asarray(y, dtype=float) for _, y in xy_pairs if y is not None and len(y)]
    if not xs or not ys:
        return None
    x = np.concatenate(xs)
    y = np.concatenate(ys)
    x, y = x[np.isfinite(x)], y[np.isfinite(y)]
    if not len(x) or not len(y):
        return None
    return float(x.min()), float(x.max()), float(y.min()), float(y.max())


class LocusFramer(object):
    """Fit an aspect-locked locus view to the measurement AND the circle, once.

    ⚠️ Auto-range does not do this. With the aspect locked -- and it has to be,
    a circle must look like one -- pyqtgraph frames the data and then expands
    one axis to satisfy the ratio; the circle overlay, which reaches further
    than the arc it is drawn over, came out cut on the right (measured on the
    fundamental in air, 2026-09-16). So the range is set here, over the union
    of both.

    Framed only when the required bounds are new or have changed by more than
    a fifth -- a new liquid, a new overtone -- so that a zoom made by hand
    survives the next sweep instead of being reset twenty times a second. The
    right-click menu's Auto-scale is still there to give the view back.
    """

    def __init__(self, plot, padding=0.06):
        self.plot = plot
        self.padding = padding
        self.framed = None            # the bounds last framed on

    def reset(self):
        self.framed = None

    def frame(self, xmin, xmax, ymin, ymax):
        want = (float(xmin), float(xmax), float(ymin), float(ymax))
        if not all(np.isfinite(want)):
            return False
        span = max(want[1] - want[0], want[3] - want[2])
        if span <= 0:
            return False
        if self.framed is not None:
            moved = max(abs(a - b) for a, b in zip(want, self.framed))
            if moved < 0.2 * span:
                return False
        self.framed = want
        self.plot.setRange(xRange=(want[0], want[1]), yRange=(want[2], want[3]),
                           padding=self.padding)
        return True
