#!/bin/zsh
# Runs one Blender script. If the machine has a shared line for heavy jobs (a command called `heavy`), it queues there.
# ./run.sh script.py args    (on Windows: blender -b --factory-startup -P script.py -- args)
cd "${0:A:h}"; script=$1; shift; mkdir -p ../work; n=${script:t:r}; log=../work/$n${1:+-${1:t:r}}.log
line=(); q=$(command -v heavy || print ~/.local/bin/heavy)
gpu=(); case $n in draft|icon) gpu=(--draft);; shot) gpu=(--gpu);; esac; [[ ${@[-1]:-} == scene ]] && gpu=()
[[ -x $q ]] && line=($q $gpu --name "last-weapons $n ${1:-}")
$line blender -b --factory-startup -noaudio --python-exit-code 1 -P $script -- "$@" > $log 2>&1; r=$?
grep -E 'Error|error:|Traceback|File "|line [0-9]+|RESULT|Saved' $log | grep -v -E 'INFO|bpy.rna' | tail -${LINES_:-40}; exit $r
