from enum import Enum
import numpy as np
from pyqtgraph import AxisItem

from openQCM.common.architecture import Architecture,OSType

###############################################################################    
# Enum for the types of sources. Indices MUST match app_sources constant
###############################################################################
class SourceType(Enum):
    # TODO the magic redefine the source type order 
    serial = 1
    calibration = 0
    multiscan = 2
    

###############################################################################
# Specifies the minimal Python version required
###############################################################################
class MinimalPython:
    major = 3
    minor = 2
    release = 0    
 
  
###############################################################################    
# Common constants and parameters for the application.
###############################################################################
class Constants:
    
    ##########################
    # Application Parameters #
    ##########################
    app_title = "openQCM Next Python SW"
    # VER 0.1.5
    # app version is the string checked for software update 
    app_version = '0.1.5'
    app_sources = ["Peak Detection", "Single Measurement", "Multiscan Measurement"]#, "Socket Client"]
    app_encoding = "utf-8"
    
    # VER 0.1.5 Firmware version compatible with the current application
    # check for more information the arduino source code attached
    # 0.1.5e (2026-12-22): the DDS tuning word is computed in 64-bit integers;
    # 0.1.5d and earlier kept it in a float, and the output frequency sat on a
    # grid of 0.47 Hz (5 MHz) to 3.73 Hz (35 and 45 MHz) instead of 1 Hz steps.
    # VER 0.1.5d (2026-10-02) the sweep-average sums are reset at every point;
    # 0.1.5c and earlier carried 1/500 of the previous point (+0.2 %).
    FW_VERSION = '0.1.5e'
    # VER 0.1.6G-ADAPTIVE (branch impedance-analysis-sweep-adaptive, 2026-10-25):
    # 0.1.5e plus the segmented sweep 'Z' the adaptive sweep needs (firmware/
    # openQCM_Next_py_0.1.5e_SEG_teensy; the no-TEC bench variant reports
    # '0.1.5e-SEG-TEST'). Everything else is 0.1.5e, so the standard sweep runs
    # on either; the adaptive one only on a firmware that has 'Z' (checked by the
    # acquisition process at START, see core/adaptive.py).
    FW_VERSION = '0.1.5e-SEG'
    FW_SEGMENTED_TAG = '-SEG'

    # VER 0.1.5c the board sweeps once per command and reads serial only at the
    # top of its loop, so a sweep runs to completion whatever the host does.
    # Measured on this instrument: about 1.8 s per overtone, acquisition and
    # processing together. Before asking the board anything the GUI waits for
    # the line to fall silent for serial_quiet_ms, giving up after
    # serial_quiet_timeout_s -- generous against 1.8 s, and short enough that a
    # genuinely stuck board is reported as busy rather than waited on.
    serial_quiet_ms = 250
    serial_quiet_timeout_s = 6.0
    # 'Q' ends a sweep in progress (firmware 0.1.5c and later)
    serial_stop_sweep = b'Q\n'

    ##########################################################################
    # ⚠️ DEV ONLY -- SET accept_test_firmware = False BEFORE A PRODUCTION     #
    # BUILD. The no-TEC prototype board runs the TEST firmware, which reports #
    # '<FW_VERSION>-TEST'. The version check is exact string equality, so     #
    # without this the prototype raises the firmware-update warning on every  #
    # connect. The variant answers every command the production firmware      #
    # does -- the suffix says which board is on the bench, not that the       #
    # protocol is older. A shipped instrument must not accept it silently.    #
    ##########################################################################
    FW_VERSION_TEST_SUFFIX = '-TEST'
    accept_test_firmware = True
    
    ###################
    # PLOT parameters #
    ###################
    
    # TODO DEV SWEEP1HZ change the plot update to 200 mss at least
    
# =============================================================================
#     plot_update_ms = 100
# =============================================================================
    
    # VER 0.1.4
    # change plot update time to 250 ms general improvement of overall software timing
# =============================================================================
#     plot_update_ms = 250
# =============================================================================
    
    # VER 0.1.6 # define the frequency step size fo the sweep plot 
    FREQ_STEP_PLOT = 10
    
    # VER 0.1.6_TEST TODO check the update clock to 50 msec
    # decrease update plot to 50 msec 
    plot_update_ms = 50 # 50

    # VER 0.1.6 development: keep the observable plots (frequency, dissipation,
    # temperature) in autorange. When False, the per-update forced (padded)
    # Y-range is skipped so PyQtGraph autoscales tight to the data; set True and
    # tune the paddings (y_f_range / y_d_range / y_t_range in ui/mainWindow.py)
    # for distribution builds, where a wider fixed range avoids over-emphasising
    # small signal variations.
    plot_force_yrange = False

    # VER 0.1.6G ⚠️ TEMPORARY, restore True when the vertical axis is settled.
    # False leaves the frequency and dissipation panels alone after every sweep.
    # It is not the same switch as plot_force_yrange above: with that one False,
    # _set_yrange_forced still called enableAutoRange on EVERY update, so a
    # vertical zoom or pan survived exactly one sweep before snapping back --
    # the axis was not locked to a range, it was locked to the data. This skips
    # the call entirely for those two panels, and pyqtgraph then turns autorange
    # off by itself the moment the user drags, which is what makes a manual zoom
    # stick. AUTO in Plot Controls brings the automatic framing back.
    plot_reassert_yrange_freq_diss = False
    
