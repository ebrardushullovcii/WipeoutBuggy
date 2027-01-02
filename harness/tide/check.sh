#!/usr/bin/env bash
# Everything that guards the rules of the tower defense, in about two minutes: the rule checks, the merges, broken-game
# hunting, and how often an average robot wins. It fails when something is wrong or a level has become too easy or too hard.
#   bash harness/tide/check.sh            all of it
#   GAMES=40 bash harness/tide/check.sh   more games for each island, for a closer look (12 is the default)
set -u
cd "$(dirname "$0")/../.."
S=Game/Source/WipeoutBuggy; O=${OUT:-harness/build/tide}; GAMES=${GAMES:-12}; mkdir -p "$O"
# The rules are all files that need nothing of Unreal, so a new one is in by itself.
RULES=$(bash harness/tide/rules.sh)
CXX=${CXX:-g++}; BAD=0
one() { $CXX -std=c++20 -O2 -pthread -Wshadow -I$S "harness/tide/$1.cpp" $RULES -o "$O/$1" 2> "$O/$1.err" || { echo "$1 does not compile, see $O/$1.err"; return 1; }; }
for T in towers merges legends talents races weekly quirks check_islands milestones fuzz maker play; do one $T & done
for J in $(jobs -p); do wait "$J" || BAD=1; done
[ $BAD = 0 ] || exit 1
pass() { if "${@:2}" > "$O/$1.txt" 2>&1; then echo "good  $1"; else echo "BAD   $1, see $O/$1.txt"; BAD=1; fi; }
pass towers "$O/towers"
pass merges "$O/merges"
pass legends "$O/legends"
pass talents "$O/talents"
pass races "$O/races"
pass quirks "$O/quirks"
pass islands "$O/check_islands" verify
pass weekly "$O/weekly"
pass milestones "$O/milestones"
pass fuzz "$O/fuzz" 40 "${SEED:-1}"
pass maker "$O/maker" 4000 60
pass drawn "$O/fuzz" drawn 300 "${SEED:-1}"
# Level, and the share of games the average robot should win there. Few games are off by about 8 points either way, so the limits are wide.
MAPS=$(grep -oE 'Maps = [0-9]+' "$S/TideIslands.h" | grep -oE '[0-9]+')
THRONE=$((MAPS - 1))
for L in "1 68 92" "2 44 76" "3 4 30"; do
	read -r LEVEL LOW HIGH <<< "$L"; SUM=0
	for ((M=0; M<THRONE; ++M)); do
		W=$("$O/play" "$GAMES" 1 1 1 "$M" 1 "$LEVEL" | grep -o "wins *[0-9]*" | grep -o "[0-9]*$" | head -1); SUM=$((SUM+${W:-0}))
	done
	MEAN=$((SUM/THRONE)); [ $MEAN -ge "$LOW" ] && [ $MEAN -le "$HIGH" ] && WORD=good || { WORD="BAD "; BAD=1; }
	echo "$WORD  level $LEVEL: the average robot wins $MEAN% (should be $LOW to $HIGH)"
done
exit $BAD
