import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons import ico, I, CARD_ICON, CHEV, KIND, LEGEND
CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "helmet.css")).read()
OUT = sys.argv[1]
H = {"home": int(sys.argv[2]), "project": int(sys.argv[3]), "phone": int(sys.argv[4])}

INK = "var(--ink)"; SUB = "var(--sub)"; LINE = "var(--line)"; BAND = "var(--band)"; WHITE = "var(--bg)"; ACC = "var(--acc)"; CARD = "var(--card)"
SERIF = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif"
SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Helvetica Neue', Arial, sans-serif"
EMAIL = "deepaksadayampatti@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/deepak-sadayampatti"
GITHUB = "https://github.com/deepaksadayampatti"
RESUME = "resume.pdf"
ARROW = CHEV

def page(title, w, h, body, bg=WHITE):
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>' + title + '</title>\n'
        '<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n<style>\n'
        + CSS +
        '</style>\n</helmet>\n' + body + '\n</x-dc>\n'
        '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":' + str(w) + ',"height":' + str(h) + '}}\'>\n'
        'class Component extends DCLogic {\n  renderVals() { return {}; }\n}\n</script>\n</body>\n</html>\n')

def navlink(label, href):
    return ('<a class="nl" href="' + href + '" style="font-size: 14px; letter-spacing: -0.01em; text-decoration: none; display: inline-flex; align-items: center; min-height: 44px; padding: 0 4px;">' + label + '</a>')

def pill(label, href, solid=True, size=16):
    cls = "btn btn-" + (solid if isinstance(solid, str) else ("solid" if solid else "ghost"))
    return ('<a class="' + cls + '" href="' + href + '" style="font-size: ' + str(size) + 'px; font-weight: 600; letter-spacing: -0.01em; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px; padding: 0 20px 0 17px; border-radius: 999px; box-sizing: border-box;">' + ico(I[label], 17) + label + '</a>')

def nav(phone, home="v3-Home.dc.html"):
    pad = "0 20px" if phone else "0 32px"
    links = ""
    if not phone:
        links = (navlink("Work", home + "#work") + navlink("Experience", home + "#experience") +
                 navlink("Writing", home + "#writing") + navlink("Resume", RESUME))
    return ('<nav aria-label="Main" style="position: sticky; top: 0; z-index: 5; background: var(--nav); backdrop-filter: saturate(180%) blur(20px); -webkit-backdrop-filter: saturate(180%) blur(20px); border-bottom: 1px solid ' + LINE + ';">'
        '<div style="max-width: 1080px; margin: 0 auto; padding: ' + pad + '; min-height: 56px; display: flex; align-items: center; gap: 26px;">'
        '<a class="navname" href="' + home + '" style="font-family: ' + SERIF + '; font-size: 18px; font-weight: 600; letter-spacing: -0.02em; text-decoration: none; flex-grow: 1; display: inline-flex; align-items: center; min-height: 44px;">Deepak Sadayampatti</a>'
        + links + pill("Email", "mailto:" + EMAIL, "tint", 15) + '</div></nav>')

def eyebrow(t):
    return '<p style="margin: 0 0 12px; font-size: 14px; font-weight: 600; letter-spacing: 0.02em; color: ' + SUB + ';">' + t + '</p>'

def h2(t, phone):
    return '<h2 style="margin: 0; font-family: ' + SERIF + '; font-weight: 600; font-size: ' + ("32px" if phone else "44px") + '; line-height: 1.1; letter-spacing: -0.022em;">' + t + '</h2>'

