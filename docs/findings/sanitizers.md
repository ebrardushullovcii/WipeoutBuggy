# AddressSanitizer and UndefinedBehaviorSanitizer audit

**Findings by an agent, 25 December 2026.** Not decided by the owner. Headless C++ harness audit of `Game/Source/WipeoutBuggy` against `next` (initial sweep on `a3a99d92` with PR #313 stand-ins, re-checked on `842b0c5b`, fixes verified on `45dff962`, rebased onto `8944df2f`). All three real game findings are fixed in **PR #369** (`fix/sanitizer-signed-overflows`, one commit per finding, GitHub checks green).

---

## Summary

- **AddressSanitizer memory errors:** **0** across all 8 defense maps, all 7 race tracks, 16 scenarios in `harness/scenarios/`, a content stress test (all 15 towers, 46 weapons/merges, 20 effects), a 30-wave + endless round from wave 1, and a 30-endless-waves run (waves 30–60, 115,403 kills). No heap/stack buffer overflow, use-after-free, double-free, or out-of-bounds `TArray` access was observed.
- **UndefinedBehaviorSanitizer errors in `Game/Source/WipeoutBuggy`:** **3** signed 32-bit integer overflows, all fixed in **PR #369** with zero player-visible behaviour or balance changes.
- **Errors in harness stand-ins:** **1** LeakSanitizer category (`harness/engine/Engine.cpp:35` `NewObject_` has no UObject garbage collector for transient `UStaticMesh` objects).
- **Noise:** **None.**

---

## 1. Real errors in `Game/Source/WipeoutBuggy` (worst first, fixed in PR #369)

### 1.1 Surfer overlap separation tie-breaker overflows signed `int32` once `Id >= 20506`
- **Where:** `Game/Source/WipeoutBuggy/CrowdFast.cpp:113-114` (`FCrowdFast::StepCrowd`)
- **UBSan report:**
  `runtime error: signed integer overflow: 20823 * 104729 cannot be represented in type 'int'`
- **Cause:** When two surfers sit within 1 cm (`D2 < 1.f`), separation picks a deterministic push direction using `(MeId * 7919) % 13 - 6` and `(MeId * 104729) % 13 - 6`. Because `FSurfer::Id` increments monotonically for every surfer spawned in a round, `MeId * 104729` overflows `int32` once `MeId >= 20506` (`2147483647 / 104729 = 20505`). Beyond UB, wrapping negative turns `% 13 - 6` from `[-6, +6]` into `[-18, -6]`.
- **Failing case / reproducer:** `harness/scenarios/target.txt` (seed 1) or a 30-wave + endless round on `Coast` (seed 1) under `-fsanitize=address,undefined` once cumulative spawned surfers exceed 20,505.
- **Fix (PR #369, commit `d1f7ef52`):** Promote `MeId` to `int64` before multiplying (`int64(MeId) * 7919` / `int64(MeId) * 104729`), matching `SpeedLate.cpp:39`.

### 1.2 Water window subtracts `MAX_int32` sentinel before checking it
- **Where:** `Game/Source/WipeoutBuggy/Sea.cpp:390` (`ASea::MoveWindow`, reported inside `FIntPoint::operator-` at `harness/engine/CoreMath.h:53`)
- **UBSan report:**
  `runtime error: signed integer overflow: -187 - 2147483647 cannot be represented in type 'int32' (aka 'int')`
- **Cause:** `ASea::Corner` is initialized to sentinel `FIntPoint(MAX_int32, 0)` (`Sea.h:112`). `MoveWindow` computed `const FIntPoint D = Want - Corner;` before checking `Corner.X == MAX_int32`, underflowing `int32` on tick 1 whenever `Want.X < 0` even though `D` is unused when `bFresh` is true.
- **Failing case / reproducer:** Any defense map round on tick 1 with negative `Want.X` — e.g., `harness/scenarios/first-look.txt` (Coast, seed 1) under `-fsanitize=address,undefined`.
- **Fix (PR #369, commit `3f06f351`):** Check `const bool bFirst = Corner.X == MAX_int32;` first and skip `Want - Corner` when `bFirst` is true.

### 1.3 Subsystem RNG seed derivation overflows signed `int32` on large `Round->Seed()`
- **Where:**
  - `Game/Source/WipeoutBuggy/Arsenal.cpp:65` (`AArsenal::Setup`) and `Arsenal.cpp:79` (`AArsenal::Start`)
  - `Game/Source/WipeoutBuggy/LootField.cpp:28` (`ALootField::Setup`) and `LootField.cpp:75` (`ALootField::Clear`)
  - `Game/Source/WipeoutBuggy/Surprises.cpp:65` (`ASurprises::NewRound`)
- **UBSan reports:**
  - `Arsenal.cpp:65` / `:79`: `runtime error: signed integer overflow: 1613575100 * 31 cannot be represented in type 'int'`
  - `LootField.cpp:28` / `:75`: `runtime error: signed integer overflow: 1613575100 * 13 cannot be represented in type 'int'`
  - `Surprises.cpp:65`: `runtime error: signed integer overflow: 1613575100 * 19 cannot be represented in type 'int'`
- **Cause:** `ARoundGame::BeginPlay()` seeds `RoundSeed = FMath::Rand()`, which ranges up to `MAX_int32` on Linux/macOS and in the harness (and arbitrary `int32` via `-Seed=` or `RoundSave`). Multiplying `Round->Seed()` by `31`, `13`, or `19` in signed `int32` overflows for >92% of seeds.
- **Failing case / reproducer:** Every defense map round at `BeginPlay` — e.g., `harness/scenarios/first-look.txt` (Coast, seed 1) under `-fsanitize=address,undefined`.
- **Fix (PR #369, commit `45e2f238`):** Compute the linear mix in `uint32` and cast back to `int32` (`int32(uint32(Round->Seed()) * Ku + Cu)`), keeping identical 32-bit seed values with well-defined C++20 wrap-around semantics.

### Unhit sibling sites (code audit only, not modified in PR #369)
These share the same signed-overflow pattern but were not triggered during the harness runs (and some sit in files touched by other PRs):
- `Game/Source/WipeoutBuggy/Crowd.cpp:1042`: `(S.Id * 7919) % 13 - 6.f, (S.Id * 104729) % 13 - 6.f` (fallback separation path when `PrecomputedAway` is null).
- `Game/Source/WipeoutBuggy/Finds.cpp:218`: `Dice.Initialize(Round->Seed() * 17 + 3)`.
- `Game/Source/WipeoutBuggy/RoundSave.cpp:396`: `R.RoundSeed * 13 + 5`.
- `Game/Source/WipeoutBuggy/RoundTest.cpp:71`: `Dice.Initialize(Seed * 7919)`.
- `Game/Source/WipeoutBuggy/SpeedTest.cpp:1375`, `SpeedTest.cpp:1422`: `Dice.Initialize(Scene.Seed * 7919 + 17)`.
- Large-seed additions that can overflow near `MAX_int32`: `Endless.cpp:45` (`Seed() + 977`), `CrowdWalk.cpp:123` (`Seed() + Open`), `RoundGame.cpp:317` (`RoundSeed + 77 + OfWave * 131`), `TowerActor.cpp:225` (`Seed() + InIndex * 31 + 7`).

---

## 2. Errors in harness stand-ins

- **LeakSanitizer (`ASAN_OPTIONS=detect_leaks=1`):** Reported 744 bytes (6 allocations) in `hand-placed.txt` and 496 bytes (4 allocations) in a `SaltRush` race, all allocated through `NewObject_` at `harness/engine/Engine.cpp:35` (specifically `UStaticMesh` instances created by `FLightShapes::For` in `LightShapes.cpp:139` with no UObject garbage collector in the headless stand-in). Zero non-`NewObject_` direct leaks in `Game/Source/WipeoutBuggy`.
- Note: The UBSan location `harness/engine/CoreMath.h:53:332` (`FIntPoint::operator-`) was not a stand-in bug; its caller was `ASea::MoveWindow` (`Sea.cpp:390`) subtracting `MAX_int32`.

---

## 3. Noise

None. No spurious ASan or UBSan diagnostics appeared.

---

## 4. Coverage: what ran clean, what found something, and what was not tested

### Defense maps (all 8)
| Map | Waves tested | Before PR #369 | Notes |
|---|---|---|---|
| `Coast` | 1–16, 29–30, 1–35, 30–60 | Hit #1 (long/target), #2, #3; 0 ASan | Re-verified **clean** (0 ASan, 0 UBSan) after PR #369 on `first-look`, `ice-cream-truck`, and `endless-30` (waves 30–60) |
| `Redwater` | 1–16, 29–30, 1–28 (`redwater-and-dam`) | Hit #2, #3; 0 ASan | Finale wave 30 won cleanly |
| `Dam` | 1–16, 29–30, 1–24 (`redwater-and-dam`) | Hit #2, #3; 0 ASan | Finale wave 30 won cleanly |
| `Ship` | 1–16, 29–30 | Hit #2, #3; 0 ASan | Finale wave 30 won cleanly |
| `Corn` | 1–16, 29–30 | Hit #2, #3; 0 ASan | Finale wave 30 won cleanly |
| `Airport` | 1–16, 29–30 | Hit #2, #3; 0 ASan | Finale wave 30 won cleanly |
| `Ski` | 1–16, 29–30 | Hit #2, #3; 0 ASan | Finale wave 30 won cleanly |
| `Moon` | 1–16, 29–30 | Hit #2, #3; 0 ASan | Finale wave 30 ran to tank burst cleanly |

### Race tracks (all 7)
| Track | Result |
|---|---|
| `SaltRush`, `PipeDream`, `DownTheDrain`, `AbandonShip`, `ShortCut`, `FinalBoardingCall`, `BlackRun` | **All 7 ran clean:** 0 ASan errors, 0 UBSan errors (`all-races` and `races.txt`) |

### Scenarios in `harness/scenarios/`
- **Ran clean (0 ASan, 0 UBSan):** `races.txt` (before & after); `first-look.txt` and `ice-cream-truck.txt` (re-verified after PR #369).
- **Hit only Findings #2 and/or #3 before PR #369 (0 ASan):** `against-unreal.txt`, `cars.txt`, `endless.txt`, `first-look.txt`, `hand-placed.txt`, `last-waves.txt`, `merged.txt`, `players.txt`, `ramming.txt`, `redwater-and-dam.txt` (waves 1–28/24 before 300s `-O1` timeout), `tower-duel.txt`, `towers-one-by-one.txt`, `whale-drop.txt`.
- **Hit Findings #1, #2, and #3 before PR #369 (0 ASan):** `target.txt` (waves 1–26/29 before 300s `-O1` timeout).
- **Extra content stress test:** Custom scenario covering all 15 towers (6/2 and 2/6), all 46 weapons/super weapons, all 20 effects, and all non-boss enemies + mid-boss: hit only Findings #2 and #3 before PR #369; 0 ASan errors.

### Long round & 30 endless waves
- **Before PR #369:** `Coast`, Easy, `expert`, `garage: 2`, `waves: endless 20` (from wave 1) reached wave 35 (all 30 normal waves + 4 completed endless waves) before the 300s `-O1` cap — hit Findings #1 (`CrowdFast.cpp:114`), #2, and #3; 0 ASan errors.
- **After PR #369:** `Coast`, Easy, `expert`, `garage: 2`, maxed towers + 6 super weapons, waves 30–60 (`endless: true`, `last_wave: 60`, `real_seconds: 540`) completed wave 30 + **29 full endless waves** and reached **wave 60** (**115,403 kills**, `FSurfer::Id` > 115,000) before the 540s cap — **0 ASan errors, 0 UBSan errors**.

### What was not tested
- `harness/scenarios/fix-friendly-fire.txt` (merged into `next` in PR #355 after the sanitizer sweep finished; ran only via standard build/CI on `next`).
- Completion of the 30th endless wave itself (the post-fix `endless-30` run completed 29 endless waves and was partway through wave 60 at the 540s `real_seconds` timeout under `-O1`).
- `redwater-and-dam.txt` and `target.txt` did not complete waves 29–30 inside the single 300s `-O1` cap (waves 29–30 on `Coast`, `Redwater`, and `Dam` were covered in the separate finale run).
- Unreal Engine Editor / Windows MSVC build and runtime (Linux Clang headless harness only).
- Unhit sibling signed-arithmetic sites listed above.

---

## 5. How to repeat this build and sweep

### Prerequisites (Ubuntu / Debian)
```bash
sudo apt-get install -y clang make zlib1g-dev libclang-rt-18-dev llvm-18
```

### Build the sanitizer harness
Build into a separate output directory (`build-san`) so the normal release build (`harness/build`) stays intact:
```bash
make -C harness OUT=build-san GAME=../Game/Source/WipeoutBuggy -j"$(nproc)" \
  CXX="clang++ -fsanitize=address,undefined" \
  FLAGS="-std=c++20 -fms-extensions -O1 -g -fno-omit-frame-pointer -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -w -Iengine -Ibuild-san/inc -I../Game/Source/WipeoutBuggy"
```

### Run scenarios with symbolized per-PID logs
Using `log_path` ensures sanitizer diagnostics from `harness/race.py` subprocesses (which use `capture_output=True`) are never swallowed:
```bash
SYM="$(command -v llvm-symbolizer-18 || command -v llvm-symbolizer)"
mkdir -p /tmp/san-logs /tmp/san-runs

HARNESS_BUILD="$PWD/harness/build-san" \
HARNESS_RUNS="/tmp/san-runs" \
ASAN_SYMBOLIZER_PATH="$SYM" \
UBSAN_SYMBOLIZER_PATH="$SYM" \
ASAN_OPTIONS="symbolize=1:detect_leaks=0:log_path=/tmp/san-logs/asan" \
UBSAN_OPTIONS="print_stacktrace=1:halt_on_error=0:report_error_type=1:log_path=/tmp/san-logs/ubsan" \
python3 harness/harness.py run harness/scenarios/first-look.txt -n 1 -j 4
```

To check for leaks on a short round or race, switch `detect_leaks=0` to `detect_leaks=1`.

To run 30 endless waves (waves 30–60) without hitting the default 300s `real_seconds` cap, write a scenario starting at `waves: 30-30`, generate its `job.json` with `harness/scenario.py`, set `"endless": true`, `"last_wave": 60`, `"real_seconds": 540`, `"seeds": [1]`, `"workers": 1`, and invoke:
```bash
./harness/build-san/play job "$PWD" "$PWD/harness/maps" /tmp/san-runs/endless-30/job.json /tmp/san-runs/endless-30
```
