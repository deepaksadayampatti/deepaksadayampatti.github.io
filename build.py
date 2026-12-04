#!/usr/bin/env python3
"""Build the site: src/ in, site/ out. Standard library only.

Each page in src/pages/ starts with one line of settings, <!-- {"title": ..., "description": ...} -->.
In a page or partial, {{> name}} pulls in src/partials/name.html (or a part drawn here from src/data/),
and {{name}} fills in a setting. Links are relative, so site/ works from any folder or address.
Everything the site says lives in src/data/profile.json: the person, roles, lists and projects. Each project
there gets its own page, work/<slug>/index.html, from one template here. The build also writes sitemap.xml and
robots.txt, and prints each page's weight (its HTML plus the stylesheet).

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

PROFILE = json.loads((SRC / "data" / "profile.json").read_text())
SITE, CONTACT, PROJECTS = PROFILE["site"], PROFILE["person"], PROFILE["projects"]
BY_SLUG = {p["slug"]: p for p in PROJECTS}
assert len(BY_SLUG) == len(PROJECTS), "two projects share a slug"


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
    "doc": _p("M14 2.5H6.5a2 2 0 0 0-2 2v15a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V8z") + _p("M14 2.5V8h5.5"),
}
CHEV = ('<svg class="chev" width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">'
        '<path d="M4 1.75 8.25 6 4 10.25"></path></svg>')


def icon(name, size=18):
    return ('<svg class="ico" width="%d" height="%d" viewBox="0 0 24 24" aria-hidden="true">%s</svg>'
            % (size, size, ICONS[name]))


# ---- drawn parts --------------------------------------------------------------------------------------------------
def pill(kind, label, href, style):
    return '<a class="btn btn-%s" href="%s">%s%s</a>' % (style, href, icon(kind, 17), label)


RESUME = CONTACT.get("resume") and (SRC / "assets" / CONTACT["resume"]).exists() and CONTACT["resume"]


def resume_attrs(root):
    """The resume link: a download of the PDF in src/assets/ named in profile.json."""
    return 'href="%sassets/%s" download="%s Resume.pdf" type="application/pdf"' % (root, RESUME, CONTACT["name"])


def resume_nav(root):
    """The bar's Resume link, only once the file exists: a live site shows no button that goes nowhere."""
    return '<a class="nl" %s>Resume</a>' % resume_attrs(root) if RESUME else ""


PLACES = (("experience", "Experience"), ("work", "Work"), ("skills", "Skills"), ("writing", "Writing"))


def places_part(root, page, cls):
    """The bar's places, in his order. On a project page, Work is the current place."""
    here = "work" if page.startswith("work/") else ""
    return "".join('<a class="%s" href="%s#%s"%s>%s</a>' % (cls, root, k, ' aria-current="page"' if k == here else "", v)
                   for k, v in PLACES)


def pills_part(root, email=True):
    out = ['<a class="btn btn-solid" %s>%sResume</a>' % (resume_attrs(root), icon("resume", 17))] if RESUME else []
    if email:
        out.append(pill("email", "Email", "mailto:" + CONTACT["email"], "ghost"))
    out.append(pill("linkedin", "LinkedIn", CONTACT["linkedin"], "ghost"))
    return '<div class="btns">%s</div>' % "".join(out)


PICS = SRC / "assets" / "pics"


def pic(p, hidden=False):
    """A project's picture, inline so its colour classes follow the colour map and dark mode. In a card the title
    already names the project, so there the picture is hidden from screen readers."""
    svg = (PICS / ("%s.svg" % p["slug"])).read_text().strip().replace(' xmlns="http://www.w3.org/2000/svg"', "")
    if hidden:
        svg = svg.replace('role="img"', 'aria-hidden="true"', 1)
        svg = svg[:svg.index(' aria-label="')] + svg[svg.index('"', svg.index(' aria-label="') + 13) + 1:]
    return svg


def card(p, root, h):
    """A project card. The whole card is one link; its title is a heading at level h, so the page outline
    lists every project."""
    return ('<a class="card" href="%swork/%s/">'
            '<span class="card-pic">%s</span>'
            '<span class="card-tag">%s</span>'
            '<h%d class="card-title">%s</h%d>'
            '<span class="card-line">%s</span>'
            '<span class="card-result">%s</span>'
            '<span class="go">Read the project %s</span></a>'
            % (root, p["slug"], pic(p, hidden=True), p["tag"], h, p["title"], h, p["line"], p["result"], CHEV))


