#!/usr/bin/env python3
"""Checks on the built site/. Standard library only. Run after build.py.

    html     each page parses cleanly: doctype, lang, one title, a description, a viewport, one h1,
             no skipped heading level, unique ids, balanced tags, alt on images, type on buttons;
             every image sized (width and height, so nothing shifts) with an explicit loading; every page but
             404.html has a canonical address and is listed in sitemap.xml, and robots.txt exists
    links    every link and file reference inside the site resolves, #fragments included; a bare "#"
             is allowed only on a link marked data-todo (Résumé and Email, until Deepak gives them);
             a link leaves the site only to his own contact links in src/data/profile.json (the mailto:
             LinkedIn, GitHub and Medium), his Medium pieces, and the GoatCounter script; a link starting "/" or with the site's own address resolves from site/
    words    every word a visitor can read (text, alt, aria-label, title, description) is on
             checks/allowed-words.txt. An allow-list, not a block-list: a new word fails until a person adds it.
    never    no page says he is job hunting: the phrases in NEVER stay off every page
    colours  one colour plus neutrals: the twelve map tokens in src/assets/site.css are the only colours, with
             white, black and see-through versions of these; any other colour in the stylesheet, a page or a
             picture goes red, and so does a new token (a new colour needs his yes)
    contrast the map's pairs meet their floors in light, dark and the Band hero (FLOORS below);
             the tint is for picture fills and soft rings only: no rule sets a text colour on it

    python3 checks/check_site.py [--site DIR] [--css FILE] [--show-words]
Hits name the page and the kind. Unknown words are counted, not printed, unless --show-words is given
(on the Mac only: CI logs never show them).
"""
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# Elements whose end tag HTML lets you leave out; this site always writes them, so they are checked like the rest.
READ_ATTRS = ("alt", "aria-label", "title")
_PROFILE = json.loads((ROOT / "src" / "data" / "profile.json").read_text())
_CONTACT, SITE_URL = _PROFILE["person"], _PROFILE["site"]["url"]
# His own links, from the one data file: his email and LinkedIn, and any writing he links to.
# Phrases a profile never uses. Never add target roles here: this repo is public.
NEVER = ("looking", "open to", "next role", "seeking", "available for")
TOKENS = ("royal", "button", "band", "glow", "ink", "text", "muted", "page", "surface", "tint", "mid", "rail", "line")
# The one exception to one colour plus neutrals: brand logos on skill chips, each in its own colour (his yes, Dec 4).
LOGO_HEX = {c.upper() for k, v in json.loads((ROOT / "src" / "data" / "logos.json").read_text()).items()
            if not k.startswith("_") for c, _ in (v.get("paths") or [[v["hex"], ""]])}
LOGO = re.compile(r'<svg class="logo((?: tile-[ld])*)"[^>]*>((?:<path fill="#[0-9A-Fa-f]{6}"[^>]*/>)+)</svg>')
COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)")
COUNTER = "https://gc.zgo.at/count.js"   # GoatCounter's script, the one outside file a page loads (his yes, Dec 4)
OUTSIDE_OK = {"mailto:" + _CONTACT["email"], _CONTACT["linkedin"], _CONTACT["github"], _CONTACT["medium"], COUNTER} | {w[2] for w in _PROFILE["writing"] if len(w) > 2 and w[2]}
# His public college and personal repos, linked from a skill's note (never work code, his word Dec 4).
_NOTES = json.loads((ROOT / "src" / "data" / "skill-notes.json").read_text())["notes"]
OUTSIDE_OK |= {_CONTACT["github"].rstrip("/") + "/" + n["repo"] for n in _NOTES.values() if n.get("repo")}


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
        if tag == "meta" and a.get("property"):
            self.meta[a["property"]] = a.get("content", "")
            if a["property"] == "og:image:alt":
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
        if tag not in VOID and tag not in ("path", "circle", "rect", "line", "ellipse"):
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


def hex6(c):
    c = c.lstrip("#").upper()
    return "#" + ("".join(ch * 2 for ch in c) if len(c) == 3 else c[:6])


