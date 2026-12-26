# Mid-round hitches audit (`Game/Source/WipeoutBuggy`)

**Findings by an agent, 25 December 2026.** Not decided by the owner. Code audit of `Game/Source/WipeoutBuggy` against `next` (`45dff962`), with zero-behavior-change fixes delivered in separate PRs and all report-only findings listed below. **Stall durations below are code-analysis estimates, not Unreal Engine profiler measurements** (this audit used only the headless C++ harness, not Unreal).

---

## Summary of already-submitted fixes (zero-behavior-change)

The following safe findings from the same audit were split into PRs targeting `next` and verified for exact-seed determinism in the C++ harness (`first-look.txt`, `last-waves.txt`, and a custom Coast Hard waves 11-15 scenario with `RoofTower 5`, `SunscreenSlick 5`, `FireTrail 5`):

| PR | State at writing | Finding fixed | Files |
|---|---|---|---|
| PR #321 | Merged | Indexed `tower_stats.csv` rows by tower, path, and tier in `FGameData::Load` so `FGameData::TowerStats` no longer scans up to 9,113 CSV rows per call | `Game/Source/WipeoutBuggy/GameData.h`, `GameData.cpp` |
| PR #322 | Merged | Pruned `FSpecialEnemies::Jobs` and `Dress->Outfits` via O(1) `Crowd->Find(Id, true)` instead of allocating two unreserved `TSet<int32>`s and scanning all 700 surfers every 0.25 s | `Game/Source/WipeoutBuggy/SpecialEnemies.cpp`, `SpecialJobs.cpp` |
| PR #325 | Merged | Used `Surfers->BossIndices()` and `Surfers->Boss()` in `ARoundGame::DriveIntoSurfers` / `CheckEnd`, and batched same-step `Queue.RemoveAt(0)` pops | `Game/Source/WipeoutBuggy/RoundGame.cpp` |
| PR #329 | Open (CI green) | Cached `APawn` list every 0.5 s under `FViewCull::bWorldFast` in `AWildlife::Tick` and cached `AWildlife::Get` with a weak pointer | `Game/Source/WipeoutBuggy/Wildlife.h`, `Wildlife.cpp` |
| PR #341 | Open (CI green) | Iterated `Round->AllTowers()` outside the build screen in `AFinds::DrawGnorman` and used `BossIndices()` in `MoveGnorman` / `FishNow` | `Game/Source/WipeoutBuggy/FindsGnorman.cpp` |
| PR #347 | Open (CI green) | Pruned expired `Rested` entries while slick patches stay active and reserved `Order` in `FSunscreenAct::Draw` | `Game/Source/WipeoutBuggy/WeaponSunscreen.cpp` |
| PR #351 | Open (CI green) | Pruned expired `AArsenal::BurnRest` entries while fire tiles stay active and pruned gone surfer IDs from `FChainRings::Members` | `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp`, `ChainRings.h`, `ChainRings.cpp` |

---

## Report-only findings, worst first

These were not changed because they either affect visible/audible player behavior, trade off RAM/load time/crash safety, touch shadow or material code, or require Unreal profiling to judge.

### 1. Synchronous mid-round merged-tower disk load (`WaitUntilComplete()`)

- **Code:**
  - `Game/Source/WipeoutBuggy/RoundArt.cpp:343-354` (`FRoundArt::Merging`): `if (Mine.Num() > Before) Mine.Last()->WaitUntilComplete();`
  - `Game/Source/WipeoutBuggy/RoundArt.cpp:194`: `AskMerges(*For)` only preloads merged towers in Endless mode or when `FMerged::bAnyRound` is enabled.
- **Estimated stall & frequency:** ~50-300+ ms game-thread freeze (estimate, not measured in Unreal) whenever a merged tower is created outside Endless or before async `AskMerges` finishes.
- **How to see it:** Start a standard round on Coast in Unreal, upgrade two compatible towers until they merge, and trigger the merge while watching frame time (`stat unit` / `stat game`).
- **Why report-only:** Preloading merged towers at round start increases RAM and load time; making the load non-blocking causes visible pop-in until streaming finishes.

