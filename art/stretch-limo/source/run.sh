#!/bin/sh
# ./run.sh script.py args   One Blender script, printing only its results. BLENDER can be Blender itself, or a Python that has bpy.
cd "$(dirname "$0")" && s=$1 && shift
case "${BLENDER:-blender}" in *python*) "$BLENDER" -B "$s" -- "$@" ;; *) "${BLENDER:-blender}" -b --factory-startup -noaudio --python-exit-code 1 -P "$s" -- "$@" ;; esac 2>&1 | grep -E 'Error|Traceback|File "|RESULT'
