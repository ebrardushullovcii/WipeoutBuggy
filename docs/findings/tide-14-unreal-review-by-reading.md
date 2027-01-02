# Tower Defense — Unreal Code Review by Reading (Job 14)

- **Branch:** `tide-jobs/14-unreal-review-by-reading-vm5`
- **Base commit:** `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`
- **Scope:** Complete line-by-line audit of `TideCrew.h/.cpp`, `TideWorld.h/.cpp`, `TideLand.h/.cpp`, and `TideMarks.h/.cpp` (plus supporting `RoundGame`, `TowerArt`, `TowerFade`, `TowerActor`, `MergedTowers`, `MergedArt`, `FxField`, `RoadMap`, `GlareAct`, and `*Act.cpp` call paths) for four classes of bugs:
  1. Things that survive leaving the level (or returning to island setup / restarting)
  2. Materials that change for good
  3. Null pointers / dangling references / stale indices after a tower is sold mid-effect
  4. Work done every frame that could be done once
- **Rule 7 respected:** `TideLand.h/.cpp` (plus `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`) were **not edited**. Every needed change in `TideLand` is reported below with exact file, line(s), code path, and replacement text.

---

## 1. Fixed on this branch (one commit per finding)

| Commit | Category | Finding & Code Path | What Changed | Proof |
|---|---|---|---|---|
| `3dfc0971` | Survives leaving level / wheel exit | **Wheel-mode state (`FGlare::StageSpot` and `ATideCrew::Down`) survives leaving the level or losing the car while driving.** Path: `ATideWorld::Follow()` (`TideWorld.cpp:391`) sets `Hands->Down = InterpEaseInOut(..., Down)` and `ATideCrew::Show()` (`TideCrew.cpp:1038`) writes `FGlare::StageSpot = Lerp(1.f, .5f, Down)`. Leaving the level (`ATideCrew::EndPlay` → `ATideCrew::Clear()`, `TideCrew.cpp:163`) restores all other globals (`CrowdNear`, `MergedNear`, `FxMaxDistM`, `bThrottleFar`, `bCullSmall`, `bEnabled`, `Reach`, `Bigger`, `MaxGlobalPuffs`) **except `FGlare::StageSpot`**, and does not reset `Down`, `Memos`, or `States`. Worse, if the hero car disappears while `Down > 0`, `ATideWorld::Follow()` (`TideWorld.cpp:393`) resets `ATideWorld::Down = 0.f` and returns without resetting `Hands->Down = 0.f`; on the next frame line 389 early-returns (`Down <= 0 && Was <= 0`), leaving `ATideCrew::Down == 1.f` (shrinking surfers/effects/tracers, hiding flags, halving lighthouse spots) until wheel mode is entered and exited again. | Reset `FGlare::StageSpot = 1.f`, `Down = 0.f`, `Memos`, and `States` in `ATideCrew::Clear()`; reset `Hands->Down = 0.f` when `ATideWorld::Follow()` aborts on missing car. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideCrew.cpp` and `TideWorld.cpp`. |
| `2a7580a2` | Survives match exit / re-entry | **Previous match's 3D `ATideCrew` lingers on island setup (`B->bSetup == true`) and static `FTideBoard::Games` triggers a spurious `Setup` on re-entering Tide.** Path 1: finishing or quitting a match sets `B->bSetup = true` (`TidePaint.cpp:953,957,964`, `TideBoard.cpp:691,696`) without incrementing `FTideBoard::Games`. Switching islands in the picker rebuilds the island (`Land->Show(Which)` at `TideWorld.cpp:275`) and clears rings/ghost/plant rooms (`!B->bSetup`), **but `TideWorld.cpp:284-293` never clears `Crew`**, so `C->Show(0.f)` keeps rendering the old match's towers, stages, tank, and surfers over the newly previewed island. Path 2: `FTideBoard::Games` (`TideBoard.h:68`) is a process-global static that stays `> 0` after leaving `/Game/Maps/Tide`, while a new `ATideWorld` initializes `ShownGame = 0` (`TideWorld.h:100`), causing a spurious `C->Clear(); C->Setup(&B->Game, ...)` on an empty `B->Game` on frame 1 of a second visit (only saved from crashing at `MakeRoads()` `Map.Roads[0]` by the early `Match->Roads.empty()` check at `TideCrew.cpp:73`). | In `ATideWorld::Tick()`, when `B->bSetup` is true, clear `Crew` if active (`if (C->Stage()) C->Clear();`) and sync `ShownGame = FTideBoard::Games`; run `Setup`/`Show`/`Ghost` only when `!B->bSetup` (and re-run `Setup` if `!C->Stage()`). | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideWorld.cpp`. |
| `57dd9879` | Materials that change for good | **`FTideMarks::Dye()` mutates shared foreign `UMaterialInstanceDynamic`s (such as `FTowerArt::ThinPaints`) in place, plus unchecked `Cast<UMaterialInstance>(Paint)` in `Cut()` and missing `WasLifted` reset in `Clear()`.** Path 1: Driving at the wheel triggers `ATideWorld::Follow` → `ATideCrew::Veil` (`TideCrew.cpp:397`) → `ATowerActor::ShowSeen` → `FTowerArt::SetSeen` → `FTowerArt::EnsureComponent` (`TowerArt.cpp:288-298`), which stores **one** shared `UMaterialInstanceDynamic` per base material in `FTowerArt::ThinPaints` (`Outer = GetTransientPackage()`). Next frame `ATideCrew::Draw` (`TideCrew.cpp:1425`) calls `Marks.Dye(*Round->TowerArt)`. In `FTideMarks::Dye()` (`TideMarks.cpp:224-239`), `Own = Cast<UMaterialInstanceDynamic>(Paint)` is non-null, so line 231 mutates `Own` **in place** with the first mesh's color/lift (e.g., `Signpost/S6_Roads` at `Lift = 3.5f` vs other `Signpost` parts at `Lift = 1.6f`, `TideMarks.cpp:29`, or any two tower parts sharing a material), and line 226 skips the second mesh (`All.ContainsByPredicate(...)`), permanently tinting the shared `ThinPaints` MID with the first mesh's color/lift. Path 2: `FTideMarks::Cut()` (`TideMarks.cpp:267`) passes `Cast<UMaterialInstance>(Paint)` directly to `M->CopyParameterOverrides(...)` without a null check (crashes if a slot uses base `UMaterial` `M_Merged*` directly). Path 3: `FTideMarks::Clear()` (`TideMarks.cpp:67`) resets `WasStrong` and `WasBright` but omits `WasLifted = -1.f`. | In `FTideMarks::Dye()`, only mutate MIDs owned by `FTideMarks` (`Own->GetOuter() == Owner.Get()`) in place; for foreign MIDs, create a per-`(Paint, Color)` MID from `Own->Parent` with `CopyParameterOverrides(Own)` and cache it in `Paints`. Guard `Cast<UMaterialInstance>(Paint)` in `Cut()`. Reset `WasLifted = -1.f` in `Clear()`. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideMarks.cpp`. |
| `614cce34` | Sold mid-effect (stale indices) | **`ATideCrew::Fell()` leaves stale/shifted `Tower` indices in `Round->Waters`, `Round->Tornadoes`, `Round->LaunchedBy`, and `Round->Weapons`.** Path: A WaterCannon (Tier A ≥ 4, `TowerActor.cpp:1185-1186`) pushes an `FRollingWave` (`W.Tower = Index`) into `Round->Waters`, or a GiantFan pushes an `FTornado` (`Tower = Index`) into `Round->Tornadoes`. When the player sells that tower (or any lower-indexed tower, or undoes a merge) mid-effect, `ATideCrew::SetTowers()` calls `ATideCrew::Fell()` (`TideCrew.cpp:212-224`), which removes `T` from `Round->Towers`, shifts subsequent `Towers[i]->Index`, and calls `Effects->ForgetTower(*T)` and `Surfers->ForgetTower(Index)` — omitting the cleanup that `ARoundGame::RemoveTower()` (`RoundGame.cpp:1461-1468`) performs on `Tornadoes`, `Waters`, `LaunchedBy`, and `Weapons`. Next substep `ATideCrew::Fight()` (`TideCrew.cpp:454-455`) runs `Round->MoveWaters(Dt)` / `Round->MoveTornadoes(Dt)` with stale or out-of-bounds tower indices. | Mirrored `ARoundGame::RemoveTower` in `ATideCrew::Fell()`: remove entries with `V.Tower == Index` from `Round->Tornadoes` and `Round->Waters`, decrement `V.Tower > Index`, update `Round->LaunchedBy`, and call `if (Round->Weapons) Round->Weapons->ForgetTower(Index);`. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideCrew.cpp`. |
| `e697dd9c` | Sold mid-effect / null deref / site leak | **Unchecked `SpawnActor` null deref in `Raise()`/`Ghost()`, leaked `FRoadMap::Sites` (256 cap) on sell/merge, and orphaned half-tower if merge fails.** Path 1: `ATideCrew::Raise()` (`TideCrew.cpp:183-184`) and `ATideCrew::Ghost()` (`TideCrew.cpp:1072-1073`) call `T->Build(...)` without checking whether `SpawnActor<ATowerActor>` returned `nullptr`. Path 2: `MakeRoads()` (`TideCrew.cpp:121`) reserves `Round->Roads.Sites` to 256 (`RoadMap.cpp:100` refuses to grow past `Sites.Max()` to keep raw `ATowerActor::Site` pointers valid), and `Fell()` never frees sites. Selling/merging towers in long or endless games exhausts all 256 slots, after which `Raise()` returns `nullptr` and new towers fail to appear. Path 3: In `SetTowers()` (`TideCrew.cpp:254-259`), if `One = Raise(...)` succeeds (adding `One` to `Round->Towers`) and `Two = Raise(...)` or `MergedTowers::Merge(...)` fails, `One` is left orphaned as a live stray tower in `Round->Towers`. | Added `FreeSites` recycling in `ATideCrew::Raise()`/`Fell()` using `FRoadMap::ReuseSite()` (freeing a site only after no remaining tower in `Round->Towers` references it, since merged towers share `One.Site`); null-checked `SpawnActor` in `Raise()` and `Ghost()`; on merge failure in `SetTowers()`, immediately `Fell(One); Fell(Two)` and clear `Shown` halves/merge state. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideCrew.cpp`. |
| `1b5ae8f6` | Per-frame work | **`ATideWorld::Shine(false)` runs two `TActorIterator` world scans every frame before its early-out check.** Path: `ATideWorld::Tick()` (`TideWorld.cpp:281`) calls `Shine(false)` every frame. `Shine()` (`TideWorld.cpp:461-466`) creates `TActorIterator<ADirectionalLight>` and `TActorIterator<ASkyLight>` **before** checking `if (!bNew && Want == Lit) return;`. Even during evening transitions (`Shine(true)`), it rescans the world every frame. | Moved `if (!bNew && Want == Lit) return;` to the top of `ATideWorld::Shine()` and cached `TWeakObjectPtr<ADirectionalLight> SunLight` and `TWeakObjectPtr<ASkyLight> SkyLight` on `ATideWorld`. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideWorld.cpp`. |
| `6f17123f` | Per-frame work | **Per-frame `TMap` rebuild in `ATideWorld::Tick()`, `TActorIterator<ATowerActor>` every frame in `ATideWorld::Follow()`, and full-pack sort before filtering in `FTideSight::Over()`.** Path 1 (`TideWorld.cpp:299-304`): `Tick()` allocates a fresh `TMap<unsigned, FVector2D> Now`, inserts every non-hero tower, diffs against `Stood`, and replaces `Stood` every frame even when no tower changed. Path 2 (`TideWorld.cpp:406`): while driving (`Down > 0`), `Follow()` iterates the whole world with `TActorIterator<ATowerActor>` every frame instead of using `Hands->Stage()->AllTowers()`. Path 3 (`TideWorld.cpp:151-158`): `Over()` copies and sorts the entire `G.Pack` (`O(N log N)`) every frame before filtering down to the 8 troublemaker types (`Ashore && Under <= 0 && Health > 0`) and capping at 5 icons. | Fast-checked `Stood` membership/count before allocating `Now`; replaced `TActorIterator<ATowerActor>` in `Follow()` with `Hands->Stage()->AllTowers()`; filtered to troublemakers (with `TInlineAllocator<32>`) before sorting in `Over()` and broke once 5 icons are placed. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideWorld.cpp`. |
| `d64c0c0a` | Per-frame work | **Hundreds of `FString` heap allocations per frame in `FTideMarks::Pool()` and double `ForEachComponent` walk per merged tower per frame in `FTideMarks::Dye()`.** Path 1 (`TideMarks.cpp:81-83`): `Pool(Shape, Color, Glow)` is called on every drum, flag segment, crown tooth/gem, suitcase panel, swim-ring bead, armor plate, bang, and tracer ball every frame — constructing `FString(Shape) + Color.ToString() + FString::SanitizeFloat(Glow)` (3 heap allocations + float formatting) on every single call. Path 2 (`TideMarks.cpp:274-282` called per merged tower every frame from `TideCrew.cpp:1108`): runs `MergedTower.ForEachComponent<UMeshComponent>` twice per merged tower every frame. | Replaced `TMap<FString, ...>` with a zero-allocation `FShapeKey` struct (private `EShape` enum + float bit representation with `-0.f` normalization) in `TideMarks.h/.cpp`; combined `FTideMarks::Dye(ATowerActor&, int32)` into a single `ForEachComponent` pass that early-returns on `Seen.Contains(C)`. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideMarks.cpp` and `TideCrew.cpp`. |
| `0329b21b` | Per-frame work | **O(N²) crowd density + `TMap<unsigned, int32>` heap allocation runs up to 13× per frame inside `ATideCrew::SetRiders()`.** Path: `ATideCrew::Show(Dt)` (`TideCrew.cpp:1042-1051`) executes `SetRiders(Part)` inside the `Steps` loop (up to 12 substeps at 3× speed) plus a trailing `SetRiders(0.f)` — up to 13 calls per frame. `Match->Pack` does not change between substeps of `Show()`, yet `SetRiders()` (`TideCrew.cpp:471-476`) allocated a fresh `TMap<unsigned, int32> Near` and ran an O(N²) nested loop over `Match->Pack` on every single call. | Computed crowd density once per `ATideCrew::Show()` into a reusable `TArray<int32> PackNear` member (zero per-frame heap allocations once grown, zero hash lookups) and indexed `PackNear[PackIdx]` inside `SetRiders()`. | `clang++ -std=c++20 -Wshadow-all -Werror=shadow-all` passes on `TideCrew.cpp`. |

