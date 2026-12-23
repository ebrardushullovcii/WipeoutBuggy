#!/bin/zsh
# Runs one Blender script politely: at most two Blender jobs on this Mac, low priority, three threads, 3 GB kept free.
# ./run.sh script.py args      (Windows: blender -b --factory-startup -t 3 --python-exit-code 1 -P script.py -- args)
cd "${0:A:h}"; script=$1; shift; mkdir -p ../work
while :; do
  n=$(ps -axo comm= | grep -ciE '/blender$|^blender$'); f=$(memory_pressure -Q | awk '/free percentage/{print $5+0}')
  (( n < 2 && f >= 25 )) && break
  sleep 1
done
log=../work/$(basename $script .py)${LOG:+-$LOG}.log
if [[ -n $QUIET ]]; then pre=(taskpolicy -b nice -n 20); t=2; else pre=(nice -n 15); t=3; fi                 # QUIET=1: processor only, stays out of the way
$pre blender -b --factory-startup -noaudio -t $t --python-exit-code 1 -P $script -- "$@" > $log 2>&1; r=$?
grep -E 'Error|error:|Traceback|File "|RESULT|Warning: ' $log | grep -v 'bpy.rna' | tail -${LINES_:-60}; exit $r
