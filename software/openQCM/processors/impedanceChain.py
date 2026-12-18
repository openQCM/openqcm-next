# -*- coding: utf-8 -*-
"""The impedance chain of one sweep, shared by the multiscan and the single-mode
processes (2026-12-17).

From the two AD8302 voltages to what a sweep publishes: SG + spline of V_MAG and
V_PHS, the phase fold and its offset, the exact complex-divider inversion to
G(f) and B(f), the maximum and half-height width of G, the measurement method
("lorentzian" / "argmax" / "legacy", see Constants.IMPEDANCE_ESTIMATOR), and the
G/B message for the live panel and the impedance views.

It lived inside MultiscanProcess.elaborate_multi until single mode needed it;
it moved here unchanged (replay of the 2026-09-11 dumps: identical messages) so
that there is ONE chain. A copy in Serial.py would have kept the bugs and lost
the fixes of the other (HANDOFF, "a branch-only method that begins as a copy").

ImpedanceChain is a mixin: the process classes inherit it and keep the per-
overtone state on themselves (the latched fold, the fit counters, the log
de-duplication), so each process has its own. Requires on the host:
self._parser_GB_multi and self._parser6 (the parser process).

Runs in the ACQUISITION CHILD PROCESS (processors/Multiscan.py,
processors/Serial.py), never in the GUI. Entry points: _impedance_inputs()
(raw voltages -> filtered spline grid), then impedance_sweep() (one sweep ->
G/B message on the queue + the published (f_res, Gamma) pair in Hz).
set_estimator() is called by core/worker.py in the GUI process before start().
"""
from collections import namedtuple

import numpy as np
from scipy.interpolate import UnivariateSpline

from openQCM.core.constants import Constants
from openQCM.core import resonance
from openQCM.core import lorentzian


GBand = namedtuple("GBand", "bandwidth f_left f_right half_level")


def _nan_if_none(value):
    """None travels badly through a float payload; NaN says the same thing."""
    return float("nan") if value is None else float(value)


def _shipped_half_level(half_level_S, baseline_mS):
    """The half-height level as it sits on the curve the panel receives.

    The band is measured on the raw conductance in siemens, so
    ``GBand.half_level`` is ``baseline + half`` there. What ships is
    ``(G - baseline) * 1000`` -- millisiemens, baseline removed -- so the same
    height on that curve is just ``half`` in mS. Getting this wrong is not
    subtle: the level came out three orders of magnitude low and the markers sat
    on the axis.
    """
    if half_level_S is None:
        return float("nan")
    return float(half_level_S) * 1000.0 - float(baseline_mS)