def card(tag, title, line, result, phone, href="v3-Project.dc.html", bg=WHITE):
    tile = '<span class="' + KIND[CARD_ICON[title]] + '" style="width: 44px; height: 44px; border-radius: 11px; color: #ffffff; display: inline-flex; align-items: center; justify-content: center; margin-bottom: 22px;">' + ico(I[CARD_ICON[title]], 24, "1.9") + '</span>'
    return ('<a class="card" href="' + href + '" style="position: relative; display: flex; flex-direction: column; align-items: flex-start; border-radius: 28px; padding: ' + ("26px 24px" if phone else "32px") + '; text-decoration: none; color: ' + INK + '; min-height: ' + ("0" if phone else "320px") + '; box-sizing: border-box;">' + tile +
        '<span style="font-size: 13px; font-weight: 600; letter-spacing: 0; color: ' + SUB + ';">' + tag + '</span>'
        '<span style="margin-top: 10px; font-family: ' + SERIF + '; font-size: ' + ("24px" if phone else "27px") + '; font-weight: 600; line-height: 1.16; letter-spacing: -0.022em;">' + title + '</span>'
        '<span style="margin-top: 12px; font-size: 16px; line-height: 1.5; color: ' + SUB + ';">' + line + '</span>'
        '<span style="margin-top: 16px; font-size: 16px; line-height: 1.45; font-weight: 600; flex-grow: 1;">' + result + '</span>'
        '<span style="margin-top: 22px; font-size: 15px; font-weight: 600; display: inline-flex; align-items: center; gap: 6px;" class="go">Read the project ' + ARROW + '</span>'
        '</a>')

WORK = [
 ("TheMathCompany · Pharma", "Referral maps and alerts, brought in house",
  "Led four data engineers on a Databricks pipeline and referral models built on claims data.",
  "$0.5M a year in vendor costs ended. Predictions 20% better than the vendor&rsquo;s."),
 ("TheMathCompany · Pharma", "Oncology performance reporting",
  "Product Owner of a 10-member team and primary liaison across 6 cross-functional teams, on AWS Redshift.",
  "$2M in annual staff-time savings."),
 ("Virginia Department of Taxation · Government", "A data governance platform for 10 teams",
  "A Microsoft Purview catalog of 10,000+ tables across 20 mission-critical databases.",
  "$2.5M in annual staff-time savings."),
 ("Virginia Department of Taxation · Government", "An enterprise data strategy",
  "Defined with executive leadership and external consultants, from 60 interviews across 28 functional areas.",
  "Projected to deliver $1M+ a year in efficiency gains."),
]
SIDE = [
 ("Independent · AI agents", "Life OS, a personal system run by AI agents",
  "Built with Claude coding agents in Python, Swift and TypeScript. I write the rules and give each yes.",
  "Every change gated by CI, with 1,600+ automated tests and a five-step playbook."),
 ("Independent · Mac and iPhone", "An on-device dictation app",
  "A Parakeet speech model on Core ML, with a clean-up scorer over 182 test sentences. Shipped through TestFlight.",
  "1.44% word error rate at 166x real-time speed on LibriSpeech."),
 ("Independent · Optimization", "NBA and NFL schedule optimization",
  "Integer programs in Python and Gurobi, with hard rules, priced soft rules and warm starts.",
  "Complete schedules for a 256-game NFL season and a 1,230-game NBA season."),
 ("Independent · Optimization", "Supply chain network optimization",
  "A transportation LP and a mixed-integer model for 77,988 cars from 12 plants to 160 dealerships.",
  "Manufacturing and tariffs drive 99.9% of the $1.09B yearly cost."),
]

EXP = [
 ("Senior Data Analyst", "Virginia Department of Taxation", "May 2024 &ndash; Present", "Richmond, VA",
  "I lead the data governance platform end to end, and I build the pipelines and dashboards myself.",
  ["Built a Purview data governance platform cataloging 10,000+ tables across 20 databases with 10 internal teams: $2.5M in annual staff-time savings.",
   "Built 4+ Informatica pipelines from Oracle sources through the data lake and warehouse to cubes and Power BI.",
   "Enhanced 15+ enterprise tax dashboards, writing the SQL for new metrics."],
  [("Data governance platform", "v3-Project.dc.html"), ("Enterprise data strategy", "v3-Project.dc.html")]),
 ("Senior Data Scientist", "TheMathCompany", "July 2021 &ndash; May 2024", "Chicago, IL",
  "Product owner and analytics lead on pharma, life sciences, retail and advertising client work.",
  ["Product Owner of a 10-member team that launched US Oncology performance reporting: $2M in annual staff-time savings.",
   "Led 4 data engineers to bring Referral Maps and Alerts in house: $0.5M a year in vendor costs.",
   "Led 3 data engineers building a Customer 360 warehouse, fed by 5+ pipelines from 6 sources."],
  [("Referral maps and alerts", "v3-Project.dc.html"), ("Oncology performance reporting", "v3-Project.dc.html")]),
 ("Graduate Research Assistant | GIS Analyst", "George Mason University", "January 2020 &ndash; May 2021", "Fairfax, VA",
  "Research and teaching alongside my master&rsquo;s degree.",
  ["Built a Python Flask web application that made metadata updates for Virginia counties 80% more efficient, now used by the university&rsquo;s Geographic Department.",
   "Designed and taught 20 hours of workshops on Python, web scraping and data analysis for over 80 students."],
  []),
 ("Decision Scientist", "Mu Sigma Inc.", "June 2016 &ndash; October 2018", "Bangalore, India",
  "Analytics for the engineering and program teams of an online advertising platform. Trainee Decision Scientist until October 2017.",
  ["Built a Random Forest churn model in Python on 600+ features, leading a team of 4.",
   "Ran an A/B test on a new ad feature and recommended the Go/No Go decision.",
   "Designed a SQL-fed Power BI dashboard for 3 publishers that cut Program Managers&rsquo; review time by 20%."],
  []),
]

