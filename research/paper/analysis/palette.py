# -*- coding: utf-8 -*-
"""
palette.py — the colours of the figures of the paper, in one place. Imported by make_figures.py, make_figures_v2.py and
make_figures_v2b.py; draws nothing.

Two families, read as literals from the instrument software (software/openQCM/core/constants.py, no Qt import): the blues
of the frequency plots and the browns of the dissipation plots, one shade per overtone.
    FC[n], GC[n]   frequency-like and bandwidth-like quantities, shade = overtone
    BLUE, BROWN    the n = 3 shades: V_MAG/V_PHS, G/B, Δf/ΔΓ, first/second instrument, fit/simple estimator
    MED            one colour per medium, where the colour is the medium (Figs. 4 and 7, SI)
    EST_C          one colour per estimator (SI): the fits on the rotated curve in blue, the estimators read on the maximum
                   or on the half height in brown, the symmetric fits in grey, the magnitude in black
"""
from pathlib import Path
import ast

N = [1, 3, 5, 7, 9]
TXT, TXT2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
_lit = {}
for _node in ast.walk(ast.parse((Path(__file__).resolve().parents[3] / "software/openQCM/core/constants.py").read_text())):
    if isinstance(_node, ast.Assign):
        for _t in _node.targets:
            if isinstance(_t, ast.Name) and _t.id in ("plot_color_multi", "plot_color_multi_diss"):
                _lit[_t.id] = ast.literal_eval(_node.value)
FC = dict(zip(N, [tuple(v / 255 for v in c) for c in _lit["plot_color_multi"]]))
GC = dict(zip(N, [tuple(v / 255 for v in c) for c in _lit["plot_color_multi_diss"]]))
BLUE, BROWN = FC[3], GC[3]
MED = dict(air="#929292", water="#2a78d6", ipa="#159570", gluc05="#ca9500", gluc075="#d66a35", gluc10="#99468c")
EST_C = dict(psl=BLUE, circle=FC[7], argmax_hh=BROWN, midpoint=GC[7], sym_lin=TXT2, sym="#a3a29c", mag_argmax=TXT)
