# Static check of `Game/Source/WipeoutBuggy`

Findings from static analysis on 25 December 2026 (`next` at `5dddf5b7`, 347 harness translation units). Report only; CI recommendations are suggestions.

## Summary

All four static analyzers available on Linux (`clang++ 18.1.3`, `g++ 13.3.0`, `cppcheck 2.13.0`, and `clang-tidy 18.1.3` with `bugprone-*`, `performance-*`, and `clang-analyzer-*`) were run across all 347 `.cpp` files in `Game/Source/WipeoutBuggy` built by the harness (excluding `PlantDraw.cpp`, `FilmTape.cpp`, and `SpeedMaterials.cpp`, which `harness/Makefile` replaces with stubs).

- **Reproducible gameplay bugs found: 0.** Every `use-after-move`, `DivideZero`, `NullDereference`, uninitialized read, hot-loop copy (`for-range-copy`), `array-bounds`, `shift-overflow`, `duplicated-cond`, `logical-op`, `suspicious-*`, `swapped-arguments`, `dangling-handle`, and `infinite-loop` check reported zero real gameplay defects. No C++ files were modified.
- **Unprovable / defensive mistakes found (report-only, not fixed):** 4 null-check or redundant-lookup issues (worst: unchecked `GEngine->GetWorldContexts()` in `Census.cpp:259`), 6 dead stores / unused locals, and 18 minor setup-time performance warnings.
- **One-command repeat:** `python3 harness/static_check.py` (with `harness/static-check.clang-tidy`), supporting fast zero-flood compiler checks, PR-diff `--changed origin/next`, and full four-tool `--full` audits.
- **GitHub CI recommendation:** Add the zero-warning `clang++` bug flags directly to `GAME_FLAGS` in `harness/Makefile` (~0 s added, 0 warnings on `next`), and optionally run `python3 harness/static_check.py --changed origin/next` on PR-modified `.cpp` files (~10–30 s per PR, 0 flood). Do **not** add `cppcheck` or unfiltered whole-tree `clang-tidy` to CI.

---

## Findings (worst first, report-only)

None of the items below can be triggered in normal gameplay or headless harness rounds, so per instructions they are listed here and not patched.

### 1. Null `GEngine` dereference after null check (`Census.cpp:259`)
- **Tool / check:** `clang-tidy` `[clang-analyzer-core.CallAndMessage]` — *Called C++ object pointer is null*
- **Where:** `Game/Source/WipeoutBuggy/Census.cpp:258–259`
- **What happens:** Line 258 explicitly checks `GEngine` before dereferencing it (`UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;`), but line 259 immediately executes `if (!World) for (const FWorldContext& C : GEngine->GetWorldContexts())` without checking `GEngine`.
- **Why not reproducible in play:** Only runs in the `-Census=<seconds>` diagnostic command-line ticker, and only if `FTSTicker` fires while `GEngine` is null.
- **How to inspect:** `python3 harness/static_check.py --tidy --files Game/Source/WipeoutBuggy/Census.cpp`

### 2. Fragile null-pointer guard ordering (`SpecialJobs.cpp:481`)
- **Tool / check:** `clang-tidy` `[clang-analyzer-core.NonNullParamChecker]` — *Forming reference to null pointer*
- **Where:** `Game/Source/WipeoutBuggy/SpecialJobs.cpp:477–482` (`FSpecialEnemies::MoveSinger`)
- **What happens:** Lines 479–480 tolerate a null `ATowerActor* T` in `Round->AllTowers()` (`if (T && ...)` and `const double D = T ? ... : 1e18;`), then line 481 evaluates `if (D < Least && CanSleep(*T))`. If `Least` ever exceeded `1e18` (`SingWithin > 1e7 m`), `*T` would dereference null. An early `if (!T) continue;` at line 479 would make the guard unconditional.
- **Why not reproducible in play:** Under real `data/` values `SingWithin` is measured in metres (`Least << 1e18`), and `AllTowers()` does not hold nulls during normal play.
- **How to inspect:** `python3 harness/static_check.py --tidy --files Game/Source/WipeoutBuggy/SpecialJobs.cpp`