def exp_row(e, phone, last):
    role, emp, dates, place, line, bullets, links = e
    if phone: bullets = bullets[:1]
    lis = "".join('<li style="margin: 0 0 8px; padding-left: 4px;">' + b + '</li>' for b in bullets)
    lk = ""
    if links:
        lk = '<div style="display: flex; flex-wrap: wrap; gap: 4px 22px; margin-top: 6px;">' + "".join(
            '<a class="lk" href="' + h + '" style="font-size: 15px; font-weight: 600; display: inline-flex; align-items: center; gap: 6px; min-height: 44px;">' + t + ' ' + ARROW + '</a>' for t, h in links) + '</div>'
    left = ('<div style="flex: 1 1 220px; min-width: 0;">'
        '<div class="num" style="font-size: 15px; font-weight: 600; color: ' + INK + ';">' + dates + '</div>'
        '<div style="font-size: 15px; color: ' + SUB + ';">' + place + '</div></div>')
    right = ('<div style="flex: 3 1 ' + ("300px" if phone else "520px") + '; min-width: 0;">'
        '<h3 style="margin: 0; font-size: ' + ("20px" if phone else "22px") + '; font-weight: 600; line-height: 1.25; letter-spacing: -0.01em;">' + role + '</h3>'
        '<div style="margin-top: 4px; font-size: 17px;">' + emp + '</div>'
        '<p style="margin: 14px 0 12px; font-size: 17px; line-height: 1.5;">' + line + '</p>'
        '<ul style="margin: 0; padding-left: 20px; font-size: 16px; line-height: 1.5; color: ' + SUB + ';">' + lis + '</ul>' + lk + '</div>')
    return ('<div style="display: flex; flex-wrap: wrap; gap: ' + ("10px" if phone else "12px 48px") + '; padding: ' + ("28px 0" if phone else "36px 0") + '; border-top: 1px solid ' + LINE + ';' + '">' + left + right + '</div>')

def glance(phone):
    rows = [("Now", "Senior Data Analyst, Virginia Department of Taxation"),
            ("Before", "Senior Data Scientist, TheMathCompany. Decision Scientist, Mu Sigma"),
            ("Education", "MS, Data Analytics Engineering, George Mason University"),
            ("Based in", "Richmond, Virginia")]
    out = ""
    for i, (k, v) in enumerate(rows):
        bt = "" if i == 0 else " border-top: 1px solid " + LINE + ";"
        out += ('<div style="display: flex; gap: 16px; padding: 14px 0;' + bt + '">'
                '<dt style="flex: 0 0 ' + ("86px" if phone else "110px") + '; font-size: 14px; font-weight: 600; color: ' + SUB + '; padding-top: 2px;">' + k + '</dt>'
                '<dd style="margin: 0; font-size: 16px; line-height: 1.45;">' + v + '</dd></div>')
    return '<dl class="lit" aria-label="At a glance" style="position: relative; margin: 0; border-radius: 28px; padding: ' + ("10px 22px" if phone else "14px 30px") + ';">' + out + '</dl>'