def cards_part(group, root):
    return '<div class="grid">%s</div>' % "".join(card(p, root, 4) for p in PROJECTS if p["group"] == group)


def roles_part(root):
    out = []
    for r in PROFILE["roles"]:
        links = "".join('<a class="lk" href="%swork/%s/">%s %s</a>' % (root, BY_SLUG[s]["slug"], label, CHEV)
                        for s, label in r["projects"])
        out.append(
            '<div class="role%s"><div class="when"><b class="num">%s</b><span>%s</span></div><div class="what">'
            '<h3>%s</h3><p class="emp">%s</p><p class="role-line">%s</p><ul class="bul sub">%s</ul>%s</div></div>'
            % (" now" if not out else "", r["dates"], r["place"], r["title"], r["employer"], r["line"], "".join("<li>%s</li>" % b for b in r["bullets"]),
               '<div class="role-links">%s</div>' % links if links else ""))
    return '<div class="cell roles timeline">%s</div>' % "".join(out)


def rows_part(key, tile=False):
    """A Settings-style list. A row with a url (the third item) is a link with a chevron; the others are text."""
    t = '<span class="row-tile">%s</span>' % icon("doc", 17) if tile else ""
    rows = []
    for a, b, *url in PROFILE[key]:
        inner = '%s<span class="row-main"><b>%s</b><span>%s</span></span>' % (t, a, b)
        if url and url[0]:
            inner = '<a class="row-link" href="%s">%s%s</a>' % (E(url[0]), inner, CHEV)
        rows.append('<li class="row%s">%s</li>' % (" row-go" if url and url[0] else "", inner))
    return '<ul class="cell rows%s">%s</ul>' % (" rows-icon" if tile else "", "".join(rows))


def skills_part():
    """Each group of skills is a small card: its name, then its items as chips.
    The first six show; the rest fold under "More skills", so the section reads as a summary, not a wall."""
    cards = ['<div class="skill-card"><h3>%s</h3><ul class="chips">%s</ul></div>' % (k, "".join("<li>%s</li>" % i for i in v))
             for k, v in PROFILE["skills"]]
    return ('<div class="skill-grid">%s</div>' % "".join(cards[:6])
            + ('<details class="more-skills"><summary>More skills</summary><div class="skill-grid">%s</div></details>'
               % "".join(cards[6:]) if cards[6:] else ""))


def block(b, stack=None):
    """One block of a project section. Every block keeps to the reading column's margin."""
    if "p" in b:
        return '<div class="col"><p class="para">%s</p></div>' % b["p"]
    if "ul" in b:
        return '<div class="col"><ul class="bul">%s</ul></div>' % "".join("<li>%s</li>" % x for x in b["ul"])
    if "diagram" in b:
        return diagram(b["diagram"], stack)
    if "split" in b:
        return '<div class="col"><div class="split">%s</div></div>' % "".join(
            '<div class="panel"><h3>%s</h3><ul class="bul">%s</ul></div>' % (h, "".join("<li>%s</li>" % x for x in items))
            for h, items in b["split"])
    if "stats" in b:
        return '<div class="col"><div class="stats">%s</div></div>' % "".join(
            '<p><b class="num">%s</b> <span>%s</span></p>' % (big, small) for big, small in b["stats"])
    if "note" in b:
        return '<div class="col"><p class="note"><strong>%s</strong> %s</p></div>' % tuple(b["note"])
    sys.exit("build: unknown block %s" % list(b))