---

## 2. Proven findings in Rule 7 DO-NOT-EDIT files (`TideLand.h/.cpp` — reported only)

`TideLand.h` and `TideLand.cpp` were **not edited** on this branch (Rule 7). Both findings below are proven by code inspection and include exact line numbers and replacement text.

### A. Survives leaving the level — `TideGround::Form` is never reset in `ATideLand::Clear()` (`TideLand.cpp:86, 110`)
- **Code path:**
  1. `TideLand.cpp:86` declares process-global `Tide::Shape Form;` inside `namespace TideGround` (alongside `Capes` and `Dry` at lines 81–82).
  2. `ATideLand::Show()` (`TideLand.cpp:123`) populates `Form.Lay(Map);` (`Roads`, `Pegs`, `Climb`, `Bridge`).
  3. Leaving `/Game/Maps/Tide` invokes `ATideLand::EndPlay()` (`TideLand.cpp:99`) → `ATideLand::Clear()` (`TideLand.cpp:104-113`), which resets `Capes.Reset(); Dry.Reset();` on line 110 **but leaves `Form` intact**.
  4. `Form`'s vectors survive level exit in global memory, and if `Hilly()` (`TideLand.cpp:186`: `Hills > 0.f && !Form.Pegs.empty()`), `Stand()` (`TideLand.cpp:340`), or `MakeRoom()` (`TideLand.cpp:907`) is queried on a cleared/fresh `ATideLand` before `Show()` runs, it reads the previous island's shape.