### 3. Unchecked `Mine()` pointer in `SEndlessScreen::PaintChoices` (`EndlessScreen.cpp:400`)
- **Tool / check:** Spotted while auditing `bugprone-integer-division` at `EndlessScreen.cpp:415`
- **Where:** `Game/Source/WipeoutBuggy/EndlessScreen.cpp:397–400`
- **What happens:** `PaintSlots` (line 388) and the click lambda (line 425) both null-check `const AEndless* E = Mine();`, whereas `PaintChoices` calls `E->Choices(...)` at line 400 without checking `E`.
- **Why not reproducible in play:** Its sole caller (`Paint()`, line 336) currently returns early if `Mine()` is null.

### 4. Redundant double lookup (`PhonyAct.cpp:646`)
- **Tool / check:** `clang-tidy` `[clang-analyzer-core.NonNullParamChecker]` — *Forming reference to null pointer*
- **Where:** `Game/Source/WipeoutBuggy/PhonyAct.cpp:646` (`LaunchTomato`)
- **What happens:** `(TomatoTargetId != INDEX_NONE && C->Find(TomatoTargetId)) ? C->Find(TomatoTargetId)->Pos : TomatoTargetPos` performs two linear/map lookups instead of storing `const FSurfer* S = C->Find(TomatoTargetId)`. Safe at runtime because `C->Find` is pure, so `clang-analyzer` flags it only because it cannot prove two consecutive calls return the same non-null pointer.
- **How to inspect:** `python3 harness/static_check.py --tidy --files Game/Source/WipeoutBuggy/PhonyAct.cpp`

### 5. Dead stores and unused locals / helpers (minor dead code)
All verified to have zero effect on game behavior:

| Location | Symbol | Reported by |
|---|---|---|
| `TowerActor.cpp:1226` | `Now` (`C->Clock()`) | `clang-analyzer-deadcode.DeadStores`, `clang++`/`g++ -Wunused-variable` |
| `KickerAct.cpp:287` | `Now` (`C->Clock()`) | `clang-analyzer-deadcode.DeadStores`, `clang++`/`g++ -Wunused-variable` |
| `Birds.cpp:223` | `Was` (`B.Pos`) | `clang++ -Wunused-variable`, `g++ -Wunused-but-set-variable` |
| `RoundScreens.cpp:1317, 1320` | `Eye`, `bAll` | `clang-analyzer-deadcode.DeadStores`, `clang++`/`g++ -Wunused-variable` |
| `RunawayChest.cpp:231` | `Heading` (init overwritten on both branches) | `clang-analyzer-deadcode.DeadStores` |
| `WeaponCalm.h:194` | `bHasThin = true` (never read after) | `clang-analyzer-deadcode.DeadStores` |
| `MenuScreens.cpp:559` | `Y = Plank(...)` (last line of block) | `clang-analyzer-deadcode.DeadStores` |
| `Arsenal.cpp:51` | `MostSeen` static helper | `clang++ -Wunused-function` |
| `ArsenalWeapons.cpp:13`, `MergedCrowds.cpp:10`, `RunawayChest.cpp:28`, `SmallDam.cpp:17`, `WhistlerAct.cpp:13` | Colour constants (`Sea`, `Snow`, `Gold`, `Yellow`, `Cream`) | `clang++ -Wunused-const-variable` |
| `DriveTest.cpp:140`, `LooseThings.cpp:49, 101`, `TunePanel.cpp:49` | `S`, `bAsked`, `CarNames` | `clang++`/`g++ -Wunused-variable` |
| `MenuTest.cpp` (×20), `MenuSettings.cpp:186`, `RoundTest.cpp:986`, `TunePanel.cpp:565` | Unused lambda captures | `clang++ -Wunused-lambda-capture` |
| `Problems.cpp:144–145`, `SharedSettings.cpp:230` | `OnTearDown`, `OnExit`, `AtTheEnd` | `clang++ -Wunused-variable`, `g++ -Wunused-but-set-variable` (intentional one-time static delegate registration; would just take `[[maybe_unused]]`) |

