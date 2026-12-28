"""
Build the software manual from its only source, manual.html: openQCM_NEXT_Software_Manual_v<version>.pdf, with the version of the
cover, and manual.md, the same text for GitHub.

    python docs/guide/build_manual.py

The script numbers chapters (h2), sections (h3), figures, tables and equations, and resolves the references:

    <h2 id="x">, <h2 id="x" class="app">    chapter 1, 2, ... or appendix A, B, ...
    <h3 id="x">                             section 1.1
    <figcaption>, <caption>, <div class="eq">  Figure 1, Table 1, (1); the id is on the figure, table or div
    {{x}}                                   the number of x, as a link: "Section 1.1", "Figure 1", "Table 1", "Equation (1)"
    {{contents}}                            the table of contents, with the pages
    <math alttext="...">                    the equation in LaTeX, for the markdown: change it with the MathML

Google Chrome 131 or later prints the page without a window, twice: the first print gives the page of every section, the second one
has the page numbers. Python standard library only. The pictures come from the three scripts of figures/. Look at the pages after a change.
"""

import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ElementTree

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


def inline(node):
    """The markdown of the text and of the inline elements inside `node`."""
    def escape(text):
        return re.sub(r"\s+", " ", text or "").replace("&", "&amp;").replace("<", "&lt;").replace("*", r"\*")

    out = escape(node.text)
    for child in node:
        text = inline(child)
        if child.tag == "code":
            text = "`%s`" % "".join(child.itertext())
        elif child.tag in ("b", "i"):
            mark = "**" if child.tag == "b" else "*"
            text = mark + text + mark
            if re.match(r"\w", child.tail or ""):    # without a space the closing mark is not read
                text += " "
        elif child.tag == "a":
            text = "[%s](%s)" % (text, child.get("href"))
        elif child.tag in ("sub", "sup"):
            text = "<%s>%s</%s>" % (child.tag, text, child.tag)
        elif child.tag == "br":
            text = "<br>"
        elif child.tag != "span":
            raise SystemExit("no markdown for <%s>" % child.tag)
        out += text + escape(child.tail)
    return out


def blocks(node, contents):
    """The markdown blocks of the elements inside `node`, in order."""
    out = []
    for child in node:
        tag, kind, anchor = child.tag, child.get("class"), child.get("id")
        if anchor:
            out.append('<a id="%s"></a>' % anchor)
        if tag in ("h1", "h2", "h3"):
            title = inline(child).strip().replace("<br>", " – ")
            name = child.find("span")
            if name is not None:
                title = "%s %s" % (name.text, title[len(name.text):])
            out.append("%s %s" % ("#" * int(tag[1]), title))
        elif kind == "front":
            out.append("## " + inline(child))
        elif kind == "note":
            out.append("> " + inline(child).strip())
        elif kind == "eq":
            out.append("```math\n%s \\qquad %s\n```" % (child.find("math").get("alttext"), child.find("span").text))
        elif tag == "p":
            out.append(inline(child).strip())
        elif tag in ("ul", "ol"):
            out.append("\n".join("%s %s" % ("-" if tag == "ul" else "%d." % k, inline(item).strip()) for k, item in enumerate(child, 1)))
        elif tag == "pre":
            text = "".join(child.itertext())
            out.append("```%s\n%s\n```" % ("python" if text.startswith("import") else "bash", text))
        elif tag == "table":
            rows = [[inline(cell).strip().replace("|", r"\|") for cell in row] for row in child.iter("tr")]
            if child.find("caption") is not None:
                out.append(inline(child.find("caption")))
            if child.find("thead") is None:
                rows.insert(0, [""] * len(rows[0]))
            rows.insert(1, ["---"] * len(rows[0]))
            out.append("\n".join("| %s |" % " | ".join(row) for row in rows))
        elif tag == "img":
            width = re.search(r"width:(\d+)mm", child.get("style") or "width:164mm")
            out.append('<img src="%s" alt="%s" width="%d">' % (child.get("src"), child.get("alt"), 5.4 * int(width.group(1))))
        elif tag == "figcaption":
            out.append(inline(child))
        elif tag == "contents":
            out.append("\n".join("%s- [%s %s](#%s)" % ("" if level == "2" else "  ", n, title, name) for level, name, n, title in contents))
        elif tag in ("section", "figure", "div"):
            out += blocks(child, contents)
        else:
            raise SystemExit("no markdown for <%s>" % tag)
    return out


def markdown(source, contents, pdf):
    """The manual as one markdown page: anchors and equations as GitHub shows them."""
    page = source[source.index("<body>"):source.index("</body>")] + "</body>"
    page = re.sub(r"<(br|img)([^>]*)>", r"<\1\2/>", page.replace("{{contents}}", "<contents/>"))
    text = "\n\n".join(blocks(ElementTree.fromstring(page), contents))
    text = text.replace("Text in a frame:", "Text in a quotation block:")
    return "<!-- Made by build_manual.py from manual.html: do not edit. -->\n\n%s\n" % text.replace(
        "## Contents", "This manual is also available as a [PDF](%s).\n\n## Contents" % pdf, 1)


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
    source = re.sub(r"\{\{(?!contents)([\w-]+)\}\}", lambda m: '<a href="#%s">%s</a>' % (m.group(1), labels[m.group(1)]), source)
    with open(os.path.join(HERE, "manual.md"), "w", encoding="utf-8") as f:
        f.write(markdown(source, contents, os.path.basename(out)))
    source = source.replace("<head>", '<head><base href="file://%s/">' % HERE, 1)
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
