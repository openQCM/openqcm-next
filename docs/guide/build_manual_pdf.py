"""
Build the PDF of the user manual from its only source, docs/guide/user-manual.md.

The markdown becomes one HTML page, which Google Chrome prints without a window. The first print gives the page of every
chapter, the second one has the page numbers in the contents. Python standard library only; Chrome 131 or later.

    python docs/guide/build_manual_pdf.py [output.pdf]

Only the markdown that the manual uses is understood: headings with an <a id> before them, paragraphs, lists, tables, fenced
code, images, captions ("**Figure N.** ..."), warnings ("> ...") and inline bold, italic, code and links. Anything else is
an error of this script, not of the manual: look at the pages after a change.

Colours: the blue and the brown of the interface (software/openQCM/ui/theme.py), their light tints, and greys.
"""

import html
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "user-manual.md")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

# Width on paper, in CSS pixels (the text is 662 wide), where the figure at its full width would push a few lines to a new page.
PRINT_WIDTH = {"signal_path.png": 610, "peak_data_view.png": 590, "impedance_fit.png": 570, "datalog_view.png": 580,
               "measurement_setup.png": 560, "tec_current.png": 400, "pid_control.png": 260}
# Figures on a white ground, without a frame
UNFRAMED = ("signal_path.png", "workflow.png", "firmware_workflow.png", "openqcm_icon.png", "menus.png", "measurement_setup.png",
            "serial_connection.png", "temperature_card.png", "status_bar.png")

CSS = """
@page { size: 8.5in 11in; margin: 0.9in 0.8in 0.8in 0.8in;
  @top-left { content: "openQCM NEXT  /  Software user manual"; font: 8pt Arial; color: #666; border-bottom: 0.8pt solid #008EC0;
              vertical-align: bottom; padding-bottom: 5pt; margin-bottom: 14pt; }
  @top-right { content: "Version VERSION"; font: 8pt Arial; color: #666; border-bottom: 0.8pt solid #008EC0; text-align: right;
               vertical-align: bottom; padding-bottom: 5pt; margin-bottom: 14pt; }
  @bottom-left { content: "EDITION"; font: 8pt Arial; color: #666; vertical-align: top; padding-top: 12pt; }
  @bottom-right { content: counter(page); font: bold 9pt Arial; color: #008EC0; vertical-align: top; padding-top: 12pt; } }
@page :first { @top-left { content: none; border: none } @top-right { content: none; border: none }
  @bottom-left { content: none } @bottom-right { content: none } }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 10.5pt/1.4 Arial, sans-serif; color: #222; }
a { color: #008EC0; text-decoration: none; }
h1, h2, h3 { font-family: Arial, sans-serif; break-after: avoid; }
h2 { break-before: page; font-size: 21pt; line-height: 1.2; color: #008EC0; margin: 0 0 13pt; padding-bottom: 7pt;
     border-bottom: 2pt solid #DD8E6B; }
h3 { font-size: 12.5pt; color: #222; margin: 15pt 0 5pt; }
p { margin: 0 0 7pt; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 8pt; padding-left: 17pt; } li { margin-bottom: 3.5pt; } li::marker { color: #008EC0; font-weight: bold; }
code { font: 9pt "Courier New", monospace; background: #EBF6FA; padding: 0 2pt; border-radius: 2pt; overflow-wrap: anywhere; }
pre { background: #EBF6FA; border-left: 3pt solid #008EC0; padding: 7pt 10pt; margin: 4pt 0 9pt; break-inside: avoid; white-space: pre-wrap; }
pre code { background: none; padding: 0; }
table { width: 100%; border-collapse: collapse; font-size: 9pt; line-height: 1.33; margin: 4pt 0 10pt; break-inside: avoid; }
th { background: #008EC0; color: #fff; text-align: left; } th, td { border: 0.5pt solid #D9D9D9; padding: 4pt 6pt; vertical-align: top; }
tr { break-inside: avoid; } tbody tr:nth-child(even) { background: #EBF6FA; } td code { font-size: 8.3pt; background: none; padding: 0; }
.warning { background: #FCF3EF; border-left: 3pt solid #DD8E6B; padding: 7pt 10pt; margin: 8pt 0 10pt; break-inside: avoid; }
figure { margin: 7pt 0 11pt; break-inside: avoid; } figure img { display: block; max-width: 100%; max-height: 6.4in; margin: 0 auto; }
figure img.plain { border: 0.5pt solid #D9D9D9; }
figcaption { font-size: 8.7pt; line-height: 1.35; color: #555; margin-top: 5pt; } figcaption b { color: #008EC0; }
.source { font-size: 8pt; color: #888; margin-top: 11pt; } .source i { font-style: normal; } .source a { color: #888; }
#cover { height: 9.1in; display: flex; flex-direction: column; } #cover img { width: 1.25in; margin: 0.55in 0 0.45in; }
#cover h1 { font-size: 40pt; line-height: 1.1; color: #008EC0; margin: 0 0 6pt; }
#cover p { margin: 0 0 15pt; } #cover .c1 { font-size: 19pt; color: #222; padding-bottom: 16pt; border-bottom: 2.5pt solid #DD8E6B; margin-bottom: 20pt; }
#cover .c2 { font-size: 13.5pt; } #cover .c3 { font-size: 12pt; font-weight: bold; color: #008EC0; letter-spacing: 1pt; }
#cover .c4 { font-weight: bold; } #cover .c6 { margin-top: auto; } #cover .c6, #cover .c7 { color: #555; font-size: 9.5pt; }
#cover .c8 { font-weight: bold; margin: 0; }
.toc { list-style: none; padding: 0; margin-top: 6pt; } .toc li { display: flex; align-items: baseline; margin-bottom: 6.3pt; }
.toc a { color: #222; } .toc .dots { flex: 1; border-bottom: 1pt dotted #aaa; margin: 0 6pt; } .toc .page { color: #008EC0; font-weight: bold; }
"""