# =============================================================================
#     plot_line_width = 1.2
# =============================================================================
    # VER 0.1.6_TEST change the line width, you can set width > 1 px withot slowing down the GUI
    # 
    plot_line_width = 2
    
    # plot_color_multi = ['r', 'g', 'b']
    # TODO 5M 
    #plot_color_multi = ['r', 'g', 'b', 'y', 'k'] 
    # ['#dc9c00','#d16f2c','#c94923', '#c32b18', '#830913']
    # ['#DF0101','#FFBF00','#01DF01', '#01A9DB', '#7401DF'] 
    
    # VER 0.1.6 change the multiplot colour a "kind of blue" in RGB 
    
    # plot_color_multi = ['#DF0101','#3C3C3C','#01DF01', '#01A9DB', '#7401DF']
    
    
    # plot_color_multi = [(0, 0, 255), (70, 130, 255), (135, 206, 250), (173, 216, 230), (240, 248, 255)]
    
    # plot_color_multi = [(0, 0, 255), (70, 99, 255), (122, 160, 255), (173, 182, 255), (255, 228, 255)]

    # Frequency curves. The first three are the identity blues and are untouched;
    # the last two were pulled down in luminance (205 -> 184, 241 -> 211) because
    # the light plot panel is the interface grey at 244 and #BFFFFF sat 3 points
    # from it: F9 read by its cyan tint alone, and on the instrument it was barely
    # there. 211 is the same ceiling the dissipation ramp uses, so both series now
    # clear the panel by 33.
    plot_color_multi = [
    (0, 0, 255),      # Blu puro                      Y= 18
    (0, 127, 255),    # Blu medio-azzurro             Y=109
    (0, 191, 255),    # Azzurro brillante             Y=155
    (96, 204, 239),   # #60CCEF, azzurro chiaro       Y=184
    (146, 228, 235)   # #92E4EB, ciano chiaro         Y=211
    ]

    # VER 0.1.6G hex palette for the conductance plots (matplotlib, not pyqtgraph)
    plot_color_multi_g =  ['#0000FF', '#4663FF', '#7AA0FF', '#ADB6FF', '#FFE4FF']
                         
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
    
    overtone_dummy = [0, 1, 2, 3, 4]
    
    # VER 0.1.6 change the background plot color
    # white 
    # plot_background_color = "w"
    # black
    # plot_background_color = "k"
    
    # VER 0.1.6_TEST chage the background color to dark 
    plot_background_color = (25, 25, 25)
    
    # samples of data ring buffer 
    # VER 0.1.4 reduce ring buffer size to 10 samples
# =============================================================================
#     environment = 50
# =============================================================================
    
    # VER 0.1.6 temporary 4 samples for saving time in dev mode
# =============================================================================
#     environment = 10 # 4 samples in developemtn mode just for saving time chenage
# =============================================================================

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
    
    # VER 0.1.6 reduce the real-time chart history length to 8192 samples 
    ring_buffer_samples = 8192 # 16384
    
    PID_default_settings = ["Default #0 (Factory)", "Default #1"]
    
    # default factory #0 and default openQCM #1 list element
    cycling_time_setting  = [50, 50]
    P_share_setting  = [1000, 500]
    I_share_setting  = [200, 50]
    D_share_setting  = [100, 300]
    
    # set temperature default parameter
    Temperature_Set_Value = 25.00
    # set PID default parameter 
    cycling_time_default = cycling_time_setting[1]
    P_share_default = P_share_setting[1]
    I_share_default = I_share_setting[1]
    D_share_default = D_share_setting[1]
    # boolean variable temperature setting 
    PID_boolean_default = 0 
    # boolean control temperature setting 
    CTRL_boolean_default = 0
    
    # VER 0.1.4 init the sampling time list
    SAMPLING_TIME_LIST = ["Default", "10", "30", "60"]
    SAMPLING_TIME_LIST_DEFAULT_INDEX = 0
    
    # VER 0.1.4
    # define and init TEC status control variable
    # -------------------------------------------
    # temperature control active, temperature is out of range, electric current is null
    STATUS_CONTROL_ACTIVE_LOW_CURRENT_NULL = -1
    
    # temperature control NOT active 
    STATUS_CONTROL_NOT_ACTIVE = 0
    
    # temperature control active, temperature is out of range, electric current is NOT null
    STATUS_CONTROL_ACTIVE_LOW_CURRENT_NOT_NULL = 1
    
    # temperature control active and temperature in range
    STATUS_CONTROL_ACTIVE_HIGH = 2
    
    # VER 0.1.5
    # init MTD415T error register list, 
    # as in paragraph 6.3 Error Register and Safety Bitmask, MTD415T Data Sheet Rev. 1.2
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
    
    
     
    ####################
    #  SAMPLES NUMBER  #
    ####################
    
    # VER 0.1.4
    # change the sweep parameters to 12 KHz left range and 6 KHz right range 
    # for a total range fo frequency sweep = 18 KHz
    LEFT = 12000
