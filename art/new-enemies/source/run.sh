#!/bin/zsh
# Runs one Blender script, never two at once. If the machine has a shared line for heavy jobs (a command called `heavy`), it queues there.
# ./run.sh script.py args    (on Windows: blender -b --factory-startup -P script.py -- args)
cd "${0:A:h}"; script=$1; shift; mkdir -p ../work; n=${script:t:r}; log=../work/$n${1:+-${1:t:r}}.log
if [[ -z $ENEMIES_LOCKED ]] && command -v lockf >/dev/null; then ENEMIES_LOCKED=1 exec lockf -k ../work/one.lock "$0" "${script:t}" "$@"; fi
line=(); q=$(command -v heavy || print ~/.local/bin/heavy)
gpu=(); case $n in draft|icon) gpu=();;  esac; [[ ${@[-1]:-} == scene ]] && gpu=()
[[ -x $q ]] && line=($q $gpu --name "new-enemies $n ${1:-}")
time_=(); [[ $OSTYPE == darwin* ]] && time_=(/usr/bin/time -l)
# a guard: over 3 GB, and the job ends itself. It only looks at the Blender that runs in this folder
( sleep 1; while true; do sleep 1; for p in $(pgrep -x Blender); do [[ $(lsof -a -p $p -d cwd -Fn 2>/dev/null | tail -1) == n$PWD ]] || continue
  m=$(top -l 1 -pid $p -stats mem 2>/dev/null | tail -1 | tr -d ' +-'); g=0; case $m in *G) g=$(( ${m%G} * 1000 ));; *M) g=${m%M};; esac
  (( g > 3000 )) && { print "RESULT STOPPED at $m, more than 3 GB" >> $log.guard; kill $p; }; done; done ) & guard=$!; : > $log.guard
$line $time_ blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P $script -- "$@" > $log 2>&1; r=$?; kill $guard 2>/dev/null; cat $log.guard >> $log; rm -f $log.guard
grep -E 'Error|error:|Traceback|File "|line [0-9]+|RESULT|Saved' $log | grep -v -E 'INFO|bpy.rna' | tail -${LINES_:-40}
awk '/peak memory footprint/{printf "MEMORY %.1f GB\n",$1/1e9}' $log; exit $r