def inline(text):
    """Bold, italic, code, links and references [R1, R3] of one piece of text."""
    codes = []

    def keep(match):
        codes.append("<code>%s</code>" % html.escape(match.group(1), quote=False))
        return "\0%d\0" % (len(codes) - 1)

    def references(match):
        linked = re.sub(r"R(\d+)", r'<a href="#r\1">R\1</a>', match.group(1))
        return "[%s]" % linked

    text = html.escape(re.sub(r"`([^`]+)`", keep, text), quote=False)
    text = re.sub(r"^\*\*\[R(\d+)\]\*\*", r'<b id="r\1">[\1]</b>'.replace(r"[\1]", r"[R\1&#8203;]"), text)
    text = re.sub(r"\[([^\[\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\[(R\d+(?:[,–] ?R\d+)*)\]", references, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    text = re.sub(r"\b([Cc]hapters?|Figure) (\d)", "\\1\u00a0\\2", text)
    return re.sub(r"\0(\d+)\0", lambda m: codes[int(m.group(1))], text)


def image(line):
    """The <img> of a markdown or HTML image, with an absolute address."""
    match = re.match(r"!\[(.*?)\]\((.*?)\)$", line)
    if match:
        alt, path, width = match.group(1), match.group(2), None
    else:
        alt, path = re.search(r'alt="(.*?)"', line).group(1), re.search(r'src="(.*?)"', line).group(1)
        width = int(re.search(r'width="(\d+)"', line).group(1))
    full, name = os.path.join(HERE, path), os.path.basename(path)
    if not os.path.exists(full):
        raise SystemExit("missing image: " + path)
    width = PRINT_WIDTH.get(name, width)
    return '<img src="file://%s" alt="%s"%s%s>' % (urllib.parse.quote(full), html.escape(alt),
                                                   "" if name in UNFRAMED else ' class="plain"',
                                                   ' style="width:%dpx"' % width if width else "")


def cover(text):
    parts = [p.strip() for p in text.strip().split("\n\n")]
    out = ['<section id="cover">', image(parts[0]), "<h1>%s</h1>" % inline(parts[1].lstrip("# "))]
    out += ['<p class="c%d">%s</p>' % (k, "<br>".join(inline(line.strip()) for line in part.split("\n")))
            for k, part in enumerate(parts[2:], 1)]
    return "\n".join(out + ["</section>"])


def body(text, pages):
    """The HTML of everything after the cover. `pages` gives the page of an anchor, for the contents."""
    lines, out, k, anchor, contents = text.split("\n"), [], 0, "", False
    while k < len(lines):
        line = lines[k]
        if not line.strip():
            k += 1
        elif line.startswith("<a id="):
            anchor = re.search(r'id="(.*?)"', line).group(1)
            k += 1
        elif line.startswith("#"):
            level, title = re.match(r"(#+) (.*)", line).groups()
            out.append("<h%d%s>%s</h%d>" % (len(level), ' id="%s"' % anchor if anchor else "", inline(title), len(level)))
            contents, anchor = title == "Contents", ""
            k += 1
        elif line.startswith("```"):
            end = lines.index("```", k + 1)
            out.append("<pre><code>%s</code></pre>" % html.escape("\n".join(lines[k + 1:end]), quote=False))
            k = end + 1
        elif line.startswith("!") or line.startswith("<img"):
            caption = ""
            if k + 2 < len(lines) and lines[k + 2].startswith("**Figure"):
                caption = "<figcaption>%s</figcaption>" % inline(lines[k + 2])
            out.append("<figure>%s%s</figure>" % (image(line), caption))
            k += 3 if caption else 1
        elif line.startswith("|"):
            rows = []
            while k < len(lines) and lines[k].startswith("|"):
                rows.append([inline(cell.strip()) for cell in lines[k].strip().strip("|").split("|")])
                k += 1
            out.append("<table><thead><tr>%s</tr></thead><tbody>" % "".join("<th>%s</th>" % c for c in rows[0]))
            out += ["<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in row) for row in rows[2:]]
            out.append("</tbody></table>")
        elif re.match(r"(- |\d+\. )", line):
            tag, items = "ul" if line.startswith("-") else "ol", []
            while k < len(lines) and re.match(r"(- |\d+\. )", lines[k]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[k]))
                k += 1
            if contents:
                out.append('<ul class="toc">')
                for item in items:
                    target = re.search(r"\(#(.*?)\)", item).group(1)
                    out.append('<li>%s<span class="dots"></span><span class="page">%s</span></li>' % (inline(item), pages.get(target, "00")))
                out.append("</ul>")
            else:
                out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(item) for item in items), tag))
        elif line.startswith("> "):
            out.append('<div class="warning">%s</div>' % inline(line[2:]))
            k += 1
        else:
            out.append("<p%s>%s</p>" % (' class="source"' if line.startswith("*Source") else "", inline(line)))
            k += 1
    return "\n".join(out)