# =============================================================================
#     RIGHT = 6000
# =============================================================================
    # VER 0.1.4 increase sweep right range, because the sweep box is now center on the peak of the resonance curve     
    RIGHT = 6000
    
    # VER 0.1.3 
    # change the spline factor for a better smoothing of the raw amplitude signal 
    # SPLINE_FACTOR = 0.1     # VER 0.1.3 TODO spline factor depends on the number of sample SAMPLES = int((LEFT + RIGHT)/FREQUENCY_STEP)

    # VER 0.1.4 increase spline factor for smoothing with 1 Hz sampling frequency   
    SPLINE_FACTOR = 1
    # VER 0.1.4 find the best spline factor 
    
    # VER 0.1.6G reduce spline factor for smoothing voltage output
    SPLINE_FACTOR_G = 0.001
        
# =============================================================================
#     argument_default_samples = 501#1001
#     SAMPLES = 500 
# =============================================================================
        
    # VER 0.2 BETA TODO
    # change the number of data points so that you have a frequency sweep step of 1 HZ 
# =============================================================================
#     argument_default_samples = int((LEFT + RIGHT)/1 + 1)
#     SAMPLES = int((LEFT + RIGHT)/1)
# =============================================================================
    
    # VER 0.1.3 change the number of data points so that you have a frequency sweep step of 50 Hz
    # FREQUENCY_STEP = 50 
    
    # VER 0.1.4 decrease the frequency sampling rate to 1 Hz  
    # change frequency step to change the frequency sampling rate and the sweep data points accordingly
    FREQUENCY_STEP = 1
    argument_default_samples = int((LEFT + RIGHT)/FREQUENCY_STEP + 1)
    SAMPLES = int((LEFT + RIGHT)/FREQUENCY_STEP)
    
    # VER 0.1.4 define the threshold in dB for the bandwidth calculation 
    THRESHOLD_DB = 0.3
    
    ###########################
    # Ring Buffers Parameters #
    ###########################
   
    
    ####################################
    # FILTERING and FITTING parameters #
    ####################################
    # Notes:
    # left and right frequencies in the area of the resonance frequency
    # Savitzky-Golay size of the data window 
    # Savitzky-Golay order of the polynomial fit
    # Number of spline points: same as the frequency band +1 (es.5001)
    # Spline smoothing factor
    
    # Savitzky-Golay order of the polynomial fit (common for all)
    SG_order = 3

    # Order of the least-squares polynomial that estimates the baseline of the
    # full-span calibration sweep, subtracted before anything looks for a peak.
    # It was written as a literal 8 in seven places -- both baseline_coeffs, both
    # channels of the peak detection, and the offline viewer -- which is how a
    # viewer ends up correcting a baseline the instrument did not. Anything that
    # reproduces the measurement has to read it from here.
    BASELINE_POLY_ORDER = 8
    
    # VER 0.1.4 TODO
    # Savitzky-Golay window size definition 
    SG_WINDOW_SIZE = 51
    
    # VER 0.1.6G reduce the  Savitzky-Golay window sizefor voltage output
    SG_WINDOW_SIZE_G = 51

    # VER 0.1.6G threshold (deg) that discriminates the two phase regimes for the
    # exact-formula unfold. The AD8302 outputs |phase|: in air the true phase
    # crosses zero at resonance and the output is folded (minimum ~0-2 deg, must
    # be unfolded); in liquid it never crosses zero (minimum stays ~10-40 deg)
    # and the raw phase already is the signed one. See
    # MultiscanProcess._phase_signed and sweep_data/plot_conductance.py.
    FOLD_THRESHOLD_DEG_G = 5.0

    # VER 0.1.6G Deciding the phase fold from HOW CLOSE THE PHASE GETS TO ZERO,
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

    # VER 0.1.6G global phase offset of the AD8302 phase channel. The detector
    # reads r(f) = |phi_true(f)| - delta with delta a per-overtone constant of
    # ~7-25 deg on this instrument (board + cable phase + detector offset). It is
    # estimated at runtime by requiring the admittance locus to be a circle,
    # which the Butterworth-Van Dyke model guarantees it is - see
    # MultiscanProcess._phase_offset_deg. These bounds bracket the search; the
    # rms guard rejects an estimate whose best circle is still too poor to trust,
    # in which case no correction is applied.
    PHASE_OFFSET_MIN_DEG = -5.0
    PHASE_OFFSET_MAX_DEG = 30.0
    # accept the estimate only when the corrected locus really is a circle:
    # 5 % of the radius passes every air dataset (0.75-2.1 % measured) and
    # rejects the damped-liquid overtones where the search saturates and the
    # residual stays at 7-8 %. On rejection no correction is applied, which
    # leaves the previously validated liquid behaviour untouched.
    PHASE_OFFSET_MAX_RMS = 0.05
    # Re-log the offset only past this drift. It must be LOOSER than the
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

    # VER 0.1.6G live admittance-fit window (Tools > Impedance Fit).
    # Refresh period: the fits only re-run when a sweep actually completed, so
    # this is just how promptly the window notices - not how often it works.
    IMPEDANCE_FIT_UPDATE_MS = 500
    # (IMPEDANCE_FIT_POINTS, the decimation of the fits the window used to run
    # itself, went with them on 2026-09-16: the window fits nothing now.)

    # VER 0.1.6G INPB attenuator R11/R19 (from the schematic). The ADC->V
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
    R11_ATT = 47.0
    R19_ATT = 4.99
    K_ATT = (R11_ATT + R19_ATT) / R19_ATT               # 10.418838
    V_MAG_DECADE_OFFSET = 20.0 * np.log10(K_ATT) * 0.030   # 0.61069 V

    # VER 0.1.6G live impedance panel: half-width of the plotted window, in units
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
    # VER 0.1.6G THE PUBLISHED ESTIMATOR OF f_res AND GAMMA (2026-09-16)  #
    # ------------------------------------------------------------------ #
    # "argmax" -- THE STANDARD (Marco, 2026-09-16): the sample where G is
    #   maximum and the two-sided half-height width, exactly as published
    #   before the fit existed. The fit does not run at all in this mode.
    # "lorentzian" -- EXPERIMENTAL: the phase-shifted Lorentzian fitted to the
    #   exact G alone (core/lorentzian.py; Johannsmann, Sensors 2021, 21, 3490,
    #   eq. 3), with "argmax" as its fallback through the gate below. Measured
    #   on board 1920 in water and isopropanol, 2026-09-11..15: frequency AND
    #   half-bandwidth shifts on Kanazawa-Gordon within 8 % on overtones 3-9,
    #   where the maximum of G sits off the resonance by Gamma*tan(phi/2)
    #   (2-47 Hz in air, 170-700 Hz in liquid, a 20-30 % excess on the shifts).
    # This value is the DEFAULT only: the run's mode is chosen in the GUI's
    # Measurement Setup before START (the "Experimental: phase-shifted
    # Lorentzian fit" box) and handed to the acquisition process, which is a
    # separate process and does not see the GUI's constants. A run in the
    # experimental mode writes <ts>_multi_lorentzian.csv instead of
    # <ts>_multi.csv: the two are NOT comparable (the frequency differs by
    # +2..+47 Hz in air and +170..+700 Hz in liquid).
    IMPEDANCE_ESTIMATOR = "argmax"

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

    ##########################################################################
    # ADAPTIVE SWEEP (experimental, branch impedance-analysis-sweep-adaptive)  #
    ##########################################################################
    # Measured on a bench board in air (openQCM Lab, 2026-10-24): the 1 Hz
    # sweep, 83 us a point (12 kHz/s), is fast against the crystal's decay time
    # tau = 1/(2 pi Gamma) (4 ms on the fundamental in air), so the resonance
    # lags behind it: swept up, f reads ~25 Hz high and Gamma up to 18 % wide on
    # the fundamental (down: as much low and narrow); swept slowly, up and down
    # agree. The lag scales with rate / (2 pi Gamma^2). After one full sweep that
    # locates the resonance (never published), each adaptive sweep goes:
    #   1. coarse points over the rest of the -LEFT/+RIGHT window, for the two
    #      baselines (the phase far from the resonance, G at the low end);
    #   2. a lead-in of ADAPTIVE_LEAD_TAU decay times below the fine zone;
    #   3. the fine zone, +-ADAPTIVE_FINE_GAMMA Gamma, up and straight back down
    #      at ADAPTIVE_RATE_K * 2 pi Gamma^2 Hz/s (the firmware's per-segment
    #      dwell slows it down);
    #   4. each pass through the chain of elaborate_multi (SG, spline, fold, exact
    #      G, maximum, half height, fit); f and Gamma the means of the two passes
    #      (the lag cancels).
    # Validated on the bench board in air against a quasi-static sweep: f within
    # 1 Hz and Gamma within 0.3 % on the fundamental, 3rd and 5th; 0.3-0.6 s a
    # sweep instead of 1.6 s. See docs/impedance-analysis/ADAPTIVE_SWEEP.md.
    ADAPTIVE_FINE_GAMMA = 4.0      # fine zone: +-4 Gamma of the last resonance (the fit takes +-3) ...
    ADAPTIVE_FINE_MIN_HZ = 100     # ... and at least +-100 Hz
    ADAPTIVE_POINTS_PER_GAMMA = 40 # fine step Gamma/40 (in liquid), at least FREQUENCY_STEP
    ADAPTIVE_RATE_K = 0.125        # fine-zone sweep rate in units of 2 pi Gamma^2 (the 1 Hz sweep is ~1.6
                                   # on the fundamental in air); measured up+down: f within 1 Hz, Gamma 0.3 %
    ADAPTIVE_LEAD_TAU = 3.0        # lead-in before the fine zone, in decay times
    # The first point of the sweep waits this many decay times before it is read
    # (branch only, 2026-10-25, not in openQCM Lab). The sweep before ended in the
    # fine zone and the DDS stayed there, driving the crystal near its resonance:
    # at the jump to the window's low end it rings on at f_s for a few tau, and the
    # first coarse points, G's baseline, read it. In multiscan another overtone
    # comes in between and nothing happens; with one overtone, or a relocation,
    # the simulated board (tests/test_adaptive.py) puts G's baseline 2 mS off and
    # Gamma 3 % wide. 3 tau: 12 ms on the fundamental in air.
    ADAPTIVE_SETTLE_TAU = 3.0
    ADAPTIVE_COARSE_STEP = 100     # Hz, over the rest of the window
    ADAPTIVE_EDGE_GAMMA = 2.0      # the resonance within 2 Gamma of the fine zone's edge: lost
    ADAPTIVE_PHASE_BASE_HZ = 1000  # coarse points this close to either end of the window: the phase baseline
    ADAPTIVE_G_BASE_HZ = 500       # ... to its low end: G's baseline
    ADAPTIVE_POINT_US = 83.4       # one point of the sweep without dwell (18 001 in 1.50 s)
    ADAPTIVE_DWELL_MAX_US = 100000 # the Z command's limit per point (firmware: ERR_SEG beyond it); a line
                                   # narrower than that allows (Gamma below ~3.5 Hz at 1 Hz steps) goes faster than K
    # A moving resonance (a film growing, vapour condensing): the fine zone goes
    # where the resonance will be, from its speed over the last two adaptive
    # sweeps, widened by ADAPTIVE_PREDICT_MARGIN of the predicted move. A sweep
    # that still loses it is not thrown away: its coarse points cover the window,
    # so the peak of G is found there and the fine zone swept again around it at
    # once, up to ADAPTIVE_RELOCATE times; only then a full sweep.
    ADAPTIVE_PREDICT_MARGIN = 0.5
    ADAPTIVE_PREDICT_MAX_HZ = 3000 # a prediction moving the zone further than this is not trusted
    ADAPTIVE_RELOCATE = 2
    # Readings: no running mean. Each datalog row is the cycle's own sweep of each
    # overtone (a block of one; the trimmed mean of the last `environment` sweeps
    # smeared every step of the signal over them), after ADAPTIVE_WARMUP cycles:
    # the first locates every overtone with a full sweep, the second learns how
    # fast each resonance moves.
    ADAPTIVE_WARMUP = 2

    # VER 0.1.6G saturation mask. The AD8302 is specified over +-30 dB of input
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
    
