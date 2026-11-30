# Deepak

The profile site. **Private until launch; GitHub Pages is off.** Nothing here is public until the launch step and Deepak's yes.

Plain HTML and CSS, one stylesheet, a little plain JS for the replay stepper, and a standard-library Python build. No npm, no framework, no hosted fonts. The plan and its steps live in Linear (LIF-337, Plan · Career › Profile site redesign); this file only says how the repo works.

## Build and preview

```bash
python3 build.py --serve
```

That builds `src/` into `site/` (ignored by git) and serves it on http://localhost:8000.

## Where things are

| Path | What |
| -- | -- |
| `src/pages/` | One file per page. The first line holds its settings: `<!-- {"title": ..., "description": ...} -->`. |
| `src/partials/` | The shared head, nav and footer, pulled in with `{{> name}}`. |
| `src/data/replay.json` | The recorded run the replay shows. Sample data only. |
| `src/assets/` | `site.css` (Basecamp tokens: Snow, Granite, one Alpenglow accent; light and dark) and `replay.js`. |
| `checks/` | The site checks, the word allow-list and the tests that prove the checks can fail. |
| `scripts/` | The privacy scan and git hooks, copied from lifeos (`scripts/check-private.sh`, `scripts/hooks/`). Keep them the same as lifeos's. |
| `design/mockup-v2/` | The approved mockup (version 2) the pages were ported from. |

## The gate

One required check, `gate` (`.github/workflows/gate.yml`), on every pull request:

1. **Build.**
2. **Site checks** (`checks/check_site.py`): HTML (doctype, lang, title, description, one h1, heading order, unique ids, closed tags), links (every inside link and `#fragment` resolves; no outside links until launch; a bare `#` only on Résumé and Email, marked `data-todo`), the **word allow-list** (every word a visitor can read must be in `checks/allowed-words.txt`) and the **budget** (home HTML and CSS under 50 KB).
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

- Made-up data only. No employer names, no names of people, no health, immigration or work-authorisation content, no real records.
- The name on the site is "Deepak" only.
- Every title, value line and number Deepak has not approved stays in `[brackets]`.
- A new word goes into `checks/allowed-words.txt` only in the pull request that uses it, after reading the page.
- Link to GitHub only for public repos of his own (none yet); never to forks.
