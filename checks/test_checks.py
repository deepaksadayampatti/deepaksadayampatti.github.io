#!/usr/bin/env python3
"""Proves the checks can fail. Each test plants one bad thing in a throwaway copy and expects a red result.
Every planted value is made up and built from pieces at run time, so this file holds nothing a scan would catch.

    python3 checks/test_checks.py     (after python3 build.py)
"""
import os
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


def site_check(site):
    r = subprocess.run([sys.executable, str(ROOT / "checks" / "check_site.py"), "--site", str(site)],
                       capture_output=True, text=True)
    return r.returncode, r.stderr


def plant_in_site(tmp, text):
    site = tmp / "site"
    if site.exists():
        shutil.rmtree(site)
    shutil.copytree(ROOT / "site", site)
    page = site / "index.html"
    page.write_text(page.read_text().replace("</main>", text + "\n</main>", 1))
    return site_check(site)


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

print("%d of %d passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
