# Frame-Time Audit of `next`

> **Checked afterwards (23 December):** findings 1, 3, 4, 5 and 8 were compared with the code. The double sound from finding 5 is fixed. `TActorIterator` only collects the actors of the class it is asked for (`GetObjectsOfClass` in Unreal's `EngineUtils.h`), so finding 9 and those parts of 4 and 5 cost far less than written here. All milliseconds are estimates until the speed test has run on the PC, see [speed-test.md](speed-test.md).

Static audit of `Game/Source/WipeoutBuggy` on `origin/next` (~61,000 lines of C++), checked against a 60 fps frame budget (**16.7 ms** total).

**Worst case used for every calculation:** 290 surfers alive, 35 towers (some merged), 6 car weapons at max level with evolutions and merges, 5 car effects, a boss, wildlife and birds active, splashes everywhere, and the building screen open.

Note on the two frame types: opening the building screen pauses the world (`RoundGame.cpp:999`), so `ARoundGame::Fight()` does not run while building (`RoundGame.cpp:294`). Findings below note whether they hit **combat frames**, **building-screen frames**, or **both**. Pure-CPU loops whose cost wasn't obvious were timed standalone with `clang++ -O2`; Unreal Engine physics/actor/component calls are estimated from typical UE5 per-call costs and clearly marked as estimates.

## Summary (most expensive first)

| # | Area | When | Worst-case work | Rough cost |
|---|------|------|-----------------|------------|
| 1 | Wildlife complex line traces | Combat | Up to **655** complex traces in a Beaver placement spike; **48/frame** continuous on Redwater | **6–25+ ms** spike; **1.5–4 ms/frame** steady |
| 2 | Build screen free-placement traces & overlaps | Building | Up to **97** line traces (**96 complex**) + **36** box overlaps per pointer-move frame (31 even when idle) | **4–12 ms/frame** |
| 3 | Build screen `Project()` calls per frame | Building | **3,700–9,500** `ProjectWorldLocationToScreen` calls/frame, each rebuilding `GetProjectionData()` | **2–8 ms/frame** |
| 4 | `StripFx::Splash` trace + `TActorIterator<ASea>` before culling | Combat | **40–80** line traces + **40–80** full-world actor scans on a mass kill or Snow Globe pop | **2–8 ms** spike; **0.5–2 ms/frame** steady |
| 5 | Sound system: 2× `TActorIterator`, double-play bug, 917-entry scan | Combat | **30–60** full-world actor scans + **2×** voice spawns on 163 zero-gap sounds + **27,510** sound-table prunes/frame | **1.5–4 ms/frame** |
| 6 | Unbatched `UStaticMeshComponent` updates & component crawls | Combat / Both | **180–300** per-frame `SetWorldTransform`s (Glare shorts) + **300–1,200** `Settle()` crawls/frame (merged towers) | **1–3 ms/frame** |
| 7 | `Fight()` substep spiral of death | Combat | One >34 ms frame runs `Fight()` **2–4×** on the next frame | **2×–4× multiplier** on all combat CPU |
| 8 | `ACrowd::Ground` uncached complex traces on misses | Combat | **3–12** complex traces/surfer/frame over unhit cliff/water/edge cells (never cached) | **0.5–3+ ms** spike |
| 9 | Uncached per-frame `TActorIterator`s across round & ambient | Combat / Both | **7–11** full-world actor walks every frame even with zero combat events (up to 15 under substepping) | **0.3–1.2 ms/frame** |
| 10 | `UPuffField` & `ABirds` per-instance `SetCustomData` + high-water uploads | Combat | Up to **2,100** individual `SetCustomData(i, ...)` calls + dead-instance transforms across 5 puff fields | **0.3–1.0 ms/frame** |
| 11 | Broken crowd spatial grid + unconditional `Gather()` + double `FillCells()` | Combat | All 35 towers fall back to full 290-surfer scan every step; `FillCells()` runs twice per step | **0.1–0.4 ms/frame** (up to ~1 ms at 4× substeps) |
| 12 | Unbounded maps over a 20-minute round | Combat (long runs) | 6 `TMap`s accumulate dead surfer IDs / world heights / stale world keys until round end | **Few MB RAM** + slower lookups in late endless |

---

## 1. Wildlife Runs Uncached Complex Line Traces (Up to 655 in One Frame, 48/Frame Continuous)

- **Where:** `Game/Source/WipeoutBuggy/Wildlife.cpp:144-162` (`Ground`, `Floor`, `Wall`), `181-200` (`FindWater`), `215-260` (`FindPlace`), `528-532` (`RunOff`), `636-640` (`Tumble`), `716-727` (`Tick`). Counts from `data/wildlife.csv` (Dam: 6 Beavers + 9 Herons; Redwater: 16 Tumbleweeds + 9 Vultures).
- **How often in the worst case:**
  - Every `Ground()` and `Wall()` call passes `bTraceComplex = true` against `ECC_WorldStatic` with no caching.
  - **Placement spike (Dam):** `Tick()` allows `TriesPerFrame = 5` (`Wildlife.cpp:718`). Each Beaver try that passes `Free()` and `Ground()` (`Wildlife.cpp:237`) enters `FindWater()` (`Wildlife.cpp:181-200`), which tests up to 10 directions × (1 outer probe at 11 m + up to 11 step traces from 1 m to 11 m + 1 `Wall()` trace) = up to **130 complex traces**, plus 1 for placement = **up to 131 complex traces per try**. Across 5 tries in one frame: **up to 655 complex traces** (even a realistic failed shoreline search hits 40–60 traces/try = **200–300 complex traces in a single frame**). Vultures add 1 + 5 = 6 complex traces per try (`Wildlife.cpp:243-252`).
  - **Continuous per-frame work (Redwater):** `data/wildlife.csv` spawns **16 Tumbleweeds**. Every rolling or bumping Tumbleweed calls `Floor(Pos)` + `Floor(Ahead)` + `Wall(Pos, Ahead)` (`Wildlife.cpp:639-640`) = **3 complex traces × 16 = 48 complex traces every frame**.
  - **Continuous per-frame work (Dam):** up to **6 running Beavers** call `Floor(Ahead)` + `Wall()` + `Floor(Pos)` (`Wildlife.cpp:529-532`) = **18 complex traces every frame**, plus `Free(Ahead)` scanning all 43 tower sites and ~335 road points every frame (`Wildlife.cpp:176-177`).
- **Rough cost (UE5 estimate):** At ~30–80 µs per complex triangle-mesh trace on detailed map geometry:
  - Beaver placement spike: **~6–25+ ms** in one frame (exceeds the entire 16.7 ms budget alone).
  - Redwater continuous: **~1.5–4 ms every frame**.
- **Smallest fix:**
  1. Read ground heights from `FWalkGrid::HeightAt()` (already in RAM, O(1) array lookup) or a shared 1 m height cache instead of complex traces, and switch `Wall()` to `bTraceComplex = false`.
  2. Cap `FindPlace` by a trace budget (e.g., max 1 Beaver `FindWater` try per frame, or test 2 directions per frame instead of all 10 × 11 in one call).

---

## 2. Building Screen Free Placement: Up to 97 Line Traces (96 Complex) + 36 Box Overlaps Every Frame

- **Where:** `BuildRules.h:40` (`bAnywhere = true` by default), `RoundScreens.cpp:122-152` (`Tick`), `RoundScreens.cpp:1032-1041` (`PointedAt`), `BuildRules.cpp:25-37, 90-96` (`Check`, `Look`), `TowerAct.cpp:183-273` (`Floor`, `Level`, `Runway`, `Fits`, `Stand`).
- **How often in the worst case (building screen open):**
  - Every frame while the cursor is over the map (`OnGround()`), even when the cursor is completely still:
    - `PointedAt(At)` runs 1 world line trace (`RoundScreens.cpp:1039`).
    - `FBuildRules::Check(*Round, At, For)` runs unconditionally (`RoundScreens.cpp:129`). Inside `Look()`, when placing Kicker (`RampTower`), `TowerFit::Fits()` (`TowerAct.cpp:239-249`) bypasses its `Known` cache because `S.bAdded == true` (always true for free placement) and calls `Level()` up to **2 times × 15 complex traces** (`TowerAct.cpp:186, 196-205`) = **up to 30 complex traces every idle frame**.
    - Note: in `data/merged_towers.csv`, all 12 rows currently have `Ready=False`, so `Check()`'s snap loop (`BuildRules.cpp:27-35`) skips `Look()`. As soon as merges are marked `Ready=True`, hovering near eligible towers will call `Look()` multiple times per frame and multiply those 30 traces.
  - Whenever the pointer moves by >1 cm (`bMoved`, `RoundScreens.cpp:132-135`):
    - `Round->Map().Measure(AimSite)` scans all 4 roads (1,340 points on Dam).
    - `TowerFit::Stand(*Round, AimSite, Type)` (`TowerAct.cpp:251-273`) for `RampTower` or `LifeguardPost` tests 2 orientations × (`Level`: 15 complex traces + `Runway` front: up to 9 complex traces + 9 `OverlapAnyTestByChannel` + `Runway` back: up to 9 complex traces + 9 `OverlapAnyTestByChannel`) = **up to 66 complex line traces + 36 box overlaps** in the same frame.
  - **Total on one cursor-move frame with Kicker selected:** `1 + 30 + 66 = 97` line traces (**96 complex**) + **36 physics box overlaps**.
- **Rough cost (UE5 estimate):** **~4–12 ms/frame** while dragging Kicker or Lifeguard Post around the build map (96 complex traces @ 30–80 µs + 36 box overlaps @ 20–50 µs).
- **Smallest fix:**
  1. Cache the last `(At, For)` in `SRoundScreens::Tick`; skip `FBuildRules::Check()` if `At` moved < 25 cm and `For` didn't change.
  2. In `TowerFit::Floor`, read `Round.Crowd()->Grid.HeightAt` (or set `bTraceComplex = false`), and return the winning orientation/low-Z from `Fits()` so `Stand()` does not immediately re-trace the same 30 points.

---

## 3. Building Screen `OnPaint`: 3,700–9,500 `ProjectWorldLocationToScreen` Calls Every Frame

- **Where:** `RoundScreens.cpp:165` (`Invalidate(EInvalidateWidgetReason::Paint)` every tick), `RoundScreens.cpp:183-188` (`Project`), `RoundScreens.cpp:806-845` (`BuildMap`), `RoundScreens.cpp:908-923` (`Trails`), `RoundScreens.cpp:948-996` (`Reach`), `CrowdWalk.cpp:62-97` (`Trails()` builds 100 trails of up to 500 points each).
- **How often in the worst case (building screen open):**
  - `SRoundScreens::Tick` invalidates Paint unconditionally every frame (`RoundScreens.cpp:165`).
  - `SRoundScreens::Project()` calls `Owner->ProjectWorldLocationToScreen(World, P, false)` (`RoundScreens.cpp:186`). In UE5, every call to `ProjectWorldLocationToScreen` calls `ULocalPlayer::GetProjectionData()`, which fetches the viewport, computes aspect/FOV/stereo rects, and rebuilds the entire `ViewProjectionMatrix` from scratch for a single point.
  - One `BuildMap()` paint calls `Project()` for:
    - `Trails()` (`RoundScreens.cpp:912-921`, `bTrailsShown = true` by default): 34 of 100 trails (`TrailsDrawn = 3`) × every 2nd point of up to 500 points = **up to 3,000–8,500 calls** when off-road walking (`FreeShare > 0`) is enabled, plus up to 68 `MakeLines` draw calls.
    - Open roads (~190 calls), `Reach()` 72-point circle + highlighted road points (~200–500 calls), 43 tower pads × 6 corners (~258 calls), 35 tower tags (35 calls), surfer cluster badges (~20–40 calls) = **~700–1,000 calls** even with `FreeShare == 0`.
  - **Total:** **~3,700–9,500 full `GetProjectionData()` rebuilds every frame**, when the camera matrix is identical for every point in that frame.
  - Secondary waste in the same `Reach()` call: `RoundScreens.cpp:950` calls `FMax::Promise(*Round, Where, Kind)` for **every** tower type (not only `MaxVolume`), which calls `FGameData::Get().TowerStats(Kind, 0, 0)` (`MaxAct.cpp:612`) and scans all **460 rows of `tower_stats.csv`** every frame (twice = 920 rows for Max Volume via `Worth()`). Our `clang++ -O2` test showed the raw hash/scan loop is ~7 µs (~50–100 µs with UE `FName`/`FString` overhead), so `Project()` is the real multi-millisecond problem here.
- **Rough cost:**
  - **~2–8 ms/frame** (UE5 estimate: ~0.5–1 µs per `GetProjectionData()` × 3,700–9,500 calls).
  - **Proven fix cost (`clang++ -O2`):** projecting 6,800 points against one cached 4×4 `ViewProjectionMatrix` took **6.37 µs (0.006 ms)**.
- **Smallest fix:** Call `LocalPlayer->GetProjectionData(...)` **once** at the start of `SRoundScreens::OnPaint` (caching `ViewRect` and `ViewProjectionMatrix`), and have `Project()` call `FSceneView::ProjectWorldToScreen(...)` directly. Also guard `RoundScreens.cpp:950` with `if (Kind == "MaxVolume")`.

---

## 4. `StripFx::Splash` Runs a World Line Trace + `TActorIterator<ASea>` Before Culling

- **Where:** `FxField.cpp:54-56` (`AFxField::Splash`), `StripFx.cpp:27-68` (`Standing`, `Splash`), `Sea.cpp:69-73` (`ASea::Get`), `FxStrips.cpp:147-168` (`AFxStrips::Play`), `RoundGame.cpp:555` (`SurferBeaten`), `MergedCrowds.cpp:175-184` (`FSnowGlobeAct::Show`).
- **How often in the worst case (combat):**
  - `StripFx::Splash()` calls `Standing(Where, At, Foot)` (`StripFx.cpp:52`) **before** `AFxStrips::Play()` checks whether `Covered > MostCover` (1.5), distance `> 140 m`, or `Live.Num() >= Most` (160) (`FxStrips.cpp:151`).
  - `Standing()` executes **1 world line trace** (`StripFx.cpp:32`) AND calls `ASea::Get(W)` (`StripFx.cpp:34`), which runs `for (TActorIterator<ASea> It(World); It; ++It)` over **every actor in the level** (`Sea.cpp:71`).
  - Every `Splash()` then queues up to **9 strips** (1 `Water_Splash` + 1 `Water_Ring` + up to 6 `Water_Drops` + 1 `Foam_Patch`), and once the 160-strip cap is full, each `Play()` linearly scans all 160 strips to evict the oldest (`FxStrips.cpp:161-166`).
  - **Mass-trigger frames:**
    - `ARoundGame::SurferBeaten` (`RoundGame.cpp:555`) calls `Effects->Splash()` on **every single surfer death**. One Tsunami, Whale, Battery, Chain Reaction, or Merged Tower killing 40–80 surfers in a frame triggers **40–80 line traces + 40–80 full-world `TActorIterator<ASea>` scans** in one frame, even when the screen is already past `MostCover` and every resulting strip is immediately discarded.
    - `FSnowGlobeAct::Show` (`MergedCrowds.cpp:175-184`) pops up to **60 globes in the same frame** when `Age > HoldFor()`, triggering **60 line traces + 60 `TActorIterator<ASea>` scans** from a single merged tower.
    - Steady combat adds rolling waves (`RoundGame.cpp:889`), tank hits (`RoundGame.cpp:572`), cannon/freezer hits (`TowerActor.cpp:481, 584`), tsunami spray (`ArsenalWeapons.cpp:833`), whirlpools, and endless reactions (~15–30/frame).
- **Rough cost (UE5 estimate):** **~2–8 ms spike** on mass kills or Snow Globe pop (50–80 traces @ 20–50 µs + 50–80 full-world `TActorIterator`s @ 20–60 µs); **~0.5–2 ms/frame** in sustained heavy combat.
- **Smallest fix:**
  1. Cache `ASea*` in `ASea::Get(World)` with a `static TWeakObjectPtr<ASea>` checked against `World` (the exact 3-line pattern `AFxStrips::Get` already uses in `FxStrips.cpp:54-59`).
  2. Expose `AFxStrips::CanPlay(Where, At)` (`Covered <= MostCover && DistSquared <= TooFar^2`) and check it at the top of `StripFx::Splash` **before** calling `Standing()`.

---

## 5. Sound System: 2× `TActorIterator` Per Loud Sound, Double-Play Bug, and 917-Entry Scan Per `Start()`

- **Where:** `RoundGame.cpp:978-987` (`Noise`), `SoundBoard.cpp:158-177` (`Play`), `SoundBoard.cpp:179-245` (`Start`). Row counts from `art/sound/sounds.csv` (**957 rows total**, **917 non-race rows**, **163 non-loop direct sounds with `MinGapMs == 0`**).
- **How often in the worst case (combat):**
  - **Two full-world `TActorIterator`s per loud sound (`RoundGame.cpp:985-986`):** 23 frequent combat sounds (`CannonShot`, `Lightning`, `FanGust`, `PersonalWave`, `DuckBoom`, `ChainBoom`, `PinballBounce`, `MortarLand`, `WhaleFlop`, etc.) trigger both `for (TActorIterator<ABirds> ...)` and `for (TActorIterator<AWildlife> ...)` — even when `SoundBoard::Start` rejected the sound on cooldown or distance. With 35 towers + 6 max-level weapons + chain explosions firing, 15–30 loud `Noise()` calls in a busy frame = **30–60 full-world `TActorIterator` walks in one frame**.
  - **Double `Start()` bug (`SoundBoard.cpp:162-170`):** When `Event` is not in `Cues()` (true for direct weapon, merge, effect, and merged-tower sound names), line 166 calls `Start(FName(*Name), ...)` and then line 170 (`if (!Cues().Contains(Event))`) calls `Start(Event, ...)` **a second time**. For the **163 non-loop direct sounds with `MinGapMs == 0`**, the `Now - S->Started < S->Gap` check (`SoundBoard.cpp:188`) is `false` on the second call too — so every single play **spawns two overlapping `UAudioComponent`s**, consuming 2× the 24-voice cap and 2× the CPU/audio-thread cost.
  - **917-entry map prune on every `Start()` (`SoundBoard.cpp:212`, and again at `240` for grouped sounds):** Every sound that passes its gap/distance check iterates all **917 entries** in `All` calling `O.Value.Now.RemoveAll(...)` (`IsValid()` + virtual `IsPlaying()` on active voices) just to count active voices (capped at 24). At 30 `Start()` calls in a peak frame (including doubled zero-gap calls), that's **27,510 map entries visited**.
- **Rough cost:**
  - Pure 917-entry array loop × 30 calls (`clang++ -O2`): **54.7 µs (0.055 ms)**; with `TWeakObjectPtr` + `UAudioComponent::IsPlaying` overhead: **~0.2–0.5 ms/frame**.
  - Combined with 30–60 `TActorIterator` walks + duplicate `SpawnSoundAtLocation` calls (UE5 estimate): **~1.5–4 ms/frame** in peak combat.
- **Smallest fix:**
  1. Cache `TWeakObjectPtr<ABirds>` and `TWeakObjectPtr<AWildlife>` on `ARoundGame` once in `BeginPlay`.
  2. Delete `SoundBoard.cpp:170` (lines 162–167 already handle `!List`).
  3. Keep a single `TArray<TWeakObjectPtr<UAudioComponent>> ActiveVoices` (max ~24 elements) on `USoundBoard` instead of scanning all 917 entries in `All`.

---

## 6. Per-Frame Individual `UStaticMeshComponent` Transform Dirtying & Component Crawls

- **Where:**
  - `GlareAct.cpp:343-361` (`FGlareAct::DrawShorts`)
  - `MergedTowers.cpp:235-255, 395` (`FMergedAct::Settle`, called from `Think`)
  - `EndlessReactions.cpp:777-782` (`AEndless::DrawCrown`)
- **How often in the worst case:**
  - **Glare shorts (`GlareAct.cpp:343-361`):** Each Lighthouse spawns up to **60 separate `UStaticMeshComponent`s** (`Shorts`) and calls `SetVisibility(true)` + `SetWorldTransform(...)` every animate frame with a changing `Flick = 1 + 0.18 * sin(...)` scale — so UE's transform equality early-out never triggers. With 3–5 Lighthouses burning up to 60 surfers each: **180–300 individual `UStaticMeshComponent::SetWorldTransform` calls every frame**, dirtying component bounds and render proxies on both game and render threads (while the rest of the game batches meshes via `FInstancePool`).
  - **Merged towers `Settle()` (`MergedTowers.cpp:235-255, 395`):** Called **every `Think()` step** (up to 4×/frame under substepping) on every merged tower. For both child towers it builds `TInlineComponentArray<UStaticMeshComponent*> Meshes(Tower)`, loops every mesh (~10–25 per tower), allocates a heap `FString` via `M->GetStaticMesh()->GetName()`, searches for `"_Col_"`, and calls `SetBlock(0.f)` + `SetSolid(...)` — even though nothing changed since `Join()`. With 10 merged towers: **~300 component/string checks per step (up to 1,200/frame under substepping)**.
  - **Endless crowns (`EndlessReactions.cpp:777-782`):** Runs `T.ForEachComponent<UStaticMeshComponent>` on every tier-6/dual-path tower **every frame** just to compute its top Z bound (up to 35 towers/frame).
- **Rough cost (UE5 estimate):** **~1–3 ms/frame** (dominated by 180–300 dirty `UStaticMeshComponent` transforms + render-thread proxy updates, plus `Settle()` heap strings and `ForEachComponent`).
- **Smallest fix:**
  1. Move Glare's shorts flames into one `FInstancePool` (one instanced component instead of 60 per Lighthouse).
  2. Guard `FMergedAct::Settle()` with a `bool bSettled` flag (reset only in `Join()` and on repair/tier change) instead of running it every `Think()`.
  3. Cache `CrownTopZ` on `ATowerActor` inside `ShowTiers()` instead of calling `ForEachComponent` every frame.

---

## 7. `ARoundGame::Tick` Substep "Spiral of Death" Multiplier

- **Where:** `RoundGame.cpp:294-299` (`Tick`).
- **How often in the worst case (combat):**
  - `const int32 Steps = FMath::Clamp(FMath::CeilToInt(Dt / 0.034f), 1, 4);`
  - `for (int32 i = 0; i < Steps && !bLooting; ++i) Fight(Dt / Steps);`
  - Because the threshold is `34 ms` (29.4 fps), a single hitch (e.g., Beaver `FindWater`, mass-kill splashes, or GC) causes the next frame to execute the **entire `Fight()` loop twice** — doubling `Crowd::Advance` (290 surfers + 2× `FillCells`), all 35 `Tower::Think`, `Arsenal::Advance` (all 6 weapons + merges), `FMax::Advance`, `AFinds::Advance`, `AEndless::Advance`, and `AFxField::Advance`. If 2× `Fight()` exceeds 68 ms, the following frame runs **3× or 4× `Fight()`**, locking the game at 10–15 fps until the crowd thins out.
- **Rough cost:** **2×–4× multiplier** on every combat finding in this document once a single frame crosses 34 ms.
- **Smallest fix:** Cap `Steps` at `2` (or clamp `Dt` to `0.05f`), and only substep movement (`Surfers->Advance`, `MoveWaters`, `MoveTornadoes`) while running tower targeting, `FMax`, `Finds`, `Endless`, and audio once per rendered frame.

---

## 8. `ACrowd::Ground` Leaves Misses Uncached, Triggering Repeated Complex Traces

- **Where:** `Crowd.cpp:249-268` (`Ground`), called from `Crowd.cpp:348, 376, 396, 418, 466` (`MoveFlying` / `Move`), `Crowd.cpp:544-554` (flyers).
- **How often in the worst case (combat):**
  - `ACrowd::MeasureRoads()` pre-caches road cells at setup (`Crowd.cpp:112-146`), so surfers strictly on roads hit `Heights`.
  - However, `Ground()` runs **3 complex line traces (`bTraceComplex = true`)** per 1 m cell and only caches the result if **all 3 hit** (`Crowd.cpp:266`: `if (bAll) Heights.Add(...)`).
  - Any cell where even 1 of the 3 offset probes misses `ECC_WorldStatic` (open sea, cliffs, bridge gaps, map edge) is **never cached**. `KiteSurfer`s fly straight from the beach to the tank (`Crowd.cpp:544-554`) and call `Step()` -> `Ground()` every frame; any flyer or knocked-off-road surfer crossing unhit cells triggers **3–12 complex traces per surfer every frame** (up to 48/surfer/frame under 4× substepping). When `FreeShare > 0` sends surfers off-road across fresh terrain, every new 1 m² cell also pays 3 complex traces — even though `FWalkGrid::HeightAt()` already holds the map's 1 m ground heights in RAM.
- **Rough cost (UE5 estimate):** **~0.5–3+ ms spike** when flyers cross unhit sea/cliff cells or a wave fans out over fresh off-road cells (10–40 uncached complex traces in one frame).
- **Smallest fix:** Always write a result into `Heights` (falling back to `FromZ` or water level on miss so misses are cached too), and check `Grid.HeightAt(At)` first whenever `Grid.IsLoaded() && Grid.IsInside(At)`.

---

## 9. Uncached Per-Frame `TActorIterator` Walks Across Round & Ambient Actors

- **Where:**
  - `Finds.cpp:48-52` (`AFinds::Of`, called from `RoundGame.cpp:344` every `Fight()` step AND `RoundGame.cpp:495` every `Draw()` = **2–5×/frame**)
  - `MapActors.cpp:20-28` (`MapOf`, called every frame from `Wildlife.cpp:702`, and **twice per frame** in Endless mode from `RoundScreens.cpp:251, 260` via `RoundGame.cpp:39`)
  - `Wildlife.cpp:704` (`TActorIterator<APawn>`, every frame)
  - `Birds.cpp:221, 249` (`TActorIterator<APawn>`, every frame + once per bird deciding to land)
  - `Leaves.cpp:73` (`TActorIterator<APawn>`, every frame)
  - `FindsGnorman.cpp:160` (`TActorIterator<ATowerActor>`, every frame while Gnorman is drawn)
  - `DamFinale.cpp:60-64` (`ADamFinale::Get`, called in `ARoundGame::CanBuild`, `RoundGame.cpp:1043`)
- **How often in the worst case:** **7–11 full-world actor walks every single frame** even with zero splashes and zero loud sounds (up to **15/frame** when `Fight()` substeps 4×).
- **Rough cost (UE5 estimate):** **~0.3–1.2 ms every frame**, scaling linearly with total actors in the level (static meshes, towers, props, lights, markers).
- **Smallest fix:** Store a `TWeakObjectPtr<AFinds>` on `ARoundGame` (just as `AEndless::Of` already avoids `TActorIterator` via a tiny registry), cache `ADriveMap*` and `ADamFinale*` with a `static TWeakObjectPtr` checked against `World`, pass `Round->AllTowers()` into `FindsGnorman`, and read the player pawn directly (`GetFirstPlayerController()->GetPawn()`) in `Wildlife`/`Birds`/`Leaves` when not in a race.

---

## 10. `UPuffField` & `ABirds`: Per-Instance `SetCustomData` Loops + Full High-Water-Mark Uploads

- **Where:** `PuffField.cpp:42-61` (`TickComponent`), `BuggyTuning.h:137` (`MaxPuffs = 420`), `Birds.cpp:305-309` (`Tick`). Contrast with `InstancePool.cpp:52-53`.
- **How often in the worst case (combat):**
  - Up to **5 `UPuffField` components** tick every frame (`AFxField::Puffs`, `ASea::Drops`, `ASea::Mist`, `ALeaves::Green`, `ALeaves::Petals`, plus any `AGeyser::Smoke`), each capped at `MaxPuffs = 420`.
  - Unlike `FInstancePool::End()` (`InstancePool.cpp:52`), which uploads all custom data in one batched call `SetCustomData(0, Used - 1, Data, false)` and only touches `Max(Used, Shown)` instances, `UPuffField::TickComponent`:
    1. Allocates a fresh `TArray<FTransform> Where` on the heap every frame (`PuffField.cpp:46`).
    2. Calls `SetCustomData(i, ...)` **individually** for each active puff — up to `420 × 5 = 2,100` individual calls/frame (`PuffField.cpp:58`).
    3. Iterates up to `GetInstanceCount()` (high-water mark, never shrinks) and pushes hidden transforms for all dead slots every frame (`PuffField.cpp:49-52, 60`).
  - `ABirds::Tick` (`Birds.cpp:306`) similarly calls `SetCustomData(i, ...)` individually per bird every frame.
- **Rough cost (UE5 estimate):** **~0.3–1.0 ms/frame** across 5 active puff fields + birds (per-instance dirty tracking in UE5's `FPrimitiveInstanceDataManager` + heap churn + redundant GPU transform uploads for dead slots).
- **Smallest fix:** Copy `FInstancePool::End()`'s pattern into `UPuffField`: keep member `TArray<FTransform>` and `TArray<float>` buffers, upload custom data once with `SetCustomData(0, Puffs.Num() - 1, CustomData, false)`, and only update `FMath::Max(Puffs.Num(), LastShown)` transforms.

---

## 11. Crowd Spatial Grid Falls Back to O(N) for Every Tower + Unconditional `Gather()` + Double `FillCells()`

- **Where:** `Crowd.h:265-278` (`Near`), `Crowd.h:318` (`CellOf` = 300 cm), `Crowd.cpp:274-279, 311, 340` (`FillCells`), `TowerActor.cpp:365-368` (`Think`). Tower ranges from `data/tower_stats.csv`.
- **How often in the worst case (combat):**
  - `ACrowd::Near()` skips the 3 m hash grid and scans all `Surfers` whenever `(X1 - X0 + 1) * (Y1 - Y0 + 1) > Surfers.Num()` (`Crowd.h:268`). At 290 surfers, any query with radius **> 25.5 m** (`18 × 18 = 324 > 290`) falls back to scanning all 290 surfers linearly.
  - **Every single tower in `data/tower_stats.csv` has range >= 30 m** (30 m Decoy up to 72.8 m WaterCannon and 70 m Lighthouse; merged towers 45–55 m). So the spatial grid is **never used by any of the 35 towers**.
  - `ATowerActor::Think()` (`TowerActor.cpp:367`) calls `Gather(Me, Range())` (heap-allocating `TArray<FSurfer*>`) for **all 35 towers every step**, even when `Cooldown > 0`, for `MaxVolume` (ignores `InRange`), and for `FMergedAct` (ignores `InRange` and runs its own `Targets()`).
  - `ACrowd::FillCells()` runs **twice per `Advance()`** (`Crowd.cpp:311` at start and `Crowd.cpp:340` at end — up to 8×/frame under 4× substepping), and `Move()` does 9 `Cells.Find` + 4 `Heights.Find` hash lookups for each of 290 surfers.
- **Rough cost:**
  - **Proven (`clang++ -O2`):** 35 × `Gather()` linear scan of 290 × 512-byte `FSurfer`s + vector alloc took **9.32 µs**; 2× `FillCells` + 290 × 9 cell hashes + 290 × 4 height hashes took **14.14 µs**.
  - With UE5 `TArray` allocator overhead, additional weapon/merged-tower `Gather()` calls (~80–120/step), and 1–4 substeps: **~0.1–0.4 ms/frame** normally (up to **~1 ms/frame** at 4× substeps). Far smaller than findings 1–6, but a cheap, clean fix.
- **Smallest fix:**
  1. Drop the first `FillCells()` at `Crowd.cpp:311` (only keep the end-of-step rebuild at `Crowd.cpp:340`, plus add newly spawned surfers to `Cells` in `Spawn()`).
  2. Increase `CellOf` cell size from `300.f` (3 m) to `1000.f` (10 m) — a 40 m tower then checks `9 × 9 = 81` cells instead of falling back to 290 surfers.
  3. Skip `Gather()` in `ATowerActor::Think()` for `MaxVolume`, `FMergedAct`, and towers on cooldown that aren't aiming continuously.

---

## 12. Lists That Only Grow Over a 20-Minute Round

- **Where:**
  1. `ACrowd::Heights` (`Crowd.h:392`, `Crowd.cpp:266`) — `TMap<FIntPoint, float>`, never cleared in `ACrowd::Clear()`. Bounded by map area (e.g., 400 × 400 m = up to ~160,000 entries ≈ 5 MB).
  2. `AArsenal::Floors` (`Arsenal.cpp:328`) — `TMap<FIntVector, float>` (1 m × 1 m × 4 m Z-slices), never cleared in `Start()` or `Clear()`; grows across map area, vertical slices, and restarts.
  3. `FChainRings::Members` (`ChainRings.cpp:39, 137`) — `TMap<int32, FMember>` keyed by `Surfer.Id`. When a chain dissolves, `M->Chain = 0` is written instead of removing the entry; dead IDs accumulate until round end.
  4. `FTricks::Rests` (`WeaponTrick.h:36, 82`) — `static inline TMap<int32, double>` keyed by `Surfer.Id`; every surfer grabbed by an evolved weapon stays in the map until round end.
  5. `WeaponSunscreen::Rested` (`WeaponSunscreen.cpp:19, 60, 80`) — only cleared when `Patches.IsEmpty() && Rested.Num() > 200`; while the player keeps driving, `Patches` stays non-empty, so dead surfer IDs accumulate for the full round.
  6. `TowerFit::Fits` static `Known` (`TowerAct.cpp:245`) — `static TMap<TPair<TWeakObjectPtr<const UWorld>, FIntPoint>, bool>`, never purges stale `UWorld` entries across level transitions.
- **Rough cost:** Not a minute-1 frame-rate killer (~0.5–6 MB total over 20 minutes), but hash tables bloat and slow down over long endless runs.
- **Smallest fix:** Prune expired/dead entries whenever `Num() > 500` (the exact pattern `WeaponSlipAndSlide.cpp:234` and `WeaponAlienAbduction.cpp:283` already use), reset `Floors` on level change, and drop stale world keys in `TowerFit::Fits`.

---

## Checked and Ruled Out (Timed with `clang++ -O2`)

These looked suspicious on paper (nested loops, linear ID scans, per-hit CSV lookups) but proved too cheap to prioritize ahead of the physics, actor-iterator, and component issues above:

| Code path | Worst-case work | Standalone `clang++ -O2` time | Why ruled out |
|-----------|-----------------|-------------------------------|---------------|
| `WeaponSlipAndSlide::LookAtRun` (`WeaponSlipAndSlide.cpp:201-212`) | 290 surfers × 46 tiles `Dist2D`, every 0.1 s | **23.6 µs (0.024 ms)** | Only runs 10 Hz; trivial CPU cost |
| `SRoundScreens::Reach` trail hit-count (`RoundScreens.cpp:960-964`) | 100 trails × 400 pts `Distance` + 1,340 road pts | **25.1 µs (0.025 ms)** | Tiny compared to `Project()` (#3) |
| `ASea::Show()` ripple texture pack (`Sea.cpp:320-335`) | 192 × 192 `FFloat16Color` pack + malloc/free | **97.8 µs (0.098 ms)** | PDE `Step()` is already on a worker thread; ~0.1 ms is fine |
| `FGameData::Rule()` (`GameData.cpp:150`) | Hash lookup + `Atof` × 300 calls/frame | **7.3 µs (0.007 ms)** | Even with UE `FName` overhead, <0.05 ms/frame |
| `WeaponNuclearDucks::Party` (`WeaponNuclearDucks.cpp:160-169`) | 290 surfers × 40 foam patches, every 0.2 s | **6.4 µs (0.006 ms)** | Only runs 5 Hz; tiny |
| `FSnowGlobeAct::Show` + `FFxShot::Follow` (`MergedCrowds.cpp:175`, `TowerActor.cpp:454, 577`) | 90 linear `FindByPredicate(Id)` over 290 × 512 B `FSurfer`s | **3.9 µs (0.004 ms)** | Fits in L2 cache (~150 KB); negligible |
| `FMergeNumbers::Get` (`WeaponMerge.cpp:41-47`) | 103-row linear scan × 50 calls/frame | **1.95 µs (0.002 ms)** | Negligible |
| `ACrowd::MeasureRoads` / `ALootField::DropAround` | Many complex traces | Startup only | Only run once in `BeginPlay`/`Setup`, never per frame |
| `ATowerActor::Animate` `SetRelativeScale3D` (`TowerActor.cpp:587`) | All 35 towers every frame | Early-outs in UE | Once `Squash >= 1`, `(1,1,1)` equals current scale and exits early |
