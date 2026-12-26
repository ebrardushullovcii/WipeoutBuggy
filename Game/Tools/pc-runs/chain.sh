#!/bin/bash
# Runs several of these scripts one after the other, in a slot somebody else opens and closes.
#
#   bash chain.sh <signal file> <done file> <give up at HH:MM> <minutes of the slot> <script:minutes[:spare]>...
#   WB_CHAIN_GAME=<folder Windows>   the build, when the signal file doesn't name it
#   WB_CHAIN_COPY=<folder>           copy the build there first and test the copy
#
# It waits until the signal file is there, or gives up at that time of day. The file names the build to test with, as a line "path=<folder Windows>"
# or as its first line. From the moment that file was written the slot counts: a script only starts when its minutes still fit, and one that is still
# running when the slot ends is stopped, together with every game from that build. A script marked ":spare" only runs if there's time left.
# 4-long-pictures.sh leaves its finale out when only the races fit.
# A script marked ":quiet" (script:minutes:quiet) measures something that only counts on a PC nobody uses. It runs when the cursor showed
# a still cursor for WB_QUIET_SECONDS (20), the others run meanwhile, and it leaves the line at once if somebody came back before its turn.
# The done file is always written at the end, also when something failed or nothing fitted: one line for each script.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
[ -f "$HERE/notes/local.sh" ] && . "$HERE/notes/local.sh"
SIGNAL=$1; DONE=$2; UNTIL=$3; SLOT=$4; shift 4
OUTDIR=${WB_OUT:-$HERE/../../Saved/PcRuns}; mkdir -p "$OUTDIR"; LOG=$OUTDIR/chain.txt
note() { echo "$(date '+%d %H:%M:%S') $*" | tee -a "$LOG"; }
end=$(date -d "today $UNTIL" +%s); [ "$end" -gt "$(date +%s)" ] || end=$(date -d "tomorrow $UNTIL" +%s)
rm -f "$DONE"
note "waiting for $(basename "$SIGNAL") until $(date -d "@$end" '+%d %H:%M'), then: $*"
while [ ! -s "$SIGNAL" ]; do [ "$(date +%s)" -ge "$end" ] && { note "gave up: the signal never came. Nothing was started, and no done file is written"; exit 2; }; sleep 15; done
sleep 3 # whoever writes it may still be writing
began=$(stat -c %Y "$SIGNAL"); stop=$((began + SLOT * 60))
# WB_CHAIN_GAME names the build when the signal file doesn't. WB_CHAIN_COPY is a folder to copy it into first, so whoever made the build can move or replace it meanwhile.
game=${WB_CHAIN_GAME:-$(grep -m1 '^path=' "$SIGNAL" | cut -d= -f2- | tr -d '\r')}; [ -n "$game" ] || game=$(head -1 "$SIGNAL" | tr -d '\r')
export WB_GAME=$(cygpath -u "$game")
VERSION=$(grep -m1 '^version=' "$SIGNAL" | cut -d= -f2- | tr -d '\r'); [ -n "$VERSION" ] || VERSION=$(grep -m1 '"version"' "$WB_GAME/../version.json" 2>/dev/null | sed 's/.*: *"\(.*\)".*/\1/')
if [ -n "${WB_CHAIN_COPY:-}" ]; then
  rm -rf "${WB_CHAIN_COPY:?}/Windows"; mkdir -p "$WB_CHAIN_COPY"
  MSYS_NO_PATHCONV=1 robocopy "$(cygpath -w "$WB_GAME")" "$(cygpath -w "$WB_CHAIN_COPY/Windows")" /E /NP /NDL /NFL /NJH /R:1 /W:1 /MT:8 > "$OUTDIR/chain-copy.txt" 2>&1; code=$?
  cp "$WB_GAME/../version.json" "$WB_CHAIN_COPY/" 2>/dev/null
  note "copied the build to test with, robocopy said $code (under 8 is good), $(du -sh "$WB_CHAIN_COPY/Windows" 2>/dev/null | cut -f1)"
  [ $code -lt 8 ] && export WB_GAME=$WB_CHAIN_COPY/Windows || note "THE COPY FAILED, testing the build where it lies"
fi
note "the build: $WB_GAME ($VERSION). The slot ends at $(date -d "@$stop" '+%d %H:%M')"
left() { echo $(( (stop - $(date +%s)) / 60 )); }
lines=(); VERSION=${VERSION:-}
# One job at a time while these run: two of the scripts measure frame rates.
export JOBS=1
finish_chain() {
  { echo "pc-runs, $(date '+%d %B %H:%M'), build $VERSION"; printf '%s\n' "${lines[@]}"; echo "results: one folder for each script, each with a result.txt"; } > "$DONE.part"
  mv -f "$DONE.part" "$DONE"; note "done file written"; trap - EXIT
}
trap finish_chain EXIT
# Every game that runs from the build this slot is for. Only this chain uses it meanwhile.
stop_games() { powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { \$_.Name -like 'WipeoutBuggy*.exe' -and \$_.ExecutablePath -and \$_.ExecutablePath.Replace('\\','/').StartsWith('$(cygpath -m "$WB_GAME")', 'OrdinalIgnoreCase') } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue }" > /dev/null 2>&1; }

