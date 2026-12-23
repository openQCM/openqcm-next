# Archive

Superseded material, kept for the history of the project. Nothing here is used by the software, by the current firmware or by the
manuscript, and nothing here is maintained: paths, commands and line numbers inside these files are those of their time.

This page is the same on the two branches; the last column says where each item is.

| Item | What it was | Superseded by | Branch |
|---|---|---|---|
| `firmware/` | firmware `0.1.5a` to `0.1.5d`, with the `_TEST_` variants, and the compiled image of `0.1.5`, without its source. The existing data were acquired with versions of this series | `firmware/openQCM_Next_py_0.1.5e_teensy/`; differences and effect on the data in `firmware/README.md` | both |
| `schematic/` | original schematic, Rev. 3.0, its redrawing on one A4 sheet in Italian, and the reports of the checks between them | `docs/schematic/`: as-built sheet, KiCad project and netlist | `impedance-analysis` |
| `research/peak-detection/` | prototypes of the Peak Detection; their input files are not in the repository | `software/openQCM/processors/Calibration.py` | both |
| `plans/CLEANUP_PLAN.md` | code audit of 2026-07-20, executed in part | `plans/OPTIMIZATION_PLAN.md` | `main` |
| `plans/OPTIMIZATION_PLAN.md` | code audit of 2026-10-22, with the measurements of each item | executed | `main` |
| `plans/PLAN_psl_live_estimator.md` | design of the phase-shifted Lorentzian in the acquisition | the code; description in `docs/impedance-analysis/ALGORITHM.md` | `impedance-analysis` |
| `method/` | earlier descriptions of the impedance method, with the documents of 2023 they come from (`method/sources/`) | `docs/impedance-analysis/ALGORITHM.md` | `impedance-analysis` |
| `research/admittance-circle-fit/` | why two circle fits of the same locus differ; its sweep is not in the repository | the circle drawn from the phase-shifted Lorentzian, since 2026-12-22 | `impedance-analysis` |
