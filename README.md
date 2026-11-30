# Deepak

The profile site. **Private until launch; GitHub Pages is off.** Nothing here is public until the launch step and Deepak's yes.

Plain HTML and CSS, one stylesheet, no JS, and a standard-library Python build. No npm, no framework, no hosted fonts. The plan and its steps live in Linear (LIF-337, Plan · Career › Profile site redesign); this file only says how the repo works.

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
| `src/assets/site.css` | The one stylesheet: Settled + Light (lifeos `basecamp/docs/16-appleness.md`), light and dark, print, reduced motion. |
| `build.py` | Draws the cards, roles and lists from the data, builds one page per project from one template, and writes `sitemap.xml` and `robots.txt`. |
| `checks/` | The site checks, the word allow-list and the tests that prove the checks can fail. |
| `scripts/` | The privacy scan and git hooks, from lifeos (`scripts/check-private.sh`, `scripts/hooks/`). This copy adds one thing: `@name` lines in `scripts/private-allowlist.txt`. |
| `design/v3/` | The approved design (v3), the intent the pages were built from: the canvas files and their generator. |
| `design/mockup-v2/` | The earlier, rejected mockup, kept for the record. |

## Add a project

1. Add one entry to `projects` in `src/data/profile.json`: copy an existing one and change it. `slug` names its address (`work/<slug>/`); `group` is `work` or `side`; `kind` is its colour (`data`, `platform`, `ai`, `opt`); `icon` is one of the icons in `build.py`; `next` names two other slugs for "Next project".
2. Its page is made of `sections`, each a list of blocks: `p` (a paragraph), `ul` (a list), `flow` (steps with an `aria-label`), `split` (two panels), `stats` (big numbers) and `note`.
3. To link it from a role, add `[slug, label]` to that role's `projects`.
4. Run `python3 build.py`, then `python3 checks/check_site.py --show-words` (on the Mac only). Read the page, and add any new words to `checks/allowed-words.txt`.

The card, the page, the sitemap entry and the "Eight projects" count all follow from that entry. No HTML to write.

## Links

- **Email** is a plain `mailto:`, so it opens the visitor's default mail app.
- **Resume** downloads a PDF once `person.resume` in `profile.json` names a file in `src/assets/` (for example `resume.pdf`); the download is named after him. Until then the buttons are marked placeholders (`data-todo`). A PDF is a document file, so it also needs one line in `scripts/private-allowlist.txt`, with Deepak's yes to that exact file.
- **Writing**: give a row a third item, its address, and it becomes a link with a chevron. The site checks let an outside link through only when it is one of his own in `profile.json`.

## Findability

Every page has its own title, description, canonical address, Open Graph tags and a summary card. The home page carries `Person` JSON-LD. `site.launched` in `profile.json` is the one switch: while it is `false`, every page says `noindex` and `robots.txt` disallows everything; at launch, set it to `true` (Deepak's yes) and the pages become indexable and `robots.txt` points to the sitemap.

## The gate

One required check, `gate` (`.github/workflows/gate.yml`), on every pull request:

1. **Build.**
2. **Site checks** (`checks/check_site.py`): HTML (doctype, lang, title, description, one h1, heading order, unique ids, closed tags, sized images, a canonical address that is in `sitemap.xml`, `robots.txt`), links (every inside link and `#fragment` resolves; the only outside links are his own email and LinkedIn from `src/data/profile.json`; a bare `#` only on Resume, marked `data-todo`), the **word allow-list** (every word a visitor can read must be in `checks/allowed-words.txt`) and the **budget** (every page's HTML plus the stylesheet under 50 KB).
3. **Privacy scan** (`scripts/check-private.sh --all` and `--history`): shapes such as keys, ID numbers and real email addresses. The private word list never leaves the Mac, so CI runs shapes only; the Mac's hooks run the words too.
4. **The checks can fail** (`checks/test_checks.py`): plants a made-up word, bad links, an unsized image, a page missing from the sitemap, an ID-shaped number and a private-list word in throwaway copies and expects each to go red. It also proves an `@name` passes only its exact name.

Once per clone: `bash scripts/install-hooks.sh` (privacy scan on every commit and message; no push to main from the Mac).

GitHub's free plan cannot make `gate` required on a private repo, so until launch the rule is kept by hand: merge only on green.

### Where the gate runs

On GitHub's machines by default. When the free Actions minutes run out, on a runner on Deepak's Mac, the same way lifeos does it (lifeos `docs/runbooks/ci-runner.md`). The result is still GitHub's own `gate` check on the pull request.

- **Runner:** `leo-mac-site`, label `site-mac`, in `~/Developer/local-files/actions-runner-site` (outside git). Registered to this repo only; a runner serves one repo on a personal account, so lifeos's `leo-mac` cannot take these jobs.
- **Service:** `actions.runner.Deepak2094-Deepak2094.github.io.leo-mac-site` (launchd). It runs while Deepak is logged in and the Mac is awake. Status: `cd ~/Developer/local-files/actions-runner-site && ./svc.sh status`.
- **The switch:** the Mac: `gh variable set CI_RUNS_ON --repo Deepak2094/Deepak2094.github.io --body '["self-hosted","site-mac"]'`. GitHub's machines: `gh variable delete CI_RUNS_ON --repo Deepak2094/Deepak2094.github.io`.
- **Before the repo goes public, remove this runner** (Deepak's yes, as any delete): on a public repo anyone's pull request could run code on the Mac. `./svc.sh stop && ./svc.sh uninstall && ./config.sh remove --token <a removal token>`, then delete the variable.

## Rules for this repo

- Real content only, from the resume repo (`contact.yaml`, `facts.yaml`, `projects.yaml`). No health, immigration or work-authorisation content, no family, money or IDs, and no other people's names.
- His full name and email are shown as his resume and LinkedIn show them, and his employers are named (his yes, Nov 30). The privacy scan lets exactly those strings through (`@name` lines); every other private word still fails.
- No `[brackets]` on any page.
- A new word goes into `checks/allowed-words.txt` only in the pull request that uses it, after reading the page.
- Link to GitHub only for public repos of his own (none yet); never to forks. So the site has no GitHub link yet.
