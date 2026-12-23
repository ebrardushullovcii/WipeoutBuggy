#!/bin/bash
# bash blender.sh <free MB> script.py [args]   runs one script, the log goes to work/<script>.log
# On a PC with a shared line for heavy jobs, set TURN to its script. BLENDER is the program, if it's not on the path.
cd "$(dirname "$0")"; mkdir -p work; need=$1; s=$2; shift 2; log=work/$(basename "$s" .py)${LOG:+-$LOG}.log
${TURN:+bash "$TURN" blender $need} "${BLENDER:-blender}" -b --factory-startup -noaudio -t 6 --python-exit-code 1 -P "$s" -- "$@" > "$log" 2>&1; r=$?
grep -E "Error|error|Traceback|Saved|line [0-9]|FAIL|ok  |RESULT" "$log" | grep -v Deprec | tail -${N:-25}; exit $r