class ImpedanceChain(object):
    """Mixin: the impedance analysis of one sweep. See the module docstring."""

    # ---- AD8302 voltages -> phase, divider inversion -> R, X, G, B ----
    def _phase_raw_V_phase(self, Vph_var):
        """Folded phase reading (deg, 0..180) from the AD8302 V_PHS (V):
        1.8 V -> 0 deg, 10 mV/deg."""
        phase = (1.8 - Vph_var) / 0.01
        return phase

    # ------------------------------------------------------------------------
    # EXACT complex-divider inversion — THE PUBLISHED PATH
    # ------------------------------------------------------------------------
    # Ported from sweep_data/plot_conductance.py (removed 2026-12-17), where it was validated
    # on-device in air (2026-07-23) and then across the air->liquid transition
    # (isopropanol, 2026-07-27). impedance_sweep() reads the logged resonance
    # frequency and dissipation off these spectra, via
    # parameters_finder_impedance_exact(). The approximate scalar formula it
    # replaced is gone.
    #
    # The AD8302 measures the divider transfer function H = R17/(Z_q + R17):
    #   |Z_q + R17| = M = R17 * 10**((V_CP - V_MAG)/0.6)
    #   angle(Z_q + R17) = -phi        (phi = SIGNED transfer-function phase)
    # so  Z_q = M*exp(-j*phi) - R17  and  Y_q = 1/Z_q exactly.
    #
    # Two inputs are critical and easy to get wrong:
    #  - V_MAG must be the RAW ABSOLUTE level. The baseline-corrected one is a
    #    relative level: subtracting the calibration polynomial scales M by
    #    10**(V_baseline/0.6), which drops M below R17 at resonance and yields
    #    negative resistance everywhere.
    #  - phi must be SIGNED. The AD8302 outputs |phase| only, folded at its zero
    #    crossing; see _phase_signed().
    R17_EXACT = 52.3   # series resistor of the measuring divider (ohm)
    V_CP_EXACT = 0.9   # AD8302 center point (V)

    def _RX_exact(self, V_mag, phase_signed_deg):
        """Crystal resistance and reactance (ohm) from the exact inversion;
        V_mag is the raw absolute V_MAG (V), the phase in deg."""
        M = self.R17_EXACT * np.power(10.0, (self.V_CP_EXACT - V_mag) / 0.6)
        phi = np.deg2rad(phase_signed_deg)
        R_q = M * np.cos(phi) - self.R17_EXACT
        X_q = -M * np.sin(phi)
        return R_q, X_q

    def _G_exact(self, R_q, X_q):
        """Conductance Re(1/Z) in S (denominator floored at 1e-12)."""
        den = np.maximum(R_q**2 + X_q**2, 1e-12)
        return R_q / den

    def _B_exact(self, R_q, X_q):
        """Susceptance Im(1/Z) in S (denominator floored at 1e-12)."""
        den = np.maximum(R_q**2 + X_q**2, 1e-12)
        return -X_q / den

    # ---- phase offset and fold ----
    # GLOBAL PHASE OFFSET of the AD8302 phase channel.
    #
    # The detector reads r(f) = |phi_true(f)| - delta, with delta a per-overtone
    # constant of ~7-25 deg on this instrument (board + cable phase + detector
    # offset). Two consequences that had us chasing our tail:
    #  - where the true phase crosses zero (air, low damping) the READING dives
    #    below zero, down to -12 deg. That "impossible" negative reading is not a
    #    local overshoot: it is min(r) = -delta, the signature of the offset.
    #  - the old _phase_signed estimated delta as -min(r), which is right only
    #    when a true crossing exists. In liquid there is none (C0 dominates, the
    #    total susceptance never reaches zero) and -min(r) is then badly wrong -
    #    hence the conditional fold threshold that guarded it.
    #
    # The robust estimator drops both special cases: the Butterworth-Van Dyke
    # model guarantees the admittance locus is a CIRCLE, so delta is simply the
    # offset that makes it one. Measured over five datasets spanning clean air to
    # isopropanol, minimising the circle residual gives 0.8-2.1 % of the radius
    # in air and 1.7-7.7 % in liquid, against 4.1-14.6 % / 2.7-10.6 % with no
    # correction and 1.2-6.6 % / 4.5-17.6 % with -min(r). It is also the same
    # quantity the offline reference fit needs as its "rotation" parameter
    # (sweep_data/fit_admittance.py), found independently.
    @staticmethod
    def _taubin_circle(x, y):
        """Algebraic circle fit, closed form. Returns (xc, yc, r) or None."""
        n = len(x)
        if n < 8:
            return None
        mx, my = x.mean(), y.mean()
        u, v = x - mx, y - my
        z = u * u + v * v
        Muu, Mvv, Muv = (u * u).mean(), (v * v).mean(), (u * v).mean()
        Muz, Mvz = (u * z).mean(), (v * z).mean()
        Mz = Muu + Mvv
        cov = Muu * Mvv - Muv * Muv
        if abs(cov) < 1e-30:
            return None
        xc = (Muz * Mvv - Mvz * Muv) / cov / 2.0
        yc = (Mvz * Muu - Muz * Muv) / cov / 2.0
        r2 = xc * xc + yc * yc + Mz
        if not np.isfinite(r2) or r2 <= 0:
            return None
        return xc + mx, yc + my, np.sqrt(r2)

    # global phase offset of the detector's phase channel, taken from
    # the fold.
    #
    # The reading is r(f) = |phi(f) + phi_b| - delta. Where the argument crosses
    # zero the reading reaches its minimum, and there r = -delta: so delta is
    # MEASURED by the minimum, it is not a free parameter. min(r) < 0 on this
    # instrument, which is the signature of the offset - but delta of either sign
    # is legitimate: it is whatever brings the vertex of the V to zero.
    #
    # Why this replaced the circular-locus estimator (_phase_offset_deg below,
    # kept for reference and no longer called; sweep_data/fit_admittance.py has
    # its own copy behind --offset circle):
    # that estimator minimises the out-of-roundness of the point CLOUD, and it
    # applies the sign flip inside its own objective - so it can buy roundness
    # by pushing delta until the flip lands on the antipode of the circle. It
    # did exactly that: it returned delta up to 12 deg beyond -min(r), which
    # left the corrected phase at +12 deg where it should be 0, and the flip
    # then made B jump by up to 77 % of its own range. The locus looked rounder
    # (1.4 % of the radius against 4.5 %) while the trajectory was broken. A
    # continuous trajectory is not negotiable; roundness is a diagnostic.
    #
    # Returns (delta, has_fold). No fold means the true phase never crosses zero
    # (damped load): the reading is already the signed phase, so no offset and no
    # flip - the behaviour validated in isopropanol.
    def _phase_offset_fold(self, phase_folded):
        """(delta in deg, has_fold): delta = -min(reading) when the minimum
        is below Constants.FOLD_THRESHOLD_DEG_G, else (0.0, False)."""
        try:
            p_min = float(np.nanmin(phase_folded))
        except Exception:
            return 0.0, False
        if not np.isfinite(p_min) or p_min >= Constants.FOLD_THRESHOLD_DEG_G:
            return 0.0, False
        return -p_min, True

    # Does the phase actually fold? Decided from HOW CLOSE THE
    # PHASE GETS TO ZERO, and checked against the shape of the locus.
    #
    # ⚠️ Read the note on _phase_offset_fold above first. min(r) measures delta,
    # not the crossing, and delta is neither near zero nor constant: measured in
    # air on one in-specification board the baseline falls from 86.2 deg at the
    # fundamental to 57.8 deg at the 9th while delta runs from -0.90 to +6.67.
    # A threshold in absolute degrees is compared against a moving reference.
    #
    # The question that HAS a physical answer: the AD8302 maps 1.8 V to 0 deg
    # and 0.9 V to 90 deg, the C0 branch holds the reading near 90 deg off
    # resonance, and the sign flips where the reading reaches ZERO -- the peak
    # of V_PHS. So: does the peak get there? Normalised by the sweep's own
    # excursion, because an absolute number of degrees is precisely what a
    # change of electronics invalidates:
    #
    #     depth = (baseline - min) / baseline
    #
    # Measured in air, in specification, plus the frozen water reference -- all
    # of which fold (research/board-125MHz-air-2026-09-03):
    #
    #     n        baseline   delta     depth
    #     1        86.2       +4.23     1.049      (overshoot: delta > 0 here)
    #     3        81.7       +3.75     1.046
    #     5        69.6       +6.67     1.096
    #     7        63.7       +6.53     1.102
    #     9        57.8       -0.90     0.984
    #     water    83.4       -1.26     0.985
    #
    # The documented isopropanol minima of 12-44 deg project to 0.48-0.86.
    #
    # ⚠️ Roundness is NOT the judge here, and that is deliberate. The note above
    # _phase_offset_fold records what happened when it was: an estimator that
    # bought roundness by breaking the trajectory. "A continuous trajectory is
    # not negotiable; roundness is a diagnostic." The circle residual and the
    # step in B are computed for the LOG, so the bench can see whether the
    # decision produced a circle -- they do not make it.
    #
    # ⚠️ **The damped-load branch is NOT validated.** Every sweep available
    # comes out "fold", so nothing here exercises the case where the answer must
    # be "no fold". Constants.PHASE_FOLD_BY_PEAK_DEPTH = False restores the
    # threshold exactly.
    def _phase_fold_decision(self, freq, V_mag, phase_folded):
        """(has_fold, info) from how close the phase peak gets to zero.

        `info` carries the numbers behind the verdict for the log: depth, the
        baseline, where the peak sits relative to resonance, and -- as a
        diagnostic only -- the circle residual and the largest step in B.
        """
        info = {"depth": None, "baseline": None, "off_gamma": None,
                "rms": None, "jump": None, "why": "unavailable"}
        try:
            n = len(phase_folded)
            n_end = max(20, min(200, n // 8))
            base = float(np.median(np.concatenate(
                [phase_folded[:n_end], phase_folded[-n_end:]])))
            i_pk = int(np.nanargmin(phase_folded))
            p_min = float(phase_folded[i_pk])
            if not np.isfinite(base) or base <= 1.0:
                info["why"] = "no usable baseline (%.2f deg)" % base
                return None, info
            depth = (base - p_min) / base
            info["depth"], info["baseline"] = depth, base

            # the peak has to BE the resonance, not a spur
            R0, X0 = self._RX_exact(V_mag, phase_folded)
            G0 = self._G_exact(R0, X0)
            _, fr, band = self.parameters_finder_impedance_exact(freq, G0)
            gamma = abs(band.bandwidth)
            if gamma <= 0:
                info["why"] = "no band to place the peak against"
                return None, info
            off = abs(float(freq[i_pk]) - fr) / gamma
            info["off_gamma"] = off

            deep = depth >= Constants.PHASE_FOLD_DEPTH_MIN
            on_peak = off <= Constants.PHASE_FOLD_PEAK_MAX_GAMMA
            if deep and on_peak:
                info["why"] = "reaches zero"
                return True, info
            info["why"] = ("peak %.1f Gamma off resonance" % off if not on_peak
                           else "stops %.0f%% short of zero"
                                % (100.0 * (1.0 - depth)))
            return False, info
        except Exception as e:
            info["why"] = "failed: {}".format(e)
            return None, info

    def _fold_diagnostics(self, freq, V_mag, phase_folded, p_min, has_fold):
        """Circle residual and largest step in B, for the log. Never decides."""
        try:
            R0, X0 = self._RX_exact(V_mag, phase_folded)
            G0 = self._G_exact(R0, X0)
            _, fr, band = self.parameters_finder_impedance_exact(freq, G0)
            span = float(freq[-1] - freq[0])
            half = min(max(Constants.IMPEDANCE_PANEL_BAND_GAMMA
                           * abs(band.bandwidth), 0.02 * span), 0.5 * span)
            keep = np.abs(freq - fr) <= half
            if keep.sum() < 40:
                return None, None
            if has_fold:
                corr = phase_folded + (-p_min)
                signed = np.array(corr, dtype=float, copy=True)
                signed[int(np.nanargmin(np.abs(corr))):] *= -1.0
            else:
                corr = phase_folded
                signed = corr
            Rg, Xg = self._RX_exact(V_mag, corr)
            Rb, Xb = self._RX_exact(V_mag, signed)
            G = self._G_exact(Rg, Xg)[keep]
            B = self._B_exact(Rb, Xb)[keep]
            fit = self._taubin_circle(G, B)
            if fit is None:
                return None, None
            xc, yc, r = fit
            d = np.hypot(G - xc, B - yc)
            rms = 100.0 * np.sqrt(np.mean((d - r) ** 2)) / r
            b_span = float(np.nanmax(B) - np.nanmin(B))
            jump = (100.0 * float(np.nanmax(np.abs(np.diff(B)))) / b_span
                    if b_span > 0 else float("inf"))
            return rms, jump
        except Exception:
            return None, None

    def _fold_latched(self, overtone_number, decided):
        """Two consecutive sweeps must agree before the decision changes.

        ⚠️ Stability is a requirement here, not a nicety. The threshold this
        replaces alternated fold / no fold on consecutive sweeps of a single
        run -- 4.98, 5.10, 4.97, 5.00, 4.98 against a 5.0 boundary -- and B, the
        locus, R1 and L1 flipped with it. A criterion that merely moved the
        boundary would have moved the flicker along with it.
        """
        if not hasattr(self, "_fold_state"):
            self._fold_state = {}
            self._fold_pending = {}
        held = self._fold_state.get(overtone_number)
        if held is None:
            self._fold_state[overtone_number] = decided
            return decided
        if decided == held:
            self._fold_pending.pop(overtone_number, None)
            return held
        if self._fold_pending.get(overtone_number) == decided:
            self._fold_pending.pop(overtone_number, None)
            self._fold_state[overtone_number] = decided
            return decided
        self._fold_pending[overtone_number] = decided
        return held

    def _phase_offset_deg(self, freq, V_mag, phase_folded):
        """Global phase offset that makes the admittance locus circular.
        Superseded by _phase_offset_fold and not called by the chain.

        Coarse grid then a fine pass, on a decimated slice of the resonance band:
        a few dozen closed-form circle fits on ~150 samples, i.e. well under a
        millisecond per overtone against a sweep measured in seconds.
        Returns 0.0 if the estimate cannot be trusted, which leaves the caller
        with the uncorrected phase.
        """
        try:
            # seed the band from the uncorrected conductance
            R0, X0 = self._RX_exact(V_mag, phase_folded)
            G0 = self._G_exact(R0, X0)
            i0 = int(np.nanargmax(G0 - np.average(G0[:min(100, len(G0))])))
            hw = self._half_bandwidth_G_exact(G0, freq).bandwidth
            half = max(3.0 * abs(hw), 60.0)
            band = np.abs(freq - freq[i0]) <= half
            if band.sum() < 40:
                return 0.0
            idx = np.where(band)[0]
            step = max(1, len(idx) // 150)
            idx = idx[::step]
            f_b, Vm_b, ph_b = freq[idx], V_mag[idx], phase_folded[idx]

            def residual(delta):
                p = ph_b + delta
                j = int(np.nanargmin(np.abs(p)))
                ps = p.copy()
                ps[j:] = -ps[j:]
                R, X = self._RX_exact(Vm_b, ps)
                G = self._G_exact(R, X) * 1000.0
                B = self._B_exact(R, X) * 1000.0
                fit = self._taubin_circle(G, B)
                if fit is None:
                    return np.inf
                xc, yc, r = fit
                if r <= 0:
                    return np.inf
                d = np.hypot(G - xc, B - yc) - r
                return float(np.sqrt(np.mean(d * d)) / r)

            grid = np.arange(Constants.PHASE_OFFSET_MIN_DEG,
                             Constants.PHASE_OFFSET_MAX_DEG + 0.01, 1.0)
            costs = [residual(d) for d in grid]
            k = int(np.nanargmin(costs))
            if not np.isfinite(costs[k]):
                return 0.0
            fine = np.arange(grid[k] - 1.0, grid[k] + 1.001, 0.1)
            cf = [residual(d) for d in fine]
            kf = int(np.nanargmin(cf))
            best = float(fine[kf])
            # reject a saturated search: an optimum pinned to a bound is not an
            # optimum, it is the estimator asking for a wider range - which on a
            # heavily damped load means the locus is not circular enough for this
            # parameter to be identifiable at all.
            at_bound = (best <= Constants.PHASE_OFFSET_MIN_DEG + 0.5 or
                        best >= Constants.PHASE_OFFSET_MAX_DEG - 0.5)
            if (not np.isfinite(cf[kf]) or at_bound
                    or cf[kf] > Constants.PHASE_OFFSET_MAX_RMS):
                return 0.0
            return best
        except Exception as e:
            print("Warning: phase-offset estimation failed:", e)
            return 0.0

    # ---- resonance from G and the published estimator ----
    def parameters_finder_impedance_exact(self, freq, G_conductance):
        """Maximum and half-height half-bandwidth of the EXACT conductance:
        returns (peak index, f_res in Hz, GBand). The GBand carries the half
        bandwidth plus the crossings it was measured from. This pair is the seed
        of the published estimator and its fallback."""
        idx_max, fr = self._Freq_G(G_conductance, freq)
        band = self._half_bandwidth_G_exact(G_conductance, freq)
        return idx_max, fr, band

    # THE PUBLISHED ESTIMATOR (2026-09-16). What goes to the datalog,
    # to the sweep tracker and to the GUI as f_r / Gamma of one sweep.
    #
    # core/lorentzian.publish() fits the phase-shifted Lorentzian to G on a
    # +-PSL_BAND_GAMMA window around the maximum, seeded with the maximum and the
    # half-height width the parameters finder just produced, and puts the fit
    # through the gate (Constants.PSL_RMS_MAX / PSL_PHI_MAX_DEG / PSL_GAMMA_RATIO).
    # If the gate says no -- or Constants.IMPEDANCE_ESTIMATOR is "argmax" -- the
    # published pair is the seed itself, untouched: the estimator of before.
    #
    # ⚠️ The fallback is never silent. Per overtone this keeps a count of sweeps
    # published by the fit and by the fallback; the first sweep of an overtone
    # and every CHANGE of source write one line to the System Log (and to the
    # console) with the reason and the numbers, and the counts travel to the
    # live fit window in the G/B message. A path with a fallback that returns a
    # plausible number needs a witness that says which path ran, or it is not
    # verifiable (HANDOFF §6).
    def set_estimator(self, mode):
        """"lorentzian" (phase-shifted Lorentzian on G), "argmax" (maximum and
        half-height width of G) or "legacy" (main's amplitude peak and -0.3 dB
        band); None keeps the default. Must be called before start(): the
        acquisition runs in a child process."""
        self._estimator = mode

    def estimator_mode(self):
        """The run's method: set_estimator() value, else Constants.IMPEDANCE_ESTIMATOR."""
        return self._estimator or Constants.IMPEDANCE_ESTIMATOR

    def _publish_resonance(self, overtone_number, freq, G, f_argmax, gamma_hh):
        """Run core/lorentzian.publish() on G (S) seeded with the maximum
        f_argmax and the half-height width gamma_hh (Hz); count fit/fallback per
        overtone and log the source on change (experimental runs only).
        Returns (published, fit) as lorentzian.publish() gives them."""
        mode = self.estimator_mode()
        published, fit = lorentzian.publish(freq, G, f_argmax, gamma_hh, estimator=mode)
        if not hasattr(self, "_psl_counts"):
            self._psl_counts = {}
            self._psl_source = {}
        if mode == "lorentzian":
            used, fallen = self._psl_counts.get(overtone_number, (0, 0))
            if published.source == lorentzian.SOURCE_FIT:
                used += 1
            else:
                fallen += 1
            self._psl_counts[overtone_number] = (used, fallen)
        # the source line is for an EXPERIMENTAL run only: there it says
        # which estimator published (the fit or the fallback), at the first sweep
        # of each overtone and at every change -- a fallback is never silent. A
        # standard run has nothing to report (Marco, 2026-10-01: the terminal was
        # too verbose).
        key = (mode, published.source)
        if mode == "lorentzian" and self._psl_source.get(overtone_number) != key:
            self._psl_source[overtone_number] = key
            if published.source == lorentzian.SOURCE_FIT:
                line = ("Resonance (overtone %d): EXPERIMENTAL, published by the phase-shifted "
                        "Lorentzian fit -- f_res %.1f Hz, Gamma %.1f Hz, phi %+.1f deg, "
                        "rms %.2f %% of range, %d points, %.1f ms"
                        % (overtone_number, fit.fres, fit.gamma, fit.phi_deg,
                           100.0 * fit.rms_rel, fit.n_fit, fit.cost_ms))
            else:
                detail = ("" if fit is None else
                          " (fit gave f_res %.1f Hz, Gamma %.1f Hz, phi %+.1f deg, "
                          "rms %.2f %%)" % (fit.fres, fit.gamma, fit.phi_deg,
                                            100.0 * fit.rms_rel))
                line = ("Resonance (overtone %d): EXPERIMENTAL, published by the FALLBACK, maximum "
                        "of G %.1f Hz and half-height width %.1f Hz -- %s%s"
                        % (overtone_number, f_argmax, gamma_hh, published.reason,
                           detail))
            # ⚠️ One path only. The GUI prints what add_message() queues, so a
            # print() here as well wrote every line twice on the console.
            if getattr(self, "_parser6", None) is not None:
                try:
                    self._parser6.add_message(line)
                except Exception:
                    print(line)
            else:
                print(line)
        return published, fit

    def psl_counts(self, overtone_number):
        """(sweeps published by the fit, sweeps published by the fallback)."""
        return getattr(self, "_psl_counts", {}).get(overtone_number, (0, 0))

    # half-bandwidth Gamma at half height of the conductance peak.
    #
    # Two differences from _half_bandwidth_G, which it replaces in the published
    # path:
    #  - TWO-SIDED. The old one measured f_r - f_left and called it Gamma, which
    #    is only right for a perfectly symmetric peak; the real one is skewed by
    #    the residual C0 branch. Using (f_right - f_left)/2 removed a consistent
    #    ~20 % bias on both air and isopropanol data.
    #  - SUB-SAMPLE. The crossings are linearly interpolated instead of snapped
    #    to the nearest grid point. On the fundamental in air Gamma is a few tens
    #    of hertz on a 1 Hz grid, so integer snapping alone quantised D by a few
    #    percent.
    # Falls back to the one-sided value if the sweep window does not contain a
    # crossing on one side — which happens on damped loads, where Gamma reaches
    # kilohertz and the window (LEFT=12000 / RIGHT=6000 Hz) is sized for air.
    def _half_bandwidth_G_exact(self, G_conductance, F_sweep):
        """GBand of the half-height width of G (baseline = mean of the first
        100 samples); bandwidth in Hz, crossings by linear interpolation."""
        # ⚠️ Returns a GBand, not a number. `bandwidth` is what is published and
        # is unchanged; the crossings and the half-height level ride along so a
        # viewer can draw the band that was measured instead of a symmetric
        # `f_r ± Gamma`, which the skew of the peak makes visibly wrong.
        n_base = min(100, len(G_conductance))
        baseline = np.average(G_conductance[:n_base])
        G = np.asarray(G_conductance, dtype=float) - baseline
        F = np.asarray(F_sweep, dtype=float)
        idx_max = int(np.nanargmax(G))
        half = G[idx_max] / 2.0
        if not np.isfinite(half) or half <= 0:
            return GBand(0.0, None, None, None)
        # the same height, expressed on the curve the caller has in hand
        half_level = float(baseline + half)

        def _cross(i_lo, i_hi):
            # linear interpolation of the half-height crossing between two
            # neighbouring samples straddling it
            g0, g1 = G[i_lo], G[i_hi]
            if g1 == g0:
                return F[i_lo]
            return F[i_lo] + (half - g0) * (F[i_hi] - F[i_lo]) / (g1 - g0)

        f_left = None
        below = np.where(G[:idx_max] < half)[0]
        if len(below):
            i = int(below[-1])
            f_left = _cross(i, min(i + 1, idx_max))

        f_right = None
        below = np.where(G[idx_max:] < half)[0]
        if len(below):
            j = idx_max + int(below[0])
            f_right = _cross(j, max(j - 1, idx_max))

        f_res = F[idx_max]
        if f_left is not None and f_right is not None:
            return GBand((f_right - f_left) / 2.0, f_left, f_right, half_level)
        # one-sided fallback: the window holds no crossing on one side, which
        # happens on damped loads. The side that exists is still reported, so a
        # viewer can draw the half of the band that was actually seen.
        if f_left is not None:
            return GBand(f_res - f_left, f_left, None, half_level)
        if f_right is not None:
            return GBand(f_right - f_res, None, f_right, half_level)
        return GBand(0.0, None, None, half_level)

    def _Freq_G (self, G_conductance, F_sweep):
        """(index, frequency) of the maximum of G (NaN-safe)."""
        idx_max = np.nanargmax(G_conductance)
        f_resonance = F_sweep[idx_max]
        return idx_max, f_resonance

    # ---- ADC counts -> AD8302 voltages ----
    # 12-bit ADC at 3.3 V; the op-amp stages scale V_MAG by 1/2 and V_PHS by 1/1.5.
    def _mag_bit_mag(self, bit_mag):
        """Amplitude in dB from ADC counts (30 mV/dB around VCP = 0.9 V).
        Not called by the chain."""
        vmax = 3.3
        bitmax = 4096
        ADCtoVolt = vmax / bitmax
        VCP = 0.9
        mag = (bit_mag * ADCtoVolt) / 2
        mag = (mag - VCP) / 0.03

        return mag

    def _phase_bit_phase(self, bit_phase):
        """Folded phase in deg from ADC counts (1.8 V -> 0 deg, 10 mV/deg).
        Not called by the chain."""
        vmax = 3.3
        bitmax = 4096
        ADCtoVolt = vmax / bitmax
        VCP = 0.9
        phase = bit_phase * ADCtoVolt / 1.5
        phase = (2*VCP - phase) / 0.01

        return phase

    def _Vmag_bit_mag(self, bit_mag):
        """Raw absolute V_MAG (V) at the AD8302 from ADC counts, attenuator undone."""
        vmax = 3.3
        bitmax = 4096
        ADCtoVolt = vmax / bitmax
        Vmag = bit_mag * ADCtoVolt / 2
        # undo the INPB R11/R19 attenuator: 20.3564 dB at 30 mV/dB, NOT one clean
        # decade. See Constants.V_MAG_DECADE_OFFSET for why 0.600 was wrong.
        Vmag = Vmag - Constants.V_MAG_DECADE_OFFSET

        return Vmag

    def _Vphase_bit_phase(self, bit_phase):
        """V_PHS (V) at the AD8302 from ADC counts."""
        vmax = 3.3
        bitmax = 4096
        ADCtoVolt = vmax / bitmax
        Vphase = bit_phase * ADCtoVolt / 1.5

        return Vphase

    # ------------------------------------------------------------------------
    # Entry points: the two steps elaborate_multi used to run inline
    # ------------------------------------------------------------------------
    def _impedance_inputs(self, Vmag, Vphase, SG_window_size, points):
        """V_MAG (raw, absolute) and V_PHS through SG + spline on the grid of
        `points` samples: the inputs of impedance_sweep()."""
        # the impedance splines index against the sample number, as the
        # magnitude one does inside resonance.spline_fit
        xrange = range(len(Vmag))

        # ⚠️ Three series used to be computed here on every sweep and never read:
        # the phase through SG and spline, and the BASELINE-CORRECTED Vmag through
        # a degree-8 polyfit of the calibration (100 001 points, on constant data),
        # SG and spline -- 87-134 ms per overtone. What is
        # published comes from the raw Vmag and the signed V_phase below. The grid
        # they shared is kept: the savitzky_golay output has the input's length.
        xs_Vmag = np.linspace(0, len(Vmag) - 1, points)

        # V_PHS: Savitzky-Golay, then smoothing spline on the grid
        V_phase_filt = resonance.savitzky_golay(Vphase, window_size = SG_window_size, order = Constants.SG_order)
        s_Vphase = UnivariateSpline(xrange, V_phase_filt, s = Constants.SPLINE_FACTOR_G)
        xs_Vphase = np.linspace(0, len(V_phase_filt) - 1, points)
        Vphase_result_fit = s_Vphase(xs_Vphase)

        # RAW (absolute) V_MAG on the same grid — required by the EXACT
        # inversion in impedance_sweep(). Same SG + spline as the phase, and
        # WITHOUT the baseline subtraction: the exact formula needs the absolute
        # divider level.
        Vmag_raw_filt = resonance.savitzky_golay(Vmag, window_size = SG_window_size, order = Constants.SG_order)
        s_Vmag_raw = UnivariateSpline(xrange, Vmag_raw_filt, s = Constants.SPLINE_FACTOR_G)
        Vmag_raw_result_fit = s_Vmag_raw(xs_Vmag)
        return Vmag_raw_result_fit, Vphase_result_fit

    def impedance_sweep(self, overtone_number, freq_range, Vmag_raw_result_fit,
                        Vphase_result_fit, band):
        """Run the chain on one sweep, ship its G/B message and return the pair
        to publish, (f_res, Gamma) in Hz, for the run's method. `band` is the
        amplitude band of the same sweep (resonance.find_peak_and_band), the
        pair of a "legacy" run."""
        # EXACT IMPEDANCE ANALYSIS — this is the published path now.
        # ---------------------------------------------------------------------
        # Inverts the measuring divider exactly (Z_q = M*exp(-j*phi) - R17,
        # Y_q = 1/Z_q) instead of the old scalar approximation, and reads the
        # resonance frequency and half-bandwidth off the resulting conductance.
        # Inputs that matter: the RAW ABSOLUTE V_MAG (the baseline-corrected one
        # is a relative level and breaks the inversion) and the SIGNED phase.
        #
        # The same spectra feed the live impedance panel below, so the panel and
        # the datalog can never disagree.
        # The AD8302 phase reading carries a global per-overtone
        # offset: r = |phi_true| - delta. G is EVEN in phi, so the SIGN of the
        # phase is irrelevant to it - but the OFFSET is not, and removing it is
        # what makes the admittance locus a circle. delta is measured by the
        # minimum of the fold (_phase_offset_fold); whether there IS a fold is
        # decided by _phase_fold_decision when PHASE_FOLD_BY_PEAK_DEPTH is set.
        # Then work with the corrected magnitude of the phase.
        phase_folded = self._phase_raw_V_phase(Vphase_result_fit)
        p_min = float(np.nanmin(phase_folded))
        phase_offset, has_fold = self._phase_offset_fold(phase_folded)
        fold_info = None
        if Constants.PHASE_FOLD_BY_PEAK_DEPTH:
            # ⚠️ delta stays measured by -p_min above; only the binary choice
            # changes. See _phase_fold_decision for why a threshold in absolute
            # degrees cannot decide this.
            decided, fold_info = self._phase_fold_decision(
                freq_range, Vmag_raw_result_fit, phase_folded)
            if decided is not None:
                has_fold = self._fold_latched(overtone_number, decided)
                phase_offset = -p_min if has_fold else 0.0
        phase_corr = phase_folded + phase_offset

        # Log the offset once per overtone, and again only on a drift larger than
        # Constants.PHASE_OFFSET_LOG_DEG. It is useful diagnostics - it
        # characterises the board's phase channel - but it is recomputed on every
        # sweep and the vertex of the V moves a little with noise.
        # Development only since 2026-10-01: off unless
        # Constants.LOG_PHASE_DIAGNOSTICS is set (the terminal was too verbose).
        if not hasattr(self, "_phase_offset_logged"):
            self._phase_offset_logged = {}
        _prev = self._phase_offset_logged.get(overtone_number)
        # ⚠️ Two triggers, and both are needed. A change of DECISION always
        # prints: the fault this replaced flipped fold / no fold between sweeps
        # while delta barely moved, and nothing on screen said so. A drift in
        # delta prints only past PHASE_OFFSET_LOG_DEG, because delta wobbles by
        # a few hundredths of a degree from sweep to sweep -- keying on it
        # rounded to a tenth made the 9th overtone reprint on every sweep,
        # which is how a log stops being read.
        _key = (bool(has_fold), float(phase_offset))
        if Constants.LOG_PHASE_DIAGNOSTICS and (
                _prev is None or _prev[0] != _key[0]
                or abs(_key[1] - _prev[1]) > Constants.PHASE_OFFSET_LOG_DEG):
            self._phase_offset_logged[overtone_number] = _key
            state = ("fold, delta %+.2f deg" % phase_offset if has_fold
                     else "no fold, reading used as the signed phase")
            if fold_info is None or fold_info.get("depth") is None:
                # threshold path: min(r) is the only number there is
                print("Phase (overtone %d): %s  [min |phase| = %.2f deg, "
                      "threshold %.1f]"
                      % (overtone_number, state, p_min,
                         Constants.FOLD_THRESHOLD_DEG_G))
            else:
                # ⚠️ The circle residual is printed and does NOT decide: it is
                # the diagnostic that says whether the decision produced a
                # circle. Computed only here, on the sweeps that get logged.
                rms, jump = self._fold_diagnostics(
                    freq_range, Vmag_raw_result_fit, phase_folded, p_min,
                    has_fold)
                print("Phase (overtone %d): %s  [peak reaches %.1f%% of the "
                      "way to zero (min %.2f deg from a %.1f deg baseline), "
                      "%.2f Gamma off resonance, %s | circle rms %s, "
                      "B jump %s]"
                      % (overtone_number, state, 100.0 * fold_info["depth"],
                         p_min, fold_info["baseline"],
                         fold_info["off_gamma"] if fold_info["off_gamma"]
                         is not None else float("nan"),
                         fold_info["why"],
                         "%.1f%%" % rms if rms is not None else "n/a",
                         "%.1f%%" % jump if jump is not None else "n/a"))

        R_q_G, X_q_G = self._RX_exact(Vmag_raw_result_fit, phase_corr)
        G_exact_S = self._G_exact(R_q_G, X_q_G)

        (index_peak_fit_G, frequency_resonance_G, G_band) = \
            self.parameters_finder_impedance_exact(freq_range, G_exact_S)
        half_bandwidth = G_band.bandwidth

        # what this sweep PUBLISHES: the phase-shifted Lorentzian fit
        # when it passes the gate, the maximum of G and the half-height width
        # otherwise. See _publish_resonance. frequency_resonance_G and
        # half_bandwidth keep their meaning below -- the seed, i.e. the fallback --
        # and the panel's window is still cut around them, which is the fit's
        # own window.
        published, psl_fit = self._publish_resonance(
            overtone_number, freq_range, G_exact_S,
            float(frequency_resonance_G), float(abs(half_bandwidth)))

        # The pair that goes to F/D, the datalog and the tracker.
        # "legacy" (2026-12-17, Marco) is main's measurement: the maximum of the
        # fitted amplitude and its -0.3 dB band, the same `band` main logs. Its
        # D is that band over the frequency, in ppm like the other two methods
        # (Marco's choice "b"): NOT main's number, which is the band in Hz/1e6,
        # and not a half-height width either, so a legacy D compares with
        # nothing but another legacy D. G, B and the impedance views are fed
        # from `published` (the maximum of G) in every mode, and the GB message
        # says the mode, so the views can say the datalog did not come from G.
        if self.estimator_mode() == "legacy":
            pub_fres = float(band.peak_frequency)
            pub_gamma = 0.5 * float(band.bandwidth)
        else:
            pub_fres, pub_gamma = published.fres, published.gamma

        # B is ODD in phi and needs the sign, which comes from undoing the fold.
        # ONLY when there is a fold: on a damped load the true phase never
        # crosses zero, the reading already IS the signed phase, and flipping
        # invents a sign change. Measured cost of flipping anyway, on the
        # 2026-07-28 water run: B jumps by up to 80 % of its whole range at the
        # flip point and the locus breaks into two disconnected arcs.
        phase_signed = np.array(phase_corr, dtype=float, copy=True)
        if has_fold:
            i_flip = int(np.nanargmin(np.abs(phase_corr)))
            phase_signed[i_flip:] = -phase_signed[i_flip:]

        R_q, X_q = self._RX_exact(Vmag_raw_result_fit, phase_signed)
        B_exact_S = self._B_exact(R_q, X_q)

        # ---- G/B message for the live impedance panel and the views ----
        try:
            G_exact = G_exact_S * 1000.0   # mS
            B_exact = B_exact_S * 1000.0   # mS
            # Remove the static baseline so the locus closes into the admittance
            # circle, as in the offline script (mean of the first 100 samples).
            n_base = min(100, len(G_exact))
            # kept, because the half-height level has to be expressed on THIS
            # curve and this is the offset that defines it
            g_baseline = np.average(G_exact[:n_base])
            G_exact = G_exact - g_baseline
            # B is shipped AS COMPUTED, no baseline removed (Marco, 2026-09-16).
            # The edge value that used to be subtracted sits
            # 73-140 uS above the circle centre in liquid (measured 2026-09-14)
            # and only made B look asymmetric; with the locus gone from the panel
            # there is nothing left that needs the circle to close on the origin.

            # Clip to a window of a few Gamma around the resonance before
            # shipping it. Off-resonance points carry no shape information (they
            # collapse onto one spot of the locus) and, on a damped load, they
            # are exactly the ones measured deepest in the AD8302 dynamic-range
            # corner — they distort the displayed circle. f_r and the
            # half-bandwidth come free from the parameters finder above.
            f_res = freq_range[int(index_peak_fit_G)]
            half_w = Constants.IMPEDANCE_PANEL_BAND_GAMMA * abs(half_bandwidth)
            # guard against a degenerate width estimate: never keep less than
            # 5 % nor more than the whole sweep
            span = float(freq_range[-1] - freq_range[0])
            half_w = min(max(half_w, 0.05 * span), span)
            keep = np.abs(freq_range - f_res) <= half_w
            if keep.sum() < 16:          # pathological: fall back to everything
                keep = np.ones_like(freq_range, dtype=bool)

            # SATURATION MASK. Drop the samples the AD8302 cannot measure: below
            # Constants.RATIO_DB_FLOOR of divider ratio both of its outputs
            # compress, and on a liquid load those samples are the straight tail
            # that pulls the locus out of round (2026-07-28 water run, 3rd
            # overtone: 82 % of the sweep below the floor, circle residual
            # 18.2 % -> 4.8 % of the radius when they go). Only applies to what is
            # shipped for display and fitting - see the note on
            # Constants.RATIO_DB_FLOOR for why the logged values stay unmasked.
            n_dropped = 0
            if Constants.IMPEDANCE_PANEL_MASK_SATURATED:
                ratio_dB = ((np.asarray(Vmag_raw_result_fit, dtype=float)
                             - self.V_CP_EXACT) / 0.030)
                usable = ratio_dB > Constants.RATIO_DB_FLOOR
                # Applied as a contiguous INTERVAL, not sample by sample. The
                # divider ratio falls monotonically away from resonance, so the
                # usable region is one interval by construction; the raw test
                # flickers across the threshold and produced up to 12 fragments
                # with 1-4 sample holes on the 2026-07-28 water run, which would
                # zigzag the panel's line plots. A short majority filter kills the
                # flicker, then the outermost survivors set the interval.
                k = Constants.IMPEDANCE_PANEL_MASK_SMOOTH
                if k > 1:
                    usable = (np.convolve(usable.astype(float),
                                          np.ones(k) / k, mode="same") > 0.6)
                idx_ok = np.where(usable & keep)[0]
                if len(idx_ok) >= Constants.IMPEDANCE_PANEL_MIN_POINTS:
                    interval = np.zeros_like(keep)
                    interval[idx_ok.min():idx_ok.max() + 1] = True
                    keep_masked = keep & interval
                    if keep_masked.sum() >= Constants.IMPEDANCE_PANEL_MIN_POINTS:
                        n_dropped = int(keep.sum() - keep_masked.sum())
                        keep = keep_masked

            # Report the dropped fraction once per overtone, and again only on a
            # move of more than 10 points: it is the honest measure of how much of
            # this sweep the detector could not see, and silently dropping half a
            # band would read as "clean data". Silent while the mask is off.
            frac = 100.0 * n_dropped / max(int(keep.sum()) + n_dropped, 1)
            if Constants.IMPEDANCE_PANEL_MASK_SATURATED:
                if not hasattr(self, "_mask_logged"):
                    self._mask_logged = {}
                _prevf = self._mask_logged.get(overtone_number)
                if _prevf is None or abs(frac - _prevf) > 10.0:
                    self._mask_logged[overtone_number] = frac
                    if n_dropped:
                        print("Saturation mask (overtone %d): %d of %d samples "
                              "below %.0f dB dropped (%.0f %% of the band)"
                              % (overtone_number, n_dropped,
                                 int(keep.sum()) + n_dropped,
                                 Constants.RATIO_DB_FLOOR, frac))
                    else:
                        print("Saturation mask (overtone %d): nothing dropped"
                              % overtone_number)

            # Ship ONE overtone per message. elaborate_multi runs once per
            # overtone, so re-sending all five lists every time (the pattern the
            # older A_multi channel uses) put five times the spectra on the
            # queue and five times the pickling cost for no new information.
            # f_r and Gamma travel along: the panel needs them to restrict the
            # circle fit to the core of the resonance. The measured phase offset
            # travels too, so the live fit window can show it without the user
            # having to read the console.
            # Fields 4-5 are the PUBLISHED pair (fit or fallback, as the
            # datalog gets them); the seed and the fit travel in the fields
            # appended after the band, so the live window can draw both without
            # computing either.
            _fit_fields = ([float(psl_fit.fres), float(psl_fit.gamma),
                            float(psl_fit.phi_deg), float(psl_fit.rms_rel),
                            float(psl_fit.gmax * 1000.0),
                            # G_off in the frame of the SHIPPED curve (mS,
                            # baseline removed), like the half level below
                            float(psl_fit.g_off * 1000.0 - g_baseline),
                            float(psl_fit.cost_ms)]
                           if psl_fit is not None else [float("nan")] * 7)
            _used, _fallen = self.psl_counts(overtone_number)
            self._parser_GB_multi.add_GB_multi([int(overtone_number),
                                                freq_range[keep].tolist(),
                                                G_exact[keep].tolist(),
                                                B_exact[keep].tolist(),
                                                float(published.fres),
                                                float(published.gamma),
                                                float(phase_offset),
                                                float(frac),
                                                # ⚠️ the crossings Gamma was
                                                # measured from, so the viewer
                                                # draws the band that exists
                                                # instead of a symmetric
                                                # f_r ± Gamma. NaN, not None:
                                                # the consumer float()s them.
                                                _nan_if_none(G_band.f_left),
                                                _nan_if_none(G_band.f_right),
                                                # ⚠️ the half height ON THE
                                                # SHIPPED CURVE, which is in mS
                                                # AND baseline-removed, while
                                                # GBand.half_level is in S on
                                                # the raw one. Two conversions,
                                                # not one: sending the raw level
                                                # put the markers at 0.0134 on
                                                # an axis reaching 27, i.e. flat
                                                # on the floor of the plot.
                                                _shipped_half_level(
                                                    G_band.half_level,
                                                    g_baseline),
                                                # 11-12: the seed = the fallback
                                                float(f_res),
                                                float(abs(half_bandwidth)),
                                                # 13-19: the fit (NaN if none)
                                                *_fit_fields,
                                                # 20-22: which one was published,
                                                # and the counts so far
                                                1.0 if published.source == lorentzian.SOURCE_FIT else 0.0,
                                                float(_used), float(_fallen),
                                                # 23: why (a string)
                                                str(published.reason),
                                                # 24: the run's estimator mode,
                                                # "argmax" (standard) or
                                                # "lorentzian" (experimental)
                                                str(self.estimator_mode())])
        except Exception as e:
            # The panel is a diagnostic view: never let it break an acquisition.
            print("Warning: exact G/B for the impedance panel failed:", e)

        return pub_fres, pub_gamma
