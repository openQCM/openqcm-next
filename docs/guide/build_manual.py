"""
Print the software manual: manual.html -> openQCM_NEXT_Software_Manual_v<version>.pdf, with the version of the cover.

    python docs/guide/build_manual.py

The script numbers chapters (h2), sections (h3), figures, tables and equations, and resolves the references:

    <h2 id="x">, <h2 id="x" class="app">    chapter 1, 2, ... or appendix A, B, ...
    <h3 id="x">                             section 1.1
    <figcaption>, <caption>, <div class="eq">  Figure 1, Table 1, (1); the id is on the figure, table or div
    {{x}}                                   the number of x, as a link: "Section 1.1", "Figure 1", "Table 1", "Equation (1)"
    {{contents}}                            the table of contents, with the pages

Google Chrome 131 or later prints the page without a window, twice: the first print gives the page of every section, the second one
has the page numbers. Python standard library only. The pictures come from the three scripts of figures/. Look at the pages after a change.
"""

import os
import re
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def number(source):
    """(HTML with the numbers written in, {id: label}, [(level, id, number, title)])."""
    labels, contents, count = {}, [], {"chapter": 0, "app": 0, "section": 0, "figure": 0, "table": 0, "eq": 0}
    current = [""]

    def heading(match):
        level, attributes, title = match.groups()
        name = re.search(r'id="([\w-]+)"', attributes).group(1)
        if level == "2":
            app = 'class="app"' in attributes
            count["app" if app else "chapter"] += 1
            count["section"] = 0
            current[0] = chr(64 + count["app"]) if app else str(count["chapter"])
            text = current[0]
            labels[name] = ("Appendix " if app else "Chapter ") + text
        else:
            count["section"] += 1
            text = "%s.%d" % (current[0], count["section"])
            labels[name] = "Section " + text
        contents.append((level, name, text, title))
        return '<h%s%s><span class="n">%s</span>%s</h%s>' % (level, attributes, text, title, level)

    def item(match):
        """A figure, a table or an equation, in the order of the page."""
        tag, attributes = match.group(1), match.group(2)
        kind = "eq" if tag == "div" else tag
        name = re.search(r'id="([\w-]+)"', attributes)
        if not name:
            return match.group(0)
        count[kind] += 1
        labels[name.group(1)] = {"figure": "Figure %d", "table": "Table %d", "eq": "Equation (%d)"}[kind] % count[kind]
        return match.group(0)

    source = re.sub(r"<h([23])( [^>]*)>(.*?)</h\1>", heading, source, flags=re.S)
    source = re.sub(r'<(figure|table|div)((?: [^>]*)?)>', item, source)
    for kind, caption in (("figure", "figcaption"), ("table", "caption")):
        step = iter(range(1, count[kind] + 1))
        source = re.sub("<%s>" % caption, lambda m: "<%s><b>%s %d.</b> " % (caption, kind.capitalize(), next(step)), source)
    step = iter(range(1, count["eq"] + 1))
    source = re.sub(r'(<div class="eq"[^>]*>)', lambda m: '%s<span class="k">(%d)</span>' % (m.group(1), next(step)), source)
    return source, labels, contents


def print_pdf(page, path, folder):
    """Print the HTML text `page` to the PDF file `path`, with Chrome."""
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
    with open(os.path.join(HERE, "manual.html"), encoding="utf-8") as f:
        source, labels, contents = number(f.read())
    out = os.path.join(HERE, "openQCM_NEXT_Software_Manual_v%s.pdf" % re.search(r"Software version</td><td>([^,<]+)", source).group(1))
    wanted = set(re.findall(r"\{\{([\w-]+)\}\}", source)) - {"contents"}
    if wanted - set(labels):
        raise SystemExit("references without a target: %s" % sorted(wanted - set(labels)))
    source = source.replace("<head>", '<head><base href="file://%s/">' % HERE, 1)
    source = re.sub(r"\{\{(?!contents)([\w-]+)\}\}", lambda m: '<a href="#%s">%s</a>' % (m.group(1), labels[m.group(1)]), source)
    pages = {}
    with tempfile.TemporaryDirectory() as folder:
        for _ in range(2):
            rows = "".join('<tr class="l%s"><td>%s</td><td><a href="#%s">%s</a></td><td>%s</td></tr>'
                           % (level, n, name, title, pages.get(name, 0)) for level, name, n, title in contents)
            before = pages
            print_pdf(source.replace("{{contents}}", '<table class="toc">%s</table>' % rows), out, folder)
            pages, count = page_of_anchors(out)
    if any(name not in pages or before.get(name) != pages[name] for _, name, _, _ in contents):
        raise SystemExit("the page numbers of the contents are not right")
    kinds = [sum(label.startswith(k) for label in labels.values()) for k in ("Figure", "Table", "Equation")]
    print("wrote %s: %d pages, %.1f MB, %d figures, %d tables, %d equations; never cited: %s" % (
        out, count, os.path.getsize(out) / 1e6, *kinds,
        sorted(k for k, v in labels.items() if k not in wanted and v.split()[0] in ("Figure", "Table", "Equation")) or "none"))


if __name__ == "__main__":
    main()
