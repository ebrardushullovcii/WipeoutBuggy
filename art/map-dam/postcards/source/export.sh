#!/bin/sh
# Every piece as a see-through PNG at twice its size: sh export.sh -> parts/. Each has 10 px of empty space around it, so 20 in the file
cd "$(dirname "$0")/.."; B=${BROWSER:-$(ls -d ~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell | tail -1)}
one(){ "$B" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --default-background-color=00000000 --force-device-scale-factor=${4:-2} --window-size=$3 --virtual-time-budget=4000 --screenshot="parts/$1.png" "file://$PWD/postcards.html?part=$2" 2>/dev/null; }
one card-frame win-frame 1820,1064 & one win-words win-words 1820,1064 & one lose-words lose-note 1820,1064 & one he-wins he-wins 1820,1064 1 & wait
one back-win back-win 1030,820 & one back-lose back-lose 1030,820 & one ring-on ring 68,78 4 & one empty-ring ring-off 68,78 4 & one empty-lift lift-off:0 68,78 4 & wait
i=0; for n in kip coco finn luna bo june; do one stamp-$n lift:$i 68,78 4 & i=$((i+1)); done; wait
