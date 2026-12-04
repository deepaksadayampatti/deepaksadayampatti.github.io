# Rules for this repo

For any AI working on Deepak's profile site.

1. **The rulebook** is the Life OS one: `~/Developer/lifeos/AGENTS.md`, with `docs/working-with-deepak.md`. This page only adds what is true here.
2. **How the repo works** is in `README.md`: build, preview, where things live, how to add a project.
3. **The plan and its steps** live in Linear (LIF-375 and its sub-issues). Documents live there, not here.

## Only here

- **This repo is public.** Anything committed can be read by anyone, his employer included.
- **The site is a profile, not a job search.** It never says he is looking, "open to", or names a role he wants. Those words stay out of this repo too, the word check included.
- **One colour plus neutrals.** Every colour is a value from the colour map in `src/assets/site.css`, white, black, or a see-through version of one of these. A new colour needs his yes.
- **New words go public only on his yes.** Run `python3 checks/check_site.py --show-words` and add new words to `checks/allowed-words.txt` only after he has read them.
- **A new name or address on the site** needs his yes and an `@name` line in `scripts/private-allowlist.txt`. Never get around the privacy hook.
- **Main changes only through a pull request** with `gate` green, and merges only on his yes. A merge publishes the site.
