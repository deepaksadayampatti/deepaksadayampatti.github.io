# Deepak

The profile site, live at https://deepaksadayampatti.github.io/ (launched Nov 30 on Deepak's yes). A merge to `main` publishes `site/` through `.github/workflows/pages.yml`.

Plain HTML and CSS, one stylesheet, no JS, and a standard-library Python build. No npm, no framework, no hosted fonts. The plan and its steps live in Linear (LIF-375 and its sub-issues); the rules for an AI working here are in `AGENTS.md`; this file only says how the repo works.

## Build and preview

```bash
python3 build.py --serve
```

That builds `src/` into `site/` (ignored by git), prints each page's weight, and serves it on http://localhost:8000. In the Claude app, `.claude/launch.json` starts the same thing as the preview named `site`.

## Where things are

| Path | What |
| -- | -- |
| `src/data/profile.json` | Everything the site says about Deepak, in one place: his name and contact, roles, education, recognition, writing, skills and the projects. Its `site` block holds the address and the launch switch. |
| `src/pages/` | Hand-written pages: the home page (its words and layout) and `404.html`. The first line holds the page settings: `<!-- {"title": ..., "description": ...} -->`. |
| `src/partials/` | The shared head, bar and contact footer, pulled in with `{{> name}}`. |
| `src/assets/site.css` | The one stylesheet: ultramarine, one colour plus neutrals. Its top holds the colour map (twelve tokens, light and dark); also print and reduced motion. |
| `build.py` | Draws the cards, roles and lists from the data, builds one page per project from one template, and writes `sitemap.xml` and `robots.txt`. |
| `checks/` | The site checks, the word allow-list and the tests that prove the checks can fail. |
| `scripts/` | The privacy scan and git hooks, from lifeos (`scripts/check-private.sh`, `scripts/hooks/`). This copy adds one thing: `@name` lines in `scripts/private-allowlist.txt`. |
| `design/v3/` | The approved design (v3), the intent the pages were built from: the canvas files and their generator. |
| `design/mockup-v2/` | The earlier, rejected mockup, kept for the record. |

## Add a project

1. Add one entry to `projects` in `src/data/profile.json`: copy an existing one and change it. `slug` names its address (`work/<slug>/`); `group` is `work` or `side`; `kind` is its kind of work (`data`, `platform`, `ai`, `opt`), kept as data, not a colour; `icon` is one of the icons in `build.py`; `next` names two other slugs for "Next project".
2. Its page is made of `sections`, each a list of blocks: `p` (a paragraph), `ul` (a list), `diagram` (drawn as a descent from four heights: the `end` result, the step names, each step with its line and optional group `items`, then the Stack and an optional `base` strip; `label` names it for screen readers), `split` (two panels), `stats` (big numbers) and `note`.
3. To link it from a role, add `[slug, label]` to that role's `projects`.
4. Run `python3 build.py`, then `python3 checks/check_site.py --show-words` (on the Mac only). Read the page, and add any new words to `checks/allowed-words.txt`.

The card, the page, the sitemap entry and the "Eight projects" count all follow from that entry. No HTML to write.

## Links

- **Email** is a plain `mailto:`, so it opens the visitor's default mail app.
- **Resume** downloads a PDF once `person.resume` in `profile.json` names a file in `src/assets/` (for example `resume.pdf`); the download is named after him. Until then no Resume button is shown. A PDF is a document file, so it also needs one line in `scripts/private-allowlist.txt`, with Deepak's yes to that exact file.
- **Writing**: give a row a third item, its address, and it becomes a link with a chevron. The site checks let an outside link through only when it is one of his own in `profile.json`.

## Findability

Every page has its own title, description, canonical address, Open Graph tags and a summary card. The home page carries `Person` JSON-LD. `site.launched` in `profile.json` is the one switch: while it is `false`, every page says `noindex` and `robots.txt` disallows everything; at launch, set it to `true` (Deepak's yes) and the pages become indexable and `robots.txt` points to the sitemap.

## The gate

One required check, `gate` (`.github/workflows/gate.yml`), on every pull request:

1. **Build.**
2. **Site checks** (`checks/check_site.py`): HTML (doctype, lang, title, description, one h1, heading order, unique ids, closed tags, sized images, a canonical address that is in `sitemap.xml`, `robots.txt`), links (every inside link and `#fragment` resolves; the only outside links are his own email and LinkedIn from `src/data/profile.json`; a bare `#` only on Resume, marked `data-todo`), the **word allow-list** (every word a visitor can read must be in `checks/allowed-words.txt`), **never** (no page uses a job-hunting phrase), **colours** (only the map's tokens, white, black and see-through versions; a new token goes red) and **contrast** (the map's pairs meet their floors in light, dark and the Band hero).
3. **Layout checks** (`checks/check_layout.py`, headless Chrome at 1280, 960 and 390px): side by side, every step card's number, title and text start at one height across the row; on a phone, the descent's levels share one left edge and no page scrolls sideways.
4. **Privacy scan** (`scripts/check-private.sh --all` and `--history`): shapes such as keys, ID numbers and real email addresses. The private word list never leaves the Mac, so CI runs shapes only; the Mac's hooks run the words too.
5. **The checks can fail** (`checks/test_checks.py`): plants a made-up word, bad links, an unsized image, a page missing from the sitemap, an ID-shaped number and a private-list word in throwaway copies and expects each to go red, and plants step cards out of line. It also proves an `@name` passes only its exact name.

Once per clone: `bash scripts/install-hooks.sh` (privacy scan on every commit and message; no push to main from the Mac).

Merge only on green.

### Where the gate runs

On GitHub's machines (free for a public repo). The Mac runner `leo-mac-site` that ran it while the repo was private was removed before launch (Nov 30): on a public repo, anyone's pull request could run code on a self-hosted runner. Never add a self-hosted runner back to this repo.

## Publishing

`pages.yml` builds `site/` and publishes it to GitHub Pages on every push to main. The gate has already passed on the pull request by then.

## Rules for this repo

- Real content only, from the resume repo (`contact.yaml`, `facts.yaml`, `projects.yaml`). No health, immigration or work-authorisation content, no family, money or IDs, and no other people's names.
- His full name and email are shown as his resume and LinkedIn show them, and his employers are named (his yes, Nov 30). The privacy scan lets exactly those strings through (`@name` lines); every other private word still fails.
- No `[brackets]` on any page.
- A new word goes into `checks/allowed-words.txt` only in the pull request that uses it, after reading the page.
- Link to GitHub only for public repos of his own (none yet); never to forks. So the site has no GitHub link yet.
