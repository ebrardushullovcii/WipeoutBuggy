#!/bin/zsh
set -eu
cd "${0:A:h:h}"
mkdir -p renders work
if [[ "${REPAINT:-0}" == 1 ]]; then
 "${PYTHON:-python3}" -B source/paint.py
fi
EXPORT=1 zsh source/run.zsh build wheels check
if [[ "${STILLS:-1}" == 1 ]]; then
 OUT=renders PCT=100 SPP=9 VIEWS='race lineup variations behind wipeout' zsh source/run.zsh gallery
fi