- **Current (`Game/Source/WipeoutBuggy/TideLand.cpp:110`):**
  ```cpp
  Stones.Reset(); Things.Reset(); Taken.Reset(); Waiting.Reset(); Soft.Reset(); Capes.Reset(); Dry.Reset(); Lows.Reset(); High.Reset(); Decks.Reset();
  ```
- **Suggested replacement:**
  ```cpp
  Stones.Reset(); Things.Reset(); Taken.Reset(); Waiting.Reset(); Soft.Reset(); Capes.Reset(); Dry.Reset(); Form = Tide::Shape(); Lows.Reset(); High.Reset(); Decks.Reset();
  ```

### B. Per-frame world scans — `ATideLand::Light()` runs 5 `TActorIterator` scans (including every `AStaticMeshActor`) on every evening-transition frame, and `ATideLand::Tinge()` scans `APostProcessVolume` every call (`TideLand.cpp:598-663`)
- **Code path:**
  1. After every wave, `ATideWorld::Pass()` (`TideWorld.cpp:451-455`) smoothly interpolates `Hour` across multiple seconds and calls `L->Evening(Hour, ...)` → `ATideLand::Light(bLast)` **every frame**.
  2. `ATideLand::Light()` (`TideLand.cpp:619-654`) runs **five** `TActorIterator` scans on every single call:
     - `TActorIterator<ADirectionalLight>` (line 619)
     - `for (TActorIterator<AStaticMeshActor> It(World); It; ++It)` scanning **every static mesh actor in the level** looking for `"SkySphere"` (lines 625–626)
     - `TActorIterator<ASkyLight>` (line 632)
     - `TActorIterator<AExponentialHeightFog>` (line 637)
     - `TActorIterator<APostProcessVolume>` (line 642)
  3. `ATideLand::Tinge()` (`TideLand.cpp:659-663`, called during sandstorms/island shows from `ATideIslandShow`) runs another `TActorIterator<APostProcessVolume>` on every call.
