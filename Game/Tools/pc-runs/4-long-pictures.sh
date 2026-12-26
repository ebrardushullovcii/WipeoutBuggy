#!/bin/bash
# Point 4 of PC-RUNS: do two races and the dam's finale go on calmly when the game stops for a quarter of a second every second (PR 500)?
# Needs a packaged Development build in WB_GAME with PR 500 in it. About 16 minutes: each of the three once as it is and once with -TryLongPictures=2.
# At the game's own pace and at normal priority, because a long picture is real time and a starved game would make its own.
#
# It passes when:
#   - both races are finished both ways, and the robot's time with long pictures is at most 5% longer than without.
#     Without the repair the simulation had 12 to 15% longer, with it about 1%
#   - it falls, gets stuck or wipes out at most twice more often with them
#   - the dam's finale test says the same with long pictures as without
#   - the owner's files are the same afterwards
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
# Before it waits in the line: is there anything to test with?
game_exe "$WB_GAME" > /dev/null || { echo "FAILED: no Development build to test with: set WB_GAME"; exit 1; }
[ -n "$WB_LINE" ] && [ -z "${WB_INSIDE:-}" ] && export PRIO=0
through_line unreal 4000 "$0" "$@"
begin long-pictures 40
EXE=$(game_exe "$WB_GAME") || finish 1 "no Development build to test with: set WB_GAME"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
bad=0

race() { # <track> <tag> <options...>
  local track=$1 tag=$2; shift 2
  start_game "$OUT/$tag.log" "$EXE" "/Game/Maps/$track" -RaceTest=1 -RacePlayer=good -RaceSeed=1 "-RaceTag=$tag" "$@"
  wait_end 420 || say "$tag: not over after 7 minutes, stopped"
  cp "$SAVED/RaceTests/$tag.json" "$OUT/" 2>/dev/null || say "$tag: no report"
}
for track in AbandonShip FinalBoardingCall; do
  race $track "$track-plain"
  race $track "$track-long" -TryLongPictures=2
  "$PY" -B "$(win "$HERE/race_pair.py")" "$track" "$(win "$OUT/$track-plain.json")" "$(win "$OUT/$track-long.json")" | tee -a "$OUT/result.txt"; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
  say "  long pictures the game made on purpose in that race: $(grep -c 'Made on purpose' "$OUT/$track-long.log")"
done

finale() { # <tag> <options...>
  local tag=$1; shift
  start_game "$OUT/$tag.log" "$EXE" /Game/Maps/Dam -MenuTest=finale "-MenuTag=$tag" "$@"
  wait_end 600 || say "$tag: not over after 10 minutes, stopped"
  grep -h "MENU:" "$OUT/$tag.log" | sed 's/^\[[^]]*\]\[[^]]*\]//; s/^LogTemp: Display: //' | tr -d '\r' > "$OUT/$tag.txt"
}
# WB_SKIP_FINALE=1 leaves the finale out when there isn't time for it. Then the script says so and doesn't pass.
if [ -n "${WB_SKIP_FINALE:-}" ]; then say "the dam's finale: NOT DONE, left out for time"; bad=1; else
finale finale-plain
finale finale-long -TryLongPictures=2
P=$(grep "stops ok" "$OUT/finale-plain.txt" | tail -1); L=$(grep "stops ok" "$OUT/finale-long.txt" | tail -1)
say "the dam's finale as it is:        ${P:-no result}"
say "the dam's finale, long pictures:  ${L:-no result}"
if [ -n "$L" ] && [ "$(grep -c FAILED "$OUT/finale-long.txt")" -le "$(grep -c FAILED "$OUT/finale-plain.txt")" ]; then :; else say "the finale goes worse with long pictures:"; grep FAILED "$OUT/finale-long.txt" | head -8 >> "$OUT/result.txt"; bad=1; fi
[ -n "$P" ] || bad=1
fi

for f in "$OUT"/*.log; do e=$(errors_in "$f"); [ "$e" = 0 ] || { say "$(basename "$f"): $e errors"; bad=1; }; done
guard_after || bad=1
finish $bad "long pictures in two races and the finale, see $NAME/result.txt"
