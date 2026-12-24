#!/bin/sh
# Runs one Blender script: ./run.sh script.py args   (Blender 5.3.1, or Python 3.13 with bpy 5.3.1)
cd "$(dirname "$0")"; s=$1; shift; mkdir -p ../work; log=../work/${s%.py}-$1.log
if command -v blender >/dev/null; then blender -b --factory-startup -t 4 --python-exit-code 1 -P $s -- "$@" >$log 2>&1; else python3 $s -- "$@" >$log 2>&1; fi; r=$?
grep -E 'Error|Traceback|File "|RESULT' $log | tail -${LINES_:-40}; exit $r
