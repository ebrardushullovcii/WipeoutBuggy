#!/bin/zsh
set -eu
cd "${0:A:h:h}"
mkdir -p work renders
function sunbreak_blender {
  blender -b -Y -t 3 --python-exit-code 1 "$@"
}
# Grow the planting round the first layout, then move the map to single squares and groups.
SUNBREAK_PADS=original sunbreak_blender -P source/make.py
sunbreak_blender -P source/kit.py
mv work/nursery.blend kit.blend
SUNBREAK_PADS=original sunbreak_blender map-coast.blend -P source/thin.py
sunbreak_blender map-coast.blend -P source/groups.py
sunbreak_blender kit.blend -P source/kitlinks.py
sunbreak_blender --factory-startup -P source/neighbours.py > work/neighbours.txt
sunbreak_blender -P source/check.py > work/checks.txt
sunbreak_blender map-coast.blend -P source/inspect_scene.py -P source/flight.py -P source/audit.py > work/clearance.txt
sunbreak_blender map-coast.blend -P source/playcheck.py >work/playcheck.txt
sunbreak_blender kit.blend -P source/audit.py >work/kit.txt
"${PYTHON:-python3}" source/access.py >work/access.txt
