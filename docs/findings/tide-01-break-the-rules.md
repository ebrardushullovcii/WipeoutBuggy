# Tower Defense Job 1: Break the Rules on Purpose

**Branch:** `tide-jobs/01-break-the-rules-vm1` (started at `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`, merged newest `claude/project-thread-u5ix0m` at `befa6b4a191a19e3554555e643a7f99d4d38531d`)  
**Date:** 2 January 2027

## What Was Built

Added `harness/tide/fuzz.cpp`: a standalone ASan+UBSan fuzzer for `Tide::Match` that plays complete games across all **13 islands**, **4 difficulty levels** (Easy, Medium, Hard, Storm), **13 special rules**, **9 heroes**, **15 towers**, **14 merges**, **24 prizes**, random workshop/souvenir sets, endless waves, manual (`Steer`/`Park`) and auto (`Go`) driving, tower and hero abilities, Backwash (`Ring`), Gnorman (`Seat`), crates (`Drop`), undo snapshots (`Match` copy/restore + continuing from restored state), and random **illegal / hostile actions** (NaN/Inf inputs, out-of-range indices, wrong-phase calls, duplicate builds, invalid sells/merges/abilities).

After every action and every simulation chunk, `fuzz.cpp` checks:
- No NaN/Inf in any match, tower, unit, thing, effect, parcel, event, or gnome field.
- No negative lives (`0 <= Life <= Full`), no XP below allowed credit (`Coins >= -Credit()`), `0 <= Charge <= SeaAt()`, `Saved >= 0`.
- Tower & hero invariants (valid types/tiers, 6/2 path limit, single hero last in `Towers`, non-negative `Paid`).
- Nobody stuck (no unit `Age > 240s`, no wave stuck past `300s`).
- Every crate (`Parcel`) reachable by the driver's car via `Route()`.
- Determinism: replaying the same seed produces the exact same `StateHash` (checked on 25% of games during large runs and 100% of regression seeds).

## Bugs Found and Fixed (One Commit Each, Already Merged into `claude/project-thread-u5ix0m`)

1. **`d0b736eb` — Non-finite inputs (`NaN`/`Inf`) and out-of-bounds `Free(Which)`** (`TideDefense.cpp`, `TideHeroes.cpp`)
   - **What was wrong:** `Build`, `Ground`, `Snap`, `Find`, `Square`, `Seat`, `Hire`, `Go`, `Steer`, and `Advance` did not guard against `NaN`/`Inf`, allowing `NaN` steering/positions to poison hero/tower state or loop infinitely, and `Free(Which)` indexed `Islands[Map].Squares` without bounds checking.
   - **Fix:** Reject non-finite `Point`/`Seconds` inputs, clamp/zero non-finite `Steer(Gas, Way)`, and bounds-check `Free(Which)`.
   - **Proof:** `regress:hostile_api_nan_oob`.

2. **`0bfd62a4` — `Prize::Sea` left `Charge > SeaAt()`** (`TideRules.cpp`)
   - **What was wrong:** Taking `Prize::Sea` lowered `SeaAt()` by 10 (e.g. `30 -> 20`), leaving an existing `Charge` above the new cap (`25/20`).
   - **Fix:** Clamp `Charge = std::min(Charge, SeaAt())` in `Match::Take`.
   - **Proof:** `regress:prize_sea_charge_clamp_seed24` (`seed=24`).

3. **`3e82e2a5` — Out-of-range `Slot` in `Match::Ability` fired wrong hero ability / `Clap()`** (`TideTowers.cpp`)
   - **What was wrong:** `Match::Ability(Index, Slot)` only checked `Slot` as a boolean, so `Use(H, -1)` or `Use(H, 2)` was accepted, indexing `Encore` with `T.Role*2 + Slot` and triggering `Prize::Applause` `Clap()`.
   - **Fix:** Reject `Slot < 0 || Slot > 1` in `Match::Ability`.
   - **Proof:** `regress:hero_invalid_ability_slot`.

