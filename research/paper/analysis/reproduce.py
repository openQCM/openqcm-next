# -*- coding: utf-8 -*-
"""
reproduce.py — the whole paper pipeline in order, from the raw sweeps to the LaTeX sources (and, with --pdf, the PDFs).

    python reproduce.py [--pdf] [--compare REF_RESULTS_DIR]

Steps (each a script of this folder, run with this interpreter, cwd = analysis/):
    1  run_estimators.py      DS-2: 45 sweeps × 7 estimators, as-is and firmware-corrected → results/sweeps_*.csv
    2  run_glucose.py         DS-3: 75 sweeps × 7 estimators → results/glucose_sweeps_*.csv, glucose_tables_*.md
                              (its datalog section needs the gitignored full datalog and is skipped without it)
    3  run_v2.py              shifts, KG-1/2/3, bias, φ, glucose ratios and resolution, datalogs → results/v2/<variant>/
    4  run_bias_theory.py     closed forms against model curves, OSL delays → results/bias_theory.*, closed_forms_check.csv
    5  run_forward_model.py   synthetic truth through the front end → results/forward_model.*
    6  run_glucose_kg3.py     glucose against the CRC table → results/v2/<variant>/glucose_kg3_crc.csv
    7  run_sensitivity.py     fold threshold, window, baseline, smoothing, firmware, thinning → results/v2/review/
    8  run_detector_levels.py levels at the detector (|H| and |K·H|) and the ADC, inversion round trip → results/v2/review/
    9  run_bias_checks.py     bias law with known vs estimated baseline; Δf_A − Δf_P on the data → results/v2/review/
   10  run_kg_uncertainty.py  KG-1/2/3 with propagated uncertainty, leave-one-out, scenarios → results/v2/review/
   11  run_frequency_grid.py  requested vs synthesised frequency (float tuning word), effect on A and P → results/v2/review/
   12  make_figures_v2.py     Figs. 2–8 and the SI figures → ../figures_v2/, provenance → results/v2/figure_provenance_v2.md
   13  make_si.py             SI tables → ../manuscript/supporting_information.md
   14  md2tex.py              LaTeX → ../arxiv/
   15  (--pdf) pdflatex/bibtex of main, si, main_review, si_review in ../arxiv/

Every step reads only the raw data (research/ and docs/impedance-analysis/reference-sweep/), the instrument software
files named in MANIFEST_INPUTS and the outputs of the steps before it. results/reproduce_manifest.json records the
interpreter and package versions, the git commit and the SHA-256 of every input. With --compare the results tree is
compared with REF_RESULTS_DIR by compare_results.py (run the pipeline in a copy and point --compare at the
repository's results/ to check that nothing moved).
"""
import argparse
import datetime
import hashlib
import json
import os
import platform
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.dirname(HERE)
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
STEPS = ["run_estimators.py", "run_glucose.py", "run_v2.py", "run_bias_theory.py", "run_forward_model.py",
         "run_glucose_kg3.py", "run_sensitivity.py", "run_detector_levels.py", "run_bias_checks.py", "run_kg_uncertainty.py",
         "run_frequency_grid.py",
         "make_figures_v2.py", "make_si.py", "md2tex.py"]
# Inputs outside analysis/, relative to the repository root; '*' entries are expanded.
MANIFEST_INPUTS = [
    "research/air-ipa-water-1920-2026-09-11/data/sweep_dumps_2026-09-11.npz",
    "research/air-ipa-water-1920-2026-09-11/data/2026-09-11_12-14-42_multi.csv",
    "research/air-ipa-water-1920-2026-09-11/data/2026-09-11_12-14-42_multi_amplitude.csv",
    "research/air-ipa-water-1920-2026-09-10/data/2026-09-10_17-10-06_multi.csv",
    "research/air-ipa-water-1920-2026-09-10/data/2026-09-10_17-10-06_multi_amplitude.csv",
    "research/board-125MHz-air-2026-09-03/g*.txt",
    "research/osl-125MHz-2026-09-03/cal_*.txt",
    "research/glucose-2024-05-29/data/sweep_raw_2024-05-29.npz",
    "research/glucose-2024-05-29/data/2024-May-29_14-21-38_multi_2_extract.csv",
    "research/glucose-2024-05-29/data/2024-May-29_14-21-38_multi_.csv",
    "docs/impedance-analysis/reference-sweep/g1.txt",
    "software/openQCM/sweep_data/fit_admittance.py",
    "software/openQCM/core/constants.py",
    "research/paper/data/bom/openqcm_next_bom.csv",
    "docs/schematic/verification/asbuilt-netlist.json",
    "research/paper/literature/references.bib",
    "research/paper/manuscript/manuscript.md",
    "research/paper/manuscript/supporting_information.template.md",
    "research/paper/figures_v2/fig01_measurement_circuit.svg",
]
LATEX_DOCS = ("main", "si", "main_review", "si_review")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def inputs():
    import glob
    out = {}
    for rel in MANIFEST_INPUTS:
        paths = sorted(glob.glob(os.path.join(ROOT, rel))) if "*" in rel else [os.path.join(ROOT, rel)]
        for p in paths:
            out[os.path.relpath(p, ROOT)] = sha256(p) if os.path.exists(p) else "absent"
    for name in sorted(os.listdir(HERE)):
        if name.endswith(".py"):
            out[os.path.relpath(os.path.join(HERE, name), ROOT)] = sha256(os.path.join(HERE, name))
    return out


def versions():
    v = dict(python=platform.python_version(), platform=platform.platform())
    for mod in ("numpy", "scipy", "pandas", "matplotlib"):
        try:
            v[mod] = __import__(mod).__version__
        except ImportError:
            v[mod] = "absent"
    return v


def git_commit():
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "research/paper", "software"], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.strip() != ""
        return dict(commit=sha, dirty=dirty)
    except (OSError, subprocess.CalledProcessError):
        return dict(commit="unknown (not a git checkout)", dirty=None)


def run_step(cmd, cwd):
    t0 = time.time()
    print("==>", " ".join(cmd), flush=True)
    # pdflatex wraps its messages at a fixed number of bytes and may cut a UTF-8 character in two: never fail on decoding
    r = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout[-4000:])
        sys.exit("step failed (exit %d): %s" % (r.returncode, " ".join(cmd)))
    return round(time.time() - t0, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also compile the four LaTeX documents in ../arxiv")
    ap.add_argument("--compare", metavar="REF_RESULTS_DIR", help="compare results/ with this tree at the end")
    args = ap.parse_args()
    manifest = dict(started=datetime.datetime.now().isoformat(timespec="seconds"), versions=versions(),
                    git=git_commit(), inputs=inputs(), steps={})
    for step in STEPS:
        manifest["steps"][step] = run_step([sys.executable, step], HERE)
    if args.pdf:
        tex = os.path.join(PAPER, "arxiv")
        for doc in LATEX_DOCS:
            t = 0.0
            for cmd in (["pdflatex", "-interaction=nonstopmode", "-halt-on-error", doc], ["bibtex", doc],
                        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", doc],
                        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", doc]):
                t += run_step(cmd, tex)
            manifest["steps"]["latex:" + doc] = round(t, 1)
    manifest["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    with open(os.path.join(HERE, "results", "reproduce_manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    print("wrote results/reproduce_manifest.json")
    if args.compare:
        sys.exit(subprocess.run([sys.executable, "compare_results.py", os.path.join(HERE, "results"), args.compare],
                                cwd=HERE).returncode)


if __name__ == "__main__":
    main()
