#!/bin/zsh
set -eu
cd "${0:A:h:h}"
zsh source/assemble.zsh
DEV=CPU SPP=16 PCT=100 OUT=renders VIEWS='drive-open drive-jump drive-road overview beach build' blender -b -Y -t 3 map-coast.blend --python-exit-code 1 -P source/render.py