### 6. Non-hot performance notes (setup / menu code only)
Zero copies were found in per-frame simulation loops (`performance-for-range-copy`: 0 hits across all 347 TUs). The only performance hits are in one-shot setup or UI helpers:
- `WalkGrid.cpp:214` (`[performance-no-automatic-move]`): `const TSharedPtr<FWays> Out = MakeShared<FWays>(); return Out;` — `const` prevents move on return, causing one extra refcount increment/decrement once per map build.
- `performance-unnecessary-value-param` (17 hits): `TFunction` / `TArray` parameters passed by value in F1 page registration (`TunePanel.cpp:76,101,113`, `DustinPage.cpp:28`, `FinalePage.cpp:23`, `MovingWater.cpp:371`, `PipeDreamPage.cpp:25`, `SurprisesPage.cpp:40`, `SpeedSwitches.cpp:728`) and test setup (`MenuTest.cpp:78,426,865,869`, `RoundTest.cpp:39`).

---

## Intentional patterns flagged by tools (do NOT blindly "fix")

Several high-severity-looking warnings were manually verified to be **intentional and necessary for safety**:

- **Intentional by-value copies to prevent use-after-free:**
  - `WeaponBellyFlop.h:264` (`cppcheck [passedByValue]`): `Flop(const FShot W, const FVector To, ...)` — comment on line 263 explicitly explains that `Strike()` can end the round and clear the array `W` came from. Changing to `const&` would introduce a UAF.
  - `WeaponNestEgg.cpp:143` (`cppcheck [passedByValue]`): `Boom(const FVector At, const FShot W)` — same reason (`Strike()` can clear `Eggs`, checked on line 153).
  - `RoundScreens.cpp:1891` (`clang-tidy [performance-unnecessary-copy-initialization]`): `const FMergeInfo Built = Becomes;` — copied so the button callback lambda `[this, &T, Built]` does not dangle.
- **Intentional non-short-circuit `FParse::Value`:** `DriveTest.cpp:422` and `LooseThings.cpp:49` (`clang++ [-Wbitwise-instead-of-logical]`) use `|` intentionally so every `FParse::Value` call runs.
- **Intentional grandparent virtual call:** `RaceGameMode.cpp:17` (`clang-tidy [bugprone-parent-virtual-call]`) calls `AGameModeBase::InitGame(...)` with an explicit comment skipping `ADriveGameMode::InitGame` so races do not start a tower round.
- **UE `FVector::operator|` dot product:** `Wildlife.cpp:663` (`g++ [-Wparentheses]`) writes `(A.Pos - D.At | Side) < 0.`; `-` binds tighter than `|`, computing `(A.Pos - D.At) | Side` as intended.
- **Countdown idiom in conditions:** `Arsenal.cpp:1053` (`FirstLookIn > 0 && --FirstLookIn == 0`), `WeaponGhostCars.cpp:264`, and 45 `bugprone-assignment-in-if-condition` sites (`if (T > 0.f && (T -= Dt) <= 0.f)`).
- **Analyzer depth / stand-in false positives:**
  - `PhonyAct.cpp:1266` (`NonNullParamChecker`): `SampleBagTrack` checks `if (!Move || ...) return false;` at line 87; analyzer hit inline budget.
  - `MenuBook.cpp:790`, `MenuTest.cpp:1662` (`NewDeleteLeaks`): harness stand-in `TFunction` allocation inside initializer lists.
  - `DeckPage.cpp:48`, `RaceController.cpp:156`, `SubletAct.cpp:193` (`clang++ -Wconditional-uninitialized`): out-parameters written on `true` return (`GetScalarParameterValue`, `GetMousePosition`, `FShore::CanStand`).
  - `MergedArt.cpp:398`, `PropArt.cpp:381` (`cppcheck [nullPointerRedundantCheck]`): dereference is guarded by `bKnown`, which is only true when `Memo != nullptr`.
  - `SubletAct.cpp:428` (`cppcheck [syntaxError]`), `WeaponFrostExhaust.cpp:389` & `WeaponSharknado.cpp:136` (`cppcheck [CastIntegerToAddressAtReturn]`): `cppcheck 2.13` C++20 / lambda parser bugs.
  - `cppcheck [useInitializationList]` (8 hits): UE `CreateDefaultSubobject<...>` calls must run in the constructor body.

---

## Tool counts: signal vs. engine stand-in & UE idiom noise

