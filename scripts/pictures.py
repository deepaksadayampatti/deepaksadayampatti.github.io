import re
"""Draws one small picture per project, as SVG with no words in it.

Every colour is a class (pa, pm, pr, ps, pt, pl), so a picture follows the colour map in
site.css in light and in dark. Run: python3 scripts/pictures.py  (writes src/assets/pics/<slug>.svg)
"""
import math
import pathlib

W, H = 400, 240
OUT = pathlib.Path(__file__).resolve().parent.parent / "src" / "assets" / "pics"


def svg(body, label):
    return ('<svg class="pic" viewBox="0 0 %d %d" role="img" aria-label="%s" xmlns="http://www.w3.org/2000/svg">'
            '<rect class="pt" width="%d" height="%d" rx="20"/>%s</svg>' % (W, H, label, W, H, body))


def r(x, y, w, h, c, rx=6):
    return '<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="%g"/>' % (c, x, y, w, h, rx)


def c(x, y, rad, cl):
    return '<circle class="%s" cx="%g" cy="%g" r="%g"/>' % (cl, x, y, rad)


def ln(x1, y1, x2, y2, cl="pr", w=2, dash=""):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<line class="%s" x1="%g" y1="%g" x2="%g" y2="%g" stroke-width="%g"%s/>' % (cl, x1, y1, x2, y2, w, d)


def path(d, cl="pr", w=2.5):
    return '<path class="%s" d="%s" fill="none" stroke-width="%g"/>' % (cl, d, w)


def referral():
    # Providers on a map, referral lines between them, one alert pin.
    pts = [(70, 70), (140, 160), (200, 80), (260, 180), (320, 100), (110, 200), (340, 190)]
    links = [(0, 2), (1, 2), (2, 4), (1, 3), (3, 4), (5, 1), (3, 6)]
    out = [path("M30 120 Q120 90 200 130 T370 110", "pl", 18)]
    lines = "".join("M%g %gL%g %g" % (pts[a] + pts[b]) for a, b in links)
    out.append('<path class="pr" d="%s" fill="none" stroke-width="2" stroke-dasharray="4 6"/>' % lines)
    out += [c(x, y, 9, "pm") for x, y in pts]
    out += [c(200, 80, 14, "pa"), c(200, 80, 5, "ps")]
    out += ['<path class="pa" d="M260 146 a13 13 0 0 1 13 13 c0 10 -13 22 -13 22 s-13 -12 -13 -22 a13 13 0 0 1 13 -13 z"/>', c(260, 159, 5, "ps")]
    return svg("".join(out), "Providers on a map, with referral lines between them and an alert pin")


def oncology():
    # A report: bars by month and a trend line.
    out = [r(40, 36, 320, 168, "ps", 14)]
    hs = [50, 70, 62, 90, 84, 110, 104, 128]
    for i, h in enumerate(hs):
        out.append(r(66 + i * 36, 184 - h, 20, h, "pa" if i == len(hs) - 1 else "pm", 4))
    out.append(path("M76 120 L112 104 L148 110 L184 86 L220 92 L256 68 L292 74 L328 50", "pr", 3))
    return svg("".join(out), "A report with monthly bars and a rising trend line")


def governance():
    # A catalogue: database stacks, each with a tag. Each stack is one path, drawn clockwise so its parts add up.
    out = []
    disc = "M%g %ga44 12 0 1 1 88 0a44 12 0 1 1 -88 0"
    for i, x in enumerate((70, 170, 270)):
        ys = [70 + j * 34 for j in range(3)]
        body = "".join((disc % (x - 14, y)) + "M%g %gh88v22h-88z" % (x - 14, y) for y in ys)
        out.append('<path class="%s" d="%s"/>' % ("pa" if i == 1 else "pm", body))
        out.append('<path class="ps" opacity="0.5" d="%s"/>' % "".join(disc % (x - 14, y) for y in ys))
        out.append(r(x + 4, 180, 52, 20, "ps", 10))
        out.append(c(x + 16, 190, 4, "pa"))
    return svg("".join(out), "Three databases, each catalogued with a tag")


