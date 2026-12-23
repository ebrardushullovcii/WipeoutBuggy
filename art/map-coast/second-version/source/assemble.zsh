#!/bin/zsh
set -eu
cd "${0:A:h:h}"
mkdir -p work renders
function sunbreak_blender {
  blender -b -Y -t 3 --python-exit-code 1 "$@"
}
SAVE=1 VIEWS='' sunbreak_blender -P source/make.py
sunbreak_blender -P source/kit.py
mv work/nursery.blend kit.blend
sunbreak_blender map-coast.blend -P source/ocean.py
sunbreak_blender -P source/check.py > work/checks.txt
sunbreak_blender map-coast.blend -P source/coverage.py -P source/validate.py -P source/audit.py > work/clearance.txt
sunbreak_blender kit.blend -P source/audit.py >work/kit.txt
