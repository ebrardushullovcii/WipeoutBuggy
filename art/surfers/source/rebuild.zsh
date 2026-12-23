#!/bin/zsh
set -eu
cd "${0:A:h:h}"
function character_blender {
  BIG=$1 blender -b --factory-startup -t 4 --python-exit-code 1 --python "source/$2.py"
}
if [[ "${REPAINT:-0}" == 1 ]]; then
  python3 source/paint.py
fi
character_blender 0 make
character_blender 1 make
python3 source/atlas.py
character_blender 0 export
character_blender 1 export
if [[ "${STILLS:-0}" == 1 ]]; then
  PCT=100 SPP=16 character_blender 0 render
fi
