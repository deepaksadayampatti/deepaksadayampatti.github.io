#!/bin/sh
# Draws src/assets/share.png (the link-preview card) from scripts/share-card.html with headless Chrome.
cd "$(dirname "$0")/.." || exit 1
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 --user-data-dir="${TMPDIR:-/tmp}/share-card-chrome" \
  --screenshot="$PWD/src/assets/share.png" "file://$PWD/scripts/share-card.html" 2>/dev/null