def rgb(c):
    c = hex6(c)
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def ratio(a, b):
    def lum(c):
        v = [x / 255 for x in rgb(c)]
        v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def scopes(css):
    """The token values per scope: light :root, dark :root, and the Band hero (which overrides some)."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    def props(block):
        return {k: v.strip() for k, v in re.findall(r"--([\w-]+)\s*:\s*([^;}]+)", block)}
    light = props(re.search(r"^:root\s*\{([^}]*)\}", css, re.M).group(1))
    dm = re.search(r"prefers-color-scheme:\s*dark\)\s*\{\s*:root\s*\{([^}]*)\}", css)
    dark = dict(light, **props(dm.group(1))) if dm else dict(light)
    hm = re.search(r"^\.hero\s*\{([^}]*)\}", css, re.M)
    return light, dark, (props(hm.group(1)) if hm else {})


# Floors: (fore, ground, floor). Text 10:1; Ink, Muted and Royal 7:1; white on Band, Glow and Button 7:1; Rail on Page 3:1.
FLOORS = [(f, g, 10 if f == "text" else 7) for f in ("ink", "text", "muted", "royal") for g in ("page", "surface")] \
    + [("#FFFFFF", "band", 7), ("#FFFFFF", "glow", 7), ("#FFFFFF", "button", 7), ("rail", "page", 3)]


def colour_problems(css_path, site):
    problems = []
    css = css_path.read_text()
    light, dark, hero = scopes(css)
    for k in sorted({k for s in (light, dark) for k, v in s.items() if v.startswith("#") and k not in TOKENS}):
        problems.append("site.css: colours: --%s is a new colour token; a new colour needs his yes" % k)
    allowed = {hex6(v) for s in (light, dark) for k, v in s.items() if k in TOKENS and v.startswith("#")}
    allowed |= {"#FFFFFF", "#000000"}
    allowed_rgb = {rgb(c) for c in allowed}
    files = [(css_path.name, css)] + [(str(f.relative_to(site)), f.read_text())
                                     for f in sorted(site.rglob("*")) if f.suffix in (".html", ".svg")]
    for name, text in files:
        bad = set()
        for tiles, body in LOGO.findall(text):
            cs = re.findall(r'fill="(#[0-9A-Fa-f]{6})"', body)
            bad |= {c for c in cs if c.upper() not in LOGO_HEX}
            for mode, scope in (("l", light), ("d", dark)):
                ground = scope["ink"] if " tile-" + mode in tiles else scope["page"]
                best = max(cs, key=lambda c: ratio(c, ground))   # one colour that stands out is enough
                if ratio(best, ground) < 3:
                    problems.append("%s: contrast: logo %s in %s mode is %.1f:1, under 3:1" % (name, best, mode, ratio(best, ground)))
        text = LOGO.sub("", text)
        for c in COLOUR.findall(text):
            if c.startswith("#"):
                if hex6(c) not in allowed:
                    bad.add(c)
            else:
                nums = re.findall(r"[\d.]+", c)
                if len(nums) < 3 or tuple(int(float(n)) for n in nums[:3]) not in allowed_rgb:
                    bad.add(c)
        if bad:
            problems.append("%s: colours: %s not on the colour map" % (name, ", ".join(sorted(bad))))
    for mode, scope in (("light", light), ("dark", dark)):
        for f, g, floor in FLOORS:
            fc, gc = scope.get(f, f), scope.get(g, g)
            if fc.startswith("#") and gc.startswith("#") and ratio(fc, gc) < floor:
                problems.append("site.css: contrast: %s on %s in %s is %.1f:1, under %d:1" % (f, g, mode, ratio(fc, gc), floor))
    # The hero fades from Glow (top left) to Band; its text must clear the floor on both ends.
    for g in ("band", "glow"):
        for f in ("ink", "text", "muted", "royal"):
            fc = hero.get(f)
            if fc and fc.startswith("rgba"):   # see-through white or black, flattened onto the ground
                *c, a = [float(n) for n in re.findall(r"[\d.]+", fc)[:4]]
                b = rgb(hex6(light[g]))
                fc = "#" + "".join("%02X" % round(a * x + (1 - a) * y) for x, y in zip(c, b))
            if fc and fc.startswith("#") and ratio(fc, light[g]) < (10 if f == "text" else 7):
                problems.append("site.css: contrast: %s on %s in the hero is %.1f:1, under %d:1"
                                % (f, g.capitalize(), ratio(fc, light[g]), 10 if f == "text" else 7))
    return problems


PIC_CLASSES = {"pic", "pt", "pa", "pm", "pr", "ps", "pl"}
PIC_LIMIT = 12 * 1024


def picture_problems(site):
    """Project pictures: drawn from the colour map by class only, light, and described where they are not hidden."""
    problems = []
    for f in sorted(site.rglob("*.html")):
        for svg in re.findall(r'<svg class="pic".*?</svg>', f.read_text(), re.S):
            name = "%s: pictures" % f.relative_to(site)
            if len(svg.encode()) >= PIC_LIMIT:
                problems.append("%s: a picture is %.1f KB, over 12 KB" % (name, len(svg.encode()) / 1024))
            bad = {c for cls in re.findall(r'class="([^"]*)"', svg) for c in cls.split()} - PIC_CLASSES
            bad |= {v for v in re.findall(r'(?:fill|stroke)="([^"]*)"', svg) if v != "none"}
            if re.search(r"style=|<style", svg):
                bad.add("style")
            if bad:
                problems.append("%s: %s is not a map colour class" % (name, ", ".join(sorted(bad))))
            if 'aria-hidden="true"' not in svg and not re.search(r'role="img"[^>]*aria-label="[^"]{12,}"', svg):
                problems.append("%s: a picture has no description" % name)
    return problems


PATH_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "Z": 0}


def path_problems(site):
    """Every drawn shape is whole: each path command has the right count of numbers.
    A logo cut short once drew wrong and put an error in the console (Dec 4)."""
    out = []
    for f in sorted(site.rglob("*.html")):
        for d in re.findall(r'<path[^>]*\sd="([^"]*)"', f.read_text()):
            for cmd, args in re.findall(r"([MLHVCSQTAZmlhvcsqtaz])([^MLHVCSQTAZmlhvcsqtaz]*)", d):
                if cmd in "Aa":   # arc flags may run together ("00"), so arcs are not counted
                    continue
                need, got = PATH_ARGS[cmd.upper()], len(re.findall(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE]-?\d+)?", args))
                if (need == 0 and got) or (need and (got == 0 or got % need)):
                    out.append("%s: pictures: a shape is broken near '%s%s'" % (f.relative_to(site), cmd, args.strip()[:24]))
                    break
    return sorted(set(out))


SHARE = "assets/share.png"   # the link-preview card, drawn by scripts/share-card.sh


def share_problems(meta, site):
    """Every page with an address shows the same 1200x630 card when its link is shared."""
    out = []
    f = site / SHARE
    want = SITE_URL + SHARE + "?v=" + (hashlib.sha256(f.read_bytes()).hexdigest()[:8] if f.exists() else "")
    if meta.get("og:image") != want:   # a new card needs a new address, or LinkedIn shows the old one
        out.append("og:image is not %s" % want)
    if (meta.get("og:image:width"), meta.get("og:image:height")) != ("1200", "630"):
        out.append("og:image size is not 1200x630")
    if not meta.get("og:image:alt"):
        out.append("og:image has no alt")
    if meta.get("twitter:card") != "summary_large_image":
        out.append("twitter:card is not summary_large_image")
    head = f.read_bytes()[:24] if f.exists() else b""
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        out.append("%s is missing or not a PNG" % SHARE)
    elif (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")) != (1200, 630):
        out.append("%s is not 1200x630" % SHARE)
    return out


def check(site, show_words=False, css_path=ROOT / "src" / "assets" / "site.css"):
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
            here += [name + ": share: " + x for x in share_problems(pg.meta, site)]
            # Every project descends from its result, as a figure that opens on it (README, "diagram").
            if name.startswith("work/") and not re.search(r'<figure class="dia alt">.*?class="alt-end"', p.read_text(), re.S):
                here.append(name + ": diagram: a project page with no descent from its result")
            if name.startswith("work/") and '<p class="basis">' not in p.read_text():
                here.append(name + ": basis: a project page with no grey line saying how its figure was counted")
        said = " ".join(re.findall(r"[a-z]+", " ".join(pg.words).lower().replace("’", "'")))
        for phrase in NEVER:
            if re.search(r"\b%s\b" % phrase, said):
                here.append(name + ": never: a phrase a profile never uses")
                break
        unknown = sorted(words_of(pg.words) - allowed)
        if unknown:
            here.append(name + ": words: %d not on checks/allowed-words.txt" % len(unknown)
                        + (" (" + ", ".join(unknown) + ")" if show_words else ""))
        problems += here
    if not (site / "robots.txt").exists():
        problems.append("robots.txt: missing")
    problems += colour_problems(css_path, site)
    problems += picture_problems(site)
    problems += path_problems(site)
    # overflow:hidden makes a box its own scroller, which freezes every scroll animation inside it.
    # Use overflow:clip; the one-pixel screen-reader text is the only allowed hidden.
    css = css_path.read_text()
    for m in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
        body = m.group(2)
        if re.search(r"background(-color)?:\s*var\(--tint\)", body) and re.search(r"(^|;|\s)color:", body):
            problems.append("site.css: contrast: %s puts text on the tint; the tint holds no text" % m.group(1).strip().split("\n")[-1])
    for m in re.finditer(r"([^{}]+)\{[^}]*overflow:hidden", css):
        if "clip:rect" not in css[m.end():m.end() + 120]:
            problems.append("site.css: motion: overflow:hidden on %s freezes scroll motion; use overflow:clip" % m.group(1).strip())
    # The first screen stays calm (his ask, Dec 4): nothing loops on its own. A loop starts paused and runs only when asked.
    for m in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
        for decl in re.findall(r"animation(?:-iteration-count)?:([^;]*)", m.group(2)):
            if "infinite" in decl and "paused" not in decl:
                problems.append("site.css: motion: %s loops on its own; start it paused and run it on hover" % m.group(1).strip().split("\n")[-1])
    return problems


if __name__ == "__main__":
    args = sys.argv[1:]
    site = Path(args[args.index("--site") + 1]) if "--site" in args else ROOT / "site"
    css = Path(args[args.index("--css") + 1]) if "--css" in args else ROOT / "src" / "assets" / "site.css"
    found = check(site, "--show-words" in args, css)
    if found:
        print("check_site: %d problem(s)" % len(found), file=sys.stderr)
        for f in found:
            print("  " + f, file=sys.stderr)
        sys.exit(1)
    print("site checks clean: html, links, words, never, colours, contrast, motion (%d pages)" % len(list(site.rglob("*.html"))))
