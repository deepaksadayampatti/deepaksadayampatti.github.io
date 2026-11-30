#!/usr/bin/env bash
# One privacy scan for every part. No AI, no network. Blocks private data from entering git.
# Built from every old repo's scanner (Life-OS, hsa-intake, tax-intake, options-sync, life-os-agents,
# leo-playbook, life-os-apple). Two layers:
#  1. Words: names, issuers, providers, ids. Listed OUTSIDE the repo, because the list is private too:
#     ~/.config/life-os/private-patterns.txt, plus the old lists in ~/.config/{hsa-intake,tax-intake,options-sync}/.
#     LIFEOS_PRIVATE_PATTERNS=<file> uses that one file only (tests). LIFEOS_SHAPES_ONLY=1 skips words (CI).
#  2. Shapes, no list needed: keys and tokens, private key blocks, SSN, masked SSN, EIN, long digit runs,
#     account numbers, real-looking email addresses, UUID and Notion ids, document files (pdf, heic, png…).
# The path allowlist (scripts/private-allowlist.txt) never applies to schema/ or fixtures/, and never to words,
# except a name written there as "@name <exact name>" with Deepak's yes: that exact name passes, nothing else.
#   check-private.sh             added lines and files of the staged diff   (pre-commit hook)
#   check-private.sh --msg FILE  a commit message                           (commit-msg hook)
#   check-private.sh --all       every tracked file as it is now            (before every PR; CI)
#   check-private.sh --history   every commit, commit message, tag and tag message on every branch
# Hits are reported as place and kind only, never the matching text.
set -u
cd "$(git rev-parse --show-toplevel)"
SELF='scripts/check-private.sh'
# Secrets stay out: .env.local and Apple key files (*.p8) must be ignored by git (Nov 3: the repo had no root .gitignore).
[ "${1:-}" = "--all" ] && [ -f scripts/parts.tsv ] && for f in .env.local AuthKey_TEST.p8; do
  git check-ignore -q --no-index "$f" || { echo "check-private: $f is not ignored by git; add it to .gitignore" >&2; exit 1; }
done
ALLOW='scripts/private-allowlist.txt'
LIST="$(mktemp)"; WORK="$(mktemp)"; NORM="$(mktemp)"; trap 'rm -f "$LIST" "$WORK" "$NORM"' EXIT

# ---- the private word list --------------------------------------------------------------------------------
if [ "${LIFEOS_SHAPES_ONLY:-}" != "1" ]; then
  if [ -n "${LIFEOS_PRIVATE_PATTERNS:-}" ]; then
    sources="$LIFEOS_PRIVATE_PATTERNS"
  else
    sources=""
    for d in life-os hsa-intake tax-intake options-sync; do
      f="$HOME/.config/$d/private-patterns.txt"; [ -s "$f" ] && sources="$sources $f"
    done
  fi
  for f in $sources; do grep -v '^#' "$f" | sed '/^[[:space:]]*$/d'; done > "$LIST" 2>/dev/null
  if [ ! -s "$LIST" ]; then
    echo "check-private: no private word list (~/.config/life-os/private-patterns.txt); refusing to pass silently." >&2
    echo "  CI runs with LIFEOS_SHAPES_ONLY=1." >&2
    exit 1
  fi
fi

# ---- what to scan: one "place<TAB>text" line per line --------------------------------------------------------
diff_lines() { # a unified diff in, "path<TAB>added line" out
  awk '/^\+\+\+ / { p = substr($0, 5); sub(/^b\//, "", p); next }
       /^\+/      { print p "\t" substr($0, 2) }'
}
messages() { # "@@@<label>" marker lines, then text; out: "<label><TAB>line"
  awk '/^@@@/ { l = substr($0, 4); next } { print l "\t" $0 }'
}
mode="${1:-}"
case "$mode" in
  "")
    git diff --cached -U0 --no-color | diff_lines > "$WORK"
    added=$(git diff --cached --name-only --diff-filter=A) ;;
  --msg)
    [ -f "${2:-}" ] || { echo "usage: check-private.sh --msg FILE" >&2; exit 2; }
    grep -v '^#' "$2" | sed 's/^/message	/' > "$WORK"
    added="" ;;
  --all)
    git ls-files -z | while IFS= read -r -d '' f; do
      [ -f "$f" ] && grep -Iq . "$f" 2>/dev/null && sed "s|^|$f	|" "$f"
    done > "$WORK"
    added=$(git ls-files) ;;
  --history)
    { git log --all -p --no-color --format='commit %H' | diff_lines
      git log --all --format='@@@message %h%n%B' | messages
      git for-each-ref refs/tags --format='@@@tag %(refname:short)%0a%(refname:short)%0a%(contents)' | messages
    } > "$WORK"
    added=$(git log --all --name-only --format= | sort -u) ;;
  *) echo "usage: check-private.sh [--msg FILE | --all | --history]" >&2; exit 2 ;;