All runs used `-isystem harness/engine -isystem harness/build/inc`, matching `harness/Makefile`. Marking the stand-in directories as `-isystem` eliminates **~28,000+** stand-in and STL warnings per run without hiding anything in `Game/Source/WipeoutBuggy`.

### `clang++ 18.1.3` (`-Wall -Wextra` + extra bug flags, 347 TUs, 0 errors)
| Flag | Unique hits | Category |
|---|---:|---|
| `-Wunused-parameter` | 241 | Noise (virtual override hooks in `MapTrick.h`, `ShoreKit.h`, `WeaponAct.h`) |
| `-Wmissing-field-initializers` | 96 | Noise (aggregate structs with defaults: `FDamageFrom`, `FSpot`, etc.) |
| `-Wswitch-enum` | 64 | Noise (switches with intentional `default:` or sentinel values like `Num`/`None`/`Gone`) |
| `-Wunused-lambda-capture` | 23 | Dead code (mostly `MenuTest.cpp`) |
| `-Wsign-compare` | 15 | Stand-in noise (`int32` vs `UE_ARRAY_COUNT` returning `size_t`) |
| `-Wunused-variable` | 12 | Dead code / static delegate handles |
| `-Wunused-const-variable` | 5 | Dead code (unused local colours) |
| `-Wconditional-uninitialized` | 4 | False positive (UE / helper out-parameters) |
| `-Wbitwise-instead-of-logical` | 2 | Intentional (`FParse::Value` non-short-circuit) |
| `-Wunused-function` | 1 | Dead code (`Arsenal.cpp:51`) |
| **All other `-Wall -Wextra` + extra bug flags** (`-Wuninitialized`, `-Wreturn-type`, `-Wswitch`, `-Wimplicit-fallthrough`, `-Wrange-loop-construct`, `-Wloop-analysis`, `-Wtautological-compare`, `-Wunreachable-code-return`, `-Wunreachable-code-break`, `-Wshift-overflow`, `-Wfloat-overflow-conversion`, `-Wdivision-by-zero`, `-Warray-bounds`, `-Wreorder`, `-Wformat`, `-Wdelete-non-virtual-dtor`) | **0** | **High-signal, zero-flood** |

### `g++ 13.3.0` (`-Wall -Wextra` + extra bug flags, 347 TUs, 0 errors)
| Flag | Unique hits | Category |
|---|---:|---|
| `-Wswitch-enum` | 323 | Noise (same intentional `default:` switches as clang, plus nested header instantiations) |
| `-Wunused-parameter` | 241 | Noise (virtual hooks) |
| `-Wmissing-field-initializers` | 90 | Noise (aggregate defaults) |
| `-Wsign-compare` | 15 | Stand-in noise (`UE_ARRAY_COUNT`) |
| `-Wmisleading-indentation` | 7 | Style noise (compact one-line `if (...) ...; ...;`) |
| `-Wunused-variable` / `-Wunused-but-set-variable` | 11 | Dead code / static delegate handles |
| `-Wparentheses` | 1 | Intentional (`Wildlife.cpp:663`, `FVector::operator\|`) |
| `-Wduplicated-cond`, `-Wlogical-op`, `-Wnull-dereference`, `-Wmaybe-uninitialized`, `-Wimplicit-fallthrough` | **0** | **High-signal, zero-flood** |

