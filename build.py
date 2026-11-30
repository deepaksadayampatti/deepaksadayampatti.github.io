#!/usr/bin/env python3
"""Build the site: src/ in, site/ out. Standard library only.

Each page in src/pages/ starts with one line of settings, <!-- {"title": ..., "description": ...} -->.
In a page or partial, {{> name}} pulls in src/partials/name.html (or a part drawn here from src/data/),
and {{name}} fills in a setting. Links are relative, so site/ works from any folder or address.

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


def replay_part():
    """The swimlane replay: a plain list of steps that works without JS, plus the lanes JS shows."""
    data = json.loads((SRC / "data" / "replay.json").read_text())
    steps, lanes, start = data["steps"], data["lanes"], data["start"]
    out = ['<div class="replay" data-replay data-start="%d">' % start,
           '<div class="lanes"><div class="lanes-in"><div aria-hidden="true">']
    for n, lane in enumerate(lanes):
        cells = "".join('<div class="cell" data-k="%d">%s</div>' % (k, "<i></i>" if s["lane"] == n else "")
                        for k, s in enumerate(steps))
        out.append('<div class="lane"><span>%s</span>%s</div>' % (E(lane), cells))
    out.append('</div>')
    out.append('<div class="step-names"><span></span>%s</div></div></div>' % "".join(
        '<button type="button" data-go="%d">%s</button>' % (k, E(s["name"])) for k, s in enumerate(steps)))
    out.append('<ol class="steps">')
    for k, s in enumerate(steps):
        out.append(
            '<li data-k="%d"><div class="step-words"><small>%s · %s</small><h4>%s</h4><p>%s</p></div>'
            '<div class="step-record"><div><small>From the record</small><code>%s</code></div>'
            '<dl class="facts"><div><dt>Time</dt><dd>%s</dd></div><div><dt>Model</dt><dd>%s</dd></div>'
            '<div><dt>Cost</dt><dd>%s</dd></div></dl></div></li>'
            % (k, "Step %d" % (k + 1), E(lanes[s["lane"]]), E(s["title"]), E(s["line"]), E(s["log"]),
               E(s["time"]), E(s["model"]), E(s["cost"])))
    out.append('</ol></div>')
    return "\n".join(out)


def eval_dots_part():
    ev = json.loads((SRC / "data" / "replay.json").read_text())["evals"]
    fails = set(ev["failed_placeholder"])
    return "".join('<i class="fail"></i>' if d in fails else "<i></i>" for d in range(ev["total"]))


def minify_css(text):
    """Drop comments and spare spaces. The source in src/assets stays readable."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r" ?([{};,>]) ?", r"\1", text)
    text = re.sub(r"([^\d]): ", r"\1:", text)
    return text.replace(";}", "}").strip() + "\n"


DRAWN = {"replay": replay_part, "evaldots": eval_dots_part}


def render(text, settings, depth=0):
    assert depth < 5, "partials nest too deep"

    def include(m):
        name = m.group(1)
        if name in DRAWN:
            return DRAWN[name]()
        return render((SRC / "partials" / (name + ".html")).read_text(), settings, depth + 1)

    text = re.sub(r"\{\{> *([\w-]+) *\}\}", include, text)

    def fill(m):
        key = m.group(1)
        if key not in settings:
            sys.exit("build: %s has no setting {{%s}}" % (settings["_page"], key))
        return settings[key]

    return re.sub(r"\{\{ *([\w-]+) *\}\}", fill, text)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    for css in (OUT / "assets").glob("*.css"):
        css.write_text(minify_css(css.read_text()))
    for page in sorted((SRC / "pages").rglob("*.html")):
        rel = page.relative_to(SRC / "pages")
        first, _, body = page.read_text().partition("\n")
        meta = json.loads(re.fullmatch(r"<!--\s*(\{.*\})\s*-->", first.strip()).group(1))
        depth = len(rel.parts) - 1
        root = "../" * depth
        settings = {
            "_page": str(rel), "root": root, "home": root or "./",
            "title": E(meta["title"]), "description": E(meta["description"]),
            "current_work": ' aria-current="page"' if meta.get("nav") == "work" else "",
            "scripts": '<script src="%sassets/replay.js" defer></script>\n' % root if meta.get("replay") else "",
        }
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(body, settings))
        print("built", dest.relative_to(ROOT))


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("serving site/ on http://localhost:8000")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
