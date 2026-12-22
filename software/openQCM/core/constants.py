"""Application-wide constants of openQCM NEXT (impedance-analysis branch).

Role
----
The single home of every tunable number, file name and protocol string. The
module holds no runtime state: it is imported both by the GUI process
(ui/mainWindow.py and the secondary windows) and by the acquisition child
process (processors/Serial.py, Multiscan.py, Calibration.py,
impedanceChain.py), and each process reads the class attributes at import
time. A value changed here therefore changes the behaviour of both processes;
per-run choices made in the GUI (e.g. the estimator) travel to the child
process through core/worker.py, not through this module.

Contents
--------
* ``SourceType``      -- the three acquisition modes, valued as the index of
                         ``Constants.app_sources`` in the Source combo box.
* ``MinimalPython``   -- minimum interpreter version checked by app.py.
* ``Constants``       -- the parameters, grouped by topic: application and
                         firmware, plots, averaging, TEC (MTD415T), sweep and
                         filtering, impedance analysis (exact formula, phase
                         fold, Lorentzian estimator), serial link, logging,
                         file paths, Peak Detection (calibration) sweep.
* ``format_elapsed_seconds``, ``ElapsedTimeAxis``, ``NonScientificAxis`` --
                         pyqtgraph tick formatting shared by the plots.

Production switches (check before a release build): ``accept_test_firmware``
(False), ``environment`` (8), ``plot_reassert_yrange_freq_diss`` (True once
the F/D vertical axis is settled), ``plot_force_yrange``.
"""
from enum import Enum
import numpy as np
from pyqtgraph import AxisItem

from openQCM.common.architecture import Architecture,OSType


class SourceType(Enum):
    """Acquisition mode. Each value is the index of the mode's label in
    ``Constants.app_sources`` (the Source combo box): the two MUST stay in
    the same order."""
    serial = 1
    calibration = 0
    multiscan = 2


class MinimalPython:
    """Minimum Python version required to run the application (app.py)."""
    major = 3
    minor = 2
    release = 0