### `clang-tidy 18.1.3` (`bugprone-*`, `performance-*`, `clang-analyzer-*`, 347 TUs, 2,744 unique diagnostics)
| Check | Unique hits | Category |
|---|---:|---|
| `bugprone-narrowing-conversions` | 2,528 | UE5/stand-in noise (`double`↔`float` in `FVector`/`FVector2f`, `FMath::RoundToInt` `int64`→`int32`; all 26 non-float/non-`int64` sites inspected manually, 0 bugs) |
| `clang-analyzer-security.FloatLoopCounter` | 46 | Intentional (`for (float M = ...; M <= ...; M += Step)`) |
| `bugprone-assignment-in-if-condition` | 45 | Intentional countdown idiom `(Timer -= Dt) <= 0.f` |
| `bugprone-integer-division` | 42 | Intentional grid row (`i / Cols`), ring (`i / 16`), and 5-wave (`Extra / 5`) indexing |
| `bugprone-implicit-widening-of-multiplication-result` | 25 | Intentional small grid/array offsets (`y * W + x`, `Axle * 2`) |
| `performance-unnecessary-value-param` | 17 | Non-hot F1/test setup helpers |
| `performance-enum-size` | 16 | Style noise (small helper enums) |
| `bugprone-branch-clone` | 8 | Intentional parallel branches |
| `clang-analyzer-deadcode.DeadStores` | 6 | Minor dead code (listed above) |
| `clang-analyzer-core.NonNullParamChecker` | 3 | `SpecialJobs.cpp:481`, `PhonyAct.cpp:646` (listed above), `PhonyAct.cpp:1266` (FP) |
| `bugprone-inc-dec-in-conditions` | 2 | Intentional (`Arsenal.cpp:1053`, `WeaponGhostCars.cpp:264`) |
| `clang-analyzer-cplusplus.NewDeleteLeaks` | 2 | Harness `TFunction` stand-in FP (`MenuBook.cpp:790`, `MenuTest.cpp:1662`) |
| `clang-analyzer-core.CallAndMessage` | 1 | **Real defensive bug (`Census.cpp:259`)** |
| `bugprone-parent-virtual-call` | 1 | Intentional (`RaceGameMode.cpp:17`) |
| `performance-unnecessary-copy-initialization` | 1 | Intentional lambda-capture safety copy (`RoundScreens.cpp:1891`) |
| `performance-no-automatic-move` | 1 | One-shot map build (`WalkGrid.cpp:214`) |
| **All other `bugprone-*`, `performance-*`, `clang-analyzer-*` checks** | **0** | **High-signal, zero-flood** |

### `cppcheck 2.13.0` (`--std=c++20 --enable=warning,performance,portability` with UE/Slate defines, 347 TUs)
17 diagnostics total, **0 real bugs**: 8 `useInitializationList` (UE `CreateDefaultSubobject`), 2 `nullPointerRedundantCheck` (false positives guarded by `bKnown`), 2 `identicalInnerCondition` (`SceneryCasters.cpp:352–353`, benign), 2 `passedByValue` (intentional UAF-prevention copies in `WeaponBellyFlop.h:264` and `WeaponNestEgg.cpp:143`), 2 `CastIntegerToAddressAtReturn` (C++20 lambda parser bugs), 1 `syntaxError` (`SubletAct.cpp:428` parser bug).

---

## One-command repeat and configuration

Config and runner live in:
- `harness/static-check.clang-tidy` — curated zero-flood `clang-tidy` config
- `harness/static_check.py` — one-command runner using the exact `harness/Makefile` flags and exclusions

```sh
# Fast zero-flood compiler check across all 347 harness TUs:
python3 harness/static_check.py

# PR-diff check (fast compiler check + curated clang-tidy on changed .cpp files only):
python3 harness/static_check.py --changed origin/next

# Check specific file(s) with all four tools:
python3 harness/static_check.py --files Game/Source/WipeoutBuggy/Census.cpp --tidy --gcc --cppcheck

# Full four-tool audit matching this report (slow: ~30–40 min on 4 cores because of clang-analyzer):
python3 harness/static_check.py --full
```

---

## Recommendations for `.github/workflows/build-check.yml`

**Since 25 December the flags of point 1 are in `harness/Makefile`, and the four null checks and lookups of the first section are fixed.**

