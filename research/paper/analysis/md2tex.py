# -*- coding: utf-8 -*-
"""
md2tex.py — converts the manuscript and the Supporting Information (the constrained Markdown subset used in
manuscript/*.md) to LaTeX for arXiv, without pandoc.

    python md2tex.py            → arxiv/main.tex, arxiv/si.tex, arxiv/figures/*.pdf|png, arxiv/references.bib
                                  + arxiv/main_review.tex and si_review.tex: main text and SI with continuous line numbers
                                  (lineno, numbers also on display equations), for annotating the PDF in review; not for submission.

Supported: YAML front matter (title, date, abstract); # / ## headings; paragraphs; **bold**, *italic*; $...$ and $$...$$
with \tag{n}; [@key; @key2] and [@key, Eq. 13] citations (natbib \citep); ![caption](path) figures (one per paragraph);
pipe tables (converted to tabularx / small longtable); plain-text subscripts of symbols ("Δf_KG", in table headers); numbered and bulleted lists; `code`; Unicode symbols mapped to
LaTeX where pdflatex needs it. Everything else is passed through.
Cross-references: "Fig. 2a", "Eqs. (2)–(3)", "Table 1", "Section 4" (and a bare "S5" in the SI) link to the labels of the
same document; references from the main text to the SI and back stay plain text, the two PDFs being separate files.
"""
import os, re, shutil, glob

HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.normpath(os.path.join(HERE, ".."))
MS, AX, FIG = os.path.join(P, "manuscript"), os.path.join(P, "arxiv"), os.path.join(P, "figures_v2")

UNI = {"−": "$-$", "…": "\\ldots{}", "→": "$\\rightarrow$", "≈": "$\\approx$", "≤": "$\\le$", "≥": "$\\ge$", "×": "$\\times$", "±": "$\\pm$", "°": "\\textdegree{}",
       "Γ": "$\\Gamma$", "Δ": "$\\Delta$", "φ": "$\\varphi$", "δ": "$\\delta$", "ρ": "$\\rho$", "η": "$\\eta$", "μ": "$\\mu$", "σ": "$\\sigma$", "ε": "$\\epsilon$", "ω": "$\\omega$", "π": "$\\pi$", "τ": "$\\tau$",
       "√": "$\\surd$", "Ω": "$\\Omega$", "⁻": "$^{-}$", "¹": "$^{1}$", "²": "$^{2}$", "³": "$^{3}$", "⁶": "$^{6}$", "ᐟ": "/", "·": "$\\cdot$", "∝": "$\\propto$", "≠": "$\\ne$", "≫": "$\\gg$", "’": "'", "“": "``", "”": "''", "–": "--", "—": "---", "\u00a0": "~", "\u202f": "\\,", "½": "$\\tfrac12$"}


