#!/bin/zsh
# One Blender job at low priority. Waits while two others run or less than 3 GB of memory is available.
# ./source/run.sh script.py [args]
cd "${0:a:h}/.."; mkdir -p work; S=$1; shift
free_gb() {
  if [[ $(uname) == Darwin ]]; then vm_stat | awk '/page size/{p=$8} /Pages (free|inactive|speculative|purgeable)/{gsub("[.]","",$NF);n+=$NF} END{printf "%d",n*p/1e8}'
  else awk '/MemAvailable/{printf "%d",$2/1e5}' /proc/meminfo; fi }
jobs_n() { ps ax -o command= | grep -E '[B]lender.*(-b|--background) ' | grep -v grep | grep -vc zsh }
sleep $((RANDOM % 3)); T=0
while (( $(jobs_n) >= 2 || $(free_gb) < 30 )); do (( T % 60 == 0 )) && echo "waiting: $(jobs_n) jobs, $(free_gb) x 0.1 GB"; sleep 2; T=$((T+2)); done
nice -n 15 ${BLENDER:-blender} -b --factory-startup -t 3 --python-exit-code 1 -P source/$S -- "$@" > work/run-${TAG:-x}-${${S:t}%.py}.log 2>&1; R=$?
grep -E '^(OUT|WARN|Error|Traceback|  File|[A-Za-z]*Error)' work/run-${TAG:-x}-${${S:t}%.py}.log | tail -40; exit $R
