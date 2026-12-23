#!/bin/sh
# usage: VAR=... ./render.sh script.py
cd "$(dirname "$0")"; mkdir -p work
"${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b -t 6 --python-exit-code 1 -P "$1" > "work/$(basename $1 .py)$P$T$VIEWS.log" 2>&1; r=$?
grep -E "Error|error|Traceback|Saved|line " "work/$(basename $1 .py)$P$T$VIEWS.log" | grep -v Deprec | tail -${N:-15}; exit $r
