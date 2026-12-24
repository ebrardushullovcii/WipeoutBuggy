# PR 194 Speed Review Notes

Findings from reading PR 194 (*Bigger crowds: 700 surfers at once, and a speed test that says where the time goes*) against `next`, without compiling in Unreal. Small, certain fixes were committed on branch `read-speed`; the items below are bigger issues, the time-marker comparison, and the remaining per-frame scaling bottlenecks.

## Bigger or uncertain issues

- **Frame-boundary split and pre-round accumulation in `FFrameCost`** (`Game/Source/WipeoutBuggy/RoundGame.cpp:52, 296`, `Game/Source/WipeoutBuggy/SpeedTest.cpp:338, 680-690`, `Game/Source/WipeoutBuggy/FrameCost.h:27`) — *High certainty*
  - `ARoundGame` ticks in `TG_PostPhysics`, whereas `ABuggyPawn`, `ASea`, `ABirds`, `AWildlife`, `ALeaves`, `AGeyser`, `AMovingWater`, `AWaterSkin`, and `AFxStrips` tick earlier in the frame (`TG_PrePhysics`/`TG_DuringPhysics`), and `UPuffField` (`TG_PostUpdateWork`) + `SRoundScreens`/`SEndlessScreen` (Slate) run after `ARoundGame`.
  - Calling `FFrameCost::NextFrame()` inside `ARoundGame::Tick` (mid-frame) instead of `FCoreDelegates::OnBeginFrame` makes every `FFrameCost::Last[]` snapshot mix the second half of frame `N-1` with the first half of frame `N`. In `SpeedTest.cpp`, `Costs[i + CostsLate]` aligns `ARoundGame`/`PuffField`/`Screens` with `FrameMs[i]`/`GameMs[i]` (frame `N-1`), but pulls `Buggy`, `Water`, `Nature`, and `FxStrips` from frame `N`. Single-frame spikes in those pre-physics actors drop out of their bucket in `game_parts_slowest_1_ms` and leak into `unreal_and_unnamed`.
  - While no `ARoundGame` exists (main menu or races), `ABuggyPawn`, `ASea`, `ABirds`, `AWildlife`, `ALeaves`, `AGeyser`, `UPuffField`, and `AWaterSkin` still accumulate into `FFrameCost::Ms[]` with nothing calling `NextFrame()`. On the first frame of the next round, `NextFrame()` dumps minutes of accumulated menu/race time into `Last[]` (corrupting the first F1 "Show where the time goes" banner if enabled).

- **12 merge conflicts with `next` (`9c78b86b`)** — *Certain*
  - PR 194 is based on `6ab3a118`, before `next` added `TRACE_CPUPROFILER_EVENT_SCOPE` in `9c78b86b`. Merging PR 194 into `next` conflicts on `Birds.cpp`, `BuggyPawn.cpp`, `EndlessScreen.cpp`, `FxStrips.cpp`, `Leaves.cpp`, `MapActors.cpp`, `MovingWater.cpp`, `RoundGame.cpp`, `RoundScreens.cpp`, `Sea.cpp`, `WaterSkin.cpp`, and `Wildlife.cpp` on the exact scope lines.

- **`Heights.Holes` cache ping-pong under bridges/overhangs** (`Game/Source/WipeoutBuggy/Crowd.cpp:378-405`) — *Medium certainty*
  - If a cell has a partial miss (e.g. a bridge plank gap so `bAll == false`) and surfers walk both on top (`FromZ = 600`) and underneath (`FromZ = 100`) in the same frame, the lower surfer fails `Old->Found[i] < FromZ + 300.f`, re-traces, and `Heights.Holes.Add(Here, Holes)` overwrites `Old->From` with the lower `FromZ`. The top surfer then misses `FromZ <= Old->From`, re-traces, and overwrites it back — thrashing 3 line traces per surfer per frame on that cell. Results stay correct; only trace cost regresses on stacked cells. Keeping the higher `From` entry (only overwriting `Holes` when `FromZ >= Old->From`) stops the thrashing.

