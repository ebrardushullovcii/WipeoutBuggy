#!/bin/zsh
# Runs one Blender script, through the shared line for heavy jobs if this computer has one. ./run.sh [--gpu|--draft] script.py args
cd "${0:A:h}"; g=(); [[ $1 == --gpu || $1 == --draft ]] && { g=($1); shift; }; s=$1; shift; h=~/.local/bin/heavy; line=(); [[ -x $h ]] && line=($h $g --name "finds ${s:t:r} $1")
exec $line blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P $s -- "$@"