# =============================================================================
#     #--------------
#     # 5MHz 
#     #--------------
#     # left and right frequencies
#     L5_fundamental = 18000
#     R5_fundamental = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size5_fundamental = 9
#     # Spline smoothing factor
#     Spline_factor5_fundamental = 0.05
#     
#     # left and right frequencies
#     L5_3th_overtone = 18000
#     R5_3th_overtone = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size5_3th_overtone = 11
#     # Spline smoothing factor
#     Spline_factor5_3th_overtone = 0.01
#     
#     # left and right frequencies
#     L5_5th_overtone = 18000
#     R5_5th_overtone = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size5_5th_overtone = 11
#     # Spline smoothing factor
#     Spline_factor5_5th_overtone = 0.01
#     
#     # VER 0.1.2
#     # change the sweep range same sweep range for all overtones
#     
#     # left and right frequencies
# # =============================================================================
# #     L5_7th_overtone = 50000
# #     R5_7th_overtone = 7000
# #     # Savitzky-Golay size of the data window 
# #     SG_window_size5_7th_overtone = 33
# #     # Spline smoothing factor
# #     Spline_factor5_7th_overtone = 0.01
# # =============================================================================
#     L5_7th_overtone = 18000
#     R5_7th_overtone = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size5_7th_overtone = 11
#     # Spline smoothing factor
#     Spline_factor5_7th_overtone = 0.01
#     
#     
#     
#     # TODO
# # =============================================================================
# #     # left and right frequencies 
# #     L5_9th_overtone = 50000
# #     R5_9th_overtone = 7000
# #     # Savitzky Golay size of the data window 
# #     SG_window_size5_9th_overtone = 5
# #     # Spline smoothing factor
# #     Spline_factor5_9th_overtone = 0.5
# # =============================================================================
#     # left and right frequencies 
#     L5_9th_overtone = 18000
#     R5_9th_overtone = 7000
#     # Savitzky Golay size of the data window 
#     SG_window_size5_9th_overtone = 11
#     # Spline smoothing factor
#     Spline_factor5_9th_overtone = 0.5
# =============================================================================
    
    # VER 0.1.4
    # change 5 MHz sweep parameters, start, stop, Savitzky Golay and spline filter parameters 
    #--------------
    # 5MHz 
    #--------------
    # left and right frequencies
    L5_fundamental = LEFT
    R5_fundamental = RIGHT
    # Savitzky-Golay size of the data window 
    SG_window_size5_fundamental = SG_WINDOW_SIZE
    # Spline smoothing factor
    Spline_factor5_fundamental = SPLINE_FACTOR
    
    # left and right frequencies
    L5_3th_overtone = LEFT
    R5_3th_overtone = RIGHT
    # Savitzky-Golay size of the data window 
    SG_window_size5_3th_overtone = SG_WINDOW_SIZE
    # Spline smoothing factor
    Spline_factor5_3th_overtone = SPLINE_FACTOR
    
    # left and right frequencies
    L5_5th_overtone = LEFT
    R5_5th_overtone = RIGHT
    # Savitzky-Golay size of the data window 
    SG_window_size5_5th_overtone = SG_WINDOW_SIZE
    # Spline smoothing factor
    Spline_factor5_5th_overtone = SPLINE_FACTOR
    
    # VER 0.1.2
    # change the sweep range same sweep range for all overtones
    
    # left and right frequencies
