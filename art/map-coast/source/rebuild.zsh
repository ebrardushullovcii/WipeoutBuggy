#!/bin/zsh
set -eu
cd "${0:A:h:h}"
zsh source/assemble.zsh
for shot in tank gate loot defense build-group overview plan; do
  VIEWS=$shot SPP=${SPP:-12} PCT=100 OUT=renders blender -b -Y -t 3 map-coast.blend --python-exit-code 1 -P source/photo.py
done
"${PYTHON:-python3}" source/plan.py
