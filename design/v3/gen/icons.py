def ico(inner, size=18, sw="1.7"):
    return ('<svg width="' + str(size) + '" height="' + str(size) + '" viewBox="0 0 24 24" aria-hidden="true" fill="none" '
            'stroke="currentColor" stroke-width="' + sw + '" stroke-linecap="round" stroke-linejoin="round" style="flex: none;">' + inner + '</svg>')

def p(d):
    return '<path d="' + d + '"></path>'

I = {
    # buttons
    "Resume": p("M14 2.5H6.5a2 2 0 0 0-2 2v15a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V8z") + p("M14 2.5V8h5.5") + p("M8.5 13h7") + p("M8.5 17h7"),
    "Email": '<rect x="2.5" y="4.5" width="19" height="15" rx="2.5"></rect>' + p("m3 7 9 6.5L21 7"),
    "LinkedIn": '<rect x="2.5" y="2.5" width="19" height="19" rx="4"></rect>' + p("M7.5 10.5v6") + p("M7.5 7.2v.1") + p("M11.5 16.5v-6") + p("M11.5 13.2c0-1.6 1.1-2.7 2.6-2.7s2.4 1 2.4 2.7v3.3"),
    "GitHub": '<circle cx="12" cy="12" r="9.5"></circle>' + p("M9.3 20.6v-3.2c-1.7-.8-2.8-2.3-2.8-4.2 0-1 .3-1.9.9-2.6-.2-.8-.2-1.6.1-2.3 1 .1 1.8.5 2.4 1a7.6 7.6 0 0 1 4.2 0c.6-.5 1.4-.9 2.4-1 .3.7.3 1.5.1 2.3.6.7.9 1.6.9 2.6 0 1.9-1.1 3.4-2.8 4.2v3.2"),
    # project cards
    "pin": p("M20 10c0 6.5-8 12-8 12s-8-5.5-8-12a8 8 0 0 1 16 0z") + '<circle cx="12" cy="10" r="2.8"></circle>',
    "chart": p("M5 20v-6") + p("M12 20V4") + p("M19 20V10"),
    "db": '<ellipse cx="12" cy="5.5" rx="8" ry="3"></ellipse>' + p("M20 12c0 1.66-3.6 3-8 3s-8-1.34-8-3") + p("M4 5.5v13c0 1.66 3.6 3 8 3s8-1.34 8-3v-13"),
    "compass": '<circle cx="12" cy="12" r="9.5"></circle>' + p("m16 8-2.1 5.9L8 16l2.1-5.9z"),
    "layers": p("m12 2.5 9.5 4.75L12 12 2.5 7.25z") + p("m2.5 12 9.5 4.75L21.5 12") + p("m2.5 16.75 9.5 4.75 9.5-4.75"),
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3"></rect>' + p("M18.5 11a6.5 6.5 0 0 1-13 0") + p("M12 17.5V22") + p("M8.5 22h7"),
    "cal": '<rect x="3" y="4.5" width="18" height="17" rx="2.5"></rect>' + p("M16 2.5v4") + p("M8 2.5v4") + p("M3 10h18"),
    "truck": p("M1.5 4.5h14v12h-14z") + p("M15.5 9h4l3 3v4.5h-7z") + '<circle cx="6" cy="18.5" r="2.2"></circle><circle cx="18.5" cy="18.5" r="2.2"></circle>',
}

CARD_ICON = {
    "Referral maps and alerts, brought in house": "pin",
    "Oncology performance reporting": "chart",
    "A data governance platform for 10 teams": "db",
    "An enterprise data strategy": "compass",
    "Life OS, a personal system run by AI agents": "layers",
    "An on-device dictation app": "mic",
    "NBA and NFL schedule optimization": "cal",
    "Supply chain network optimization": "truck",
}

CHEV = ('<svg class="chev" width="12" height="12" viewBox="0 0 12 12" aria-hidden="true" style="flex: none;">'
        '<path d="M4 1.75 8.25 6 4 10.25" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>')

# one fixed meaning per colour: the kind of work
KIND = {"pin": "k-data", "chart": "k-data", "db": "k-platform", "compass": "k-platform",
        "layers": "k-ai", "mic": "k-ai", "cal": "k-opt", "truck": "k-opt"}
LEGEND = [("k-data", "Data products"), ("k-platform", "Platforms and strategy"), ("k-ai", "AI"), ("k-opt", "Optimization")]