WRITING = [
 ("FIFA: Ronaldo vs Messi", "Towards Data Science"),
 ("The Pythagorean Theorem in Sports", "Medium"),
 ("Cracking the Code: Unraveling Cognitive Bias in Decision Making", "LinkedIn article"),
 ("The 2010 Abu Dhabi Grand Prix, read as a decision problem", "LinkedIn post"),
]
SKILLS = [
 ("Analytics", "SQL, Python, R, A/B testing, hypothesis testing, time series"),
 ("BI", "Power BI, DAX, Microsoft Fabric, Tableau, ArcGIS"),
 ("Data engineering", "Informatica, Databricks, Airflow, Snowflake, dbt, Microsoft Purview"),
 ("Product", "Roadmaps, business requirements, user stories and epics, Agile Scrum, UAT, Jira"),
 ("AI engineering", "Claude Code, agents, MCP servers, evaluation harnesses"),
]
AWARDS = [("Value Award", "TheMathCompany, October 2022"), ("Appreciation Award", "TheMathCompany, August 2022"),
          ("Value Award", "TheMathCompany, December 2021"), ("Epitome of Excellence, team award", "TheMathCompany, October 2021")]

def cell(inner, phone):
    return '<div class="cell" style="padding: ' + ("4px 20px" if phone else "6px 28px") + ';">' + inner + '</div>'

def kv_list(items, phone, keyw):
    return cell(kv_rows(items, phone, keyw), phone)

def kv_rows(items, phone, keyw):
    out = ""
    for i, (k, v) in enumerate(items):
        bt = " border-top: 1px solid " + LINE + ";"
        out += ('<div style="display: flex; flex-wrap: wrap; gap: 4px 20px; padding: 16px 0;' + bt + '">'
                '<div style="flex: 0 0 ' + keyw + '; font-size: 16px; font-weight: 600;">' + k + '</div>'
                '<div style="flex: 1 1 220px; font-size: 16px; line-height: 1.5; color: ' + SUB + ';">' + v + '</div></div>')
    return out

