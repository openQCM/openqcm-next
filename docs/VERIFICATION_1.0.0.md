# Verification of 1.0.0 — from `1.0.0-rc.1` to the release

Branch `impedance-analysis`. Started 2026-12-22 on `bcb504a`.

**Rule.** `1.0.0` is `1.0.0-rc.1` with every line below at ✅ and no change to the measurement code. A defect that needs
such a change gives `1.0.0-rc.2`, and the lines it touches are run again. Limits marked *proposed* are to be confirmed
by Marco before the run, not after.

✅ passed · ⏳ to run · ⚠️ open, needs a decision

## Next session — start here

Postponed by Marco on 2026-12-22 for lack of time. Ask before starting a run on the instrument.

1. **Decisions (Marco).**
   - The *proposed* limits of B3 and B5: F within 1 ppm, D within 3 %.
   - F2: START refuses a measurement when no Peak Detection was made, and says so. Yes or no; small change, not in the measurement code.
   - Linux (C4): try it, or take it out of the README badge.
2. **Runs Claude can do alone: B2, B3, B4, B7 (the 20 START/STOP).** Needed: the program closed (port free), the crystal in air,
   the temperature control on, one night for B2. STOP turns the temperature control off: switch it on again between runs.
3. **Runs that need Marco's hands: B5 (crystal out and back), B6 (liquids), B7 (cable), B8, B9.** B6 matters most: firmware `0.1.5e` and the
   new default method have not seen a liquid yet. B5 decides whether the sweep window needs the "hold" rule, that is rc.2.
4. **Windows (C1–C3)**, then the release steps (D).

Clean-up listed on 2026-12-22 and not decided: "shipped" and
"STANDARD" in the live fit window, "Monitoring Monitoring!" in the status bar, D1…D9 on the readout card while it shows Γ, service lines in the log.

## A. Without the instrument

| # | Check | Passes when | Result (2026-12-22) |
|---|---|---|---|
| A1 | Test suite | all pass | ✅ 137 tests, 1 skipped (screenshot); each code commit from `b66e127` on tested alone |
| A2 | Clean installation, from `environment.yml`, on a copy without `research/` | environment built, suite passes, main window opens, START reaches the acquisition process in the three modes | ✅ macOS, Apple silicon, Intel packages: 137 tests, no `pandas`, no `lxml`. ⚠️ The README command failed on an arm64 conda (`pyqt=5.9.2` has no arm64 build): corrected, see F1 |
| A3 | Published values unchanged by the clean-up (replay of the 2026-09-11 sweeps) | F, D, T, G, B equal to `ea9e864` in every message | ✅ multiscan PS Lorentzian 686 and Legacy 685 messages, single PS Lorentzian 124 and maximum of G 124; only the fit's own run time differs |
| A4 | Same values in the clean environment | as A3 | ✅ 124 messages identical, single mode |
| A5 | Update check on the live page and with no page | no pop-up for 0.1.5, the program starts in every case | ✅ page read in 0.2 s; offline, 404 and unreadable page covered by tests |
| A6 | Bundled firmware | `firmware_update/` image equal to the build beside the sketch, version equal to `FW_VERSION` | ✅ `0.1.5e` |
| A7 | Measurement without a previous Peak Detection | the user is told what to do | ⚠️ F2 |

## B. On the instrument (macOS)

| # | Check | Passes when | Status |
|---|---|---|---|
| B1 | Peak Detection, 5 MHz crystal | five overtones found, the first START measures on all five | ✅ 2026-12-22 16:06 |
| B2 | Multiscan, PS Lorentzian, air, one night (≥ 12 h) | one row per cycle, no NaN, no gap longer than two cycles, no steady memory growth, descriptors back to ≤ 21 before the next START, log ≤ 4 files of 1 MB | ⏳ first 16 min: 118 rows, step 7.93–8.34 s, no NaN, no rejected fit |
| B3 | Single mode, PS Lorentzian, n = 1, 3, 5, 7, 9, 5 min each, TEC on | *proposed:* F within 1 ppm and D within 3 % of the multiscan at the same set point | ⏳ |
| B4 | Maximum of G and Legacy, multiscan and single, 5 min each | files `_max` and `_legacy`, no error in the log | ⏳ Legacy multiscan ✅ 2026-12-22: 37 min, 273 rows, step 7.87–8.34 s, no NaN, no error; D was band / F in ppm then, band / 1e6 since 2026-12-23, checked on the board in air for 95 s. The other three to run |
| B5 | **Lost resonance**: single mode, crystal out for 20 sweeps, then back; the same in multiscan | *proposed:* F back within 1 ppm without STOP | ⏳ simulation: the window drifts 1–2 kHz per sweep and in one case of three never comes back. A failure decides the "hold the window" rule and gives rc.2 |
| B6 | Air → water → isopropanol → air, as on 2026-09-11 | Δf and ΔΓ within 8 % of Kanazawa–Gordon on n = 3–9 | ⏳ firmware `0.1.5e` and the new default have not seen a liquid yet |
| B7 | START/STOP 20 times; USB cable pulled out during a run | no crash, descriptors constant, message shown, reconnection works, datalog closed | ⏳ |
| B8 | Temperature: ON, set point 20 / 25 / 30 °C, OFF, RESET, PID window | set point reached, state shown correctly | ⏳ |
| B9 | Firmware update from Help on a `0.1.5d` board; connection of the `-TEST` board | board answers `0.1.5e`; the `-TEST` board raises the update warning | ⏳ |

## C. Other systems

| # | Check | Passes when | Status |
|---|---|---|---|
| C1 | Windows 10/11: installation, A1, B1, B2 for 1 h, B3 on one overtone | as on macOS | ⏳ never run |
| C2 | Windows: firmware update with `TyUploader.exe` | board answers `0.1.5e` | ⏳ never run |
| C3 | Windows: packaged build | starts on a computer without Python | ⏳ |
| C4 | Linux | as C1, or Linux leaves the README badge | ⚠️ to decide |

## D. Release

| # | Step | Status |
|---|---|---|
| D1 | `Constants.app_version` → `1.0.0`, README and CHANGELOG, tag `v1.0.0` | ⏳ |
| D2 | Archive with `software/`, `firmware/` and user documents, without `research/` (about 105 of 160 MB) | ⏳ |
| D3 | Version page on openqcm.com: software `1.0.0`, firmware `0.1.5e`, only once the download is online | ⏳ still 0.1.5 / 0.1.5 |
| D4 | Known limits in the release notes: crystals other than 5 and 10 MHz, overtones above 50 MHz with 10 MHz crystals, data not comparable with 0.1.5 | ⏳ |

## Findings

- **F1, corrected.** On Apple silicon with an arm64 conda, `conda env create -f environment.yml` stops at `pyqt=5.9.2`. With
  `CONDA_SUBDIR=osx-64` it works. README, "Installation".
- **F2, open.** The repository ships no `Calibration_*.txt`, and its `PeakFrequencies.txt` is that of a 10 MHz crystal. On a new
  installation a measurement started before Peak Detection ends with "The acquisition ended unexpectedly": the process does not
  find the calibration file, and the reason is only on the terminal. Proposed: START refuses, and asks for a Peak Detection first.
