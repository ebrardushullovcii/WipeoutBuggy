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
# The crash and the double F3 need two switches that came with PR 512. In a build from before, those two steps say so and count as not done.
# The crash switch does nothing in the copy that make_zip.py packs for friends, so this needs the plain Shipping build.
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
# Before it waits in the line: is there anything to test with?
game_exe "$WB_GAME_SHIPPING" > /dev/null || { echo "FAILED: no Shipping build to test with: set WB_GAME_SHIPPING"; exit 1; }
[ "${WB_SHIPPING_OK:-}" = 1 ] || { echo "FAILED: not started. A Shipping build makes Windows' firewall ask: set WB_SHIPPING_OK=1 once the owner has said what to do with that window"; exit 1; }
through_line unreal 3300 "$0" "$@"
begin problem-report 30
EXE=$(game_exe "$WB_GAME_SHIPPING") || finish 1 "no Shipping build to test with: set WB_GAME_SHIPPING"
[ "${WB_SHIPPING_OK:-}" = 1 ] || finish 1 "not started: a Shipping build makes Windows' firewall ask. Set WB_SHIPPING_OK=1 once the owner has said what to do with that window"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
# -UserDir= comes with every start (common.sh). The crash switch only works with a test's own -ProfileDir= and never in the copy that is packed for friends.
mkdir -p "$OUT/profile"
OWN=("-ProfileDir=$(win "$OUT/profile")")
knows() { grep -q -a -P "$(printf '%s' "$1" | sed 's/./&\\x00/g')" "$EXE" "$(dirname "$EXE")"/*.dll 2>/dev/null; }
zips() { "$PY" -B "$(win "$HERE/report_zip.py")" "$@" | tee -a "$OUT/result.txt"; return "${PIPESTATUS[0]}"; }
bad=0; undone=""

# 1. F3 in a round. The test presses the real key, types a word and Enter, and wants one zip.
mkdir -p "$OUT/desk1"
say "1. F3 in a round"
menu_test f3 420 "${OWN[@]}" -MenuTest=kept -MenuTag=pcruns "-ReportTo=$(win "$OUT/desk1")" || bad=1
zips "$(win "$OUT/desk1")" 1 no-crash || bad=1

# 2. A crash on purpose, twenty seconds in.
if knows "CrashAfter="; then
  start_game "$OUT/crash.log" "$EXE" /Game/Maps/Coast "${OWN[@]}" -CrashAfter=20
  wait_end 180 && say "2. the crash: the game closed by itself" || { say "2. the crash: THE GAME DIDN'T CRASH within 3 minutes"; bad=1; }
  n=$(ls "$OUT"/user/Saved/Crashes/ShippingCrash_*.txt 2>/dev/null | wc -l | tr -d ' '); u=$(ls -d "$OUT"/user/Saved/Crashes/*/ 2>/dev/null | wc -l | tr -d ' ')
  say "   it left $n text of its own and $u folders of Unreal's in the test's Crashes folder"
  [ "$n" -ge 1 ] || [ "$u" -ge 1 ] || { say "   NOTHING WAS WRITTEN about the crash"; bad=1; }
  # 3. The next start, and F3: the zip has to bring the crash along.
  mkdir -p "$OUT/desk2"
  say "3. F3 after the crash"
  menu_test f3-after 420 "${OWN[@]}" -MenuTest=kept -MenuTag=pcruns2 "-ReportTo=$(win "$OUT/desk2")" || bad=1
  zips "$(win "$OUT/desk2")" 1 crash || bad=1
else say "2. and 3. the crash: NOT DONE, this build has no -CrashAfter="; undone="$undone crash"; fi

# 4. F3 twice within one picture.
if knows "f3twice"; then
  mkdir -p "$OUT/desk3"
  say "4. F3 twice quickly. The test wants one zip for the answered one and two for the two quick ones"
  menu_test f3-twice 300 "${OWN[@]}" -MenuTest=f3twice -MenuTag=pcruns3 "-ReportTo=$(win "$OUT/desk3")" || bad=1
  zips "$(win "$OUT/desk3")" 1+ any || bad=1
else say "4. F3 twice quickly: NOT DONE, this build has no -MenuTest=f3twice"; undone="$undone f3twice"; fi

say "in the test's own folders: $(find "$OUT/user" -type f 2>/dev/null | wc -l | tr -d ' ') files from the game, $(find "$OUT/profile" -type f 2>/dev/null | wc -l | tr -d ' ') in its save folder"
guard_after || bad=1
[ -z "$undone" ] || { say "not done:$undone"; bad=1; }
finish $bad "the problem report in a Shipping build, see $NAME/result.txt"
