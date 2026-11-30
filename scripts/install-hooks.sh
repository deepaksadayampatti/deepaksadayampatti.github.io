#!/usr/bin/env bash
# Points git at scripts/hooks: every commit runs the privacy scan, and no push from this Mac reaches main. Run once per clone.
set -eu
cd "$(git rev-parse --show-toplevel)"
chmod +x scripts/hooks/* scripts/check-private.sh
git config core.hooksPath scripts/hooks
echo "hooks installed: $(git config core.hooksPath)"
