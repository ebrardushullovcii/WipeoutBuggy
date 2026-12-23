#!/bin/zsh
# Bake and rig the named enemies one after the other: ./all.sh carrier hunter
for e in "$@"; do ./b.sh make.py $e bake; ./b.sh make.py $e rig; done 2>&1 | grep -E "Error|line |DONE|LOD|GLB|MESH"
