# Processor-Time Profiling: Other Seven Maps, Seven Races, Final Bosses, and Late Endless (Waves 30–60)

Recorded on Linux in the C++ game harness (`harness/build/play`) using `perf record` / `perf report` (on `next` `b0ebfdd3`) and `perf stat -e task-clock:u` (baselines on `next` `73228711` and on `next` `5dddf5b7` with PR #430/#434 model data).

The profiles are from the machine that recorded them. Only the two speed-ups were measured again.

---

## 1. Clean `-O3` Baseline Timings

### New base `5dddf5b7` (includes PR #430/#434 real model data for bosses and specials)

| Scenario | CPU (`task-clock:u`, ms) | Wall (s) | Notes |
|---|---:|---:|---|
| `endless-30-38` (`Coast`, W30–38, seed 1) | 148,380.8 | 148.47 | 30 towers, late endless |
| `map-Airport` (Hard, W28–30, seed 1) | 89,013.1 | 89.11 | 6 conveyor belts |
| `map-Moon` (Hard, W28–30, seed 1) | 86,870.5 | 86.94 | Includes Planet Gouda |
| `map-Corn` (Hard, W28–30, seed 1) | 75,921.6 | 75.99 | Corn field + lanes |
| `map-Ski` (Hard, W28–30, seed 1) | 75,915.4 | 75.99 | Slopes + ski lift |
| `boss-dam-finale` (`Dam`, Hard, W30, seed 1) | 44,584.9 | 44.67 | Finale water drops + WalkGrid rebuilds |
| `race-ShortCut` (7 rivals, `good`, 2 rounds) | 17,752.8 | 17.80 | Corn + multi-lap `SameSpot` |
| `race-FinalBoardingCall` (7 rivals, `good`, 2 rounds) | 16,800.4 | 16.84 | Airport race belts |
| `race-BlackRun` (7 rivals, `good`, 2 rounds) | 12,960.6 | 13.01 | `ASea::FeelGround` startup |

### The two speed-ups that came out of this

Measured again on 26 December on `next` `005243e`, each function timed by itself.

**The walking grid is in.** `FWalkGrid::FLayer::Spread` keeps its buckets, looks the price of a slope up in a table and asks about each straight neighbor only once. Every distance on all eight maps is the same as before, 170 fields compared.

| Map | Fields | Before | After |
|---|---:|---:|---:|
| Coast | 17 | 73.5 ms | 31.6 ms |
| Redwater | 17 | 138.9 ms | 47.4 ms |
| Dam, waves 28 to 30 | 39 | 417.1 ms | 176.1 ms |
| Ship | 17 | 72.9 ms | 33.0 ms |
| Corn | 17 | 142.2 ms | 51.0 ms |
| Airport | 17 | 142.5 ms | 57.9 ms |
| Ski | 17 | 115.2 ms | 57.1 ms |
| Moon | 17 | 142.7 ms | 58.3 ms |

In the game this runs on a background thread, once at the start and again whenever the Dam's water changes, so it doesn't change FPS. The harness runs it in line, so its rounds get shorter.

**The corn change is out.** Squared distances and direct pointers in `FCornField::Show` made no difference on the corn map: 14.8 ms before and 15.0 ms after, over 2,200 pictures. The 6.17% first measured in `race-ShortCut` can't come from it, because the whole function is under 3% of that race.

An experiment with another heap in `CornLanes.h` made `map-Corn` 1.3% slower and was thrown away.

---

## 2. Ranked Game-Code Hotspots Not Exposed on `Coast` (`perf` on `b0ebfdd3`)

Ranked worst first by measured share in `Game/Source/WipeoutBuggy` (excluding harness-only `FTriMesh::Build`, `UWorld::Ray_`, `UWorld::Physics_`, and `Contacts`):

1. **`FWalkGrid::FLayer::Spread` (`Game/Source/WipeoutBuggy/WalkGrid.cpp:39`)**
   - **11.39% self** on `boss-dam-finale`, **4.34% self** on `map-Dam` (W28–30), ~0.7–1.2% on other maps.
   - Triggered repeatedly during Dam Finale water-level changes. Done, see above.

2. **`FAirportTrick::Moved` / `FRoad::Closest` / `FAirportTrick::Draw` (`Game/Source/WipeoutBuggy/AirportTrick.cpp:88, 218, 291`)**
   - **~10.15% incl** on `map-Airport`: `Moved` (6.03%, calling `FRoad::Closest` **4.04% self** + `Push` 2.58%, doing duplicate `R.Closest` for non-walking surfers) and `Draw` (3.04%, calling `R.At(A)` 3x per arrow and building `FQuat(FRotator)` in the loop).
   - **Unfixed follow-up:** Precompute exact triangle-inequality `[CellLo, CellHi]` sample ranges per 2 m belt cell in `Begin()`, pass `Here` directly in `Moved()` instead of calling `Push()`, and hoist `R.At(A)` + constant `FQuat`s in `Draw()`.

3. **`FCornLanes::Spread` / `Around` and `FCornField::Show` (`Game/Source/WipeoutBuggy/CornLanes.h:129`, `CornField.cpp:119`)**
   - `FCornLanes::Around` **4.30% self** + `std::__adjust_heap` **3.98% self** (~9.50% incl) on `map-Corn`.
   - `FCornField::Show`: **1.84% self** (2.72% incl) on `race-ShortCut` and **1.17%** on `map-Corn`.

4. **Hot-path `FName(char*)` / `FName(char16_t*)` constructions (Endless W30–60, `Moon`, `Ski`, `Ship`, `Redwater`)**
   - **6.88%** on `endless-30-60` (`FName(char*)` 3.15% self + hashtable lookups), **8.20%** on `boss-moon-gouda` (`FName(char*)` 3.39% self + `std::_Hashtable` 2.09%), **7.24%** on `map-Moon` (`3.11%` self), **6.05%** on `map-Ski` (`2.66%` self), **3.08% self** on `map-Ship`, **2.96% self** on `map-Redwater`.
   - **Top call sites identified by code inspection & call graphs:**
     - `GlareAct.cpp:250-360` (`FGlareAct::Shape` **1.61%** on `endless-30-60`, 28+ `FName` literals per frame per tower + `Burn`).
     - `WhistlerAct.cpp:160-218` (`FWhistlerAct::Think` **1.23%** on `endless-30-60`, `T.Stat("RepairRadius")` and `T.Stat("HealPerSecond")` inside the `AllTowers()` loop).
     - `Finds.cpp:342-358` (`AFinds::IsBig` builds 3 `FName`s per sound; `AFinds::Put` builds 16 `FName`s per prop per frame).
     - `WeaponAct.h:176` (`FWeaponActMaker::Find` linear scan converting `const TCHAR*` to `FName` every iteration).
     - `Profile.cpp:292` (`UnlockOf` constructing `"unlocks"`, `"Kind"`, `"Unlocks"` per call).
     - `SoundBoard.cpp:326` (`"Win"`, `"Lose"` per sound when `bOwnEnd` is true).
     - `CarEffects.cpp:193-322` (`FCarEffects::Move` + `Draw` **2.31%** on `endless-30-60`; runs `MoveHotDogs` / `MoveSigns` even when `HotDogs` / `Marks` are empty).

5. **`ARaceBelts::Draw` and `ARaceTrack::At` / `SameSpot` (`Game/Source/WipeoutBuggy/RaceBelts.cpp:159`, `RaceTrack.cpp:39, 170`)**
   - `race-FinalBoardingCall`: `ARaceTrack::At` **2.06% self** + `ARaceBelts::Draw` **0.78% self** (**4.52% incl** — 5 `T.At` calls per arrow per frame, even when `!Arrows.Mesh`).
   - `race-ShortCut`: `ARaceTrack::At` **2.56% self** (driven by `ARaceTrack::SameSpot` **2.99% incl** from `RaceDirector::BoxAhead`).
   - **Unfixed follow-up:** Exact early-out `if (FMath::Abs(S - Here) <= Lap * 0.5f) return S;` in `SameSpot`; fast path in `At()` when `U == 0.f && !Dir`; skip arrow geometry in `ARaceBelts::Draw` when `!Arrows.Mesh` and hoist arrow `FQuat`s.

6. **`ASea::FeelGround` / `IsOpenBelow` (`Game/Source/WipeoutBuggy/Sea.cpp:34, 204`)**
   - `FString::Find` inside `IsOpenBelow`: **2.65% self** on `race-BlackRun`, **2.32% self** on `race-ShortCut`, **1.66% self** on `race-PipeDream`, **1.55% self** on `race-FinalBoardingCall`, **1.26% self** on `race-SaltRush`.
   - **Unfixed follow-up:** Per-row stack-local `LastComp -> bLastOpen` cache inside `ASea::FeelGround()`'s `ParallelFor` lambda.

7. **`FShipTrick::Draw` / `MoveThings` / `Moved` (`Game/Source/WipeoutBuggy/ShipTrick.cpp:83, 160, 217`)**
   - **3.96% incl** on `map-Ship` (`Draw` 2.20%, `Step` 1.43%, `MoveThings` 1.12%, `Moved` 0.84%).

8. **Endless W30–60 reaction & tower-act costs**
   - `AEndless::Play` + `Note` (`EndlessReactions.cpp:107`): **2.73%** on `endless-30-60`.
   - `FCarEffects::Move` + `Draw` (`CarEffects.cpp:225, 295`): **2.31%**.
   - `FNorbert::Leads`: **0.88%**; `ACrowd::RebuildRoadSurfers`: **0.66%**.

9. **`FSkiTrick::Pace` / `FMapTrick::Slope` (`Game/Source/WipeoutBuggy/SkiTrick.cpp:108`, `MapTrick.cpp:45`)**
   - **2.15% incl** on `map-Ski` (`Slope` 1.56%, 4 `HeightAt` calls per non-boss surfer per tick).

10. **Races core (`FBuggySim::Step`, `ARaceDirector::MoveItems`, `RaceThink`)**
    - `FBuggySim::Step` across 8 cars: **1.10–1.71% self** (**17.6–22.9% incl** including ground traces).
    - `ARaceDirector::MoveItems`: **1.6–1.9% incl**; `RaceThink`: **1.3–3.8% incl**.

---

## 3. Per-Run Top Self-Time Samples Summary (`perf` on `b0ebfdd3`)

- **`boss-dam-finale`:** `FWalkGrid::FLayer::Spread` 11.39%, `UWorld::Ray_` 10.33%, `FTriMesh::Build` 4.54%, `FCrowdFast::StepCrowd` 3.85%, `UWorld::Physics_` 3.19%, `ACrowd::Gather` 2.96%, `UWorld::Step` 2.17%, `ACrowd::FillCells` 2.15%.
- **`boss-moon-gouda`:** `UWorld::Ray_` 13.31%, `FTriMesh::Build` 3.75%, `ACrowd::Gather` 3.50%, `FName(char*)` 3.39%, `_Hashtable<u16string>` 2.09%, `StepCrowd` 2.06%, `GetComponentTransform` 1.77%, `ATowerActor::ApplyActPoses` 1.74%.
- **`endless-30-60`:** `StepCrowd` 4.93%, `Gather` 3.97%, `Ray_` 3.64%, `FName(char*)` 3.15%, `FillCells` 2.81%, `Ground` 2.15%, `Move` 1.92%, `FRound::Watch` 1.81%.
- **`map-Airport`:** `Ray_` 6.52%, `FRoad::Closest` 4.04%, `StepCrowd` 3.86%, `Gather` 3.63%, `FTriMesh::Build` 3.08%, `FName(char*)` 2.60%, `FillCells` 2.23%, `Ground` 1.91%.
- **`map-Corn`:** `Ray_` 9.44%, `FCornLanes::Around` 4.30%, `std::__adjust_heap` 3.98%, `StepCrowd` 3.82%, `Gather` 3.18%, `FillCells` 2.35%, `FName(char*)` 2.32%, `Move` 1.81%.
- **`map-Dam`:** `Ray_` 6.28%, `StepCrowd` 5.02%, `FWalkGrid::FLayer::Spread` 4.34%, `Physics_` 3.88%, `Gather` 3.66%, `FRouteFinder::Find` 3.55%, `FillCells` 2.79%, `UWorld::Step` 2.65%.
- **`map-Moon`:** `Ray_` 8.98%, `StepCrowd` 4.06%, `Gather` 3.81%, `FName(char*)` 3.11%, `FillCells` 2.46%, `FTriMesh::Build` 1.89%, `Move` 1.75%, `_Hashtable<u16string>` 1.71%.
- **`map-Redwater`:** `Ray_` 10.33%, `StepCrowd` 5.91%, `Gather` 3.68%, `FName(char*)` 2.96%, `FTriMesh::Build` 2.82%, `FillCells` 2.65%, `Move` 1.87%, `Ground` 1.75%.
- **`map-Ship`:** `Ray_` 9.88%, `StepCrowd` 3.80%, `Gather` 3.26%, `FName(char*)` 3.08%, `FTriMesh::Build` 3.02%, `FillCells` 2.10%, `Move` 1.70%, `Ground` 1.58%.
- **`map-Ski`:** `Ray_` 8.03%, `StepCrowd` 4.76%, `Gather` 3.48%, `FillCells` 2.70%, `FName(char*)` 2.66%, `Move` 2.16%, `FTriMesh::Build` 2.11%, `Ground` 1.94%.
- **7 races (`SaltRush`, `PipeDream`, `DownTheDrain`, `AbandonShip`, `ShortCut`, `FinalBoardingCall`, `BlackRun`):** Harness physics/mesh setup (`Contacts` 17.6–29.0%, `Ray_` 14.2–18.7%, `FTriMesh::Build` 5.6–24.7%, `Physics_` 7.5–11.6%, `SweepTri`/`SweepCapsule` 7.6–8.9%) dominates harness CPU; top game-code symbols are `ARaceTrack::At` (2.56% `ShortCut`, 2.06% `FinalBoardingCall`), `FString::Find` in `ASea::FeelGround::IsOpenBelow` (1.26–2.65%), `FCornField::Show` (1.84% `ShortCut`), `FBuggySim::Step` (1.10–1.71% self), and `ARaceBelts::Draw` (0.78% self `FinalBoardingCall`).

---

## 4. What Was Tested & What Was Not Tested

- **Tested:**
  - `perf record` / `perf report` on all 7 other maps, 7 races, 2 final bosses, and endless W30–60 on `b0ebfdd3`
  - Clean `-O3` `perf stat -e task-clock:u` baseline on `73228711` and `5dddf5b7`
  - `WalkGrid.cpp` and `CornField.cpp` by themselves on `005243e`, with the same round results before and after
- **Not tested:**
  - `race-ShortCut` with either change on `005243e`, and Unreal or live frame times on a PC
  - Implementing or benchmarking the remaining unfixed follow-ups (`AirportTrick`, `RaceBelts`/`RaceTrack`, `Sea::FeelGround`, `FName` hotspots)