- **Sandcastle guest cap ignores F1 "Most surfers at once"** (`Game/Source/WipeoutBuggy/SpecialJobs.cpp:428`, `data/enemy_moves.csv:41`) — *High certainty*
  - PR 194 raised `Builder_GuestsBelow` from 450 to 700 in CSV, but `SpecialJobs.cpp:428` reads `Num("GuestsBelow")` directly instead of `ACrowd::MostAtOnce()`. Changing "Most surfers at once" in F1 (e.g. to 1,000 or 200) does not affect sandcastles.

- **8 tank rows push outer rings to 23.35–24.6 m (28.15–29.4 m for bosses)** (`Game/Source/WipeoutBuggy/Crowd.cpp:747-749, 805-818`) — *Medium certainty*
  - `TankRing = 1460` cm + 7 × 125 cm = 23.35 m (overflow row 8 = 24.6 m; bosses add +4.8 m). `BuildRules::FromTank` is 26 m so towers stay outside regular surfer rows, but on tight terrain near the tank (e.g. Dam edges or flooded ground) outer-row surfers in `HitTank` move straight toward `Spot` without `WalkGrid` wall checks and can end up standing on cliffs or water edges. Needs a visual check on all three maps at 700+ surfers.

## Time markers: `next` (`TRACE_CPUPROFILER_EVENT_SCOPE`) vs PR 194 (`FFrameCost`)

### Which tells us more

- **`next`'s `TRACE_CPUPROFILER_EVENT_SCOPE` (Unreal Insights)** tells us far more about the unexplained ~9 ms of the 10.4 ms game thread:
  - It captures Unreal's own work (Chaos physics sync, `EndPhysics`, `FScene` / ISM dirty-state and render-proxy rebuilds, `LineTraceSingleByObjectType`, GC, Slate layout/batching, audio thread handoff, tick-group barriers) in one hierarchical timeline alongside our scopes, whereas `FFrameCost` lumps all of that into a single opaque `unreal_and_unnamed` number.
  - It covers 25 files including races, Dam finale, menus, F1 UI, and `FProblems`, splits `ARoundGame::Fight` finer (`WB_Max_And_Shore`, `WB_Tricks_And_Items`, `WB_Chests`, `WB_Finds_And_Surprises`, `WB_Waters_Tornadoes_Drops`, `WB_Draw_Water`, `WB_Thrower_Draw`, `WB_Tank_Animate`), has zero overhead when not tracing, and has no mid-frame `NextFrame()` alignment split.
- **What PR 194's `FFrameCost` gives that Insights doesn't**: automated per-scene JSON/log numbers (`game_parts_ms` and `game_parts_slowest_1_ms`) during `-SpeedTest=crowds` without opening a `.utrace` file, plus a live F1 readout.
- **Recommendation**: keep `next`'s `TRACE_CPUPROFILER_EVENT_SCOPE` as the primary profiler; if automated breakdown without opening traces is no longer needed later, `FFrameCost` is what should be removed.

### What has to go if only `next`'s markers stay

