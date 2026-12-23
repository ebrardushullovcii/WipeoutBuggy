#!/bin/sh
# One Blender at a time on the shared PC, with enough free memory, and never while the game is open.
#   sh source/run.sh [file.blend] script.py [args]     from map-coast. NEED is the free memory in MB it waits for.
# If the game starts during a job, the job stops and starts over once the game is closed.
cd "$(dirname "$0")/.."
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; NEED=${NEED:-4200}; mkdir -p work
F=; case $1 in *.blend) F=$1; shift;; esac
P=$1; shift; LOG=work/run-$(basename "$P" .py)${TAG:+-$TAG}.log
game() { tasklist //NH //FI "IMAGENAME eq WipeoutBuggy*" 2>/dev/null | grep -qi '^WipeoutBuggy'; }
while :; do
  while :; do
    s=$(powershell -NoProfile -Command "\$f=[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024); \$b=@(Get-Process blender -ErrorAction SilentlyContinue).Count; \$g=@(Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue).Count; \"\$f \$b \$g\"" | tr -d '\r')
    [ "${s%% *}" -ge "$NEED" ] && [ "${s#* }" = "0 0" ] && break
    echo "waiting (free MB, blenders, game): $s"; sleep 12
  done
  "$B" -b ${F:+"$F"} -noaudio -t 6 --python-exit-code 1 -P "$P" -- "$@" > "$LOG" 2>&1 & j=$!; again=0
  while kill -0 $j 2>/dev/null; do sleep 2; if game; then echo "game started, stopping this job until it closes"; kill $j; again=1; break; fi; done
  wait $j; r=$?; [ $again = 1 ] && continue
  grep -v -E '^(Fra:|Read blend|Blender 5|Info: |$)|Saved:|HIPEW|\| (Sample|Mem)' "$LOG" | tail -${TAIL:-60}; exit $r
done
