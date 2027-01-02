# Tower Defense — Windows Review (Job 13)

- **Branch:** `tide-jobs/13-windows-review-vm5`
- **Base commit:** `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`
- **Scope:** All 44 `Tide*` and `MenuTide*` files under `Game/Source/WipeoutBuggy/` audited for Windows/MSVC hazards:
  1. Shadowing of members, locals, or globals (MSVC C4456–C4459) via `clang++ -Wshadow-all`
  2. Functions too large to optimize (MSVC C4883)
  3. Lossy narrowing conversions (`clang++ -Wconversion`, MSVC C4244 / C4267)
  4. Unity-build clashes of file-level names (`using namespace`, anonymous namespaces, file-scope `static`/`constexpr`, un-`#undef`'d macros)
  5. Missing direct includes (IWYU against `WipeoutBuggyPCH.h` and C++20 stdlib)
- **Rule 7 respected:** `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, and `TideLand` were **not edited**; every needed change there is listed below with file, line, and replacement text.

---

## 1. Fixed on this branch (one commit per finding)

| Commit | Finding | What changed | Proof |
|---|---|---|---|
| `adadf7c3` | **Unity-build hard errors & C4459 shadows in `TideIslandShow.cpp`:** anonymous-namespace `Red`/`Cream` collided with `Sign::Red`/`Sign::Cream` (19 hard compile errors across `TideIslandShow`, `TidePaint`, `TideSchool`, `TideShelf`, `TideWheel`, `TideWorld`); unused `M` caused 30+ C4459 shadows. | Moved file-local helpers/constants into `namespace TideIslandShowLocal`, qualified `TideIslandShowLocal::*`, and removed unused `M`. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideIslandShow.cpp` and editable Unity builds (forward & reverse). |
| `b98840d4` | **64-to-32 truncation (`-Wshorten-64-to-32` / MSVC C4244) & unused local in `TideIslandShow.cpp`:** `FMath::RoundToInt(V)` returns `int64` in UE5.9 LWC and narrowed into `Tide::Match::Events` (`int`); unused `const float End` in `Stream()`. | Changed `FMath::RoundToInt(V)` to `FMath::RoundToInt32(V)` and removed unused `End`. | `clang++ -Wshorten-64-to-32 -Werror=shorten-64-to-32` passes with 0 warnings. |
| `cb2fcc62` | **Unity-build C4459 shadow in plain C++20 rules (`TideAttack.cpp:39` vs `TideDefense.cpp:183`):** file-scope `static const float Edge[Kinds][2]` inside `namespace Tide` was shadowed by local `Edge` in `TideDefense.cpp`. | Moved `Edge` into `Match::Might()` as `PathEdge` (its sole user). | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` on unity build of all 11 plain `Tide*.cpp`; `towers.cpp` ends with `all checks passed`. |
| `a0db918c` | **Unity-build C4459 shadow in plain C++20 rules (`TideTowers.cpp:28` vs `TideAttack.cpp:905`):** file-scope `static const int Worth[Kinds][2]` inside `namespace Tide` was shadowed by local `Worth` in `TideAttack.cpp`. | Moved `Worth` inside `Structure::Next()` (its sole user). | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` on unity build of all 11 plain `Tide*.cpp` produces **0 warnings**; `towers.cpp` ends with `all checks passed`. |
| `c609029a` | **Unity-build namespace & macro leaks in `TideBook.cpp`, `TideClub.cpp`, `TideSchool.cpp`, `TideWheel.cpp`, `TideWorld.cpp`:** file-scope `using namespace Sign;` / `using namespace TideArt;`, anonymous namespaces (`All` in `TideSchool.cpp` shadowed locals in `TideBook.cpp` and `TideLand.cpp`), and un-`#undef`'d `TIDE_LAND` / `TIDE_CREW` in `TideWorld.cpp`. | Scoped helpers to `TideBookLocal`/`TideClubLocal`/`TideSchoolLocal`/`TideWorldLocal`, moved `using namespace` directives into function bodies, qualified `Sign::Hex`/`Sign::Red`/`Sign::FPainter`/`Sign::EPlate`/`Sign::FKeyName`, and added `#undef TIDE_LAND` / `#undef TIDE_CREW` at end of `TideWorld.cpp`. | Forward and reverse Unity builds of `TideBook`, `TideClub`, `TideIslandShow`, `TideSchool`, `TideWheel`, `TideWorld` compile with `-Wshadow-all -Werror=shadow-all` and **0 errors / 0 warnings**. |
| `a0af1a19` | **Unity-build C4459 shadow & unprefixed file-scope static in `TideCrew.cpp` and `TideMarks.cpp`:** local `Red` (`TideCrew.cpp:1186`, `TideMarks.cpp:162`) shadowed `Sign::Red` after any `using namespace Sign;` file; unprefixed `static float Lift` (`TideMarks.cpp:29`) leaked into global file scope. | Renamed local `Red` to `WarnRed` (`TideCrew.cpp`) and `BangRed` (`TideMarks.cpp`); moved `Lift` into `namespace TideMarksLocal`. | 8-file editable UE Unity build (`TideBook` + `TideClub` + `TideCrew` + `TideIslandShow` + `TideMarks` + `TideSchool` + `TideWheel` + `TideWorld`) compiles with `-Wshadow-all -Werror=shadow-all` and **0 errors / 0 warnings**. |
| `91bb45fc` | **Missing direct includes (IWYU):** `TideMarks.h:64,72` used `TStrongObjectPtr` without `"UObject/StrongObjectPtr.h"` (which is **not** in `WipeoutBuggyPCH.h`); `TideSprites.cpp` missed `StaticMeshComponent.h`, `GameViewportClient.h`, `StaticMesh.h`, `PlatformMisc.h`; `TideLandTest.cpp` missed `StaticMeshComponent.h`; `TideAttack/Defense/Heroes/Shape/Waves.cpp` used `std::pair`/`std::move` without `<utility>`. | Added each missing `#include` directly to the affected file. | Standalone `-x c++-header TideMarks.h`, `TideSprites.cpp` (`WITH_EDITOR=1`), `TideLandTest.cpp` (`!WB_HARNESS`), and `towers.cpp` (`all checks passed`) all succeed cleanly. |
| `8465c682` | **MSVC C4883 risk & unused capture in `MenuTideShow.cpp`:** `AMenuTest::FillTideShow()` was 277 lines with 61 lambdas (the 3rd largest Tide function after `FillTideFilm` and `FillTideMoments`, which already hit C4883 on Windows); line 94 also captured unused `Stage`. | Split Parts 4, 5, and 6 into `MenuTideShowLocal::FillPart4/5/6` using a lightweight `FStopSink` wrapper (no `MenuTest.h` edit needed) and dropped unused capture `Stage`. | Compiles with `-Wshadow-all -Werror=shadow-all -Wunused-lambda-capture -Werror=unused-lambda-capture` under both `WITH_EDITOR=0` and `WITH_EDITOR=1`. |
| `0d49e3dd` | **Implicit `double -> float` narrowing (MSVC C4244 / `-Wimplicit-float-conversion`) across editable UE files:** 19 sites from UE5.9 LWC `FVector`/`FRotator`/`FVector2D`/`FRandomStream::FRandRange`/`FMath::Atan2` returning `double`. | Added explicit `float(...)` casts at `TideCrew.cpp` (lines 127, 129, 341, 444, 516, 542, 632, 1219, 1320), `TideIslandShow.h` (line 52), `TideIslandShow.cpp` (lines 335, 385, 404, 450), `TideWorld.cpp` (line 349), and `TideSprites.cpp` (lines 62, 63, 192). | Editable UE Unity build and `TideSprites.cpp` (`WITH_EDITOR=1`) pass with **0** `-Wimplicit-float-conversion`, **0** `-Wfloat-conversion`, and **0** `-Wshorten-64-to-32` warnings in Tide code. |

---

## 2. Needed changes in Rule 7 DO-NOT-EDIT files (reported only)

None of the files below were modified on this branch. Each entry gives the exact file, line(s), reason, and replacement text.

### A. `Game/Source/WipeoutBuggy/MenuTide.cpp`
1. **Silent `float -> int` truncation (`-Wfloat-conversion`, MSVC C4244) — line 359:**
   - `Rush` is `float`, `D->Speed` is `int`. `3 * Rush` truncates toward zero (e.g. `Rush = 0.3f` sets `D->Speed = 0`!).
   - Current (`MenuTide.cpp:359`):
     ```cpp
     if (FTideBoard* D = Board(); D && !D->bSetup && Rush > 0 && D->Speed >= 3) D->Speed = 3 * Rush;
     ```
   - Suggested replacement:
     ```cpp
     if (FTideBoard* D = Board(); D && !D->bSetup && Rush > 0 && D->Speed >= 3) D->Speed = FMath::Max(1, FMath::RoundToInt32(3.f * Rush));
     ```
2. **Implicit `double -> float` narrowing (MSVC C4244) — line 602:**
   - Current (`MenuTide.cpp:602`):
     ```cpp
     { TEXT("play"), 20.f, [this, Took] { Took->Reset(); Always = [Took] { Took->Add(FApp::GetDeltaTime() * 1000.f); }; }, Yes, false },
     ```
   - Suggested replacement:
     ```cpp
     { TEXT("play"), 20.f, [this, Took] { Took->Reset(); Always = [Took] { Took->Add(float(FApp::GetDeltaTime() * 1000.0)); }; }, Yes, false },
     ```
3. **Unity-build C4459 shadow in `Menu*.cpp` unity build — line 279:**
   - `float Top = -1;` shadows `UpgradeBook::Top` (`MenuBook.cpp:36`) when `MenuBook.cpp` precedes `MenuTide.cpp` in a Unity TU.
   - Suggested replacement (`MenuTide.cpp:279-290`): rename local `Top` to `BestScore`.
4. **Unity-build file-scope statics & anonymous namespace — lines 24, 27, 54, 383, 409:**
   - Move `Notes()`, `Heard`, anonymous namespace (`Band_`, `Sea_`, `Around_`, ...), `TideTeam()`, and `TideStill()` into `namespace MenuTideLocal`.
5. **MSVC C4883 watch items — `FillTideFilm()` (lines 565–774: 210 lines, 83 lambdas) and `FillTideMoments()` (lines 422–561: 140 lines, 84 lambdas):**
   - `MenuTide.cpp:420` notes Windows already hit C4883 here once; both halves still hold 83–84 `TFunction` lambdas each (highest closure density in all Tide files). If MSVC C4883 triggers again on Windows, split `FillTideFilm()` into setup/speed-test/end-checks helpers and `FillTideMoments()` into per-moment helpers using a local `FStopSink` like `MenuTideShow.cpp`.

### B. `Game/Source/WipeoutBuggy/TideLand.cpp`
1. **Worst Unity-build blocker across all Tide files — line 88:**
   - `using namespace TideGround;` leaks `Hex`, `Rows`, `Cols`, `Water`, `W`, `H`, and (via `TideLooks.cpp` / `TideGround`) `Red` into the global namespace. In a Unity build this triggers hard ambiguity compile errors in `TideLand`, `TidePaint`, `TideShelf`, `TideWheel`, and `TideWorld` and C4459 shadow warnings across 9 files (`TideCrew`, `TideBook`, `TideSchool`, `TideBoard`, `TideCard`, etc.).
   - Current (`TideLand.cpp:88`):
     ```cpp
     using namespace TideGround;
     ```
   - Suggested replacement: remove line 88 and place `using namespace TideGround;` inside the member functions of `ATideLand` that read `TideGround` (or qualify `TideGround::*`).
2. **Unused local variable — line 266:**
   - Current (`TideLand.cpp:266`):
     ```cpp
     FVector Was[2]; bool bWas = false; float Next = 0.f; int32 N = 0;
     ```
   - Suggested replacement:
     ```cpp
     FVector Was[2]; bool bWas = false; float Next = 0.f;
     ```
3. **23 `double -> float` narrowing sites (MSVC C4244 / `-Wimplicit-float-conversion`):**
   - Lines 143, 336, 369, 400 (×4), 480 (×2), 676, 680, 682, 684 (×3), 701, 722 (×3), 723, 733, 734, 743, 754 (×2), 755 (×2), 763 (×2), 764, 778, 792, 797 (×2), 802 (×3), 818 (×2), 870 (×2). Wrap each LWC `double` (`FVector`/`FVector2D` component or `double` trig result) in explicit `float(...)`.

### C. `Game/Source/WipeoutBuggy/TideCard.cpp`
1. **Unity-build hard collision & file-scope `using namespace` — lines 8–14:**
   - File-scope `using namespace Sign;` and `using namespace TideArt;` leak into subsequent Unity files.
   - Anonymous-namespace `Rows` (line 13) collides with `TideGround::Rows` (`TideLand.cpp:142`) in Unity builds.
   - Suggested replacement: remove lines 8–9, rename `namespace {` (line 11) to `namespace TideCardLocal {`, qualify `Sign::FPainter` in `Mark`, `Sign::Hex` / `Sign::Mustard` / `Sign::Cream` / `Sign::Ink` inside `TideCardLocal`, and place `using namespace Sign; using namespace TideArt;` inside `FTideBoard` member functions.
2. **Unused helper function — lines 25–29:**
   - `const TCHAR* Job(int Kind)` is never called; remove lines 25–29 to avoid `-Wunused-function` / C4505.

### D. `Game/Source/WipeoutBuggy/TideBoard.cpp`, `TidePaint.cpp`, `TideShelf.cpp`
1. **`TideBoard.cpp` (lines 12–19):** move `using namespace Sign;` into member functions, qualify `Sign::FPainter`/`Sign::EPlate`, and rename `namespace {` (line 14: `ScoreKey`, `BackKey`) to `namespace TideBoardLocal {`.
2. **`TidePaint.cpp` (lines 5–25):** move `using namespace Sign; using namespace TideArt;` into member functions, qualify `Sign::FPainter`/`Sign::Hex`/`Sign::Red`, and rename `namespace {` (line 7: `V`, `Tint`, `Ring`, `Float`, ...) to `namespace TidePaintLocal {`. Also note `FTideBoard::Paint()` (lines 729–965: 237 lines, 22 lambdas) as a moderate C4883 watch item if more UI closures are added.
3. **`TideShelf.cpp` (lines 6–18):** move `using namespace Sign;` into member functions, qualify `Sign::FPainter`/`Sign::Hex`/`Sign::Red`, and rename `namespace {` (line 8: `Grade`, `Snug`, `Days`) to `namespace TideShelfLocal {`.

---

## 3. Audit Summary Tables (All 44 Files)

### Function size / MSVC C4883 complexity ranking (top functions)
| File & Function | Lines | Lambdas | Status |
|---|---|---|---|
| `MenuTide.cpp` `AMenuTest::FillTideFilm` | 210 | 83 | Rule 7 do-not-edit — reported above |
| `MenuTide.cpp` `AMenuTest::FillTideMoments` | 140 | 84 | Rule 7 do-not-edit — reported above |
| `MenuTideShow.cpp` `AMenuTest::FillTideShow` | 277 → ~110 | 61 → ~25 | **Fixed** (`8465c682`: split Parts 4, 5, 6 into `MenuTideShowLocal`) |
| `TideAttack.cpp` `Tide::Match::Fire` | 359 | 6 | Watch item (low lambda count; high branch count, hot sim loop — left intact) |
| `TidePaint.cpp` `FTideBoard::Paint` | 237 | 22 | Rule 7 do-not-edit — reported above |

### Remaining benign `-Wconversion` counts (not churned)
- **Plain C++20 rules (11 `.cpp` files):** 0 `double -> float`, 0 `float -> int`, 0 `int64 -> int`, 0 `-Wshadow-all` (even in Unity build); 50 benign `int -> size_t` (`std::vector::operator[]`) and 18 benign `int/size_t -> float` conversions.
- **Editable UE files:** 0 `double -> float`, 0 `float -> int`, 0 `int64 -> int`, 0 `-Wshadow-all` (even in Unity build); only benign small-loop-index `int -> float` (`-Wimplicit-int-float-conversion`) and `int -> size_t` (`-Wsign-conversion`) remain.
- **Note on Unity builds:** `WipeoutBuggy.Build.cs:12` currently sets `bUseUnity = false`, so Unity-build clashes are latent today but would break immediately if Unity builds are re-enabled or files are combined.

---

## 4. Verification & What Stays Unproven

### Proven (commands run & passed)
1. **Plain C++20 rule checks:**
   ```bash
   S=Game/Source/WipeoutBuggy
   g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/towers.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers && /tmp/towers
   ```
   Result: **`all checks passed`** (no balance or rule behavior changed).
2. **Plain C++20 Unity-build strict shadow & narrowing check:**
   ```bash
   clang++ -std=c++20 -fsyntax-only -I$S -Wshadow-all -Werror=shadow-all \
     -Wimplicit-float-conversion -Werror=implicit-float-conversion -Wno-implicit-int-float-conversion \
     -Wfloat-conversion -Werror=float-conversion -Wshorten-64-to-32 -Werror=shorten-64-to-32 \
     /tmp/tide13/unity_plain.cpp
   ```
   Result: **0 errors, 0 warnings.**
3. **Editable UE Unity-build (8 files: `TideBook`, `TideClub`, `TideCrew`, `TideIslandShow`, `TideMarks`, `TideSchool`, `TideWheel`, `TideWorld`) + `MenuTideShow.cpp` (`WITH_EDITOR=0` and `1`) + `TideSprites.cpp` (`WITH_EDITOR=1`) + `TideLandTest.cpp` (`!WB_HARNESS`) + standalone `TideMarks.h`:**
   All compiled cleanly with `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` and 0 narrowing (`double -> float`, `float -> int`, `int64 -> int`) warnings in Tide code via the harness engine stand-ins.
4. **Rule 7 check:** `git diff --name-only 9ecd36d3f...HEAD` confirms zero edits to any Rule 7 file.

### What stays unproven
- **Real Windows MSVC (`cl.exe`) + real UE 5.9 headers / UnrealBuildTool build:** this environment runs Linux `clang++`/`g++` against `harness/engine` stand-ins (plus minimal local stubs for `WITH_EDITOR` headers). While `UnrealTypeRows.h` mirrors real UE 5.9 LWC return types, any MSVC-specific diagnostics (exact C4883 threshold on `cl.exe`, Windows SDK macro collisions such as `min`/`max`/`GetObject`/`DrawText`, or transitive UE 5.9 header omissions not modeled by `harness/engine`) remain to be verified by a Windows UBT compile.
- **Runtime / visual check in Unreal Editor:** no PIE or packaged Windows run was executed.
