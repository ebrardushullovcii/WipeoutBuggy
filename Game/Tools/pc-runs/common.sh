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
finish() {
  [ -n "${WATCH_PID:-}" ] && kill "$WATCH_PID" 2>/dev/null
  if [ -n "${WB_NEED_QUIET:-}" ] && [ -n "${CURSOR_WAS:-}" ] && [ "$(cursor_at)" != "$CURSOR_WAS" ]; then
    say "NOT QUIET: the cursor moved while this ran, so somebody used the PC and its numbers don't count"; exit 7
  fi
  if [ "$1" = 0 ]; then say "PASSED: $2"; else say "FAILED: $2"; fi; exit "$1"
}

# Where the mouse cursor is. A person at the PC moves it. Programs that send a key now and then don't, so "last input" says nothing here.
cursor_at() { powershell -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -w "$HERE/cursor.ps1")" 2>/dev/null | tr -d '\r' | tail -1; }

# begin <name> <minutes>: a fresh folder for this run's results, and a hard limit. It counts from here, so not the wait in the PC's line.
# When the minutes are over, the game and the script are stopped whatever they were doing, so the line can never stand still behind one of these.
begin() {
  NAME=$1; OUT=$WB_OUT/$NAME; rm -rf "${OUT:?}"; mkdir -p "$OUT"; SAVED=$OUT/user/Saved
  echo "$NAME, $(date '+%d %B %H:%M:%S'), scripts at $(git -C "$REPO" log --oneline -1 2>/dev/null | cut -c1-9), at most ${2:?begin needs a limit in minutes} minutes" > "$OUT/result.txt"
  # WB_NEED_QUIET=20: a run whose numbers only count on a PC that nobody uses. It watches the cursor for so many seconds first and leaves at once
  # if it moved, so it doesn't hold its place in the line. It says at the end when the cursor stands somewhere else than at the beginning.
  if [ -n "${WB_NEED_QUIET:-}" ]; then
    local was; was=$(cursor_at); sleep "$WB_NEED_QUIET"; CURSOR_WAS=$(cursor_at)
    [ "$was" = "$CURSOR_WAS" ] || { echo "NOT QUIET: the cursor moved in the last $WB_NEED_QUIET s, so somebody is at the PC. Nothing was started" | tee -a "$OUT/result.txt"; exit 7; }
    echo "the cursor stood still for $WB_NEED_QUIET s when this began" >> "$OUT/result.txt"
  fi
  local me=$$ limit=$2 secs=${WB_LIMIT_SECONDS:-$(($2 * 60))}
  ( t=0; while [ $t -lt $secs ]; do sleep 5; t=$((t + 5)); done
    # The script first, so it can't go on to its next step when its game disappears. Then the game.
    kill -9 $me 2>/dev/null
    w=$(cat "$OUT/game.pid" 2>/dev/null); win_kill "$w"
    [ -n "$w" ] && [ "$w" != 0 ] && powershell -NoProfile -Command "Stop-Process -Id $w -Force -ErrorAction SilentlyContinue" > /dev/null 2>&1
    echo "FAILED: stopped after $limit minutes, its limit. What it had until then is above" | tee -a "$OUT/result.txt" ) &
  WATCH_PID=$!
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
# -UserDir= is always there too: settings, results, logs and crashes of this start go into the test's own folder (SAVED), never into the package
# and never, as a Shipping build would, into the owner's save folder. USER_DIR names another folder for it.
start_game() {
  local log=$1 exe=$2; shift 2
  [ -n "${WB_STOP_FILE:-}" ] && [ -e "$WB_STOP_FILE" ] && finish 1 "stopped, the time for it was over"
  mkdir -p "${USER_DIR:-$OUT/user}"
  pushd "$(dirname "$exe")" > /dev/null
  "$exe" -unattended -nosplash -nosound -RenderOffscreen -windowed -ResX=${RES_X:-1920} -ResY=${RES_Y:-1080} "-UserDir=$(win "${USER_DIR:-$OUT/user}")/" "$@" "-abslog=$(win "$log")" > /dev/null 2>&1 &
  GAME_PID=$!; popd > /dev/null
  STARTED="${STARTED:-0},$(cat /proc/$GAME_PID/winpid 2>/dev/null || echo 0)"
  cat /proc/$GAME_PID/winpid > "$OUT/game.pid" 2>/dev/null
}
# wait_for <file> <words> <seconds>: until a line with the words is in the file, the game has closed, or the time is up. 0 when the words came.
wait_for() {
  local t=0; while [ $t -lt "$3" ]; do grep -q "$2" "$1" 2>/dev/null && return 0; kill -0 "$GAME_PID" 2>/dev/null || { grep -q "$2" "$1" 2>/dev/null; return $?; }; sleep 2; t=$((t + 2)); done; return 1
}
# Stops what this script started, with everything that started itself, and makes sure it is gone before it waits for it.
# Windows' own programs get their options with one slash and MSYS_NO_PATHCONV=1, or Git Bash turns the options into paths, or leaves two slashes that the program refuses.
win_kill() { [ -n "$1" ] && [ "$1" != 0 ] && MSYS_NO_PATHCONV=1 taskkill /T /F /PID "$1" > /dev/null 2>&1; }
stop_game() {
  [ -n "${GAME_PID:-}" ] || return 0
  local w t=0; w=$(cat /proc/$GAME_PID/winpid 2>/dev/null)
  if kill -0 "$GAME_PID" 2>/dev/null; then
    win_kill "$w"
    while kill -0 "$GAME_PID" 2>/dev/null && [ $t -lt 15 ]; do sleep 1; t=$((t + 1)); done
    # The second way, should the first not have worked.
    if kill -0 "$GAME_PID" 2>/dev/null; then kill -9 "$GAME_PID" 2>/dev/null; t=0; while kill -0 "$GAME_PID" 2>/dev/null && [ $t -lt 15 ]; do sleep 1; t=$((t + 1)); done; fi
    if kill -0 "$GAME_PID" 2>/dev/null; then say "THE GAME COULDN'T BE STOPPED (Windows process $w). Nothing waits for it"; GAME_PID=; return 1; fi
  fi
  wait "$GAME_PID" 2>/dev/null; GAME_PID=; echo 0 > "$OUT/game.pid"; return 0
}
# wait_end <seconds>: until the game closed by itself. Stops it when the time is up, and says so with 1.
# What the game ended with is in GAME_CODE. A test of the menus ends with 0 when every stop was good.
wait_end() { local t=0; GAME_CODE=; while kill -0 "$GAME_PID" 2>/dev/null; do [ $t -ge "$1" ] && { stop_game; return 1; }; sleep 2; t=$((t + 2)); done; wait "$GAME_PID" 2>/dev/null; GAME_CODE=$?; return 0; }
# menu_test <name> <seconds> <options...>: one test of the menus on the coast, to its end. 0 when it ended by itself and every stop was good.
# A Development build says so in its log. A Shipping build writes no log, so there only what it ended with counts.
menu_test() {
  local n=$1 secs=$2; shift 2
  start_game "$OUT/$n.log" "$EXE" /Game/Maps/Coast "$@"
  wait_end "$secs" || { say "$n: not over after $((secs / 60)) minutes, stopped"; return 1; }
  local said; said=$(grep -h "MENU: ALL GOOD\|MENU: FAILED" "$OUT/$n.log" 2>/dev/null | sed 's/.*MENU: //' | tr -d '\r' | tail -1)
  say "$n: ${said:-no verdict in a log}, ended with $GAME_CODE"
  grep -h "MENU: .*FAILED\|MENU: FAILED" "$OUT/$n.log" 2>/dev/null | sed 's/.*MENU: //' | tr -d '\r' | head -6 | sed 's/^/   /' >> "$OUT/result.txt"
  [ "$GAME_CODE" = 0 ] && { [ -z "$said" ] || [ "${said#ALL GOOD}" != "$said" ]; }
}

# The owner's own files: his save folder, his picture settings in the copy he plays, and what lies on his desktop. Looked at before and after, never written.
guard() { "$PY" -B "$(win "$HERE/guard.py")" "$1" "$(win "$OUT/owner-$2.json")" "$(win "$WB_OWNER_GAME")"; }
guard_before() { guard look before >> "$OUT/result.txt" || finish 1 "couldn't look at the owner's files before the test, so nothing was started"; }
# 0 when every file is the same, byte for byte.
guard_after() { guard look after > /dev/null; "$PY" -B "$(win "$HERE/guard.py")" compare "$(win "$OUT/owner-before.json")" "$(win "$OUT/owner-after.json")" | tee -a "$OUT/result.txt"; return "${PIPESTATUS[0]}"; }

errors_in() { grep -c 'Error: \|Ensure condition\|Assertion failed\|Fatal error' "$1" 2>/dev/null; }
