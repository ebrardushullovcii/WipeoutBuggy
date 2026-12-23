#!/bin/sh
# Build the playground, the kit and every check on the shared PC. From map-coast: sh source/assemble.sh
# work/towers.blend is the finished tower map. Without it, the committed one is taken from Git
# (05ff058). source/assemble.zsh makes it from nothing on a Mac.
set -e; cd "$(dirname "$0")/.."; mkdir -p work renders; export PYTHONIOENCODING=utf8 PYTHONUTF8=1
PY=${PYTHON:-python}; run() { sh source/run.sh "$@"; }
[ -f work/towers.blend ] || git show 05ff058:map-coast/map-coast.blend > work/towers.blend
run work/towers.blend source/playground.py | tee work/build.txt
run kit.blend source/kitplay.py
run map-coast.blend source/checks.py
run map-coast.blend source/solids.py new
$PY source/roam.py work/collision-new.npz > work/roam.txt & $PY source/traps.py work/collision-new.npz > work/traps.txt & wait
$PY source/newcar.py work/collision-new.npz > work/newcar.txt & $PY source/access.py > work/access.txt & wait
$PY source/roofs.py work/collision-new.npz > work/roofs.txt
