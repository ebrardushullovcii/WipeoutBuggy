# Object Lifetime Audit (`Game/Source/WipeoutBuggy`)

Audit of all C++ files under `Game/Source/WipeoutBuggy` for raw `UObject*` references without `UPROPERTY` or weak pointers, timers and lambdas that can outlive their owner, delegates never removed, and cross-round/map/race state left behind on teardown. Ranked worst-first by crash likelihood.

## Summary of Delivered Fixes

| Finding | Severity | Status | Pull Request |
|---|---|---|---|
| 1. `GlareAct.cpp` `BurnPool.Mesh` UAF on map change | Critical | Merged (`738e2233`) | PR #323 |
| 2. `Crowd` enemy subsystem singletons after `EndPlay` + raw `ACrowd::Round` | High | Open (CI green) | PR #327 |
| 3. `MergedTowers.cpp` / `PhonyAct.cpp` `MergedBags` leak + missing `~FPhonyAct` | High | Open (CI green) | PR #330 |
| 4. `MaxAct.cpp` raw `IsValid()` on `BandClothPool` / `BandStripePool` | Medium-High | Open (CI green) | PR #342 |
| 5. `RaceDirector.cpp` raw `this` in `Car->OnRecover` | Medium | Open (CI green) | PR #356 |
| 6. `MenuTest.{h,cpp}` 10 raw-`this` timers + raw `ARoundGame* Round` | Medium | Open (CI green) | PR #356 |
| 7. `RoundTest.cpp` raw `this` in `Loot()->Decide` / `DecideMerge` | Medium | Open (CI green) | PR #356 |
| 8. `CarEffectsPage.cpp` static `SWidget` `Numbers` outliving Slate | Medium | Open (CI green) | PR #361 |
| 9. `TunePages.cpp` static `SWidget` `Play.Widget` outliving Slate / PIE | Medium | Open (CI green) | PR #361 |
| 10. `Problems.cpp` static `SWidget` `Box` + `bTyping` outliving Slate / PIE | Medium | Open (CI green) | PR #361 |
| 11. `TunePanel.cpp` `Deinitialize()` leaves `Panel` / `Note` attached to viewport | Medium | Waiting on PR #338 | — |

---

## Certain Findings (Ranked Worst-First)

### 1. Critical — Use-after-free on `FGlareStage::BurnPool.Mesh` across map changes (Fixed in PR #323)
- **File & lines:** `Game/Source/WipeoutBuggy/GlareAct.cpp:45-63, 508, 557`
- **How to reproduce / show:**
  1. Start a round on Coast, build a Glare (`Lighthouse`) tower, and let it ignite at least one surfer so `GlareStageNow.BurnPool.Mesh` is created (owned by that `ARoundGame`).
  2. Travel to another map (e.g. Redwater or Dam) so the old `ARoundGame` and its `UPooledMeshComponent` are destroyed and garbage-collected.
  3. On the first tick of the new map, `ARoundGame::Tick` calls `FGlare::FlushSharedShorts(*this)` -> `GlareStageOf(Round)`. Because `GlareStageNow.Round.Get() != &InRound`, line 58 evaluates `IsValid(GlareStageNow.BurnPool.Mesh)` on the raw pointer to already-freed memory -> use-after-free crash. Line 508 evaluates `IsValid(Stage.BurnPool.Mesh)` on the raw pointer every tick.