def home(phone):
    px = "20px" if phone else "32px"
    sec = "64px" if phone else "112px"
    wrap = 'max-width: 1080px; margin: 0 auto; padding-left: ' + px + '; padding-right: ' + px + '; box-sizing: border-box;'
    grid = 'display: grid; grid-template-columns: ' + ("1fr" if phone else "repeat(auto-fit, minmax(340px, 1fr))") + '; gap: ' + ("14px" if phone else "20px") + ';'
    b = ""
    # hero
    b += '<div class="hero" style="position: relative; overflow: hidden;">' + ('<div class="beam3" aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 0; height: 100%; pointer-events: none;"></div>' if phone else '<div class="beam" aria-hidden="true" style="position: absolute; top: 0; right: 0; width: 56%; height: 100%; pointer-events: none;"></div>')
    b += '<header id="top" style="position: relative; ' + wrap + ' padding-top: ' + ("64px" if phone else "128px") + '; padding-bottom: ' + ("72px" if phone else "136px") + ';">'
    b += '<div style="display: flex; flex-wrap: wrap; gap: ' + ("48px" if phone else "56px 80px") + '; align-items: center;">'
    b += '<div style="flex: 3 1 ' + ("300px" if phone else "520px") + '; min-width: 0;">'
    b += '<h1 style="margin: 0; font-family: ' + SERIF + '; font-weight: 700; font-size: ' + ("44px" if phone else "88px") + '; line-height: 1.02; letter-spacing: -0.035em;">Deepak Sadayampatti</h1>'
    b += '<p style="margin: ' + ("20px" if phone else "28px") + ' 0 0; font-family: ' + SERIF + '; font-weight: 600; font-size: ' + ("21px" if phone else "28px") + '; line-height: 1.22; letter-spacing: -0.02em; max-width: 23em; color: ' + SUB + ';"><span style="color: ' + INK + ';">Senior Data Analyst.</span> I take data products from business requirements to <span style="color: ' + INK + ';">launch and adoption.</span></p>'# Data Analyst. I take data products from business requirements to launch and adoption.</p>'
    b += '<p style="margin: 20px 0 0; font-size: ' + ("17px" if phone else "19px") + '; line-height: 1.55; color: ' + SUB + '; max-width: 33em;">Eight-plus years across government, pharma and life sciences, retail and ad tech. I have <span style="color: ' + INK + ';">led project teams of 3 to 10</span>, and I still <span style="color: ' + INK + ';">build the pipelines and dashboards myself</span>. Independently, I design and run <span style="color: ' + INK + ';">a system of AI agents</span>.</p>'
    b += '<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 32px;">' + pill("Resume", RESUME) + pill("Email", "mailto:" + EMAIL, False) + pill("LinkedIn", LINKEDIN, False) + pill("GitHub", GITHUB, False) + '</div>'
    b += '</div>'
    b += '<div style="position: relative; flex: 2 1 ' + ("300px" if phone else "340px") + '; min-width: 0;">' + glance(phone) + '</div>'
    b += '</div>'
    if phone:
        b += ('<div aria-label="Sections" style="display: flex; gap: 0; margin-top: 36px;">' + "".join(
            '<a href="#' + i + '" style="flex: 1 1 0; text-align: center; font-size: 15px; font-weight: 600; text-decoration: none; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; border-top: 1px solid ' + LINE + '; border-bottom: 1px solid ' + LINE + ';">' + t + '</a>'
            for t, i in [("Work", "work"), ("Experience", "experience"), ("Writing", "writing")]) + '</div>')
    b += '</header></div>'
    # work
    b += '<section id="work" aria-label="Work" style="background: ' + BAND + '; scroll-margin-top: 56px;"><div style="' + wrap + ' padding-top: ' + sec + '; padding-bottom: ' + sec + ';">'
    b += eyebrow("Work") + h2("Eight projects. Each opens to the full story.", phone)
    b += '<div aria-label="Colour key" style="display: flex; flex-wrap: wrap; gap: 8px 22px; margin-top: 20px;">' + "".join(
        '<span style="display: inline-flex; align-items: center; gap: 8px; font-size: 14px; color: ' + SUB + ';"><span class="' + c + '" style="width: 10px; height: 10px; border-radius: 3px;"></span>' + t + '</span>' for c, t in LEGEND) + '</div>'
    b += '<h3 style="margin: ' + ("36px" if phone else "56px") + ' 0 18px; font-size: 17px; font-weight: 600;">At work</h3>'
    b += '<div style="' + grid + '">' + "".join(card(t, ti, l, r, phone) for t, ti, l, r in WORK) + '</div>'
    b += '<h3 style="margin: ' + ("40px" if phone else "64px") + ' 0 18px; font-size: 17px; font-weight: 600;">Independent</h3>'
    b += '<div style="' + grid + '">' + "".join(card(t, ti, l, r, phone) for t, ti, l, r in SIDE) + '</div>'
    b += '</div></section>'
    # experience
    b += '<section id="experience" aria-label="Experience" style="scroll-margin-top: 56px;"><div style="' + wrap + ' padding-top: 0; padding-bottom: ' + sec + ';">'
    b += eyebrow("Experience") + h2("Where I have worked.", phone)
    b += '<div style="margin-top: ' + ("28px" if phone else "48px") + ';">' + cell("".join(exp_row(e, phone, False) for e in EXP), phone) + '</div>'
    b += '<div style="display: flex; flex-wrap: wrap; gap: ' + ("36px" if phone else "40px 72px") + '; padding-top: ' + ("36px" if phone else "56px") + ';">'
    b += '<div style="flex: 1 1 320px; min-width: 0;"><h3 style="margin: 0 0 14px; font-size: 17px; font-weight: 600;">Education</h3>'
    b += kv_list([("Master of Science, Data Analytics Engineering", "George Mason University, Fairfax, VA. 2019 &ndash; 2021"),
                  ("Bachelor of Science, Mechanical Engineering", "Anna University, Chennai, India. 2016")], phone, "100%") + '</div>'
    b += '<div style="flex: 1 1 320px; min-width: 0;"><h3 style="margin: 0 0 14px; font-size: 17px; font-weight: 600;">Recognition</h3>' + kv_list(AWARDS, phone, "100%") + '</div>'
    b += '</div></div></section>'
    # writing + skills
    b += '<section id="writing" aria-label="Writing and skills" style="background: ' + BAND + '; scroll-margin-top: 56px;"><div style="' + wrap + ' padding-top: 0; padding-bottom: ' + sec + ';">'
    b += '<div style="display: flex; flex-wrap: wrap; gap: ' + ("56px" if phone else "56px 72px") + ';">'
    b += '<div style="flex: 1 1 380px; min-width: 0;">' + eyebrow("Writing") + h2("Sport, statistics and decisions.", phone)
    b += '<div style="margin-top: 28px;">' + cell("".join(
        '<div style="padding: 18px 0; border-top: 1px solid ' + LINE + ';"><div style="font-family: ' + SERIF + '; font-size: 19px; font-weight: 600; letter-spacing: -0.018em; line-height: 1.3;">' + t + '</div><div style="margin-top: 4px; font-size: 15px; color: ' + SUB + ';">' + v + '</div></div>' for t, v in WRITING), phone) + '</div></div>'
    b += '<div style="flex: 1 1 380px; min-width: 0;">' + eyebrow("Skills") + h2("What I work with.", phone)
    b += '<div style="margin-top: 28px;">' + kv_list(SKILLS, phone, "150px") + '</div></div>'
    b += '</div></div></section>'
    # contact
    b += contact(phone, wrap, sec)
    root_w = "width: 390px; margin: 0 auto;" if phone else "width: 100%;"
    return ('<div style="' + root_w + ' min-height: ' + str(H["phone" if phone else "home"]) + 'px; background: ' + WHITE + '; color: ' + INK + '; font-family: ' + SANS + '; font-size: 17px; line-height: 1.5; letter-spacing: -0.011em; -webkit-font-smoothing: antialiased; overflow-wrap: break-word;">'
            + nav(phone, "v3-Phone.dc.html" if phone else "v3-Home.dc.html") + b + '</div>')

