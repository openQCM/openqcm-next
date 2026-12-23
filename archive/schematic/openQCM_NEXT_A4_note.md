# openQCM NEXT: schematic on a single A4 sheet

*Original note of the redrawn schematic, translated from Italian. The relative paths are those of the project the sheet
came from, not of this folder; the current schematic is in [`docs/schematic/`](../../docs/schematic/README.md).*

Open `openQCM_NEXT_A4.kicad_pro` in KiCad 10, then the schematic of the same name. This project is independent of the six-sheet version
in the folder `../kicad`.

The sheet is A4 landscape, 297 x 210 mm, with three columns and six functional blocks: supplies, DDS and RF filter, QCM drive,
detection and outputs, Teensy and interfaces, TEC control. Compact symbols and local labels keep all the components on one sheet; labels
with the same name are the same net. The main analog paths are drawn with continuous wires.

The library `openQCM.kicad_sym`, the table `sym-lib-table` and the frame `A4_compact.kicad_wks` are part of the project. Keep these files
together. The symbols are also embedded in the schematic.

## Checks

KiCad 10.0.6 exported the netlist, which was compared with the structured one contained in the original PDF:

- 85 components, all with the original values;
- 312 pins and 94 nets with identical connections;
- no net missing or added;
- ERC: no errors and one warning for `3V3_TEENSY`, connected to P2-3 only in the original as well.

The report is in `../verification/A4/netlist-check.json`; the single-page PDF is in `../output/pdf/openQCM_NEXT_A4.pdf`. Print on A4 landscape at
100%. The multi-page version keeps larger text for detailed reading.

## Limits inherited from the reconstruction

The pins of the symbols are declared passive, because the PDF did not contain the original electrical types. The ERC does not replace a check
of the drivers and of the supply levels against the data sheets. The original footprints are kept in the field `Source_Footprint`, while the
KiCad field `Footprint` is empty. The original note on the footprint of U6 remains: "FOOTPRINT SBAGLIATO - SOT 363" (wrong footprint, SOT-363).

`../scripts/build_a4.py` regenerates this project only and overwrites its generated files. Do not use it after manual changes without
saving a copy.
