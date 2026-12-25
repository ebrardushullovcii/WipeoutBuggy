#!/bin/bash
# Point 6 of PC-RUNS: the problem report a friend sends (PR 495), in a real Shipping build: F3, a crash, F3 after the crash, and F3 twice quickly.
# Needs a packaged SHIPPING build in WB_GAME_SHIPPING. About 8 minutes: four starts of the game.
#
# A Shipping build keeps its settings, logs and crashes in the same folder as the owner's save. So every start here gets
# -UserDir= and -ProfileDir= into the test's own folder, and -ReportTo= instead of the desktop. The guard checks afterwards that his folder and desktop are untouched.
#
# A new program asks Windows' firewall, and Windows shows a window for it. Nobody here clicks it or changes the firewall.
# So this script only starts the game with WB_SHIPPING_OK=1, once the owner has said how he wants that window handled.
#
# It passes when:
#   - F3 in a round makes one zip, and the zip opens, has its list, the problem, the picture and the computer's facts
#   - no text in a zip holds the Windows user's name, the computer's name or a folder path
#   - after a crash on purpose (-CrashAfter=) the game has written what happened, and the next zip has crash-1.txt
#   - F3 twice quickly (-MenuTest=f3twice) leaves the game running and every zip whole
#   - the owner's save folder, picture settings and desktop are the same afterwards
# The crash and the double F3 need two switches that a build only has with their code in it. Without them those two steps say so and count as not done.
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
# Before it waits in the line: is there anything to test with?
game_exe "$WB_GAME_SHIPPING" > /dev/null || { echo "FAILED: no Shipping build to test with: set WB_GAME_SHIPPING"; exit 1; }
[ "${WB_SHIPPING_OK:-}" = 1 ] || { echo "FAILED: not started. A Shipping build makes Windows' firewall ask: set WB_SHIPPING_OK=1 once the owner has said what to do with that window"; exit 1; }
through_line unreal 3300 "$0" "$@"
begin problem-report
EXE=$(game_exe "$WB_GAME_SHIPPING") || finish 1 "no Shipping build to test with: set WB_GAME_SHIPPING"
[ "${WB_SHIPPING_OK:-}" = 1 ] || finish 1 "not started: a Shipping build makes Windows' firewall ask. Set WB_SHIPPING_OK=1 once the owner has said what to do with that window"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
mkdir -p "$OUT/user" "$OUT/profile"
OWN=("-UserDir=$(win "$OUT/user")" "-ProfileDir=$(win "$OUT/profile")")
knows() { grep -q -a -P "$(printf '%s' "$1" | sed 's/./&\\x00/g')" "$EXE" "$(dirname "$EXE")"/*.dll 2>/dev/null; }
zips() { "$PY" -B "$(win "$HERE/report_zip.py")" "$@" | tee -a "$OUT/result.txt"; return "${PIPESTATUS[0]}"; }
bad=0; undone=""

# 1. F3 in a round. The test presses the real key, types a word and Enter, and wants one zip.
mkdir -p "$OUT/desk1"
start_game "$OUT/f3.log" "$EXE" "${OWN[@]}" -MenuTest=kept -MenuTag=pcruns "-ReportTo=$(win "$OUT/desk1")"
wait_end 420; over=$?; wait "$GAME_PID" 2>/dev/null; code=$?
say "1. F3 in a round: the test $([ $over = 0 ] && echo "ended with $code (0 is all good)" || echo "didn't end within 7 minutes")"
[ $over = 0 ] && [ $code = 0 ] || bad=1
zips "$(win "$OUT/desk1")" 1 no-crash || bad=1

# 2. A crash on purpose, twenty seconds in.
if knows "CrashAfter="; then
  start_game "$OUT/crash.log" "$EXE" "${OWN[@]}" -CrashAfter=20
  wait_end 180 && say "2. the crash: the game closed by itself" || { say "2. the crash: THE GAME DIDN'T CRASH within 3 minutes"; bad=1; }
  n=$(ls "$OUT"/user/Saved/Crashes/ShippingCrash_*.txt 2>/dev/null | wc -l | tr -d ' '); u=$(ls -d "$OUT"/user/Saved/Crashes/*/ 2>/dev/null | wc -l | tr -d ' ')
  say "   it left $n text of its own and $u folders of Unreal's in the test's Crashes folder"
  [ "$n" -ge 1 ] || [ "$u" -ge 1 ] || { say "   NOTHING WAS WRITTEN about the crash"; bad=1; }
  # 3. The next start, and F3: the zip has to bring the crash along.
  mkdir -p "$OUT/desk2"
  start_game "$OUT/f3-after.log" "$EXE" "${OWN[@]}" -MenuTest=kept -MenuTag=pcruns2 "-ReportTo=$(win "$OUT/desk2")"
  wait_end 420; over=$?; wait "$GAME_PID" 2>/dev/null; code=$?
  say "3. F3 after the crash: the test $([ $over = 0 ] && echo "ended with $code" || echo "didn't end within 7 minutes")"
  [ $over = 0 ] && [ $code = 0 ] || bad=1
  zips "$(win "$OUT/desk2")" 1 crash || bad=1
else say "2. and 3. the crash: NOT DONE, this build has no -CrashAfter="; undone="$undone crash"; fi

# 4. F3 twice within one picture.
if knows "f3twice"; then
  mkdir -p "$OUT/desk3"
  start_game "$OUT/f3-twice.log" "$EXE" "${OWN[@]}" -MenuTest=f3twice -MenuTag=pcruns3 "-ReportTo=$(win "$OUT/desk3")"
  wait_end 300; over=$?; wait "$GAME_PID" 2>/dev/null; code=$?
  say "4. F3 twice quickly: the test $([ $over = 0 ] && echo "ended with $code" || echo "didn't end within 5 minutes")"
  [ $over = 0 ] && [ $code = 0 ] || bad=1
  zips "$(win "$OUT/desk3")" 1+ any || bad=1
else say "4. F3 twice quickly: NOT DONE, this build has no -MenuTest=f3twice"; undone="$undone f3twice"; fi

say "in the test's own folders: $(find "$OUT/user" -type f 2>/dev/null | wc -l | tr -d ' ') files from the game, $(find "$OUT/profile" -type f 2>/dev/null | wc -l | tr -d ' ') in its save folder"
guard_after || bad=1
[ -z "$undone" ] || { say "not done:$undone"; bad=1; }
finish $bad "the problem report in a Shipping build, see $NAME/result.txt"