4. **`ecacfb9e` — `Prize::Piggy` subtracted negative interest when in Clamantha debt** (`TideDefense.cpp`)
   - **What was wrong:** End-of-wave `Prize::Piggy` interest computed `std::min(80, int(std::lround(Coins * 0.06f)))` without a `0` floor, reducing `Saved` wave pay when `Coins < 0` on Bank B2/B4 Clamantha credit.
   - **Fix:** Clamp `Prize::Piggy` bonus to `std::clamp(..., 0, 80)`.
   - **Proof:** `regress:piggy_no_negative_interest`.

5. **`15ade8db` — Selling Clamantha Bank or Dividend Day rollback broke `Coins >= -Credit()`** (`TideTowers.cpp`, `TideAttack.cpp`)
   - **What was wrong:** Selling a discounted Bank B2/B4 while deep in debt (when `Paid * 3 / 4 < Credit()`) dropped `Credit()` to 0 while leaving `Coins < 0`; similarly `Dividend Day` could leave `Coins < -Credit()`.
   - **Fix:** Reject `Sell()` when `Coins + Refund` would fall below the remaining `-Credit()`, and guard the Dividend Day path.
   - **Proof:** `regress:sell_bank_keeps_credit_invariant`.

6. **`3b62681a`, `a6da5f8d`, `0675fa74`, `2ce5360d` — Car trapped / unreachable crates in narrow `Rolls()` corridors** (`TideHeroes.cpp`)
   - **What was wrong:** Manual driving (`Steer()` / `Rolls()`) allows narrower clearance (`Inland >= 8`, tower distance `>= DriveWide + 2 = 52`) and continuous movement than `Match::Route()`'s coarse `Cell = 20` grid (`Inland >= 14`, tower distance `>= DriveWide + 16 = 66`), leaving a car that drove near the shore or between towers unable to route back out to crates or `Door()`.
   - **Fixes:**
     - `3b62681a`: Add `Rolls()` clearance fallback in `Match::Route()` (`seeds 3, 4, 9, 16`).
     - `a6da5f8d`: Switch to A* + cached `Cell = 10` `Rolls()` fallback (`seeds 6, 8`).
     - `0675fa74`: Allow diagonal step in `Cell = 10` when midpoint is `Passable` (`seeds 15, 24`).
     - `2ce5360d`: Seed A* from all visible open cells within `2 * GridCell` so an isolated closest Euclidean cell next to a tower/shore wedge cannot trap routing (`seed 509`).
   - **Proof:** `regress:car_route_crate_seed{3,4,6,8,9,15,16,24,31,509,1075,1458,1462,1488,5053}` (all 15 pass).

7. **`cbd87b22` — Building a tower on/around an active crate trapped the crate** (`TideDefense.cpp`)
   - **What was wrong:** `Match::Build()` did not check active `Parcels`, so building directly on top of a crate or walling it off made the crate unreachable by the car.
   - **Fix:** After `Build()`, slide any trapped/unreachable `Parcel` to the nearest reachable `Rolls()` point on the car's (or `Door()`'s) side.
   - **Proof:** `regress:build_on_crate_slides_crate_out`, `regress:build_does_not_trap_crate_seed14` (`seed=14`).

8. **`51a2c550` — Infinite loop in `Match::Deal()` under `Piggy bank` when `< 3` eligible prizes remain** (`TideRules.cpp`)
   - **What was wrong:** `Deal()` only checked `Prized() > Prizes - 3`, but `Piggy bank` (`Pay() <= 0`) excludes 3 income prizes (`Tips`, `Piggy`, `Wanted`), leaving only 21 eligible prizes; once `Prized() == 19`, `while (Got < 3)` spun forever.
   - **Fix:** Count eligible prizes upfront and return `false` if fewer than 3 remain.
   - **Proof:** `regress:deal_piggy_bank_no_infinite_loop`.

9. **`9e8937b0` — `Build()` walling the driver's car off from `Door()` trapped the car** (`TideDefense.cpp`)
   - **What was wrong:** `Build()` only nudged the car if `Distance(CarPos, P) < DriveWide + 22`, leaving the car walled off if a slightly farther tower closed the last gap.
   - **Fix:** After `Build()`, if `Route(CarPos, Door())` cannot reach `Door()`, slide the car to the nearest `Rolls()` point reachable from `Door()`.
   - **Proof:** `regress:car_route_crate_seed6`, `seed8`.

