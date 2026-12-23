#!/bin/zsh
# Runs one Blender script at low priority and prints its results. The full output goes to ../work/<script>.log.
# ./run.sh script.py args          GPU=1 ./run.sh ... for anything that bakes or renders
# DRAFT=1 ./run.sh ... for one quick picture
# On a Mac with the shared line for heavy jobs (~/.local/bin/heavy), the job waits its turn there.
# Windows: blender -b --factory-startup -t 3 --python-exit-code 1 -P script.py -- args
cd "${0:A:h}"; script=$1; shift; mkdir -p ../work
log=../work/$(basename $script .py)${LOG:+-$LOG}.log; line=~/.local/bin/heavy; pre=(nice -n 15)
[[ -x $line ]] && pre=($line ${GPU:+--gpu} ${DRAFT:+--draft} --name "ice cream: ${script:t:r} ${1:0:24}")
$pre blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P $script -- "$@" > $log 2>&1; r=$?
grep -E 'Error|error:|Traceback|File "|RESULT|Warning: ' $log | grep -v 'bpy.rna' | tail -${LINES_:-60}; exit $r
