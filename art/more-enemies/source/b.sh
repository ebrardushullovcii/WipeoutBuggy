#!/bin/zsh
# Shared Mac: at most two Blender jobs at once, three threads, low priority, 3 GB kept free. Usage: ./b.sh script.py args
free_gb() { vm_stat | awk '/page size/{p=$8} /(Pages (free|purgeable)|File-backed pages)/{gsub("\\.","",$NF); n+=$NF} END{printf "%d", n*p/1073741824}'; }
while [[ $(pgrep -ix blender | wc -l) -ge 2 || $(free_gb) -lt 3 ]]; do sleep 4; done
cd "${0:A:h}"; script=$1; shift
exec nice -n 15 blender -b --factory-startup -t 3 --python-exit-code 1 -P $script -- "$@"