# =============================================================================
#     L5_7th_overtone = 50000
#     R5_7th_overtone = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size5_7th_overtone = 33
#     # Spline smoothing factor
#     Spline_factor5_7th_overtone = 0.01
# =============================================================================
    L5_7th_overtone = LEFT
    R5_7th_overtone = RIGHT
    # Savitzky-Golay size of the data window 
    SG_window_size5_7th_overtone = SG_WINDOW_SIZE
    # Spline smoothing factor
    Spline_factor5_7th_overtone = SPLINE_FACTOR
    
    # left and right frequencies 
    L5_9th_overtone = LEFT
    R5_9th_overtone = RIGHT
    # Savitzky Golay size of the data window 
    SG_window_size5_9th_overtone = SG_WINDOW_SIZE
    # Spline smoothing factor
    Spline_factor5_9th_overtone = SPLINE_FACTOR

    #--------------
    # 10MHz 
    #--------------
    # VER 0.1.4
    # change 10 MHz sweep parameters
    
# =============================================================================
#     # left and right frequencies
#     L10_fundamental = 18000
#     R10_fundamental = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size10_fundamental = 11
#     # Spline smoothing factor
#     Spline_factor10_fundamental = 0.01
#     
#     # left and right frequencies
#     L10_3th_overtone = 18000
#     R10_3th_overtone = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size10_3th_overtone = 11    
#     # Spline smoothing factor
#     Spline_factor10_3th_overtone = 0.01
# =============================================================================
    # VER 0.1.4    
    # left and right frequencies fundamental 
    L10_fundamental = LEFT
    R10_fundamental = RIGHT
    # Savitzky-Golay size of the data window 
    SG_window_size10_fundamental = SG_WINDOW_SIZE
    # Spline smoothing factor
    Spline_factor10_fundamental = SPLINE_FACTOR
     
    # left and right frequencies 3rd overtone
    L10_3th_overtone = LEFT
    R10_3th_overtone = RIGHT
    # Savitzky-Golay size of the data window 
    SG_window_size10_3th_overtone = SG_WINDOW_SIZE    
    # Spline smoothing factor
    Spline_factor10_3th_overtone = SPLINE_FACTOR
    
    # left and right frequencies 5th overtone
    L10_5th_overtone = LEFT
    R10_5th_overtone = RIGHT
    # Savitzky-Golay size of the data window 
    SG_window_size10_5th_overtone = SG_WINDOW_SIZE
    # Spline smoothing factor
    Spline_factor10_5th_overtone = SPLINE_FACTOR
     
