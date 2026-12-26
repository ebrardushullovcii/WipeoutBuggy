#!/bin/bash
# The check before the others: can these scripts start the real game without a window, see what it writes, stop it, and is it really gone?
# Needs a packaged build in WB_GAME. About a minute: one start of the game.
# It passes when the game got to its title, was gone within seconds of being stopped, and the owner's files are the same afterwards.
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
game_exe "$WB_GAME" > /dev/null || { echo "FAILED: no build to test with: set WB_GAME"; exit 1; }
through_line unreal 3300 "$0" "$@"
begin start-stop 5
EXE=$(game_exe "$WB_GAME") || finish 1 "no build to test with: set WB_GAME"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
bad=0; mkdir -p "$OUT/profile"
from_here() { powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { \$_.ExecutablePath -eq '$(cygpath -w "$EXE")' } | Measure-Object).Count" | tr -d '\r'; }
s=$SECONDS
start_game "$OUT/start.log" "$EXE" "-ProfileDir=$(win "$OUT/profile")"
wait_for "$OUT/start.log" "Engine is initialized" 180 && say "the game got to its title after $((SECONDS - s)) s" || { say "the game didn't get to its title within 3 minutes"; bad=1; }
say "games running from this build: $(from_here)"
s=$SECONDS; stop_game || bad=1
say "stopping took $((SECONDS - s)) s, games running from this build afterwards: $(from_here)"
[ "$(from_here)" = 0 ] || { say "THE GAME IS STILL RUNNING"; bad=1; }
guard_after || bad=1
finish $bad "start and stop, see $NAME/result.txt"
