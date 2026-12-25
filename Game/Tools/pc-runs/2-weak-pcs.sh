#!/bin/bash
# Point 2 of PC-RUNS: how fast the five qualities are on this PC, and what the cheaper shadows of Low and Medium would bring.
# Needs a packaged Development build in WB_GAME. About 5 minutes: two starts of the game, each measuring the scene crowd_700 back and forth.
# Both run with the game as it starts, which has to be Ultra, at full size (100%) and at normal priority, because these frame rates count.
#
# It writes one line for each quality with frames a second, the drawing thread and the card, and says plainly when High is slower than Ultra:
# High still has the expensive shadows, Ultra hasn't since look 1.
# It passes when both comparisons are complete, the picture was drawn at 100%, and the owner's files are the same afterwards. The numbers are for reading, not judged.
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
# The line starts a speed test at normal priority by itself when it sees -SpeedTest=. This script starts the game, so it asks.
[ -n "$WB_LINE" ] && [ -z "${WB_INSIDE:-}" ] && export PRIO=0
through_line unreal 4000 "$0" "$@"
begin weak-pcs
EXE=$(game_exe "$WB_GAME") || finish 1 "no Development build to test with: set WB_GAME"
[ "$(others_playing)" = 0 ] || finish 1 "a game is running that this script didn't start. Nothing was started"
guard_before
[ -n "$WB_LINE" ] && { say "what else was in the line when it began:"; bash "$WB_LINE" status 2>/dev/null | head -6 | cut -c1-110 >> "$OUT/result.txt"; }
FULL=(-dpcvars=r.ScreenPercentage=100 "-ExecCmds=r.ScreenPercentage 100, t.MaxFPS 0, r.VSync 0")
SAVED=$(dirname "$(dirname "$(dirname "$EXE")")")/Saved/SpeedTests
bad=0

# measure <tag> <options...>: one start, until the game closes by itself.
measure() {
  local tag=$1; shift
  rm -f "$SAVED/$tag"*.json
  start_game "$OUT/$tag.log" "$EXE" -SpeedTest=crowd_700 "-SpeedTag=$tag" "${FULL[@]}" "$@"
  wait_end 600 || { say "$tag: didn't finish within 10 minutes and was stopped"; return 1; }
  cp "$SAVED/$tag"*.json "$OUT/" 2>/dev/null
  ls "$OUT/$tag"*compare.json > /dev/null 2>&1 || { say "$tag: no comparison was written. Does this build know its switches?"; grep -h "SpeedTest\|SpeedCompare\|unknown" "$OUT/$tag.log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-160 | tail -5 >> "$OUT/result.txt"; return 1; }
}

measure pcruns_quality -SpeedCompare=Preset+FastMode || bad=1
measure pcruns_shadows -SpeedCompare=Try "-SpeedTry=LowNow:sg.ShadowQuality=0;LowCascaded:sg.ShadowQuality=0|r.Shadow.Virtual.Enable=0;MediumNow:sg.ShadowQuality=1;MediumCascaded:sg.ShadowQuality=1|r.Shadow.Virtual.Enable=0" || bad=1
"$PY" -B "$(win "$HERE/qualities.py")" "$(win "$OUT")" | tee -a "$OUT/result.txt"; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
for t in pcruns_quality pcruns_shadows; do e=$(errors_in "$OUT/$t.log"); [ "$e" = 0 ] || { say "$t: $e errors in its log"; bad=1; }; done
guard_after || bad=1
finish $bad "the five qualities and the shadows, see $NAME/result.txt"
