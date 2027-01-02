# Tower Defense Job 15: Tests That Stay

**Branch:** `tide-jobs/15-tests-that-stay-vm1` (started at `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`, merged newest `claude/project-thread-u5ix0m` at `befa6b4a191a19e3554555e643a7f99d4d38531d`)  
**Date:** 2 January 2027

## One Command (Under 2 Minutes)

```bash
bash harness/tide/run-tests.sh
```

Runs three persistent Tower Defense test suites in one command:
- **Clean-cache build + run:** `58.5s` (under 1 minute, well under the 2-minute budget).
- **Cached re-run:** `4.3s` (`10.4s` after editing `board_stay.cpp`).
- **ASan + UBSan pure C++20 mode (`TIDE_SANITIZE=1 TIDE_TEST_BUILD=/tmp/tide-tests-asan bash harness/tide/run-tests.sh`):** passes with zero sanitizer errors (`188s` clean build + run).

Suites included:
1. `harness/tide/towers.cpp` — existing rule checks (asserts final line is exactly `all checks passed`).
2. `harness/tide/stay.cpp` — pure C++20 rules & career suite (**1,408 checks passed, 0 failed**; no Unreal needed).
3. `harness/tide/board_stay.cpp` — native `FTideBoard` integration test compiled against `harness/engine` + `harness/tideweb/shim` with an in-memory `FSafeFile` store (**73 checks passed, 0 failed**; no Unreal needed, zero edits to `TideBoard` or any other locked file). One 1-line stand-in (`FBox2f::IsInsideOrOn`) was added to `harness/engine/CoreMath.h` so `TideBoard.h:267` compiles in the harness.

## What Is Covered

### 1. Career Save and Load
- **Pure rules (`stay.cpp`):** All 17 workshop benches and 3 steps (`With`, `Bought`, `Spent`, `Everything`), lossless IEEE-754 `double` round-trip (matching JSON storage in `TideBoard::Write`), workshop gameplay effects (stacked Bank `Cheap`, `Head` A=1/B=1, `TankBench` Lives/Purse/Sea, `CarBench` Boost/Crates), all 13 job `Task` kinds (`Dry`, `Few`, `Kinds`, `NoSea`, `Small`, `Quick`, `Hands`, `Ram`, `Crates`, `Merge`, `Topple`, `Rich`, `Wave`) including difficulty gates, special-rule disqualification, and mid-game vs post-win completion, all 12 souvenir star thresholds (`Earned`) and effects (`Clover`, `Duck`, `Fish`, `Trophy`, `Tire`, `FlipFlop`, `Ring`, plus `No mercy` overrides), and 130 days of `Daily()` determinism/range/no-repeat checks (including negative day inputs `-10..119`).
- **Real `FTideBoard` JSON persistence (`board_stay.cpp`):** `Save()`, `Write()`, `Read()`, `Best`, `Farthest`, `Medals`, `JobsDone`, `Gifted`, `Shop`, `Learned`, `Glued`, `Met`, `Crew`, `Driver`, `bDrove`, `bGnorman`, `Toll`, `WinDay()` streak / longest / days won, `bPretend` suppression, `bHelped` 1-star cap, Storm unlock (`Dares`), tier-2/3 island unlocks (`Unlocked`), workshop refund persistence, corrupt & out-of-range JSON fallback, and `Forget()`.

### 2. Prizes
- **Pure rules (`stay.cpp`):** `Deal()` / `Take()` determinism on same seed, 5-wave cadence (`Skip(6)` -> wave 5), 3 distinct prizes offered, no repeat offers, out-of-range `Take()` rejection, `No mercy` exclusion, `Piggy bank` exclusion of `Tips`/`Piggy`/`Wanted`, and individual gameplay-effect verification for all **24 prizes** (`Arms`, `Overtime`, `Heavy`, `Sale`, `Tips`, `Lives`, `Sea`, `Glue`, `Bumper`, `Frost`, `Crates`, `Bosses`, `Domino`, `Lonely`, `Neighbours`, `Starter`, `Piggy`, `Breath`, `Straw`, `Ice`, `Pit`, `Applause`, `Echo`, `Wanted`).
- **Real `FTideBoard` (`board_stay.cpp`):** `TakePrize()` premature-click guard (`Dealt < 0.35f`), taking a prize clears `Undone` and saves via `Keep()`, and taken prizes survive `Keep()` + `Resume()`.

