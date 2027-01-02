#!/bin/bash
# run.sh <step...>: takes the steps of the test one by one through the shared line, behind everybody else. Steps: copy compile levels look speed play. build is compile and levels together.
#   FROM=<main folder> COMMIT=<its commit> bash Game/Tools/modes-pc/run.sh copy build
#   CONTENT=<folder with the art, like .../Content> bash Game/Tools/modes-pc/run.sh copy compile     when the art isn't in a checkout of its own
#   bash Game/Tools/modes-pc/run.sh look speed play
# WB_PYTHON is the Python that makes the songs, when the usual one has no numba. ALONE=0 measures speed even when a compile may run beside it.
# OTHERS is the command that says whether somebody is playing (0 = no). Without it, the line uses its own.
# Every -Only writes over Saved/modes-report.txt, so each step's report is kept beside the logs in Saved/modes-pc.
T=/d/UnrealSetup/turn.sh; B='/c/Program Files/Git/bin/bash.exe'; cd "$(dirname "$0")/../../.." || exit 1
H=$PWD/Game/Saved/modes-pc; mkdir -p "$H"
ONLY=/d/UnrealSetup/turns/only; ONLYWAIT=${ONLYWAIT:-180}   # minutes to wait for a limit to go away
export LATER=1 OTHERLOOK=3 GAMESPARE=32000 GAMELEAST=32000   # the last two: no compiling either while somebody plays
# The line can be limited to certain folders. Then it takes jobs from those only, and this one waits for nothing when its own is among them.
allowed() { [ ! -e "$ONLY" ] || tr '\\' / < "$ONLY" | tr -d '\r' | grep -iqF -e "$(cygpath -m "$PWD")" -e "$PWD"; }
say() { echo "$(date +%T) $*" | tee -a "$H/run.log"; }; stop() { say "STOPPED: $*"; exit 1; }
[ -x "$B" ] && [ -e $T ] || stop "no shared line on this PC"
for g in "$@"; do
  FROMSEC=$SECONDS
  while ! allowed; do [ $SECONDS -lt $((ONLYWAIT * 60 + FROMSEC)) ] || stop "$g waited $ONLYWAIT minutes: the line is limited to other folders"; sleep 30; done
  while [ -n "$OTHERS" ] && [ "$($OTHERS | tr -d '\r')" != 0 ]; do sleep 30; done
  say "$g queued"
  case $g in
    copy) "$B" $T unreal 1500 bash Game/Tools/modes-pc/copy.sh "${CONTENT:-$FROM}" ${CONTENT:+--content} "$COMMIT" > "$H/copy.txt" 2>&1 && grep -q 'COPY GOOD' "$H/copy.txt" || stop "copy: $(tail -n 1 "$H/copy.txt")";;
    build|compile|levels|look|speed|play)
      [ $g = speed ] && [ "$ALONE" != 0 ] && [ -e /d/UnrealSetup/turns/together ] && stop "a compile may run beside the measurement while turns/together exists. ALONE=0 measures anyway"
      rm -f Game/Saved/modes-report.txt; pwsh -NoProfile -File Game/Tools/Test-Modes.ps1 -Only $g -Jobs 2 -KeepFreeGB 55 > "$H/$g.txt" 2>&1; r=$?
      cp Game/Saved/modes-report.txt "$H/report-$g.txt" 2>/dev/null; say "$g exit $r"; [ $r = 0 ] || case $g in build|compile|levels) stop $g;; esac;;
    *) stop "unknown step $g";;
  esac
done; say THROUGH