# =============================================================================
#     # left and right frequencies
#     # TODO check 5th overtone
#     L10_5th_overtone = 25000
#     R10_5th_overtone = 5000
#     # Savitzky-Golay size of the data window 
#     SG_window_size10_5th_overtone = 19
#     # Spline smoothing factor
#     Spline_factor10_5th_overtone = 0.01
# =============================================================================
    
# =============================================================================
#     # VER 0.1.2
#     # change the sweep range same sweep range for all overtones
#     # left and right frequencies
#     # TODO check 5th overtone
#     L10_5th_overtone = 18000
#     R10_5th_overtone = 7000
#     # Savitzky-Golay size of the data window 
#     SG_window_size10_5th_overtone = 11
#     # Spline smoothing factor
#     Spline_factor10_5th_overtone = 0.01
# =============================================================================
  
    ##########################
    # SERIAL PORT Parameters #
    ##########################
    serial_default_speed = 115200
    serial_default_overtone = None
    serial_default_QCS = "@10MHz"
    
# =============================================================================
#     serial_writetimeout_ms = 1
#     serial_timeout_ms = None#0.01
# =============================================================================
    
    # DEBUG_0.1.1a
# =============================================================================
#     serial_writetimeout_ms = 0.5
#     serial_timeout_ms = 0.5
# =============================================================================
    
    # VER 0.1.4
    # change / increased serial timeout parameters to improve the serial communication 
    serial_writetimeout_ms = 4.0
    serial_timeout_ms = 4.0
    
    # insert timeout in while acquisition loop 
    # to prevent infinite blocking loop default value 0.5 sec
# =============================================================================
#     TIME_ELAPSED_TIMEOUT = 0.5 
# =============================================================================
    
    # VER 0.1.4
    # change / increased serial time elasped timeout to improve the serial communication 
    TIME_ELAPSED_TIMEOUT = 4.0
    
    WRITE_SERIAL_WAIT = 0.1 
    
    
    # VER 0.1.4
    # TIME WAITING CONSTANTS 
    SLEEP_EOM_MULTISCAN = 0.05
    SLEEP_EOM_SINGLE    = 0.2
    
    ######################
    # Process parameters #
    ######################
    
    
    ##################
    # Log parameters #
    ##################
    log_export_path = "logged_data"
    log_filename = "{}.log".format(app_title)
    log_max_bytes = 5120
    log_default_console_log = False
    

    ######################################
    # File parameters for exporting data #
    ######################################
    # sets the slash depending on the OS types