1. Delete `Game/Source/WipeoutBuggy/FrameCost.h`.
2. Remove `#include "FrameCost.h"` and `FFrameCost::FScope` / `FFrameCost::NextFrame()` hooks from `WipeoutBuggy.cpp`, `Birds.cpp`, `BuggyPawn.cpp`, `EndlessScreen.cpp`, `FxStrips.cpp`, `Leaves.cpp`, `MapActors.cpp`, `MovingWater.cpp`, `PuffField.cpp` (keep batching/custom-data changes), `RoundGame.cpp` (keep `ACrowd::MostAtOnce()` and `Lies = Rule("XpDropSeconds")`), `RoundScreens.cpp`, `Sea.cpp`, `WaterSkin.cpp`, and `Wildlife.cpp`.
3. In `SpeedTest.h` and `SpeedTest.cpp`: remove `#include "FrameCost.h"`, `Cost`/`SlowCost`/`CostMs`/`SlowCostMs`/`SlowGameMs`/`CostText`, `FCosts`/`Costs`/`CostsLate`, the cost-aggregation block in `RecordScene`, the two `CostText` log lines, and `game_parts_ms`/`game_parts_slowest_1_ms` in `WriteReport` (keep the 4 `crowd_*` scenes and `BuildFinishedTowers` changes).
4. In `SpeedTestPage.cpp`: remove `#include "FrameCost.h"`, `#include "RenderTimer.h"`, `bShowCost`/`Spent`/`Whole`/`Elapsed`/`Frames`/`ShowCost`, the "Show where the time goes" switch, and `Panel.EveryFrame(...)` (keep the "Run the 4 crowds" action).
5. Update `docs/speed-test.md` and `docs/how-to-run.md` to drop the 17-part / "Show where the time goes" text.
6. Optionally add `TRACE_CPUPROFILER_EVENT_SCOPE` to `UPuffField::TickComponent` (`PuffField.cpp`) and `SRoundScreens::Minimap` (`RoundScreens.cpp`).

## What still grows with `Surfers × Towers` or `Surfers × Weapons` every frame

Biggest first:

1. **Every tower's range query bypasses `FCrowdCells` and scans all surfers (or 500–700 cells) every substep**
   - `Game/Source/WipeoutBuggy/TowerActor.cpp:382` (`ATowerActor::Think` → `Round->Crowd()->Gather(Me, Range())`, plus `TowerActor.cpp:401` in `PlugIn` when StormGrid is active) and `Game/Source/WipeoutBuggy/Crowd.h:321` (`ACrowd::Near`).
   - `FCrowdCells` uses 3 m cells while finished towers have 31–85 m range (`WaterCannon` 38–72.8 m, `Freezer` 31–43 m, `GiantFan` 31–42 m, `Lighthouse` 40–70 m, `HermitCrab` 60–85 m). A 42 m radius spans `29 × 29 = 841` cells, exceeding `Surfers.Num()` at 700 surfers and triggering the linear scan fallback in `Crowd.h:321-326`, plus a fresh `TArray<FSurfer*>` allocation and `RemoveAll` per tower per substep (`45 × 700 = 31,500` checks/substep).

2. **Roaming and on-road surfers loop over all towers every substep**
   - `Game/Source/WipeoutBuggy/CrowdWalk.cpp:144-160` (`ACrowd::AroundTowers`, called from `Crowd.cpp:768` for every `Roam` surfer) and `Game/Source/WipeoutBuggy/CrowdWalk.cpp:127-134` (`ACrowd::TowerNear`, called from `Crowd.cpp:765` for every `Roam` surfer with `TowerAggro > 0`): `O(Surfers × Towers)` every substep, with `MergedTowers::IsMerged(*T)` (`MergedTowers.cpp:94`, `FGameData` map lookup) inside the inner loop.
   - `Game/Source/WipeoutBuggy/RoundGame.cpp:667-675` (`ARoundGame::TowerBeside`, called from `Crowd.cpp:784` for every on-road surfer with `TowerAttackChance > 0`, which includes basic `Surfer` at 0.06): loops over all `Towers` per surfer per substep.

3. **In-flight tower shots and other `Id` lookups linearly scan all surfers every frame**
   - `Game/Source/WipeoutBuggy/TowerActor.cpp:493, 598` (`Shot.Follow` lambdas invoked every substep from `Game/Source/WipeoutBuggy/FxField.cpp:139`) run `Surfers.FindByPredicate(Id)` across all surfers for every live cannon/freezer projectile (`30–60` shots × 700 surfers = `21,000–42,000` checks/substep).
   - Same linear `FindByPredicate(Id)` pattern in `TowerActor.cpp:327, 505`, `GurgleAct.cpp:154, 344`, `KickerAct.cpp:240`, `WhistlerAct.cpp:389`, `MergedTowers.h:141`, `ShoreKit.h:121`, `FindsGnorman.cpp:34`, `ItemActs.cpp:137`, `Items.cpp:137`, `NewCarTricks.cpp:31, 292`, `SmallSurprises.cpp:23`, `SpecialEnemies.cpp:180`, `CarEffects.cpp:110`, and `WeaponGhostCars.cpp:425`.

