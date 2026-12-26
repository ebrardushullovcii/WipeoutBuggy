#!/bin/bash
# Point 11 of PC-RUNS: does the game keep more and more memory over a long session? The run from docs/findings/before-friends-play.md:
# three maps and one race opened one after the other, ten laps, with what is in memory noted at each visit.
# Needs a packaged Development build in WB_GAME. About 15 minutes: one start of the game.
#
# It passes when all forty visits are in the report, the numbers of objects and components of each map are no higher on the last lap than on the second,
# and the memory in use doesn't climb by more than 20 MB a lap. The 20 MB are that document's first guess, not a measured limit.
# It opens levels and plays nothing, so it says nothing about what a played round leaves behind.
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
game_exe "$WB_GAME" > /dev/null || { echo "FAILED: no Development build to test with: set WB_GAME"; exit 1; }
through_line unreal 4000 "$0" "$@"
begin memory 40
EXE=$(game_exe "$WB_GAME") || finish 1 "no Development build to test with: set WB_GAME"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
bad=0; mkdir -p "$OUT/profile"
LAP=Coast+Redwater+Dam+DownTheDrain; LIST=$LAP; for i in 2 3 4 5 6 7 8 9 10; do LIST=$LIST+$LAP; done
start_game "$OUT/growth.log" "$EXE" -LoadHow=2 -LoadTag=growth "-ProfileDir=$(win "$OUT/profile")" "-LoadTest=$LIST"
wait_end 1800 || { say "not over after 30 minutes, stopped"; bad=1; }
cp "$SAVED/LoadTests/growth.json" "$OUT/" 2>/dev/null || { say "no report"; bad=1; }
"$PY" -B "$(win "$HERE/memory.py")" "$(win "$OUT/growth.json")" 10 | tee -a "$OUT/result.txt"; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
e=$(errors_in "$OUT/growth.log"); [ "$e" = 0 ] || { say "$e errors in the log"; bad=1; }
guard_after || bad=1
finish $bad "memory over ten laps, see $NAME/result.txt"
