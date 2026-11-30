# Deepak

The profile site. **Private until launch; GitHub Pages is off.** Nothing here is public until the launch step and Deepak's yes.

Plain HTML and CSS, one stylesheet, no JS, and a standard-library Python build. No npm, no framework, no hosted fonts. The plan and its steps live in Linear (LIF-337, Plan · Career › Profile site redesign); this file only says how the repo works.

## Build and preview

```bash
python3 build.py --serve
```

That builds `src/` into `site/` (ignored by git) and serves it on http://localhost:8000.

## Where things are

| Path | What |
| -- | -- |
| `src/pages/` | Hand-written pages (the home page). The first line holds its settings: `<!-- {"title": ..., "description": ...} -->`. |
| `src/data/projects.json` | The eight projects: each one's home-page card and its own page, `work/<slug>/`, built from one template in `build.py`. |
| `src/data/contact.json` | His name, email and LinkedIn address: the one place they are written. |
| `src/partials/` | The shared head, bar and contact footer, pulled in with `{{> name}}`. |
| `src/assets/site.css` | The one stylesheet: Settled + Light (lifeos `basecamp/docs/16-appleness.md`), light and dark. |
| `checks/` | The site checks, the word allow-list and the tests that prove the checks can fail. |
| `scripts/` | The privacy scan and git hooks, from lifeos (`scripts/check-private.sh`, `scripts/hooks/`). This copy adds one thing: `@name` lines in `scripts/private-allowlist.txt`. |
| `design/v3/` | The approved design (v3) the pages were ported from: the canvas files and their generator. |
| `design/mockup-v2/` | The earlier, rejected mockup, kept for the record. |

## The gate

One required check, `gate` (`.github/workflows/gate.yml`), on every pull request:

1. **Build.**
2. **Site checks** (`checks/check_site.py`): HTML (doctype, lang, title, description, one h1, heading order, unique ids, closed tags), links (every inside link and `#fragment` resolves; the only outside links are his own email and LinkedIn from `src/data/contact.json`; a bare `#` only on Resume, marked `data-todo`), the **word allow-list** (every word a visitor can read must be in `checks/allowed-words.txt`) and the **budget** (home HTML and CSS under 50 KB).
3. **Privacy scan** (`scripts/check-private.sh --all` and `--history`): shapes such as keys, ID numbers and real email addresses. The private word list never leaves the Mac, so CI runs shapes only; the Mac's hooks run the words too.
4. **The checks can fail** (`checks/test_checks.py`): plants a made-up word, a bad link, an ID-shaped number and a private-list word in throwaway copies and expects each to go red.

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
