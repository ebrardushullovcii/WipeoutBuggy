#!/bin/zsh
# zsh run.sh effects.py    renders into ../work/raw with low priority and 3 threads. DEV=CPU leaves the graphics chip alone.
# If the machine has a shared line for heavy jobs, put its command into HEAVY, for example HEAVY=/path/to/heavy
cd ${0:a:h}; line=()
if [[ -n $HEAVY ]]; then line=($HEAVY); [[ $DEV == CPU ]] || line+=(--gpu); line+=(--name "icons ${1%.py} ${NAME:-}"); fi
$line nice -n 15 blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P $1 2>&1 | grep -E "Error|error|line [0-9]|Saved"
