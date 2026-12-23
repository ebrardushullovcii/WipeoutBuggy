#!/bin/zsh
# Final stills, one Blender at a time so memory stays low. Needs the sibling art folders and PY=python with Pillow + NumPy.
cd "${0:a:h}"; PY=${PY:-/tmp/wbvenv/bin/python}; export OUT=renders PCT=100 SPP=${SPP:-44}
(( $# )) || set -- wave pickups race weapons
for s in "$@"; do blender -b --factory-startup --python-exit-code 1 -P shot_$s.py 2>&1 | grep -E "Error|line|Saved"; done
