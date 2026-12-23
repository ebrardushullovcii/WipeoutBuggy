#!/bin/zsh
# Runs one Blender script politely: at most two Blender jobs on this machine, low priority, three threads, 3 GB kept free.
# ./run.sh script.py args    (on Windows: blender -b --factory-startup -t 3 -P script.py -- args)
cd "${0:A:h}"; script=$1; shift; mkdir -p ../work
while :; do
  n=$(ps -axo comm= | grep -ciE '/blender$|^blender$'); f=$(memory_pressure -Q | awk '/free percentage/{print $5+0}')
  (( n < 2 && f >= 25 )) && break
  :
done
nice -n 15 blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P $script -- "$@" > ../work/$(basename $script .py).log 2>&1; r=$?
grep -E 'Error|error:|Traceback|File "|line [0-9]+|RESULT|Saved' ../work/$(basename $script .py).log | grep -v -E 'INFO|bpy.rna' | tail -${LINES_:-40}; exit $r
