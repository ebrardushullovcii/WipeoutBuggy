# Shared by the scripts in this folder. See README.md. Git Bash on Windows.
#
# Where things are on this PC comes from the environment, or from notes/local.sh beside this file, which Git ignores:
#   WB_GAME           the folder "Windows" of a packaged Development build to test with. NEVER the one the owner plays
#   WB_GAME_SHIPPING  the folder "Windows" of a packaged Shipping build, for 6-problem-report.sh
#   WB_OWNER_GAME     the folder "Windows" of the version the owner plays. Only looked at: its settings are compared before and after
#   WB_LINE           the PC's line for heavy jobs (turn.sh). Without it, things start right away
#   WB_OUT            where results go. Default: Game/Saved/PcRuns
#   WB_START_FILES    for 5-tank-topps.sh: the folder with "moments" and "data"
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
[ -f "$HERE/notes/local.sh" ] && . "$HERE/notes/local.sh"
: "${WB_OUT:=$REPO/Game/Saved/PcRuns}" "${WB_GAME:=}" "${WB_GAME_SHIPPING:=}" "${WB_OWNER_GAME:=}" "${WB_LINE:=}" "${WB_START_FILES:=}"
export MSYS_NO_PATHCONV=1
PY=$(command -v python || command -v python3)

win() { cygpath -m "$1"; }
say() { echo "$*" | tee -a "$OUT/result.txt"; }
# The last line of result.txt is the answer.
finish() { if [ "$1" = 0 ]; then say "PASSED: $2"; else say "FAILED: $2"; fi; exit "$1"; }

# begin <name>: a fresh folder for this run's results.
begin() {
  NAME=$1; OUT=$WB_OUT/$NAME; rm -rf "${OUT:?}"; mkdir -p "$OUT"
  echo "$NAME, $(date '+%d %B %H:%M:%S'), scripts at $(git -C "$REPO" log --oneline -1 2>/dev/null | cut -c1-9)" > "$OUT/result.txt"
}

# The whole script runs as one job in the PC's line, so it starts nothing while the owner plays and waits its turn. $1 kind, $2 MB, then the script and its arguments.
through_line() {
  local kind=$1 mb=$2; shift 2
  if [ -n "$WB_LINE" ] && [ -z "${WB_INSIDE:-}" ]; then WB_INSIDE=1 exec bash "$WB_LINE" "$kind" "$mb" bash "$@"; fi
}

# Every program called WipeoutBuggy* that this script didn't start: the owner playing, or somebody else's test.
others_playing() {
  powershell -NoProfile -Command "\$mine = @(${STARTED:-0}); (Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'WipeoutBuggy*.exe' -and \$mine -notcontains \$_.ProcessId -and \$_.CommandLine -notmatch '-unattended' } | Measure-Object).Count" 2>/dev/null | tr -d '\r'
}

# game_exe <folder Windows>: the program in it. Refuses the owner's own copy.
game_exe() {
  local w; w=$(cd "$1" 2>/dev/null && pwd) || { echo "no such folder: $1" >&2; return 1; }
  if [ -n "$WB_OWNER_GAME" ] && [ "$w" = "$(cd "$WB_OWNER_GAME" 2>/dev/null && pwd)" ]; then echo "that is the copy the owner plays. Tests never run from it" >&2; return 1; fi
  local e; e=$(ls "$w"/WipeoutBuggy/Binaries/Win64/WipeoutBuggy*.exe 2>/dev/null | grep -v -i "crash\|cmd" | head -1)
  [ -n "$e" ] || e=$(ls "$w"/WipeoutBuggy*.exe 2>/dev/null | head -1)
  [ -n "$e" ] || { echo "no WipeoutBuggy program in $w" >&2; return 1; }
  echo "$e"
}

# start_game <log> <exe> <options...>: starts it without a window and remembers its number in GAME_PID. -unattended is always there, so the line doesn't take it for somebody playing.
start_game() {
  local log=$1 exe=$2; shift 2
  "$exe" -unattended -nosplash -nosound -RenderOffscreen -windowed -ResX=${RES_X:-1920} -ResY=${RES_Y:-1080} "$@" "-abslog=$(win "$log")" > /dev/null 2>&1 &
  GAME_PID=$!; STARTED="${STARTED:-0},$(cat /proc/$GAME_PID/winpid 2>/dev/null || echo 0)"
}
# wait_for <file> <words> <seconds>: until a line with the words is in the file, the game has closed, or the time is up. 0 when the words came.
wait_for() {
  local t=0; while [ $t -lt "$3" ]; do grep -q "$2" "$1" 2>/dev/null && return 0; kill -0 "$GAME_PID" 2>/dev/null || { grep -q "$2" "$1" 2>/dev/null; return $?; }; sleep 2; t=$((t + 2)); done; return 1
}
# Only what this script started, with everything it started itself.
stop_game() { [ -n "${GAME_PID:-}" ] && kill -0 "$GAME_PID" 2>/dev/null && taskkill //T //F //PID "$(cat /proc/$GAME_PID/winpid)" > /dev/null 2>&1; wait "$GAME_PID" 2>/dev/null; GAME_PID=; return 0; }
# wait_end <seconds>: until the game closed by itself. Stops it when the time is up, and says so with 1.
wait_end() { local t=0; while kill -0 "$GAME_PID" 2>/dev/null; do [ $t -ge "$1" ] && { stop_game; return 1; }; sleep 2; t=$((t + 2)); done; wait "$GAME_PID" 2>/dev/null; return 0; }

# The owner's own files: his save folder, his picture settings in the copy he plays, and what lies on his desktop. Looked at before and after, never written.
guard() { "$PY" -B "$(win "$HERE/guard.py")" "$1" "$(win "$OUT/owner-$2.json")" "$(win "$WB_OWNER_GAME")"; }
guard_before() { guard look before >> "$OUT/result.txt" || finish 1 "couldn't look at the owner's files before the test, so nothing was started"; }
# 0 when every file is the same, byte for byte.
guard_after() { guard look after > /dev/null; "$PY" -B "$(win "$HERE/guard.py")" compare "$(win "$OUT/owner-before.json")" "$(win "$OUT/owner-after.json")" | tee -a "$OUT/result.txt"; return "${PIPESTATUS[0]}"; }

errors_in() { grep -c 'Error: \|Ensure condition\|Assertion failed\|Fatal error' "$1" 2>/dev/null; }