# The script and everything under it: the wait in the PC's line, the script itself and what it started. Children first would let a parent start new ones, so parents go first.
stop_tree() { local kids; kids=$(ps -e | awk -v p="$1" '$2 == p { print $1 }'); kill -9 "$1" 2>/dev/null; for k in $kids; do stop_tree "$k"; done; }
# A script that is still alive after that starts no further game once this file is there.
export WB_STOP_FILE=$OUTDIR/chain-stop; rm -f "$WB_STOP_FILE"

# run_job <script> <minutes> [quiet]: 0 done, 7 it wasn't quiet, so it wants another go later.
run_job() {
  local script=$1 minutes=$2 quiet=$3 name extra= last pid cut=
  name=$(basename "${script%.sh}")
  if [ "$(left)" -lt "$minutes" ]; then
    # The races alone take about ten minutes.
    if [ "$script" = 4-long-pictures.sh ] && [ "$(left)" -ge 11 ]; then extra=WB_SKIP_FINALE=1; note "$name: only the races fit"
    else lines+=("$name: NOT RUN, $(left) minutes were left and it needs $minutes"); note "${lines[-1]}"; return 0; fi
  fi
  [ -n "$quiet" ] && extra="$extra WB_NEED_QUIET=$QUIET"
  note "$name starts, $(left) minutes left"
  env $extra bash "$HERE/$script" > "$OUTDIR/chain-$name.txt" 2>&1 &
  pid=$!
  while kill -0 $pid 2>/dev/null; do
    if [ "$(date +%s)" -ge "$stop" ]; then cut=1; touch "$WB_STOP_FILE"; stop_tree $pid; stop_games; break; fi
    sleep 5
  done
  wait $pid 2>/dev/null
  last=$(tail -1 "$OUTDIR/chain-$name.txt" | tr -d '\r' | cut -c1-220)
  if [ -n "$cut" ]; then last="STOPPED, the slot was over. $(grep -c 'waiting' "$OUTDIR/chain-$name.txt" 2>/dev/null) lines of waiting in the PC's line"; fi
  case $last in "NOT QUIET"*) note "$name: $last"; return 7;; esac
  # A script that ends without its last line was stopped from outside or broke.
  case $last in PASSED:*|FAILED:*|STOPPED*) ;; *) last="FAILED: ended without a result. Its last line: $last";; esac
  lines+=("$name: $last"); note "${lines[-1]}"; return 0
}
# 0 when the cursor stood still for QUIET seconds: nobody is at the PC.
still() { local a b; a=$(powershell -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -w "$HERE/cursor.ps1")" 2>/dev/null | tr -d '\r' | tail -1); sleep "$QUIET"; b=$(powershell -NoProfile -ExecutionPolicy Bypass -File "$(cygpath -w "$HERE/cursor.ps1")" 2>/dev/null | tr -d '\r' | tail -1); [ "$a" = "$b" ]; }

# Jobs marked ":quiet" measure, and only count on a PC nobody uses: they run when the cursor stood still for QUIET seconds.
# The others run meanwhile. Waiting for quiet happens here, not in the PC's line. After the others are through it waits WB_QUIET_WAIT_MIN minutes more.
QUIET=${WB_QUIET_SECONDS:-20}; plain=(); calm=(); waited=
for job in "$@"; do case $job in *:quiet) calm+=("${job%:quiet}");; *) plain+=("$job");; esac; done
while [ ${#plain[@]} -gt 0 ] || [ ${#calm[@]} -gt 0 ]; do
  [ "$(date +%s)" -ge "$stop" ] && break
  if [ ${#calm[@]} -gt 0 ] && still; then
    IFS=: read -r script minutes <<< "${calm[0]}"
    if run_job "$script" "$minutes" quiet; then calm=("${calm[@]:1}"); fi
  elif [ ${#plain[@]} -gt 0 ]; then
    IFS=: read -r script minutes <<< "${plain[0]}"; plain=("${plain[@]:1}")
    run_job "$script" "$minutes" ""
  else
    [ -z "$waited" ] && { waited=$(date +%s); note "waiting for a quiet PC for: ${calm[*]}. The cursor is moving"; }
    [ $(( $(date +%s) - waited )) -ge $(( ${WB_QUIET_WAIT_MIN:-60} * 60 )) ] && break
    sleep 30
  fi
done
for job in "${calm[@]}" "${plain[@]}"; do [ -n "$job" ] && { lines+=("$(basename "${job%%.sh*}"): NOT RUN, $([ "$(date +%s)" -ge "$stop" ] && echo "the slot was over" || echo "the cursor never stood still, so somebody was at the PC")"); note "${lines[-1]}"; }; done
stop_games
