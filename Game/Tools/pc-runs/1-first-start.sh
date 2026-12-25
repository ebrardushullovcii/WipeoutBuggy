#!/bin/bash
# Point 1 of PC-RUNS: what a first start measures on this PC and which quality it picks (PR 499, docs/other-computers.md).
# Needs a packaged DEVELOPMENT build in WB_GAME, because -GameUserSettingsINI= doesn't exist in Shipping. About 5 minutes: four starts of the game.
#
# It passes when:
#   - a first start with an empty save folder writes its "FirstStart:" line with marks for the card and the processor
#   - a second start with that folder measures nothing again and keeps the choice
#   - a pretend weak computer (card 60, processor 120) gets "Fast, drawn at 50%" and a pretend strong one Ultra, which is what the table in DefaultGame.ini says
#   - the owner's own save folder, picture settings and desktop are the same afterwards, byte for byte
# What this PC gets (the doc expects Ultra for an RTX 4060) and its two marks are written down, not judged: the marks are what the table's Gpu and Cpu should become.
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
# Before it waits in the line: is there anything to test with?
game_exe "$WB_GAME" > /dev/null || { echo "FAILED: no Development build to test with: set WB_GAME"; exit 1; }
through_line unreal 3300 "$0" "$@"
begin first-start
EXE=$(game_exe "$WB_GAME") || finish 1 "no Development build to test with: set WB_GAME"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before

# one <log> <save folder> <seconds to stay> <options...>: one start with a save folder and a settings file of its own, stopped a while after the line it waits for.
one() {
  local n=$1 s=$2 stay=$3; shift 3
  mkdir -p "$OUT/$s-save"
  start_game "$OUT/$n.log" "$EXE" -FirstStart "-ProfileDir=$(win "$OUT/$s-save")" "-GameUserSettingsINI=$(win "$OUT/$s-settings.ini")" "$@"
  wait_for "$OUT/$n.log" "${LOOK_FOR:-FirstStart:}" 240; local r=$?
  sleep "$stay"; stop_game
  return $r
}
line() { grep -h "FirstStart:" "$OUT/$1.log" 2>/dev/null | sed 's/.*FirstStart: //' | tr -d '\r' | tail -1; }
# What the first start left in a save folder's Settings.json.
kept() { "$PY" -B "$(win "$HERE/first_quality.py")" "$(win "$1")"; }
bad=0

one this-pc this-pc 4 || { say "this PC: no FirstStart line within 4 minutes"; bad=1; }
THIS=$(line this-pc); say "this PC gets: $THIS"
KEPT=$(kept "$OUT/this-pc-save/Settings.json") || bad=1
say "Settings.json in the test's save folder keeps: $KEPT"
say "  (\"screen\" there is the size the choice counted with. More dots than 1920 x 1080 ask for a stronger card)"
echo "$THIS" | grep -q "Card [1-9]" || { say "the card couldn't be measured"; bad=1; }

# The same save folder once more: somebody who has played before keeps everything.
LOOK_FOR="Engine is initialized" one second-start this-pc 25 || { say "second start: the game didn't get to its title within 4 minutes"; bad=1; }
if [ "$(grep -c 'FirstStart:' "$OUT/second-start.log")" = 0 ]; then say "second start with the same folder: nothing measured again"; else say "second start with the same folder: MEASURED AGAIN: $(line second-start)"; bad=1; fi
AGAIN=$(kept "$OUT/this-pc-save/Settings.json")
if [ "$AGAIN" = "$KEPT" ]; then say "second start: the choice is the same"; else say "second start: THE CHOICE CHANGED to $AGAIN"; bad=1; fi

# Other computers, by Unreal's own switch for it. Card 60 of 440 is 14% of an RTX 4060: under every row, so Fast at half size, on any screen.
one weak weak 4 "-dpcvars=sg.Test.GPUPerfIndexOverride=60,sg.Test.CPUPerfIndexOverride=120" || bad=1
WEAK=$(line weak); say "a pretend weak computer (card 60, processor 120): $WEAK"
echo "$WEAK" | grep -q "^Fast, drawn at 50%" || { say "expected: Fast, drawn at 50%"; bad=1; }
# Card 2000 is four and a half RTX 4060, enough for Ultra also on a 4K screen. The card's memory is this PC's real one.
one strong strong 4 "-dpcvars=sg.Test.GPUPerfIndexOverride=2000,sg.Test.CPUPerfIndexOverride=400" || bad=1
STRONG=$(line strong); say "a pretend strong computer (card 2000, processor 400): $STRONG"
echo "$STRONG" | grep -q "^Ultra" || { say "expected: Ultra"; bad=1; }

for n in this-pc second-start weak strong; do
  e=$(errors_in "$OUT/$n.log")
  [ "$e" = 0 ] || { say "$n: $e errors in its log"; grep -h 'Error: \|Ensure condition\|Assertion failed' "$OUT/$n.log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-200 | sort | uniq -c | head -5 >> "$OUT/result.txt"; bad=1; }
done
guard_after || { bad=1; [ "$(others_playing)" = 0 ] || say "a game that isn't this script's is running now, so the owner may have played meanwhile"; }
say "for the table in DefaultGame.ini: this PC's marks are in the line \"this PC gets\" above. The five qualities' frame rates come from 2-weak-pcs.sh"
finish $bad "first start, see $NAME/result.txt"
