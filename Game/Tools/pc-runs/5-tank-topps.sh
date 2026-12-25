#!/bin/bash
# Point 5 of PC-RUNS: Tank Topps' six start files once more, in a game that also says what his team did (PR 502).
# Needs a packaged Development build in WB_GAME with PR 502 in it, and WB_START_FILES: the folder with "moments" (23-00001 to 23-00006) and "data".
# About 7 minutes: one start of the game, six rounds of 100 seconds at twice their speed. The car stands still.
#
# It passes when all six rounds end "time is up", the log has no error, every round's report has the team's numbers
# (shirts, hits, beaten, seconds in reach), and the owner's files are the same afterwards.
# The damage is written beside what the same start files gave on 25 December. The same start file played the same round then, to the last digit.
# The report for the simulation's side is topps-2.json:  python3 harness/harness.py real <scenario> --results topps-2.json
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
# Before it waits in the line: is there anything to test with?
game_exe "$WB_GAME" > /dev/null || { echo "FAILED: no Development build to test with: set WB_GAME"; exit 1; }
[ -d "$WB_START_FILES/moments" ] && [ -d "$WB_START_FILES/data" ] || { echo "FAILED: no start files: WB_START_FILES needs a folder with moments and data"; exit 1; }
through_line unreal 3300 "$0" "$@"
begin tank-topps
EXE=$(game_exe "$WB_GAME") || finish 1 "no Development build to test with: set WB_GAME"
[ -d "$WB_START_FILES/moments" ] && [ -d "$WB_START_FILES/data" ] || finish 1 "no start files: WB_START_FILES needs a folder with moments and data"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
SAVED=$(dirname "$(dirname "$(dirname "$EXE")")")/Saved
bad=0

# The start files' tables, as they came. A table the game has got since and they lack is added from this repo, and every table that differs is named.
cp -r "$WB_START_FILES/moments" "$WB_START_FILES/data" "$OUT/"
for f in "$REPO"/data/*.csv; do
  n=$(basename "$f")
  if [ ! -f "$OUT/data/$n" ]; then cp "$f" "$OUT/data/"; say "added a table the start files don't have: $n"
  elif ! diff -q <(tr -d '\r' < "$f") <(tr -d '\r' < "$OUT/data/$n") > /dev/null; then say "differs from this repo's table: $n"; fi
done
say "start files: $(ls "$OUT/moments" | wc -l | tr -d ' ')"

rm -f "$SAVED/RoundTests/topps-2.json"
RES_X=640 RES_Y=360 start_game "$OUT/topps-2.log" "$EXE" /Game/Maps/Coast -benchmark -UseFixedTimeStep -FPS=60 -RoundTest=idle -RoundSeconds=100 "-RoundFrom=$(win "$OUT/moments")" "-DataDir=$(win "$OUT/data")" -MomentView=above -RoundMoments -RoundTag=topps-2
wait_end 1200 || { say "not over after 20 minutes, stopped"; bad=1; }
cp "$SAVED/RoundTests/topps-2.json" "$OUT/" 2>/dev/null || { say "no report"; bad=1; }
"$PY" -B "$(win "$HERE/topps.py")" "$(win "$OUT/topps-2.json")" | tee -a "$OUT/result.txt"; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
e=$(errors_in "$OUT/topps-2.log"); [ "$e" = 0 ] || { say "$e errors in the log"; grep -h 'Error: \|Ensure condition' "$OUT/topps-2.log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-200 | sort | uniq -c | head -5 >> "$OUT/result.txt"; bad=1; }
guard_after || bad=1
finish $bad "Tank Topps on six seeds, see $NAME/result.txt and $NAME/topps-2.json"
