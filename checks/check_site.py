#!/usr/bin/env python3
"""Checks on the built site/. Standard library only. Run after build.py.

    html     each page parses cleanly: doctype, lang, one title, a description, a viewport, one h1,
             no skipped heading level, unique ids, balanced tags, alt on images, type on buttons;
             every image sized (width and height, so nothing shifts) with an explicit loading; every page but
             404.html has a canonical address and is listed in sitemap.xml, and robots.txt exists
    links    every link and file reference inside the site resolves, #fragments included; a bare "#"
             is allowed only on a link marked data-todo (Résumé and Email, until Deepak gives them);
             a link leaves the site only to his own contact links in src/data/profile.json (the mailto:
             and LinkedIn); a link starting "/" or with the site's own address resolves from site/
    words    every word a visitor can read (text, alt, aria-label, title, description) is on
             checks/allowed-words.txt. An allow-list, not a block-list: a new word fails until a person adds it.
    budgets  every page's HTML plus the stylesheet stays under 50 KB

    python3 checks/check_site.py [--site DIR] [--show-words]
Hits name the page and the kind. Unknown words are counted, not printed, unless --show-words is given
(on the Mac only: CI logs never show them).
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# Elements whose end tag HTML lets you leave out; this site always writes them, so they are checked like the rest.
BUDGET = 50 * 1024
READ_ATTRS = ("alt", "aria-label", "title")
_PROFILE = json.loads((ROOT / "src" / "data" / "profile.json").read_text())
_CONTACT, SITE_URL = _PROFILE["person"], _PROFILE["site"]["url"]
# His own links, from the one data file: his email and LinkedIn, and any writing he links to.
OUTSIDE_OK = {"mailto:" + _CONTACT["email"], _CONTACT["linkedin"]} | {w[2] for w in _PROFILE["writing"] if len(w) > 2 and w[2]}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.problems, self.ids, self.links, self.words = [], [], {}, [], []
        self.headings, self.counts, self.doctype, self.lang = [], {}, False, None
        self.meta, self.skip = {}, 0

    def handle_decl(self, decl):
        self.doctype = self.doctype or decl.lower() == "doctype html"

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.counts[tag] = self.counts.get(tag, 0) + 1
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            if a["id"] in self.ids:
                self.problems.append("html: id used twice: %s" % a["id"])
            self.ids[a["id"]] = tag
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "img" and "alt" not in a:
            self.problems.append("html: an image has no alt")
        if tag == "img" and not (a.get("width") and a.get("height") and a.get("loading") in ("lazy", "eager")):
            self.problems.append("html: an image needs width, height and loading")
        if tag == "link" and a.get("rel") == "canonical":
            self.meta["_canonical"] = a.get("href", "")
        if tag == "button" and a.get("type") not in ("button", "submit", "reset"):
            self.problems.append("html: a button has no type")
        if tag == "meta" and a.get("name"):
            self.meta[a["name"]] = a.get("content", "")
            if a["name"] == "description":
                self.words.append(a.get("content", ""))
        for k in ("href", "src"):
            if k in a and tag != "meta":
                self.links.append((tag, a[k], "data-todo" in a))
        for k in READ_ATTRS:
            if a.get(k):
                self.words.append(a[k])
        if tag in ("script", "style"):
            self.skip += 1
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        if tag not in VOID and tag not in ("path", "circle", "rect", "line"):
            self.problems.append("html: <%s/> is not a void element" % tag)
        was = self.stack[:]
        self.handle_starttag(tag, attrs)
        self.stack = was

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag in ("script", "style"):
            self.skip -= 1
        if not self.stack or self.stack[-1] != tag:
            self.problems.append("html: </%s> does not close <%s>" % (tag, self.stack[-1] if self.stack else "nothing"))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
            return
        self.stack.pop()

    def handle_data(self, data):
        if not self.skip and self.stack and self.stack[-1] != "title":
            self.words.append(data)
        if self.stack and self.stack[-1] == "title":
            self.meta["_title"] = self.meta.get("_title", "") + data
            self.words.append(data)


def words_of(texts):
    out = set()
    for t in texts:
        for w in re.findall(r"[A-Za-zÀ-ÿ]+(?:['’][A-Za-z]+)?", t):
            out.add(w.lower().replace("’", "'"))
    return out


def check(site, show_words=False):
    problems = []
    pages = sorted(site.rglob("*.html"))
    if not pages:
        return ["site: no pages built; run python3 build.py"]
    allowed = set()
    for line in (ROOT / "checks" / "allowed-words.txt").read_text().splitlines():
        line = line.split("#", 1)[0].strip().lower()
        if line:
            allowed.update(line.split())
    allowed |= words_of([_CONTACT["name"], _CONTACT["email"]])   # his own name and email, from the one place they live
    sm = site / "sitemap.xml"
    sitemap = set(re.findall(r"<loc>([^<]+)</loc>", sm.read_text())) if sm.exists() else set()
    parsed = {}
    for p in pages:
        pg = Page()
        pg.feed(p.read_text())
        pg.close()
        parsed[p] = pg
    for p, pg in parsed.items():
        name = str(p.relative_to(site))
        here = [name + ": " + x for x in pg.problems]
        if pg.stack:
            here.append(name + ": html: left open: " + " ".join(pg.stack))
        if not pg.doctype:
            here.append(name + ": html: no <!doctype html>")
        if pg.lang != "en":
            here.append(name + ": html: <html> has no lang")
        if pg.counts.get("title") != 1 or not pg.meta.get("_title", "").strip():
            here.append(name + ": html: needs exactly one non-empty <title>")
        if not pg.meta.get("description"):
            here.append(name + ": html: no meta description")
        if "width=device-width" not in pg.meta.get("viewport", ""):
            here.append(name + ": html: no viewport")
        if pg.counts.get("h1") != 1:
            here.append(name + ": html: needs exactly one h1")
        for a, b in zip(pg.headings, pg.headings[1:]):
            if b > a + 1:
                here.append(name + ": html: heading jumps from h%d to h%d" % (a, b))
                break
        for tag, url, todo in pg.links:
            u = urlparse(url)
            if url in OUTSIDE_OK:
                continue
            if url.startswith(SITE_URL):
                url = "/" + url[len(SITE_URL):]
                u = urlparse(url)
            if u.scheme or u.netloc:
                here.append(name + ": links: leaves the site (%s); no outside links until launch" % (u.netloc or u.scheme))
                continue
            if url == "#":
                if not todo:
                    here.append(name + ": links: a bare # link not marked data-todo")
                continue
            base = site if u.path.startswith("/") else p.parent
            target = (base / u.path.lstrip("/")).resolve() if u.path else p
            if target.is_dir():
                target = target / "index.html"
            if not target.exists() or site.resolve() not in target.parents and target != site.resolve():
                here.append(name + ": links: %s does not resolve" % url)
                continue
            if u.fragment and target.suffix == ".html":
                tp = parsed.get(Path(target)) or parsed.get(site / target.relative_to(site.resolve()))
                if tp is None or u.fragment not in tp.ids:
                    here.append(name + ": links: #%s is not on %s" % (u.fragment, target.name))
        if name != "404.html":
            if not pg.meta.get("_canonical", "").startswith(SITE_URL):
                here.append(name + ": html: no canonical address on " + SITE_URL)
            elif pg.meta["_canonical"] not in sitemap:
                here.append(name + ": html: not listed in sitemap.xml")
        unknown = sorted(words_of(pg.words) - allowed)
        if unknown:
            here.append(name + ": words: %d not on checks/allowed-words.txt" % len(unknown)
                        + (" (" + ", ".join(unknown) + ")" if show_words else ""))
        problems += here
    css = sum(f.stat().st_size for f in (site / "assets").glob("*.css"))
    heaviest = 0
    for p in pages:
        size = p.stat().st_size + css
        heaviest = max(heaviest, size)
        if size >= BUDGET:
            problems.append("%s: budgets: HTML and CSS are %.1f KB, over %d KB" % (p.relative_to(site), size / 1024, BUDGET // 1024))
    print("budgets: heaviest page with the stylesheet %.1f KB of %d KB" % (heaviest / 1024, BUDGET // 1024))
    if not (site / "robots.txt").exists():
        problems.append("robots.txt: missing")
    return problems


if __name__ == "__main__":
    args = sys.argv[1:]
    site = Path(args[args.index("--site") + 1]) if "--site" in args else ROOT / "site"
    found = check(site, "--show-words" in args)
    if found:
        print("check_site: %d problem(s)" % len(found), file=sys.stderr)
        for f in found:
            print("  " + f, file=sys.stderr)
        sys.exit(1)
    print("site checks clean: html, links, words, budgets (%d pages)" % len(list(site.rglob("*.html"))))
