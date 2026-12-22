# openQCM NEXT schematic

| file | what it is |
|---|---|
| `openQCM_NEXT-MAIN_schematic.PDF` | original Novaetech schematic, Rev. 3.0 |
| `openQCM_NEXT_A4.pdf` | the same Rev. 3.0 redrawn on one A4 sheet; `LEGGIMI.md` is its original note (Italian; its relative paths refer to the project it came from) |
| **`openQCM_NEXT_A4_asbuilt.pdf`** | the board used for the measurements of the paper: Rev. 3.0 with X1 at 125 MHz |
| `kicad/` | editable KiCad 10 project of the as-built sheet; open `openQCM_NEXT_A4.kicad_pro` and keep the five files together |
| `verification/` | netlists and check reports |

## Rev. 3.0 and as-built

The KiCad files differ only in the value of the DDS reference oscillator X1; the table adds what was found on the board later.

| item | Rev. 3.0 | as-built | source of the as-built value |
|---|---|---|---|
| X1 value | `KC5032A30` | `KC5032A 125MHz` | confirmed by Marco, 2026-12-22 |
| X1 order code | not given | `KC5032A125.000C10E00` (out of production) | confirmed by Marco, 2026-12-22; still `TBC` in the KiCad file |
| X1 supply | +3V3 | +3V3 | schematic; the part is rated 1.6 to 3.63 V; not measured on the board |
| IC3 (TEC supply relay) | `IMC03TS` | TE Connectivity (Axicom) IM03, 5 V coil, DPDT | read by Marco, 2026-12-22; still `IMC03TS` in the KiCad file |
| AD9851 (U1) supply | +5V | +5V | confirmed by Marco, 2026-12-22 |
| AD9851 6x multiplier | set by firmware | off | firmware: the control byte is 0 |
| reconstruction filter (L1-L3, C3-C6) | 270/470/270 nH, 10/39/39/10 pF | unchanged | confirmed by Marco, 2026-12-22 |

At 5 V the AD9851 is specified to 180 MHz of system clock; the board runs 125 MHz direct.

## Netlists

- `verification/source-netlist.json`: Rev. 3.0, extracted from the bookmarks and annotations of the original PDF. Not to be edited.
- `verification/asbuilt-netlist.json`: same structure, only `components.X1.Value` differs. **Use this one** for circuit
  analysis, simulation and the bill of materials.

## Checks

The files were re-checked in this folder on 2026-12-22 with `kicad-cli` 10.0.6: 85 components and 94 nets (312 pins),
values and connections identical to `asbuilt-netlist.json`; ERC with no errors and one known warning, `3V3_TEENSY`
connected to P2-3 only, as in the original. The paths inside `reconstruction-report.json` are those of the source project.

## Limits

- All pins are declared passive: the ERC checks the structure, not logic levels, drivers or supplies.
- X1 on 3.3 V drives the AD9851 clock input, whose guaranteed logic-1 threshold at 5 V is 3.5 V (data sheet Rev. D).
  Open point, to be checked on the board.
- U6: value `Si1308EDL`, library name `PMV15ENEAR`, footprint `SOT323`; the original note flags the footprint as wrong
  (SOT-363). Unresolved.
- KiCad footprints are empty (the original names are in `Source_Footprint`) and there is no PCB layout.
- Off-board parts (Teensy 4.0, sensor module with Peltier element and thermistor, fan, supply) are not in the schematic.

## Licence

CC BY-SA 4.0 ([text](../../LICENSES/CC-BY-SA-4.0.txt)); attribution and the licences of the rest of the repository in [`LICENSING.md`](../../LICENSING.md).