def print_pdf(page, path, folder):
    source = os.path.join(folder, "manual.html")
    with open(source, "w", encoding="utf-8") as f:
        f.write(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + os.path.join(folder, "profile"),
                    "--no-pdf-header-footer", "--generate-pdf-document-outline", "--print-to-pdf=" + path, "file://" + source],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)


def page_of_anchors(path):
    """{anchor: page number} from the named destinations that Chrome writes in the file."""
    with open(path, "rb") as f:
        data = f.read()
    objects = {int(n): content for n, content in re.findall(rb"\n(\d+) 0 obj\n(.*?)\nendobj", data, re.S)}
    root = next(c for c in objects.values() if b"/Type /Catalog" in c)

    def leaves(number):
        kids = re.search(rb"/Kids \[(.*?)\]", objects[number], re.S)
        if not kids:
            return [number]
        return [leaf for kid in re.findall(rb"(\d+) 0 R", kids.group(1)) for leaf in leaves(int(kid))]

    order = {n: k for k, n in enumerate(leaves(int(re.search(rb"/Pages (\d+) 0 R", root).group(1))), 1)}
    found = re.findall(rb"/([\w.-]+) \[(\d+) 0 R\s*/XYZ", b"\n".join(objects.values()))
    return {name.decode(): order[int(page)] for name, page in found}, len(order)


def main():
    with open(SOURCE, encoding="utf-8") as f:
        front, rest = f.read().split("## Contents", 1)
    version = re.search(r"VERSION (\S+)", front).group(1)
    edition, date = re.search(r"(Edition \S+)\s*\n(.+)", front).groups()
    out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "openQCM_NEXT_Software_User_Manual_v%s.pdf" % version)
    css = CSS.replace("VERSION", version).replace("EDITION", "%s  •  %s" % (edition, date.strip()))
    page = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>openQCM NEXT Software User Manual %s</title>'
            "<style>%s</style></head><body>%s%s</body></html>")
    with tempfile.TemporaryDirectory() as folder:
        pages = {}
        for _ in range(2):
            before = pages
            print_pdf(page % (version, css, cover(front), body("## Contents" + rest, pages)), out, folder)
            pages, count = page_of_anchors(out)
    wanted = re.findall(r"^- \[.*?\]\(#(.*?)\)", rest, re.M)
    if any(name not in pages or before.get(name) != pages[name] for name in wanted):
        raise SystemExit("the page numbers of the contents are not right")
    print("wrote %s, %d pages, %.1f MB" % (out, count, os.path.getsize(out) / 1e6))


if __name__ == "__main__":
    main()