class Constants:
    """Namespace of class attributes only; never instantiated."""

    # ---- application and firmware ----
    app_title = "openQCM Next Python SW"
    # the string compared by the software-update check
    app_version = '0.1.5'
    # labels of the Source combo box, in SourceType order
    app_sources = ["Peak Detection", "Single Measurement", "Multiscan Measurement"]
    app_encoding = "utf-8"

    # Firmware version this application expects (exact string match with the
    # board's answer to 'F'; see the Arduino sketch in firmware/).
    # 0.1.5e (2026-12-22): the DDS tuning word is computed in 64-bit integers;
    # 0.1.5d and earlier kept it in a float, and the output frequency sat on a
    # grid of 0.47 Hz (5 MHz) to 3.73 Hz (35 and 45 MHz) instead of 1 Hz steps.
    # 0.1.5d (2026-10-02): the sweep-average sums are reset at every point;
    # 0.1.5c and earlier carried 1/500 of the previous point (+0.2 %).
    FW_VERSION = '0.1.5e'

    # From firmware 0.1.5c the board sweeps once per command and reads serial
    # only at the top of its loop, so a sweep runs to completion whatever the
    # host does. Measured on this instrument: about 1.8 s per overtone,
    # acquisition and processing together. Before asking the board anything the
    # GUI waits for the line to fall silent for serial_quiet_ms (ms), giving up
    # after serial_quiet_timeout_s (s) -- generous against 1.8 s, and short
    # enough that a genuinely stuck board is reported as busy rather than
    # waited on.
    serial_quiet_ms = 250
    serial_quiet_timeout_s = 6.0
    # 'Q' ends a sweep in progress (firmware 0.1.5c and later)
    serial_stop_sweep = b'Q\n'

    # ------------------------------------------------------------------------
    # ⚠️ DEV ONLY -- SET accept_test_firmware = False BEFORE A PRODUCTION
    # BUILD. The no-TEC prototype board runs the TEST firmware, which reports
    # '<FW_VERSION>-TEST'. The version check is exact string equality, so
    # without this the prototype raises the firmware-update warning on every
    # connect. The variant answers every command the production firmware
    # does -- the suffix says which board is on the bench, not that the
    # protocol is older. A shipped instrument must not accept it silently.
    # ------------------------------------------------------------------------
    FW_VERSION_TEST_SUFFIX = '-TEST'
    accept_test_firmware = True

    # ---- plots ----

    # decimation of the amplitude-sweep plot: every FREQ_STEP_PLOT-th sample
    # is drawn (the 1 Hz sweep has ~18 000 points)
    FREQ_STEP_PLOT = 10

    # GUI redraw period in ms (QTimer in MainWindow._update_plot)
    plot_update_ms = 50

    # Keep the observable plots (frequency, dissipation, temperature) in
    # autorange. When False, the per-update forced (padded) Y-range is skipped
    # so PyQtGraph autoscales tight to the data; set True and tune the paddings
    # (y_f_range / y_d_range / y_t_range in ui/mainWindow.py) for distribution
    # builds, where a wider fixed range avoids over-emphasising small signal
    # variations.
    plot_force_yrange = False

    # ⚠️ TEMPORARY, restore True when the vertical axis is settled.
    # False leaves the frequency and dissipation panels alone after every sweep.
    # It is not the same switch as plot_force_yrange above: with that one False,
    # _set_yrange_forced still called enableAutoRange on EVERY update, so a
    # vertical zoom or pan survived exactly one sweep before snapping back --
    # the axis was not locked to a range, it was locked to the data. This skips
    # the call entirely for those two panels, and pyqtgraph then turns autorange
    # off by itself the moment the user drags, which is what makes a manual zoom
    # stick. AUTO in Plot Controls brings the automatic framing back.
    plot_reassert_yrange_freq_diss = False

    # Display defaults of a multiscan run (Marco, 2026-12-21). Display only:
    # buffers and datalog are unaffected.
    # - multiscan_auto_nscale: START in multiscan turns N-SCALE on.
    # - multiscan_auto_reference: after the warm-up every overtone takes its
    #   first finite F and D as the reference, as if SET REF had been pressed
    #   (MainWindow._auto_reference_step). A NaN is never taken: an overtone
    #   waits for its first valid sweep. Pressing SET/UNSET REF cancels it.
    # - diss_panel_default: what the dissipation panel shows at launch,
    #   "G" (bandwidth Gamma, Hz) or "D" (dissipation, ppm).
    multiscan_auto_nscale = True
    multiscan_auto_reference = True
    diss_panel_default = "G"

    # curve width in px; widths above 1 px do not slow the GUI down
    plot_line_width = 2

    # Frequency curves. The first three are the identity blues and are untouched;
    # the last two were pulled down in luminance (205 -> 184, 241 -> 211) because
    # the light plot panel is the interface grey at 244 and #BFFFFF sat 3 points
    # from it: F9 read by its cyan tint alone, and on the instrument it was barely
    # there. 211 is the same ceiling the dissipation ramp uses, so both series now
    # clear the panel by 33.
    plot_color_multi = [
    (0, 0, 255),      # pure blue                     Y= 18
    (0, 127, 255),    # mid blue                      Y=109
    (0, 191, 255),    # bright sky blue               Y=155
    (96, 204, 239),   # #60CCEF, light sky blue       Y=184
    (146, 228, 235)   # #92E4EB, light cyan           Y=211
    ]

    # Dissipation curves: the brown family of the interface, on a ramp built to
    # be *read*, not to mirror the blue one.
    #
    # The first attempt reused the blues' fractions of the way to white. It
    # failed on the instrument: brown starts light (luminance 156 against pure
    # blue's 18), so the five ended up inside a 58-point band with steps of
    # 10-13 and the middle overtones were not separable by eye.
    #
    # This ramp is specified in luminance instead: hue locked to the interface
    # brown's 18.4 deg, saturation falling 0.85 -> 0.26, and V solved per entry so
    # that Rec. 709 luminance lands on 70, 105, 140, 176, 211 -- steps of 35, near
    # three times the old ones. The ends are bounded by the two plot backgrounds
    # they have to survive: 70 stays above the dark panel (43), and 211 stays
    # below the light panel, which is why that one is a grey and not white
    # (see theme.PLOT).
    plot_color_multi_diss = [
    (135, 56, 20),    # #873814
    (174, 90, 52),    # #AE5A34
    (206, 126, 91),   # #CE7E5B, the interface brown's neighbour
    (229, 164, 135),  # #E5A487
    (247, 203, 183)   # #F7CBB7
    ]

    # plot-legend text per overtone. The fundamental is the FIRST harmonic;
    # it read "0th" until 2026-07-29. Read from here everywhere, including
    # the removeItem calls that take the legend entry by name, so the value
    # can change but must stay a single source.
    name_legend = ["1st", "3rd", "5th", "7th", "9th"]

    # overtone indices 0..4 (fundamental, 3rd, 5th, 7th, 9th); only its length
    # is used, to loop over the overtones
    overtone_dummy = [0, 1, 2, 3, 4]

    # plot background, RGB (dark grey)
    plot_background_color = (25, 25, 25)

    # ---- averaging and history buffers ----

    # ##################################################################### #
    # PRODUCTION VALUE: environment = 8 (Marco, 2026-10-01).                #
    # ##################################################################### #
    # The length of the averaging ring buffer and of the warm-up: how many
    # sweeps go into each logged point, and how many cycles pass before the
    # first one is logged. Lowered to 3 during development (2026-07-29) so a
    # test run left warm-up almost immediately; set to 8 on 2026-10-01. If the
    # warm-up proves too long in practice it may be lowered again -- the cost
    # is purely metrological.
    #
    # It used to be more than that: with scipy's trim_mean, which cuts
    # int(proportiontocut * N) samples per tail, any N below ten cut nothing and
    # the outlier rejection silently became a plain arithmetic mean. That
    # dependency is gone -- core/averaging.py keeps a floor of one sample per
    # tail at every buffer size -- so shortening the buffer no longer costs
    # robustness. Measured on the replay with one 40 Hz bad sweep: at N=3 the old
    # average was 12 Hz off, the new one lands on the median.
    environment = 8

    # length (samples) of the real-time history buffers in core/worker.py
    # (frequency, dissipation, temperature, TEC current) shown in the charts
    ring_buffer_samples = 8192

    # ---- temperature control (MTD415T TEC driver) ----

    # names of the two PID presets in the PID dialog; the lists below hold the
    # matching values, index 0 = factory, index 1 = openQCM default
    PID_default_settings = ["Default #0 (Factory)", "Default #1"]
    cycling_time_setting  = [50, 50]
    P_share_setting  = [1000, 500]
    I_share_setting  = [200, 50]
    D_share_setting  = [100, 300]

    # default temperature set point (deg C)
    Temperature_Set_Value = 25.00
    # PID values used at start-up: the openQCM preset (index 1)
    cycling_time_default = cycling_time_setting[1]
    P_share_default = P_share_setting[1]
    I_share_default = I_share_setting[1]
    D_share_default = D_share_setting[1]
    # initial state of the PID and temperature-control switches (0 = off)
    PID_boolean_default = 0
    CTRL_boolean_default = 0


    # TEC status codes shown in the GUI:
    # control active, temperature out of range, TEC current null
    STATUS_CONTROL_ACTIVE_LOW_CURRENT_NULL = -1
    # control NOT active
    STATUS_CONTROL_NOT_ACTIVE = 0
    # control active, temperature out of range, TEC current NOT null
    STATUS_CONTROL_ACTIVE_LOW_CURRENT_NOT_NULL = 1
    # control active and temperature in range
    STATUS_CONTROL_ACTIVE_HIGH = 2

    # MTD415T error register, as in paragraph 6.3 Error Register and Safety
    # Bitmask, MTD415T Data Sheet Rev. 1.2.
    # ⚠️ One name per bit, 16 entries, bit 13 = "Value out of range" and
    # bit 14 = "Invalid command" as in the data sheet. A missing comma used to
    # glue two entries together, leaving 15 names with bits 13 and 14 wrongly
    # labelled (fixed 2026-09-09). Decoded in common/tecStatus.py.
    ERROR_REG_EVENT = ["Enable pin not set",              # bit 0
                       "Internal temperature too high",   # bit 1
                       "Thermal Latch-Up",                # bit 2
                       "Cycling time too small",          # bit 3
                       "No Sensor detected",              # bit 4
                       "No TEC detected",                 # bit 5
                       "TEC mispoled",                    # bit 6
                       "Not used", "Not used", "Not used",            # bits 7-9
                       "Not used", "Not used", "Not used",            # bits 10-12
                       "Value out of range",              # bit 13
                       "Invalid command",                 # bit 14
                       "Not used"]                        # bit 15

    # ---- measurement sweep (Single and Multiscan) ----

    # sweep span around the stored resonance, in Hz: LEFT below it, RIGHT
    # above it (18 kHz in total)
    LEFT = 12000
    RIGHT = 6000

    # smoothing factor s of the UnivariateSpline fitted to the raw amplitude
    # (sized for the 1 Hz sweep step)
    SPLINE_FACTOR = 1

    # smoothing factor s of the splines fitted to the AD8302 voltages in the
    # impedance chain (processors/impedanceChain.py)
    SPLINE_FACTOR_G = 0.001

    # sweep step in Hz; the number of sweep points follows from it
    FREQUENCY_STEP = 1
    argument_default_samples = int((LEFT + RIGHT)/FREQUENCY_STEP + 1)
    SAMPLES = int((LEFT + RIGHT)/FREQUENCY_STEP)

    # main's bandwidth: width of the amplitude peak at THRESHOLD_DB (dB) below
    # its maximum (core/resonance.py; the "legacy" estimator and the
    # _amplitude datalog)
    THRESHOLD_DB = 0.3

    # ---- filtering and fitting ----

    # Savitzky-Golay order of the polynomial fit (common for all)
    SG_order = 3

    # Order of the least-squares polynomial that estimates the baseline of the
    # full-span calibration sweep, subtracted before anything looks for a peak.
    # It was written as a literal 8 in seven places -- both baseline_coeffs, both
    # channels of the peak detection, and the offline viewer -- which is how a
    # viewer ends up correcting a baseline the instrument did not. Anything that
    # reproduces the measurement has to read it from here.
    BASELINE_POLY_ORDER = 8

    # Savitzky-Golay window size (samples, odd) for the amplitude
    SG_WINDOW_SIZE = 51

    # Savitzky-Golay window size for the voltage (impedance) chain; currently
    # not read by any module
    SG_WINDOW_SIZE_G = 51

    # ---- impedance analysis: phase fold ----

    # Threshold (deg) that discriminates the two phase regimes for the
    # exact-formula unfold. The AD8302 outputs |phase|: in air the true phase
    # crosses zero at resonance and the output is folded (minimum ~0-2 deg, must
    # be unfolded); in liquid it never crosses zero (minimum stays ~10-40 deg)
    # and the raw phase already is the signed one. See
    # ImpedanceChain._phase_offset_fold in processors/impedanceChain.py; used
    # when PHASE_FOLD_BY_PEAK_DEPTH is False.
    FOLD_THRESHOLD_DEG_G = 5.0

    # Deciding the phase fold from HOW CLOSE THE PHASE GETS TO ZERO,
    # instead of from the threshold above.
    #
    # ⚠️ The threshold tests min(r), and the model says min(r) = -delta at the
    # vertex: it measures the OFFSET, not whether the argument crossed zero.
    # The two coincide only while delta happens to be near zero.
    #
    # ⚠️ And delta is neither near zero nor constant. Measured in air on one
    # in-specification board, the phase baseline falls from 86.2 deg at the
    # fundamental to 57.8 deg at the 9th while delta ranges from -0.90 to
    # +6.67 deg: a threshold in absolute degrees is compared against a
    # reference that moves by 28 deg across one set of overtones.
    #
    # The replacement asks the physical question. The AD8302 maps 1.8 V to 0 deg
    # and 0.9 V to 90 deg; off resonance the C0 branch holds the reading near
    # 90 deg, and the sign of the phase flips where the reading reaches ZERO --
    # the peak of V_PHS, not 90 deg. So: does the peak actually get there?
    #
    #     depth = (baseline - min) / baseline
    #
    # one if the phase reaches 0 deg exactly, more if it overshoots (delta < 0).
    # ⚠️ Normalised by the sweep's OWN excursion, which is the point: an
    # absolute number of degrees is exactly what a change of electronics
    # invalidates.
    #
    # Measured: everything that folds -- five air overtones in specification and
    # the frozen water reference -- sits at 0.984 to 1.102. The documented
    # isopropanol minima of 12-44 deg project to 0.48 to 0.86.
    #
    # ⚠️ The threshold sits at 0.88 and not at the midpoint, on purpose. The
    # fold side is MEASURED and the no-fold side is PROJECTED from documented
    # minima whose files no longer exist, so the measured side gets the wider
    # margin.
    # ⚠️ Re-tune this once a damped-load dump exists -- it is the one number
    # here that a real "no fold" sweep could move.
    PHASE_FOLD_BY_PEAK_DEPTH = True
    PHASE_FOLD_DEPTH_MIN = 0.88

    # ...and the peak has to BE the resonance. ⚠️ Not pedantry: a sweep can
    # carry a spur visible in both channels, and a bare argmax could latch onto
    # it. Measured distance of the real peak from the conductance resonance:
    # 0.14 to 0.42 Gamma on every sweep available.
    PHASE_FOLD_PEAK_MAX_GAMMA = 5.0

    # ---- impedance analysis: phase offset ----

    # Re-log the offset only past this drift (deg). It must be LOOSER than the
    # estimator's own precision, which depends on how sharply the circle
    # residual bottoms out: measured valley width (within +10 % of the minimum)
    # is 1.25-1.75 deg where the locus is clean but 3.5-6.5 deg on overtones
    # whose residual floor is higher. A 1 deg threshold therefore reported
    # ordinary estimation noise as drift and flooded the console.
    PHASE_OFFSET_LOG_DEG = 3.0
    # DEVELOPMENT ONLY. True prints the per-overtone "Phase (overtone n): fold,
    # delta ..." line on the console (first sweep, every change of fold decision,
    # every drift past PHASE_OFFSET_LOG_DEG), with the circle residual and the B
    # jump computed for it. Off by default since 2026-10-01 (Marco: the terminal
    # was too verbose).
    LOG_PHASE_DIAGNOSTICS = False

    # ---- impedance analysis: windows and front-end constants ----

    # Live admittance-fit window (Tools > Impedance Fit) refresh period, ms.
    # The fits only re-run when a sweep actually completed, so this is just how
    # promptly the window notices - not how often it works.
    # (IMPEDANCE_FIT_POINTS, the decimation of the fits the window used to run
    # itself, went with them on 2026-09-16: the window fits nothing now.)
    IMPEDANCE_FIT_UPDATE_MS = 500

    # INPB attenuator R11/R19 (from the schematic). The ADC->V
    # conversion has to undo it, and the amount is NOT one clean decade:
    #   k = (R11 + R19)/R19 = 10.418838 = 20.3564 dB
    #   at the AD8302's 30 mV/dB that is 0.61069 V
    # The code used a hardcoded 0.600 V, which undoes exactly 20.000 dB = x10.000
    # and leaves 0.3564 dB uncompensated. That residue underestimates
    # M = |Z_q + R17| by 4.02 %, and the inversion amplifies the error by
    # (1 + R17/R_m) because R_q = M*cos(phi) - R17 is a difference of close
    # numbers at resonance: up to -22 % on R_m at the fundamental in air.
    #
    # Verified by a synthetic THRU (Z_q = 0.001 ohm through the full forward
    # model): M reads 50.199 ohm with 0.600 and 52.301 ohm with the value below,
    # against a true 52.30 ohm.
    #
    # Derived rather than hardcoded so the schematic values stay visible.
    # Resistances in ohm, V_MAG_DECADE_OFFSET in V.
    R11_ATT = 47.0
    R19_ATT = 4.99
    K_ATT = (R11_ATT + R19_ATT) / R19_ATT               # 10.418838
    V_MAG_DECADE_OFFSET = 20.0 * np.log10(K_ATT) * 0.030   # 0.61069 V

    # Live impedance panel: half-width of the plotted window, in units
    # of the half-bandwidth Gamma of the resonance being displayed.
    #
    # Why a window at all. In air Gamma is ~60-130 Hz while the sweep spans
    # +-6..12 kHz, i.e. +-50 to +-190 Gamma: all but a sliver of the sweep is
    # off-resonance and piles up in one spot of the locus, costing plotting time
    # and telling nothing. In a liquid Gamma grows to ~1-2.5 kHz, the sweep
    # covers only a few Gamma, and the far points are the ones acquired deepest
    # in the AD8302's dynamic-range corner (the whole isopropanol sweep sits at
    # -23 to -36 dB of divider ratio, against a specified +-30 dB): they are the
    # least trustworthy part of the measurement and they visibly distort the
    # circle. Clipping to a few Gamma keeps the informative arc in both regimes.
    #
    # 3.0 keeps roughly 300 deg of the locus for an ideal resonance. Lower it
    # (1.5-2) to trade coverage for robustness on heavily damped loads.
    IMPEDANCE_PANEL_BAND_GAMMA = 3.0

    # ------------------------------------------------------------------ #
    # THE PUBLISHED ESTIMATOR OF f_res AND GAMMA (2026-09-16)             #
    # ------------------------------------------------------------------ #
    # Three methods, chosen in the GUI's Measurement Setup before START
    # (2026-12-17, Marco; the drop-down lists them in this order):
    # "lorentzian" -- THE DEFAULT: the phase-shifted Lorentzian fitted to the
    #   exact G alone (core/lorentzian.py; Johannsmann, Sensors 2021, 21, 3490,
    #   eq. 3), with "argmax" as its fallback through the gate below. Measured
    #   on board 1920 in water and isopropanol, 2026-09-11..15: frequency AND
    #   half-bandwidth shifts on Kanazawa-Gordon within 8 % on overtones 3-9,
    #   where the maximum of G sits off the resonance by Gamma*tan(phi/2)
    #   (2-47 Hz in air, 170-700 Hz in liquid, a 20-30 % excess on the shifts).
    #   Datalog <ts>_multi.csv.
    # "argmax" -- the sample where G is maximum and the two-sided half-height
    #   width, as published before the fit existed; the fit does not run.
    #   Datalog <ts>_multi_max.csv.
    # "legacy" -- main's measurement: the maximum of the fitted amplitude and
    #   its -0.3 dB band; D = band / f_res in ppm (main's D since 2026-12-18).
    #   Datalog <ts>_multi_legacy.csv, no _amplitude file beside it.
    # The three datalogs are NOT comparable with each other. This value is the
    # default only, for a Worker built without a method: the acquisition
    # process is a separate process and receives the run's method at START.
    IMPEDANCE_ESTIMATOR = "lorentzian"

    # Fit window, in units of the half-height Gamma the process already has
    # (the same +-3 Gamma the impedance panel ships), and the cap on the number
    # of samples the solver sees: 300 give the same f_res, Gamma and phi as the
    # full 1 Hz grid to the hertz, at 11-16 ms per overtone instead of 17-53.
    PSL_BAND_GAMMA = 3.0
    PSL_MAX_POINTS = 300

    # ⚠️ THE FALLBACK GATE - three parameters that decide, sweep by sweep,
    # whether the published pair is the fit or the maximum of G. They are
    # PARAMETERS of the measurement, kept here in the open on purpose:
    #   PSL_RMS_MAX      residual of the fit over the range of G on the window.
    #                    Measured: 0.16-0.50 % in liquid, 1.0-2.6 % in air.
    #   PSL_PHI_MAX_DEG  |phi| of the rotation. Measured: 5-28 deg on board 1920.
    #   PSL_GAMMA_RATIO  fitted Gamma over the half-height Gamma. Measured 0.93-1.08.
    # Set at about ten times the measured spread so they reject a broken sweep
    # (flat G, a spur, a lost fold) and not a marginal one. Every rejection is
    # counted per overtone and written to the System Log with its reason; the
    # live fit window shows the counters and these limits beside the values.
    # Whoever changes the front end, the sweep window or the smoothing must
    # look at these three again - they are not facts of nature.
    PSL_RMS_MAX = 0.05
    PSL_PHI_MAX_DEG = 60.0
    PSL_GAMMA_RATIO = (0.3, 3.0)

    # ---- impedance analysis: saturation mask (display/fit only, OFF) ----

    # The AD8302 is specified over +-30 dB of input
    # ratio; below that the magnitude output compresses and the phase output
    # degrades with it, and both channels fail together. Samples acquired past
    # this floor are dropped from the spectra shipped to the impedance panel and
    # to the live fit window.
    #
    # It matters in liquid and almost nowhere else. Against R17 = 52.3 Ohm a
    # water-loaded crystal reads R1 = 0.6-3 kOhm, which puts the WHOLE sweep at
    # -23 to -36 dB with a resonance contrast of about 6 dB. On the 2026-07-28
    # water run 82 % of the 3rd overtone's sweep sits below this floor, and those
    # samples are the straight tail that pulls the locus out of round: the circle
    # residual goes 18.2 % -> 4.8 % of the radius when they are dropped. In air
    # the mask removes nothing below the 7th overtone.
    #
    # NOTE this is display/fit only. The logged resonance frequency and
    # half-bandwidth still come from the unmasked spectrum, because masking would
    # remove exactly the off-resonance samples that _half_bandwidth_G_exact uses
    # as its baseline - which is a separate defect, tracked in HANDOFF.
    #
    # -28 rather than the AD8302's nominal -30 because no single floor is good
    # everywhere and this is the one that fixes the case it was introduced for.
    # Measured circle residual / disagreement between the two Gamma estimators:
    #
    #   water, 3rd overtone   no mask 18.1 % / -5.5 %   -30 dB 10.3 % / -4.5 %
    #                         -28 dB   4.7 % / -0.6 %   -32 dB 13.4 % / +22.7 %
    #   air, 9th overtone     no mask  7.9 % / -2.9 %   -28 dB  5.8 % / +20.6 %
    #
    # So it costs something in air on the 9th overtone: 20 % of that band goes,
    # and with the tails gone FIT 2's background and FIT 1's rotation are less
    # constrained even though the residual improves. That cost falls on the
    # DIAGNOSTIC numbers only - hence the masked-percentage column in the fit
    # window, coloured to warn past 20 %.
    RATIO_DB_FLOOR = -28.0
    # ⚠️ OFF since 2026-07-28, by decision: at this floor the mask removes 35-63 %
    # of the band in water and 20 % on the 9th overtone in air. Throwing away half
    # the signal to make the circle rounder is the wrong trade, and how to select
    # the untrustworthy samples without that cost is an open question - the two
    # ideas the data suggests are (a) WEIGHT the samples by their expected error
    # instead of dropping them, and (b) mask only the circle fit, which needs a
    # clean arc, while leaving the Lorentzian the tails that pin its background.
    # The code and the measurements are kept so the study can resume from here.
    IMPEDANCE_PANEL_MASK_SATURATED = False
    # never ship fewer than this many samples: a degenerate curve is worse than a
    # distorted one
    IMPEDANCE_PANEL_MIN_POINTS = 64
    # majority-filter length for the mask. The threshold test flickers where the
    # ratio grazes the floor (up to 12 fragments with 1-4 sample holes on the
    # water run), and the mask is then applied as the interval between the
    # outermost survivors - the usable region is contiguous by physics.
    IMPEDANCE_PANEL_MASK_SMOOTH = 5

    # (IMPEDANCE_PANEL_SHOW_FIT and IMPEDANCE_PANEL_FIT_GAMMA, the Taubin circle
    # overlay of the admittance locus, were removed on 2026-09-16 with the locus
    # itself: the panel shows B(f) now. History in research/admittance-circle-fit/.)

    # ---- per-overtone sweep and filter table ----
    # Sweep span (L*/R*, Hz), Savitzky-Golay window and spline factor for each
    # overtone of a 5 MHz and a 10 MHz crystal, looked up by common/switcher.py
    # and processors/Multiscan.py. Every entry currently resolves to the common
    # LEFT / RIGHT / SG_WINDOW_SIZE / SPLINE_FACTOR above; the table is kept so
    # one overtone can be tuned on its own.

    # 5 MHz crystal
    L5_fundamental = LEFT
    R5_fundamental = RIGHT
    SG_window_size5_fundamental = SG_WINDOW_SIZE
    Spline_factor5_fundamental = SPLINE_FACTOR

    L5_3th_overtone = LEFT
    R5_3th_overtone = RIGHT
    SG_window_size5_3th_overtone = SG_WINDOW_SIZE
    Spline_factor5_3th_overtone = SPLINE_FACTOR

    L5_5th_overtone = LEFT
    R5_5th_overtone = RIGHT
    SG_window_size5_5th_overtone = SG_WINDOW_SIZE
    Spline_factor5_5th_overtone = SPLINE_FACTOR

    L5_7th_overtone = LEFT
    R5_7th_overtone = RIGHT
    SG_window_size5_7th_overtone = SG_WINDOW_SIZE
    Spline_factor5_7th_overtone = SPLINE_FACTOR

    L5_9th_overtone = LEFT
    R5_9th_overtone = RIGHT
    SG_window_size5_9th_overtone = SG_WINDOW_SIZE
    Spline_factor5_9th_overtone = SPLINE_FACTOR

    # 10 MHz crystal (fundamental, 3rd and 5th overtone)
    L10_fundamental = LEFT
    R10_fundamental = RIGHT
    SG_window_size10_fundamental = SG_WINDOW_SIZE
    Spline_factor10_fundamental = SPLINE_FACTOR

    L10_3th_overtone = LEFT
    R10_3th_overtone = RIGHT
    SG_window_size10_3th_overtone = SG_WINDOW_SIZE
    Spline_factor10_3th_overtone = SPLINE_FACTOR

    L10_5th_overtone = LEFT
    R10_5th_overtone = RIGHT
    SG_window_size10_5th_overtone = SG_WINDOW_SIZE
    Spline_factor10_5th_overtone = SPLINE_FACTOR

    # ---- serial port ----
    serial_default_speed = 115200
    serial_default_overtone = None
    serial_default_QCS = "@10MHz"

    # pyserial timeouts, in SECONDS (2026-12-18).
    # Read 0 = non-blocking: every read in this code is read(inWaiting()), and
    # every deadline is an application one (TIME_ELAPSED_TIMEOUT, the
    # SERIAL_* windows below), so a blocking read timeout never engaged --
    # measured on the board (serial_timeout_probe.py, audit harness): 15 sweeps
    # of 2001 points each with 4 s, 4 ms and 0, max read 0.16 ms, 0 short reads,
    # same bytes per sweep. The old value (4.0, named _ms) was 4 s.
    # Write 0.5 s: the longest write measured is 0.25 ms; a board that stops
    # taking data now raises SerialTimeoutException after 0.5 s (caught by the
    # callers) instead of blocking. ⚠️ The old code set `writetimeout`, which is
    # not a pyserial attribute: the write timeout was never applied (None =
    # block forever).
    serial_read_timeout_s = 0
    serial_write_timeout_s = 0.5

    # s; the acquisition loop gives up waiting for the end of a sweep after
    # this long, so a silent board cannot block it forever
    TIME_ELAPSED_TIMEOUT = 4.0

    # s; pause after writing a command to the board
    WRITE_SERIAL_WAIT = 0.1

    # 2026-12-11 serial link on macOS 27 (common/serialLink.py): a sweep that has
    # gone this long without a byte gets one empty line, which releases data the
    # host driver is holding; the board streams ~230 KB/s, so 0.5 s of silence
    # inside a sweep is otherwise rare, and a kick then is harmless
    SERIAL_STALL_KICK_S = 0.5
    # resync: the port counts as quiet after this long without a byte ...
    SERIAL_QUIET_S = 0.3
    # ... and draining gives up after this long (a 18 001-point sweep is ~1.3 s)
    SERIAL_DRAIN_CAP_S = 6.0
    # deadline for a one-line reply such as the TEC current to 'A'
    SERIAL_REPLY_TIMEOUT_S = 0.5

    # s; short pause after the end-of-sweep marker ('s') is read, before the
    # acquisition loop moves on (Multiscan and Single respectively)
    SLEEP_EOM_MULTISCAN = 0.05
    SLEEP_EOM_SINGLE    = 0.2

    # ---- log ----
    log_export_path = "logged_data"
    log_filename = "openqcm-next.log"
    # size (bytes) at which the log rolls over to openqcm-next.log.1, .2, ... and
    # how many of those are kept (common/logger.py). With 0 it never rolls over.
    log_max_bytes = 1000000
    log_backup_count = 3
    log_default_console_log = False

    # ---- files: datalog, sweep dumps, calibration, peak frequencies ----

    # path separator for the paths composed below
    if Architecture.get_os() in {OSType.macosx, OSType.linux}:
        slash = "/"

    elif Architecture.get_os() is OSType.windows:
        slash = "\\"
    else:
        slash = "/"

    csv_default_prefix = "%Y-%m-%d_%H-%M-%S" # datalog timestamp: YYYY-MM-DD_hh-mm-ss
    csv_extension = "csv"
    txt_extension = "txt"
    csv_export_path = "logged_data"

    # ⚠️ TEST TOOL, this branch only. While the impedance analysis is under test
    # the multiscan datalog is written twice per row: the datalog of the chosen
    # estimator (see IMPEDANCE_ESTIMATOR) and, beside it,
    # `<ts>_multi[_max]_amplitude.csv` with exactly main's quantities
    # (Frequency = max of the fitted amplitude, Dissipation = width at -0.3 dB
    # below it / Frequency, ppm -- band/1e6 before 2026-12-18), same sweep,
    # same instant, main's header. Not written for a "legacy" run, whose
    # datalog already holds main's pair (Worker._amplitude_datalog_on). The two Dissipation columns are
    # different physical quantities: see docs/impedance-analysis/
    # datalog-quantities-2026-09-10.md before comparing them. Set False to
    # write the impedance file alone.
    DATALOG_AMPLITUDE_TOO = True

    # folder of the raw sweep dumps (development data, see dev_sweep_dump)
    sweep_export_path = "sweep_data"

    # Raw sweep dump to sweep_export_path: a development tool, off in release.
    # Nothing reads these files except the older "Raw Data (from sweep files)"
    # viewer, which is hidden while this is off; the live Raw Data View works
    # from memory and is unaffected. Override for one session without editing
    # anything: OPENQCM_SWEEP_DUMP=1 python3 run.py
    dev_sweep_dump = False

    # No datalog name is composed here: a name built in the class body carries
    # the time the module was imported, not the time START was pressed. The
    # acquisition composes it in Worker.start() from csv_default_prefix.
    csv_sweeps_filename = "sweep"

    # Peak Detection full-span scan, WRITTEN per crystal (@5MHz / @10MHz)
    # into the openQCM/ folder
    csv_calibration_filename    = "Calibration_5MHz"
    csv_calibration_filename10  = "Calibration_10MHz"
    csv_calibration_export_path = "openQCM"

    # the same scan files READ back for the baseline correction
    csv_calibration_path   = "{}{}{}.{}".format(csv_calibration_export_path,slash,csv_calibration_filename,txt_extension)
    csv_calibration_path10 = "{}{}{}.{}".format(csv_calibration_export_path,slash,csv_calibration_filename10,txt_extension)

    # resonance frequencies of the fundamental and overtones found by Peak
    # Detection (READ and WRITE, one file for both crystals)
    csv_peakfrequencies_filename   = "PeakFrequencies"
    cvs_peakfrequencies_path    = "{}{}{}.{}".format(csv_calibration_export_path,slash,csv_peakfrequencies_filename,txt_extension)

    # current resonance frequencies, updated while measuring
    csv_peakfrequencies_RT_filename   = "PeakFrequenciesRT"
    cvs_peakfrequencies_RT_path    = "{}{}{}.{}".format(csv_calibration_export_path, slash, csv_peakfrequencies_RT_filename, txt_extension)

    # openQCM/config.txt: manual sweep start/stop frequencies
    manual_frequencies_filename = "config"
    manual_frequencies_path = "{}{}{}.{}".format(csv_calibration_export_path,slash,manual_frequencies_filename,txt_extension)

    # ---- Peak Detection (calibration) sweep ----

    # full span in Hz: 1-51 MHz
    calibration_frequency_start =  1000000
    calibration_frequency_stop  = 51000000

    # the span is acquired in calib_sections sections of calib_fRange Hz each
    calib_fRange = 5000000
    calib_sections = 10

    # step in Hz
    calib_fStep = 500
    calibration_fStep = calib_fStep

    # samples per section (10 001)
    calib_samples = int((calib_fRange / calib_fStep) + 1)

    # whole scan: 100 001 samples and their frequency axis (Hz)
    calibration_default_samples = int( (calib_samples - 1) * calib_sections) + 1
    calibration_readFREQ  = np.arange(calibration_default_samples) * (calib_fStep) + calibration_frequency_start

    # ---- robust average ----

    # Anti-outlier robust averaging of the raw circular buffer, which
    # replaced the old Savitzky-Golay + np.average, a linear filter with no
    # outlier rejection.
    # Consumed by core/averaging.py, not by scipy.stats.trim_mean: the proportion
    # governs how much is cut per tail on a large buffer, but with a floor of one
    # sample and a ceiling of (N-1)//2. scipy's int(proportiontocut * N) is zero
    # for any N below ten, which made the rejection an accident of
    # `environment == 10` rather than a property of the average. The name is kept
    # because it is read in six places and the value is unchanged.
    trim_mean_proportiontocut = 0.10