4. **Continuous tower beams scan all surfers every substep (`Locked` + `Line`)**
   - `Game/Source/WipeoutBuggy/TowerActor.cpp:327` (`Locked`) and `Game/Source/WipeoutBuggy/TowerActor.cpp:338-347` (`Line`), called every substep by tier-6 Pressure WaterCannons (`TowerActor.cpp:445`) and Cryo beam Freezers (`TowerActor.cpp:571`).

5. **Active rolling water waves and Kicker bowling waves scan all surfers every substep**
   - `Game/Source/WipeoutBuggy/RoundGame.cpp:906-919` (`ARoundGame::MoveWaters`): `O(ActiveWaves × Surfers)` every substep.
   - `Game/Source/WipeoutBuggy/KickerAct.cpp:444`: `O(ActiveBowls × Surfers)` every substep.

6. **StormGrid `PluggedIn` effect nests `AllTowers × AllTowers × Near(Range)`**
   - `Game/Source/WipeoutBuggy/WeaponStormGrid.cpp:328-355`: whenever an idle tower runs its staggered check, it loops over every other tower and calls `HealthAround(*Y, X->Range())` (`O(Towers × Surfers)` in one frame per idle tower check).
   - `Game/Source/WipeoutBuggy/MaxAct.cpp:219-225`: loops over all towers calling `C->Gather(..., O->Range())` on each Podcast trigger.

7. **Weapon ground-patch / tile loops scan `Surfers × Tiles` and `Surfers × Foams`**
   - `Game/Source/WipeoutBuggy/WeaponSlipAndSlide.cpp:200-209`: `O(Surfers × Tiles)` every substep.
   - `Game/Source/WipeoutBuggy/WeaponNuclearDucks.cpp:160-169`: `O(Surfers × Foams)` every 0.2 s.

8. **Lightning chain jumps scan all surfers once per jump instead of using `Near`**
   - `Game/Source/WipeoutBuggy/StormTowers.cpp:203`: `for (FSurfer& K : C->Surfers)` inside the jump loop (`O(LightningTowers × Jumps × Surfers)` on firing frames). Also `StormTowers.cpp:139, 160` call `Gather` with 54–60 m radii.

9. **Per-weapon / per-projectile wide `Near` calls and full-crowd scans in `Arsenal` / `Weapon*`**
   - `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:76, 613, 804, 859, 900`, `Game/Source/WipeoutBuggy/WeaponLaserHeadlights.cpp:123, 369`, `Game/Source/WipeoutBuggy/WeaponStormGrid.cpp:63, 266`, `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:177`, and `Game/Source/WipeoutBuggy/WeaponGhostCars.cpp:326`: wide `Near`/`Gather` calls every substep that hit the linear fallback whenever cell count exceeds `Surfers.Num()`.
   - `Game/Source/WipeoutBuggy/WeaponWear.h:17` (called from `WeaponCrabBombers.cpp:117-118` and `WeaponFlamingoBlender.cpp:110`): full `Surfers` scan per worn-prop pass during draw.

10. **Merged towers and character towers doing full `Surfers` scans per tower per frame**
    - `Game/Source/WipeoutBuggy/MergedTowers.cpp:398-401, 477`, `Game/Source/WipeoutBuggy/MergedCrowds.cpp:73, 114, 429, 585`, `Game/Source/WipeoutBuggy/MergedShows.cpp:95`, and `Game/Source/WipeoutBuggy/GlareAct.cpp:349`: `O(MatchingTowers × Surfers)` every frame.