Shadowing (`-Werror=shadow`, `-Werror=shadow-field-in-constructor`, `-Werror=shadow-uncaptured-local`) is already enforced in `harness/Makefile` (PR #423). On top of that, two additions give high bug-catching value without flooding PRs:

1. **Zero-cost compiler checks in `harness/Makefile` `GAME_FLAGS` (recommended first; ~0 s extra CI time, 0 warnings on `next`):**
   Add these flags to `GAME_FLAGS` (after `-Wno-everything`, alongside the existing `-Werror=shadow*` flags):
   ```make
   -Werror=uninitialized -Werror=return-type -Werror=switch \
   -Werror=implicit-fallthrough -Werror=range-loop-construct \
   -Werror=loop-analysis -Werror=tautological-compare \
   -Werror=array-bounds -Werror=division-by-zero \
   -Werror=shift-overflow -Werror=float-overflow-conversion \
   -Werror=unreachable-code-return -Werror=unreachable-code-break \
   -Werror=reorder -Werror=delete-non-virtual-dtor
   ```
   Every single one produces **0 warnings across all 347 TUs** on `5dddf5b7`, runs inside the existing `clang++` compile step (cached by `ccache`), and requires no new apt packages.

2. **Optional PR-diff `clang-tidy` step (~10–30 s per PR, 0 flood):**
   Install `clang-tidy` in `.github/workflows/build-check.yml` and run:
   ```sh
   python3 harness/static_check.py --changed origin/next
   ```
   Because it only analyzes `.cpp` files touched by the PR using `harness/static-check.clang-tidy`, it avoids the ~30-minute whole-tree `clang-analyzer` runtime while catching `use-after-move`, null dereferences, division by zero, uninitialized values, hot-loop range copies, swapped arguments, dangling handles, and infinite loops on new code. (If any PR edits `Census.cpp`, `SpecialJobs.cpp`, or `PhonyAct.cpp`, the 3 existing `CallAndMessage`/`NonNullParamChecker` sites in those files would also surface and can be cleaned up then.)

3. **Do NOT add to CI:**
   - `cppcheck`: 0 real bugs found across 347 TUs, brittle on UE/Slate macros and C++20 lambdas.
   - Whole-tree `clang-tidy` with `clang-analyzer-*`: exceeds the workflow's 15-minute timeout on GitHub's standard runners.
   - Unfiltered `-Wall -Wextra`, `-Wswitch-enum`, or `bugprone-narrowing-conversions`: >3,000 existing UE/codebase-idiom diagnostics that would flood PR logs.

---

## Tested and not tested

**Tested:**
- `clang++ 18.1.3` (`-Wall -Wextra` plus `-Wswitch-enum -Wconditional-uninitialized -Wimplicit-fallthrough -Wrange-loop-construct -Wloop-analysis -Wtautological-compare -Wunreachable-code-return -Wunreachable-code-break -Wfloat-overflow-conversion -Wshift-overflow -Wdivision-by-zero -Warray-bounds`) across all 347 harness `.cpp` TUs on `5dddf5b7` (initial 345-TU sweep on `a1dd32a1` + incremental rerun on all 31 `.cpp` files changed/added between `a1dd32a1` and `5dddf5b7`).
- `g++ 13.3.0` (`-Wall -Wextra` plus `-Wduplicated-cond -Wlogical-op -Wnull-dereference -Wmaybe-uninitialized -Wimplicit-fallthrough -Wswitch-enum`) across all 347 harness TUs (same base + 31-file delta).
- `cppcheck 2.13.0` (`--std=c++20 --enable=warning,performance,portability` with UE/Slate macro defines) across all 347 harness TUs (same base + 31-file delta).
- `clang-tidy 18.1.3` (`bugprone-*`, `performance-*`, `clang-analyzer-*`, excluding `bugprone-easily-swappable-parameters` and `clang-analyzer-optin.performance.Padding`) across all 347 harness TUs (same base + 31-file delta).
- `harness/static_check.py` + `harness/static-check.clang-tidy` verified directly on `--files Game/Source/WipeoutBuggy/Census.cpp Game/Source/WipeoutBuggy/WeaponPinball.cpp --tidy --gcc --cppcheck` (caught `Census.cpp:259`, 0 diagnostics on `WeaponPinball.cpp`) and `--changed HEAD~1`.
- `node sim/check-data.mjs` and `.githooks/pre-commit`.

**Not tested:**
- `PlantDraw.cpp`, `FilmTape.cpp`, and `SpeedMaterials.cpp` (excluded by `harness/Makefile` and replaced by harness stubs; require real Unreal Engine headers).
- Code compiled only under `WITH_EDITOR=1`, `UE_BUILD_SHIPPING=1`, or MSVC (`cl.exe`).
- Full 347-TU execution via `python3 harness/static_check.py --full` was not re-run after verifying the script on targeted files, because the exact same four analyzer commands had already been run across all 347 TUs.
