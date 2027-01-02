#!/usr/bin/env bash
# Runs all persistent Tower Defense tests in one command (target: under 2 minutes):
#   1. harness/tide/towers.cpp     - rules, towers, upgrades, merges, abilities, heroes, riders, islands
#   2. harness/tide/stay.cpp       - career, all 24 prizes, undo after each action, merge + saved goals, leave/return mid-wave
#   3. harness/tide/weekly.cpp     - the boss of the week and the time trials: calendar, drinking, rings, clock
#   4. harness/tide/journeys.cpp   - the journey: maps, saving, shops, events, the whole way to the king
#   5. harness/tide/puzzles.cpp    - every puzzle's answer still holds, and the obvious tries still fail
#   6. harness/tide/board_stay.cpp - real FTideBoard JSON career save/load, TakePrize, Undo, SaveUp+merge, Keep/Resume/TryAgain
#
# Usage:
#   bash harness/tide/run-tests.sh
# Optional env:
#   TIDE_TEST_BUILD=/tmp/tide-tests-build   build cache directory
#   TIDE_SANITIZE=1                         add -fsanitize=address,undefined to pure C++20 tests
#   ONLY_BOARD=1                            builds all, but runs only board_stay
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
S="$ROOT/Game/Source/WipeoutBuggy"
H="$ROOT/harness"
B="${TIDE_TEST_BUILD:-/tmp/tide-tests-build}"
JOBS="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)"
START_SEC="$(date +%s)"

mkdir -p "$B/pure" "$B/board/src" "$B/board/inc" "$B/board/engine"

PURE_FLAGS="-std=c++20 -O2 -pthread -I$S"
if [ "${TIDE_SANITIZE:-0}" = "1" ]; then
	PURE_FLAGS="$PURE_FLAGS -g -fsanitize=address,undefined -fno-omit-frame-pointer"
fi

echo "==> [1/3] Building pure C++20 rules + towers + stay ($JOBS jobs)..."
# The rules are all files that need nothing of Unreal, so a new one is in by itself.
PURE_SRCS=($(bash "$(dirname "$0")/rules.sh" | sed 's|.*/Tide||; s|\.cpp$||'))
# A changed header changes every file, so that no old number stays behind in one of them.
PURE_NEW="$(ls -t "$S"/Tide*.h | head -1)"
build_pure_list() {
	for f in "${PURE_SRCS[@]}"; do
		if [ ! -f "$B/pure/Tide$f.o" ] || [ "$S/Tide$f.cpp" -nt "$B/pure/Tide$f.o" ] || [ "$PURE_NEW" -nt "$B/pure/Tide$f.o" ]; then
			printf '%s\n%s\n' "$S/Tide$f.cpp" "$B/pure/Tide$f.o"
		fi
	done
	for f in towers stay weekly journeys puzzles; do
		if [ ! -f "$B/pure/$f.o" ] || [ "$H/tide/$f.cpp" -nt "$B/pure/$f.o" ] || [ "$PURE_NEW" -nt "$B/pure/$f.o" ]; then
			printf '%s\n%s\n' "$H/tide/$f.cpp" "$B/pure/$f.o"
		fi
	done
}
build_pure_list | xargs -r -P"$JOBS" -n2 bash -c "g++ $PURE_FLAGS -c \"\$1\" -o \"\$2\"" _

CORE_OBJS=()
for f in "${PURE_SRCS[@]}"; do CORE_OBJS+=("$B/pure/Tide$f.o"); done
g++ $PURE_FLAGS "$B/pure/towers.o" "${CORE_OBJS[@]}" -o "$B/towers"
g++ $PURE_FLAGS "$B/pure/stay.o" "${CORE_OBJS[@]}" -o "$B/stay"
g++ $PURE_FLAGS "$B/pure/weekly.o" "${CORE_OBJS[@]}" -o "$B/weekly"
g++ $PURE_FLAGS "$B/pure/journeys.o" "${CORE_OBJS[@]}" -o "$B/journeys"
g++ $PURE_FLAGS "$B/pure/puzzles.o" "${CORE_OBJS[@]}" -o "$B/puzzles"

echo "==> [2/3] Building native FTideBoard integration test (board_stay)..."
if [ ! -f "$B/board/inc/stamp" ] || [ "$H/engine/generate.py" -nt "$B/board/inc/stamp" ]; then
	python3 "$H/engine/generate.py" "$S" "$B/board" >/dev/null
	touch "$B/board/inc/stamp"
fi

