# Firmware

Arduino sketches for the Teensy 4.0 of the openQCM NEXT. One folder per version; the folder name is the version.

**Use `0.1.5e`.** It is the version the software expects (`Constants.FW_VERSION`).

| Folder | For |
|---|---|
| [`openQCM_Next_py_0.1.5e_teensy/`](openQCM_Next_py_0.1.5e_teensy/) | every openQCM NEXT: the production firmware |
| [`openQCM_Next_py_0.1.5e_TEST_teensy/`](openQCM_Next_py_0.1.5e_TEST_teensy/) | one prototype board **without the temperature control section**. Not for a normal instrument: the temperature it reports is simulated |
| [`openQCM_Next_SerialNumber/`](openQCM_Next_SerialNumber/) | writing the identification number of the board in the EEPROM, once per board, before the production firmware |
| [`../archive/firmware/`](../archive/firmware/) | `0.1.5a` to `0.1.5d`, with their `_TEST_` variants, and the compiled image of `0.1.5`: superseded, kept because existing data were acquired with them |

## Versions

Each version contains the changes of the ones before it. The `_TEST_` variant of a version has the same sweep and
the same serial commands as the production one, without the code of the temperature controller (MTD415T), of the
MCP9808 sensor and of the fan.

| Version | Date | Change | Effect on the data |
|---|---|---|---|
| `0.1.5e` | 2026-12-22 | the tuning word of the AD9851 is computed in 64-bit integers | the output follows the commanded frequency within 0.015 Hz |
| `0.1.5d` | 2026-10-02 | the sums of the 500 readings restart from zero at every frequency point | **up to `0.1.5c`** each point carries 1/500 of the previous one: +0.2 % on the counts of both channels |
| `0.1.5c` | 2026-08-31 | command `Q`: ends the sweep in progress | none |
| `0.1.5b` | 2026-08-31 | command `S`: identification number of the board | none |
| `0.1.5a` | 2024-02-19 | digital potentiometer value from 180 to 240, for lower noise | not measured |
| `0.1.5` | 2022-11-14 | first version of this list; its source is in the git history only (commit `ca4306e`), its image in `archive/firmware/` | |

**Data acquired up to `0.1.5d`** also have an uneven frequency step: the real step is not 1 Hz but 0.93 or 1.40 Hz on
the fundamental, and up to 3.73 Hz on the 7th and 9th overtones. The mean step is 1 Hz, so the axis does not drift.
Numbers, consequences and how to correct both effects offline: [`HANDOFF.md`](../HANDOFF.md), sections "Firmware 0.1.5d"
and "Firmware 0.1.5e".

`0.1.5e` has not been run on a board yet (2026-12-23).

## Install

**Ready-made image.** The two `0.1.5e` images are in
[`software/openQCM/firmware_update/`](../software/openQCM/firmware_update/), with the loaders for macOS and Windows. The
software offers the update when the board reports another version.

**From source.** Open the `.ino` file in the Arduino IDE with the Teensy boards package, select the board *Teensy 4.0*,
compile and upload. The libraries are in the `src/` folder of each sketch and are the same in all versions.

**Identification number.** Set `OPENQCM_SERIALNUMBER` in the sketch, upload it, read the number back on the serial monitor
at 115200 baud, then upload the production firmware: the number stays in the EEPROM. Format `SSNN`, series and unit:
series 19 unit 20 is `1920`.

## Change the firmware

- A new version is a new folder with a new `FW_VERSION`, never an edit of an existing one. The version it replaces moves to
  `archive/firmware/`.
- A change to the serial protocol goes into both the production and the `_TEST_` sketch.
- `Constants.FW_VERSION` in the software and the images in `firmware_update/` change together with it.

## Licence

GPL-3.0-or-later. The libraries in `src/` keep the licences of their authors: [`LICENSING.md`](../LICENSING.md).
