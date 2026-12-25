# Untested Code Audit (`Game/Source/WipeoutBuggy`)

Measured LLVM source-based line coverage (`clang++ -fprofile-instr-generate -fcoverage-mapping`, `llvm-profdata-18`, `llvm-cov-18`) across all 344 `.cpp` files compiled into the headless C++ harness on `origin/next` (`d8ec6f49` baseline, with new tests verified on `458b2bd2`).

## Executive Summary

| Suite | Files | Covered / Total Lines | Line Coverage |
|---|---:|---:|---:|
| GitHub CI (`saves` + `first-look.txt` + `against-unreal.txt`) | 344 | 21,532 / 95,690 | **22.5%** |
| All 32 pre-existing `harness/scenarios/*.txt` + `saves` | 344 | 42,540 / 95,690 | **44.5%** |
| + PR #404 (4 new scenarios: 5 maps/bosses, 7 races, 15 reactions, movement weapons + 11 cars) | 344 | 46,530 / 95,690 | **48.6%** (+3,990 lines) |
| + PR #413 (`harness/Mechanics.cpp`: all 15 car tricks, ShoppingCart, Grandpa, Goat, Endless rules) | 344 | — | **+1,310+ net lines** across target gameplay files alone |

### Baseline Breakdown by Category (All 32 Pre-existing Scenarios + `saves`)

| Category | Files | Covered / Total Lines | Coverage |
|---|---:|---:|---:|
| Gameplay / simulation / state / rules | 225 | 35,771 / 66,323 | 53.9% |
| F1 debug / tuning pages (`*Page.cpp`, `TunePanel.cpp`) | 50 | 2,710 / 4,870 | 55.6% |
| Audio (`*Sound.cpp`, `*Music.cpp`) | 6 | 404 / 1,024 | 39.5% |
| UI / Slate / visual / camera / mesh | 54 | 2,911 / 13,795 | 21.1% |
| Built-in Unreal test actors (`*Test.cpp`) | 9 | 744 / 9,678 | 7.7% |

*(Three Unreal-only files excluded from `harness/Makefile` — `PlantDraw.cpp`, `FilmTape.cpp`, `SpeedMaterials.cpp` — cannot be measured in the headless harness.)*

---

## Ranked High-Risk Uncovered Gameplay Areas (Worst First)

Ranked by severity of what can fail silently (crashes, softlocks, unwinnable maps/bosses, broken loadout state, broken races) and uncovered line count.

### 1. The 5 Newer Arena Maps, Their Hazards & Their 5 Final Bosses (~4,600 uncovered lines)

**Why it was #1 risk:** Zero pre-existing scenarios played `Ship`, `Corn`, `Airport`, `Ski`, or `Moon` end-to-end (`redwater-and-dam.txt` only covered `Coast`, `Redwater`, `Dam`). A crash, softlock, broken hazard, or broken `EndBossEndsRound` (`PlanetGouda`) on any of the five newer maps had no scenario coverage.

**Covered by PR #404 (`harness/scenarios/new-maps-and-bosses.txt`, +1,969 lines):**

| File | Baseline (32 scenarios) | After PR #404 | Delta |
|---|---:|---:|---:|
| `Game/Source/WipeoutBuggy/FreshFights.cpp` | 17 / 1,063 (1.6%) | 485 / 1,063 (**45.6%**) | +468 |
| `Game/Source/WipeoutBuggy/FreshBosses.cpp` | 114 / 706 (16.1%) | 337 / 706 (**47.7%**) | +223 |
| `Game/Source/WipeoutBuggy/AirportTrick.cpp` | 8 / 334 (2.4%) | 196 / 334 (**58.7%**) | +188 |
| `Game/Source/WipeoutBuggy/MapTrick.cpp` | 41 / 238 (17.2%) | 212 / 238 (**89.1%**) | +171 |
| `Game/Source/WipeoutBuggy/ShipTrick.cpp` | 10 / 247 (4.0%) | 179 / 247 (**72.5%**) | +169 |
| `Game/Source/WipeoutBuggy/SkiTrick.cpp` | 14 / 364 (3.8%) | 158 / 364 (**43.4%**) | +144 |
| `Game/Source/WipeoutBuggy/CornField.cpp` | 0 / 135 (0.0%) | 130 / 135 (**96.3%**) | +130 |
| `Game/Source/WipeoutBuggy/CornTrick.cpp` | 9 / 284 (3.2%) | 136 / 284 (**47.9%**) | +127 |
| `Game/Source/WipeoutBuggy/MoonTrick.cpp` | 8 / 173 (4.6%) | 120 / 173 (**69.4%**) | +112 |
| `Game/Source/WipeoutBuggy/ShipRest.cpp` | 0 / 32 (0.0%) | 14 / 32 (**43.8%**) | +14 |

