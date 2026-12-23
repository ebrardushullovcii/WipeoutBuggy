#!/bin/zsh
# Runs one Blender job and prints its short report: ./source/run.sh script.py [args]
# HEAVY can hold a command to put in front, for example a queue on a shared machine
cd "${0:a:h}/.."; mkdir -p work; S=$1; shift; L=work/run-${TAG:-x}-${${S:t}%.py}.log
${=HEAVY} ${BLENDER:-blender} -b --factory-startup -t 3 --python-exit-code 1 -P source/$S -- "$@" > $L 2>&1; R=$?
grep -E '^(OUT|WARN|Error|Traceback|  File|[A-Za-z]*Error)' $L | grep -v '^Error.*Domain' | tail -60; exit $R