### 2. Synchronous `ForceGarbageCollection(false)` on wave clear

- **Code:**
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:620, 627` (`ARoundGame::CheckEnd`): calls `GEngine->ForceGarbageCollection(false)` on win and on wave clears spaced by `WaveBreakGCEvery`.
  - `Game/Source/WipeoutBuggy/RoundGame.h:198-200`: `bWaveBreakGC = true`, `WaveBreakGCEvery = 120.f`.
- **Estimated stall & frequency:** ~20-80+ ms game-thread stall (estimate, not measured in Unreal) roughly once every 120 s on wave clear. Noticeable when driving continuously between nonstop waves.
- **How to see it:** Play Coast in nonstop mode past 120 s of play time and watch frame time at the moment the next wave clears.
- **Why report-only:** Disabling or deferring GC changes memory growth and Unreal's own automatic GC cadence; needs Unreal profiling.

### 3. Synchronous 5-operation disk save (`FSafeFile::Save`) and `PlayLog::Flush` during a round

- **Code:**
  - `Game/Source/WipeoutBuggy/RoundSave.cpp:140-150` (`FRoundSave::Keep`, `FRoundSave::BeforeWave`), called from `RoundGame.cpp:345` (`StartWave`) and on wave end / pause.
  - `Game/Source/WipeoutBuggy/SafeFile.cpp:84-96`: writes `.new` (`SaveStringToFile`), reads the whole file back to verify (`LoadFileToString`), copies current save to `.previous`, moves `.new` into place, and copies to `.copy`.
  - `Game/Source/WipeoutBuggy/PlayLog.cpp:523`: synchronous `FFileHelper::SaveStringToFile(..., FILEWRITE_Append)` on flush.
- **Estimated stall & frequency:** ~5-50+ ms spike (estimate, not measured in Unreal) 2-3 times per wave (wave start, wave end, pause), amplified on Windows by NTFS metadata flushes and real-time antivirus scanning of newly written files.
- **How to see it:** Play several consecutive waves on Windows while recording frame spikes on wave start and wave clear.
- **Since 25 December** the files of the round and the profile are written on a thread of their own during a round, see [round-save.md](../round-save.md). Making the text stays in the picture. `PlayLog::Flush`, the settings and the tank's hats still write right away.

### 4. Full-map shadow rebuilds on every tower build, sell, or merge

- **Code:**
  - `Game/Source/WipeoutBuggy/SoftSpots.cpp:115-158, 200` (`ASoftSpots::PutStill`, `Tick`): whenever `StillFor != Towers`, rebuilds all static scenery soft spots by running `FindGround` line traces for every `AArtInstances` instance and `AStaticMeshActor` on the map (2,000-5,000+ line traces in one frame).
  - `Game/Source/WipeoutBuggy/SunShadows.cpp:751-767, 895-1112` (`USunShadowsSubsystem::SyncComponentTags`, `UpdateProxyPools`): whenever the tower count changes, runs `SyncComponentTags(true)` (`TObjectIterator<UStaticMeshComponent>` over the entire engine) and `UpdateProxyPools(true)` (`ClearInstances`/`AddInstances`/`MarkRenderStateDirty`). Every frame, `UpdateProxyPools(false)` also iterates all up to 700 surfers instead of `CrowdPtr->BossIndices()`.
- **Estimated stall & frequency:** ~10-50+ ms spike (estimate, not measured in Unreal) on every tower build, sell, merge, or mid-wave `RoofTower` landing.
- **How to see it:** On Coast in Unreal, place or sell a tower (or drop a `RoofTower` crate mid-wave) while watching `stat game`.
- **Measured on 26 December** (cloud, no graphics card, 2,200 parts at the Dam): the look at every part took 1.3 to 1.9 ms, and it ran every 0.75 s too, all in one picture. Now each picture looks at a few parts, about 0.005 ms on average and rarely more than 0.1, and gets round in the same 0.75 s. Each mesh's name is read only once. After a tower is built, sold or merged everything is still looked at in one picture, which now takes 0.5 to 1 ms. The same parts get a far shadow as before, on Coast and at the Dam. In the first three pictures of a map everything is still looked at, or 36 parts of the tank would get their far shadow 0.3 s late on Coast. With the simple shapes for big things on (`-SpeedOn=ShadowBigProxies=1`), no part throws its shadow twice for longer than half a second, and none stays without one.
- **Why report-only:** Shadow code is being worked on separately and requires Unreal visual/render verification.

### 5. Assets missing from round preload causing mid-round `LoadObject`/`TryLoad` and `RegisterComponent` spikes

- **Code:**
  - `Game/Source/WipeoutBuggy/FinaleWave.cpp:23-32` (`ADamFinale::MakeWave`): synchronous `Fin_GreatWave` `TryLoad`, `CreateDynamicMaterialInstance`, and `TActorIterator<AActor>` over all actors when the Dam finale triggers.
  - `Game/Source/WipeoutBuggy/PropArt.cpp:317-323` (`FPropArt::Blend`): `LoadObject<UMaterialInterface>` (`M_PropGlass`) and MID creation on the first translucent prop (`Warning_Ring`/`Shark_Ripple` with `FClearFight::Whole()`).
  - `Game/Source/WipeoutBuggy/WeaponBlackHoleDrain.cpp:311`: `LoadObject<UMaterialParameterCollection>` (`MPC_Holes`) on the first drain tick.
  - `Game/Source/WipeoutBuggy/TruckLooks.cpp:47` (`FNewCarLooks::ShowDigit`): `LoadObject<UStaticMesh>` (`Digit_0..9`) mid-round when the tow-truck counter changes.
  - `Game/Source/WipeoutBuggy/SignKit.cpp:101`: synchronous `L.Path.TryLoad()` inside `OnPaint()` for screen textures skipped by round preloading (Pause, All Upgrades, End cards, Endless overlays).
  - Mid-round `NewObject` + `RegisterComponent`: `Game/Source/WipeoutBuggy/FreshFights.cpp:531-548` (`PlaceRamp` on Excess Baggage burst), `Game/Source/WipeoutBuggy/SmallCoast.cpp:341-356` (`MakeSolid`), `Game/Source/WipeoutBuggy/SmallRedwater.cpp:138-159` (`RaiseHaze`).
- **Estimated stall & frequency:** ~10-150 ms one-time hitches (estimate, not measured in Unreal) the first time each event, weapon, or screen triggers in a round.
- **How to see it:** Trigger the Dam finale, fire Black Hole Drain, increment the tow-truck counter, open Pause/All Upgrades mid-round, or trigger Coast/Redwater/Excess Baggage events in a fresh Unreal session (cold disk/asset cache).
- **Why report-only:** Preloading trades off startup time and VRAM, and component pooling affects visuals; needs Unreal to judge.

### 6. Build-screen free-placement complex traces and ghost actor churn

- **Code:**
  - `Game/Source/WipeoutBuggy/RoundScreens.cpp:200-230, 1642-1651` (`SRoundScreens::Tick`, `FBuildRules::Check`): runs `Check()` every frame while the build screen is open, even when the cursor has not moved.
  - `Game/Source/WipeoutBuggy/TowerAct.cpp:294-352` (`TowerFit::Runway`, `TowerFit::Stand`): moving the cursor with `RampTower` or `LifeguardPost` runs `Runway()` up to 4 times (up to 36 complex line traces + 36 `ECC_Vehicle` box overlaps) without caching; switching tower/pad destroys and respawns `ATowerActor`.
- **Estimated stall & frequency:** ~1-10 ms per frame while the build screen is open (estimate, not measured in Unreal), spiking when sweeping `RampTower`/`LifeguardPost` or toggling towers.
- **How to see it:** Open the build screen on Coast in Unreal, select `RampTower` or `LifeguardPost`, and sweep the cursor across slopes or switch towers repeatedly.
- **Why report-only:** Build-screen Slate ticks do not run in the headless harness, and `Runway()` overlaps live `ATowerActor` collision so caching requires careful invalidation tested in Unreal.

### 7. Camera wall-fading complex traces and per-slot MID churn

- **Code:**
  - `Game/Source/WipeoutBuggy/BuggyPawn.cpp:1087-1130` (`ABuggyPawn::FadeWalls`)
- **Estimated stall & frequency:** Every frame runs up to 18 complex line traces + 1 complex sphere `OverlapMultiByChannel`, creates fresh `UMaterialInstanceDynamic`s per material slot on walls entering camera sight, and calls `EmptyOverrideMaterials()` 0.3 s later (estimate, not measured in Unreal).
- **How to see it:** Drive along buildings, pillars, or canyon walls on Coast or Dam so geometry repeatedly crosses between the camera and the car.
- **Why report-only:** Material code is out of scope for this audit and needs Unreal render-thread profiling.

### 8. `ARoundGame::Tick` 4x substepping spiral of death

- **Code:**
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:437-438`
- **Estimated stall & frequency:** Any single hitch >34 ms causes the next frame to run `Fight()` 2-4 times back-to-back, multiplying late-wave combat CPU by 2x-4x and turning one stall into a cluster of slow frames (estimate, not measured in Unreal).
- **How to see it:** Trigger any >34 ms stall (e.g., GC or wave save) during Coast waves 25-30 with 600+ surfers and inspect consecutive frame times.
- **Why report-only:** Capping substeps changes simulation pacing when frame rate drops, which players notice.