def contact(phone, wrap, sec):
    b = '<footer id="contact" aria-label="Contact" style="' + wrap + ' padding-top: 0; padding-bottom: ' + ("56px" if phone else "88px") + ';">'
    b += eyebrow("Contact")
    b += '<a class="mail" href="mailto:' + EMAIL + '" style="display: inline-flex; align-items: center; min-height: 44px; font-family: ' + SERIF + '; font-weight: 600; font-size: ' + ("25px" if phone else "48px") + '; line-height: 1.15; letter-spacing: -0.028em; text-decoration: none; overflow-wrap: anywhere;">' + EMAIL + '</a>'
    b += '<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px;">' + pill("Resume", RESUME) + pill("LinkedIn", LINKEDIN, False) + pill("GitHub", GITHUB, False) + '</div>'
    b += '<p style="margin: ' + ("48px" if phone else "72px") + ' 0 0; padding-top: 24px; border-top: 1px solid ' + LINE + '; font-size: 14px; color: ' + SUB + ';">Deepak Sadayampatti. Richmond, Virginia.</p>'
    b += '</footer>'
    return b

def sum_row(k, v, first=False):
    bt = "" if first else " border-top: 1px solid " + LINE + ";"
    return ('<div style="display: flex; flex-wrap: wrap; gap: 4px 24px; padding: 18px 0;' + bt + '"><dt style="flex: 0 0 120px; font-size: 14px; font-weight: 600; color: ' + SUB + '; padding-top: 3px;">' + k + '</dt><dd style="margin: 0; flex: 1 1 320px; font-size: 17px; line-height: 1.5;">' + v + '</dd></div>')

def flow_box(t, s):
    return ('<div style="flex: 1 1 150px; background: var(--tile); border-radius: 16px; padding: 20px 18px; box-sizing: border-box;"><div style="font-size: 16px; font-weight: 600; line-height: 1.3;">' + t + '</div><div style="margin-top: 6px; font-size: 14px; line-height: 1.45; color: ' + SUB + ';">' + s + '</div></div>')

def sec_h(i, t):
    return '<h2 id="' + i + '" style="margin: 88px 0 20px; font-family: ' + SERIF + '; font-weight: 600; font-size: 36px; line-height: 1.12; letter-spacing: -0.022em; scroll-margin-top: 84px;">' + t + '</h2>'

def para(t):
    return '<p style="margin: 0 0 18px; font-size: 19px; line-height: 1.6;">' + t + '</p>'

def bullets(items):
    return '<ul style="margin: 0; padding-left: 20px; font-size: 17px; line-height: 1.55;">' + "".join('<li style="margin: 0 0 10px; padding-left: 4px;">' + x + '</li>' for x in items) + '</ul>'