All 11 variants (`*_Early` waves 1–5 + `*_Boss` wave 30 boss defeats on `Ship`, `Corn`, `Airport`, `Ski`, `Moon` + `Dam_Finale`) passed with 0 crashes, 0 broken rounds, and 0 stuck rounds.

---

### 2. All 15 Active Car Tricks, Remaining Cars & Thrown Road Items (~1,900 uncovered lines)

**Why it was #2 risk:** `cars.txt` only ran 3 of 16 cars (`Buggy`, `Motorcycle`, `MonsterTruck`), `ItemActs.cpp` (Grandpa & Angry Goat ground behavior) was at **0.0%** in the pre-existing scenario baseline, and no scenario triggered active car tricks (`CarTrick.cpp`, `CarTricksMore.cpp`, `NewCarTricks.cpp`, `HomeCarTricks.cpp`).

**Covered by PR #404 (`harness/scenarios/movement-weapons-and-cars.txt`) and PR #413 (`harness/Mechanics.cpp`, wired into GitHub CI):**

| File | Baseline (32 scenarios) | After PR #404 | `play mechanics` (PR #413) |
|---|---:|---:|---:|
| `Game/Source/WipeoutBuggy/ItemActs.cpp` | 0 / 173 (0.0%) | 0.0% | **163 / 173 (94.2%)** |
| `Game/Source/WipeoutBuggy/HomeCarTricks.cpp` | 11 / 347 (3.2%) | 15.9% | **304 / 347 (87.6%)** |
| `Game/Source/WipeoutBuggy/CarTrick.cpp` | 45 / 140 (32.1%) | 35.0% | **116 / 140 (82.9%)** |
| `Game/Source/WipeoutBuggy/CarTricksMore.cpp` | 61 / 441 (13.8%) | 13.8% | **317 / 441 (71.9%)** |
| `Game/Source/WipeoutBuggy/NewCarTricks.cpp` | 11 / 510 (2.2%) | 10.4% | **350 / 510 (68.6%)** |
| `Game/Source/WipeoutBuggy/Items.cpp` | 121 / 389 (31.1%) | 31.1% | **254 / 389 (65.3%)** |
| `Game/Source/WipeoutBuggy/NewCars.cpp` | 113 / 358 (31.6%) | **311 / 358 (86.9%)** | 53.4% |
| `Game/Source/WipeoutBuggy/HomeCars.cpp` | 23 / 114 (20.2%) | **85 / 114 (74.6%)** | 37.7% |
| `Game/Source/WipeoutBuggy/CarCart.cpp` | 21 / 25 (84.0%) | 84.0% | **25 / 25 (100.0%)** |

