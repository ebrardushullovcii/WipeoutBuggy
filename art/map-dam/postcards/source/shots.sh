#!/bin/sh
# Pictures of the four states: sh shots.sh [state ...] -> work/<state>.png      BROWSER: a Chromium without a window
cd "$(dirname "$0")/.."; B=${BROWSER:-$(ls -d ~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell | tail -1)}
for s in ${@:-win win-results lose lose-results}; do "$B" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --window-size=1920,1080 --virtual-time-budget=4000 --screenshot="work/$s.png" "file://$PWD/postcards.html?shot#$s" 2>/dev/null; done
