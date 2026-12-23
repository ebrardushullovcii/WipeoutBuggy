#!/bin/zsh
# All pictures. A failed one is tried twice more. ./finals.sh [name ...]
cd "${0:A:h}"; for j in ${@:-driver chase top lineup}; do q=40; [[ $j == lineup ]] && q=64; for t in 1 2 3; do ./b.sh --gpu shots.py $j 100 $q > ../work/$j.log 2>&1 && break; done; echo "$j: $(grep -c SHOT ../work/$j.log)"; done