def diagram(d, stack=None):
    """A project seen from four heights, top down: the result, what we built in one line, the inside of each
    step, and the stack underneath. A rail on the left drops through them. Real text in a list, so it reads
    aloud in order; the inside row turns to a column on a phone."""
    steps = []
    for n, s in enumerate(d["steps"], 1):
        items = ('<ol class="dia-group">%s</ol>' % "".join("<li>%s</li>" % i for i in s["items"])) if s.get("items") else ""
        steps.append('<li class="dia-step"><span class="dia-n" aria-hidden="true">%d</span><b>%s</b><span>%s</span>%s</li>'
                     % (n, s["name"], s["line"], items))
    chain = "".join("<li>%s</li>" % s["name"] for s in d["steps"])
    under = "".join(x for x in (
        '<p class="alt-stack">%s</p>' % stack if stack else "",
        '<p class="dia-base">%s</p>' % d["base"]["text"] if d.get("base") else ""))
    levels = [
        ("The result", '<p class="alt-end"><b class="num">%s</b><span>%s</span></p>' % tuple(d["end"])),
        ("What we built", '<ol class="alt-chain">%s</ol>' % chain),
        ("Inside", '<ol class="dia-row">%s</ol>' % "".join(steps)),
    ] + ([("Underneath", under)] if under else [])
    return '<div class="wrap"><figure class="dia alt"><ol class="alt-levels" aria-label="%s">%s</ol></figure></div>' % (
        d["label"], "".join('<li class="alt-lv"><p class="alt-k">%s</p>%s</li>' % lv for lv in levels))


def plain(s):
    """Text for a title, a description or JSON-LD: tags dropped, entities read."""
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def project_page(p):
    """A project page: the same template for all of them. Its first line is the page settings, like src/pages/."""
    meta = {"title": "%s · %s" % (plain(p["title"]), CONTACT["name"]), "description": plain(p["lede"]), "type": "article"}
    rows = "".join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in p["summary"])
    # Impact first: the numbers lead the page, under the title; the story follows.
    impact = "".join('<p><b class="num">%s</b> <span>%s</span></p>' % (big, small)
                     for s in p["sections"] for b in s["blocks"] if "stats" in b for big, small in b["stats"])
    impact = '<div class="stats impact">%s</div>' % impact if impact else ""
    sections = [dict(s, blocks=[b for b in s["blocks"] if "stats" not in b]) for s in p["sections"]]
    sections = [s for s in sections if s["blocks"]]
    toc = "".join('<li><a class="lk" href="#%s">%s</a></li>' % (s["id"], s["nav"]) for s in sections)
    secs = "".join('<section aria-labelledby="%s"><div class="col"><h2 class="sec-h" id="%s">%s</h2></div>%s</section>'
                   % (s["id"], s["id"], s["title"], "".join(block(b, dict(p["summary"]).get("Stack")) for b in s["blocks"])) for s in sections)
    more = "".join(card(BY_SLUG[s], "{{root}}", 3) for s in p["next"])
    body = (
        '{{> head}}\n{{> nav}}\n<main id="main">\n<article>\n'
        '<div class="hero hero-project">'
        '<header class="col hero-in">'
        '<a class="back" href="{{root}}#work">%s All work</a>'
        '<div class="p-pic">%s</div>'
        '<p class="kicker">%s</p><h1 class="p-title">%s</h1>%s<p class="lede">%s</p>'
        '<dl class="lit summary" aria-label="Summary">%s</dl></header></div>\n'
        '<nav class="col toc" aria-label="On this page"><ul>%s</ul></nav>\n%s\n</article>\n'
        '<section class="wrap more" aria-labelledby="more-h">'
        '<h2 class="h2" id="more-h">Next project.</h2><div class="grid">%s</div>'
        '<a class="lk lk-all" href="{{root}}#work">All %s projects %s</a></section>\n</main>\n{{> footer}}\n'
        % (CHEV, pic(p), p["kicker"], p["title"], impact, p["lede"], rows, toc, secs, more,
           NUMBER.get(len(PROJECTS), str(len(PROJECTS))), CHEV))
    return "<!-- %s -->\n%s" % (json.dumps(meta), body)


NUMBER = {6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}