# =============================================================================
#     if Architecture.get_os() is (OSType.macosx or OSType.linux):
#        slash="/"
#     else:
#        slash="\\"
# =============================================================================
    
    # VER 0.1.2 
    # set directory slash, solving bug for macOS Big Sur
    # sets the slash depending on the OS types
    # if Architecture.get_os() is (OSType.linux or OSType.macosx):
    
    # VER 0.1.6 linux bug fixing for path separator
    if Architecture.get_os() in {OSType.macosx, OSType.linux}:    
        # print ("MAC_OS_X")
        slash = "/"

    elif Architecture.get_os() is OSType.windows:
        # print("WINDOWS")
        slash = "\\"
    else:
        # print ("OTHER_OS")
        slash = "/"
       
    csv_default_prefix = "%Y-%m-%d_%H-%M-%S" # datalog timestamp: YYYY-MM-DD_hh-mm-ss
    csv_extension = "csv"
    txt_extension = "txt"
    csv_export_path = "logged_data"

    # ⚠️ TEST TOOL, this branch only. While the impedance analysis is under test
    # the multiscan datalog is written twice per row: `<ts>_multi.csv` with this
    # branch's quantities (Frequency = max of the exact conductance G,
    # Dissipation = D = 2*Gamma/f in ppm, Gamma at half height of G) and
    # `<ts>_multi_amplitude.csv` with exactly main's (Frequency = max of the
    # fitted amplitude, Dissipation = width at -0.3 dB below it, / 1e6), same
    # sweep, same instant, main's header. The two Dissipation columns are
    # different physical quantities: see docs/impedance-analysis/
    # datalog-quantities-2026-09-10.md before comparing them. Set False to
    # write the impedance file alone.
    DATALOG_AMPLITUDE_TOO = True
    
    # DEV RAWDATA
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
    
    # Calibration: scan (WRITE for @5MHz and @10MHz QCS) path: 'common\'
    csv_calibration_filename    = "Calibration_5MHz"
    csv_calibration_filename10  = "Calibration_10MHz"
    csv_calibration_export_path = "openQCM" #"common"
    
    ################## 
    # Calibration: baseline correction (READ for @5MHz and @10MHz QCS) path: 'common\'
    csv_calibration_path   = "{}{}{}.{}".format(csv_calibration_export_path,slash,csv_calibration_filename,txt_extension)
    csv_calibration_path10 = "{}{}{}.{}".format(csv_calibration_export_path,slash,csv_calibration_filename10,txt_extension)
    
    # Frequencies: Fundamental and overtones (READ and WRITE for @5MHz and @10MHz QCS)
    csv_peakfrequencies_filename   = "PeakFrequencies"
    #csv_peakfrequencies_filename   = "PeakFrequencies_5MHz"
    #csv_peakfrequencies_filename10 = "PeakFrequencies_10MHz"
    cvs_peakfrequencies_path    = "{}{}{}.{}".format(csv_calibration_export_path,slash,csv_peakfrequencies_filename,txt_extension)
    #cvs_peakfrequencies_path10 = "{}{}{}.{}".format(csv_calibration_export_path,slash,csv_peakfrequencies_filename10,txt_extension)    
    
    
    # VER 0.1.4
    # add a new peak freqencies file storing the current value of resonance frequencies 
    csv_peakfrequencies_RT_filename   = "PeakFrequenciesRT"
    cvs_peakfrequencies_RT_path    = "{}{}{}.{}".format(csv_calibration_export_path, slash, csv_peakfrequencies_RT_filename, txt_extension)
    
    
    #########################    
    '''
    # Calibration: baseline correction (READ for @5MHz and @10MHz QCS) path: 'common\'
    csv_calibration_path   = "{}\{}.{}".format(csv_calibration_export_path,csv_calibration_filename,txt_extension)
    csv_calibration_path10 = "{}\{}.{}".format(csv_calibration_export_path,csv_calibration_filename10,txt_extension)
    
    # Frequencies: Fundamental and overtones (READ and WRITE for @5MHz and @10MHz QCS)
    csv_peakfrequencies_filename   = "PeakFrequencies"
    #csv_peakfrequencies_filename   = "PeakFrequencies_5MHz"
    #csv_peakfrequencies_filename10 = "PeakFrequencies_10MHz"
    cvs_peakfrequencies_path    = "{}\{}.{}".format(csv_calibration_export_path,csv_peakfrequencies_filename,txt_extension)
    #cvs_peakfrequencies_path10 = "{}\{}.{}".format(csv_calibration_export_path,csv_peakfrequencies_filename10,txt_extension)
    '''
    
    # TODO freuqwency start and stop file path
    manual_frequencies_filename = "config"
    manual_frequencies_path = "{}{}{}.{}".format(csv_calibration_export_path,slash,manual_frequencies_filename,txt_extension)
    