def strategy():
    # A road with three milestones, rising to a flag.
    out = [path("M40 200 C120 200 120 130 200 130 S270 84 340 84", "pm", 16),
           path("M40 200 C120 200 120 130 200 130 S270 84 340 84", "ps", 2)]
    for (x, y) in ((96, 184), (200, 130), (290, 92)):
        out += [c(x, y, 14, "pa"), c(x, y, 5, "ps")]
    out += [ln(340, 84, 340, 44, "pr", 3), '<path class="pa" d="M340 44 L368 54 L340 64 Z"/>']
    return svg("".join(out), "A road with three milestones rising to a flag")


def lifeos():
    # Agents around a centre, each joined to it.
    out = []
    cx, cy = 200, 120
    for k in range(6):
        a = math.pi * 2 * k / 6 - math.pi / 2
        x, y = cx + 120 * math.cos(a) * 1.05, cy + 74 * math.sin(a)
        out.append(ln(cx, cy, x, y, "pr", 2, "3 6"))
        out += [c(x, y, 18, "pm"), c(x, y, 6, "pa")]
    out += [c(cx, cy, 34, "pa"), c(cx, cy, 12, "ps")]
    return svg("".join(out), "A centre with six agents joined to it")


def dictation():
    # A sound wave turning into lines of text.
    # Bars and text lines are round-capped strokes, one path each, to keep the home page light.
    bars = "".join("M%g %gv%g" % (43 + i * 10, round(123 - h / 2, 1), round(h - 6, 1))
                   for i, h in ((i, 14 + 60 * abs(math.sin(i * 0.9)) * (1 - i / 22)) for i in range(14)))
    out = [path(bars, "pa", 6)]
    out.append('<path class="pr" d="M196 120 l18 0 m-8 -8 l8 8 l-8 8" fill="none" stroke-width="3"/>')
    out.append(path("".join("M238 %gh%g" % (78 + j * 28, w - 12) for j, w in enumerate((130, 110, 124, 80))), "pm", 12))
    return svg("".join(out), "A sound wave turning into lines of text")


def sports():
    # A month of fixtures, game days marked.
    out = [r(60, 36, 280, 168, "ps", 14), r(60, 36, 280, 30, "pa", 14), r(60, 52, 280, 14, "pa", 0)]
    games = {(1, 0), (4, 0), (2, 1), (6, 1), (0, 2), (3, 2), (5, 3), (1, 3)}
    for row in range(4):
        for col in range(7):
            x, y = 76 + col * 37, 80 + row * 30
            out.append(c(x + 12, y + 10, 10, "pa" if (col, row) in games else "pl"))
    return svg("".join(out), "A month of fixtures with game days marked")


def intake():
    # Three sheets come in; rules (solid) and Claude (dashed) both meet at a gate; one row comes out.
    out = [r(40 + k * 10, 60 + k * 34, 52, 64, "ps", 6) for k in range(3)]
    out.append(path("M44 74h28M44 88h20M54 108h28M54 122h20M64 142h28M64 156h20", "pl", 5))
    out.append(path("M120 120 C160 120 170 70 236 70", "pm", 6))
    out.append('<path class="pm" d="M120 120 C160 120 170 170 236 170" fill="none" stroke-width="6" stroke-dasharray="2 12"/>')
    out.append(path("M236 70 C256 70 256 120 270 120M236 170 C256 170 256 120 270 120", "pm", 6))
    out.append(r(270, 76, 16, 88, "pa", 8))
    out += [r(300, 108, 72, 24, "pa", 12), c(316, 120, 5, "ps")]
    return svg("".join(out), "Paper sheets read by rules or by Claude, checked at one gate, then filed as one row")


DRAW = {"referral-alerts": referral, "oncology-reporting": oncology, "data-governance": governance,
        "data-strategy": strategy, "life-os": lifeos, "dictation": dictation, "sports-schedules": sports,
        "document-intake": intake}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, f in DRAW.items():
        s = f().replace(' rx="0"', "")
        s = re.sub(r"\d+\.\d{2,}", lambda m: "%g" % round(float(m.group()), 1), s)  # a tenth is fine at this size
        (OUT / ("%s.svg" % slug)).write_text(s)
        print("%-20s %5d bytes" % (slug, len(s)))
