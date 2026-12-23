#!/bin/zsh
set -eu
cd "${0:A:h:h}"
mkdir -p work renders
for script in "$@"; do
 blender -b --factory-startup -t 3 --python-exit-code 1 -P source/$script.py > work/$script.log 2>&1 || { tail -40 work/$script.log; exit 1; }
done
