# CLAUDE.md — openQCM NEXT

Instructions for Claude Code sessions in this repository. ONE file, identical on `main` and
`impedance-analysis`, carried between them by cherry-pick like any shared change. It is a
shortcut: the sources are `HANDOFF.md`, the `## [Unreleased]` entries of `CHANGELOG.md` and
`docs/SESSION_PROMPT.md`. Read the file before changing it — never trust memory of the code.

## Working language and style

- Chat in Italian; everything in the repo (commits, docs, comments) in English.
- Concise answers. Non-trivial change: plan first, execute after Marco's ok; several changes
  requested together are done one at a time.
- Measure instead of deducing; if an earlier result turns out wrong, say so with the numbers.
- A feature with a fallback that reaches the same correct outcome needs a numeric observable
  that tells the two paths apart, or it cannot be verified.

## Branches and worktrees — the rule that is never broken

| worktree | branch |
|---|---|
| `/Users/marco/claude_code/openqcm-next` | `main` — production software |
| `/Users/marco/claude_code/openqcm-next-impedance` | `impedance-analysis` — experimental impedance analysis |
| `/Users/marco/claude_code/openqcm-next-paper` | `paper` — the article, `research/paper/` only |

- `main` must NOT contain the impedance analysis. Merging the branch into `main` is Marco's
  decision only; never propose it.
- Never `git merge main` into the branch (merge base `c83a820` makes git delete the impedance
  code). Shared changes travel by `git cherry-pick <sha>`, one commit at a time; procedure and
  the "deliberately not ported" table in `HANDOFF.md` → "Working with `main`".
- One session per worktree: two sessions in the same one share files and git index (`49166d8` took 14
  files of another session). Before a commit read `git diff --cached --name-only`; commit by path,
  `git commit -- <files>`.
- `paper` starts from `impedance-analysis`. Its session changes only `research/paper/`, and the sessions
  on the other branches never do. It logs in `research/paper/manuscript/CHANGELOG_v0.5.md`; `HANDOFF.md` and
  `CHANGELOG.md` get their line on `impedance-analysis` when the paper is merged there, on Marco's ok.
  `git merge` is fine between these two, in both directions; never between `paper` and `main`.
- One commit = one topic. Code commits travel; HANDOFF/CHANGELOG commits conflict by
  construction — write a "Carried from main" entry on the receiving branch instead.
- Never `git add -A`; always `git add -- <file>`. Never stage these local changes:
  `firmware/openQCM_Next_SerialNumber/openQCM_Next_SerialNumber.ino`, the branch's
  `software/openQCM/config.txt`, the MTD415T lines in `CHANGELOG.md`.
- Push with the gh credential helper:
  `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=credential.https://github.com.helper GIT_CONFIG_VALUE_0='!gh auth git-credential' git push origin <branch>`
- After every commit+push, align `HANDOFF.md` and `CHANGELOG.md` (not on `paper`, see above).

## Environment

- Python: `/Users/marco/miniconda3/envs/openqcm-x86-64/bin/python` (Python 3.9.12, PyQt5 5.9.2,
  pyqtgraph 0.11.0). The `python` on PATH is 3.14 without PyQt5: do not use it.
- Classic `QtGui` widget namespace — do not "modernize". New code imports widgets from `QtWidgets`.
- Tests (unittest, cwd `software/`):
  `cd software && QT_QPA_PLATFORM=offscreen <python> -m unittest discover -s tests`.
  Headless Qt: build and feed tabbed `GraphicsLayoutWidget` windows, never `show()` them
  (segfault). Offscreen has no real fonts: width measurements there are meaningless.
- Scripts that read `config.txt` run from `software/` with `PYTHONPATH=.`.
- `arduino-cli` lives inside `Arduino IDE.app` (Teensy core included): sketches compile headless.

## Repository traps

- `PeakFrequencies.txt`, `PeakFrequenciesRT.txt`, `config.txt` are versioned on purpose; untracking
  a file deletes it on every other clone.
- `processors/Calibration.py` and `common/fileStorage.py` are CRLF files: edit in binary-safe
  ways or the diff becomes the whole file.
- Data acquired with firmware up to `0.1.5d`: the frequency column is the commanded one, the real DDS step was
  uneven (up to 3.73 Hz on n = 7, 9). Fixed in `0.1.5e`; `HANDOFF.md` §3, "Firmware 0.1.5e".
- `sweep_data/` is gitignored and overwritten at every sweep: copy raw data out of the repo
  (`~/Documents/openqcm-next-data_<date>/`) before analysing it. The scratchpad is not durable.
- Raw sweep format: `software/docs/DATA_FORMAT_sweep_data.md` (column 3 is `90 − |Δφ|`, the
  magnitude attenuator is not compensated in `<n>.txt` but is in `g<n>.txt`).
- Data acquired outside the hardware spec is a diagnostic, never evidence. DDS clock: the AD9851 is
  supplied at 5 V, limit 180 MHz (125 MHz if a board supplies it at 3.3 V); the boards run 125 MHz.
- No dead code in comments: unused code is deleted, not commented out or parked in `''' '''`;
  no `VER 0.1.x` / `Phase n` tags (git has the history). A comments-only commit must leave the
  file's `ast.dump` (comments and stand-alone strings stripped) identical. Every module starts with
  a docstring: role, process it runs in, callers.
- Serial I/O: every read is `read(inWaiting())` and every deadline is an application one;
  `Constants.serial_read_timeout_s = 0`, `serial_write_timeout_s = 0.5`, set via `write_timeout`
  (`writetimeout` is not a pyserial attribute). Queues are drained only through
  `Worker.consume_all()` (F and D before the temperature message that writes the datalog row).
- Dissipation: `main` publishes D = amplitude band (0.3 dB below the peak) / F in ppm
  (`resonance.dissipation_ppm`, since 2026-12-18) -- the branch's `legacy` method and its
  `_amplitude` file use the same number. It is not 1/Q. Datalogs before that date are in MHz.

## Open, postponed by Marco (2026-12-18; detail in HANDOFF §5)

- Crystals other than 5 and 10 MHz must not crash the code (today: unbound names / empty lists in
  `Serial.py`, `Multiscan.py`, the 5/10 MHz switchers and the Peak Detection pop-up).
- 10 MHz crystals: overtones above 50 MHz (switcher and `getMultiscanParameters_10Mhz` handle
  slots 0-2 only).

## Before a production build

- `Constants.accept_test_firmware` → `False` (both branches).
- `Constants.environment` is at the production value 8 (both branches).
- Branch only: `Constants.plot_reassert_yrange_freq_diss` → `True` once the F/D vertical axis is fixed.
