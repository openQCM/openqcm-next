# HANDOFF — Developer notes (openQCM NEXT)

> Technical starting point to continue development of the software and of the
> `impedance-analysis` branch. Working language: Italian in chat, English in the repo.
> Last updated: 2026-12-23.
>
> Starting a new session: `CLAUDE.md` is read automatically; then read this file and the `## [Unreleased]` entries of
> `CHANGELOG.md`.

---

## Reorganisation of the repository (started 2026-12-23) — in progress

Goal (Marco): two readers who do not know the project, a developer and a researcher, find their way. No change to the software's
behaviour, no change to raw data, `research/paper/` and the study folders it cites keep their paths. One phase at a time, each after Marco's ok.

| phase | content | state |
|---|---|---|
| 1 | indexes `docs/README.md`, `research/README.md`, `firmware/README.md`; `CITATION.cff`; the two untracked studies out of the repository | done 2026-12-23 |
| 2 | superseded material to `archive/` (index in `archive/README.md`); method notes to `docs/impedance-analysis/`, the open plan to `docs/internal/`; finished working notes and `docs/SESSION_PROMPT.md` out of the repository, copies in `~/Documents/openqcm-next-archive/working-notes/`; `LEGGIMI.md` translated | done 2026-12-23 |
| 3 | README of this branch, for the two readers; the method is now in `docs/impedance-analysis/METHOD.md`, the architecture in `docs/guide/development.md`; on `main` a pointer to the paper and the data | done 2026-12-23 |
| 4 | `METHOD.md` and the developer guide reviewed, datalog format, `ALGORITHM.md` aligned with `impedanceChain.py`, research environment | done 2026-12-23 |
| 5 | README of every study on one model; full datalog of 2024-05-29 | done 2026-12-23 |
| 6 | duplicated icons: done (2026-12-23). After 1.0.0: `VERIFICATION_1.0.0.md`, main branch of the repository, tag and Zenodo DOI | to do |

Decisions (Marco, 2026-12-23): authors of the software as in the paper; `impedance-analysis` becomes the main branch later, not now; only
what the paper and the program need stays, the rest is archived. The MTD415T bench and the phase folding study are in
`~/Documents/openqcm-next-archive/` until he has judged them.

Open after phase 5, for Marco: board and crystal of 2024-05-29; crystal of 2026-09-03 (the board is **1920**; another crystal, or the same
regenerated); type and tolerance of the terminations of 2026-09-03. The long pages that were the README of a study are now `datalog-as-acquired.md`,
`impedance-vs-amplitude.md` and `characterisation.md`.

---

## Working with `main` — read this before touching either branch