SUP = {"⁻": "-", "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "ᐟ": "/"}


SYM = re.compile(r"(?<!\w)(\w{1,3}\)?)_([A-Za-zΓ]+)(?!\w|\.\w)")          # "Γ_hh", "Δf_KG", "(ρη)_water": a symbol, not a file name


def subscript(m):
    """The subscript of a symbol written in plain text (table headers), set as in the equations."""
    s = m.group(1)
    return "$_{%s}$" % ("\\Gamma" if "Gamma" in s else "G\\max" if s == "Gmax" else s if len(s) == 1 else "\\mathrm{%s}" % s)


def esc_text(t):
    """Escape LaTeX specials in prose (outside math), map Unicode."""
    t = re.sub("[" + "".join(SUP) + "]+", lambda m: "\x01" + "".join(SUP[c] for c in m.group(0)) + "\x02", t)
    out = []; i = 0
    while i < len(t):
        c = t[i]
        if c == "\x01":
            j = t.index("\x02", i); out.append("$^{" + t[i + 1:j] + "}$"); i = j + 1; continue
        if c in "%&#_":
            out.append("\\" + c)
        elif c == "~":
            out.append("\\textasciitilde{}")
        elif c == "^":
            out.append("\\textasciicircum{}")
        elif c in UNI:
            out.append(UNI[c])
        else:
            out.append(c)
        i += 1
    return "".join(out)


def math_fix(m):
    """Inside math: a few Unicode symbols that may appear."""
    rep = {"−": "-", "Γ": "\\Gamma ", "Δ": "\\Delta ", "φ": "\\varphi ", "ρ": "\\rho ", "η": "\\eta ", "μ": "\\mu ", "π": "\\pi ", "√": "\\sqrt", "×": "\\times ", "·": "\\cdot ", "°": "^\\circ ", "≤": "\\le ", "≥": "\\ge ", "≈": "\\approx ", "…": "\\ldots "}
    for a, b in rep.items():
        m = m.replace(a, b)
    return m


def cites(t):
    def one(m):
        body = m.group(1)
        keys = [k.strip() for k in body.split(";")]
        ks, post = [], []
        for k in keys:
            mm = re.match(r"@([A-Za-z0-9_:-]+)(.*)", k.strip())
            if not mm:
                return m.group(0)
            ks.append(mm.group(1))
            if mm.group(2).strip(" ,"):
                post.append(mm.group(2).strip(" ,"))
        return "\\citep%s{%s}" % (("[%s]" % esc_text("; ".join(post))) if post else "", ", ".join(ks))
    return re.sub(r"\[(@[^\]]+)\]", one, t)


LABELS = set()                                      # targets of the document being converted, filled by convert()
KIND = {"Fig": "fig", "Eq": "eq", "Tab": "tab", "Sec": "sec"}
NUM = r"(?:\(\d+\)|S?\d+(?:\.\d+)?)(?:[a-d](?:,[a-d])*)?"          # "(4)", "2a,b", "S6", "3.3"
REF = re.compile(r"\b(?P<head>Fig(?:s?\.|ures?)|Eq(?:s?\.|uations?)|Tables?|Sections?)\s+(?P<first>" + NUM + ")"
                 r"(?P<rest>(?:(?:, | and |, and |--)" + NUM + r"(?![\w%]))*)"
                 r"|(?<![\w.\\/{-])(?P<sec>S\d{1,2})(?![\w.]\w|\w)")


def linkrefs(t):
    """Figures, equations, tables and sections cited in the prose become links to their label. A number without a label in
    this document (the other PDF, or an equation of a cited work) stays plain text. Lists are read only after a plural head."""
    def link(kind, num, shown):
        key = "%s:%s" % (kind, re.match(r"\(?(S?\d+(?:\.\d+)?)", num).group(1))
        return "\\hyperref[%s]{%s}" % (key, shown) if key in LABELS else shown

    def one(m):
        if m.group("sec"):
            return link("sec", m.group("sec"), m.group("sec"))
        head, first, rest = m.group("head"), m.group("first"), m.group("rest")
        kind = KIND[head[:2] if head.startswith("Eq") else head[:3]]
        if rest and head.rstrip(".")[-1] == "s":
            rest = re.sub(NUM, lambda k: link(kind, k.group(0), k.group(0)), rest)
        return link(kind, first, head + "~" + first) + rest
    return REF.sub(one, t)


def inline(t):
    """Prose with inline math, citations, bold, italic, code."""
    bold = re.split(r"(\*\*(?=\S)[^*]+(?<=\S)\*\*)", t)          # a bold span may contain math: convert its content on its own
    if any(k % 2 and "$" in b for k, b in enumerate(bold)):
        return "".join("\\textbf{%s}" % inline(b[2:-2]) if k % 2 else inline(b) for k, b in enumerate(bold))
    parts = re.split(r"(\$[^$]+\$)", t)
    out = []
    for k, p in enumerate(parts):
        if k % 2 == 1:
            out.append("$" + math_fix(p[1:-1]) + "$")
        else:
            p = cites(p)
            segs = re.split(r"(\\citep(?:\[[^\]]*\])?\{[^}]*\}|`[^`]+`)", p)
            for j, s in enumerate(segs):
                if j % 2 == 1:
                    if s.startswith("`"):
                        # paths and file names may break after "/" and "_" (no hyphen), or long ones overrun the margin
                        out.append("\\texttt{" + esc_text(s[1:-1]).replace("/", "/\\allowbreak{}").replace("\\_", "\\_\\allowbreak{}") + "}")
                    else:
                        out.append(s)
                else:
                    s = re.sub("\x03(.+?)\x04", subscript, esc_text(SYM.sub("\\1\x03\\2\x04", s)))
                    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
                    s = re.sub(r"(?<![\w\\])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"\\emph{\1}", s)
                    out.append(linkrefs(s))
    return "".join(out)


def table_tex(lines, caption=None, cols=None):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines if not re.match(r"^\s*\|?\s*-{3,}", l)]
    rows = [r for r in rows if not all(set(c) <= set("-: ") for c in r)]
    ncol = max(len(r) for r in rows)
    small = ncol > 7; wide = ncol >= 8
    env = "longtable" if len(rows) > 25 or wide or cols else "tabular"
    spec = "l" * ncol if not small else "@{}" + "l" * ncol + "@{}"
    if cols:                                        # {cols=a,b,...}: landscape long table with wrapping columns, fractions of the line
        assert len(cols) == ncol, "cols: %d widths for %d columns" % (len(cols), ncol)
        wide = small = True
        spec = "@{}" + "".join(">{\\raggedright\\arraybackslash}p{%.3f\\linewidth}" % w for w in cols) + "@{}"
    L = []
    if env == "tabular":
        # main-text tables: tabularx with wrapping columns so that long cells never overflow the line
        L.append("\\begin{table}[htbp]\\centering" + ("\\scriptsize\\setlength{\\tabcolsep}{2.5pt}" if ncol >= 7 else "\\footnotesize"))
        if caption: L.append("\\caption{%s}\\label{tab:%s}" % caption)
        if ncol >= 3:
            L.append("\\begin{tabularx}{\\linewidth}{%s}\\toprule" % (">{\\raggedright\\arraybackslash}X" * ncol))
            env = "tabularx"
        else:
            L.append("\\begin{tabular}{%s}\\toprule" % spec)
    else:
        L.append(("\\begin{landscape}" if wide else "") + "{" + ("\\scriptsize\\setlength{\\tabcolsep}{2pt}" if small else "\\small"))
        if cols: L.append("\\setlength{\\LTcapwidth}{\\linewidth}\\renewcommand{\\arraystretch}{1.25}")
        if not caption:                                       # its anchor must not take the name of the next numbered table
            table_tex.plain = getattr(table_tex, "plain", 0) + 1; L.append("\\renewcommand{\\theHtable}{plain.%d}" % table_tex.plain)
        L.append("\\begin{longtable}{%s}" % spec)
    header = " & ".join(inline(c) for c in rows[0]) + " \\\\\\midrule"
    if env == "longtable":
        if caption:                                       # the caption is repeated on every page, its label belongs to the first one
            L.append("\\caption{%s}\\label{tab:%s}\\\\\n\\toprule\n" % caption + header + "\\endfirsthead\n\\caption[]{%s}\\\\" % caption[0])
        L.append("\\toprule")
        header += "\\endhead"
    L.append(header)
    for r in rows[1:]:
        r = r + [""] * (ncol - len(r))
        L.append(" & ".join(inline(c) for c in r) + " \\\\")
    L.append("\\bottomrule")
    L.append("\\end{%s}" % env + (("}" + ("\\end{landscape}" if wide else "")) if env == "longtable" else "\\end{table}"))
    if env == "longtable" and not caption:
        L.append("\\addtocounter{table}{-1}")          # longtable steps the counter even without a caption
    return "\n".join(L)


def convert(md_path, figprefix="figures/", si=False):
    s = open(md_path).read()
    meta = {}
    if s.startswith("---"):
        end = s.index("\n---", 3); fm = s[3:end]; s = s[end + 4:]
        m = re.search(r'title:\s*"(.*)"', fm); meta["title"] = m.group(1) if m else ""
        m = re.search(r'date:\s*"(.*)"', fm); meta["date"] = m.group(1) if m else ""
        m = re.search(r'author:\s*\n((?:\s+-\s*".*"\n)+)', fm); meta["authors"] = re.findall(r'"(.*)"', m.group(1)) if m else []
        for key in ("affiliation", "correspondence"):
            m = re.search(key + r':\s*"(.*)"', fm); meta[key] = m.group(1) if m else ""
        m = re.search(r"abstract:\s*\|\n((?:  .*\n?)+)", fm); meta["abstract"] = " ".join(l.strip() for l in m.group(1).splitlines()) if m else ""
    out = []
    blocks = [b.strip() for b in re.split(r"\n\s*\n", s.strip())]
    LABELS.clear()
    for b in blocks:
        for kind, pat in (("fig", r"!\[Fig\.\s*(S?\d+)\."), ("tab", r"\*\*Table (S?\d+)\.\*\*"), ("sec", r"#{1,2} (S?\d+(?:\.\d+)?)\.? "), ("eq", r"\$\$.*\\tag\{([^}]*)\}")):
            m = re.match(pat, b, re.S)
            if m: LABELS.add("%s:%s" % (kind, m.group(1)))
    pending_caption = pending_cols = None; nfig = 0
    for b in blocks:
        b = b.strip()
        if not b:
            continue
        if b.startswith("# "):
            t = b[2:].strip(); num = re.match(r"(S?\d+)\.", t); t = re.sub(r"^(\d+|S\d+)\.\s*", "", t)
            if t.lower().startswith("references"):
                continue
            star = "*" if t.lower().startswith(("data and code", "references", "supplementary materials", "author contributions", "funding", "data availability", "acknowledgments", "conflicts of interest")) else ""   # MDPI back matter: unnumbered
            out.append("\\section%s{%s}" % (star, inline(t)) + ("\\label{sec:%s}" % num.group(1) if num else ""))
        elif b.startswith("## "):
            t = b[3:].strip(); num = re.match(r"\d+\.\d+", t); t = re.sub(r"^\d+\.\d+\s*", "", t)
            out.append("\\subsection{%s}" % inline(t) + ("\\label{sec:%s}" % num.group(0) if num else ""))
        elif b.startswith("$$"):
            body = b.strip("$").strip()
            tag = re.search(r"\\tag\{([^}]*)\}", body)
            body = re.sub(r"\s*\\tag\{[^}]*\}", "", body)
            body = math_fix(body)
            if tag:
                out.append("\\begin{equation}\\tag{%s}\\label{eq:%s}\n%s\n\\end{equation}" % (tag.group(1), tag.group(1), body))
            else:
                out.append("\\[\n%s\n\\]" % body)
        elif b.startswith("!["):
            m = re.match(r"!\[(.*)\]\(([^()]*)\)(?:\{width=([0-9.]+)\})?$", b, re.S)   # optional {width=f}, fraction of \linewidth
            cap, path, wfrac = m.group(1), m.group(2), m.group(3)
            num = re.match(r"Fig\.\s*(S?\d+)\.", cap).group(1); cap = re.sub(r"^Fig\.\s*S?\d+\.\s*", "", cap)
            nfig += 1; assert num.lstrip("S") == str(nfig), "Fig. %s is figure %d in the PDF" % (num, nfig)      # label at the top of the figure, not at its caption
            fn = os.path.basename(path)
            if fn.endswith(".svg"): fn = fn[:-4] + ".png"
            if fn.endswith(".png") and os.path.exists(os.path.join(os.path.dirname(os.path.join(MS, path)), fn[:-4] + ".pdf")):
                fn = fn[:-4] + ".pdf"
            sub = "si/" if "/si/" in path else ""
            out.append("\\begin{figure}[htbp]\\phantomsection\\label{fig:%s}\\centering\n\\includegraphics[width=%s\\linewidth]{%s%s%s}\n\\caption{%s}\n\\end{figure}" % (num, wfrac or "", figprefix, sub, fn, inline(cap)))
        elif b.startswith("|"):
            out.append(table_tex(b.splitlines(), pending_caption, pending_cols)); pending_caption = pending_cols = None
        elif re.match(r"^\*\*Table S?\d+\.\*\*", b):
            m = re.search(r"\s*\{cols=([0-9.,]+)\}$", b)
            if m: pending_cols = [float(w) for w in m.group(1).split(",")]; b = b[:m.start()]
            pending_caption = inline(re.sub(r"^\*\*Table S?\d+\.\*\*\s*", "", b)), re.match(r"\*\*Table (S?\d+)", b).group(1)
        elif re.match(r"^(\d+\.|-)\s", b):
            items = re.split(r"\n(?=(?:\d+\.|-)\s)", b)
            env = "enumerate" if b[0].isdigit() else "itemize"
            out.append("\\begin{%s}\n" % env + "\n".join("\\item " + inline(re.sub(r"^(\d+\.|-)\s+", "", it.replace("\n", " "))) for it in items) + "\n\\end{%s}" % env)
        elif b.startswith("*") and b.endswith("*") and not b.startswith("**"):
            out.append("\\noindent\\emph{" + inline(b[1:-1].replace("\n", " ")) + "}")
        else:
            out.append(inline(b.replace("\n", " ")))
    return meta, "\n\n".join(out)


PREAMBLE = r"""\documentclass[11pt,a4paper]{article}
%% Generated from research/paper/manuscript/%s by research/paper/analysis/md2tex.py (no pandoc); not compiled in the authoring environment.
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{textcomp}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs,longtable,array,pdflscape,tabularx}
\usepackage[margin=2.3cm]{geometry}
\usepackage[numbers,sort&compress]{natbib}
\usepackage{xcolor}
\usepackage{hyperref}
\hypersetup{colorlinks=true,linkcolor=blue!50!black,citecolor=blue!50!black,urlcolor=blue!50!black}
\setlength{\tabcolsep}{3pt}
\setlength{\emergencystretch}{3em}
\title{%s}
\author{%s}
\date{%s}
\begin{document}
\maketitle
"""


REVIEW = "\\usepackage[displaymath,mathlines]{lineno}\n\\renewcommand\\linenumberfont{\\normalfont\\tiny\\sffamily\\color{gray}}\n"


def write(md, tex, figprefix="figures/", si=False, review=False):
    meta, body = convert(md, figprefix, si)
    title = inline(meta.get("title", ""))
    date = meta.get("date", "") + (", review copy with line numbers" if review else "")
    author = " \\and ".join(esc_text(a) for a in meta["authors"])
    if meta["affiliation"]: author += "\\\\[3pt]\\normalsize " + esc_text(meta["affiliation"])
    if meta["correspondence"]: author += "\\\\\\normalsize Correspondence: " + esc_text(meta["correspondence"])
    head = PREAMBLE % (os.path.basename(md), title, author, esc_text(date))
    if review:
        head = head.replace("\\usepackage{hyperref}\n", REVIEW + "\\usepackage{hyperref}\n").replace("\\begin{document}\n", "\\begin{document}\n\\linenumbers\n")
    if si:                                          # SI numbering: Section S1, Fig. S1, Table S1, as cited in the text
        head += "\\renewcommand{\\thesection}{S\\arabic{section}}\\renewcommand{\\thefigure}{S\\arabic{figure}}\\renewcommand{\\thetable}{S\\arabic{table}}\n"
    if meta.get("abstract"):
        head += "\\begin{abstract}\n" + inline(meta["abstract"]) + "\n\\end{abstract}\n"
    tail = "\n\n\\bibliographystyle{unsrtnat}\n\\bibliography{references}\n\\end{document}\n"
    open(tex, "w").write(head + "\n" + body + tail)
    print("wrote", tex)


if __name__ == "__main__":
    os.makedirs(os.path.join(AX, "figures", "si"), exist_ok=True)
    for old in glob.glob(os.path.join(AX, "figures", "*.pdf")) + glob.glob(os.path.join(AX, "figures", "si", "*.pdf")):
        os.remove(old)
    for f in glob.glob(os.path.join(FIG, "*.pdf")) + glob.glob(os.path.join(FIG, "*.png")):
        shutil.copy(f, os.path.join(AX, "figures", os.path.basename(f)))
    for f in glob.glob(os.path.join(FIG, "si", "*.pdf")):
        shutil.copy(f, os.path.join(AX, "figures", "si", os.path.basename(f)))
    shutil.copy(os.path.join(P, "literature", "references.bib"), os.path.join(AX, "references.bib"))
    write(os.path.join(MS, "manuscript.md"), os.path.join(AX, "main.tex"))
    write(os.path.join(MS, "manuscript.md"), os.path.join(AX, "main_review.tex"), review=True)
    write(os.path.join(MS, "supporting_information.md"), os.path.join(AX, "si.tex"), si=True)
    write(os.path.join(MS, "supporting_information.md"), os.path.join(AX, "si_review.tex"), si=True, review=True)
