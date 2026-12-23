#!/bin/zsh
# Shared Mac: at most two Blender jobs at once, three threads, low priority, 3 GB kept free. Usage: ./b.sh script.py args
free_gb() { vm_stat | awk '/page size/{p=$8} /(Pages (free|purgeable)|File-backed pages)/{gsub("\\.","",$NF); n+=$NF} END{printf "%d", n*p/1073741824}'; }
cd "${0:A:h}"; script=$1; shift; lock=../work/.slot; mkdir -p ../work; t=0
until mkdir $lock 2>/dev/null; do sleep .5; ((t++ > 3600)) && rmdir $lock; done      # one of ours looks for a slot at a time
trap 'rmdir $lock 2>/dev/null; kill $j 2>/dev/null; exit 130' INT TERM
until [[ $(pgrep -ix blender | wc -l) -lt 2 && $(free_gb) -ge 3 ]]; do sleep .1; done
nice -n 15 blender -b --factory-startup -t 3 --python-exit-code 1 -P $script -- "$@" & j=$!; sleep 1; rmdir $lock; wait $j
