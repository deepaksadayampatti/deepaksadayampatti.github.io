#!/usr/bin/env python3
"""Layout checks on the built site/, measured in a real browser (headless Chrome). Run after build.py.

    cards    on every project page, where the step cards stand side by side, each card's number, title and
             first line of text start at one height across the row (within 1px), however many lines a title takes;
             on every page, project cards in one row start their result line at one height
    edges    on a phone, the levels of the descent (labels, the result, the line of steps, the cards) start at
             one left edge, and no page is wider than the screen
    phone    no page scrolls sideways at 390px

    python3 checks/check_layout.py [--site DIR] [--plant CSS]
--plant adds CSS to every page before measuring; the tests use it to prove the check can fail.
Exits 0 with a note, not red, when no Chrome is found on this machine; CI always has one.
"""
import http.server
import json
import re
import shutil
import subprocess
import sys
import threading
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIDTHS = (1280, 1040, 390)
CHROMES = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "google-chrome-stable",
           "chromium", "chromium-browser")

HARNESS = """<!doctype html><meta charset="utf-8"><title>layout</title><body><script>
(async () => { try {
  const W = %(w)d, pages = %(pages)s, plant = %(plant)s, out = [];
  for (const p of pages) {
    const f = document.createElement('iframe');
    f.style.cssText = 'position:absolute;left:0;top:0;border:0;width:' + W + 'px;height:900px';
    document.body.appendChild(f);
    await new Promise(r => { f.onload = r; f.src = p; });
    const d = f.contentDocument;
    const st = d.createElement('style');
    st.textContent = '*,*::before,*::after{animation:none!important;transition:none!important}' + plant;
    d.head.appendChild(st);
    await new Promise(r => setTimeout(r, 150));
    const top = e => Math.round(e.getBoundingClientRect().top);
    const left = e => Math.round(e.getBoundingClientRect().left + parseFloat(d.defaultView.getComputedStyle(e).paddingLeft) * (e.matches('li') ? 1 : 0));
    const spread = a => a.length ? Math.max(...a) - Math.min(...a) : 0;
    if (d.documentElement.scrollWidth > W + 1) out.push(p + ': phone: wider than the screen at ' + W + 'px');
    let rows = 0;
    d.querySelectorAll('.dia-row').forEach(row => {
      if (d.defaultView.getComputedStyle(row).display !== 'grid') return;
      rows++;
      const steps = [...row.children];
      const parts = {number: ':scope > .dia-n', title: ':scope > b', text: ':scope > span:not(.dia-n)'};
      for (const [k, sel] of Object.entries(parts)) {
        const s = spread(steps.map(x => x.querySelector(sel)).filter(Boolean).map(top));
        if (s > 1) out.push(p + ': cards: each card\\'s ' + k + ' starts ' + s + 'px apart at ' + W + 'px');
      }
    });
    const cards = [...d.querySelectorAll('.grid > .card')], byRow = {};
    cards.forEach(c => (byRow[top(c)] = byRow[top(c)] || []).push(c));
    Object.values(byRow).filter(r => r.length > 1).forEach(r => {
      const s = spread(r.map(c => c.querySelector('.card-result')).filter(Boolean).map(top));
      if (s > 1) out.push(p + ': cards: project cards\\' result lines start ' + s + 'px apart at ' + W + 'px');
    });
    if (W > 1000 && p !== '/' && !rows) out.push(p + ': cards: no step cards side by side at ' + W + 'px');
    if (W <= 600) d.querySelectorAll('.alt').forEach(fig => {
      const edges = [...fig.querySelectorAll('.alt-k, .alt-end, .alt-chain > li, .dia-row')].filter(e => e.getClientRects().length).map(left);
      const s = spread(edges);
      if (s > 1) out.push(p + ': edges: the descent\\'s levels start ' + s + 'px apart at ' + W + 'px');
    });
    f.remove();
  }
  document.body.textContent = 'LAYOUT' + JSON.stringify(out) + 'END';
  } catch (e) { document.body.textContent = 'LAYOUT' + JSON.stringify(['all: layout: the measuring broke: ' + e]) + 'END'; }
})();
</script>"""


def chrome():
    for c in CHROMES:
        if Path(c).exists() or shutil.which(c):
            return c if Path(c).exists() else shutil.which(c)
    return None


def check(site, plant=""):
    """Every layout problem on the built site, as 'page: kind: what', at each width."""
    pages = ["/"] + sorted("/" + p.parent.relative_to(site).as_posix() + "/" for p in site.glob("work/*/index.html"))
    if len(pages) < 2:
        return ["work: cards: no project pages in " + str(site)]
    harness = {}

    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            m = re.match(r"/__layout_(\d+)\.html$", self.path)
            if not m:
                return super().do_GET()
            body = harness[int(m.group(1))].encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(site)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port, found, browser = server.server_address[1], [], chrome()
    try:
        for w in WIDTHS:
            harness[w] = HARNESS % {"w": w, "pages": json.dumps(pages), "plant": json.dumps(plant)}
            run = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                                  "--window-size=%d,900" % w, "--virtual-time-budget=60000", "--dump-dom",
                                  "http://127.0.0.1:%d/__layout_%d.html" % (port, w)],
                                 capture_output=True, text=True, timeout=180)
            m = re.search(r"LAYOUT(\[.*?\])END", run.stdout, re.S)
            if not m:
                found.append("all: layout: the browser gave no measurements at %dpx" % w)
                continue
            found += json.loads(m.group(1))
    finally:
        server.shutdown()
    return found


def main(argv):
    site, plant = ROOT / "site", ""
    if "--site" in argv:
        site = Path(argv[argv.index("--site") + 1])
    if "--plant" in argv:
        plant = argv[argv.index("--plant") + 1]
    if not chrome():
        print("layout checks skipped: no Chrome on this machine (CI runs them)")
        return 0
    found = check(site, plant)
    for f in found:
        print(f)
    print("layout checks %s: cards, edges, phone (%s px)" % ("clean" if not found else "RED, %d" % len(found),
                                                             ", ".join(map(str, WIDTHS))))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