esac

# ---- public data: the one folder where words from the private list may appear ----------------------------------
# career/data/public/ holds public employer data (Nasdaq, USCIS, DOL), so employer names are expected there
# (Deepak, Nov 23: "this is publicly available data"). Words are skipped only for a file whose SHA-256 matches its
# line in that folder's MANIFEST.tsv, which career/universe/snapshot.py writes; a file added or edited by hand is
# scanned in full. Shapes are never skipped here (they go through the allowlist). In --history every past version
# of a listed file is public data too, so the file name is enough.
PUBLIC_DIR='career/data/public'; PUBLIC_OK="|"
public_text() { if [ -z "$mode" ]; then git show ":$1" 2>/dev/null; else cat "$1" 2>/dev/null; fi; }
if [ "$mode" != "--msg" ]; then
  while IFS="$(printf '\t')" read -r name sum _; do
    case "$name" in ""|file|*/*) continue ;; esac
    f="$PUBLIC_DIR/$name"
    if [ "$mode" = "--history" ]; then have="$sum"
    else have=$(public_text "$f" | shasum -a 256 | cut -c1-64); fi
    [ "$have" = "$sum" ] && PUBLIC_OK="$PUBLIC_OK$f|"
  done <<EOF
$(public_text "$PUBLIC_DIR/MANIFEST.tsv")
EOF
fi

# ---- the allowlist: "<path glob> <kind> [kind…]  # reason" ----------------------------------------------------
# A commit message is the place "message <id>"; list it as "message:<id>*" (a commit on main that can no longer change).
allowed() { # path, kind
  local p="$1" k="$2" line glob kinds want
  case "$p" in schema/*|fixtures/*) return 1 ;; esac
  [ -f "$ALLOW" ] || return 1
  while IFS= read -r line; do
    read -r glob kinds <<< "${line%%#*}"
    { [ -z "$glob" ] || [ -z "$kinds" ]; } && continue
    # shellcheck disable=SC2254
    case "${p// /:}" in $glob) for want in $kinds; do [ "$want" = "$k" ] && return 0; done ;; esac
  done < "$ALLOW"
  return 1
}

scan() { # kind, extended regex on the text after the tab
  # A space after the tab lets "start of line" shapes match text that begins the line. Full git commit ids
  # (40 hex characters, as in GitHub's own merge messages) and SHA-256 hashes (64, as in a lock file) are blanked
  # first: their digit runs are not data. Only whole runs of exactly 40 or 64 lowercase hex characters.
  # The allowlist is asked once per place, not once per hit (the public data has thousands of number hits).
  local hits places p
  hits=$(grep -n -E -- "	.*($2)" "$NORM" 2>/dev/null | awk -F'\t' '{ n = $1; sub(/:.*/, "", n); p = substr($1, length(n) + 2); print p "\t" n }')
  [ -z "$hits" ] && return 0
  places="|"
  while IFS= read -r p; do
    [ "$p" = "$SELF" ] && continue
    allowed "$p" "$1" || places="$places$p|"
  done <<EOF
$(printf '%s\n' "$hits" | cut -f1 | sort -u)
EOF
  printf '%s\n' "$hits" | awk -F'\t' -v bad="$places" -v kind="$1" \
    'index(bad, "|" $1 "|") { print $1 " (line " $2 " of the scan): " kind }'
}

