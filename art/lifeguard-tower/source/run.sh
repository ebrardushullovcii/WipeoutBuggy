#!/bin/sh
# sh run.sh "short name" script.py [args]   Settings go in front as variables. HEAVY="path/to/heavy --gpu" uses a shared line for heavy jobs
cd "$(dirname "$0")"; mkdir -p work; n="$1"; f="$2"; shift 2; l="work/$(echo "$n" | tr ' ' '-').log"
${HEAVY:+$HEAVY --name "$n"} blender -b --factory-startup -noaudio --python-exit-code 1 -P "$f" -- "$@" > "$l" 2>&1; r=$?
grep -E "Error|error|Traceback|line [0-9]|OUT" "$l" | tail -15; [ $r = 0 ] || echo "exit $r"; exit $r
