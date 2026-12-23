#!/bin/zsh
# Runs one Blender script with three threads at low priority. If the machine has a shared line for heavy jobs (a command called `heavy`), it queues there.
# ./run.sh script.py args    (on Windows: blender -b --factory-startup -t 3 -P script.py -- args)
cd "${0:A:h}"; script=$1; shift; mkdir -p ../work; n=${script:t:r}; log=../work/$n${1:+-${1:t:r}}.log
line=(nice -n 15); q=$(command -v heavy || print ~/.local/bin/heavy)
# these render on the graphics chip. surfers.py and breakers.py only when they get clip names to draw, crowd_try.py only with `picture`
gpu=(); case $n in look|icon|shot) gpu=(--gpu);; crowd_try) [[ $1 == picture ]] && gpu=(--gpu);; surfers|breakers) [[ $# -gt 1 && $2 != None ]] && gpu=(--gpu);; esac
[[ -x $q ]] && line=($q $gpu --name "more-weapons $n ${1:-}")
$line blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P $script -- "$@" > $log 2>&1; r=$?
grep -E 'Error|error:|Traceback|File "|line [0-9]+|RESULT|Saved' $log | grep -v -E 'INFO|bpy.rna' | tail -${LINES_:-40}; exit $r