# The text the shape scans read, made once (a pass over the public data takes seconds, and there are nine shapes).
sed -E 's/	/	 /; s/(^|[^0-9a-fA-F])[0-9a-f]{64}([^0-9a-fA-F]|$)/\1<hash>\2/g; s/(^|[^0-9a-fA-F])[0-9a-f]{40}([^0-9a-fA-F]|$)/\1<commit>\2/g' "$WORK" > "$NORM"
EM='[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
OK_EM='@(example\.(com|org|net)|users\.noreply\.github\.com)$|^noreply@|^git@'
hits=$(
  scan key        'AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-(ant-)?[A-Za-z0-9_-]{20,}|xox[abpr]-[A-Za-z0-9-]{10,}|xapp-[A-Za-z0-9-]{10,}|(secret|ntn)_[A-Za-z0-9]{40,}|AIza[0-9A-Za-z_-]{35}'
  scan privkey    '-----BEGIN [A-Z ]*PRIVATE KEY-----'
  scan ssn        '(^|[^0-9-])[0-9]{3}-[0-9]{2}-[0-9]{4}([^0-9-]|$)'
  scan masked-ssn '[Xx*]{3}-[Xx*]{2}-[0-9]{4}'
  scan ein        '(^|[^0-9-])[0-9]{2}-[0-9]{7}([^0-9-]|$)'
  scan digits     '(^|[^0-9.vV])[0-9]{9,}([^0-9]|$)'
  scan account    '(^|[^A-Za-z0-9])[A-Z][0-9]{8}([^A-Za-z0-9]|$)' | grep -v -F 'Z00001234'   # the made-up options account
  scan uuid       '[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
  scan notion-id  '[Nn]otion[^	]*[0-9a-f]{32}'
  # Emails: every address on a line must be a made-up or no-reply one.
  grep -n -E -- "	.*$EM" "$WORK" 2>/dev/null | while IFS= read -r hit; do
    n="${hit%%:*}"; place="${hit#*:}"; text="${place#*	}"; place="${place%%	*}"
    [ "$place" = "$SELF" ] && continue
    if printf '%s\n' "$text" | grep -Eo "$EM" | grep -Eiv "$OK_EM" | grep -q .; then
      allowed "$place" email || echo "$place (line $n of the scan): email"
    fi
  done
  # Words from the private list: never allowlisted.
  # One pass to name each hit's place (the public data has thousands of hits; a sed per hit took minutes).
  # Names Deepak said yes to showing ("@name <exact name>" lines in the allowlist) are blanked first, exactly as
  # written, so the name passes and every other use of a listed word is still caught.
  if [ -s "$LIST" ]; then
    names=$(sed -n 's/^@name[[:space:]]\{1,\}\([^#]*[^#[:space:]]\).*/\1/p' "$ALLOW" 2>/dev/null)
    cut -f2- "$WORK" | NAMES="$names" perl -pe 'BEGIN { @n = grep { length } split /\n/, $ENV{NAMES} } for my $n (@n) { s/\Q$n\E/ /g }' |
      grep -n -i -F -f "$LIST" | cut -d: -f1 |
      awk -F'\t' -v ok="$PUBLIC_OK" 'NR == FNR { want[$1]; next }
        (FNR in want) && index(ok, "|" $1 "|") == 0 { print $1 " (line " FNR " of the scan): word from the private list" }' - "$WORK"
  fi
  printf '%s\n' "$added" | grep -i -E '\.(pdf|heic|heif|jpe?g|png|gif|tiff?|docx?|xlsx?|numbers|pages|csv|zip|eml|msg|ofx|qfx)$' |
    while IFS= read -r f; do allowed "$f" document || echo "$f: document file"; done
)

if [ -n "$hits" ]; then
  echo "check-private: private data found (${mode:-staged}). Remove it; it must never enter git." >&2
  printf '%s\n' "$hits" | sort -u | head -30 | sed 's/^/  /' >&2
  echo "  Places and kinds only; the matching text is never shown." >&2
  exit 1
fi
echo "privacy scan clean (${mode:-staged})"