def project():
    wrap = 'max-width: 1080px; margin: 0 auto; padding-left: 32px; padding-right: 32px; box-sizing: border-box;'
    col = 'max-width: 760px; margin: 0 auto; padding-left: 32px; padding-right: 32px; box-sizing: border-box;'
    b = '<article>'
    b += '<div class="hero" style="position: relative; overflow: hidden;"><div class="beam2" aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 0; height: 100%; pointer-events: none;"></div>'
    b += '<header style="position: relative; ' + col + ' padding-top: 56px; padding-bottom: 104px;">'
    b += '<a class="back" href="v3-Home.dc.html#work" style="font-size: 15px; font-weight: 600; text-decoration: none; display: inline-flex; align-items: center; gap: 6px; min-height: 44px;">' + CHEV + ' All work</a>'
    b += '<span class="k-data" style="margin-top: 36px; width: 52px; height: 52px; border-radius: 13px; color: #ffffff; display: flex; align-items: center; justify-content: center;">' + ico(I["pin"], 28, "1.9") + '</span>'
    b += '<p style="margin: 22px 0 14px; font-size: 15px; font-weight: 600; color: ' + SUB + ';">TheMathCompany · Senior Data Scientist · Pharma client</p>'
    b += '<h1 style="margin: 0; font-family: ' + SERIF + '; font-weight: 600; font-size: 64px; line-height: 1.04; letter-spacing: -0.034em;">Referral maps and alerts, brought in house</h1>'
    b += '<p style="margin: 26px 0 0; font-family: ' + SERIF + '; font-size: 24px; line-height: 1.38; letter-spacing: -0.015em; color: ' + SUB + ';">A pharma client was paying an outside vendor for two things it could not shape. <span style="color: ' + INK + ';">I led the team that built both in house, in six months.</span></p>'
    b += '<dl class="lit" aria-label="Summary" style="margin: 56px 0 0; border-radius: 28px; padding: 14px 34px;">'
    b += sum_row("My role", "Led the initiative end to end.", True)
    b += sum_row("Team", "Four data engineers, off site, and a client-facing team.")
    b += sum_row("Time", "Six months: design, build, pilot, full deployment.")
    b += sum_row("Result", "<strong>$0.5M a year</strong> in vendor costs ended. Referral predictions <strong>20% better</strong> than the vendor&rsquo;s.")
    b += sum_row("Stack", "Databricks, Airflow, Delta Lake, AWS S3, Jenkins, Git, CloudWatch.")
    b += '</dl></header></div>'
    b += '<header style="' + col + '">'
    b += '<div aria-label="On this page" style="display: flex; flex-wrap: wrap; gap: 4px 28px; margin-top: 12px; border-bottom: 1px solid ' + LINE + ';">' + "".join(
        '<a class="lk" href="#' + i + '" style="font-size: 15px; font-weight: 600; display: inline-flex; align-items: center; min-height: 48px;">' + t + '</a>'
        for t, i in [("The problem", "problem"), ("What we built", "built"), ("My part", "part"), ("The result", "result")]) + '</div>'
    b += '</header>'
    b += '<div style="' + col + '">'
    b += sec_h("problem", "The problem")
    b += para("Referral maps show how patients move from one healthcare provider to another. Referral alerts bring those movements to the field teams who act on them.")
    b += para("The client bought both from an outside vendor. That left little control over the business rules behind them, and the alerts arrived slowly and were not targeted.")
    b += '</div>'
    b += '<div style="' + col + '">' + sec_h("built", "What we built") + para("One pipeline on claims data, feeding referral models, feeding the maps and alerts that go to field teams.") + '</div>'
    b += '<div style="' + wrap + '"><div role="img" aria-label="Flow: claims data, then the pipeline, then referral models, then maps and alerts, then field teams" style="background: var(--card); border-radius: 28px; padding: 12px; display: flex; flex-wrap: wrap; align-items: stretch; gap: 12px; margin-top: 16px;">'
    boxes = [("Claims data", "Monthly and weekly feeds."), ("Pipeline", "Databricks, Airflow and Delta Lake on AWS S3, with data quality checks."),
             ("Referral models", "Observed and predicted referrals, with machine learning."), ("Maps and alerts", "Provider-to-provider referral flows and provider influence scoring."),
             ("Field teams", "Alerts delivered to the client&rsquo;s field systems.")]
    for i, (t, s) in enumerate(boxes):
        b += flow_box(t, s)
        if i < len(boxes) - 1:
            b += '<div aria-hidden="true" style="flex: 0 0 16px; display: flex; align-items: center; color: ' + SUB + ';">' + ARROW + '</div>'
    b += '</div></div>'
    b += '<div style="' + col + ' padding-top: 32px;">' + bullets([
        "Releases through Jenkins and Git, so the business rules became ours to change.",
        "Monitoring in CloudWatch.",
        "Delivered in four steps: design, build, pilot, then full deployment."]) + '</div>'
    b += '<div style="' + col + '">' + sec_h("part", "My part, and the team&rsquo;s") + para("I led this. I did not build the models myself, and the engineers built the pipeline. It matters to me that this page says so.") + '</div>'
    b += '<div style="' + col + '"><div style="display: flex; flex-wrap: wrap; gap: 20px; margin-top: 12px;">'
    b += '<div style="flex: 1 1 300px; background: var(--card); border-radius: 24px; padding: 28px; box-sizing: border-box;"><h3 style="margin: 0 0 16px; font-size: 17px; font-weight: 600;">What I did</h3>' + bullets([
        "Led the initiative end to end, from design to full deployment.",
        "Defined the provider-to-provider referral flows and the provider influence scoring for field teams.",
        "Directed four data engineers and led the model work.",
        "Ran sprint planning and the backlog, and worked with the client-facing team."]) + '</div>'
    b += '<div style="flex: 1 1 300px; background: var(--card); border-radius: 24px; padding: 28px; box-sizing: border-box;"><h3 style="margin: 0 0 16px; font-size: 17px; font-weight: 600;">What the team did</h3>' + bullets([
        "Built the claims-data pipeline on Databricks, Airflow and Delta Lake.",
        "Built and trained the referral models.",
        "Set up the data quality checks, releases and monitoring."]) + '</div>'
    b += '</div></div>'
    b += '<div style="' + col + '">' + sec_h("result", "The result")
    b += '<div style="display: flex; flex-wrap: wrap; gap: 20px 56px; margin: 8px 0 28px;">'
    for big, small in [("$0.5M", "a year in vendor costs, ended by replacing the legacy vendors."), ("20%", "better referral predictions than the vendor&rsquo;s.")]:
        b += '<div style="flex: 1 1 240px;"><div style="font-family: ' + SERIF + '; font-weight: 600; font-size: 72px; line-height: 1; letter-spacing: -0.03em;">' + big + '</div><div style="margin-top: 12px; font-size: 17px; line-height: 1.5; color: ' + SUB + ';">' + small + '</div></div>'
    b += '</div>'
    b += '<p style="margin: 0; padding: 20px 24px; background: var(--card); border-radius: 18px; font-size: 16px; line-height: 1.55; color: ' + SUB + ';"><strong style="color: ' + INK + ';">About the figure.</strong> The $0.5M counts both deliverables, the maps and the alerts. TheMathCompany&rsquo;s public case study covers the alerts alone and reports $250K a year.</p>'
    b += '</div></article>'
    # more
    b += '<section aria-label="More work" style="margin-top: 72px; border-top: 1px solid ' + LINE + ';"><div style="' + wrap + ' padding-top: 88px; padding-bottom: 24px;">'
    b += eyebrow("More work") + h2("Next project.", False)
    b += '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 20px; margin-top: 40px;">' + card(*WORK[1], False) + card(*WORK[2], False) + '</div>'
    b += '<a class="lk" href="v3-Home.dc.html#work" style="margin-top: 24px; font-size: 16px; font-weight: 600; display: inline-flex; align-items: center; gap: 6px; min-height: 44px;">All eight projects ' + ARROW + '</a>'
    b += '</div></section>'
    b += contact(False, wrap, "88px")
    return ('<div style="width: 100%; min-height: ' + str(H["project"]) + 'px; background: ' + WHITE + '; color: ' + INK + '; font-family: ' + SANS + '; font-size: 17px; line-height: 1.5; letter-spacing: -0.011em; -webkit-font-smoothing: antialiased; overflow-wrap: break-word;">' + nav(False) + b + '</div>')

open(os.path.join(OUT, "v3-Home.dc.html"), "w").write(page("Deepak Sadayampatti", 1440, H["home"], home(False)))
open(os.path.join(OUT, "v3-Project.dc.html"), "w").write(page("Referral maps and alerts, Deepak Sadayampatti", 1440, H["project"], project()))
open(os.path.join(OUT, "v3-Phone.dc.html"), "w").write(page("Deepak Sadayampatti, phone", 390, H["phone"], home(True)))
