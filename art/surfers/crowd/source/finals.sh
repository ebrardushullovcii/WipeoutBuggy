#!/bin/zsh
# All pictures and the film, each tried again when the graphics memory was full. ./finals.sh
cd "${0:A:h}"
for j in "driver 100 40" "chase 100 40" "top 100 40" "lineup 100 64"; do for t in 1 2 3 4; do ./b.sh shots.py ${=j} > ../work/${j%% *}.log 2>&1 && break; done; echo "$j: $(grep -c SHOT ../work/${j%% *}.log)"; done
