#!/bin/sh
# Runs one script in Blender in the background: ./source/run.sh script.py args. The full output is in work/run-<script>-<number>.log.
cd "$(dirname "$0")"
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; mkdir -p ../work; p=$1; shift; LOG=../work/run-$(basename "$p" .py)-$$.log
"$B" -b -noaudio --python-exit-code 1 -P "$p" -- "$@" > "$LOG" 2>&1; r=$?
grep -v -E '^(Fra:|Read blend|Blender 5|Info: |$)|Saved:|glTF|INFO|HIPEW|Read blend' "$LOG"; exit $r