- **Suggested replacement in `Game/Source/WipeoutBuggy/TideLand.h`:**
  Add forward declarations after line 7:
  ```cpp
  class ADirectionalLight;
  class AExponentialHeightFog;
  class APostProcessVolume;
  class ASkyLight;
  class UMaterialInstanceDynamic;
  ```
  And add private weak-pointer cache members next to `FRotator Sun;` (`TideLand.h:94-95`):
  ```cpp
  TWeakObjectPtr<ADirectionalLight> SunActor;
  TWeakObjectPtr<UMaterialInstanceDynamic> SkySphereMid;
  TWeakObjectPtr<ASkyLight> SkyActor;
  TWeakObjectPtr<AExponentialHeightFog> FogActor;
  TWeakObjectPtr<APostProcessVolume> PostActor;
  ```
- **Suggested replacement in `Game/Source/WipeoutBuggy/TideLand.cpp` (lines 619–663):**
  Lazily resolve each weak pointer once (`if (!SunActor.IsValid()) if (TActorIterator<ADirectionalLight> It(World); It) SunActor = *It;`, same for `SkySphereMid`, `SkyActor`, `FogActor`, `PostActor`) and reuse `PostActor.Get()` in both `Light()` and `Tinge()`.

---

## 3. Audited and verified clean (not bugs)

