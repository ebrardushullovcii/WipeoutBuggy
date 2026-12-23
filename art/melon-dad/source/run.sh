#!/bin/sh
# Paints, builds and checks everything, about two minutes. Needs the finished files of art/surfers/crowd and art/new-enemies next to it
cd "$(dirname "$0")" && PY=${PY:-python3} && $PY paint.py
for w in coast desert dam; do $PY build.py dad $w; $PY build.py melons $w; $PY check.py $w; done 2>&1 | grep -E "RESULT|Error"
