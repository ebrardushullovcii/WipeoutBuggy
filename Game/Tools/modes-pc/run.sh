#!/bin/bash
# run.sh <step...>: takes the steps of the test one by one through the shared line, behind everybody else. Steps: copy build look speed play.
#   FROM=<main folder> COMMIT=<its commit> bash Game/Tools/modes-pc/run.sh copy build
#   bash Game/Tools/modes-pc/run.sh look speed play
# OTHERS is the command that says whether somebody is playing (0 = no). Without it, the line uses its own.
# Every -Only writes over Saved/modes-report.txt, so each step's report is kept beside the logs in Saved/modes-pc.
T=/d/UnrealSetup/turn.sh; B='/c/Program Files/Git/bin/bash.exe'; cd "$(dirname "$0")/../../.." || exit 1
H=$PWD/Game/Saved/modes-pc; mkdir -p "$H"
export LATER=1 OTHERLOOK=3 GAMESPARE=32000 GAMELEAST=32000   # the last two: no compiling either while somebody plays
say() { echo "$(date +%T) $*" | tee -a "$H/run.log"; }; stop() { say "STOPPED: $*"; exit 1; }
[ -x "$B" ] && [ -e $T ] || stop "no shared line on this PC"
for g in "$@"; do
  while [ -e /d/UnrealSetup/turns/only ] || { [ -n "$OTHERS" ] && [ "$($OTHERS | tr -d '\r')" != 0 ]; }; do sleep 30; done
  say "$g queued"
  case $g in
    copy) "$B" $T unreal 1500 bash Game/Tools/modes-pc/copy.sh "$FROM" "$COMMIT" > "$H/copy.txt" 2>&1 && grep -q 'COPY GOOD' "$H/copy.txt" || stop "copy: $(tail -n 1 "$H/copy.txt")";;
    build|look|speed|play)
      [ $g = speed ] && [ -e /d/UnrealSetup/turns/together ] && stop "a compile may run beside the measurement while turns/together exists"
      rm -f Game/Saved/modes-report.txt; pwsh -NoProfile -File Game/Tools/Test-Modes.ps1 -Only $g -Jobs 2 -KeepFreeGB 55 > "$H/$g.txt" 2>&1; r=$?
      cp Game/Saved/modes-report.txt "$H/report-$g.txt" 2>/dev/null; say "$g exit $r"; [ $r = 0 ] || [ $g != build ] || stop build;;
    *) stop "unknown step $g";;
  esac
done; say THROUGH
