# Road Trip List 4, Job 10: Windows and Shipping, by reading

- **Branch:** `trip-jobs/4-10-windows-by-reading`
- **Base commit:** `18c58f3a4` (`origin/claude/project-thread-9mcjwf`, verified up to date)
- **Scope:** All 121 Road Trip files (`Game/Source/WipeoutBuggy/Trip*.{h,cpp}` and `RoadTrip.{h,cpp}`, ~27,401 lines). Normal rounds and races were not touched. None of the 8 reserved files (`WeaponShow.h`, `Arsenal.cpp`, `SeeCar.*`, `DriveCamera.cpp`, `TripFeel.cpp`, `TripHud.cpp`, `data/trip_routes.csv`, `data/trip_cars.csv`) were edited; `TripFeel.cpp` and `TripHud.cpp` were audited read-only and had no proven defects.

---

## What was wrong (proven findings, by category)

### 1. Hidden names (MSVC C4456–C4459) — 2 proven bugs fixed
1. **`Game/Source/WipeoutBuggy/TripArms.h:27` (C4458, inherited member shadow)** — fixed in `fdea38579`:
   - `FTripArmLines(TFunction<void(FTunePage&, UTunePanel&)> Fill)` shadowed inherited member `FTunePageMaker::Fill` (`TuneMenu.h:106`).
   - Missed by `harness/Makefile` (`-Werror=shadow -Werror=shadow-field-in-constructor` does not enable `-Wshadow-field`) and missed by `harness/names.py` (checks out-of-line `.cpp` methods only). Caught directly by `clang++ -Wshadow-field`.
   - **Fix:** Renamed parameter `Fill` to `InFill`, matching `FTunePageMaker`'s own constructor.
2. **`Game/Source/WipeoutBuggy/TripRecipes.cpp:105` (C4458 in `static` member function)** — fixed in `4a35e5c60`:
   - `static void FTripRecipes::Read(..., float DriftNow, ...)` shadowed class member `FTripRecipes::DriftNow` (`TripRecipes.cpp:76`).
   - Clang `-Wshadow-all` does not warn when a `static` member function parameter hides a non-static member, whereas MSVC `/W4` treats C4458 as an error on Windows. Caught by Clang AST JSON audit.
   - **Fix:** Renamed parameter `DriftNow` to `Drifting` (`TripRecipes.cpp:105, 116`).
- **C4456 / C4457 / C4459:** 0 remaining across all 71 `.cpp` and 49 `.h` files after AST audit and `python3 names.py`.

