#!/bin/sh
# One Blender at a time, at idle priority, with enough free memory, and never while the game is being played: ./run.sh script.py args
# If the game starts during a job, the job is stopped and starts over once the game is closed.
cd "$(dirname "$0")"
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; NEED=${NEED:-2600}; LOG=../work/run.log; mkdir -p ../work
game() { tasklist //NH //FI "IMAGENAME eq WipeoutBuggy*" 2>/dev/null | grep -qi '^WipeoutBuggy'; }
p=$1; shift
while :; do
  while :; do
    s=$(powershell -NoProfile -Command "\$f=[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024); \$b=@(Get-Process blender -ErrorAction SilentlyContinue).Count; \$g=@(Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue).Count; \"\$f \$b \$g\"" | tr -d '\r'); set -- "$@"
    f=${s%% *}; [ "$f" -ge "$NEED" ] && [ "${s#* }" = "0 0" ] && break
    echo "waiting (free MB, blenders, game): $s"; sleep 15
  done
  "$B" -b -t 1 -noaudio --python-exit-code 1 --python-expr "import ctypes as c; k=c.windll.kernel32; assert k.SetPriorityClass(c.c_void_p(-1),64) and k.GetPriorityClass(c.c_void_p(-1))==64" -P "$p" -- "$@" > "$LOG" 2>&1 & j=$!; again=0
  while kill -0 $j 2>/dev/null; do sleep 2; if game; then echo "game started, stopping this job until it closes"; kill $j; again=1; break; fi; done
  wait $j; r=$?; [ $again = 1 ] && continue
  grep -v -E '^(Fra:|Read blend|Blender 5|Info: |$)|Saved:|glTF|INFO|HIPEW|Read blend' "$LOG"; exit $r
done
