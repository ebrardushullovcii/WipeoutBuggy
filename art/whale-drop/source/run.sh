#!/bin/sh
# Runs one script in Blender in the background: ./source/run.sh script.py args. The full output is in work/run.log.
cd "$(dirname "$0")"
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; LOG=../work/run.log; mkdir -p ../work; p=$1; shift
"$B" -b -noaudio --python-exit-code 1 -P "$p" -- "$@" > "$LOG" 2>&1; r=$?
grep -v -E '^(Fra:|Read blend|Blender 5|Info: |$)|Saved:|glTF|INFO|HIPEW|Read blend' "$LOG"; exit $r