# ---- what search engines and link previews read -------------------------------------------------------------------
def head_meta(rel, meta):
    """Canonical address, robots, Open Graph and, on the home page, Person JSON-LD. Until launch every page
    says noindex, and robots.txt says the same."""
    if meta.get("absolute"):     # the 404 page: no canonical address of its own
        return '<meta name="robots" content="noindex">'
    path = "" if str(rel) == "index.html" else str(rel.parent) + "/"
    url = SITE["url"] + path
    out = ['<link rel="canonical" href="%s">' % url,
           '<meta name="robots" content="%s">' % ("index, follow" if SITE["launched"] else "noindex"),
           '<meta property="og:type" content="%s">' % ("profile" if not path else "article"),
           '<meta property="og:site_name" content="%s">' % E(CONTACT["name"]),
           '<meta property="og:title" content="%s">' % E(meta["title"]),
           '<meta property="og:description" content="%s">' % E(meta["description"]),
           '<meta property="og:url" content="%s">' % url,
           '<meta property="og:image" content="%sassets/share.png">' % SITE["url"],
           '<meta property="og:image:width" content="1200">',
           '<meta property="og:image:height" content="630">',
           '<meta property="og:image:alt" content="%s, %s">' % (E(CONTACT["name"]), E(CONTACT["job_title"])),
           '<meta name="twitter:card" content="summary_large_image">']
    if not path:
        person = {"@context": "https://schema.org", "@type": "Person", "name": CONTACT["name"], "url": SITE["url"],
                  "jobTitle": CONTACT["job_title"], "email": "mailto:" + CONTACT["email"],
                  "worksFor": {"@type": "Organization", "name": CONTACT["works_for"]},
                  "alumniOf": [{"@type": "CollegeOrUniversity", "name": n} for n in CONTACT["alumni_of"]],
                  "address": {"@type": "PostalAddress", "addressLocality": CONTACT["locality"], "addressRegion": CONTACT["region"]},
                  "sameAs": [CONTACT["linkedin"]]}
        out.append('<script type="application/ld+json">%s</script>' % json.dumps(person, separators=(",", ":")).replace("</", "<\\/"))
    return "\n".join(out)


def sitemap(rels):
    urls = "".join("<url><loc>%s%s</loc></url>" % (SITE["url"], "" if str(r) == "index.html" else str(r.parent) + "/")
                   for r in rels)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % urls)


def robots():
    if not SITE["launched"]:
        return "# Not launched yet: nothing here is for search engines.\nUser-agent: *\nDisallow: /\n"
    return "User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % SITE["url"]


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
    root = settings["root"]
    drawn = {"work-cards": lambda: cards_part("work", root), "side-cards": lambda: cards_part("side", root),
             "roles": lambda: roles_part(root), "education": lambda: rows_part("education"),
             "recognition": lambda: rows_part("recognition"), "writing": lambda: rows_part("writing", tile=True),
             "skills": skills_part, "pills": lambda: pills_part(root), "pills-contact": lambda: pills_part(root, email=False)}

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
    shutil.copytree(SRC / "assets", OUT / "assets", ignore=shutil.ignore_patterns("pics"))  # pictures go inline
    for css in (OUT / "assets").glob("*.css"):
        css.write_text(minify_css(css.read_text()))
    css_bytes = sum(f.stat().st_size for f in (OUT / "assets").glob("*.css"))
    listed = []
    for rel, text in sources():
        first, _, body = text.partition("\n")
        meta = json.loads(re.fullmatch(r"<!--\s*(\{.*\})\s*-->", first.strip()).group(1))
        # The 404 page is served at any missing address, so its links start from the site's root.
        root = "/" if meta.get("absolute") else "../" * (len(rel.parts) - 1)
        settings = {
            "_page": str(rel), "root": root, "home": root or "./",
            "title": E(meta["title"]), "description": E(meta["description"]),
            "head_meta": head_meta(rel, meta), "body_class": meta.get("body", ""),
            "name": CONTACT["name"], "email": CONTACT["email"], "chev": CHEV,
            "icon_email": icon("email", 17), "resume_nav": resume_nav(root),
            "places": places_part(root, str(rel), "nl"), "menu_places": places_part(root, str(rel), "sheet-link"), "count": NUMBER.get(len(PROJECTS), str(len(PROJECTS))).capitalize(),
        }
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(minify_html(render(body, settings)))
        if not meta.get("absolute"):
            listed.append(rel)
        print("built %-38s %5.1f KB with the stylesheet" % (dest.relative_to(OUT), (dest.stat().st_size + css_bytes) / 1024))
    (OUT / "sitemap.xml").write_text(sitemap(listed))
    (OUT / "robots.txt").write_text(robots())
    print("built sitemap.xml (%d pages) and robots.txt (%s)" % (len(listed), "launched" if SITE["launched"] else "not launched: disallow all"))


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("serving site/ on http://localhost:8000")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