### 3. Undo After Each Action
- **Pure rules (`stay.cpp`):** Snapshot/restore after every player action (`Build` plain, `Build` on special square verifying `Free()` flips back, `Upgrade` path A/B and Bank `Credit()`, `Sell`, `Fuse`, `Plan`+`Strive`, `Seat` Gnorman, `Hire` hero swap, `Go` driving) plus a 12-deep LIFO stack matching `FTideBoard::Remember` — verifying both exact `StateHash` equality AND bit-for-bit identical subsequent wave simulation.
- **Real `FTideBoard` (`board_stay.cpp`):** `Undo()` after `Place`, `Buy` (upgrade), `Sell`, `Place` (merge), `Seat` Gnorman, `SaveUp` auto-buy (verifies goal is cleared on undo so next `Update()` does not immediately re-buy), 12-entry stack cap, and `Launch()` clearing `Undone` + rejecting mid-wave `Undo()`.

### 4. Merging With Saved Goals
- **Pure rules (`stay.cpp`):** Plain `Plan()` 6/2 mutual exclusion, clamping opposite side to `SideSteps`, toggle-off, `Strive()` refusing to spend Clamantha credit, and all **14 merge recipes** in both `A+B` and `B+A` orders: setting step-6 goals on both halves before `Fuse()`, verifying `Fuse()` clears stale pre-merge goals, setting dual step-6 goals on the merged tower simultaneously, and confirming `Strive()` buys the cheaper half each time until both halves reach step 6 and clear back to 0.
- **Real `FTideBoard` (`board_stay.cpp`):** `SaveUp()` before and after `Merge()`, `Glued` book bit update, `Keep()`/`Resume()` persistence of `T.Goal[0]`/`T.Goal[1]`, and `Update()` completing both saved merged goals via `Strive()`.

### 5. Leaving and Coming Back Mid-Wave
- **Pure rules (`stay.cpp`):** Wave-start leave/resume contract (save before wave 6, mutate heavily mid-wave, leave and restore, verify wave 6 replays bit-for-bit identically) AND live mid-wave boss-wave (wave 10) continuity across 4 islands (riders, boss, crate, car movement, Backwash surge).
- **Real `FTideBoard` (`board_stay.cpp`):** `Keep()` between waves, `Launch()` + mid-wave mutations, `Back()` -> confirm Leave (`M.Answer(true)`), fresh `FTideBoard::Resume()` restoring wave-start state (`Towers`, upgrades, merges, goals, hero, `Taken`, `Book`, Gnorman, and `Support()` buffs including Level-12 Nana Nitro aura), defeat -> `TryAgain()` restoring pre-wave save with `bHelped = true` and `Life >= min(10, Full)`, and corrupt `Kept` string failing cleanly via `Forget()`.

## Findings in Locked Files (Not Edited — Read-Only per Rules)

`TideBoard.cpp` is in the do-not-edit list, so `board_stay.cpp` logs these two reproduced `FTideBoard::Resume()` bugs as `FINDING [...]` lines without modifying `TideBoard.cpp`:

### 1. `Game/Source/WipeoutBuggy/TideBoard.cpp:212` — Hero parked near beach (`8 <= Inland < 20`) resets to level 1 on `Resume()`
- **What happens:** Manual driving (`Steer()` / `Rolls()`) legally allows the car down to `Inland >= 8` (and bridges down to `-120`), whereas `Match::Hire()` requires `Inland >= 20`. When a player saves between waves with the car near the beach (`Inland = 9.08, Rolls = 1`), `Resume()` calls `Game.Hire(K(13), { float(K(3)), float(K(4)) })`, which returns `-1` and leaves the default level-1 hero at `Door()`, losing the hero's `Level`, `Learned`, `Role`, `Kills`, `Dealt`, and position.
- **Suggested change at `Game/Source/WipeoutBuggy/TideBoard.cpp:212-216`:**
```cpp
			const Tide::Point At{ float(K(3)), float(K(4)) };
			int H = Game.Hire(K(13), At);
			if (H < 0) H = Game.Hire(K(13), Game.Door());
			if (H >= 0)
			{
				Tide::Structure& T = Game.Towers[H];
				if (Game.Rolls(At)) T.Pos = T.Goto = At;
				T.Role = FMath::Clamp(K(14),0,Tide::Heroes-1); T.Level = FMath::Clamp(K(15),1,Tide::TopLevel); T.Learned = K(16); if (Of.Num() > 17) T.Under = unsigned(K(17)); T.Kills = K(11); T.Dealt = float(K(12));
			}
```

### 2. `Game/Source/WipeoutBuggy/TideBoard.cpp:221-226` — Setting `T.Merge` inside the build loop shifts or drops neighbours `97..119 px` away
- **What happens:** Plain towers require `97 px` clearance (`Ground()`), while merged towers require `120 px`. A player can legally place a Zap `102 px` from a Cannon and then merge the Cannon with an Ice tower elsewhere; on `Resume()`, `T.Merge` is set on tower 0 immediately inside the loop before tower 1 (`Zap`) is passed to `Game.Build()`, causing `Snap()` to move `Zap` by `20.0 px` (or `Build()` to drop it if no nearby clear spot exists).
- **Suggested change at `Game/Source/WipeoutBuggy/TideBoard.cpp:203-230`:** Build all plain towers first (leaving `T.Merge = -1`), record `(At, K(6), K(7), Step(K(8)), Step(K(9)))` for merged entries, and apply `T.Merge` and `T.Mate` in a second pass after the loop finishes.

*(Note: a third issue initially observed on `9ecd36d3` — missing `Game.Support()` after `Resume()` — is now fixed at `TideBoard.cpp:239` on `befa6b4a`, and is guarded by a passing `Want()` assertion in `board_stay.cpp`.)*

## Proof & Verification

- Clean-cache `bash harness/tide/run-tests.sh`: `58.5s` (`towers`: `all checks passed`, `stay`: `1408 checks passed, 0 failed`, `board_stay`: `73 checks passed, 0 failed`).
- Cached `bash harness/tide/run-tests.sh`: `4.3s`.
- ASan + UBSan `TIDE_SANITIZE=1 TIDE_TEST_BUILD=/tmp/tide-tests-asan bash harness/tide/run-tests.sh`: `0` sanitizer errors, all checks passed.
- Pre-push `bash harness/tide/check.sh`:
  - `good  towers`
  - `good  merges`
  - `good  fuzz`
  - `good  level 1: the average robot wins 80% (should be 68 to 92)`
  - `good  level 2: the average robot wins 56% (should be 48 to 76)`
  - `good  level 3: the average robot wins 18% (should be 4 to 30)`
- `clang++ -Wall -Wextra -Wshadow` clean on `harness/tide/stay.cpp` and `-Werror=shadow` clean on `harness/tide/board_stay.cpp`.

## What Stays Unproven

- Unreal Slate rendering, 3D `TideWorld`/`TideLand`/`TideCrew` visuals, real OS disk I/O in `FSafeFile` (replaced with an in-memory store in `board_stay.cpp`), and gamepad/mouse widget focus paths in `MenuTide`/`TidePaint`.
- Real wall-clock `FTideBoard::Today()` across midnight UTC/local timezone transitions (tested via explicit `Day` values and `Daily(-10..119)`).