- **Fix (PR #323):** Store a companion `TWeakObjectPtr<UInstancedStaticMeshComponent> BurnMeshComp` in `FGlareStage`, destroy and validate through `BurnMeshComp.Get()`, and early-out in `FGlareAct::ReleasePooledFx()` when all handles are already `InvalidHandle`.

### 2. High — Stale static enemy-subsystem singletons after `ACrowd::EndPlay` + raw `ACrowd::Round` (Fixed in PR #327)
- **File & lines:** `Game/Source/WipeoutBuggy/Crowd.h:714`, `Crowd.cpp:88-93`, `NewerEnemies.h:71-73`, `SpecialEnemies.h:349-352`, `FreshBosses.h:243-246`, `ChainRings.h:91-93`
- **How to reproduce / show:**
  1. Start a tower-defense round so `ACrowd::Setup` sets `FNewerEnemies::Current`, `FSpecialEnemies::Current`, and `FFreshBosses::Current` (along with raw `Crowd`/`Round` back-pointers, including in `FChainRings`).
  2. Leave the round map (e.g. travel to a race or another map). `ACrowd::EndPlay` runs immediately, but `~ACrowd()` does not run until a later GC pass.
  3. Between `EndPlay` and GC, `FNewerEnemies::Get()`, `FSpecialEnemies::Get()`, and `FFreshBosses::Get()` still return pointers into the ended `ACrowd` with stale `Crowd`/`Round` pointers. `ACrowd::Round` was also a raw `ARoundGame*` without `UPROPERTY()`.
  4. Automated check added in PR #327: `HARNESS_SECONDS=40 ./harness/build/play . harness/maps Coast -TowerTest=crowd_endplay` builds a Sublet Hotel (`HermitCrab` tier 6 path A) and a Whistler (`LifeguardPost`), waits until guests are checked in and guards are actively fooling surfers, calls `ACrowd::EndPlay` first, verifies all three `Get()` pointers become null, then calls `EndPlay` on both towers to verify `SubletAct::CheckOut(true)` (`Map->`) and `WhistlerAct::Free()` (`Round->Rule`) still succeed without crashing.
- **Fix (PR #327):** Added `Detach()` on `FChainRings`, `FNewerEnemies`, `FSpecialEnemies`, and `FFreshBosses` called in `ACrowd::EndPlay` and destructors (with `if (!Crowd) return;` guards in `Advance`), and marked `ACrowd::Round` as `UPROPERTY() TObjectPtr<ARoundGame>` without nulling `Round`/`Map` in `ACrowd::EndPlay`.

### 3. High — Leaked dead `const FMergedAct*` keys in static `MergedBags` across level teardown + missing `~FPhonyAct` guard (Fixed in PR #330)
- **File & lines:** `Game/Source/WipeoutBuggy/MergedTowers.cpp:298-305`, `PhonyAct.cpp:183, 200-208, 1333, 1361-1365`
- **How to reproduce / show:**
  1. Build a merged Big Phony tower (`DunkTank`, `WackyWalter`, `FreeSamples`, or `BugZapper`) and let it tick so `MergedBags` records `&Merged`.
  2. Leave the level (map travel or PIE stop) while the merged tower is standing. `FMergedAct::End()` returns early at `MergedTowers.cpp:301` (`if (!World || World->bIsTearingDown || !IsValid(C)) return;`) before calling `FPhony::MergedStop(*this)` at line 304.
  3. Dead `const FMergedAct*` keys remain in static `MergedBags` across levels; a later `FMergedAct` allocated at the same address inherits stale bag phase/clock/target state. Separately, `FPhonyAct` registers `this` in `static TArray<FPhonyAct*> AllPhonies` in `Begin()` and only removes it in `End()` with no destructor guard.
- **Fix (PR #330):** Call `FPhony::MergedStop(*this)` before the `bIsTearingDown` early return, guard `FHandbags::ForgetOwner` on `World && !World->bIsTearingDown`, and add `~FPhonyAct()` removing `this` from `AllPhonies`.

### 4. Medium-High — Raw `IsValid()` on `FInstancePool::Mesh` in `MaxAct.cpp` (Fixed in PR #342)
- **File & lines:** `Game/Source/WipeoutBuggy/MaxAct.cpp:139, 525-526, 599-600, 691-692`
- **How to reproduce / show:**
  1. Build a Max (`Coach`) tower alongside other towers so `StageNow.BandClothPool.Mesh` and `StageNow.BandStripePool.Mesh` are allocated on `ARoundGame`.
  2. If either `UInstancedStaticMeshComponent` is destroyed and GC'd while `StageNow.Round` still matches (e.g. toggling `FMax::bInstanceBands` or restarting after component destruction), `EnsureBandPools`, `Dress`, or `StartOver` calls `IsValid(...)` on the raw freed pointer -> use-after-free.
- **Fix (PR #342):** Pair both pools with `TWeakObjectPtr<UInstancedStaticMeshComponent> BandClothComp, BandStripeComp` in `FStage` and route validation and `DestroyComponent()` through `.Get()`.

### 5. Medium — `ARaceDirector` raw `this` in `Car->OnRecover` (Fixed in PR #356)
- **File & lines:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:145-151`
- **How to reproduce / show:**
  1. Start any race so `ARaceDirector::BeginPlay` binds `Car->OnRecover = [this](...)` (while `Car->OnLanded` on line 144 uses `AddWeakLambda`). `ARaceDirector` has no `EndPlay` clearing `Car->OnRecover`.
  2. Destroy `ARaceDirector` before `ABuggyPawn` (e.g. unordered level teardown or respawn) and trigger car recovery -> `OnRecover` dereferences the destroyed `ARaceDirector*`.
- **Fix (PR #356):** Capture `TWeakObjectPtr<ARaceDirector> Self(this)` and check `Self.Get()` and `Racers.IsValidIndex(PlayerId)`.

### 6. Medium — `AMenuTest` raw `this` in 10 `SetTimer` callbacks + raw `ARoundGame* Round` (Fixed in PR #356)
- **File & lines:** `Game/Source/WipeoutBuggy/MenuTest.h:73`, `MenuTest.cpp:100, 202, 212, 216, 218, 226, 227, 228, 615, 713`
- **How to reproduce / show:**
  1. Run `-MenuTest=drivers`, `-MenuTest=items`, `-MenuTest=slopes`, or `-MenuTest=kept`.
  2. Destroy `AMenuTest` early (e.g. abort or stop PIE) while one of the 8 one-shot timers or 2 repeating 0.2 s timers (`Walk`, `open_all`) is active. All 10 timers capture raw `this` with discarded handles and no `EndPlay` cancellation -> use-after-free when the timer fires. `AMenuTest::Round` also lacked `UPROPERTY()`.
- **Fix (PR #356):** Mark `AMenuTest::Round` as `UPROPERTY() TObjectPtr<ARoundGame>`, switch all 10 timers to `FTimerDelegate::CreateWeakLambda(this, ...)`, store handles in `Timers`, and clear them in `AMenuTest::EndPlay`.

### 7. Medium — `ARoundTest` raw `this` in `Loot()->Decide` and `DecideMerge` (Fixed in PR #356)
- **File & lines:** `Game/Source/WipeoutBuggy/RoundTest.cpp:137-138`
- **How to reproduce / show:**
  1. Run a `-RoundTest=...` session so `ARoundTest::Start` sets `Round->Loot()->Decide` and `DecideMerge` capturing raw `this`.
  2. Destroy `ARoundTest` while `ARoundGame`/`ALootField` continues ticking and trigger a chest pickup or tower merge offer -> invokes the lambda on the destroyed `ARoundTest*`.
- **Fix (PR #356):** Capture `TWeakObjectPtr<ARoundTest> Self(this)` in both lambdas with safe fallback values (`0` / `Asks[0]`).

### 8. Medium — Static `TSharedPtr<SWidget> Numbers` outliving `FSlateApplication::Shutdown()` (Fixed in PR #361)
- **File & lines:** `Game/Source/WipeoutBuggy/CarEffectsPage.cpp:56-71`
- **How to reproduce / show:**
  1. Open F1 -> `Effect extras` -> enable `Grudge: show the numbers above enemies`.
  2. Quit the game or stop PIE without turning the switch off. `Numbers` is never released, so `~SWidget()` runs during C++ static teardown after `FSlateApplication::Shutdown()`.
- **Fix (PR #361):** Detach and reset `Numbers` / `NumbersIn` on `FWorldDelegates::OnWorldBeginTearDown` and `FCoreDelegates::OnPreExit`.

### 9. Medium — Static `FPlay::Widget` ("Jump meter") outliving Slate and leaking across PIE sessions (Fixed in PR #361)
- **File & lines:** `Game/Source/WipeoutBuggy/TunePages.cpp:138, 172-187`
- **How to reproduce / show:**
  1. Open F1 -> `Playground` -> enable `Jump meter`.
  2. Quit the game (triggers `~SWidget()` during static teardown after `FSlateApplication::Shutdown()`), or stop PIE and start PIE again (`Play.Widget.IsValid()` stays true from the dead viewport, so `Meter()` skips re-adding the jump meter to the new viewport).
- **Fix (PR #361):** Track `Play.WidgetWorld`, detach and reset on `OnWorldBeginTearDown` and `OnPreExit`, and verify `Play.WidgetWorld.Get() == Panel.World()` in `Meter()`.

### 10. Medium — Static `TSharedPtr<SWidget> Box` and `bTyping` outliving Slate and PIE sessions (Fixed in PR #361)
- **File & lines:** `Game/Source/WipeoutBuggy/Problems.cpp:38, 42, 134-154`
- **How to reproduce / show:**
  1. Press F3 so the typing prompt `Box` opens (`bTyping = true`).
  2. Quit the game, stop PIE, or travel maps without pressing Enter or Escape. On exit, `~SWidget()` runs after `FSlateApplication::Shutdown()`; in a second PIE session, `bTyping` stays `true` so F3 stops working permanently.
- **Fix (PR #361):** Track `BoxWorld` and detach/reset `Box`, `BoxWorld`, `bTyping`, and `ShowIn` on `OnWorldBeginTearDown` and `OnPreExit`.

### 11. Medium — `UTunePanel::Deinitialize()` drops `Panel` and `Note` without detaching them from `UGameViewportClient` (Deferred — waiting on PR #338)
- **File & lines:** `Game/Source/WipeoutBuggy/TunePanel.cpp:278-284`
- **How to reproduce / show:**
  1. Open the F1 menu (attaching `Panel` via `AddViewportWidgetContent(Panel.ToSharedRef(), 100)`) or trigger an F1 toast (`Note` via `AddViewportWidgetContent(Note.ToSharedRef(), 101)`).
  2. End PIE or shut down `UGameInstance` while `Panel` or `Note` is visible.
  3. `UTunePanel::Deinitialize()` executes `Panel.Reset(); Note.Reset();` without calling `UGameViewportClient::RemoveViewportWidgetContent(...)`, leaving strong viewport references holding `STunePanel` / `Note` until the viewport itself tears down (unlike `UTunePanel::Tick()` at line 295, which calls `RemoveViewportWidgetContent`).
- **Status:** Not yet submitted as a PR because open PR #338 modifies `Game/Source/WipeoutBuggy/TunePanel.cpp`. Fix once PR #338 lands: call `View->RemoveViewportWidgetContent(...)` for `Panel` and `Note` in `UTunePanel::Deinitialize()` before resetting them.

---

## Doubtful Findings (Reported Only — Not Changed)

### D1. Slate screen widgets caching raw pointers between `Tick` and `OnPaint` / input
- **File & lines:**
  - `Game/Source/WipeoutBuggy/MenuScreens.h:226-227` (`ARoundGame* Round`, `UProfile* Profile`; `Me()` dereferences `Profile` unconditionally at `MenuScreens.cpp:61`)
  - `Game/Source/WipeoutBuggy/RoundScreens.h:171` (`ARoundGame* Round`)
  - `Game/Source/WipeoutBuggy/RaceScreens.h:68-69` (`ARaceDirector* Race`, `const FRacer* Me` pointing into `TArray<FRacer>`)
  - `Game/Source/WipeoutBuggy/EndlessScreen.h:64` (`ARoundGame* Round`)
- **How it could be shown:** If Slate retains a transient `TSharedPtr` to one of these widgets across a frame boundary during level teardown and dispatches `OnPaint` or a mouse/key event after `ARoundGame`/`ARaceDirector`/`UProfile` is destroyed (or if `Racers` reallocates between `Tick` and `OnPaint`) before the next `Tick` refreshes the pointer.
- **Reason for doubt:** All owning controllers (`ARoundController::EndPlay`, `ARaceController::EndPlay`, `AEndless::EndPlay`) wrap the widgets in `SWeakWidget`, remove them from the viewport, and reset their `TSharedPtr` before world teardown, and `Tick` refreshes the cached pointers every frame.

### D2. Physics-thread raw `TArray<const AActor*>` and static `Currents` map
- **File & lines:** `Game/Source/WipeoutBuggy/BuggyPawn.h:277`, `RaceRival.h:84`, `BuggySim.h:75-78`, `BuggySim.cpp:89`, `DrainFlood.h:44`
- **How it could be shown:** Destroy a rival `ARaceRival` mid-race while `ABuggyPawn::AsyncPhysicsTickActor` still holds its raw pointer in `Sim.Others` and passes it to `FCollisionQueryParams::AddIgnoredActors`.
- **Reason for doubt:** In races, rivals and the player car are never destroyed mid-race, and `AActor::EndPlay` unregisters `AsyncPhysicsTickActor` before actor destruction. `DrainFlood::Currents` uses `const AActor*` only as an opaque map key (never dereferenced) and clears when `!Race`.

### D3. Static `TStrongObjectPtr` and `FSlateBrush` asset caches
- **File & lines:** `Game/Source/WipeoutBuggy/CarModels.cpp:151`, `LightShapes.cpp:159,163,178`, `OnePaint.cpp:329`, `RoundPreload.cpp:35`, `SignKit.cpp:65,72`, `MenuResults.cpp:259`, `MenuSettings.cpp:284`, `RaceSettings.cpp:501`, `RaceScreens.cpp:342`, `RoundScreens.cpp:685`
- **How it could be shown:** Unload/hot-reload the `WipeoutBuggy` game module DLL inside Unreal Editor (Live Coding / module unload) while the engine stays running, triggering static destructors on `TStrongObjectPtr` / `FSlateBrush` outside `GExitPurge`.
- **Reason for doubt:** Verified in UE 5.9 `StrongObjectPtr.cpp` that `ReleaseUObject` skips releasing when `GExitPurge` is true, so normal game exit is safe; `SignKit::PictureToKeep` pins textures with `TStrongObjectPtr` (`bKeep = true`), so `FSlateBrush` copies do not dangle during play. `LightShapes.cpp` and `OnePaint.cpp` are also look/material files.

### D4. Process-wide `FWorldDelegates` / `FCoreDelegates` / `FTSTicker` registrations never removed on `ShutdownModule`
- **File & lines:** `OnePaint.cpp:367,373`, `RaceArt.cpp:180`, `RaceMemory.cpp:89-91`, `RaceSpeed.cpp:237`, `DrainFlood.cpp:248`, `LongPictures.cpp:94,104-106`, `RoundArt.cpp:359`, `QualityShadows.cpp:32`, `FreshShadows.cpp:49`, `CutWithoutPicture.cpp:38`, `KeptNumbers.cpp:29`, `SpeedCount.cpp:56`, `ShadowReport.cpp:186`, `Census.cpp:256`, `SettingsTest.cpp:188`
- **How it could be shown:** Unload the game DLL in Unreal Editor without restarting the editor; the next world tick or core delegate broadcast would jump into an unloaded module address.
- **Reason for doubt:** Every handler is a static function or capture-less lambda that accesses worlds/actors via weak pointers, so monolithic/standalone builds remain valid until process exit.

### D5. Non-GC component pointers in plain C++ structs
- **File & lines:** `Game/Source/WipeoutBuggy/SceneryCasters.h:43-44` (`FGroup::Of`, `FGroup::Caster`), `MoonTrick.cpp:144,220,235` (`TObjectPtr<UInstancedStaticMeshComponent> Arm`), `SkiTrick.cpp:255,350,467,474` (`OwnHead`, `Chairs`)
- **How it could be shown:** Destroy `AArtInstances` and trigger GC while `AMapTricks` is still ticking `FMoonTrick` / `FSkiTrick`, causing `IsValid(Arm)` / `IsValid(OwnHead)` to read freed memory.
- **Reason for doubt:** `AArtInstances` components live for the entire level alongside `AMapTricks` and are never destroyed mid-round; `SceneryCasters.h` is shadow code and `Holder` owns `Caster`.

### D6. `Handbag.cpp` attraction callbacks capturing raw `ARoundGame* RoundPtr`
- **File & lines:** `Game/Source/WipeoutBuggy/Handbag.cpp:369-385`
- **How it could be shown:** Destroy and GC `ARoundGame` while `ACrowd` remains alive and ticks `Attractions`, causing `IsValid(RoundPtr)` to read freed memory.
- **Reason for doubt:** `Attractions` live on `ACrowd` in the same world as `ARoundGame` and are cleared in `ACrowd::Clear()` on restart.

### D7. `SkiTrick.cpp` `AddWeakLambda(Home, [this]...)`
- **File & lines:** `Game/Source/WipeoutBuggy/SkiTrick.cpp:89`
- **How it could be shown:** Reset `AMapTricks::Trick` while `Home` (`AMapTricks`) remains alive and `ABuggyPawn::OnLanded` fires.
- **Reason for doubt:** `AMapTricks` owns `Trick` (`TUniquePtr<FMapTrick>`) for its entire lifetime and never replaces it after `Open()`.

### D8. `FilmTape.cpp` `AddRaw(this, &FFilmTape::CaptureBackBuffer)` on macOS
- **File & lines:** `Game/Source/WipeoutBuggy/FilmTape.cpp:92`
- **How it could be shown:** On macOS, destroy an owning test actor (`ARoundTest`, `ATowerTest`, `AWeaponTest`, `AMenuTest`, `ASpeedTest`) abruptly while `FFilmTape` is recording without calling `Stop()` before render-thread backbuffer capture fires.
- **Reason for doubt:** `~FFilmTape()` calls `Stop()` with `FlushRenderingCommands()`, and all test actors call `Tape.Stop()` on completion.

### D9. Unpruned `TWeakObjectPtr` entries in static maps across level changes
- **File & lines:** `SpeedSwitches.cpp:171-178`, `OnePaint.cpp:31`, `Census.cpp:43`, `ShadowReport.cpp:38-39`, `RaceSpeed.cpp:52-54`, `BoardingLook.cpp:24`
- **How it could be shown:** Travel between maps repeatedly in a single session and inspect map sizes.
- **Reason for doubt:** Not a crash risk (`TWeakObjectPtr` safely becomes stale); only minor gradual memory growth over very long sessions.

### D10. `AEndless::Sell` not calling `FPluggedIn::Unplug()` when tower indices shift
- **File & lines:** `Game/Source/WipeoutBuggy/Endless.cpp:203-206`
- **How it could be shown:** In Endless mode with a Storm Grid plugging into tower index `N`, sell a tower with index `< N` so indices shift; `FPluggedIn` references the shifted index for one tick until `FStormGridAct::Move()` refreshes `Exits`.
- **Reason for doubt:** `Round->Tower(Index)` bounds-checks `Towers.IsValidIndex`, so it cannot crash; at worst it affects one tick of gameplay behavior.

### D11. `ATowerActor::Exit` raw `const ATowerActor*`
- **File & lines:** `Game/Source/WipeoutBuggy/TowerActor.h:202`, `TowerActor.cpp:960, 984`
- **How it could be shown:** Only if `ThinkCannon`/`ThinkFreezer`/`ThinkFan`/`ThinkLightning` destroyed the exit tower mid-`Think()`.
- **Reason for doubt:** `Exit` is set in `PlugIn()` and unconditionally cleared to `nullptr` at the end of the same `Think()` call, and none of those functions destroy towers.

---

## Testing Coverage

- **Tested:** Headless C++ harness build (`python3 harness/harness.py build`), `node sim/check-data.mjs`, `.githooks/pre-commit`, `first-look.txt` (all 6 PRs) and `against-unreal.txt` (PR #323 + GitHub CI on all 6 PRs), plus `-TowerTest=crowd_endplay` on PR #327 (reproduced segfault before fix, passed after fix).
- **Not tested:** Real Unreal Engine 5.9 Editor / UHT / packaged build runtime (real UObject GC across map travel, PIE stop/restart, real `FSlateApplication::Shutdown()`, `-MenuTest`, and macOS backbuffer capture).
