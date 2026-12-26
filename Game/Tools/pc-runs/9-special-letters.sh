#!/bin/bash
# Point 9 of PC-RUNS: does the game save, load and report from a folder with a space, Å and ü in its name, as a Windows user called so would have it?
# Needs a packaged Development build in WB_GAME (a Shipping one works too, set WB_GAME to it). About 8 minutes: four starts of the game.
# Everything the game writes is sent into "Åsa Müller" inside the test's folder: -UserDir=, -ProfileDir=, the report's zip and the log.
#
# It passes when:
#   - a round is played, things are bought and settings changed (-MenuTest=save), and a second start finds all of it (-MenuTest=load)
#   - F3 in a round makes its zip there, whole and without a folder path in its texts (-MenuTest=kept)
#   - a saved round can be left and gone on with (-MenuTest=continue)
#   - the save, the settings and the zip really lie in that folder
#   - the owner's files are the same afterwards
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
game_exe "$WB_GAME" > /dev/null || { echo "FAILED: no build to test with: set WB_GAME"; exit 1; }
through_line unreal 3300 "$0" "$@"
begin special-letters 30
EXE=$(game_exe "$WB_GAME") || finish 1 "no build to test with: set WB_GAME"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
ODD="$OUT/Åsa Müller"; USER_DIR="$ODD/user"; mkdir -p "$ODD/save" "$ODD/round" "$ODD/kept" "$ODD/desktop"
bad=0
# The logs go there too: for these four starts the test's folder is the one with the special letters.
OUT_WAS=$OUT; OUT=$ODD
menu_test save 420 "-ProfileDir=$(win "$ODD/save")" -MenuTest=save -MenuTag=odd1 || bad=1
menu_test load 300 "-ProfileDir=$(win "$ODD/save")" -MenuTest=load -MenuTag=odd2 || bad=1
menu_test kept 420 "-ProfileDir=$(win "$ODD/kept")" -MenuTest=kept -MenuTag=odd3 "-ReportTo=$(win "$ODD/desktop")" || bad=1
menu_test continue 600 "-ProfileDir=$(win "$ODD/round")" -MenuTest=continue -MenuTag=odd4 || bad=1
OUT=$OUT_WAS
cat "$ODD/result.txt" >> "$OUT/result.txt" 2>/dev/null; rm -f "$ODD/result.txt"

"$PY" -B "$(win "$HERE/report_zip.py")" "$(win "$ODD/desktop")" 1 no-crash | tee -a "$OUT/result.txt"; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
for what in "save/Profile.json:the save" "save/Settings.json:the settings" "user/Saved:what the game keeps beside the save"; do
  if [ -e "$ODD/${what%%:*}" ]; then say "${what#*:}: lies in the folder with the special letters"; else say "${what#*:}: NOT in the folder with the special letters"; bad=1; fi
done
# A folder that the game made beside it under a mangled name would mean it lost the letters on the way.
n=$(ls "$OUT" | grep -v -x "Åsa Müller\|result.txt\|owner-before.json\|owner-after.json\|user" | wc -l | tr -d ' ')
[ "$n" = 0 ] || { say "$n things lie beside that folder that shouldn't: $(ls "$OUT" | grep -v -x "Åsa Müller\|result.txt\|owner-before.json\|owner-after.json\|user" | head -3 | tr '\n' ' ')"; bad=1; }
for f in "$ODD"/*.log; do e=$(errors_in "$f"); [ "$e" = 0 ] || { say "$(basename "$f"): $e errors"; bad=1; }; done
guard_after || bad=1
finish $bad "a folder with a space, Å and ü, see $NAME/result.txt"