*(Note: PR #387 also landed `every-weapon-and-item.txt` on `next` after the `d8ec6f49` baseline, adding basic thrown-item runs; `Mechanics.cpp` explicitly asserts Grandpa's sleep-below-4 vs wake-at-4 threshold and Goat's aim/chase/butt/refill invariants in CI.)*

---

### 3. Endless Mode Elemental Reactions & Loadout Swaps / Undo / Tower Sell & Move (~800 uncovered lines)

**Why it was #3 risk:** `endless.txt` ran a generic Coast robot without covering all 6 elemental states or testing weapon/effect swaps, Undo (including the owner's rule that Undo preserves a merged weapon's grown `BornIn` size), dual-path tier-6 towers, or selling/moving merged tower halves.

**Covered by PR #404 (`harness/scenarios/endless-reactions.txt`, +542 lines) and PR #413 (`harness/Mechanics.cpp`):**

| File | Baseline (32 scenarios) | After PR #404 / PR #413 |
|---|---:|---:|
| `Game/Source/WipeoutBuggy/EndlessReactions.cpp` | 38 / 650 (5.8%) | **573 / 650 (88.2%)** (PR #404) |
| `Game/Source/WipeoutBuggy/Endless.cpp` | 68 / 232 (29.3%) | **200 / 232 (86.2%)** (PR #413) |

---

### 4. The 5 Untested Race Tracks & Track-Specific Race Mechanics (~800 uncovered lines)

**Why it was #4 risk:** `races.txt` only ran `SaltRush` and `PipeDream`. `DownTheDrain`, `AbandonShip`, `ShortCut`, `FinalBoardingCall` (`RacePlane.cpp`, `RaceBelts.cpp`), and `BlackRun` had zero scenario coverage.

**Covered by PR #404 (`harness/scenarios/all-races.txt`, +472 lines):**

| File | Baseline (32 scenarios) | After PR #404 | Delta |
|---|---:|---:|---:|
| `Game/Source/WipeoutBuggy/RacePlane.cpp` | 47 / 321 (14.6%) | 279 / 321 (**86.9%**) | +232 |
| `Game/Source/WipeoutBuggy/RaceBelts.cpp` | 46 / 157 (29.3%) | 147 / 157 (**93.6%**) | +101 |
| `Game/Source/WipeoutBuggy/RaceCorn.cpp` | 6 / 58 (10.3%) | 57 / 58 (**98.3%**) | +51 |
| `Game/Source/WipeoutBuggy/RaceLean.cpp` | 30 / 81 (37.0%) | 66 / 81 (**81.5%**) | +36 |
| `Game/Source/WipeoutBuggy/FadingAir.cpp` | 27 / 60 (45.0%) | 49 / 60 (**81.7%**) | +22 |
| `Game/Source/WipeoutBuggy/RaceTrack.cpp` | 141 / 150 (94.0%) | 150 / 150 (**100.0%**) | +9 |

---

### 5. Movement-Triggered Weapon Evolutions & Super Weapon (~300 uncovered lines)

**Why it was #5 risk:** `promises-evolutions.txt` and `promises-super-weapons.txt` only ran 25 seconds, leaving movement/drift/loop-triggered weapons barely exercised (`WeaponWalkies.cpp` 9.2%, `WeaponFryingPan.cpp` 22.8%, `WeaponFireTornado.cpp` 33.6%).

**Covered by PR #404 (`harness/scenarios/movement-weapons-and-cars.txt`):**

| File | Baseline (32 scenarios) | After PR #404 | Delta |
|---|---:|---:|---:|
| `Game/Source/WipeoutBuggy/WeaponWalkies.cpp` | 13 / 141 (9.2%) | 140 / 141 (**99.3%**) | +127 |
| `Game/Source/WipeoutBuggy/WeaponFireTornado.cpp` | 39 / 116 (33.6%) | 115 / 116 (**99.1%**) | +76 |
| `Game/Source/WipeoutBuggy/WeaponFryingPan.cpp` | 36 / 158 (22.8%) | 111 / 158 (**70.3%**) | +75 |

---

## Remaining Uncovered / Low-Coverage Gameplay Areas (Follow-Up Backlog)

These gameplay files still have substantial uncovered branches after PR #404 and PR #413 and are worth targeting next:

| Priority | File(s) | Current Coverage | What Remains Uncovered |
|---:|---|---:|---|
| 1 | `Bosses.cpp`, `BossMoves.cpp`, `FreshFights.cpp` | 10.8% / 26.7% / 45.6% | Longer boss fights that let mid/end bosses execute all special attacks, enrage phases, and minion/hazard spawns instead of dying immediately to super weapons |
| 2 | `FinaleEnd.cpp`, `DrainFlood.cpp` | 1.6% / 21.7% | Dam finale ending sequence (golden-board ride vs wave-swallow ending) and full flood stages |
| 3 | `TowTower.cpp` | 17.7% | `TowTruck` hooking and towing a tower to a new site mid-round |
| 4 | `FindsGnorman.cpp`, `FindsWheel.cpp` | 29.4% / 40.4% | Driving onto Gnorman statues to trigger boss soak and spinning the Prize Wheel on Coast |
| 5 | `RaceFlight.cpp`, `RaceMemory.cpp`, `RaceSpeed.cpp` | 8.3% / 0.0% / 18.1% | Race post-flight camera/sequence, race memory/records across repeated runs, and race speed telemetry |
| 6 | `SmallNewMaps.cpp`, `SmallCoast.cpp`..`SmallMoon.cpp`, `Wildlife.cpp`, `SoftSpots.cpp` | 0.0%–3.9% | Map-specific small surprises, wildlife encounters, and soft-spot physics traps |
| 7 | `SpecialEnemies.cpp`, `SpecialStunts.cpp` | 44.0% / 47.0% | Isolated tests for each of the newer special enemy archetypes (`Beachcomber`, `MelonDad`, `WorriedMum`, `Sneak`, `Hitchhiker`, `Builder`, `BalloonSeller`, `Lullaby`, `Twins`, `TireRoller`) |
| 8 | `RoundController.cpp`, `Problems.cpp` | 29.1% / 35.9% | Interactive controller input paths, pause/menu transitions, and problem-reporter edge cases |
| 9 | `PlantDraw.cpp`, `FilmTape.cpp`, `SpeedMaterials.cpp`, `*Screen.cpp`, `*Hud.cpp` | 0%–21% | Unreal rendering, Slate widgets, and video capture — requires Unreal Editor/packaged builds, not the headless harness |

---

## Test Failures Found on Today's Code

None of the new tests failed on `origin/next` (`458b2bd2`):
- All 47 variants across the 4 new scenarios in PR #404 finished with **0 crashes, 0 broken rounds, and 0 stuck rounds**.
- All 7 forked test groups in PR #413 (`python3 harness/harness.py mechanics`) passed (**7/7 passed**), verifying finite transforms/health, Grandpa sleep/wake rules, Goat aiming/chase/butt, and Endless swap/undo/tier-6/sell/move/merged-split invariants.

---

## How to Reproduce

### Run the new tests

```bash
# C++ mechanics test suite (all 15 active car tricks, ShoppingCart, Grandpa, Goat, Endless rules; ~5 s)
python3 harness/harness.py build
python3 harness/harness.py mechanics

# New scenario suites (requires all 15 exported maps in harness/maps/)
python3 harness/harness.py run harness/scenarios/new-maps-and-bosses.txt -n 1 --fps 60
python3 harness/harness.py run harness/scenarios/all-races.txt -n 1 --fps 60
python3 harness/harness.py run harness/scenarios/endless-reactions.txt -n 1 --fps 60
python3 harness/harness.py run harness/scenarios/movement-weapons-and-cars.txt -n 1 --fps 60
```

### Measure LLVM coverage locally

```bash
# Requires clang-18, llvm-profdata-18, llvm-cov-18, and libclang-rt-18-dev
make -C harness OUT=/tmp/cov_build GAME=../Game/Source/WipeoutBuggy -j$(nproc) \
  FLAGS='-std=c++20 -fms-extensions -O1 -march=native -g1 -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -DWB_HARNESS=1 -w -Iengine -I/tmp/cov_build/inc -I../Game/Source/WipeoutBuggy -fprofile-instr-generate -fcoverage-mapping' \
  WRAP='-Wl,--wrap=_ZN10ARoundGame12SurferBeatenER7FSurferRK11FDamageFrom -Wl,--wrap=_ZN6ACrowd4DrawEf -Wl,--wrap=_ZN8AArsenal4DrawEf -Wl,--wrap=_ZN10UPuffField3AddERK5FPuff -Wl,--wrap=_ZN10UPuffField7AdvanceEf -fprofile-instr-generate'

mkdir -p /tmp/cov_prof
HARNESS_BUILD=/tmp/cov_build LLVM_PROFILE_FILE=/tmp/cov_prof/%p-%m.profraw \
  python3 harness/harness.py mechanics
llvm-profdata-18 merge -sparse /tmp/cov_prof/*.profraw -o /tmp/cov.profdata
llvm-cov-18 export /tmp/cov_build/play -instr-profile=/tmp/cov.profdata --summary-only > /tmp/cov_summary.json
```
