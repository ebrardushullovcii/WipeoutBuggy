#!/bin/sh
# ./run.sh script.py args   One Blender script, printing only its results. On the shared Windows PC use the line for heavy jobs instead (see README).
cd "$(dirname "$0")" && ${BLENDER:-blender} -b --factory-startup -noaudio -t 6 --python-exit-code 1 -P "$1" -- $(shift; echo "$@") 2>&1 | grep -E 'Error|Traceback|File "|RESULT'