# =============================================================================
#     #  DEBUG_0.1.1a
#     debug_file = "debug"
#     debug_file_path = "{}{}{}.{}".format(csv_calibration_export_path, slash, debug_file , txt_extension)
# =============================================================================
    
    ##########################
    # CALIBRATION PARAMETERS #
    ##########################
    
    # Peak Detection - distance in samples between neighbouring peaks
# =============================================================================
#     dist5  =  8000 # for @5MHz
#     dist10 =  10000 # for @10MHz
# =============================================================================
# =============================================================================
#     calibration_default_samples = 50001
# =============================================================================
    calibration_frequency_start =  1000000
    calibration_frequency_stop  = 51000000 
# =============================================================================
#     calibration_fStep = (calibration_frequency_stop - calibration_frequency_start) / (calibration_default_samples-1)
# =============================================================================
# =============================================================================
#     calibration_readFREQ  = np.arange(calibration_default_samples) * (calibration_fStep) + calibration_frequency_start
# =============================================================================
    #-------------------
    
    
# =============================================================================
#     calib_fStep = 1000
#     calib_fRange = 5000000 #
#     calib_samples = 5001
#     calib_sections = 10
# =============================================================================

    # VER 0.1.4a Change the calibration frequency step to increase the resolution 
    # calibration frequewncy range for each section 
    calib_fRange = 5000000 
    # calibration frequency section 
    calib_sections = 10
    
    # VER 0.1.4a CHANGE CALIBRATION  FREQUENCY STEP to 500 Hz 
    calib_fStep = 500
    calibration_fStep = calib_fStep
    
    # number of samples in a calibration section 
    calib_samples = int((calib_fRange / calib_fStep) + 1)
    
    # VER 0.1.4a calibration total frequency array 
    calibration_default_samples = int( (calib_samples - 1) * calib_sections) + 1
    calibration_readFREQ  = np.arange(calibration_default_samples) * (calib_fStep) + calibration_frequency_start

    # VER 0.1.6G-ADAPTIVE each peak of the wide sweep confirmed on finer sweeps
    # around it (core/peak_refine.py; openQCM Lab, 2026-10-21). The wide sweep runs
    # at about 6 MHz/s and its peaks lag behind the resonances: on the Q-1 bench
    # board (2026-10-25) they were stored 1.8-3.6 kHz above what the adaptive sweep
    # then measured; in openQCM Lab, on a Next, 1.5-5 kHz. First +-25 kHz at 50 Hz
    # (a narrow sweep around a peak that far off can miss it), then +-5 kHz at 10 Hz
    # on the maximum found there, unless the line is wider than 2/3 of that (a
    # liquid: then the +-25 kHz sweep is used).
    REFINE_WIDE_HALF_SPAN = 25000   # Hz
    REFINE_WIDE_STEP = 50           # Hz
    REFINE_HALF_SPAN = 5000         # Hz
    REFINE_STEP = 10                # Hz
    # Confirmed when the magnitude maximum is not within REFINE_EDGE of either end,
    # the phase maximum is within max(REFINE_MAX_DIFF, REFINE_MAX_DIFF_WIDTHS x the
    # half-power width) of it (in water they are up to 0.6 widths apart), and the
    # phase maximum, baseline corrected, is above REFINE_PHASE_THRESHOLD
    REFINE_MAX_DIFF = 2000          # Hz
    REFINE_MAX_DIFF_WIDTHS = 0.75
    REFINE_EDGE = 0.05              # of the sweep's points
    REFINE_PHASE_THRESHOLD = 10     # degrees, as the wide sweep's overtone check
    REFINE_TIMEOUT = 10.0           # s, one refining sweep (about 0.2 s on the Next)
    
    
    ##############################
    # Parameters for the average #
    ##############################  
   

    # VER 0.1.6 anti-outlier robust averaging of the raw circular buffer, which
    # replaced the old Savitzky-Golay + np.average, a linear filter with no
    # outlier rejection.
    # Consumed by core/averaging.py, not by scipy.stats.trim_mean: the proportion
    # governs how much is cut per tail on a large buffer, but with a floor of one
    # sample and a ceiling of (N-1)//2. scipy's int(proportiontocut * N) is zero
    # for any N below ten, which made the rejection an accident of
    # `environment == 10` rather than a property of the average. The name is kept
    # because it is read in six places and the value is unchanged.
    trim_mean_proportiontocut = 0.10
    



###############################################################################
#  Provides an elapsed-time axis
###############################################################################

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


# VER 0.1.6 ported from openQCM Q-1 v3.0, which replaced the seconds axis with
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

    TS_MULT_us = 1e6

    def __init__(self, *args, **kwargs):
        super(ElapsedTimeAxis, self).__init__(*args, **kwargs)
        self._start_time = None

    def tickStrings(self, values, scale, spacing):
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


###############################################################################
#  Provides a non scientific axis notation
###############################################################################  
class NonScientificAxis(AxisItem):
    def __init__(self, *args, **kwargs):
        super(NonScientificAxis, self).__init__(*args, **kwargs)

    def tickStrings(self, values, scale, spacing):
        return [int(value*1) for value in values] 