# ---- plot axes ----

def format_elapsed_seconds(t):
    """Elapsed seconds as SS / M:SS / H:MM:SS. Negative values clamp to zero.

    The one definition of the format. Datalog View reads it too: it holds the
    same run in relative seconds, and a reader who has just seen 5:00 on the
    instrument should not have to translate 0:05:00 there.
    """
    if t < 0:
        t = 0
    if t >= 3600:
        return "{}:{:02d}:{:02d}".format(int(t // 3600), int((t % 3600) // 60), int(t % 60))
    if t >= 60:
        return "{}:{:02d}".format(int(t // 60), int(t % 60))
    return "{}".format(int(t))


# Ported from openQCM Q-1 v3.0, which replaced the seconds axis with
# this one. The plotted x values stay epoch microseconds; only the tick labels
# are relative, so nothing about the buffers or the datalog moves.
class ElapsedTimeAxis(AxisItem):
    """
    Format elapsed time relative to a start reference as SS / M:SS / H:MM:SS.

    The reference is latched once with `set_start_time(value)`, in the same
    unit as the plotted values (epoch microseconds), and cleared with
    `reset_start_time()` when a new acquisition starts. While it is unset the
    axis draws **empty** labels: the alternative is to print the epoch, which
    is what the previous seconds axis did for the whole warm-up.
    """

    # plotted x values are in microseconds
    TS_MULT_us = 1e6

    def __init__(self, *args, **kwargs):
        """Same arguments as pyqtgraph.AxisItem; starts with no reference."""
        super(ElapsedTimeAxis, self).__init__(*args, **kwargs)
        self._start_time = None

    def tickStrings(self, values, scale, spacing):
        """pyqtgraph hook: one label per tick value (epoch us -> elapsed
        time). Empty labels while no reference is set or on any error."""
        try:
            if not len(values):
                return []
            if self._start_time is None:
                return [''] * len(values)

            return [format_elapsed_seconds(
                        (float(v) - float(self._start_time)) / self.TS_MULT_us)
                    for v in values]
        except Exception:
            return [''] * len(values)

    def set_start_time(self, start_time):
        """Latch the reference once, ignoring None and NaN."""
        if self._start_time is None and start_time is not None:
            try:
                val = float(start_time)
                if not np.isnan(val):
                    self._start_time = val
            except (ValueError, TypeError):
                pass

    def reset_start_time(self):
        """Clear the reference so the next acquisition latches its own."""
        self._start_time = None


class NonScientificAxis(AxisItem):
    """Axis that labels ticks in plain fixed-point notation instead of
    pyqtgraph's scientific (SI-prefixed) notation."""

    # decimals never go past this, whatever the zoom
    MAX_DECIMALS = 6

    def __init__(self, *args, **kwargs):
        """Same arguments as pyqtgraph.AxisItem."""
        super(NonScientificAxis, self).__init__(*args, **kwargs)

    def tickStrings(self, values, scale, spacing):
        """pyqtgraph hook: fixed-point labels with as many decimals as the
        tick spacing needs -- none from a spacing of 1 up, so absolute
        frequencies read as before.

        ⚠️ It used to truncate every tick to int: with a reference set the
        frequency shifts are often below 1 Hz, and every tick read "0"
        (bench, 2026-12-21: range -0.65..0.13 Hz, eight ticks labelled 0).
        """
        step = abs(spacing * scale)
        places = 0
        if 0 < step < 1:
            places = min(self.MAX_DECIMALS, int(np.ceil(-np.log10(step) - 1e-9)))
        labels = []
        for value in values:
            text = "{:.{}f}".format(value * scale, places)
            if float(text) == 0:
                text = text.lstrip("-")       # no "-0" / "-0.0"
            labels.append(text)
        return labels