### 9. 60-globe same-frame burst in `FSnowGlobeAct::Show`

- **Code:**
  - `Game/Source/WipeoutBuggy/MergedCrowds.cpp:204-224` (`FSnowGlobeAct::Show`), `MergedCrowds.cpp:256-261` (`FindBosses`)
- **Estimated stall & frequency:** Up to 60 snow globes can expire on the same frame, firing up to 60 `Splash()` and `Say("Pops")` calls at once (and `FindBosses()` scans all surfers linearly).
- **How to see it:** Build the merged snow-globe tower during waves 25-30 with 500+ surfers so a full batch expires together.
- **Why report-only:** Staggering globe pops changes visible/audible behavior.

### 10. Wildlife complex traces in `RunOff` and `Tumble`

- **Code:**
  - `Game/Source/WipeoutBuggy/Wildlife.cpp:185` (`Free`), `Wildlife.cpp:558-571` (`RunOff`), `Wildlife.cpp:623-687` (`Tumble`)
- **Estimated stall & frequency:** Running beavers run 2 complex traces and scan all sites and road points every frame (`Free()`); up to 16-40 rolling tumbleweeds run complex `Floor` traces every `LookEvery` (0.045 s).
- **How to see it:** Drive near beavers on Dam/Redwater or tumbleweeds on desert/race maps while profiling `AWildlife::Tick`.
- **Why report-only:** Switching from complex traces to `FWalkGrid` or simple collision changes visible animal heights and paths; needs Unreal.