- **`TideLand.cpp:518` (`Worn`), `TideLand.cpp:627` (`SkySphere`), `TideLand.cpp:941-942` (`MPC_Water`), `TideCrew.cpp:1087` (`Ghost`):** All create per-instance MIDs or write per-`UWorld` MPC instances / overlay materials; none permanently mutate shared `.uasset` materials across levels.
- **`TideCrew.cpp:151` (`ATideCrew::Clear` tower destruction order) & `TideCrew.cpp:236-237` (`SetTowers` merged sell order):** Merged towers are pushed into `Round->Towers` after their two halves (`Raise(One)`, `Raise(Two)`, `Merge`), so `Clear()`'s `Pop()` loop and `SetTowers()`'s `Fell(Gone.Actor.Get())` both destroy merged towers before their halves, avoiding `FMergedAct::Together()`'s next-tick `Split()` timer (`MergedTowers.cpp:393`).
- **`TideCrew.cpp:216` (`Round->Effects->ForgetTower(*T)`):** Every tower-owned `FFxShot` binds `Shot.FiredBy = &Tower` (`TowerActor.cpp:1163`) and `Fell()` removes all matching shots before `T->Destroy()`, so `FFxShot::Follow`/`Land` lambdas capturing `ATowerActor&` cannot fire after a tower is sold.
- **`TideCrew.cpp:722-728` (`End` victory `Laters`), `TideCrew.cpp:734` (`ShowCues` reverse loop), `TideCrew.cpp:905` (`ShowTrick`), `TideCrew.cpp:1099-1101` (`DrawStages`), `TideCrew.cpp:380` (`Veil`):** All resolve towers through `TWeakObjectPtr::Get()` or `Towers.Find(Id)`, and `Clear()` resets `Laters`.
- **`TideWorld.cpp:118` (`G.Road.Nodes.back()` in `FTideSight::Over`):** `TidePaint.cpp:731` returns early when `bSetup` is true, so `Over()` never runs before `Game.Begin()` populates `G.Road.Nodes`.
- **`TideWorld.cpp:251-255` (`ATideWorld::EndPlay`):** Clears `FTideBoard::Eye` when it points to `Sight.Get()`; `SMenuScreens::FirstPage` is consumed back to `EMenu::Title` by `ARoundController::BeginPlay` (`RoundController.cpp:72`); `CameFrom` intentionally persists so `GoBack` returns to the previous map.

