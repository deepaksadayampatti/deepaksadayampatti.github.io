#!/usr/bin/env python3
"""Build the site: src/ in, site/ out. Standard library only.

Each page in src/pages/ starts with one line of settings, <!-- {"title": ..., "description": ...} -->.
In a page or partial, {{> name}} pulls in src/partials/name.html (or a part drawn here from src/data/),
and {{name}} fills in a setting. Links are relative, so site/ works from any folder or address.
Each project in src/data/projects.json also gets its own page, work/<slug>/index.html.

    python3 build.py           build site/
    python3 build.py --serve   build, then serve site/ on http://localhost:8000
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "src", ROOT / "site"
E = html.escape

CONTACT = json.loads((SRC / "data" / "contact.json").read_text())
PROJECTS = json.loads((SRC / "data" / "projects.json").read_text())["projects"]
BY_SLUG = {p["slug"]: p for p in PROJECTS}


# ---- icons: one stroke weight, drawn on a 24 grid ----------------------------------------------------------------
def _p(d):
    return '<path d="%s"></path>' % d


ICONS = {
    "resume": _p("M14 2.5H6.5a2 2 0 0 0-2 2v15a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V8z") + _p("M14 2.5V8h5.5") + _p("M8.5 13h7") + _p("M8.5 17h7"),
    "email": '<rect x="2.5" y="4.5" width="19" height="15" rx="2.5"></rect>' + _p("m3 7 9 6.5L21 7"),
    "linkedin": '<rect x="2.5" y="2.5" width="19" height="19" rx="4"></rect>' + _p("M7.5 10.5v6") + _p("M7.5 7.2v.1") + _p("M11.5 16.5v-6") + _p("M11.5 13.2c0-1.6 1.1-2.7 2.6-2.7s2.4 1 2.4 2.7v3.3"),
    "pin": _p("M20 10c0 6.5-8 12-8 12s-8-5.5-8-12a8 8 0 0 1 16 0z") + '<circle cx="12" cy="10" r="2.8"></circle>',
    "chart": _p("M5 20v-6") + _p("M12 20V4") + _p("M19 20V10"),
    "db": '<ellipse cx="12" cy="5.5" rx="8" ry="3"></ellipse>' + _p("M20 12c0 1.66-3.6 3-8 3s-8-1.34-8-3") + _p("M4 5.5v13c0 1.66 3.6 3 8 3s8-1.34 8-3v-13"),
    "compass": '<circle cx="12" cy="12" r="9.5"></circle>' + _p("m16 8-2.1 5.9L8 16l2.1-5.9z"),
    "layers": _p("m12 2.5 9.5 4.75L12 12 2.5 7.25z") + _p("m2.5 12 9.5 4.75L21.5 12") + _p("m2.5 16.75 9.5 4.75 9.5-4.75"),
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3"></rect>' + _p("M18.5 11a6.5 6.5 0 0 1-13 0") + _p("M12 17.5V22") + _p("M8.5 22h7"),
    "cal": '<rect x="3" y="4.5" width="18" height="17" rx="2.5"></rect>' + _p("M16 2.5v4") + _p("M8 2.5v4") + _p("M3 10h18"),
    "truck": _p("M1.5 4.5h14v12h-14z") + _p("M15.5 9h4l3 3v4.5h-7z") + '<circle cx="6" cy="18.5" r="2.2"></circle><circle cx="18.5" cy="18.5" r="2.2"></circle>',
    "doc": _p("M14 2.5H6.5a2 2 0 0 0-2 2v15a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V8z") + _p("M14 2.5V8h5.5"),
}
CHEV = ('<svg class="chev" width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">'
        '<path d="M4 1.75 8.25 6 4 10.25"></path></svg>')


def icon(name, size=18):
    return ('<svg class="ico" width="%d" height="%d" viewBox="0 0 24 24" aria-hidden="true">%s</svg>'
            % (size, size, ICONS[name]))


# ---- drawn parts --------------------------------------------------------------------------------------------------
def pill(kind, label, href, style, todo=False):
    return '<a class="btn btn-%s" href="%s"%s>%s%s</a>' % (
        style, href, ' data-todo="resume"' if todo else "", icon(kind, 17), label)


def pills_part(hero=True, email=True):
    out = [pill("resume", "Resume", "#", "solid", todo=True)]
    if email:
        out.append(pill("email", "Email", "mailto:" + CONTACT["email"], "ghost"))
    out.append(pill("linkedin", "LinkedIn", CONTACT["linkedin"], "ghost"))
    return '<div class="btns">%s</div>' % "".join(out)


def card(p, root):
    return ('<a class="card" href="%swork/%s/">'
            '<span class="tile k-%s">%s</span>'
            '<span class="card-tag">%s</span>'
            '<span class="card-title">%s</span>'
            '<span class="card-line">%s</span>'
            '<span class="card-result">%s</span>'
            '<span class="go">Read the project %s</span></a>'
            % (root, p["slug"], p["kind"], icon(p["icon"], 24), p["tag"], p["title"], p["line"], p["result"], CHEV))


def cards_part(group, root):
    return '<div class="grid">%s</div>' % "".join(card(p, root) for p in PROJECTS if p["group"] == group)


def block(b):
    """One block of a project section. The flow breaks out of the reading column."""
    if "p" in b:
        return '<div class="col"><p class="para">%s</p></div>' % b["p"]
    if "ul" in b:
        return '<div class="col"><ul class="bul">%s</ul></div>' % "".join("<li>%s</li>" % x for x in b["ul"])
    if "flow" in b:
        steps = []
        for i, (t, s) in enumerate(b["flow"]):
            if i:
                steps.append('<span class="flow-arrow" aria-hidden="true">%s</span>' % CHEV)
            steps.append('<div class="flow-box"><b>%s</b><span>%s</span></div>' % (t, s))
        return ('<div class="wrap"><div class="flow" role="img" aria-label="%s">%s</div></div>'
                % (b["label"], "".join(steps)))
    if "split" in b:
        return '<div class="col"><div class="split">%s</div></div>' % "".join(
            '<div class="panel"><h3>%s</h3><ul class="bul">%s</ul></div>' % (h, "".join("<li>%s</li>" % x for x in items))
            for h, items in b["split"])
    if "stats" in b:
        return '<div class="col"><div class="stats">%s</div></div>' % "".join(
            '<div><b class="num">%s</b><span>%s</span></div>' % (big, small) for big, small in b["stats"])
    if "note" in b:
        return '<div class="col"><p class="note"><strong>%s</strong> %s</p></div>' % tuple(b["note"])
    sys.exit("build: unknown block %s" % list(b))


def project_page(p):
    """A project page: the same template for all eight. Its first line is the page settings, like src/pages/."""
    meta = {"title": "%s · %s" % (re.sub(r"&\w+;", "'", p["title"]), CONTACT["name"]),
            "description": re.sub(r"<[^>]+>|&\w+;", "", p["lede"])}
    rows = "".join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in p["summary"])
    toc = "".join('<a class="lk" href="#%s">%s</a>' % (s["id"], s["nav"]) for s in p["sections"])
    secs = "".join('<div class="col"><h2 class="sec-h" id="%s">%s</h2></div>%s'
                   % (s["id"], s["title"], "".join(block(b) for b in s["blocks"])) for s in p["sections"])
    more = "".join(card(BY_SLUG[s], "{{root}}") for s in p["next"])
    body = (
        '{{> head}}\n{{> nav}}\n<main id="main">\n<article>\n'
        '<div class="hero hero-project"><div class="beam beam-project" aria-hidden="true"></div>'
        '<header class="col hero-in">'
        '<a class="back" href="{{root}}#work">%s All work</a>'
        '<span class="tile tile-lg k-%s">%s</span>'
        '<p class="kicker">%s</p><h1 class="p-title">%s</h1><p class="lede">%s</p>'
        '<dl class="lit summary" aria-label="Summary">%s</dl></header></div>\n'
        '<nav class="col toc" aria-label="On this page">%s</nav>\n%s\n</article>\n'
        '<section class="wrap more" aria-label="More work"><p class="eyebrow">More work</p>'
        '<h2 class="h2">Next project.</h2><div class="grid">%s</div>'
        '<a class="lk lk-all" href="{{root}}#work">All eight projects %s</a></section>\n</main>\n{{> footer}}\n'
        % (CHEV, p["kind"], icon(p["icon"], 28), p["kicker"], p["title"], p["lede"], rows, toc, secs, more, CHEV))
    return "<!-- %s -->\n%s" % (json.dumps(meta), body)


# ---- the build ----------------------------------------------------------------------------------------------------
def minify_css(text):
    """Drop comments and spare spaces. The source in src/assets stays readable."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r" ?([{};,>]) ?", r"\1", text)
    text = re.sub(r"([^\d]): ", r"\1:", text)
    text = re.sub(r"([:\s(,-])0\.(\d)", r"\1.\2", text)
    text = re.sub(r"#([0-9a-f])\1([0-9a-f])\2([0-9a-f])\3\b", r"#\1\2\3", text)
    # Short names for the custom properties: they are read only inside this stylesheet.
    names = sorted(set(re.findall(r"--([a-z][\w-]*)", text)), key=lambda n: -text.count("--" + n))
    short = {}
    for i, n in enumerate(names):
        short[n] = "".join("abcdefghijklmnopqrstuvwxyz"[k] for k in ([i] if i < 26 else [i // 26 - 1, i % 26]))
    text = re.sub(r"--([a-z][\w-]*)", lambda m: "--" + short[m.group(1)], text)
    return text.replace(";}", "}").strip() + "\n"


def minify_html(text):
    """Drop the line breaks and indents between tags; nothing inside a tag or its text changes."""
    return re.sub(r">\s*\n\s*<", "><", text)


def render(text, settings, depth=0):
    assert depth < 5, "partials nest too deep"
    drawn = {"work-cards": lambda: cards_part("work", settings["root"]),
             "side-cards": lambda: cards_part("side", settings["root"]),
             "doc-icon": lambda: icon("doc", 17), "pills": lambda: pills_part(),"pills-contact": lambda: pills_part(email=False)}

    def include(m):
        name = m.group(1)
        if name in drawn:
            return drawn[name]()
        return render((SRC / "partials" / (name + ".html")).read_text(), settings, depth + 1)

    text = re.sub(r"\{\{> *([\w-]+) *\}\}", include, text)

    def fill(m):
        key = m.group(1)
        if key not in settings:
            sys.exit("build: %s has no setting {{%s}}" % (settings["_page"], key))
        return settings[key]

    return re.sub(r"\{\{ *([\w-]+) *\}\}", fill, text)


def sources():
    """Every page to build: (path under site/, text). The hand-written pages, then one per project."""
    for page in sorted((SRC / "pages").rglob("*.html")):
        yield page.relative_to(SRC / "pages"), page.read_text()
    for p in PROJECTS:
        yield Path("work") / p["slug"] / "index.html", project_page(p)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    for css in (OUT / "assets").glob("*.css"):
        css.write_text(minify_css(css.read_text()))
    for rel, text in sources():
        first, _, body = text.partition("\n")
        meta = json.loads(re.fullmatch(r"<!--\s*(\{.*\})\s*-->", first.strip()).group(1))
        root = "../" * (len(rel.parts) - 1)
        settings = {
            "_page": str(rel), "root": root, "home": root or "./",
            "title": E(meta["title"]), "description": E(meta["description"]),
            "body_class": meta.get("body", ""),
            "name": CONTACT["name"], "email": CONTACT["email"], "chev": CHEV,
            "icon_email": icon("email", 17),
        }
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(minify_html(render(body, settings)))
        print("built", dest.relative_to(ROOT))


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("serving site/ on http://localhost:8000")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
