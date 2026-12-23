# Frozen reference sweep

`g1.txt` — one acquisition of the **fundamental**, water-loaded, 2026-07-28 17:58,
in the `g<n>.txt` format (frequency [Hz], `V_MAG` [V], `V_PHS` [V]; see
`software/docs/DATA_FORMAT_sweep_data.md`).

**Why it is here and not in `software/openQCM/sweep_data/`.** That directory is
runtime output: the application overwrites it on every sweep, and it is gitignored.
This copy is frozen on purpose, because the worked example in
[`../ALGORITHM.md`](../ALGORITHM.md) §11 walks through it number by number, in two
columns: without smoothing, to check the equations (`G` is maximum at index 12 011, half
width 953.124 Hz), and as the instrument does (f_res 4 998 023.32 Hz, Γ 979.25 Hz with the
default method). An implementation that reproduces the second column from this file does
what the software does. That check is worth 1.3 MB.

Do not overwrite it. If a better reference is ever acquired, add it beside this one
and update ALGORITHM.md §11 to match, so the numbers in the document and the file
they came from never drift apart.