---

## 4. Verification & What Stays Unproven

### Proven (commands run & passed)
1. **Clang C++20 strict shadow & syntax check against `harness/engine` stand-ins** (after regenerating `harness/build/inc` with `python3 harness/engine/generate.py Game/Source/WipeoutBuggy harness/build`):
   ```bash
   S=Game/Source/WipeoutBuggy
   for f in TideCrew.cpp TideWorld.cpp TideMarks.cpp; do
     clang++ -std=c++20 -fsyntax-only -DWB_HARNESS=1 -isystem harness/engine -isystem harness/build/inc -I$S -include $S/WipeoutBuggyPCH.h -Wshadow-all -Werror=shadow-all $S/$f
   done
   ```
   Result: **0 errors, 0 shadow warnings** on all three modified translation units.
2. **Plain C++20 Tower Defense rule checks:**
   ```bash
   S=Game/Source/WipeoutBuggy
   g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/towers.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers14
   /tmp/towers14
   ```
   Result: **`all checks passed`**.
3. **Rule 7 check:** `git diff --name-only 9ecd36d3fc97d6db4b5ae91fb151c026e141418d...HEAD` touches only `TideCrew.h`, `TideCrew.cpp`, `TideWorld.h`, `TideWorld.cpp`, `TideMarks.h`, `TideMarks.cpp`, and this findings doc.

### What stays unproven
- **Real Unreal Engine 5.9 / Windows MSVC build & live PIE runtime:** Not compiled against full UE 5.9 headers or MSVC, and not exercised live in PIE (no GPU/Unreal runtime run in this job). In particular, the `UMaterialInstanceDynamic::Create(Own->Parent, Owner.Get())` + `CopyParameterOverrides(Own)` path in `FTideMarks::Dye()` (commit `57dd9879`), visual verification of clearing `ATideCrew` on island setup (`2a7580a2`), `FRoadMap::ReuseSite()` under 256+ sells/merges (`e697dd9c`), and frame-time delta measurements in UE5 (`1b5ae8f6`, `6f17123f`, `d64c0c0a`, `0329b21b`) should be verified in a Windows UE 5.9 editor build / PIE run.