## Open / Remaining Rare Edge Case (Reported, Not Forced)

- An experimental follow-up (`00f6e7e7`, reverted in `5ddfda35`, and refined in `34fb1497`) tried preferring non-snapped `Cell = 10` over `Cell = 20` when `Cell = 20` snapped across a wall. Even with a `SnapDist > DriveWide` guard, it fixed `seed=1488` and passed `31, 1075, 5053`, but caused 2/1,000 regressions on `map=8` (`Sandcastle` moat pockets, `seeds 438, 594`). Per the Tower Defense thread's note, `TideHeroes.cpp` was restored to `befa6b4a`.
- On `befa6b4a`, **1,999 / 2,000** contiguous games (`seeds 1..2000`, `500` determinism replays) pass cleanly with zero ASan/UBSan issues, zero NaNs, zero negative lives/XP, zero stuck units/waves, and zero determinism mismatches. One rare `1/2000` crate-reachability case remains open: `seed=594` (`map=8` Sandcastle, `lvl=1`, `play=2`, `wave=20`, car manually steered into a tight pocket at `(956.16, 695.37)` beside the central moat ring).

## Proof & Verification

### 1. Pre-Push Check (`bash harness/tide/check.sh`)
Verified on merged tip (`befa6b4a` + `harness/tide/fuzz.cpp` regression list):
- `good  towers` (`all checks passed`)
- `good  merges`
- `good  fuzz` (40 games + hostile API sweep)
- `good  level 1: the average robot wins 80% (should be 68 to 92)`
- `good  level 2: the average robot wins 57% (should be 48 to 76)`
- `good  level 3: the average robot wins 17% (should be 4 to 30)`

### 2. Fuzz Sweeps & Regression Suite
- **ASan + UBSan build** (`g++ -std=c++20 -O3 -march=native -g -Wshadow -fsanitize=address,undefined -fno-omit-frame-pointer -pthread`):
  - `seeds 1..350` (on `2ce5360d`): `350/350` passed (`88` determinism checks, `0` failures, `7m51s`).
  - `seeds 351..700` (on `2ce5360d`): `350/350` passed (`88` determinism checks, `0` failures, `8m23s`).
  - `seeds 701..1025` (on `2ce5360d`): `325/325` passed (`82` determinism checks, `0` failures, `6m50s`).
  - `seeds 1026..1350` (on `2ce5360d`): `325/325` passed (`82` determinism checks, `0` failures, `7m50s`).
  - `seeds 1676..2000`: `325/325` passed (`82` determinism checks, `0` failures, `8m35s`).
  - Zero AddressSanitizer or UndefinedBehaviorSanitizer errors across **1,675+ full ASan+UBSan games** and all regression tests.
- **Full 2,000-game sweep on merged `befa6b4a` (`harness/build/tide/fuzz 2000 1`, `3m12s`):**
  - `1,999/2,000` passed (`500` determinism replays checked, `0` crashes/NaNs/negative XP/lives/stuck/determinism bugs, `1` rare `map=8` moat-pocket crate case `seed=594`).
- **Regression suite (`fuzz regress`, 23 checks including `3, 4, 6, 8, 9, 14, 15, 16, 24, 31, 509, 1075, 1458, 1462, 1488, 5053`):** `23/23` passed (`0 failures`).
- **Compiler checks:** `clang++` with `harness/Makefile` `GAME_FLAGS` (`-Werror=shadow`, `-Werror=mismatched-tags`, `-Werror=c++11-narrowing`, etc.) clean on all 5 modified `Tide*.cpp` files; `-Wall -Wextra -Wshadow` clean on `harness/tide/fuzz.cpp`.

## What Stays Unproven

- Unreal-only rendering/UI layers (`TideWorld`, `TideLand`, `TideCrew`, `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`) were not compiled or fuzzed in Job 1.
- The rare `1/2000` `Sandcastle` moat-pocket crate-reachability case (`seed=594`) remains open after reverting the experimental `Route()` snap override per the Tower Defense thread's note.
- Real MSVC compilation on Windows (approximated via `clang++` with `harness/Makefile` `GAME_FLAGS`).