### 11. Minor code-level items worth tracking

- **Double `FillCells()` per `ACrowd::Advance()`:** `Game/Source/WipeoutBuggy/Crowd.cpp:764, 852` rebuilds both `Cells` and `WideCells` for up to 700 surfers twice per advance step; skipping the second rebuild requires dirty-tracking because weapons, car rams, and spawns can move/add surfers in between.
- **Cold-cell complex ground traces and unreset `AArsenal::Floors`:** `Game/Source/WipeoutBuggy/Crowd.cpp:601` (`ACrowd::Ground`) and `Game/Source/WipeoutBuggy/Arsenal.cpp:387` (`SampleFloorQuad`) run 3 complex traces per newly visited 1 m cell; `AArsenal::Floors` is not cleared across restarts/level changes.
- **Per-paint unreserved `TMap Groups` in `SRoundScreens::BuildMap`:** `Game/Source/WipeoutBuggy/RoundScreens.cpp:1312-1330` allocates a fresh unreserved `TMap` every build-map paint frame (unlike `MiniMap`, which reuses `MiniScratchGroups`).
- **Full-crowd `ContainsByPredicate` scans in `CarTricksMore.cpp`:** `Game/Source/WipeoutBuggy/CarTricksMore.cpp:304, 330, 484` linearly scans all up to 700 surfers with `ContainsByPredicate` instead of looking up caught/thrown IDs via `Crowd->Find(X.Id)`.
