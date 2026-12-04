#!/usr/bin/env python3
"""Proves the checks can fail. Each test plants one bad thing in a throwaway copy and expects a red result.
Every planted value is made up and built from pieces at run time, so this file holds nothing a scan would catch.

    python3 checks/test_checks.py     (after python3 build.py)
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
results = []


def expect(name, ok):
    results.append(ok)
    print(("  ok   " if ok else "  FAIL ") + name)


def site_check(site, css=None):
    r = subprocess.run([sys.executable, str(ROOT / "checks" / "check_site.py"), "--site", str(site)]
                       + (["--css", str(css)] if css else []), capture_output=True, text=True)
    return r.returncode, r.stderr


def plant_in_site(tmp, text):
    site = tmp / "site"
    if site.exists():
        shutil.rmtree(site)
    shutil.copytree(ROOT / "site", site)
    page = site / "index.html"
    page.write_text(page.read_text().replace("</main>", text + "\n</main>", 1))
    return site_check(site)


def plant_in_css(tmp, old, new):
    css = tmp / "site.css"
    text = (ROOT / "src" / "assets" / "site.css").read_text()
    assert old in text, old
    css.write_text(text.replace(old, new, 1))
    return site_check(ROOT / "site", css)


def scan(repo, env_extra):
    env = dict(os.environ, **env_extra)
    r = subprocess.run(["bash", "scripts/check-private.sh", "--all"], cwd=repo, capture_output=True, text=True, env=env)
    return r.returncode, r.stderr


with tempfile.TemporaryDirectory() as t:
    tmp = Path(t)
    code, _ = site_check(ROOT / "site")
    expect("the built site passes", code == 0)

    word = "zor" + "blax"
    code, err = plant_in_site(tmp, "<p>%s</p>" % word)
    expect("a word not on the allow-list goes red", code == 1 and "words: 1 not on" in err and word not in err)
    code, err = plant_in_site(tmp, '<p><a href="#">Sample</a></p>')
    expect("a bare # link not marked data-todo goes red", code == 1 and "bare #" in err)
    code, err = plant_in_site(tmp, '<p><a href="https://example.%s/">Sample</a></p>' % "com")
    expect("a link that leaves the site goes red", code == 1 and "leaves the site" in err)
    code, err = plant_in_site(tmp, '<p><a href="#nowhere">Sample</a></p>')
    expect("a link to a missing #fragment goes red", code == 1 and "#nowhere" in err)
    code, err = plant_in_site(tmp, "<h5>Sample</h5>")
    expect("a skipped heading level goes red", code == 1 and "heading jumps" in err)
    code, err = plant_in_site(tmp, "<div><p>Sample</div>")
    expect("an unclosed tag goes red", code == 1 and "does not close" in err)
    code, err = plant_in_site(tmp, '<p><img src="assets/site.css" alt="Sample"></p>')
    expect("an image without width, height and loading goes red", code == 1 and "needs width, height and loading" in err)
    # One colour plus neutrals: red, green, gold and an off-map purple each go red, in a page or the stylesheet.
    for c in ("#" + "ff0000", "#" + "34c759", "#" + "d4a017", "#" + "5856d6"):
        code, err = plant_in_site(tmp, '<p style="color:%s">Sample</p>' % c)
        expect("an off-map colour %s in a page goes red" % c, code == 1 and "not on the colour map" in err)
    code, err = plant_in_site(tmp, '<p style="color:rgba(255,0,0,0.5)">Sample</p>')
    expect("a see-through off-map colour goes red", code == 1 and "not on the colour map" in err)
    pic = '<svg class="pic" viewBox="0 0 4 4" role="img" aria-label="A planted test picture"><rect class="pt" width="4" height="4"/>'
    code, err = plant_in_site(tmp, pic + '<rect fill="cur' + 'rentColor" width="1" height="1"/></svg>')
    expect("a picture colour outside the map classes goes red", code == 1 and "not a map colour class" in err)
    code, err = plant_in_site(tmp, pic.replace(' role="img" aria-label="A planted test picture"', "") + "</svg>")
    expect("a picture with no description goes red", code == 1 and "no description" in err)
    code, err = plant_in_site(tmp, pic + '<rect class="pa" width="1" height="1"/>' * 400 + "</svg>")
    expect("a picture over 12 KB goes red", code == 1 and "over 12 KB" in err)
    code, err = plant_in_site(tmp, '<svg aria-hidden="true" viewBox="0 0 4 4"><path d="M0 0C1 1 2 2 3"/></svg>')
    expect("a shape cut short goes red", code == 1 and "shape is broken" in err)
    # Brand logos: their own colours pass only inside a logo, only if listed, and only if they stand out 3:1.
    code, err = plant_in_site(tmp, '<p style="color:#' + '3776AB">Sample</p>')
    expect("a logo colour outside a logo goes red", code == 1 and "not on the colour map" in err)
    logo = '<svg class="logo%s" viewBox="0 0 24 24" aria-hidden="true"><path fill="%s" d="M0 0h24v24H0z"/></svg>'
    code, err = plant_in_site(tmp, logo % ("", "#" + "D4A017"))
    expect("a logo in an unlisted colour goes red", code == 1 and "not on the colour map" in err)
    code, err = plant_in_site(tmp, logo % ("", "#" + "150458"))
    expect("a faint logo with no tile goes red", code == 1 and "contrast: logo" in err)
    multi = '<svg class="logo" viewBox="0 0 64 64" aria-hidden="true"><path fill="#' + '8C4FFF" d="M0 0h64v64H0z"/><path fill="%s" d="M1 1h2v2H1z"/></svg>'
    code, err = plant_in_site(tmp, multi % "#FFFFFF")
    expect("a full-colour logo in its listed colours passes", "colour map" not in err and "contrast: logo" not in err)
    code, err = plant_in_site(tmp, multi % ("#" + "D4A017"))
    expect("a full-colour logo with one unlisted colour goes red", code == 1 and "not on the colour map" in err)
    code, err = plant_in_css(tmp, ".skip{", ".x{color:#" + "d4a017}\n.skip{")
    expect("an off-map colour in the stylesheet goes red", code == 1 and "not on the colour map" in err)
    code, err = plant_in_css(tmp, "--royal:#4F4285;", "--royal:#4F4285; --gold:#" + "d4a017;")
    expect("a new colour token goes red", code == 1 and "new colour token" in err)
    code, err = plant_in_css(tmp, "--muted:#4E535A;", "--muted:#" + "70757D;")   # about 5:1 on Page
    expect("Muted on Page at 5:1 goes red", code == 1 and "contrast: muted on page in light" in err)
    code, err = plant_in_css(tmp, "--muted:#A9AEB6;", "--muted:#" + "6E737B;")
    expect("Muted under its floor in dark goes red", code == 1 and "in dark" in err)
    code, err = plant_in_css(tmp, "--muted:rgba(255,255,255,0.8);", "--muted:rgba(255,255,255,0." + "4);")
    expect("Muted under its floor on the Band hero goes red", code == 1 and "on Band in the hero" in err)
    code, err = plant_in_css(tmp, "--glow:#40327D;", "--glow:#" + "8A7FC0;")   # a lit corner too pale for white text
    expect("a hero Glow too pale for its text goes red", code == 1 and "on Glow in the hero" in err)
    code, err = plant_in_css(tmp, ".skip{", ".x{background:var(--tint);color:var(--ink)}\n.skip{")
    expect("text on the tint goes red", code == 1 and "text on the tint" in err)
    code, err = plant_in_css(tmp, "list-style:none;overflow:clip}", "list-style:none;overflow:" + "hidden}")
    expect("overflow:hidden on a box goes red (it freezes scroll motion)", code == 1 and "motion:" in err)
    code, err = plant_in_css(tmp, ".skip{", ".x{animation:speak 1s ease-in-out infinite alternate}\n.skip{")
    expect("a loop that runs on its own goes red (the first screen stays calm)", code == 1 and "loops on its own" in err)
    # A profile, not a job search.
    code, err = plant_in_site(tmp, "<p>Sample is %s new work</p>" % ("open" + " to"))
    expect("a phrase a profile never uses goes red", code == 1 and "never:" in err)
    site = tmp / "site"
    (site / "sitemap.xml").write_text("<urlset></urlset>")
    code, err = site_check(site)
    expect("a page left out of sitemap.xml goes red", code == 1 and "not listed in sitemap.xml" in err)

    # The privacy scan, in a throwaway repo holding this repo's scan and allowlist.
    repo = tmp / "repo"
    (repo / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts" / "check-private.sh", repo / "scripts")
    shutil.copy(ROOT / "scripts" / "private-allowlist.txt", repo / "scripts")
    git = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, check=True)
    git("init", "-q", "-b", "main")
    (repo / "page.html").write_text("<p>Sample text</p>\n")
    git("add", "-A")
    shapes = {"LIFEOS_SHAPES_ONLY": "1"}
    code, _ = scan(repo, shapes)
    expect("the privacy scan passes a clean file", code == 0)
    (repo / "page.html").write_text("<p>%s-%s-%s</p>\n" % ("123", "45", "6789"))
    git("add", "-A")
    code, err = scan(repo, shapes)
    expect("the privacy scan goes red on an ID-shaped number", code == 1 and "ssn" in err)
    words = tmp / "words.txt"
    words.write_text("# made up\n%s\n" % word)
    (repo / "page.html").write_text("<p>Sample %s</p>\n" % word)
    git("add", "-A")
    code, err = scan(repo, {"LIFEOS_PRIVATE_PATTERNS": str(words)})
    expect("the privacy scan goes red on a word from the private list", code == 1 and "private list" in err and word not in err)
    # A name with Deepak's yes ("@name" in the allowlist) passes exactly as written; the bare word still goes red.
    name = "The" + word.capitalize() + "Company"
    with open(repo / "scripts" / "private-allowlist.txt", "a") as f:
        f.write("@name %s   # made up\n" % name)
    (repo / "page.html").write_text("<p>Sample %s</p>\n" % name)
    git("add", "-A")
    code, _ = scan(repo, {"LIFEOS_PRIVATE_PATTERNS": str(words)})
    expect("an exact @name passes the private list", code == 0)
    (repo / "page.html").write_text("<p>Sample %s and %s</p>\n" % (name, word))
    git("add", "-A")
    code, _ = scan(repo, {"LIFEOS_PRIVATE_PATTERNS": str(words)})
    expect("the bare word beside an @name still goes red", code == 1)

    code, err = plant_in_site(tmp, '<p><a href="mailto:someone@example.%s">Sample</a></p>' % "com")
    expect("a mailto to any other address goes red", code == 1 and "leaves the site" in err)
    code, err = plant_in_site(tmp, '<script async src="https://tracker.example.%s/count.js"></script>' % "com")
    expect("an outside script other than GoatCounter goes red", code == 1 and "leaves the site" in err)

    # The link-preview card: every page names it, and the file is a 1200x630 PNG.
    site = tmp / "site"
    page = site / "index.html"
    page.write_text(page.read_text().replace('<meta property="og:image" ', '<meta property="og:imagex" ', 1))
    code, err = site_check(site)
    expect("a page with no share card goes red", code == 1 and "share: og:image" in err)
    shutil.rmtree(site)
    shutil.copytree(ROOT / "site", site)
    (site / "assets" / "share.png").write_bytes(b"not a png")
    code, err = site_check(site)
    expect("a share card that is not a PNG goes red", code == 1 and "not a PNG" in err)
    shutil.rmtree(site)
    shutil.copytree(ROOT / "site", site)
    page = site / "index.html"
    page.write_text(re.sub(r"share\.png\?v=\w+", "share.png?v=00000000", page.read_text(), count=1))
    code, err = site_check(site)
    expect("a share card whose address does not match the picture goes red", code == 1 and "share: og:image" in err)

    # Every project page descends from its result.
    shutil.rmtree(site)
    shutil.copytree(ROOT / "site", site)
    page = site / "work" / "dictation" / "index.html"
    page.write_text(page.read_text().replace('<figure class="dia alt">', '<figure>', 1))
    code, err = site_check(site)
    expect("a project page with no diagram goes red", code == 1 and "diagram:" in err)
    # Every project page says, in one grey line, how its figure was counted.
    shutil.rmtree(site)
    shutil.copytree(ROOT / "site", site)
    page = site / "work" / "dictation" / "index.html"
    page.write_text(page.read_text().replace('<p class="basis">', '<p>', 1))
    code, err = site_check(site)
    expect("a project page with no basis line goes red", code == 1 and "basis:" in err)

    # The step cards line up, measured in a browser: a planted misalignment goes red (skipped with no Chrome).
    sys.path.insert(0, str(ROOT / "checks"))
    import check_layout
    if check_layout.chrome():
        expect("the step cards as built line up", check_layout.check(ROOT / "site") == [])
        bad = check_layout.check(ROOT / "site", ".dia-step:first-child > b{margin-top:12px!important}"
                                 "@media (max-width:600px){.alt-k{margin-left:18px}}")
        expect("step cards out of line go red", any(": cards:" in x for x in bad))
        expect("a descent off its edge on a phone goes red", any(": edges:" in x for x in bad))
    else:
        print("  skip the layout checks: no Chrome here")

print("%d of %d passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
