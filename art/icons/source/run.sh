#!/bin/zsh
# zsh run.sh effects.py    renders into ../work/raw at low priority. Never more than two Blenders on this machine: waits up to WAITS seconds (600) for a free place.
cd ${0:a:h}; t=0
while (( $(pgrep -x Blender | wc -l) >= 2 )); do (( t >= ${WAITS:-600} )) && { echo "busy: two Blenders are running, try again later"; exit 3 }; sleep 3; (( t += 3 )); done
nice -n 15 blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P $1 2>&1 | grep -E "Error|error|line [0-9]|Saved"