### 2. Functions too large (MSVC C4883) — 4 largest functions split
Ranked all Road Trip functions by both Clang AST node / nested-lambda counts and compiled `-O3` symbol size (`nm -S`):
1. **`Game/Source/WipeoutBuggy/TripMetaPage.cpp:27` (`UpgradePage` lambda)** — 15,145 AST nodes, 249 lambdas (124 inside `operator()`), 1,058 calls. Split into four helpers (`FillUpgradeCards`, `FillUpgradeFeel`, `FillUpgradeGarage`, `FillUpgradeShop`) with identical F1 lines and order (`cc69d6a59`, `8f6a18f59`).
2. **`Game/Source/WipeoutBuggy/TripFoesPage.cpp:16` (`FoesPage` lambda)** — 11,283 AST nodes, 233 lambdas (116 inside `operator()`), 540 calls. Split into three helpers (`FillFoeSpawns`, `FillFoeCrowd`, `FillFoeBosses`) with identical F1 lines and order (`43d95661e`).
3. **`Game/Source/WipeoutBuggy/TripCurios.cpp:193` (`FTripCurios::Step`)** — 5,436 AST nodes, 25,268 bytes (`0x62b4`) compiled size across 20 souvenirs. Split into four private methods (`StepFirstFive`, `StepSecondFive`, `StepThirdFive`, `StepLastFive`), reducing peak symbol size to 7,262 bytes (`0x1c5e`) (`30303808d`).
4. **`Game/Source/WipeoutBuggy/TripCarRules.cpp:173` (`FTripCarRules::One`)** — 367 lines, 6,316 AST nodes, 21,800 bytes (`0x5528`) compiled size across 24 car rules. Split into `OneEarlyCars` and `OneLateCars` (`bfefc0b78`).
- **Note for Windows `/O2` / LTCG:** Single-call-site anonymous-namespace helpers (`TripMetaPage.cpp`, `TripFoesPage.cpp`, `TripCarRules.cpp`) are still eligible for compiler auto-inlining at `-O3` / `/O2` (while `FTripCurios`'s member helpers stayed out-of-line). If MSVC `/O2` Shipping still reports C4883 on any of those three or on the next-largest untouched functions (`TripShows.cpp:271` `FTripShows::Draw` at 22.6 KB, `TripStop.cpp:154` `FTripPages::Pause` at 17.5 KB, `TripRoutePage.cpp:85` `FTripPages::PaintRoutes` at 15.5 KB, `TripVacation.cpp:639` `FPage::Draw` at 14.9 KB), mark the split helpers `FORCENOINLINE` (not defined in `harness/engine/` stubs, so not added here).

### 3. Struct and class mixed up (MSVC C4099) — 0 defects found
- Audited all 121 Road Trip files with `clang++ -Wmismatched-tags` and a cross-repo forward-declaration audit against all 1,055 files in `Game/Source/WipeoutBuggy/` plus UE5 engine tags (`AActor`, `FJsonObject`, `SWidget`, `UCapsuleComponent`, `UInstancedStaticMeshComponent`, `UMaterialInstanceDynamic`, `UStaticMeshComponent`, `UTextRenderComponent`, `UWorld`). Zero mismatches.

### 4. `*(...)` of temporary text gone by the next line — 0 defects found
- Audited every `*` string dereference, `TCHAR*` assignment, `return *`, and aggregate initializer across all 121 files. Every temporary `*(FString)` is consumed within the same full-expression; the three `const TCHAR*` pointers stored in `TripSound::Moments()` / `TripSound::Weapons()` (`TripSound.cpp:166-194`) point into function-local `static TArray<FString>` arrays pre-reserved above their element counts (20 >= 15, 30 >= 22, 58 >= 58).

### 5. Lambdas keeping a reference to something that ends — 0 defects found
- Audited all 107 reference-capturing lambdas across all 71 `.cpp` files and every stored callback (`Spots.Add`, `TFunction`, `Scenes`, `Stops`, `FTunePageMaker`, `Board->Mix`, `OnRecover`, `AddWeakLambda`). All `[&]` helpers in `TripFoesPage.cpp`, `TripMetaPage.cpp`, and `TripPages.cpp` execute synchronously before returning; every stored callback captures by value, by `TWeakObjectPtr`, or by reference to the owning `ARoadTrip` (reset each frame in `Spots.Begin()`).

### 6. Statics that survive leaving a trip — 6 proven leaks fixed
1. **`Game/Source/WipeoutBuggy/TripSecrets.cpp:256, 264-284` (`ToysWere` + timers)** — fixed in `c7c381a37`:
   - `FTripSecrets::ResetActive()` and `Leave()` never reset `ToysWere` (nor `LookWait`, `BellWait`, `bWasBoosting` in `Leave()`). After Trip 1 used 6 toys in Lunatic Park, Trip 2 entered with `ToysWere == 6` and `Trip.Toys.Used == 0`, causing `Used > ToysWere` (`TripSecrets.cpp:749`) to swallow the first bumper hit so 6 hits failed to solve `ParkPinball`.
2. **`Game/Source/WipeoutBuggy/TripDares.cpp:123-155` (missing `Leave()` override)** — fixed in `08450b0b9`:
   - `FTripDares` had no `Leave()` override. Leaving a dare trip left `Only().Mine`, `Rules`, `Extra`, `Won`, `Pay`, `bMet`, `bLate`, `bPaid`, and `Shout` intact: `TripDares::Running()`, `TripDares::Is(...)`, `TripDares::Packed()`, and `TripDares::HasRule(...)` (`TripDares.cpp:506`, which falls back to `Only().Rule(...)` when `Loan.Dare` is `NAME_None`) continued reporting the old dare and its rules outside any trip.
3. **`Game/Source/WipeoutBuggy/TripDriverRanks.cpp:35` (incomplete `Leave()`)** — fixed in `73c7eeef2`:
   - `TripDriverRanks::Leave()` cleared only `Runs` and `Left`, leaving `Used`, `Steps`, `Every`, `Turned`, `Count`, and `Spot` stale after leaving (`TripDriverRanks::Seconds()` kept returning the previous trip's count).
4. **`Game/Source/WipeoutBuggy/TripBook.cpp:231-236` (`Forget()` misses `Running`, `Won`, `Loan`)** — fixed in `8fc6b53ed`:
   - Unlike `FTripBook::Read()` (`TripBook.cpp:218`), `Forget()` did not reset `Running`, `Won`, or `Loan`, so a queued dare loan or mid-trip tallies survived a full reset.
5. **`Game/Source/WipeoutBuggy/TripDetours.cpp:95-107` (missing `Leave()` override)** — fixed in `306a221f9`:
   - `FTripDetours` had no `Leave()` override, leaving `LevelsLeft`, `LandsWas`, `bGolden`, and `bWind` populated after leaving a trip.
6. **`Game/Source/WipeoutBuggy/TripScrapbook.cpp:284` (incomplete `Leave()`)** — fixed in `70c4219f7`:
   - `FTripScrapbook::Leave()` cleared only `Unscrew()` and `Who`, leaving `Road`, `Look`, `Sent`, `bAnswered`, `bTold`, and `bFresh` unreset until the next trip's `Start()`.
- **Note on `TripGarageLook.cpp:342` (`static TMap<FName, FTripTile> Prizes`):** Verified safe — `TripAlbum::TileOf()` defaults `FTripTile::bOpen = true` and `TripGarageLook.cpp:360` recomputes `Shows.bHidden` from `G.bSecret && !G.bDone` each frame.
- **Note on `TripRoutePage.cpp:25` and `TripStop.cpp:354` (`static TMap<FString, TSharedPtr<FSlateBrush>>`):** Verified GC-safe — `Sign::PictureToKeep()` (`SignKit.cpp:225`) sets `bKeep = true` so `Sign::LetGo()` does not release those `UTexture2D` assets.

### 7. Things that exist only outside Shipping (`UE_BUILD_SHIPPING=1` / `NO_LOGGING=1`) and MSVC C4189 / C4701 — 3 commits
1. **Shipping `NO_LOGGING=1` unused variables and wasted physics query** — fixed in `5613a1696`:
   - `Game/Source/WipeoutBuggy/TripFilm.cpp:194-200`: `Boss` and `To` are only used inside `UE_LOG`, triggering MSVC C4189 / `-Wunused-variable` in Shipping (`NO_LOGGING=1`). Guarded with `#if !NO_LOGGING`.
   - `Game/Source/WipeoutBuggy/TripFilm.cpp:427-434`: `FString In` and the `OverlapMultiByChannel` loop are only used inside `UE_LOG`, wasting a physics overlap query and triggering C4189 in Shipping. Guarded with `#if !NO_LOGGING`.
   - `Game/Source/WipeoutBuggy/TripWalk.cpp:138-140`: `const FVector P` is only used inside `UE_LOG`, triggering C4189 in Shipping. Guarded with `#if !NO_LOGGING`.
2. **Always-unused locals (MSVC C4189)** — fixed in `65defee26`:
   - `Game/Source/WipeoutBuggy/TripDares.cpp:145` (`const FName Was = Mine;`)
   - `Game/Source/WipeoutBuggy/TripFolk.cpp:39` (`const double Clock = C.Clock();`)
   - `Game/Source/WipeoutBuggy/TripRecipes.cpp:388` (`UTunePanel* Me = &Panel;`)
3. **Uninitialized local before conditional `GetPlayerViewPoint`** — fixed in `e6580441d`:
   - `Game/Source/WipeoutBuggy/TripFilm.cpp:457`: `FVector Eye;` and `FRotator Aim;` were uninitialized if `GetFirstPlayerController()` returned `nullptr` (unlike line 421 which initialized `Eye = FVector::ZeroVector`).
- **Non-Shipping API check:** Checked all uses of `GGameThreadTime`, `GRenderThreadTime`, `RHIGetGPUFrameCycles`, `FScreenshotRequest`, `FInputKeyEventArgs::CreateSimulated`, `FParse`, `FCommandLine`, `GEngine->Exec` across `TripTest.cpp`, `TripFilm.cpp`, `TripWalk.cpp`. All exist in UE5 Shipping builds and match main-game usage (`SpeedTest.cpp`, `LongPictures.cpp`, `FingerPlay.cpp`).

### 8. Missing includes (`bUseUnity = false`) & Windows header macro hygiene — 0 confirmed errors
- Compiled all 49 `Trip*.h` + `RoadTrip.h` headers standalone without `WipeoutBuggyPCH.h`: 0 errors (only warning was `TripArms.h:27` C4458, now fixed).
- Audited all 121 files against `WipeoutBuggyPCH.h` and real UE5 non-PCH headers (`Engine/OverlapResult.h`, `DynamicRHI.h`, `UnrealClient.h`, `Components/TextRenderComponent.h`, `Components/CapsuleComponent.h`, `HAL/FileManager.h`, `HAL/PlatformMisc.h`, `InputKeyEventArgs.h`, `Sound/SoundWave.h`, `UObject/StrongObjectPtr.h`, `Widgets/Layout/SBox.h`): every required header is included directly or via `WipeoutBuggyPCH.h` / its own `.h`.
- Checked all 121 files for `<windows.h>` macro name collisions (`GetObject`, `PlaySound`, `DrawText`, `SendMessage`, `PostMessage`, `CreateWindow`, `CopyFile`, `DeleteFile`, `MoveFile`, `Yield`, etc.): 0 collisions (`FApp::GetCurrentTime` in `TripFilm.cpp` is standard UE5, undef'd by `WindowsHWrapper.h`).

---

## Regression tests added
- `harness/TripWindowsReadTests.cpp` (`1d7196540`, `8748bae6e`), registered via `FTripMore` (`play tripmore .. winread`):
  - All 4 assertions failed before the fixes (`4 failed`) and pass after (`0 failed`):
    1. `TripSecrets` resets `ToysWere` between trips (6 bumper hits solve `ParkPinball` after a prior trip used 6 toys).
    2. `TripDares` clears active dare, rules, and luggage pay on `Leave()`.
    3. `TripDriverRanks` clears `Used` (`Seconds() == 0`) on `Leave()`.
    4. `FTripBook::Forget()` clears pending dare `Loan`.

---

## How it was proven
- **Fresh harness build (`make -j$(nproc) GAME=../Game/Source/WipeoutBuggy OUT=build`):** exit `0`, 0 errors, 0 warnings.
- **Windows name check (`python3 names.py`):** empty output, exit `0`.
- **Standalone header compile (all 49 `Trip*.h` + `RoadTrip.h` without PCH):** 0 errors, 0 warnings (after fixing `TripArms.h:27`).
- **Shipping + `NO_LOGGING=1` simulation compile (all 71 `Trip*.cpp` + `RoadTrip.cpp` with `-DUE_BUILD_SHIPPING=1 -DNO_LOGGING=1`, `UE_LOG` no-op, `-Wunused-variable -Wunused-but-set-variable -Wunused-function -Wshadow-field -Wmismatched-tags -Wshadow-all -Wdangling -Wdangling-gsl -Wreturn-stack-address`):** `71 files, errs=0, warns=0`.
- **`./build/play tripkeys ..`:** `0 failed`.
- **`./build/play foes ..`:** `0 failed`.
- **`./build/play tripmore .. winread`:** `4 failed` before fixes → `0 failed` (4/4 passing) after fixes.
- **Modified-module `tripmore` suites (`dares`, `secrets`, `ladders`, `curios`, `recipes`, `scrapbook`, `garage`, `folk`, `arms`):** all 9 passed with `0 failed` (10/10 including `winread`).
- **`python3 trip_count.py player 24 Medium route=WorldTour`** (seeds `1..24`, run in 3 batches of 8 via `TRIP_FIRST_SEED=1/9/17`):
  - `player 24 Medium route=WorldTour: won 21 of 24, wrecked 3, 1259 s, level 47, 6.2 bosses`
  - `health by minute [100, 98, 98, 92, 97, 91, 86, 94, 91, 85, 91, 98, 95, 97, 93, 91, 89, 93, 91, 91, 92, 89]` (0 crashes, 0 hangs).

## What stays unproven
- **Real Windows MSVC + UE5.9 UBT Shipping build (`bUseUnity = false`, `/W4 /WX`):** This Linux VM has Clang 18 and `harness/engine/` stubs, not MSVC or full UE5 headers. One real Windows Shipping build on the PC is still needed to verify:
  1. MSVC's exact `/O2` C4883 IL threshold on the split helpers and on remaining medium-large functions (`TripShows.cpp:271`, `TripStop.cpp:154`, `TripRoutePage.cpp:85`, `TripVacation.cpp:639`).
  2. Real UE5 transitive header dependencies in non-unity Windows Shipping compilation (without `harness/engine/` combined stubs).
  3. Real Windows Shipping linker checks for any engine symbol stripped only under UE5 `UE_BUILD_SHIPPING=1` (e.g. `FInputKeyEventArgs::CreateSimulated` or `FScreenshotRequest` / `RHIGetGPUFrameCycles` linkage on Windows Shipping).