`main` is the production software and **does not carry the impedance analysis**. The two merges that
put it there (PRs #1 and #2) were reverted by `1b3fe81`, which restored `main` byte-for-byte to
`52a42a9`. Merging this branch into `main` is planned for the future, when the metrology is settled;
it is Marco's decision and nobody else's.

That revert leaves a trap in **both** directions, because the merge base between `main` and this
branch is `c83a820` — a commit that *had* the impedance code. Git therefore reads `main` as "deleted
the impedance code" and propagates that deletion.

### Bringing `main`'s changes INTO this branch — cherry-pick, never `git merge main`

Rehearsed end to end on 2026-07-28 with commit `251599d`; these are the commands that were actually
run, not a sketch.

**1. See what is new on `main`.** Use `git cherry`, not `git log`: it compares *contents*, so a
commit already carried over shows as `-` and one still missing shows as `+`. That keeps the list
honest even though cherry-pick gives every commit a new SHA.

```bash
git fetch origin
git --no-pager cherry -v HEAD origin/main 1b3fe81
```

**2. Decide what should travel.** This step is yours, not the command's.

- **Travels:** code, and documentation that describes something both branches share.
- **Does not travel:** documentation about one branch only. `7f80f82` is `main`'s own HANDOFF fix and
  this branch has its own equivalent section — cherry-picking it gives `UU HANDOFF.md` for nothing.

**3. Bring only what you chose**, one SHA at a time rather than a range, so a commit that should be
skipped cannot stop the whole run:

```bash
git cherry-pick 251599d
```

**4. Verify.** `status` empty, the commit on top, this branch's own content still there, and the
commit now marked `-`:

```bash
git status --short
git --no-pager log --oneline -2
git --no-pager cherry -v HEAD origin/main 1b3fe81
```

**5. Push.** `git push origin impedance-analysis`.

#### If a cherry-pick conflicts

```bash
git status --short                 # files marked UU need resolving
# edit the file, keep both sides where both are wanted, delete the <<<<<<< ======= >>>>>>> markers
git add <file>
git cherry-pick --continue
```

`git cherry-pick --skip` drops this commit and continues with the rest; **`git cherry-pick --abort`
is always safe** — it returns everything to the state before the attempt. If the conflict is not
obvious, abort rather than guess.

⚠️ **A commit that moves files needs `git -c merge.directoryRenames=false cherry-pick <sha>`.** On `main` a move can empty a whole
folder; git then takes the folder itself as renamed and moves this branch's other files with it. It happened on 2026-12-23: moving
`research/peak-detection/` on `main` put all of this branch's `research/` in conflict (401 files).

#### Deliberately NOT ported from `main`

`git cherry` will keep listing these with `+` forever, which is correct but looks like an oversight.
Add a line here whenever you decide to skip one, so the next person can tell "chosen not to" from
"forgotten".

| main commit | why it stays on `main` |
|---|---|
| `17efdcb`, `5099638`, `bbb2b15` | 2026-12-23: moves of `CLEANUP_PLAN.md` and `OPTIMIZATION_PLAN.md`, which this branch does not have; `main`'s README line; `main`'s removal of `docs/SESSION_PROMPT.md`, done here as `f675567` because the two copies differed. |
| `7f80f82` | `main`'s own HANDOFF §2 rewrite. This branch documents the same rules in this very section. |
| `d23333e` | removes the three dead Qt-Designer UI files — this branch never had them. |
| `439fc9e` | untracks `Calibration_*MHz.txt` — already untracked and ignored here. |
| `da81e2b` | restores `Calibration.py`'s CRLF endings, which a script on `main` had normalised by accident. This branch never had them normalised -- the same mistake was caught here before the commit -- so the file is already CRLF and the patch has nothing to do. |
| `e39c0ca`, `a855587` | `main`'s own CHANGELOG for the Datalog View round. |
| `ab3722a`, `6935826` | `main`'s own CHANGELOG/HANDOFF for the 2026-07-29 round. Branch-specific notes live here instead. |
| `bdc53fa` | corrects `main`'s CHANGELOG entry for the programmer sketch from `1920` to `1900`, and drops a SESSION_PROMPT item. This branch already says it, in its own words, at the top of its CHANGELOG — the number arrived here inside the `0.1.5c` cherry-pick and the note explains that. ⚠️ Checked on 2026-09-01 because `git cherry` still lists it `+` and it was in neither table, which is precisely the ambiguity these tables exist to remove. One loose end left alone: the historical entry further down this CHANGELOG still reads `1920`, so the file states both numbers in two places. |
| `a9aa77f`, `70c7420` | `docs/datasheet/` brought to `main` from this branch (2026-10-01), plus `main`'s own README, CHANGELOG and HANDOFF lines for it. The folder originates here and is byte-identical on both branches, so there is nothing to carry; the README hunk would only conflict with this branch's Repository Structure. New datasheets are added here first, then copied to `main`. |
| `e6e2610`, `87ceb9e`, `7924526` | `main`'s own documentation corrections of 2026-10-01 (its HANDOFF, README, SESSION_PROMPT, CLEANUP_PLAN, CHANGELOG). This branch got the same corrections in its own words in `199cf46` and `73d314f`; only the code commit `3b78344` travelled (as `f9fff51`). |
| `e90bff9`, `a150094` | `main`'s own HANDOFF §4 summary, SESSION_PROMPT and CHANGELOG lines on this branch's measurements of record (2026-10-01). This branch says the same in its own HANDOFF, ALGORITHM and SESSION_PROMPT. |
| `728a55b` | `main`'s README and CHANGELOG lines for the removal of `research/notes/` (the removal itself, `4009d36`, travelled). This branch's README never listed the folder. |
| `6d3436d` | `main`'s HANDOFF §4 summary updated with this branch's test count and console note. |
| `f586317` | `main`'s CHANGELOG line for the sweep-file format correction (the correction itself, `f00d660`, travelled). |
| `c2b735c`, `3def0af`, `2444c03` | `main`'s own HANDOFF, README, SESSION_PROMPT, data-format and CHANGELOG lines for firmware 0.1.5d (2026-10-02). The code (`712d3af`, `5a98912`) travelled; this branch documents the same in its own words in `9fdf22b`, the data-format note included. |

⚠️ **`git cherry` also keeps showing `+` for a commit that was ported but needed conflict
resolution**, because it compares patch-ids and the resolved patch is not the original one. On
2026-07-28 `273c6a9` and `a165b40` were both carried over and both still list as `+`; only
`b19f987`, which applied cleanly, flipped to `-`. So `+` means one of three things — not ported, or
ported with a resolved conflict, or genuinely forgotten — and the table above is what separates the
first from the third. Note the second when it happens:

⚠️ **And a fourth case, found on 2026-07-29:** a commit can apply with **no conflict at all** and
still keep showing `+`. `git cherry` compares patch-ids, which hash the diff *including its context
lines* — and the context differs here wherever this branch has extra neighbours, such as the two extra
entries in the Tools menu. `c06963f` (Peak Data View) and `dd5fb37` (Datalog View) both applied
cleanly and both still list as `+` for that reason alone. So do not read `+` as "needs attention"
without checking the tables first.

| ported with conflict resolution | what had to be reconciled |
|---|---|
| `273c6a9` | `_plot_menu_targets` — kept this branch's six-plot list (so View > Grid covers the two impedance views) and dropped the right-click handler loop. |
| `a165b40` | sidebar pane wrapping, against the three-pane splitter of this branch. |
| `9694d89` | `core/resonance.py` extraction. `elaborate_multi` is where the two lines of work meet, as predicted. Kept `UnivariateSpline`/`PchipInterpolator` (the conductance splines still need them), pointed **all five** SG calls at the shared module — the impedance work added four beyond `main`'s one — and kept the branch's own appends of `frequency_resonance_G` / `half_bandwidth`. The magnitude-path band is now computed only for the error flags, so `index_peak_fit`, `frequency_resonance` and `Qfac_fit` are dead here; left in place rather than editorialising inside a cherry-pick. Verified the substituted spline is bit-identical on the snapshot sweeps. |
| `066757f` | both `consume_queue_GB_multi` (branch) and `consume_queue_P_multi` (`main`) drained, in `worker.stop()` and in `_update_plot`. |
| `4265f75` | Tools menu: kept `Conductance Data` and `Impedance Fit (live)`, added `Raw Data View` first as on `main`. |
| `0ce8a69` | the sweep dump. This branch writes a **second** series, `g<n>.txt` with the divider's raw `V_MAG`/`V_PHS`, which the shared module could not name. Rather than fork `sweepDump.py`, the `prefix` parameter was added on `main` first (`0b6c6c3`) and `sweepDump.py` taken in its final form here, so **`0b6c6c3` is already carried inside this commit** and `git cherry-pick`ing it separately reports nothing to do. Both writes now sit inside the one `if SweepDump.is_enabled():` guard. |
| `b6061b0` | `core/averaging.py`. Kept this branch's scipy interpolate imports and dropped `from scipy.stats import trim_mean`, which had no other user here. `environment` was left at 10 at this point and lowered separately by `92ce817` below. |
| `92ce817` | `Constants.environment` 10 → 3, development only. ⚠️ This commit **predates** `b6061b0`, so it carries the superseded banner — the one blaming the buffer length for the lost outlier rejection, which `b6061b0` had already made false. Resolved by taking `main`'s current text instead of the commit's own, so the block is byte-identical on both branches and both say the true thing: the reason to restore 10 is purely metrological. ~~Restore `environment = 10` before any production build~~ — superseded on 2026-10-01: the production value is **8** (Marco), set on `main` by `3b78344` and cherry-picked here. |
| `f1b82c9` | The serial link-lost diagnosis and the firmware updater. **Code auto-merged; only `HANDOFF.md` conflicted, in three hunks.** The date line and the firmware-updater bullet took `main`'s text — the branch's copy still said *ship the `0.1.5a` image (POT 240)*, which is false on both branches now. The third hunk is the interesting one: this branch's §6 lags `main`'s by several sections that were never ported (skip-worktree, mixed line endings, headless GUI testing), so taking the incoming side would have smuggled all of them in under a code commit. Kept this branch's §6 and grafted **only** the new bullet, the one about a `QMessageBox` title being discarded on macOS. ⚠️ The conflict existed at all because `f1b82c9` is not single-topic — code, documentation and four firmware images in one commit, exactly what the corollary above warns against. |
| `3f7b2ac` | The single-mode axis origin. **Code auto-merged; only `HANDOFF.md` conflicted, and the branch's side of the hunk was empty.** The commit rewrites `main`'s §3 section on the real-time time axis, and this branch has never had that section — its §3 is the slim one, deferring shared documentation to `main`. Git could not find the context and offered to insert **390 lines** of `main`'s §3 wholesale: Raw Data View, Peak Data View, the palettes, the lot. Kept this branch's side, i.e. changed nothing here. The CHANGELOG entry travelled on its own and carries the reasoning. |

#### Why not `git merge main`

It conflicts on CHANGELOG.md, HANDOFF.md, README.md, conductance-calculation.md, constants.py,
Multiscan.py, worker.py, mainWindow.py and the PeakFrequencies files — and, where there is no
textual conflict, it **silently** deletes branch-only files (`sweep_data/plot_conductance.py`, until its removal on
2026-12-17), restores the three dead
Qt-Designer UI files and re-tracks `Calibration_5MHz.txt`. Verified with
`git merge-tree --write-tree`.

Cherry-pick conflicts, by contrast, are the real ones only: where work on `main` touches the same
lines as the impedance work. `processors/Multiscan.py` is where the two lines of work actually meet.

**Corollary for whoever works on `main`: small, single-topic commits.** Cherry-pick operates per
commit, so one commit mixing three unrelated changes forces all three conflicts to be resolved at
once.

⚠️ **And one trap that has nothing to do with the two branches: untracking a file DELETES it on
every other clone.** `git rm --cached` leaves the file on the machine where you ran it, but the
commit records a deletion, so every checkout that pulls it removes the file — `.gitignore` does not
protect it. It already happened once with `data_test/`. It is also why
`software/openQCM/config.txt` is still tracked even though it is per-machine noise: it is read with
`loadtxt` at start-up by both `MultiscanProcess` and `SerialProcess`, so a clone without it does not
run. Before untracking anything, ask what reads it.

### Merging this branch into `main`, when the day comes

Revert the revert **first**, then merge:

```bash
git checkout main && git revert --no-edit 1b3fe81   # puts PR #1/#2 content back
# then merge the PR, which becomes clean
```

Resolving a direct merge by hand instead is dangerous: wherever there is no textual conflict git
keeps `main`'s deletions, leaving a hybrid that compiles and measures wrong.

## 1. Software architecture

**Multiprocessing** pipeline that keeps acquisition separate from the UI:

```
Serial/Multiscan/Calibration process  →  Worker (queues → ring buffers)  →  MainWindow (Qt, 50 ms timer)
        (child process)                                                        PyQtGraph + CSV
```

Package `software/openQCM/`:
- `core/`: `constants.py` (config), `worker.py` (multiprocessing, ring buffers), `ringBuffer.py`,
  `resonance.py`, `averaging.py`
- `processors/`: `Serial.py` (SerialProcess), `Multiscan.py` (multi-overtone; conductance on the impedance branch), `Calibration.py` (peak detection), `Parser.py`
- `ui/`: `mainWindow.py` (controller, ~4000 lines), `mainWindow_ui.py` (**programmatic UI builder**,
  GUI redesign R1; the old generated `mainWindow_new_ui.py` stays as reference only), `theme.py`,
  `popUp.py`, `rawDataView.py`, `peakDataView.py`, `dataLogView.py`, `plotMenu.py`, `widgets.py`,
  **`impedanceFitWindow.py`** (branch only)
- `common/`: `fileStorage.py`, `logger.py`, `architecture.py`, `switcher.py`, `sweepDump.py`
- Entry point: `run.py` → `openQCM.app.OPENQCM().run()`

### The shared modules are documented on `main`, not here

`core/resonance.py`, `core/averaging.py`, `ui/plotMenu.py`, `ui/widgets.py`, `common/sweepDump.py` and
the three auxiliary views all arrived from `main` on 2026-07-29. **Their rules live in `main`'s
`HANDOFF.md` §1 and §3** — the band may only be computed in `resonance.py`, the chevrons are painted
because Qt 5.9.7 ignores the CSS-triangle trick, a combo popup is two widgets and the container is not
reached by the window's style sheet, and so on. Documentation about shared code does not travel, so it
is not repeated here; read it in the other worktree.

What is specific to this branch:

- ⚠️ **N-SCALE divides dissipation here and only frequency on `main`.** The one place the two
  branches are meant to behave differently. Specified, not drift; do not reconcile it in either
  direction. `main`'s HANDOFF §3 carries the rest of the control's rules, and the shared gate reads
  which contract to assert from the environment so it runs on both worktrees.

- **Multiscan display defaults** (2026-12-21, `d17aa9b`, Marco). At launch the dissipation panel shows Γ,
  and START in multiscan turns N-SCALE on. After the warm-up `_auto_reference_step` sets the reference
  of each overtone from its first finite F and D. It is called before the redraw, outside the
  reference-set branch: a first version placed it inside that branch, where it could never run while
  the flag was still False, and the bench run caught it. Three `Constants` switches turn each one off.
- **MERGE F/D** (frequency and dissipation in one plot) was tried on 2026-12-21 and removed the same day
  at Marco's request (CHANGELOG). Lesson kept in case a twin-axis plot comes back: linked pyqtgraph
  ViewBoxes push their ranges to each other, aligned by screen geometry, and each push turns the
  receiver's autorange off. Give one ViewBox the X axis, and unlink hidden plots.

- **Six plot targets over five scenes**, against `main`'s four over three: `_pltG` and `_pltGB`, the
  impedance dock's two views, join `_plot_menu_targets` and their canvases join the right-click
  connections. Worth knowing because the scene-scoping rule in `main`'s HANDOFF §3 bites harder the
  more canvases a window has — and `ui/impedanceFitWindow.py` attaches `PlotMenu` **per tab**, which
  is five more scenes again.

- ⚠️ **`_conductance_data_plot` (removed 2026-12-17 with Tools → Conductance Data) was the only
  caller of `window_pro` left after the log-viewer retirement** (2026-08-27). It had copied `_raw_data_plot`'s `self.window_pro.hide()`, which
  `main` removed in the same port without being able to see this copy. Worth remembering as the
  shape of the risk: a branch-only method that begins as a copy of a `main` method keeps its bugs
  and loses its fixes.

- **The impedance chain is `processors/impedanceChain.py`** (2026-12-17, `7f154f4`), a mixin that
  `MultiscanProcess` inherits and single mode will too: the AD8302 conversions, the phase fold and offset,
  the exact inversion, G/B, the maximum and half-height width of G, the measurement method
  (`_publish_resonance`) and the G/B message (`impedance_sweep`). It was moved out of `elaborate_multi`
  unchanged (replay identical) so that there is one chain, not a copy per process; change it there.
  The per-overtone state (latched fold, fit counters, log de-duplication) lives on each process object.
- **`elaborate_multi` is where the two lines of work meet.** The impedance work added **four** more
  Savitzky-Golay call sites beyond `main`'s one (the phase, `Vmag_corr`, `Vphase`, the raw `Vmag`); all
  five go through `resonance.savitzky_golay` (the two that remain live are in `impedanceChain.py`). The magnitude-path band is computed only for the error
  flags: what gets logged is the conductance-derived pair, so `index_peak_fit`,
  `frequency_resonance` and `Qfac_fit` are dead here.
- **No extra baseline site is left.** The V_MAG baseline in `sweep_data/plot_conductance.py` went with
  that script (2026-12-17); `baseline_coeffs_Vmag()` in `Multiscan.py` went with OPTIMIZATION_PLAN E1
  (`9440312`): it was refitted on every sweep and its result was never read.
- **The sweep dump writes a second series** here, `g<n>.txt` with the divider's raw `V_MAG`/`V_PHS`.
  It goes through the shared module via its `prefix` parameter, which was added on `main` first
  (`0b6c6c3`) precisely so this branch needs no copy of `sweepDump.py`.
- **`ui/impedanceFitWindow.py`** is branch-only: one tab per overtone like Raw Data View, all overtones
  refitted per tick because the table shows them all, only the visible tab drawn.
  Worth folding in next time that file is touched.

## 2. Branches

- **`main`**: development line. Reconstructed history (`v0.1.5` → `v0.1.6-dev` → `v0.1.6-dev-073`)
  plus all current development (entry point, serial connection, dependencies, README, fixes).
- **`impedance-analysis`** (tags `v0.1.6G-test`, `v0.1.6G-pre-merge`): experimental
  conductance-based impedance feature.
- ✅ **The impedance branch is aligned with `main`** (merge of 2026-07-27, from `main` at 52a42a9).
  It now carries the full `main` line — `run.py`, serial connection Steps 1–2,
  requirements/environment, GUI redesign, trimmed-mean averaging, responsive calibration
  cancellation, firmware 0.1.5a — on top of the conductance feature. Since 2026-07-28 `main`'s
  changes reach this branch by **cherry-pick**, never `git merge main` — see "Working with `main`"
  at the top of this file.
  The two branches stay separate until a merge `impedance-analysis → main` is decided.

## 3. Current state on `main`

### Serial connection (refactored) — how it works now
The serial connection is a **dedicated feature** (explicit connect, independent from the operation
mode). Methods in `software/openQCM/ui/mainWindow.py`:
- `_setup_serial_connection_ui()` — creates the **Connect/Disconnect** and **Refresh** buttons at
  runtime (in the Start/Stop row) plus the connection state.
- `_toggle_serial_connection()` — Connect: per-port lock file (`_acquire_port_lock`, `fcntl` on Unix)
  + open a **persistent exclusive** handle `_serial_lock` (`_open_serial_lock`), then firmware check.
  Disconnect: close `_serial_lock` + release the lock file.
- `_serial_write()` / `_serial_query()` — the GUI queries (set temperature, TEC on/off, PID, firmware)
  write/read on `_serial_lock` instead of opening the port ad-hoc.
- **Hand-off**: `start()` closes `_serial_lock` (gives the port to the acquisition process);
  `stop()` calls `_reacquire_serial_lock()` before the shutdown queries.
- `_refresh_ports()` — rescans devices; **Start** is enabled only once connected (`_enable_ui`).

### Also done on main
`run.py` entry point; full README; `requirements.txt` / `environment.yml`; Raw Data fix
(restored the functional `sweep_data/*.txt`); **robust trimmed-mean averaging** of the raw
acquisition buffer; **observable plots default to Y autorange** in development
(`Constants.plot_force_yrange`); **responsive peak-detection (calibration) cancellation**
(ported from Q-1 v3.0 — Stop now interruptible mid-sweep, clean shutdown); **GUI theme system
dark/light** (`ui/theme.py` + View → Theme menu, Phase 0 of the GUI redesign) — all see §5 and CHANGELOG.

### Asking the board a question while it may still be talking

⚠️ **The board sweeps once per command and reads serial only at the top of `loop()`**, so a sweep
runs to completion whatever the host does. Stopping an acquisition kills the host's child process;
the **board keeps sending** for the rest of the sweep — about 1.8 s per overtone on this instrument.
A question asked in that window comes back answered with `amplitude;phase` data.

`reset_input_buffer()` does not help: it empties what has arrived, not what is still coming. Three
things fix it, and all three are needed.

- **`_drain_serial()`** waits for the line to fall silent (`serial_quiet_ms` = 250) before every
  query, giving up after `serial_quiet_timeout_s` = 6 s. It runs inside `_serial_query`, so every
  command benefits. Simulated against a board streaming for 1.8 s: 1360 bytes drained, then the real
  answer parsed.
- **`'Q'` ends the sweep in progress** (firmware 0.1.5c). `_reacquire_serial_lock` sends it.
  ⚠️ **Measured at the bench 2026-09-01, it saves nothing here, and the numbers are below.** Keep it
  anyway — it is the right primitive and costs one write — but do not count on it. ⚠️ Only when the
  reported version is one that knows the letter:
  on older firmware `'Q'` has no branch and falls into the sweep parser, where `atol("Q")` is 0 and
  `freq_start` is silently overwritten. ⚠️ **It does not start a scan** — `message` is latched only
  after the **third** field, so a single letter never begins a sweep, and every real sweep command
  re-sends all three. That is the difference from Q-1, whose parser did latch and whose `'F'` really
  could set the board off from 0 Hz; the note here claimed ours behaved the same way, and it was
  wrong. Verified on hardware 2026-09-01: a `0.1.5a` board, which has no branch for `'S'`, answers
  nothing and keeps working. The firmware still gives `'Q'` an explicit no-op branch, because not
  clobbering `freq_start` costs nothing.
  **The fallback is verified on hardware** (2026-09-01, a board deliberately downgraded to
  `0.1.5b-TEST`): no `'Q'` is sent, the drain alone does the work — `Drained 7172 bytes` — and the
  firmware version and the board number both come back correct afterwards, in single mode, in
  multiscan and after a peak detection.

  ⚠️ **And then the same 7172 bytes appeared with `'Q'` working, which is how the following was
  found.** Two defects, one after the other, and the second is the one that matters:

  1. The `'Q'` write sat inside the **`except`** of `_reacquire_serial_lock`, so it could only run
     when re-opening the port *failed* — and a failed `_open_serial_lock` raises with the handle
     still closed, so even there the write would have failed. **`'Q'` had never been transmitted.**
     Four bench sessions passed over it because the drain produced the right answer regardless: the
     feature was dead and its own fallback hid the symptom. Moved to the success path, where it now
     logs `Stop-sweep sent to firmware <version>`.
  2. With it genuinely transmitting, the drain reported **7172 bytes again, the same to the byte**.
     The drain now logs its duration, and that is what explains it: **414 ms total, 268 ms of which
     is the unconditional quiet window**. The bytes read out in ~146 ms — seven turns of a loop
     polling every 20 ms — so on USB CDC they were already buffered; a board still sweeping would
     have run past 1500 ms.

  The firmware is not at fault: its poll is correct and correctly placed, at the end of an iteration
  so a break never lands mid-line. **The sequence is what makes the letter late.** The parent regains
  the port only after the child releases it, and the child releases it once the board has finished,
  so `'Q'` always arrives to an idle board. A timely one would have to be sent by the **child**, and
  its entire prize is those ~146 ms, since the 250 ms quiet window stays either way. Not worth
  restructuring the stop path for — but if anyone ever wonders why `'Q'` seems to do nothing, this
  is why, and the answer is not "the firmware ignores it".

  ⚠️ **The drain is the mechanism that recovers the port, and always was.** Read the two numbers on
  its line together: a total close to the quiet window alone means backlog, a total far above it
  means the board is still talking. The count on its own cannot tell those apart, which is exactly
  how this went unnoticed.
- **`_board_busy()`** keeps a busy board from being reported as an old one. An unrecognised reply used
  to reach the "no firmware information" branch, which answers *Please update firmware version* — the
  wrong problem to send someone looking for. Two signs, either is enough: the port never fell silent,
  or the answer carries a semicolon, which no version and no identification number does and every
  sweep line does.

⚠️ **A peak detection ends without going through `stop()`** — the completion path calls only
`_enable_ui(True)` — so it is the one place that has to call `_reacquire_serial_lock()` itself.
Without it the GUI never takes the port back and the two device queries stay greyed out until the
user disconnects and reconnects.

### ⚠️ `_update_legend` is multiscan-only (2026-12-17)

The F/D legends hold one entry per drawn line, and pyqtgraph paints each entry from its line's style. An entry
whose line is `None` raises on every repaint (`'NoneType' object has no attribute 'opts'` in the terminal).
The overtone buttons reach `_update_legend` in single mode too, through `_update_scan_selector`. So it returns
unless the source is multiscan, and it skips lines not created yet. Single mode's legend belongs to START and
Clear (`_update_legend_single`). `tests/test_legend.py`.

### A board unplugged during a run: the process ends, the window follows (2026-12-17)

`_flag_error_usb` does **not** mean unplugged: timeouts, corrupt lines and TEC command failures raise it too. The
observable is the device node. `_link_lost()` (`Multiscan`, `Serial`) ends the loop only when a sweep failed and
`get_ports()` no longer lists the port. The GUI side is `_acquisition_watch`, set by `start()` for single and
multiscan, cleared by `stop()`. On a tick where it is set and `worker.is_running()` is False, `_on_acquisition_ended()`
runs STOP, then goes to Disconnected (port gone) or warns (port present). Measured: 0.17 s from the node vanishing to
the process ending. Branch `d74ac6d`, `main` `8eeb63d`.

### A firmware update kills the handle, and the window has to know

Reprogramming the Teensy **re-enumerates the USB device**. macOS tears the device node down and
recreates it, so the persistent handle the GUI holds is dead from that moment: every read raises
`OSError(6, 'Device not configured')`.

⚠️ **The port name does not change.** Measured on 2026-09-01: `/dev/tty.usbmodem131313201` before
the update and the same string after. So the combo box still lists the right entry, the label still
says *Connected*, and nothing on screen suggests anything happened — the handle onto that name is
simply gone. That is what made the fault read as a firmware problem instead of a connection one.

⚠️ **`_can_query_device()` cannot detect this**, and no amount of tightening will make it. pyserial's
`isOpen()` returns the `is_open` flag, set by `open()` and cleared by `close()`; it never probes the
device. After a re-enumeration the flag is still `True`, so the menu entry stays enabled and the
query goes ahead. Only an actual read finds out.

`_drain_serial` therefore returns **three** outcomes, not a boolean:

| outcome | what happened | how long it takes | what the operator is told |
|---|---|---|---|
| `DRAIN_QUIET` | the port fell silent | the backlog, then 250 ms | nothing, the query proceeds |
| `DRAIN_BUSY` | it never fell silent | the full 6 s timeout | *the board is still sending data*, wait |
| `DRAIN_LINK_LOST` | the handle raised | ~0 ms | *the connection was lost*, reconnect |

⚠️ **The elapsed time is the observable, and it is printed for that reason alone.** The two failures
used to collapse into one `False`, and the count of drained bytes cannot separate them — the clock
can, by four orders of magnitude. This is the same lesson as `'Q'`, one layer out: a wrong outcome
that looked right because its fallback produced a plausible message.

`_board_busy()` now claims busy only for `DRAIN_BUSY`; `_link_lost()` covers the third case and
`_report_link_lost()` takes the window to Disconnected, because a GUI claiming *Connected* over a
port that is gone is the state that produced the wrong diagnosis in the first place.

And the updater does not wait to be told: `_run_firmware_updater()` gives the handle up as it
launches the loader. The launcher returns when the loader is **on screen**, not when the board has
been flashed, so there is nothing to wait for and nothing to detect — the connection is forfeit the
moment the operator starts. Declaring it there is cheaper and more honest than discovering it later.

### The machine identification number, and where it lives

`firmware/openQCM_Next_SerialNumber/` writes it into the Teensy EEPROM. Flashed once per board,
then the operational firmware goes on top — the EEPROM survives the reflash.

Four bytes, **the layout the Q-1 uses, byte for byte**, so a board is read correctly by either
tool: `[0]` magic `0xA5`, `[1]` series, `[2]` unit high, `[3]` unit low, big-endian.

⚠️ **The format is `SSNN`, one compact integer with no separator** — series without leading zeros,
unit always two digits: series 20 unit 52 is `2052`, and the board after `2099` is `2100`, series 21
unit 00. `sprintf(buf, "%u%02u", series, unit)`. Valid range 100–25599. The older `SERIES-NNNN`
form (`20-0055`) is obsolete and must not appear in firmware, serial output, logs or GUI.

The operator sets **one macro**, `OPENQCM_SERIALNUMBER`; series and unit are derived from it at
compile time (`/100`, `%100`), so the two cannot disagree. A `#error` rejects anything outside the
range — verified, it fires at 99 and at 25600. An existing number is never overwritten without a
`Y` on the serial monitor.

The verification line the programmer prints is `SERIALNUMBER = 2052`: a plain integer, no dash, no
leading zeros on the series.

**The operational firmware only reads it.** Command `'S'` replies with the number (`1900` on both
worktrees' sketch) or with `NO_SERIAL` when the magic byte is absent — it never invents or writes
one.

The command arrived with `0.1.5b`; `0.1.5c` added `'Q'`; `0.1.5d` fixed the sweep average; the current pair is
**`0.1.5e`**, which fixed the DDS frequency (see "Firmware 0.1.5d" and "Firmware 0.1.5e" below). Each version is its own pair of folders,
production and no-TEC `-TEST`:

| folder | state |
|---|---|
| `openQCM_Next_py_0.1.5e_teensy` + `_TEST_` | ⭐ **current** — `'S'`, `'Q'`, the reset sweep sums and the integer DDS tuning word, what `Constants.FW_VERSION` expects |
| `archive/firmware/openQCM_Next_py_0.1.5d_teensy` + `_TEST_` | superseded — its DDS tuning word is a float, the frequency step is not 1 Hz. |
| `archive/firmware/openQCM_Next_py_0.1.5c_teensy` + `_TEST_` | superseded — its average carries 1/500 of the previous point. |
| `archive/firmware/openQCM_Next_py_0.1.5b_teensy` + `_TEST_` | superseded — `'S'` only. |
| `archive/firmware/openQCM_Next_py_0.1.5a_teensy` + `_TEST_` | superseded — neither. |

⚠️ **A version bump means a new folder, not an edit in place.** A folder named for a version whose
firmware reports a different one is the kind of thing that costs an afternoon on a bench — it
happened once here already, on 2026-08-31, and was undone the same day.

⚠️ **A disabled menu entry needs its colour said explicitly.** Once the style sheet sets a colour on
`QMenu`, Qt stops applying its own disabled palette to the items, so an entry that cannot be clicked
still *looks* like one that can — which reads as a bug rather than as a state. `QMenu::item:disabled`
and `QMenu::item:selected:disabled` are in `theme.qss` for that; the second stops the highlight
following the cursor over an entry that would do nothing, because an item that lights up and then
ignores the click is worse than one that never lights up.

⚠️ **Both menu queries are greyed out unless the board can answer** — `_can_query_device()` is the
single predicate, and it drives **both** the menu state and the two methods' own guards, so a greyed
entry and a refused query cannot disagree about what the instrument is doing.

It is not `_serial_connected`. `start()` hands the port to the acquisition process by **closing the
handle without dropping the reference**, so `_serial_lock is not None` stays true while the child
owns the port; whether it is **open** is what decides, together with the run state.

⚠️ **The refresh belongs to `_reacquire_serial_lock()`, not to `stop()`.** `stop()` calls
`_enable_ui` *before* `worker.stop()` and a second before the port comes back, so the menu state it
computes is a second out of date — after a Stop or a finished peak detection the entries stayed grey
even though the instrument was in standby. Every path that regains the port ends in
`_reacquire_serial_lock`, which is the one place that sees the true state; handing the port over in
`start()` greys them immediately for the same reason. They talk to the
board over the persistent handle, so they need an open port and an idle acquisition: while a
measurement runs the child process owns the port. Disconnected, the firmware query used to run
anyway and come back empty, which that code reads as "no firmware information" and answers with
*Please update firmware version* — a closed port reported as an out-of-date board, which is the
wrong problem to go looking for. The runtime guards inside both methods stay: a menu item can be
reached by a shortcut, and the automatic query on connect does not go through the menu at all.

**The host side**: `Tools > Check Board Serial Number`, and the same query run silently on connect.
Three outcomes, and they are not the same thing — no valid answer at all is a firmware older than
0.1.5b, `NO_SERIAL` is a board whose EEPROM was never written, anything matching `^\d{3,5}$` inside
100–25599 is the number. It goes under the brand in the sidebar (`lblSerialNumber`) and into the
window title.

⚠️ **NEXT's `PopUp` has no `info()`** — that is a Q-1 method, and the port used it: the success path
raised `AttributeError` the first time the menu entry was clicked. The NEXT equivalent is
`info_not_blocking()`. It survived verification because every outcome had been exercised with
`auto_mode=True`, the mode that skips all four popups. Driving a dialog-bearing path headlessly
needs `PopUp` swapped for a recorder anyway — `PopUp.warning` is modal and hangs the run.

⚠️ **The window title has two independent suffixes** — the board number, which arrives on connect,
and the datalog filename, which arrives on START — so it is composed in one place,
`_window_title()`. Writing either of them straight into `setWindowTitle` is how one erases the
other.

⚠️ **`Constants.FW_VERSION` moves with the firmware.** The host compares the reply to `'F'` against
that string and pops a firmware-update warning when it does not match, so a version bump that stops
at the sketch turns into a warning on every connect. It is `'0.1.5e'` now (since 2026-12-22).

#### Bench verification — complete, 2026-09-01

Every scenario has been run on hardware. Recorded because re-running them costs a board downgrade
and an EEPROM wipe each.

| scenario | board | result |
|---|---|---|
| number valid, connected and idle | 1900, `0.1.5c` | popup, `S/N 1900` in the sidebar, `[1900]` in the title |
| the two entries greyed | — | greyed while disconnected and while acquiring, active when idle; the number stays in the title throughout |
| standby after a Stop | 1900, `0.1.5c` | both entries answer at once, single and multiscan |
| standby after a peak detection | 1900, `0.1.5c` | answers without a reconnect — the path that does not go through `stop()` |
| firmware that does not know `'S'` | `0.1.5a-TEST` | empty reply → *needs firmware 0.1.5c or later*, and nothing else |
| EEPROM cleared | `0.1.5c-TEST`, magic byte zeroed | `NO_SERIAL` → `S/N not programmed`, no number in the title |
| `'Q'` on the no-TEC variant | `0.1.5c-TEST` | the letter is sent and logged; it saves nothing — see the measurement above |

⚠️ Two of these look like failures in the log and are not. A `0.1.5a` board prints
`Board number response: '' (raw '')` **twice** for one connection — that is the connect handshake
and then the operator's own menu check, 2.24 s apart, which is why the line carries `[auto]` or
`[menu]`. And a drain line that does **not** appear at all is the best outcome, not a missing one:
it prints only when it discarded something.

The sketch that clears the magic byte is deliberately **not** in the repository — a tool that erases
a board's identity should not be lying around — so it gets rewritten each time. Twenty lines:
`EEPROM.write(0, 0x00)` guarded by a read of the same byte, then a `MAGIC = 0x..` line every three
seconds so the serial monitor confirms it.

⚠️ **Every reply is parsed by `_first_reply_line()`, not by `rstrip('\r\n')`.** That was the rule
for the firmware version and it only strips the **trailing** terminator: a leading blank line, or a
second line after the one that matters, survives it and then fails an exact comparison for a reason
nothing on screen explains. The branches that raise the update warning printed nothing either, so a
wrong answer and no answer at all looked identical from outside — they log the raw reply now.

The comparison is `_firmware_is_current()`, **one function** — the check appears four times in
`get_firmware_version` and a rule spelled out four times is a rule that drifts. It accepts
`FW_VERSION` and, while `Constants.accept_test_firmware` is on, `FW_VERSION + '-TEST'`: the
prototype board answers `0.1.5e-TEST` once reflashed (`0.1.5d-TEST` until 2026-12-22) and used to raise the update warning on every connect, though
it speaks the whole protocol. The suffix says which board is on the bench, not that the firmware is
older.

⚠️ **`accept_test_firmware` is a development switch.** `False` on `impedance-analysis` since 2026-12-22 (`14798d3`), still `True` on `main`.
A shipped instrument must not accept a prototype firmware without saying so. It sits next to
`FW_VERSION` in `constants.py`, under a banner, and turning it off is one line: the check then
rejects `-TEST` and everything else that is not an exact match.

⚠️ The copy of the programmer in the Q-1 repository is still **v2.0**, which writes the same bytes
but prints the obsolete dashed form. The specification calls for v2.1 there. Until that is updated
the two sketches agree on the EEPROM and disagree on what they print.

### Firmware 0.1.5d — each point's average no longer carries the previous point (2026-10-02)

In `0.1.5a`, `0.1.5b` and `0.1.5c` (and their `-TEST` variants) the two sums of the sweep average,
`value` and `value2` — 500 ADC readings per frequency point, magnitude and phase channel — were
globals set to 0 at power-up and **never reset**. After the division they held the mean just
printed, so each point's sum started from it: printed `v_i = m_i + v_(i−1)/500`. On a slowly varying
signal that is `m·500/499`, **+0.2 % on the counts of both channels**; the first point of every sweep
also carried 1/500 of the last point of the sweep before, i.e. of another overtone. `0.1.5d` sets
both sums to 0 before each point's readings; nothing else changes (averaging, wire format,
commands). Found by Marco, 2026-10-02.

What +0.2 % of the counts means downstream — from the host's conversion formulas
(`_Vmag_bit_mag`, `_Vphase_bit_phase`) applied to the range of the 2026-09-11 sweeps, **not
measured**: V_PHS is proportional to the counts, so the phase reading `(1.8 − V_PHS)/0.01` comes out
0.18–0.37° low; `V_MAG + 0.61069 V` is proportional to the counts, so V_MAG reads 0.8–2.8 mV high and
the divider magnitude `M = R17·10^((V_CP − V_MAG)/0.6)` 0.3–1.1 % low. The amplitude method of `main`
should barely see it — a near-uniform scale factor moves neither a peak nor a −0.3 dB width; not
verified — while the exact inversion of this branch does, because near resonance `R_q = M·cos φ − R17` is a
difference of close numbers.

⚠️ **Every dataset acquired before 0.1.5d carries it** — all the campaigns in `research/` on this branch included.
Within one sweep the recursion is exact and can be undone offline: `m_i = v_i − v_(i−1)/500`, on the
counts or on V_PHS and `V_MAG + 0.61069 V`, which are proportional to them (the first point only up to
1/500 of the previous sweep's last point; the firmware prints two decimals).

### Firmware 0.1.5e — the DDS follows the commanded frequency (2026-12-22)

Up to `0.1.5d`, `-TEST` variants and the 2022 `0.1.5` included, `SetFreq()` kept the AD9851 tuning word,
`frequency · 2^32 / 125 MHz`, in a 32-bit `float`. A float has 24 significant bits and the word needs up to
31, so it was rounded to a multiple of 16 … 128 and the output frequency to a grid. A sweep commanded at
1 Hz per point was really:

| overtone | grid [Hz] | steps between points [Hz] | distinct frequencies of 18 001 | max error [Hz] |
|---|---|---|---|---|
| 1 | 0.47 | 0.93 or 1.40 | 18 001 | 0.23 |
| 3 | 0.93 | 0.93 or 1.86 | 18 001 | 0.47 |
| 5 | 1.86 | 0 or 1.86 | 9 665 | 0.93 |
| 7 | 3.73 | 0 or 3.73 | 4 833 | 1.86 |
| 9 | 3.73 | 0 or 3.73 | 4 832 | 1.86 |

The mean step is 1 Hz, so the axis does not drift. `0.1.5e` computes the word in 64-bit integers, rounded to
the nearest: at most 0.015 Hz from the command (half a DDS step). Nothing else changes: sweep, averaging, wire
format, commands. Peak Detection (500 Hz steps) was never affected in practice.

**Verified without a board**: the sketch's own `SetFreq()`, run on the host at every integer frequency below
62.5 MHz, sends the nearest word every time (the `0.1.5d` one does on 3 % of them); the compiled function has no
floating-point instruction left; the same toolchain rebuilds the committed `0.1.5d` images byte for byte.
⚠️ **Not run on a board yet**: to do at the first reflash — `'F'` answers `0.1.5e`, Peak Detection and a
multiscan run as before, sweep time unchanged. Boards must be reflashed; until then the software offers the update.

⚠️ **Every dataset acquired before 0.1.5e carries it** — all the campaigns in `research/` and the paper's data
included. The effect on the results is small: on the 45 sweeps of 2026-09-11, correcting the axis in full moves
the maximum of G by ≤ 1 Hz and the PS Lorentzian by ≤ 0.16 Hz on f_res and ≤ 0.61 Hz on Γ (worst case n = 9), with
no change of fold or fallback. The real axis of any dump of a 125 MHz board can be rebuilt offline:
`real_axis()` in `research/air-ipa-water-1920-2026-09-11/scripts/dds_step_staircase.py`, which prints both tables.
⚠️ Do not interpolate the samples on a new grid to correct it: that reshuffles the noise and moves the maximum of G
by up to 43 Hz for reasons that have nothing to do with the axis.

The adaptive-sweep firmware got the same fix on its own branch, `impedance-analysis-sweep-adaptive`: `0.1.5e-SEG` and
`0.1.5e-SEG-TEST` (PR #12, merged 2026-12-22), not run on a board either.

### ⚠️ TEST-ONLY firmware variant (no-TEC board) — temporary, will be removed
`firmware/openQCM_Next_py_0.1.5e_TEST_teensy/` (`0.1.5e-TEST`) is a **throwaway internal
variant** for a special bench board that **does not mount the TEC section**. It is a copy of the
production firmware of the same version with all MTD415T/Serial1, MCP9808, fan and TEC-pin code removed (on a
no-TEC board those blocking Serial1 reads stall the sweep), and the temperature field **simulated**
(`25.00 °C` baseline + slow ±`0.05 °C` wobble; `#define USE_INTERNAL_TEMP` switches to the real
Teensy 4.0 die temperature). The DDS/ADC sweep engine and the host wire format are unchanged
(`temperature;status(0);error(0);s`), so **no software change is needed** and TEC commands are
accepted as no-ops. **Do not build features on this variant.** It exists for a prototype board and
will be deleted once that board is retired — but it is **kept in step with production while that
board is in use**: a change to the host/firmware protocol goes into both sketches, as the `'S'`
and `'Q'` commands did on 2026-08-31. Production firmware is
`firmware/openQCM_Next_py_0.1.5e_teensy/` (since 2026-12-22; the integer tuning word went into both sketches,
as the reset sweep sums did with `0.1.5d`).

## 4. `impedance-analysis` branch (`1.0.0-rc.1`, formerly 0.1.6G) — detail

**First release** (Marco, 2026-12-22): it comes from this branch, as `1.0.0`. A major because F, D and Peak Detection changed and
the data are no longer directly comparable with 0.1.5. `Constants.app_version` is the only place that holds the version: window
title, About, update check. State of the checks and findings: [`docs/VERIFICATION_1.0.0.md`](docs/VERIFICATION_1.0.0.md).
**Next session: its section "Next session — start here"** (three decisions, then the runs on the instrument).
- **Update check** (`common/updateCheck.py`, `b3ab3ee`): standard library, announces only a newer version, a release candidate comes
  before its release, no page never stops the launch. `pandas` is no longer a dependency.
- **Program log**: `logged_data/openqcm-next.log`, 1 MB and three old files (`b66e127`; before, `openQCM Next Python SW.log`, without a limit).
- **With no resonance the sweep window wanders**, left as it is until tried on the instrument (Marco, 2026-12-22): simulated in single
  mode, 1–2 kHz per sweep (not 12 kHz per cycle, as noted earlier), and in one case of three it did not come back with the
  crystal; STOP and START bring it back. Proposal: hold the window when the sweep has no real peak.

**What it is**: impedance measurement via the **conductance spectrum G(f)** derived from the AD8302
MAG/PHASE signals (software post-processing; same firmware/protocol as the classic method).

**Where in the code (on the branch)**:
- `software/openQCM/processors/Multiscan.py` — the **exact** complex-divider inversion:
  `_phase_offset_fold` (conditional unfold; its predecessor `_phase_signed` was removed in `be89ac3`),
  `_RX_exact`, `_G_exact`, `_B_exact`,
  `parameters_finder_impedance_exact()` and `_half_bandwidth_G_exact()`. Wired into
  `elaborate_multi()`: the exact spectra are computed **once** and used both for the
  **published** resonance frequency / dissipation and for the live panel, so the two can
  never disagree. The RAW absolute `V_MAG` chain (`Vmag_raw_result_fit`) feeds the inversion;
  the baseline-corrected one is only kept for the classic amplitude path.
- `software/openQCM/core/lorentzian.py` — **the default measurement method** since 2026-12-17 (it was an
  opt-in of 2026-09-16; no label calls it experimental since 2026-12-22): the phase-shifted Lorentzian on G, its gate and `publish()`; called from
  `Multiscan._publish_resonance()`. Tests in `software/tests/`
  (`cd software && PYTHONPATH=. python -m unittest discover tests`, 120 tests).
- `software/openQCM/ui/mainWindow.py` + `ui/mainWindow_ui.py` — the **live impedance panel**
  (right-hand dock): `_build_impedance_panel`, `_update_impedance_panel`: G(f) over B(f) over the
  admittance locus B vs G (`pltG`, `pltSus`, `pltLocus`) in one vertical splitter, every pane collapsible
  by its handle; G and B share the frequency axis, x-linked. **In multiscan the amplitude, G and B plots draw
  each overtone around f_res / n** (2026-12-22, `a7ec749`, Marco): `overtone_axis` MOVES the sweep, it does
  not scale it, so 1 Hz stays 1 Hz, widths read as Γ and a shift Δf moves the curve by Δf/n. The centre is the
  f_res shipped with the last G and B (`overtone_centre`), the calibration peak only before the first one: on
  the bench that peak sat 1.7–3.5 kHz off, which made the old axis (f − `peaks_mag`) unreadable. Single mode
  keeps the absolute frequency (amplitude) and the offset from the calibration peak (G, B). Not taken: the axis
  f / n proper, which also narrows the curves by n (what the AWSensors software draws, judging from the B extremes of
  a screenshot). ⚠️ The amplitude sweep reaches the window as a plain list, G and B as arrays. The locus shows the shipped G and B per
  overtone with one dashed circle each, drawn by `ui/admittanceCircle.py` — the module shared with the
  live fit window, display only. **PS Lorentzian run** (2026-12-22, `779837e`): the phase-shifted Lorentzian on
  G and B together, f_res and Γ of the fit, diameter, tilt and position by linear least squares over ±3Γ. The
  circle of the published G_max and φ, used before, took its height from one point, B at f_res, which in air
  sits on the step of B at zero: rms distance of the points 18–28 % of the radius in air and 11–29 % in liquid, now
  2–8 % and 6–22 % (45 sweeps of 2026-09-11). In liquid what is left is the locus itself, not a circle (worst n = 3,
  the fold question, parked). Its R1 is 5–19 % above 1/G_max in air: the points span less in B than in G. **Other
  methods**: Taubin on the ±Γ core, which misses by 17 % on n = 1 in air where ±3Γ would give about 4 %; not changed.
  Black on the light theme, white on the dark one (`theme.PLOT["circle"]`); `LocusFramer` sets the range.
  ⚠️ The ±Γ core is centred on the published f_res from `get_fr_G_buffer`, NOT on `peaks_mag`, the calibration
  centre of the sweep, ~900 Hz off at the bench: a circle taken there was twice the fit window's. The locus had gone on 2026-09-16
  morning and returned that evening (Marco). **Tools → Conductance Data** (`actionConductance_Data`, the
  matplotlib/tkinter viewer of `sweep_data/plot_conductance.py`) was removed on 2026-12-17 (`d9edc19`,
  Marco): the three views above replace it.
- **Console** (2026-10-01, Marco: "il terminale è troppo verboso"): a run with the maximum of G prints no
  per-overtone line. Since 2026-12-22 (`21df28d`) neither does a published PS Lorentzian fit: only a rejected
  one is reported, `WARNING: F<n>, Lorentzian fit rejected (<reason>): maximum of G used`, at the first sweep
  and each time the fit is lost again, through `add_message()` only. The counts are in the tooltip of the source
  column of the live fit window. The per-overtone `Phase (overtone n): fold, delta …` diagnostic
  (with its circle residual and B jump) prints only with `Constants.LOG_PHASE_DIAGNOSTICS = True`.
- Data path `Multiscan → Parser.add_GB_multi → Worker.consume_queue_GB_multi → GUI`, one
  overtone per message, `f_r` and Γ travelling with each spectrum.
- **Datalog names** (`b66e127`, 2026-12-22, Marco), the same in both modes: `<ts>_multi.csv` and `<ts>_F<n>.csv` for the PS Lorentzian fit,
  `_max` for the maximum of G, `_legacy` for the amplitude method; n = 1, 3, 5, 7, 9 (`Worker._datalog_name`). ⚠️ Up to that day
  `<ts>_multi.csv` was the maximum of G, the default wrote `<ts>_multi_lorentzian.csv`, and the fundamental was `F0`.
- **The `_amplitude` comparison datalog is gone** (`6e578ea`, 2026-12-22; it was `817f847`, a test tool with `main`'s pair beside each run). What its
  columns were: `docs/impedance-analysis/datalog-quantities-2026-09-10.md`. A Legacy run logs the same pair.
- ⚠️ **Firmware of the datasets below**: every dataset in `research/` was acquired with firmware `0.1.5c`
  or earlier, whose sweep average carried 1/500 of the previous point (+0.2 % on the counts; §3,
  "Firmware 0.1.5d"). The numbers in those pages, `handoff-tables.md` included, contain it; within a
  sweep it can be undone offline on the dumps. They also carry the DDS staircase of every firmware up to
  `0.1.5d` (real step up to 3.73 Hz on n = 7, 9; ≤ 0.6 Hz on the fitted f_res and Γ; §3, "Firmware 0.1.5e").
- **Manuscript v0.5** (2026-12-21, `1ab55d5`; v0.4: `8279752` figures, `3035e3e` text): MDPI order (Introduction, Materials and
  Methods, Results, Discussion, Conclusions, back matter), eight figures (new Figs. 4, 6, 7, 8 approved by Marco from
  previews); prose tightened section by section to ≈3490 words (`8e75ea4`…`20e8490`), Table 1 in three columns.
  Conclusions re-read. No em dash in text or SI (`32eec1c`); line-numbered `arxiv/si_review.pdf` (`6d12012`); Methods 2.5,
  Data Availability and SI S3/S5 point to the instrument software as the implementation (`impedanceChain.py`,
  `lorentzian.py`; offline values agree to 1e-5 Hz, four documented differences; `d2082f3`). **Next sessions**:
  (1) SI Table S14 (bill of materials, 2026-12-22, `a339484`; S13 until the renumbering of the same day; 234 USD): only
  the suffix of the IM03 relay is open (IM03GR surface mount or IM03TS through hole); (2) before submission: the FAQ entry
  of openqcm.com on admittance spectra to be revised (it does not match the paper), consent and affiliation for the
  acknowledgment to be confirmed; full text of Landi 2026 (I2MTC) to be read (pending, Marco is looking for it); Scopus and Web of Science not
  searched; (3) optional DS-3 metadata (board and crystal, now "not recorded"; DDS clock 125 MHz, found in the raw sweeps, `b003026`);
  (4) Marco's step-by-step corrections from `main_review.pdf` / `si_review.pdf` (first round, figures and links, done on
  2026-12-22: `1eaa11f`, `ef641cb`, `96cafb2`, SI figures `49166d8`, `82595eb`, SI symbols and legends `6363105`; colours in `analysis/palette.py`; main-text figures carry no marks beside the data, the sweep on the fold
  threshold is in SI S3 only); (5) `REVISION_PLAN_v0.4.md`
  (independent review, now in the git history only, fact-checked 2026-12-21: nearly all claims reproduce). Marco chose path A: retrospective
  scope, KG as a consistency check passed with very good agreement, title "…dissipation tested in Newtonian liquids",
  abstract word-level edits only ("exactly", "a property of the electronics", "common to all the liquids"). Order:
  test bug `d3e2747`, R1 pipeline `d5e79c1` (`analysis/reproduce.py`, `compare_results.py`), review analyses
  `dc75e9b` `8b15843` (`notes/review_analyses_v0.5.md`), text **v0.5** `1ab55d5` and regenerated outputs `59f7c52`, all done
  2026-12-21; review versioned `47d0aba`. Main text then simplified (`782a189`, details to the SI, body ≈3140 words). R9 of the
  review closed 2026-12-22 (`17b5f3b`…`4effa5a`): authors and declarations, Table 1 with a source per cell, literature table in the SI
  (Table S1, old S1–S13 are S2–S14), Figs. 5–7, bibliography checked record by record, prior art to 2026-12-22. ⚠️ The novelty
  covers the quartz crystal microbalance only: gain/phase detectors were already inverted on other resonators (Khmelev 2018,
  same AD9851 and AD8302); `literature/novelty_assessment.md` starts with the update. Release tag: not for now (Marco).
  v0.3 archived and zipped in
  `~/Documents/openqcm-paper-backup_v0.3_2aa144d_2026-12-21.zip`. The v0.3 entry below still describes the pipeline.
- **Manuscript v0.3** (2026-12-18, `f67d6dc`): `research/paper/` — main text for Sensors (MDPI, Communication), SI,
  compiled PDFs in `arxiv/` (`main.pdf`, line-numbered `main_review.pdf`, `si.pdf`), the v2 analysis pipeline
  (`analysis/run_v2.py`, `run_glucose_kg3.py`, `make_figures_v2.py` → Figs. 2–4 and SI, `make_figures_v2b.py` →
  Figs. 5–9, `make_si.py` fills `supporting_information.template.md`, `md2tex.py`). Start from
  `research/paper/README.md`. Regenerate: `make_figures_v2.py`, `make_si.py`, `md2tex.py`, then pdflatex/bibtex in
  `arxiv/`. Style and decisions of Marco's review (concept first, numbers in support; no "from X to Y", no arrows
  in headings; only openQCM NEXT cited; no acquisition dates in the text) are in the v0.3 text itself. Open: SI S12
  bill of materials (placeholder), Bredée 1940 / NBS 1916 bibliographic details. Review workflow: Marco reads
  `arxiv/main_review.pdf` and sends corrections in chat; Fig. 1 source is `figures_v2/fig01_measurement_circuit.svg`
  (Inkscape). v0.2 text archived in `manuscript/archive/`.
- **First liquid run with both datalogs** (air → isopropanol → water, board 1920, 2026-09-10):
  `research/air-ipa-water-1920-2026-09-10/` — `impedance-vs-amplitude.md` with the Kanazawa–Gordon comparison, the two
  raw CSVs, the scripts. ΔΓ from this branch's D is within ±8 percent of the theory on overtones 3–9;
  the frequency from `argmax(G)` overshoots by 22–31 percent there (|Δf|/ΔΓ 1.2–1.35, Newtonian gives 1).
  The addendum of that page measures three f_s estimators on the same exact G in air: the half-height
  midpoint and the Lorentzian fit both sit **0.25–0.33 Γ below** `argmax` (the peak is skewed, tail to
  the right) — in liquid Γ that fraction is 200–600 Hz, the size of the overshoot. ⚠️ `fit_admittance.py`'s
  `gamma` is the full width at half height, 2Γ.
  ⚠️ That extrapolation was **measured and found wrong** on 2026-09-11 (correction in place in the page).
- **Second liquid run, with sweep dumps** (air → water → isopropanol, board 1920, same sensor, 2026-09-11):
  `research/air-ipa-water-1920-2026-09-11/` — four pages, seven scripts, the two datalogs in `data/`; the nine
  dumps (three per phase) as `data/sweep_dumps_2026-09-11.npz` (7.8 MB, byte-exact, `scripts/load_dumps.py`
  unpacks them; originals at `~/Documents/openqcm-next-data_20260911`). What it settled:
  - `datalog-as-acquired.md`: the datalog as acquired. ΔΓ within ±8 % of Kanazawa–Gordon on n = 3–9, Δf 17–29 % beyond it,
    |Δf|/ΔΓ 1.16–1.33 on the overtones — the same picture as 2026-09-10. D in air is twice the previous day's
    on the same sensor (26 / 10.4 / 8.6 / 9.1 / 9.0 ppm). The 3rd overtone in water alternates between two
    states 105 Hz and 7.7 ppm apart from 13:12: it is the fold test sitting exactly on its 0.88 threshold.
  - `raw-sweeps.md`: in liquid on n ≥ 3 the phase reading never reaches zero (minimum 9–45°) and its minimum
    is **smooth, not a fold** — slope 100 Hz from the minimum 5–40× smaller than 1 kHz away. The BVD model
    with the fitted R1, C0 agrees (a crossing exists only if R1 < 1/(2ωC0)). So the "no fold" branch is
    physically right there, and the two-state datalog is a borderline case, not a bug in the sign.
  - `fold-hypothesis.md`: always flipping at the phase minimum splits the liquid locus into two arcs (B step
    28–89 %) and leaves G untouched; always zeroing the minimum subtracts 9–45° and takes |Δf|/ΔΓ to 1.2–1.9;
    the air-measured offset applied in liquid moves the ratio by −0.02…−0.05. The process's rule is the only
    one that keeps a continuous arc — and its locus is still 5–18 % out of round.
  - `fs-estimators-liquid.md`: **none of the four estimators brings |Δf|/ΔΓ to 1.** argmax, half-height
    midpoint and Lorentzian give 1.14–1.53 on n = 3–9; the BVD circle gives 1.0–1.14 only through a free
    rotation θ = −25…−31° (the same in air) that moves f_s 400–620 Hz right — with θ = 0 it sits left of
    argmax like the others. G is not a Lorentzian on this instrument (S-shaped residual, 2–7 % of Gmax, in
    every panel). Marco, 2026-09-11: the circle is weak; **`argmax` stays published**; the 20–30 % frequency
    excess over the theory is not an estimator artefact and is open. Repeatability over three sweeps on a
    plateau: 1–37 Hz on f, 1–8 Hz on Γ, against 1.4–3.4 kHz shifts. ⚠️ **Corrected 2026-09-15**: it *is* an
    estimator artefact — see the next bullet.
  - `phase-shifted-lorentzian.md`, `psl-validation.md`, `synthesis-two-lorentzians.md` (2026-09-14/15): **the
    phase-shifted Lorentzian fitted to G alone** — Y = e^{iφ}·iΓG_max/(f_res − f + iΓ) + offsets, Johannsmann
    *Sensors* 2021 eq. 3, five parameters on G — brings Δf/Δf_KG to 0.99–1.08, ΔΓ/ΔΓ_KG to 0.96–1.09 and
    |Δf|/ΔΓ to 0.98–1.08 on n = 3–9 in both liquids; slopes in √n 696/677 Hz/√n in water against 674, 926/932
    in isopropanol against 902. It follows G to 0.2–0.5 % of range in liquid where the symmetric Lorentzian
    leaves an S of 2–4 %. φ = −8 → −27° from n = 1 to 9, the same in air and liquid within 1–4°, identical on
    the three replicas to 0.2°, the circle fit's θ with the other sign; the maximum of G sits at
    f_res + Γ·tan(φ/2) (45 sweeps: +1 ± 28 Hz). Block A of the validation plan is done offline: independent of
    the smoothing (raw samples: f_res within 5 Hz), of a ±5° offset error (≤ 21 Hz), of the window (±2…±6 Γ:
    ≤ 60 Hz) and of a clipped sweep; synthetic sweeps with a known f_s through divider and detector are
    recovered within 4 Hz while argmax is off by Γ·tan(φ/2). ⚠️ Eq. 13 of that paper as printed is *not* one
    rotation (its G term has the dispersive sign flipped); use eq. 3. G and B agree on φ but not on f_res
    (B places it 20–220 Hz lower): the joint six-parameter fit is a compromise (rms 4–5 %), the estimator is
    the fit on G alone. The fundamental stays anomalous on ΔΓ (+29–37 %) with every estimator. Not done:
    another sensor or board, a third liquid, the estimator running live beside the published one, the
    physical origin of φ (a board delay of 0.76–1.10 ns gives 12–18° at 45 MHz but only 1.4–2° at 5 MHz), the
    2026-09-10 air dump (its only copy was in the session scratchpad, cleared). **`argmax` stays published**
    until Marco decides otherwise; a change moves the logged frequency by 170–700 Hz in liquid.
- **Making the fit the published estimator** (plan of 2026-09-16, `archive/plans/PLAN_psl_live_estimator.md`,
  Marco's decisions recorded in its §4): ⚠️ **the standard estimator stays the maximum of G; the fit is an
  experimental per-run mode** (Marco, 2026-09-16 evening, D8–D9 of the plan; superseded 2026-12-17: the fit is
  now the default of a three-method drop-down, see the exact-inversion entry below), with its own datalog. T1 ✅ `core/lorentzian.py` with the gate and `tests/test_lorentzian.py`
  (the first versioned tests on this repo: `cd software && PYTHONPATH=. python -m unittest tests.test_lorentzian`);
  T2 ✅ process integration, counters and log line, G/B message fields 11–23 (`Worker.get_fit_G_buffer`); T3 ✅ the main panel shows B(f) under G(f)
  (`pltSus`; B as the chain computes it, no baseline; the old Taubin overlay and its constants are gone —
  the locus came back the same evening as a third collapsible pane, `pltLocus`, with the shared circle of
  `ui/admittanceCircle.py`, `tests/test_main_panel.py`);
  T4 ✅ the live fit window rebuilt around the shipped fit: G(f) with the process's fit, the residual, B(f)
  and the admittance locus, all measured, no fitted overlay on B or the locus (`tests/test_fit_window.py`,
  fake worker; ⚠️ offscreen it segfaults on `grab()` as well as `show()` — no headless capture at all);
  T5 ✅ Data View band f_res ± Γ_fit when the fit was published, crossings otherwise (`tests/test_data_view.py`); T6 ✅ docs;
  **T7 bench — open, Marco's** (standard run vs experimental run: log line, fallback counters, datalog names,
  the live window's curve on the measured G). **State on 2026-09-17** (head `8e0e35f`): the evening of
  2026-09-16 the locus returned to the main panel (`pltLocus`, third collapsible pane), the circle rule
  moved to `ui/admittanceCircle.py` (shared, anchored on the published f_res — anchoring on `peaks_mag`
  gave a circle twice the size at the bench), the fit window got a horizontal divider between curves and
  locus and was resized. Bench screenshots of both windows in a standard run on the 5th overtone look
  right. ⚠️ On the fundamental the next day the circle sat cut on the right: a pyqtgraph title's MINIMUM
  width is its text width, so the long dynamic titles made the plots wider than their panes and the panes
  clipped them (the frame itself was right). Since 2026-09-17 every dynamic title of the fit window goes
  through `fit_title()` — elided to the pane minus the left axis, measured on the rendered item, full
  text in the tooltip, refitted one event-loop turn after each resize of the graphics widgets. Rule for
  any pyqtgraph title on this repo: **a title must never be longer than the pane it sits in**; the
  framer and the divider were not the cause. The main panel's x axis was f − `peaks_mag` until 2026-12-22 (now around f_res / n in
  multiscan, see the live impedance panel above); the fit window's is f − f_res published; and
  Marco offered a 2×2 fit-window layout (G | B over residual | locus) that was not taken because the
  locus has more room in the current one. ⚠️ The three gate parameters (`PSL_RMS_MAX`,
  `PSL_PHI_MAX_DEG`, `PSL_GAMMA_RATIO`) are parameters of the measurement, set at ten times the measured
  spread; keep them visible. No third datalog (Marco). Datalogs before and after T2 are not comparable.
- `software/openQCM/sweep_data/plot_conductance.py`, the offline script everything above was first
  validated against, was removed on 2026-12-17 (`d9edc19`) with Tools → Conductance Data; it is in the
  history. The `g<n>.txt` sweeps it read (raw AD8302 voltages V_MAG / V_PHS in volts) are documented in
  `software/docs/DATA_FORMAT_sweep_data.md` and read by `sweep_data/fit_admittance.py`, which
  `ui/impedanceFitWindow.py` loads on the first window, not at import (`857e518`). Nothing under
  `sweep_data/` is imported at module level from code that ships, on either branch: a release tree may
  drop the directory. matplotlib is still needed by the older "Raw Data (from sweep files)" viewer and by
  `fit_admittance.py`'s figures, both loaded on use.
- `docs/impedance-analysis/`: method documentation, `ALGORITHM.md` first; the earlier descriptions (`conductance-calculation.md`,
  `openQCM_Next_G_Impedance_Analysis.md`, 3 PDFs) are in `archive/method/`.
- `docs/impedance-analysis/METHOD.md` (2026-12-23, before a section of `README.md`): the public summary of the method, divider to
  D, with the three methods; figures in `docs/impedance-analysis/figures/method/` (circuit SVG drawn by
  hand; the measured-sweep SVG from `make_conductance_figure.py`, 5th overtone in air, `air_1/g5` of the
  2026-09-11 dumps). ⚠️ Keep it in step with `ALGORITHM.md`: a change of estimator, gate or phase rule
  changes that page too.
- **No screenshot of the main window in the README** (Marco, 2026-12-23): it waits for a run in water with the default method. A script that replays a
  recorded run in the real window, without a board, is in the history: `git show 05ba0fb:docs/figures/make_gui_screenshot.py`. Of the sweeps in water
  recorded so far, those of 2024-05-29 have the admittance locus closest to a circle (default method, rms over the radius, n = 1, 3, 5, 7, 9: 1.7, 16,
  10, 5.3, 1.9 % against 5.7, 21, 11, 7.2, 7.2 % on 2026-09-11); n = 3 and 5 are off in every liquid.
- **Software architecture diagrams** (2026-09-30): `docs/figures/software_blocks.svg` (the multiprocessing pipeline,
  simplified) and `docs/figures/software_architecture.svg` (detailed), drawn by hand from the code, shown in the README and in `docs/guide/development.md`. ⚠️ Redraw it if the process/queue/Worker structure changes;
  note that `ParserProcess` holds queues only and the `Worker` runs in the GUI process.
- **Hardware references in the repo**: `docs/schematic/`, the board as built (X1 at 125 MHz): A4 sheet, KiCad project and netlist; the original
  Rev. 3.0 is in `archive/schematic/` since 2026-12-23. And
  `docs/datasheet/` (AD8302 rev. B, AD9851, AD5251/AD5252 — since 2026-10-01 —, MTD415T, Teensy 4.0). ⚠️ Read them before stating a component value, a
  pin or a detector law: on 2026-09-29 two documents of this branch carried the AD8302 magnitude ratio
  inverted, and the circuit was first drawn without C11/C19/R12.

**State (2026-07-28)**:
- ✅ The **exact** complex-divider inversion is the **published** path. G comes from
  `Y_q = 1/(M·e^{-jφ} − R17)` on the raw absolute `V_MAG`. The **standard** `f_r` and Γ are the maximum of G
  and the **two-sided**, sub-sample half-height width. ✅ **Since 2026-12-17 the method is a drop-down**
  (`cBox_Estimator`, Measurement Setup, multiscan and single mode, chosen before START, locked while running;
  `2554f82`, Marco), replacing the 2026-09-16 experimental checkbox. In Marco's order:
  - **`lorentzian`, the default** (`Constants.IMPEDANCE_ESTIMATOR`): the phase-shifted Lorentzian fitted to
    G (`core/lorentzian.py`, `ALGORITHM.md` §7.1), gated by `Constants.PSL_*`, with the maximum of G as
    fallback, counted and logged; datalog `<ts>_multi.csv`.
  - **`argmax`**: the maximum of G and the half-height width above; datalog `<ts>_multi_max.csv`.
  - **`legacy`**: `main`'s amplitude peak and −0.3 dB `band` (`elaborate_multi`'s `pub_fres`/`pub_gamma`),
    **D = band / 1e6**, `main`'s D and the one of the original NEXT software (`resonance.amplitude_dissipation`; Marco, 2026-12-23. From
    2026-12-17 it was band / f_res in ppm, a misunderstanding). In a legacy run the dissipation panel shows the band in Hz, not divided
    by n, and the D / Γ selector is hidden (`MainWindow._diss_shown`); datalog
    `<ts>_multi_legacy.csv`. G/B and the GB message still carry
    the maximum of G, with mode `"legacy"`; the views (`admittanceCircle.no_fit_mode`) say the datalog came
    from the amplitude. The tracker follows the legacy F.
  The mode reaches the spawned process through `Worker(estimator=…)` → `set_estimator()` before
  `start()`, never through Constants. The three datalogs are not comparable.
  **Single mode too** (`fe365e5`, 2026-12-17): `SerialProcess` inherits `ImpedanceChain`, runs it on the
  raw counts, ships the G/B message in its overtone's slot and logs `<ts>_F<n>.csv` (PS Lorentzian),
  `<ts>_F<n>_max.csv` or `<ts>_F<n>_legacy.csv` (Marco's names). ⚠️ `<ts>_F<n>.csv` before 2026-12-17 holds the amplitude
  peak and band/1e6. The GUI side is `b672e86`: the drop-down is enabled in single mode, and the impedance panel
  is drawn there through `_update_impedance_panel(..., only=<overtone>)`, called after the G/B drain. The old approximate `parameters_finder_impedance()` and its helpers
  (`_Zabs_Vmag`, `_G_calc`, `_B_calc`) were removed in `be89ac3` (OPTIMIZATION_PLAN E2): nothing called them.
- ✅ **Attenuator compensation fixed**: the ADC→V conversion undoes the INPB R11/R19 attenuator
  with `Constants.V_MAG_DECADE_OFFSET = 0.61069 V` (= 20.3564 dB × 30 mV/dB), derived from the
  schematic values, applied at **both** conversion sites — `_Vmag_bit_mag` and the copy inside
  `run()` that writes `g<n>.txt`. The previous hardcoded `0.600` undid exactly 20 dB and
  underestimated `M` by 4.02 %, i.e. R_m by up to 22 % at the fundamental. Verified by a synthetic
  THRU: M reads 52.301 Ω against a true 52.30 (was 50.199).
- ✅ **Phase-channel offset measured, not guessed** (`_phase_offset_fold`). The AD8302 phase output
  reads `r(f) = |φ_true(f)| − δ`. δ is taken from the fold vertex, `δ = −min(r)`, when a fold exists,
  and there is **no offset and no flip** when it does not. The estimate by circularity of the locus
  (Taubin) tried on 2026-07-28 was wrong and is reverted — see the dedicated section below.
- ✅ **Live impedance panel**: G(f) over B(f) over the admittance locus, all overtones, matching colours,
  three collapsible panes in one splitter (locus restored 2026-09-16 evening; its circle comes from
  `ui/admittanceCircle.py`, shared with the fit window). ✅ **Tools > Impedance Fit (live)**
  (`ui/impedanceFitWindow.py`, rewritten 2026-09-16): each tab is a horizontal splitter — G(f) with the
  fit the process shipped, the residual and B(f) on the left (rows 5/2/4), the aspect-locked locus with
  its circle on the right in a pane about square at the default 1180×860 — plus a table of process
  numbers under a movable divider; it publishes nothing and needs no `sweep_data/`.
- ✅ **Tools > Impedance Data View** (`ui/impedanceDataView.py`, 2026-09-02): a tab per overtone with
  G on top — published `f_r` and `f_r ∓ Γ` overlaid — and B below. Same pull model as Raw Data View.
  ⚠️ It reads the acquisition's own G/B buffers and **computes nothing**, so it cannot disagree with
  the instrument; it imports neither `core.resonance` nor `processors`, and a test asserts that.
- ✅ **The three viewers reduced to what matters** (2026-12-22, Marco). Raw Data View (`d23c23d`): both plots on
  autoscale, no −0.3 dB band, no D. Impedance Data View (`bd76ed9`): the header is f_res, Γ and D, plus a note only for
  a rejected fit, a legacy run or a band wider than the sweep. Live fit window (`700b95d`): seven columns (n, f_res, Γ,
  D, φ, rms, source), no paragraph under the table.
- ✅ **The phase fold is decided by the depth of the peak, not by a threshold in degrees**
  (2026-09-03). `min(r)` measures `δ`, not the crossing — `ALGORITHM.md` §4.2 — and `δ` is neither
  near zero nor constant: in air on one board the baseline falls 86.2° → 57.8° across the overtones
  while `δ` runs −0.90…+6.67°. `_phase_fold_decision()` tests whether `V_PHS` reaches 0°, normalised
  by the sweep's own excursion. ⚠️ On an in-specification board the old threshold and the new
  criterion agree on all five overtones — the change removes a latent fragility, it does not move a
  decision that was right. The damped-load ("no fold") branch was exercised on 2026-09-11 in water and
  isopropanol (`research/air-ipa-water-1920-2026-09-11/raw-sweeps.md`): on n ≥ 3 the phase minimum is
  smooth, not a fold, as the BVD model with the fitted R1, C0 predicts; the 3rd overtone in water sits
  on the 0.88 threshold. `Constants.PHASE_FOLD_BY_PEAK_DEPTH = False` restores the threshold.
  ⚠️ **Check the DDS clock and supply before filing any sweep as evidence**: the AD9851 is supplied at
  **5 V** (schematic Rev. 3.0, pins 6, 11, 18, 23 on `+5V`; confirmed by Marco for the boards of the
  paper, 2026-12-22), where it is specified to 180 MHz of system clock. The boards run 125 MHz direct,
  6× multiplier off: well inside. Until 2026-12-22 this note assumed 3.3 V, where the limit is
  125 MHz. The 6× multiplier does not raise either limit (REFCLK max 30 MHz at 5 V, 20.83 MHz at
  3.3 V). Above the limit the part is outside its guaranteed range and its phase channel is not a
  reference for anything.
- ✅ **The published dissipation is D = 2Γ/f_res, in 10⁻⁶** (2026-09-02), per Johannsmann,
  *Sensors* 2021, 21, 3490 §2 — transcription in `docs/impedance-analysis/literature/johannsmann2021/`.
  Before that the column held Γ/1e6, a dimensional half width in MHz. Γ is unchanged; only what is
  published from it. ⚠️ The conversion factor is `2e12/f_res` and therefore overtone-dependent, so
  an old datalog cannot be rescaled with one constant. ⚠️ `main` keeps its own quantity (full width
  at −0.3 dB of the magnitude) and must not be converted. ⚠️ The dissipation panel has a
  **D / Γ selector** (2026-09-02) and N-SCALE follows it: frequency ÷n always, Γ ÷n, **D never** —
  `D_n = 2Γ_n/(n f₀)` is already overtone-normalised. Display only; the log stays D. See
  `ALGORITHM.md` §9 and `docs/impedance-analysis/qcm_overtone_normalization_note.md`.
- The conductance method is **always on**: the choice classic vs conductance is not selectable
  (hard-wired in `elaborate_multi`). The **estimator** is, per run, since 2026-09-16 (`argmax`
  standard, phase-shifted Lorentzian experimental).
- `elaborate_conductance_multi()`, dead code that called `plt.show()`, was removed in `be89ac3`.
- The DEBUG state is gone (2026-07-27 merge): `plot_autoscale_yaxis` dropped for main's
  `Constants.plot_force_yrange`. `environment` is the production **8** since 2026-10-01.

> 📌 **The step-by-step algorithm — every constant, every guard, a worked numerical example and
> the traps — is in [`docs/impedance-analysis/ALGORITHM.md`](docs/impedance-analysis/ALGORITHM.md).
> That is the document to read first, and the one that must never be lost.**

### Software manual (2026-12-23)

Approved by Marco on 2026-12-23; it replaced the manual on the Q-1 model (`9c273cf`, `c5a95cf`). `docs/guide/manual.html` with `manual.css` is the only source; `manual.md` and
the PDF beside it are made from it, never edited. A change to a command, a message or a window goes into `manual.html`, then both are built again and committed with it.

- Build: `python docs/guide/build_manual.py`, needs Google Chrome. It numbers sections, figures, tables and equations and resolves the `{{id}}` references. The file name
  takes the version from the cover; the page header has it in `manual.css`. An equation is written twice, MathML and LaTeX in its `alttext`: change the two together.
- Style (Marco): technical-scientific, use of the software first, no brochure; procedures with prerequisites and expected result; only the blue and the brown of the
  interface, tints and greys.
- Pictures, in `docs/guide/figures/`: screenshots by `make_manual_figures.py` (simulated data, never quote their numbers; a normal desktop session), schematics by
  `make_manual_schematics.py`, graphs of the sweeps of 2026-09-11 by `make_manual_graphs.py`. The numbered marks are explained in the captions. Seven pictures of the first
  manual are not used now: `firmware_workflow`, `main_window_start`, `menus`, `peak_detection_running`, `plot_context_menu`, `tec_current`, `workflow`.
- ⚠️ Text that depends on open points: F2 (START without a Peak Detection, sections 5.3 and 10.3), B9 (firmware update, 9.5), C3 (standalone application, 3.1), Windows,
  Linux and the run in liquid (1.1, B.3). Update it when they close.
- ⚠️ Ranges of the fit recomputed with `lorentzian.publish` on the 45 sweeps of 2026-09-11: rms 0.97–2.65 % in air, 0.15–0.65 % in liquid, fitted Γ / half-height Γ
  0.93–1.09. The manual has these. `core/constants.py` (comment of `PSL_RMS_MAX`) and `phase-shifted-lorentzian.md` still say 1.0–2.6 %, 0.16–0.50 %, 0.93–1.08.

### Open / Short / 50 Ω characterisation (2026-09-03) — what it settled, and why it is not a calibration

Three full-band sweeps (1–51 MHz, 500 Hz step, 100 001 points) with known terminations in place of
the sensor, on a **125 MHz** board. Raw files, README written for a reader with no context, and the
first analysis: `research/osl-125MHz-2026-09-03/` — versioned since `96a193e` (2026-09-07).

**What the two resistive standards proved.** A short and a 50 Ω resistor have a true phase of
exactly 0° at every frequency, so every degree measured on them is the instrument. Fitting
`|Δφ|` over 3–51 MHz:

| standard | slope | → delay | residual rms |
|---|---|---|---|
| short | 0.2722 °/MHz | 0.76 ns | **0.57°** |
| load50 | 0.3972 °/MHz | 1.10 ns | **0.52°** |

⚠️ **The phase error is a pure delay, to within about half a degree over 48 MHz.** It is linear,
not shaped. This retired a five-point conclusion of "non-constant group delay" reached earlier in
the same session on far less data — the five points were noise, and 100 001 say so.
De-rotating by that delay moves `f_r` by ≤20 Hz and the circle residual by <2 %.

Magnitude, attenuator undone, reads **6–11 % low**: a 50 Ω resistor reconstructs as 41–43 Ω with a
reactance growing to −23 Ω at 45 MHz. The reactance is the delay reappearing as apparent
capacitance; the 17 % on the real part is not, and is unexplained.

**⚠️ Why three standards cannot fix the out-of-round locus.** The general linear one-port error
model is **bilinear**, `W = (aZ+b)/(cZ+d)`, which is a Möbius transformation — and Möbius
transformations **map circles to circles**. The circle-fit residual is therefore *invariant* under
any OSL whatsoever. Measured on this board's crystal sweeps: **9.67 % before, 9.74 % after.** So the
6–15 % out-of-round on this front end is **not a linear error network**; it is non-linearity, noise
or drift, and OSL is the wrong instrument for it. ⚠️ Do not re-propose OSL as the fix for roundness:
this is proved, not estimated.

What OSL *does* change is absolute values — on this board it raises Γ by 10–50 % (73→82, 31→47,
56→69, 91→102, 151→167 Hz for n = 1…9) and yields `R_m` = 52, 21, 35, 58, 110 Ω. ⚠️ **Which Γ is
right cannot be decided from these files.** Deciding it needs a **fourth standard inside the
operating range** — a few pF, or 1–10 kΩ — validated independently. Until that exists, an OSL
implementation would replace one unvalidated number with another.

Closed form, for whoever implements it later, with the check that catches the sign slip that was
made once here (it returns `−Z` and gives negative conductance at resonance):

```
Z_x = R_L * (W - W_s)(W_o - W_L) / ((W_L - W_s)(W_o - W))
       must return exactly 0 for W = W_s, and R_L for W = W_L
```

**Status: parked by Marco on 2026-09-03**, to be resumed as a separate piece of work. Nothing in
the shipped path depends on it.

⚠️ **The acquisition hook for this is in the working tree and NOT committed**: `OPENQCM_CAL_DUMP`
in `common/sweepDump.py` (`calibration_label()`, `save_calibration_sweep()`) plus a three-line call
in `processors/Calibration.py`. It writes `sweep_data/cal_<label>.txt` **before** the peak logic
runs, which is the whole point — the ordinary `Calibration_5MHz.txt` is written only when a 4–6 MHz
fundamental is found, so an open or a short produces no file at all. ⚠️ `Calibration.py` is a
**CRLF file** (685 CRLF since `c203e2d`, 0 bare LF): edit it in binary or the diff becomes the whole file.

### The phase-channel offset δ — what it is and how it was found

The detector emits `|Δφ|` only, and its output carries a **global per-overtone offset**:
`r(f) = |φ_true(f)| − δ`. Two consequences that cost this session two wrong diagnoses:

- Where the true phase crosses zero (air, low damping) the **reading goes negative** — down to
  −6.9° on board 1920 in air on 2026-09-11 (`research/air-ipa-water-1920-2026-09-11/handoff-tables.md`,
  Table 1a). That is impossible for a magnitude detector, and it is not a local overshoot: it is
  `min(r) = −δ`, the *signature* of the offset.
- The original `_phase_signed` (removed in `be89ac3`, its logic lives on in `_phase_offset_fold`) estimated δ as `−min(r)` and flipped the sign after the minimum.
  That is a crude but broadly **correct** estimator when a true crossing exists, and its
  conditional fold threshold (`FOLD_THRESHOLD_DEG_G = 5°`) was the guard for when it does not —
  in liquid C0 dominates, the total susceptance never reaches zero, and `−min(r)` is then
  actively wrong.

⚠️ **Two changes made on 2026-07-28 were wrong and were reverted** — recorded here so nobody
repeats them:
1. *"G from the folded phase, because G is even in φ."* True and beside the point: G is even in
   the **sign**, but the **offset** still has to be removed.
2. *"Local fold-overshoot repair: excise the sub-zero core, bridge with PCHIP."* Treated the
   symptom of a global offset as a local defect, and by shipping a **raw** G with a **repaired**
   B it produced a hybrid locus nobody had validated, worse than doing nothing. `_phase_repair`
   and the `PHASE_REPAIR_*` constants are gone.

⚠️ **A third change, on the same day, was also wrong and is reverted** — this one lasted longer
because it produced a *better-looking* number.

*"Estimate δ by minimising the out-of-roundness of the locus."* The Butterworth–Van Dyke model
does guarantee the locus is a circle, so the idea is sound. The implementation is not:

- **The objective is computed on the point CLOUD, and the sign flip happens INSIDE it.** So the
  search can buy roundness by pushing δ until the flip lands on the *antipode* of the circle.
  On the 45 sweeps of 2026-09-11 it returns δ **3.7–20.5° above `−min(r)`** wherever its search
  is accepted (all five overtones in air, the fundamentals in water and isopropanol; on air n = 5
  it lands within 0.4° of the fold). On the damped overtones its own guards reject it.
- **The consequence is a broken trajectory.** With the corrected phase sitting well above 0 where it
  should be 0, the flip makes **B jump by 25–63 % of its range** inside the ±3Γ window, against at
  most 3.8 % for the fold rule on all 45 sweeps. In air the jump is a chord *along* the circle, so
  the cloud stays round while B(f) is discontinuous.
- **The rms flatters it.** Where it is accepted its circle residual is *lower* than the fold's
  (1.1–3.0 % against 2.7–6.5 %) while B is discontinuous: a round set of points that is not a
  continuous trajectory. A continuous trajectory is not negotiable; roundness is a diagnostic, not
  an objective.
- **δ is not free to begin with.** If a fold exists, the argument of the absolute value is zero
  there, so `min(r) = −δ` *exactly*. It is measured, not fitted.

**What the published path does now** (`_phase_offset_fold`, and `--offset fold` offline):
δ = `−min(r)` when a fold exists, and **no offset and no flip** when it does not — the original
`_phase_signed` behaviour, plus the independently verified attenuator constant. Measured on the 45
sweeps of 2026-09-11 (board 1920, air / water / isopropanol, three replicas each;
`research/air-ipa-water-1920-2026-09-11/handoff-tables.md`, Tables 1b and 2, raw samples through
`fit_admittance.py`):

| | largest step of B between adjacent samples, % of B range (±3Γ) | circle residual, air | circle residual, water | circle residual, isopropanol |
|---|---|---|---|---|
| δ from the roundness fit | **0.8–63.2 %** | 1.1–1.4 % | 1.6–6.8 % | 1.0–5.2 % |
| **δ from the fold** | **0.4–3.8 %** | 1.2–6.5 % | 3.6–6.8 % | 1.0–5.3 % |

The two rules coincide on every damped overtone (water and isopropanol, n ≥ 3), where the roundness
search is rejected and applies nothing. An **independent** check, which does not involve circularity
at all: the split between the two estimators of Γ (FIT 1 circle vs FIT 2 Lorentzian, which share
nothing). Median on the fundamentals: **2.54 %** with δ from the fold against **8.30 %** from the
roundness fit; on n ≥ 3 the two are equal (8.36 %).

**What this leaves open, and it is the real question.** With δ pinned by the fold, the locus is
still **1.2–6.5 %** out of round in air. A two-parameter reading model, `r(f) = |φ(f) + φ_b| − δ`,
with a board phase φ_b *inside* the absolute value, fitted with a BVD forward model to both
detector channels (same page, Table 7), gives **φ_b = −7.6° on the fundamental to −22.1° on the
7th** (−20.4° on the 9th), the same to **0.4°** across three replicas 4–25 minutes apart, and lowers
the residual 1.4–5.5× on V_MAG and 1.8–6.0× on V_PHS in air. φ_b is identifiable only where the
phase crosses zero — in air and on the two liquid fundamentals; on the damped overtones it and δ
enter only as a difference (ρ = 1.000). The model still leaves 1.3–1.9° rms on V_PHS in air, and
whether φ_b applied as a correction recovers roundness has not been measured on these data.

**Standing limitations of the measurement design:**
- ⚠️ **Standing hardware limitation.** `R17 = 52.3 Ω` against a liquid load of 0.7–4.4 kΩ (R1 of
  FIT 1, water and isopropanol, 2026-09-11) puts the whole sweep at **−22.2 to −36.6 dB** of divider
  ratio, against the AD8302's specified ±30 dB, with a resonance contrast of only 1.6–14.3 dB
  (`research/air-ipa-water-1920-2026-09-11/handoff-tables.md`, Table 5; in air the contrast is
  16–32 dB). This is why the panel fits the core and not the wings.
  A larger R17 would recentre the ratio; it also changes loading and calibration, so it is a
  measurement-design decision.
- ⚠️ **Sweep window sized for air.** `LEFT = 12000 / RIGHT = 6000 Hz` around the peak. In
  isopropanol the half width reaches 2.7 kHz on the 9th, so ±3Γ no longer fits above resonance on
  the 7th and 9th (2.5 and 2.2 Γ; water n = 9: 2.9 Γ), and the "off-resonance" baseline (mean of the
  first 100 samples) is taken on the resonance skirt (same page, Table 6).

**Roadmap** (each needs a plan + approval):
1. Make the measurement **selectable** (classic vs conductance) instead of hard-wired.
2. ~~Remove the dead `elaborate_conductance_multi()`.~~ Done in `be89ac3` (2026-10-23).
3. **Reference-load / RLC-standard calibration** for metrological use — characterise δ per
   frequency on the bench instead of estimating it per sweep, which would turn the runtime
   estimate into a *check* rather than a correction.
4. Widen the sweep window for liquid work, and revisit `SG_WINDOW_SIZE_G` for the low overtones
   in air (both move Γ, hence D).
5. **How to apply a saturation mask without throwing away the band.** Implemented
   on 2026-07-28, then **disabled** by decision. Measured on 2026-09-11
   (`research/air-ipa-water-1920-2026-09-11/handoff-tables.md`, Table 4): at a −28 dB floor it removes 37–58 % of the ±3Γ window in water and 32–76 % in
   isopropanol on n = 1–7, and 12–13 % on the 9th overtone in air. It does make the circle rounder
   where it removes samples (water n = 3: 17.8 % → 6.1 %; isopropanol n = 3: 15.0 % → 1.0 %), but
   the split between the two Γ estimators rises on 7 of those 9 rows, and the cost is not
   acceptable as a default. Directions: (a) **weight** samples by their
   expected error rather than dropping them; (b) mask **only the circle fit**,
   leaving the Lorentzian the tails that pin its background; (c) set the floor from
   the measured noise on the ratio instead of a fixed number; (d) the real fix is
   hardware — `R17 = 52.3 Ω` is far too small for a liquid load, and a switchable
   reference would put the sweep back inside the detector's window.
   `Constants.IMPEDANCE_PANEL_MASK_SATURATED` turns it back on for experiments.
6. **The liquid baseline is taken ON the resonance — biases the published Γ.**
   The sweep window is fixed at −12 kHz/+6 kHz (sized for air) while in liquid the
   half width is 0.9–2.7 kHz, so `G − average(G[:100])` subtracts 11–18 % of the
   peak on the 3rd overtone in water and **67 % on the 9th** (74 % in isopropanol).
   The circle fit does not care (translation-invariant) but `_half_bandwidth_G_exact`
   does: against a Lorentzian with a free background the half-height Γ is −2 to −4 %
   in water on n = 3–9 and **−3 to −16 %** in isopropanol, growing with overtone
   (2026-09-11, `handoff-tables.md` Table 6). Fix by
   taking the width from a Lorentzian with a free background, or by scaling the
   sweep window with the measured Γ. Changes published values, so it needs a
   decision.
7. **Decide on averaging δ across sweeps**: would remove any residual jitter of δ from D and R_m,
   at the cost of cross-sweep state and a small shift in published values. On 2026-09-11 δ from
   the fold is the same to 0.2° across the three replicas of each phase (`handoff-tables.md`
   Table 1a), so the benefit may be small. Needs two consecutive datalog CSVs
   from one run to size the benefit against the intrinsic scatter.
8. **Port FIT 1 (Taubin circle + arc-based Γ, saturation/core-masked) into the
   pipeline** for Γ and R_m (~ms per overtone per sweep). The offline reference is
   `sweep_data/fit_admittance.py`.
9. **Fit tooling** (`sweep_data/fit_admittance.py`, offline; the same module is
   imported by the live window at Tools > *Impedance Fit*): FIT 1 = BVD
   circle with rotation + weighted arc regression, FIT 2 = Levenberg–Marquardt Lorentzian on
   G. On 2026-09-11 in air the two agree to 1.2–2.6 ppm on f_s and within 2.5 % on Γ on n = 1–7
   (FIT 1 13 % low on n = 9), both with sub-Hz σ on f_s; in liquid the f_s split is 3–18 ppm, 92 ppm
   on the isopropanol fundamental (`handoff-tables.md` Table 3). Note their premise that all
   18 001 points can be used does **not** hold
   on this hardware: past a few half-widths the locus has collapsed onto the offset point and
   the samples sit deepest in the AD8302's dynamic-range corner — without band restriction FIT 1
   puts the 9th overtone's Γ in air at 4.2× FIT 2's.

### ⚠️ Datalog View: this branch's `*_multi.csv` holds D in ppm (2026-12-17)

The viewer is shared with `main` and used to multiply every dissipation column by 1e6, the legacy unit's factor
(bandwidth in MHz). This branch's `*_multi.csv` and `*_multi_lorentzian.csv` hold ppm, so 26.07 ppm was drawn as
26 093 556 ppm. `dataLogView.dissipation_scale()` now decides per file from the median: below 0.1 legacy (×1e6), above
ppm (×1). The file name cannot decide it, because this branch's own `*_multi.csv` were in the legacy unit until D was
published in ppm (the August 2026 logs still are). The view labels the first kind Hz and the second ppm (2026-12-23). `*_amplitude` files stay legacy. Commit `c601078`, on `main` as
`3616491`.

### ⚠️ `PeakFrequencies.txt`: a discarded overtone is NaN in its own slot (2026-12-17)

Slot *i* of the peak file is harmonic 2i+1, everywhere: the sweep constants (`getMultiscanParameters_*`), the plot
colours and names, the datalog columns. Peak Detection used to `np.delete` a discarded overtone, which slid the later
ones down a slot. It now writes NaN in place. The file therefore always has 5 rows for a 5 MHz sensor (3 for 10 MHz)
and **may contain `nan`**: anything new that reads it must skip non-finite slots, never compact them.
`Multiscan._init_overtone_slots` decides what is swept and which slot closes a cycle; `MainWindow._discarded_overtone_slots`
is the GUI's view of the same. A fundamental with no maximum is a failed calibration, reported, never an exception.
Branch `1bd1a46`, `main` `5101043`.

## 5. Planned technical tasks (on `main`)

Explained, no change planned (2026-12-22): **Peak Detection lands 1.7-3.6 kHz above the resonance because of its speed.**
It steps 500 Hz every ~93 µs (500 ADC averages), 5.4 MHz/s. The crystal cannot follow: it rings after the frequency has passed, so the
amplitude maximum comes late, and on n = 5, 7, 9 the ringing beats with the drive and makes a second maximum. Peak Detection
takes the highest one. Same crystal, calibration of 13:24 against the first f_res of the multiscan of 13:24:28:

| n | `PeakFrequencies.txt` − f_res | first maximum of the recorded sweep | first maximum of the model |
|---|---|---|---|
| 1 | +1.9 kHz | +1.9 kHz | +1.4 kHz |
| 3 | +1.7 kHz | +1.7 kHz | +1.7 kHz |
| 5 | +3.5 kHz | +1.0 kHz | +1.0 kHz |
| 7 | +3.6 kHz | +0.6 kHz | +0.6 kHz |
| 9 | +3.3 kHz | +0.3 kHz | +0.3 kHz |

Model: BVD crystal with the measured f_res and Γ, L1 = 72 mH and C0 = 4.5 pF assumed, driven at the same speed on the same 500 Hz
grid; the grid position alone moves its maximum by up to 450 Hz. On n = 5, 7, 9 the recorded second maximum is 0.2-0.5 dB
higher than the first; the model has it 0.5 kHz lower in frequency and 0.4-0.9 dB below the first, so it explains the second maximum
but not which of the two wins.
- Multiscan: small effect. The window opens 12 kHz below the peak, so f_res is inside it; after `Constants.environment` cycles it
  follows the measured resonance (`PeakFrequenciesRT.txt`), and the plots no longer use the calibration peak.
- Single mode: G and B are still drawn as an offset from that peak, so they appear 1.7-3.6 kHz to the left of zero (the amplitude
  axis is the absolute frequency).
- If an accurate calibration value is ever needed: a short fine sweep around each peak found, as openQCM Lab does (±5 kHz at 10 Hz).

Open, postponed by Marco to a later development (2026-12-18):
- Serial timeouts: settled 2026-12-18 (CHANGELOG) -- `Constants.serial_read_timeout_s = 0`, every
  read is `read(inWaiting())`, deadlines are application ones; `serial_write_timeout_s = 0.5`.
- **Crystals other than 5 and 10 MHz must not break the code.** Today a fundamental outside
  4-6 / 9-11 MHz leaves names unbound or lists empty in `Serial.py` / `Multiscan.py`
  (`get_frequencies*`, `load_calibration_file`, the 5/10 MHz switchers) and in the Peak
  Detection pop-up (`label`): UnboundLocalError / IndexError / NameError instead of a message.
- **10 MHz crystals: overtones above 50 MHz.** `Overtone_Switcher_10MHz` and
  `getMultiscanParameters_10Mhz` handle slots 0-2 only (10/30/50 MHz); higher harmonics of a
  10 MHz crystal have been seen and must be planned for.

Small open points, carried on 2026-12-23 from the retired `docs/SESSION_PROMPT.md`, not re-checked unless said:
- The baseline `polyfit` exists in three copies: `Multiscan.py`, `Serial.py`, `Calibration.py` (checked 2026-12-23).
- Zeros are pushed to the plots during the multiscan warm-up.
- The sidebar needs 298 px (306 with the style sheet), measured on the real platform on 2026-09-01; the 435 px of earlier notes came
  from an offscreen run, where fonts do not exist.
- `Constants.plot_reassert_yrange_freq_diss = False` stays: it keeps the manual zoom of frequency and dissipation (Marco, 2026-12-22).

Done (raw-data robustness — see CHANGELOG):
- **`trim_mean` anti-outlier averaging**: replaced Savitzky-Golay + `np.average` with
  `scipy.stats.trim_mean(0.10)` on the 10-sample circular buffer for frequency and dissipation
  (per overtone) **and temperature**, in **both** processors (`Multiscan.py` multi-overtone,
  `Serial.py` single-overtone). Added `Constants.trim_mean_proportiontocut`. The replaced
  SG (window=3, order=1) was a linear 3-point moving average with no outlier rejection.
  - **Stage C — dropped** (2026-12-18): the time-averaged datalog it was about was removed with
    its hidden sampling-time selector; the multiscan datalog writes one row per cycle only.

Done (dev plotting — see CHANGELOG):
- **Observable plots Y autorange** (`ui/mainWindow.py`, `Constants.plot_force_yrange`): the forced
  padded Y-range on frequency/dissipation/temperature is gated behind the flag (default `False`,
  routed through the `_set_yrange_forced` helper) so development runs autoscale tight to the data.
  - **Distribution follow-up**: set `plot_force_yrange = True` and tune the paddings
    `y_f_range` / `y_d_range` / `y_t_range` for a stable user-facing view.

Done (responsive peak-detection cancellation — ported from Q-1 v3.0, see CHANGELOG):
- Peak detection (calibration) is now **interruptible cleanly** instead of blocking the Stop button
  for the whole ~1 min sweep. `processors/Calibration.py`: inner sweep-read loop polls `self._exit`
  with a `0.1 s` serial read timeout (Stop acts in ~0.1 s), emits a `-1` cancellation sentinel on
  `parser5` + `return` on mid-sweep cancel, drains stale serial bytes on start. `core/worker.py`:
  `_calibration_cancelled` flag (`is_calibration_cancelled()`), `stop()` joins-then-terminates the
  peak-detection process (graceful) while measurement modes keep the direct terminate.
  `ui/mainWindow.py`: Stop stays enabled during peak detection; `_update_plot` checks the flag first;
  `stop()` shows "Peak Detection Cancelled" and clears the real-time amplitude trace; init
  `_overtones_number_all = 0` (fix for the latent `AttributeError` that Stop-during-calibration exposed).
  - **Note (dormant scaffolding)**: the `-1` sentinel + flag path mirrors Q-1 but rarely fires in
    NEXT — the GUI `stop()` stops the plot timer before the sentinel is consumed, so the user-facing
    "Cancelled" comes from `stop()` and the real cancellation from the responsive loop + graceful join.
  - **Reference sibling repo**: `/Users/marco/claude_code/openQCM_Q-1/OPENQCM` (git; remote
    `github.com/openQCM/openQCM_Q-1`; **v3.0**). This is the authoritative Q-1 roadmap codebase.

GUI redesign (phased, inspired by openQCM Q-1 v3.0 — reference repo `/Users/marco/claude_code/openQCM_Q-1/OPENQCM`):
- **Fase 0 — Theme dark/light — DONE** (see CHANGELOG): `ui/theme.py` (LIGHT/DARK palettes + QSS +
  per-theme plot colors) + `_setup_theme_menu`/`_apply_theme`/`_apply_plot_theme` + `QSettings`
  persistence (default light). Readout fields migrated from inline white to QSS objectName rules.
  - Known Phase-0 limitation: `infostatus` standby stays a light pill on the dark theme (uses HTML
    `<font color=#000000>` text on a white inline background) — harmonise the neutral state in Phase 4.
- **Fase 1 — Single-window QSplitter shell — IMPLEMENTED, ⚠️ VISUAL TUNING PENDING** (committed on
  `main`; the user reported the visual layout is *not correct yet* and will iterate off-session):
  `ui/mainWindow.py::_build_shell()` (called at the very end of `__init__`, after the runtime
  Connect/Refresh buttons exist) re-parents the old two-column `gridLayout_2` into a horizontal
  `QSplitter` **[ scrollable collapsible sidebar | plots ]**. Sidebar order (top→bottom): brand
  (`groupBox_2`), connection (`gridLayout`), F/D readouts (`groupBox_data`), overtone radios
  (`gridLayout_D`), sampling/time (`gridLayout_5`), `line_3`, Temperature/PID tab (`tabWidget`),
  `addStretch`, then **bottom**: action row (`horizontalLayout`) + status (`verticalLayout`, `infobar`).
  Plots (`verticalLayout_plt`) go in the center pane. No widget recreated → objectNames + signal
  wiring preserved (theme Phase 0 and all logic still work).
  - **Re-parenting recipe (KEEP THIS — a subtle Qt gotcha)**: widget → `dest.addWidget(w)` (re-parents);
    bare sub-layout → wrap in a fresh `QWidget` via `container.setLayout(subLayout)` then
    `dest.addWidget(container)`. Do **NOT** use `layout.addItem(takenItem)` for widgets — it does not
    re-parent, leaving controls owned by the old `centralwidget` → mis-rendered. The central layout is
    swapped with the `QtGui.QWidget().setLayout(oldGrid)` throwaway trick.
  - **Revert instantly**: comment out the `self._build_shell()` call in `__init__` → old grid returns.
  - **What to fix on-device** (not verifiable headless): the action row packs 6 buttons + progress bar
    horizontally into a ~360px sidebar → likely overflows/wraps and looks cramped. Candidate fixes: lay
    the acquisition controls vertically (or a 2-col grid), give the sidebar groups real "card"
    styling/spacing, revisit sidebar min/max width (currently 220–360) and splitter initial sizes
    (`[240, 900]`). Note much of the action row is superseded by **Phase 3** (single StartStop toggle +
    status dock) — decide whether to polish now or fold into Phase 3. `QtGui.*` widget classes are
    available in `mainWindow.py` via the matplotlib `qt_compat` shim (so keep using `QtGui.QWidget` etc.).
- **Fase 2 — Tab centrale [ Plots | System Log ] — IMPLEMENTED (pending on-device smoke test)**
  (see CHANGELOG): center pane is a `QTabWidget` (`centerTabs`); the plots are re-parented into the
  Plots tab; module-level `LogStream` mirrors the main process's stdout/stderr into a read-only
  `QTextEdit` (`systemLog`) with `[HH:MM:SS]` timestamps, forwarding to the originals; installed
  after `_build_shell()` (`_install_system_log`), restored in `closeEvent` (`_restore_system_log`);
  theme-aware monospace via `QTextEdit#systemLog` in `ui/theme.py`. **Scope**: captures `print()`
  of the main process only — child-process prints and `logging`-module messages stay on the
  terminal / log file (a `logging.StreamHandler(LogStream)` would add them; optional Phase 2-bis).
- **Fase 3 — Consolidated controls — DONE** (sub-steps below; see CHANGELOG):
  3. Consolidated controls **+ sidebar layout tuning (folded in here)** — sub-steps:
     - **3a single Start/Stop toggle — DONE** (see CHANGELOG): `pButton_Start` toggles Start/Stop
       (`_toggle_start_stop`, uses `worker.is_running()`), green/red via a `running` dynamic
       property + theme QSS (`#pButton_Start`), stays enabled while running, visual state flipped
       inside `_enable_ui`; `pButton_Stop` hidden, inline style dropped.
     - **3d log-filename display — DONE** (see CHANGELOG): runtime `lblLogFile` in the sidebar
       status area (elided + tooltip) + window title suffix; `Worker.get_csv_filename()` mirrors
       the datalog names (serial `<ts>_<overtone>.csv`, multiscan `<ts>_multi_.csv`, calibration "").
     - **3c status pill theme-aware + state dot — DONE** (see CHANGELOG): `_status_pill(key)`
       helper (standby follows the theme; warn/err/ok keep yellow/red/green with dark text),
       `● Program Status: …` texts, re-applied on theme switch via `_status_key`.
     - **3b overtone quick-select F0–F9 — DONE** (see CHANGELOG): checkable proxy buttons over the
       hidden legacy radios (`scan_selector` untouched); multiscan = multi-select visual filter,
       live during acquisition; serial = exclusive, drives `cBox_Speed` (reverse-order mapping
       `combo_index = count-1-idx`), idle-only; calibration = disabled.
     - **3e sidebar action-area layout — DONE** (see CHANGELOG): Refresh+Connect moved into the
       connection card (bottom row, theme QSS instead of inline styles); action row decomposed —
       plot controls keep the old row, Start/Stop toggle gets a prominent full-width row with the
       progress bar underneath. This resolves the Phase-1 "cramped action row" note. Remaining
       fine-tuning (spacing/polish) deferred to the user's visual pass after the block phases.
- **Riscrittura programmatica GUI (approved follow-up to Phases 0–3)**:
  - **R1 — programmatic builder, structural parity — DONE** (see CHANGELOG): `ui/mainWindow_ui.py`
    (hand-written `Ui_MainWindow`) replaces the generated Designer UI; `_build_shell()` deleted;
    runtime widgets absorbed; File/View/Tools/Help menu skeleton. Contract-checked (all
    `self.ui.<name>` refs exist) + offscreen instantiation verified. Old generated file kept as
    reference. **Pending: user visual check.**
  - **R2 — mockup style pass — DONE + fidelity fixes** (see CHANGELOG): full-width bottom status
    bar (36 px fixed — the unbounded height bug from the first check is fixed; pill + message
    left; F/D/T/S live readings + progress right, reset on Stop); titled cards with the title
    inside (Serial Connection, Measurement Setup, Current Readings, Temperature & PID); Start
    idle = accent blue (running red); F0–F9 chips; menu-bar corner theme toggle; plot canvases
    reordered [sweep+temp, frequency, dissipation].
  - **R2-bis — QSS refinement pass — DONE** (see CHANGELOG): refined palettes (softer borders /
    fields), rounded cards (10px) with 13px bold inside titles, restyled inputs, primary Connect /
    outline Refresh, larger Start (40px, 14px bold), pill chips, borderless bold readout values,
    themed tabs (accent on selected), slim rounded progress, in-window menu polish; TEC state
    banner converted to a theme-aware `_tec_state_pill` helper (off/warn/active/err, re-applied
    on theme switch). **Pending: user visual check.**
  - ⚠️ **Frequency and dissipation stay in TWO separate panels** — the user explicitly rejected
    the mockup's single dual-axis panel. Do not merge them.
    Other accepted deltas vs the mockup: per-overtone readings grid kept (NEXT is multi-overtone);
    Add-On menu superseded by Tools.
- **Fase 4 — plot interactions — DONE (pending user visual check; see CHANGELOG)**: grid off by
  default + per-plot toggle; custom right-click menu on all four plots (auto-scale, reset zoom,
  pan/select mouse mode, grid); **Δ cursors on the separate F and D panels** (Δt in s — axis is
  epoch µs —, ΔF Hz / ΔD ppm via nearest-sample on the fundamental (multiscan) or measured
  overtone (single); right-click per panel or View → Δ Cursors global toggle; items parented to
  the ViewBox with ignoreBounds so they survive clear() and don't drive autorange).
  **Deferred by decision**: min-Y-scale enforcement (to be integrated with `plot_force_yrange`).
  Next: Fase 5 (menu wiring: Tools/Help actions already exist) and the user's GUI fine-tuning pass.
- **GUI fine-tuning — DONE this session (2026-07-17; all committed & pushed, see CHANGELOG)**:
  - **Sidebar compaction**: minimal F0–F9 chips; TEC ON/OFF/RESET on one compact row; **Set/Clear
    Reference merged into a single toggle** (`_toggle_reference`); Temperature state banner
    word-wraps; sidebar scroll `minimumWidth` 220 → 170; a long "Connected: <port>" no longer widens
    the sidebar (`label_COM_status` size policy `Ignored` + full name in tooltip).
  - **Temperature card**: datalog sampling-time selector + whole PID section **hidden** (widgets
    kept alive on a hidden standalone `tab_2`); the redundant inner `QTabWidget` container removed —
    controls sit directly in the card.
  - **Plot Controls card** (Autoscale · Set/Clear Reference · Clear) + new **Autoscale** button
    (`autoscale()` → X+Y autorange on all plots).
  - **Center layout**: vertical `QSplitter` (`plotSplitter`) — amplitude/phase-sweep + temperature
    on top, **collapsible/hideable** via the handle; per-overtone **readout cards moved above the
    plots** ("Frequency (Hz)" / "Dissipation (ppm)"); sidebar "Current Readings" card removed.
  - **Palette reduction** toward blue `#008EC0` + brown `#DD8E6B`: Start/Stop toggle **blue (idle) /
    brown (running)** (added `brown` / `brown_hover` palette keys).
  - **App icon** now loads from an absolute module-relative path (`res/icon/favicon.png`). The only copy since 2026-12-23, with `favicon.ico`.
  - **Fix**: peak-detection / amplitude-sweep / temperature curves were white → invisible on the
    light theme's white plot background; now theme-aware (`theme.PLOT[theme]["curve"]` +
    `_curve_color()`, re-applied on theme switch).
- **Fase 5 — scientific menu wiring — DONE** (see CHANGELOG): `Help → Help` opens the software
  webpage + new `Help → About`; `View → Sidebar` / `View → Status bar` show/hide toggles
  (`_open_help_website`, `_show_about`, `_toggle_sidebar`, `_toggle_statusbar` in the controller).
  **The phased GUI redesign (Phases 0–5) is complete.**
- **GUI refinement pass — DONE (2026-07-17, see CHANGELOG)**: single **temperature ON/OFF toggle**
  (blue/brown, gated on the serial connection, synced to firmware TEC status;
  `_toggle_temperature_control`/`_update_tec_toggle`/`_tec_on`); unified **secondary outline button
  style** in `theme.py` (Connect/Disconnect, Refresh, AUTO/SET REF/CLEAR, T SET, TEC Reset — blue
  outline, brown for the deactivate state, grey outline disabled) with widths sized to the label
  (HBox + trailing stretch); renames **AUTO / SET REF↔UNSET REF / CLEAR / T SET**; **bold card titles**
  via the QGroupBox widget font (Qt ignores font-weight on `::title`; card content reset to normal);
  **Start/Stop** larger, not bold, with ▷/□ glyphs; **Plot Controls** anchored under Temperature
  (sidebar stretch moved below it); removed redundant captions; **frequency selector shown only in
  Single Measurement** (`_source_changed` `setVisible`); **sidebar** default 300 px, resizable 260–400
  (brand `label_2` set to word-wrap to stop it pinning a ~459 px minimum); temperature setpoint +
  indicator right-aligned. ⚠️ A few small visual refinements remain (per the user, to do later).
- **GUI — remaining / TODO** (polish / optional, after the block phases):
  - **Harmonise the remaining state colors** (status pill yellow/red/green) toward the blue+brown
    palette (deferred by the user during the palette-reduction step).
  - **min-Y-scale** enforcement (integrate with `Constants.plot_force_yrange`).
  - ~~Dedicated "Advanced Temperature Control" window~~ — **done** as Tools → PID Control, carried
    from `main` on 2026-09-08; the hidden `tab_2` widgets and their three functions removed on
    2026-09-09 (`43483b7`).
  - **Peak Data View: Y follows only when the gesture stops** — parked 2026-09-09 on `main`
    (Marco's call); the numbers and the design are in `main`'s HANDOFF §5. Shared code: build it on
    `main`, cherry-pick here.
  - **Confirmed UX decisions**: single StartStop toggle; **TEC/PID kept in the sidebar** (advanced
    window later); System Log as a tab; default theme light; **frequency & dissipation stay TWO
    separate panels** (single dual-axis panel rejected).
  - ⚠️ **Preserve (do NOT copy Q-1 blindly)**: Q-1 v3.0 has *no* temperature control — NEXT's
    **TEC/Peltier + PID** must stay; and NEXT's **multiscan** multi-overtone selection differs from
    Q-1's single-overtone measurement.

Quick wins:
- **Disconnected-sensor detection** (ported from openQCM Q-1; detailed plan ready, awaiting go):
  add `Constants.min_valid_q_factor = 100` and, in `parameters_finder` — **both** `Multiscan.py`
  (before the `return` ~:317) and `Serial.py` (~:319) — set `self._err1 = self._err2 = 1` when the
  true Q is below the threshold, so amplifier noise from a detached sensor is not logged as a peak.
  **Adaptation — do NOT blind-copy Q-1**: our `parameters_finder` returns `Qfac` = *bandwidth*
  (consumed by the dissipation calc), not a Q-factor. Compute a separate local
  `q_factor = freq_resonance / bandwidth` (inside `np.errstate(divide='ignore', invalid='ignore')`,
  so `bandwidth == 0` → `inf` → passes) **only** for the guard; leave the returned `Qfac` and the
  dissipation untouched. Reuses the existing `_err1/_err2` → `parser6.add6(...)` "-3dB not found"
  pipeline (no new plumbing). Threshold `100` is Q-1's (its bandwidth is FWHM `0.707·f_max`); ours
  uses `f_max - THRESHOLD_DB` (0.3 dB), so the value **must be validated/tuned on hardware** with a
  physically disconnected sensor. Optional first step: synthetic Lorentzian-vs-noise check offline.
- ~~**Robust firmware query**~~ — done on 2026-08-31, though not the way this line proposed. Q-1's
  range-priming answers a different failure (a firmware that misparses `'F'` as a sweep command);
  ours was a board still streaming the rest of its sweep. The cure is `_drain_serial()`, the `'Q'`
  command and `_board_busy()`; see §3, "Asking the board a question while it may still be talking".
- ~~**Firmware updater .hex is two versions behind**~~ — done on 2026-09-01. `firmware_update/`
  now carries both `0.1.5e` images (`0.1.5d` until 2026-12-22) and `_firmware_image()` chooses between them from the version the
  board just reported, so the loader opens with the image already in it. What follows is kept
  because the reasoning is the reusable part. The folder used to ship the `0.1.5` image (POT 180)
  while the software expected **`0.1.5c`** (`'S'` and `'Q'`), so anyone who ran the
  bundled updater landed on a firmware the software would immediately ask them to update.
  ⚠️ **Still to verify: the whole procedure under Windows**, before a production build. Only the
  macOS branch has been run on hardware (2026-09-01, prototype board `0.1.5a-TEST` → `0.1.5c-TEST`).
  The Windows branch hands the image to `TyUploader.exe` through `subprocess.Popen`, because
  `os.startfile` takes no arguments — a different call, on a different loader, never executed.
  ⚠️ **Corrected 2026-09-01**: this line used to say the `0.1.5c` image was *already built*. It was
  not — and **no `-TEST` variant had ever been built either**; only `0.1.5a` and `0.1.5b` non-TEST
  carried a `.hex`. Both `0.1.5c` images have now been built (`teensy:avr 1.58.1`, FLASH 55 120 B
  and 45 500 B) and live beside their sketches. What was still open at that point was the swap
  inside `firmware_update/` — done the same day, as the top of this bullet says — and the question
  underneath it: the loader is opened with **no file**, so the
  operator picks the image by hand out of a folder whose only `.hex` is the wrong version and, on a
  prototype, the wrong variant. The software already knows which it wants — it has just read the
  reported version, `-TEST` suffix included — and `open -a Teensy.app <hex>` hands it over, which is what `_firmware_image()` now does.

Backend backlog ported from the more mature **openQCM Q-1** sibling codebase (its CHANGELOG is the
roadmap). ⚠️ Each Q-1-inspired change needs a **detailed plan + explicit approval before coding**
(code must be adapted to this repo, not copied verbatim — see the Q-factor example above):
- **Tracking safety (auto-disable / auto-resume)**: disable auto-tracking after N consecutive
  sweeps with the peak lost, auto-resume when it returns. Backend = a `_consecutive_edge_errors`
  counter in the acquisition process + tracking events on a parser queue + Worker→GUI notifications
  (Q-1: disable after 10, resume after 5). Builds on the disconnected-sensor guard (same `_err`
  pipeline). GUI status-bar notification part deferred.
- **Peak-detection validations**: validate the fundamental is a plausible QCM frequency
  (4-6 / 9-11 MHz), flag when all expected overtones are zero, auto-detect QCM type (5/10 MHz),
  tune the magnitude/phase cross-validation threshold. Two-phase detection already exists in
  `processors/Calibration.py` (`peak_detection_qcm_fundamental` / `..._overtones`).
- ~~**Windows serial anti-jitter**~~ — done on `main` on 2026-10-22 (`438dfbf`, carried here as `c70b93b`):
  the read loops of all three processes spun for the whole sweep; a turn with nothing waiting now sleeps
  1 ms. Measured on `main`'s board: multiscan 78.7 % → 11.9 % of a core, cycle length unchanged.
- **Minor / defensive**: `FileManager.create_dir(None)` raises `TypeError`; `file_exists(None)`
  returns `None`. (`Constants.environment` is now the production 8.)

Later (GUI / firmware / packaging — deferred). Already done in the GUI redesign: the System Log tab,
the light theme, the overtone quick-select; measurement cursors exist in the Datalog View only.
Still deferred: packaging (`common/resources.py` + hardcoded-icon fix, PyInstaller);
cross-platform validation; merge the impedance feature once stable (make the conductance method
selectable).

## 6. Conventions and gotchas

- **Two sessions in one worktree share the git index.** On 2026-12-22 files staged by one session were swept into
  the commit of another, `49166d8` ("SI figures"), which therefore also holds the PS Lorentzian label change. Commit by name, `git commit -- <files>`,
  and never leave files staged while running something else.
  One session at a time edits this file and `CHANGELOG.md` (rules in `CLAUDE.md`).

- **Licences** (Marco, 2026-12-22): code and firmware GPL-3.0-or-later (`LICENSE`), data and texts CC BY 4.0, schematic
  CC BY-SA 4.0 (`LICENSES/`). `LICENSING.md` is the same file on both branches: a new third-party library or data sheet
  goes in its table, with the licence its authors gave it.
- **PyQt5 = 5.9.2 is mandatory**: the GUI uses the classic `QtGui` widget namespace
  (`QtGui.QMainWindow`, `QtGui.QPushButton`…); PyQt5 ≥5.11 moves widgets to `QtWidgets` and breaks the
  app. **Python 3.9.12**. Tested on macOS Intel and Apple Silicon. Conda is the reproducible route
  (see `software/environment.yml`).
- **Runtime-rewritten data files** (`Calibration_5MHz/10MHz.txt`, `PeakFrequencies*.txt`,
  `sweep_data/1-9.txt`): the program overwrites them. They are versioned as **defaults** (the Raw Data
  view / calibration need them in a fresh clone) but should be marked **`skip-worktree`** on each
  machine so runtime rewrites do not pollute git — it is a **local, per-clone** setting:

  ```bash
  git update-index --skip-worktree \
    software/openQCM/Calibration_5MHz.txt software/openQCM/Calibration_10MHz.txt \
    software/openQCM/PeakFrequencies.txt software/openQCM/PeakFrequenciesRT.txt \
    software/openQCM/sweep_data/1.txt software/openQCM/sweep_data/3.txt \
    software/openQCM/sweep_data/5.txt software/openQCM/sweep_data/7.txt \
    software/openQCM/sweep_data/9.txt
  ```

- ⚠️ **Two CRLF files**: `processors/Calibration.py` (685 CRLF since `c203e2d`) and `common/fileStorage.py` (171 CRLF), no bare
  LF (`main`'s HANDOFF lists three; `switcher`, the third, is not touched here, and `Sigma_Clip` and
  `ReadLine` were removed as dead in `7d28821`). Edit them in binary: a text-mode
  read/write normalises to LF and the diff becomes the whole file — 2026-09-17, on both branches, caught by
  the 351-line stat before the push and rewritten. Count `\r\n` before committing.
- **No dead code in comments** (since the 2026-12-18 cleanup, CHANGELOG): code that is no longer
  used is deleted, not commented out or parked in a `''' '''` string — git keeps the history, and
  so no `VER 0.1.x` / `Phase n` tags either. A comment says *why*; every module starts with a
  docstring saying which process it runs in and who calls it. A comments-only commit is verified by
  comparing `ast.dump` of the file before and after with comments and stand-alone strings stripped:
  it must be identical.
- **GUI can't be tested headless**: run static checks (`python -m py_compile ...` and
  `python -c "from openQCM.app import OPENQCM"` from `software/`), then leave the on-device smoke test
  to a human.
- ⚠️ **A `QMessageBox` window title is discarded on macOS.** Measured: `setWindowTitle("FIRMWARE
  UPDATE")` followed by `windowTitle()` returns `''` — **before** `show()`, so it is not the
  platform plugin, it is Qt applying the macOS convention that an alert has no title. Every
  `PopUp.*` call in this application passes a title, and on macOS **none of them is displayed**.
  The consequence is a rule, not a curiosity: the *message* has to carry everything the operator
  needs, because the word that would have named the dialog is not on screen. Do not fix this by
  putting the title back — it cannot be put back; put it in the text.

- **Every change goes into `CHANGELOG.md`** (unless explicitly told not to, e.g. a fix that just
  restores pre-existing behavior); keep the **README** aligned with substantial changes. Commits use
  Conventional Commits + a `Co-Authored-By` trailer.
- Propose a plan and wait for approval before invasive changes.