# Mirror harness/tideweb/Makefile staging so FTideBoard compiles cleanly with shims (no Unreal needed).
REAL_SKIP="TideWorld|TideLand|TideLooks|TideIslandShow|TideLandTest|TideCrew|TideMarks|TideSprites"
for f in "$S"/Tide* "$S/TowerSigns.h" "$S/TowerSignsDraw.cpp" "$S/GameModes.h" "$S/TuneMenu.h" "$S/TuneGroups.h"; do
	base="$(basename "$f")"
	case "$base" in
		TideWorld.*|TideLand.*|TideLooks.*|TideIslandShow.*|TideLandTest.*|TideCrew.*|TideMarks.*|TideSprites.*) continue ;;
	esac
	ln -sf "$f" "$B/board/src/$base"
done
ln -sf "$S/MenuKit.h" "$S/MenuKit.cpp" "$B/board/src/"
for f in "$H/tideweb/shim/"*; do
	ln -sf "$f" "$B/board/src/$(basename "$f")"
done
{
	echo '#pragma once'
	echo 'struct FWebGeo { float A = 1, B = 0, C = 0, D = 1, X = 0, Y = 0; };'
	sed -e 's/#pragma once//' -e 's/const FGeometry& InGeo/const FWebGeo\& InGeo/' -e 's/FGeometry Geo;/FWebGeo Geo;/' "$S/SignKit.h"
} > "$B/board/src/SignKit.h"

CXX_BOARD="${CXX_BOARD:-clang++}"
BOARD_FLAGS="-std=c++20 -fms-extensions -O2 -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -DWB_HARNESS=1 -w -isystem $H/engine -isystem $B/board/inc -I$B/board/src"
BOARD_TIDE=("${PURE_SRCS[@]/#/Tide}" TideBoard TideBook TideCard TideClub TideCurseShow TideJourneyShow TidePuzzleShow TideIslesPage TideMakerShow TidePages TidePaint TideRaceShow MenuKit TideSchool TideShelf TideSound TideWeekShow TideWheel TowerSignsDraw)

# A changed header changes everything that was built with it, the test itself as well.
HEAD_NEW="$(ls -t "$S"/Tide*.h "$S/SignKit.h" "$S/MenuKit.h" | head -1)"

build_engine_list() {
	for src in "$H"/engine/*.cpp; do
		base="$(basename "$src" .cpp)"
		obj="$B/board/engine/$base.o"
		if [ ! -f "$obj" ] || [ "$src" -nt "$obj" ]; then
			printf '%s\0%s\0' "$src" "$obj"
		fi
	done
}
build_board_list() {
	for f in "${BOARD_TIDE[@]}"; do
		src="$B/board/src/$f.cpp"
		obj="$B/board/$f.o"
		if [ ! -f "$obj" ] || [ "$S/$f.cpp" -nt "$obj" ] || [ "$HEAD_NEW" -nt "$obj" ]; then
			printf '%s\0%s\0' "$src" "$obj"
		fi
	done
	if [ ! -f "$B/board/board_stay.o" ] || [ "$H/tide/board_stay.cpp" -nt "$B/board/board_stay.o" ] || [ "$H/tide/board_maker.inc" -nt "$B/board/board_stay.o" ] || [ "$HEAD_NEW" -nt "$B/board/board_stay.o" ]; then
		printf '%s\0%s\0' "$H/tide/board_stay.cpp" "$B/board/board_stay.o"
	fi
}
build_engine_list | xargs -0 -r -P"$JOBS" -n2 bash -c "$CXX_BOARD $BOARD_FLAGS -c \"\$1\" -o \"\$2\"" _
build_board_list | xargs -0 -r -P"$JOBS" -n2 bash -c "$CXX_BOARD $BOARD_FLAGS -include CoreMinimal.h -c \"\$1\" -o \"\$2\"" _

BOARD_OBJS=("$B/board/board_stay.o")
for f in "${BOARD_TIDE[@]}"; do BOARD_OBJS+=("$B/board/$f.o"); done
for src in "$H"/engine/*.cpp; do BOARD_OBJS+=("$B/board/engine/$(basename "$src" .cpp).o"); done
"$CXX_BOARD" -O2 "${BOARD_OBJS[@]}" -lz -lpthread -o "$B/board_stay"

echo "==> [3/3] Running all persistent Tower Defense tests..."
if [ -n "${ONLY_BOARD:-}" ]; then "$B/board_stay"; exit; fi
echo "--- towers ---"
TOWERS_OUT="$("$B/towers")"
printf '%s\n' "$TOWERS_OUT"
printf '%s\n' "$TOWERS_OUT" | tail -n 1 | grep -qx "all checks passed"

echo "--- stay ---"
"$B/stay"

echo "--- weekly ---"
"$B/weekly"

echo "--- journeys ---"
"$B/journeys" check

echo "--- puzzles ---"
"$B/puzzles" check

echo "--- board_stay ---"
"$B/board_stay"

END_SEC="$(date +%s)"
echo "ALL TIDE TESTS PASSED in $((END_SEC - START_SEC))s"
