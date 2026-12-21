# -*- coding: utf-8 -*-
"""
compare_results.py — compare two results trees of the paper pipeline file by file.

    python compare_results.py NEW_DIR REF_DIR [--atol 1e-9] [--rtol 1e-9]

CSV: same rows and columns, then per numeric column the largest absolute and relative difference, and the count of
changed non-numeric cells (fold decisions, labels): a changed classification is listed, never hidden in a number.
JSON: the same on every numeric leaf, and changed non-numeric leaves. Markdown and other text: identical or the
number of differing lines. Files present on one side only are listed. reproduce_manifest.json is skipped.
Exit status 0 when everything agrees within the tolerances, 1 otherwise. Called by reproduce.py --compare.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import pandas as pd

SKIP = {"reproduce_manifest.json"}


def files(root):
    out = set()
    for d, _, names in os.walk(root):
        for n in names:
            if n not in SKIP and not n.startswith("."):
                out.add(os.path.relpath(os.path.join(d, n), root))
    return out


def compare_csv(a, b, atol, rtol):
    x, y = pd.read_csv(a), pd.read_csv(b)
    if list(x.columns) != list(y.columns):
        return False, "columns differ: +%s −%s" % (sorted(set(x.columns) - set(y.columns)), sorted(set(y.columns) - set(x.columns)))
    if len(x) != len(y):
        return False, "rows %d vs %d" % (len(x), len(y))
    worst, worst_col, worst_rel, changed = 0.0, "", 0.0, []
    for c in x.columns:
        if pd.api.types.is_numeric_dtype(x[c]) and pd.api.types.is_numeric_dtype(y[c]) and not pd.api.types.is_bool_dtype(x[c]):
            u, v = x[c].to_numpy(float), y[c].to_numpy(float)
            nan_mismatch = int((np.isnan(u) != np.isnan(v)).sum())
            if nan_mismatch:
                changed.append("%s: %d NaN mismatches" % (c, nan_mismatch))
            m = ~(np.isnan(u) | np.isnan(v))
            d = np.abs(u[m] - v[m])
            if d.size and d.max() > worst:
                worst, worst_col = float(d.max()), c
                worst_rel = float(np.max(d / np.maximum(np.abs(v[m]), 1e-300)))
            if d.size and np.any(d > atol + rtol * np.abs(v[m])):
                changed.append("%s: max |Δ| %.3g" % (c, d.max()))
        else:
            k = int((x[c].astype(str) != y[c].astype(str)).sum())
            if k:
                changed.append("%s: %d cells changed" % (c, k))
    msg = "rows %d, max |Δ| %.3g (%s, rel %.2g)" % (len(x), worst, worst_col or "-", worst_rel)
    return not changed, msg + ("; " + "; ".join(changed) if changed else "")


def leaves(o, prefix=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from leaves(v, "%s/%s" % (prefix, k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, "%s[%d]" % (prefix, i))
    else:
        yield prefix, o


def compare_json(a, b, atol, rtol):
    x, y = dict(leaves(json.load(open(a)))), dict(leaves(json.load(open(b))))
    if set(x) != set(y):
        return False, "keys differ: %d only new, %d only ref" % (len(set(x) - set(y)), len(set(y) - set(x)))
    worst, bad = 0.0, []
    for k in x:
        u, v = x[k], y[k]
        if isinstance(u, (int, float)) and isinstance(v, (int, float)) and not isinstance(u, bool):
            if math.isnan(u) and math.isnan(v):
                continue
            d = abs(u - v)
            worst = max(worst, d)
            if not d <= atol + rtol * abs(v):
                bad.append(k)
        elif u != v:
            bad.append(k)
    return not bad, "max |Δ| %.3g%s" % (worst, "; %d leaves differ, first %s" % (len(bad), bad[0]) if bad else "")


def compare_text(a, b):
    x, y = open(a, encoding="utf-8").read().splitlines(), open(b, encoding="utf-8").read().splitlines()
    if x == y:
        return True, "identical"
    diff = sum(1 for i in range(max(len(x), len(y))) if (x[i] if i < len(x) else None) != (y[i] if i < len(y) else None))
    return False, "%d of %d lines differ" % (diff, max(len(x), len(y)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("new"); ap.add_argument("ref")
    ap.add_argument("--atol", type=float, default=1e-9); ap.add_argument("--rtol", type=float, default=1e-9)
    a = ap.parse_args()
    fn, fr = files(a.new), files(a.ref)
    ok_all = True
    for rel in sorted(fn | fr):
        if rel not in fr:
            print("NEW ONLY   %s" % rel); ok_all = False; continue
        if rel not in fn:
            print("REF ONLY   %s" % rel); ok_all = False; continue
        p, q = os.path.join(a.new, rel), os.path.join(a.ref, rel)
        if rel.endswith(".csv"):
            ok, msg = compare_csv(p, q, a.atol, a.rtol)
        elif rel.endswith(".json"):
            ok, msg = compare_json(p, q, a.atol, a.rtol)
        else:
            ok, msg = compare_text(p, q)
        ok_all &= ok
        print("%-10s %s: %s" % ("same" if ok else "DIFFERS", rel, msg))
    print("all within tolerance" if ok_all else "differences found (atol %g, rtol %g)" % (a.atol, a.rtol))
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
