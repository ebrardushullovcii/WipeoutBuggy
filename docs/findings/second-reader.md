# Second reader audit of open pull requests

**Findings by an agent, 25 December 2026.** Not decided by the owner; no game code, `data/` tables, art, or other chats' pull requests were modified.

Every pull request into `next` from other chats that was open at the start of this audit (`#329, #332, #334–#341, #346–#349, #351, #357, #360, #363–#367`) plus the wave opened during the audit (`#370, #372, #374–#378, #388, #395, #398–#402`) — **33 pull requests total** — was read adversarially, built where applicable, run against its own tests, and stress-tested on cases its author did not cover (other seeds, other maps, empty and huge inputs, and 30 vs. 60 vs. 120 FPS). Many of these PRs were merged into `next` while this audit was running; bugs found in those PRs are now **live on `next`** and are flagged clearly below.

PRs `#403`–`#415` opened after the audit cutoff and were **not** audited here (listed explicitly under *What was not tested*).

---

## Summary table (worst first)

| Severity | PR(s) | Status at cutoff | Verdict | Core failure / finding |
|---|---|---|---|---|
| **Critical** | `#365` | Merged into `next` | **Breaks (proven live)** | `RouteFinder.cpp:60-72` `thread_local FScratch` resize leaves `[0..OldNum-1]` non-zero and resets `Gen` to `1`, colliding with stale `Seen`/`Block` from smaller maps; flat unblocked route stops 12 m off-target (and can cycle). |
| **High** | `#341`, `#363` | Merged into `next` | **Breaks (code-verified)** | `FindsGnorman.cpp:190-197` skips `TActorIterator<ATowerActor>` when `!Round->IsBuilding()`, hiding Gnorman completely while towed by the Tow Truck (standalone preview actor is not in `AllTowers()`). Original `#341` also broke multi-boss determinism (fixed in `#363`). |
| **High** | `#367` | Merged into `next` | **Breaks (proven live)** | `LootField.cpp:82-95, 124-137, 160-173` `Drop()` and `PlanWave()` do not call `KeepTime()`; after `Crowd->Clear()`, a freshly dropped chest immediately sets `bLeaving=1` (`Missed++`, `Born=-85s`) and all planned wave chests dump simultaneously on frame 1. |
| **High** | `#364` | Merged into `next` | **Breaks (proven live)** | `WeaponDanceFloor.cpp:200` cancels `Build` without removing the already-pushed `bBig` fish during the 0.5 s post-cast window (`t in [11.5, 12.0)`), so The Drop still fires every weapon/tower after `drop DanceFloor` or F1 `All merge effects = 0`. |
| **High** | `#338`, `#363` | Merged into `next` | **Breaks (proven live)** | `TunePanel.cpp`: (1) valid `CamFov = 50` with Settings FOV 110 reloads corrupted to `90` (`raw 30 -> 70`); (2) empty `{}` in `DrivingTune.json` blocks `.copy` fallback; (3) `#363` `ChoiceCounts` captures dangling raw `UTunePanel* Me` and is never cleared in `Deinitialize()`. |
| **High** | `#335`, `#363` | Merged into `next` | **Breaks (proven live)** | `RoundSave.cpp`: corrupt non-endless `"result": {"waves": 1000, "cleared": 1000}` passes `CashIn()`, awards 18,000 points, and permanently poisons `Profile` `Best.Of = 1000`; negative/missing `"merges"` indices clamp to `0`; `Cleared()`/`Line()` ignore `MostExtra`. |
| **High** | `#332`, `#363` | Merged into `next` | **Breaks (proven live)** | `SafeFile.cpp`: a stale `.new` file outlives a `Good` load and later hijacks a newer `.copy` when `Main` is truncated (`val=1` beat `val=2`); `bMainGood = true` on `Backup` recovery overwrites `.previous` on immediate save. |
| **Medium** | `#329`, `#363` | Merged into `next` | **Breaks (code-verified)** | `Wildlife.cpp:127-133, 774` `AWildlife::StartOver()` resets `Time = 0.f` without resetting `PawnRefreshAt`, locking out pawn cache refresh for the prior elapsed duration in Unreal. |
| **Medium** | `#337`, `#363` | Merged into `next` | **Breaks (proven live)** | `GameSettings.cpp`: an oversized/empty keybind string is skipped without recording it in `Unknown`, allowing a duplicate keybind collision (`Boost=LeftShift`, `Drift=LeftShift`). |
| **Medium** | `#388` | **Open** | **Holds with caveats** | Solo 60 vs. 120 FPS matches to `0.0 s` (`SaltRush` `106.8 s`, `PipeDream` `120.5 s`), but `RaceDirector.cpp:93-119`: (1) `LatchInput()` runs before `Phase = Race` clears `bHold` and before `Drive(Step)` (1-tick hold delay + 30 FPS double-step discards odd latches, `+0.8 s` on `SaltRush`); (2) `PlayerKeys(Dt)` (`GasAge`) runs outside `StepRace`. |
| **Medium** | `#400` | Merged into `next` | **Holds with caveat** | Build + 37/37 `saves` + 30/60/120 FPS Dam/Moon/Coast pass, but `FreshBosses.cpp:886-906` (`LoadField`) falls back to raw `Round->Tower(Index)` even when `"square"`/`x`/`y` was present and that tower was removed, silently hushing the wrong tower. |
| **Medium** | `#398` | **Open** | **Holds with caveats** | Build + 44/44 `saves` pass; `PutMoment()` restores `R.Dice` and `Chests->Dice` across `R.StartWave()` but not `Surfers->Dice` or `Surprises::Dice`, and `docs/README.md` retains a leftover `||||||| 10af01e5` conflict marker. |
| **Medium** | `#402` | Merged into `next` | **Holds with caveats** | Build + `first-look.txt --frames` pass; `Engine.cpp:312` unconditionally caps `PhysicsLeft_ += min(Dt, 0.05)` even with `unclamped` or `<20 FPS`; `scenario.py:341-346` accepts `spike 100 every 0`, `pause 0 at 5` (silently ignored in C++) and `jitter 0-0` (clamped to `0.5 ms` = 2000 FPS). |
| **Medium** | `#372` | Merged into `next` | **Holds with caveats (re-tested)** | Earlier revision (`e7e25fff`) dropped Flamingo L5+FF3 damage by **-37.5% at 30 FPS** (`44,625` vs `71,400` at 120 FPS) due to orbit tunneling. Updated revision (`b17e8958`) removed `Sqrt(1/Interval)` from Flamingo and matches 60/120 FPS (`36,750` vs `36,750`; `39,244` at 30 FPS), though no arc sweep exists if `RateNow()` hits the `600 deg/s` cap and `FireTrail` `Step=0.08s` still quantizes at 30 FPS. |
| **Medium** | `#349`, `#363` | Merged into `next` | **Holds with perf caveat** | Correctness holds, but unthrottled `> 512` full-set scans inside per-surfer `CornTrick::Way()` (`CornTrick.cpp:102-104`) and per-tower `ToppsAct::Think()` (`ToppsAct.cpp:95`) degrade to O(N^2) when >512 living surfers occupy the set. |
| **Medium** | `#375` | Merged into `next` | **Holds with caveat** | `harness/count.py:138` (`lost`) blames wave `1` (`max(..., key=...) + 1`) for car-only losses where the tank took `0.0` damage in every wave (proven live). |
| **Low** | `#339`, `#363` | Merged into `next` | **Holds with minor gap** | `BestOn` and `Remember` reject invalid values and survive 400-digit `+Inf` via `.copy.txt`, but `BestOn` never heals corrupt main on recovery (proven live) and failed `Move()` leaks `.new.txt`. |
| **Low** | `#340`, `#363` | Merged into `next` | **Test gaps** | `#363` raised read caps to 200/200/200/2000 without raising test counts (`100`/`100`/`80`/`2`), making cap assertions vacuous; `ViewPretend = -50` is vacuous; `Remember()` is untested. |
| **Low** | `#336` | Closed (in `#363`) | **Original broke; fixed in `#363`** | Original `#336` clamped OOB `owner`/`surfer` to last element and capped bags at 32 / `TwistValue` at `1e6`; `#363` fixed all four. Minor remaining gap: `fighters` array has no iteration cap. |
| **Low** | `#377` | Merged into `next` | **Holds with minor edge** | Preserves stronger `Brittle`, `ShatterShare`, `Burn`, `WetUntil`; minor edge at `TowerActor.cpp:1045`: equal-DPS (`Hot == S.Burn`) overwrites `BurnUntil` instead of taking `Max`, which can shorten an equal-DPS longer burn. |
| **Low** | `#357`, `#360` | Closed / Merged (`#363`) | **Docs inaccuracies** | `#357`: misdescribes PR #325 as O(1) head-index pop, lists closed PRs `#343-#345`, wrong function/line refs, false claim `Robbed` survives `SendHome`. `#360`: wrong class `ASoftSpots`, drifted line numbers, false claim `AArsenal::Floors` is not cleared across level changes. |
| **Low** | `#401` | Merged into `next` | **Holds (minor conflict marker)** | Accurate report & scenario across all 8 maps; left a stray `||||||| 458b2bd2` marker in `docs/README.md`. |
| **Pass** | `#334`, `#346`, `#347`, `#348`, `#351`, `#366`, `#370`, `#374`, `#376`, `#378`, `#395`, `#399` | Merged / Closed | **Holds** | Verified by code review and/or harness builds and tests (details and minor notes below). |

---

## Detailed findings (worst first)

### 1. PR #365 (`perf-hot-paths`, merged into `next`) — `FRouteFinder::Find` silently corrupts A* after grid grows

- **File & line:** `Game/Source/WipeoutBuggy/RouteFinder.cpp:58-72` (lines `316-330` in PR #365 diff).
- **What goes wrong:** `FRouteFinder::Find` keeps a `thread_local FScratch Scratch;` with `Seen` and `Block` generation arrays. When a search runs on a grid larger than any previous search on that thread (`Scratch.Seen.Num() < NumCells`, e.g., switching from a smaller map like `Coast` to a larger map like `Dam`/`Corn`/`Airport`), it executes:
  ```cpp
  if (Scratch.Seen.Num() < NumCells)
  {
      Scratch.Cost.SetNumUninitialized(NumCells);
      Scratch.Before.SetNumUninitialized(NumCells);
      Scratch.Seen.SetNumZeroed(NumCells);
      Scratch.Block.SetNumZeroed(NumCells);
      Scratch.Gen = 0;
  }
  if (++Scratch.Gen == 0) { ... }
  ```
  `SetNumZeroed(NumCells)` only zeroes newly appended elements `[OldNum..NumCells-1]`; indices `[0..OldNum-1]` retain `1` from the first search. Resetting `Scratch.Gen = 0` followed by `++Scratch.Gen` sets `Gen = 1` without triggering the `== 0` `Memzero`. Every cell `J < OldNum` that had `Seen[J] == 1` is treated as already visited with stale `Cost[J]` (including `0.0f` for the old `Start` cell, making it un-relaxable) and stale `Before[J]` (which can even form a parent cycle in `for (int32 I = Best; I != INDEX_NONE; I = BeforePtr[I])`), and every cell with `Block[J] == 1` gets a phantom `+12.f` penalty.
- **Proven live reproducer:** Standalone C++ test linked directly against `Game/Source/WipeoutBuggy/RouteFinder.cpp` with flat `Z = 0` ground:
  1. `Small.Measure` (`10x10 = 100` cells) -> `Small.Find((150, 150) -> (2850, 2850), Blocked={(1500,1500)})` -> succeeds (`len=13, end=(2850,2850)`).
  2. `Big.Measure` (`20x20 = 400` cells) -> `Big.Find((5850, 150) -> (150, 150), Blocked={})` on completely flat, unblocked ground -> **FAILS**:
     - Observed Call #1 (`Gen=1`): `len=20 start=(5850,150) end=(150,1350)` (**12 m off-target**; never reached `(150, 150)`).
     - Observed Call #2 (exact same inputs, `Gen=2`): `len=20 start=(5850,150) end=(150,150)`.
- **Other PR #365 components:** Built `review/pr-365` (`7d1f5a03`), passed `node sim/check-data.mjs`, and ran a 4-variant multi-map (`Coast` and `Dam`), 30/60/120 FPS, empty (0 towers/0 enemies) and huge (650 surfers with `MaxVolume 6/2`, `GiantFan 6/2`, `LightningTower 6/2`, `Freezer 6/2`, `WaterCannon 2/6`) scenario — all 4 completed with 0 crashes.

### 2. PR #341 & PR #363 (merged into `next`) — Towed Gnorman becomes invisible

- **File & line:** `Game/Source/WipeoutBuggy/FindsGnorman.cpp:190-197`; `Game/Source/WipeoutBuggy/TowTower.cpp:74-76, 118-135`.
- **What goes wrong:** Skipping `TActorIterator<ATowerActor>` when `!Round->IsBuilding()` misses the standalone preview actor `P` (`Index == INDEX_NONE`, not in `Round->AllTowers()`) spawned by `FTow` while `Mine->Tow()` hides the real tower inside `AllTowers()`. Because Gnorman has no static meshes of his own and is drawn solely by `AFinds::DrawGnorman`, hooking Gnorman with the Tow Truck makes him disappear while towed.
- **Note:** Original PR `#341` also broke multi-boss determinism by `break`ing on the first boss in unsorted `BossIndices()`; `#363` fixed that part with `(!Boss || &S < Boss)` but kept the `!Round->IsBuilding()` bug. Code-verified (visual draw path).

### 3. PR #367 (merged into `next`) — `ALootField::Drop()` and `PlanWave()` omit `KeepTime()`

- **File & line:** `Game/Source/WipeoutBuggy/LootField.cpp:82-95` (`PlanWave`), `LootField.cpp:124-137` (`Drop`), `LootField.cpp:160-173` (`KeepTime`).
- **What goes wrong:** `KeepTime()` shifts every chest's `Born`/`Until` and every `Plan[i].At` backward by `Back = TimeBefore - Now()` when `Crowd->Clear()` resets `Now()` to `0`. Neither `Drop()` nor `PlanWave()` calls `KeepTime()` first. If `TimeBefore` is > 76 s (e.g. `85 s`), `Crowd->Clear()` resets `Now()` to `0`, and `Drop()` / `PlanWave(3)` run before the next `Advance()`/`Draw()`, the next `KeepTime()` subtracts `85 s` from the brand-new chest and brand-new wave plan.
- **Proven live reproducer (on `origin/next` `458b2bd2`):**
  1. Open `Coast`, advance crowd clock + `Loot->Advance(0.05f)` to `85.0 s`.
  2. Call `Crowd->Clear()` (`Clock 85.0 -> 0.0`), then `Loot->Drop(...)` and `Loot->PlanWave(3)`.
  3. Advance 2 ticks (`0.016 s`):
     - Observed: `Clock 85.0->0.0 | Boxes 1->4 | Seen 1->4 | Missed 0->1 | Chest0 bLeaving=1 Born=-85.0 Until=0.0`.
     - The brand-new chest expired immediately (`bLeaving=1`, `Missed` incremented) and all 3 planned wave chests dropped simultaneously on frame 1.

### 4. PR #364 (merged into `next`) — `DanceFloor` 0.5 s post-cast window still fires The Drop after drop/toggle-off

- **File & line:** `Game/Source/WipeoutBuggy/WeaponDanceFloor.cpp:48-60, 197-205`.
- **What goes wrong:** At `Age >= BuildSeconds() - Hits` (`t = 11.5 s`, 0.5 s before landing), `TheDrop()` sets `bCast = true` and pushes a `bBig = true` fish into `Fish`. If `DanceFloor` is dropped or F1 `Merge effects / All merge effects = 0` is toggled during the 0.5 s window (`t in [11.5, 12.0)`), line 200 resets `Build = -1.0; bCast = false; NextDrop = -1.0;` without removing the `bBig` fish from `Fish`. `Move(Dt)` immediately advances that fish to `B.T >= Hits` (`0.5 s`) and sets `FTheDrop::bNow = true`, firing every weapon and tower after swap-out or toggle-off.
- **Proven live reproducer (on `origin/next` `458b2bd2`, also added in `harness/scenarios/second-reader-repros.txt`):**
  - `Coast`, Medium, wave 6, `player: idle`, `place: -115 -33 0`, `seed: 1`, `seconds: 15`, `weapon: DanceFloor 1`, `tower: WaterCannon 0/0 on square 7`, `SurferNoodles.Health = 50000`:
    - `DanceFloor_Drop_At_10s` (before `bCast`): `33,071` dmg, `WaterCannon 1.0`, `car lost 18`.
    - `DanceFloor_Drop_At_11.7s` (during 0.5 s post-cast window): **`50,855` dmg, `WaterCannon 1.1`, `car lost 13`** — identical to `DanceFloor_Kept_On` (`50,855` dmg, `WaterCannon 1.1`, `car lost 13`).
    - `DanceFloor_Off_At_11.7s` (`f1: Merge effects / All merge effects = 0`): **`50,855` dmg** — identical to `DanceFloor_Kept_On`.

### 5. PR #338 & PR #363 (merged into `next`) — `UTunePanel` valid `CamFov` corruption, `{}` fallback block, dangling `ChoiceCounts`

- **File & line:** `Game/Source/WipeoutBuggy/TunePanel.cpp` (`Initialize`, `Load`, `Save`, `Choice`, `Switch`, `Deinitialize`).
- **Proven live failures (compiled harness probe on `review/pr-363` `3ec6a571`):**
  1. **`CamFov` valid-save corruption:** `Initialize()` captures `TuningBounds["CamFov"] = [50, 120]` while `FGameSettings::Live.Fov == 0`. With Settings FOV = `110` (`+20`), setting F1 `CamFov = 50` saves raw `30`. On reload, `30` is clamped to `[50, 120]` and shifted by `+20`, corrupting the saved setting to `raw = 70.0` (`90.0` deg).
     - Observed: `CamFov raw=30 (50 deg with +20 Settings FOV) corrupted on reload to raw=70.000000 (90.000000 deg)`.
  2. **Empty `{}` blocks `.copy` fallback:** Writing `{}` to `DrivingTune.json` with a valid `.copy` prevents fallback to `.copy`:
     - Observed: `empty {} in DrivingTune.json blocked .copy fallback (got ViewPretend=0.000000)`.
  3. **PR #363-specific bugs (code-verified):** (a) File-static `ChoiceCounts` captures raw `UTunePanel* Me` (`BuildRules.cpp:149`) and is never cleared in `Deinitialize()`; (b) unconditional lambda wrapper around `Set` in `Choice()`/`Switch()` wraps empty `Set` into non-empty; (c) dynamic empty `Options()` falls through to `[-1e9, 1e9]`.
  - Original PR `#338` also clamped inside `L.Set`, breaking `Reset()` for defaults outside slider bounds (`#363` fixed that).

### 6. PR #335 & PR #363 (merged into `next`) — `RoundSave` corrupt `CashIn()` poisons `Profile` and awards 18,000 pts

- **File & line:** `Game/Source/WipeoutBuggy/RoundSave.cpp:182-184` (`Cleared`/`Line`), `RoundSave.cpp:491` (`merges` `Whole`), `RoundSave.cpp` (`CashIn`).
- **Proven live failure (compiled harness probe on `review/pr-363` `3ec6a571`):**
  - Writing a corrupt non-endless save with `"result": {"waves": 1000, "cleared": 1000}` passes `CashIn()`, awards **18,000 points**, and permanently sets `Profile` `Best.Of = 1000` (blocking normal 30-wave best-wave updates).
  - Observed: `corrupt non-endless waves=1000 poisoned Profile Best.Of=1000 and awarded 18000 pts`.
- **Additional code-verified issues:**
  - `RoundSave.cpp:491`: `Whole(Pair, TEXT("one"), Here.Num())` uses `Least = 0, Or = 0`, so negative or missing `"one"`/`"two"` indices (e.g. `{"one": -5, "two": 1}`) clamp to `0` and trigger a spurious merge with tower `0`.
  - `Cleared()` / `Line()` still cap extra waves at `100000000` instead of `MostExtra`.
  - Original PR `#335` also set caps too low (`64` towers, `32` chests, `8` signs, `256` queue, `100` extra waves), silently dropping valid towers 65+ without XP refund (`#363` raised them to `200`/`200`/`200`/`2000`/`10000`).

### 7. PR #332 & PR #363 (merged into `next`) — `FSafeFile` stale `.new` hijacks newer `.copy`

- **File & line:** `Game/Source/WipeoutBuggy/SafeFile.cpp`.
- **Proven live failure (compiled harness probe on `review/pr-363` `3ec6a571`):**
  1. Write valid version `1` into `.new`, then write valid version `2` into `Main` and `.copy`.
  2. Load `Main` (`Good`, gets `val=2`) — the stale `.new` is left on disk.
  3. Truncate `Main` and reload — `FSafeFile` prefers stale `.new` over newer `.copy`:
     - Observed: `stale .new hijacked .copy: got val=1.000000 instead of 2`.
- **Additional code-verified issues:** Healing `Copy`/`Move` lacks read-back/cleanup, and setting `bMainGood = true` on `Backup` recovery causes `UProfile::Initialize()`'s immediate `Save()` to overwrite `.previous`.

### 8. PR #329 & PR #363 (merged into `next`) — `AWildlife::StartOver()` locks out pawn refresh

- **File & line:** `Game/Source/WipeoutBuggy/Wildlife.cpp:127-133, 774-779`.
- **What goes wrong:** `AWildlife::StartOver()` (F1 -> Wildlife -> "New animals") resets `Time = 0.f` without resetting `PawnRefreshAt` (or `CachedPawns`). In Unreal (where `bArt == true`), after running for `T` seconds (`PawnRefreshAt = T + 0.5f`), calling `StartOver()` locks out `if (Time >= PawnRefreshAt)` for `T + 0.5` seconds so wildlife stop noticing newly spawned or swapped pawns. (Code-verified; headless harness has no `wildlife.json` so `AWildlife::Tick` returns early on `if (!bArt) return;`.)

### 9. PR #337 & PR #363 (merged into `next`) — `FGameSettings` oversized keybind allows keybind collision

- **File & line:** `Game/Source/WipeoutBuggy/GameSettings.cpp`.
- **Proven live failure (compiled harness probe on `review/pr-363` `3ec6a571`):**
  - Setting `"Boost, keyboard"` to a 1500-char oversized string causes the key to be skipped without recording it in `Unknown`, allowing another action (`Drift`) to bind `Boost`'s default `LeftShift` without conflict resolution:
    - Observed: `keybind collision: Boost=LeftShift Drift=LeftShift`.

### 10. PR #388 (`fix-fps-races`, **open**) — Holds on 60 vs. 120 FPS solo; 30 FPS double-step and start-hold caveats

- **What was tested:** Built `review/pr-388` (`4878177f` built and run; re-inspected updated `d296de7b` diff which added `DrawItems`/`DrawBridges`), passed `node sim/check-data.mjs`, ran 24 adversarial races across `SaltRush` and `PipeDream` at **30, 60, and 120 FPS** (`seed: 42`, `rivals: 0` solo, `rivals: 7` with `good`/`careful`, and `player: none`).
- **Measured results:**
  - `SaltRush` solo (`rivals: 0`): **60 FPS `106.8 s`**, **120 FPS `106.8 s`** (exact match), **30 FPS `107.6 s`** (`+0.8 s`).
  - `PipeDream` solo (`rivals: 0`): **60 FPS `120.5 s`**, **120 FPS `120.5 s`** (exact match), **30 FPS `120.7 s`** (`+0.2 s`).
  - `SaltRush` 7 rivals (`good`): 30 FPS `111.2 s` (2/2 won), 60 FPS `109.3 s` (2/2 won), 120 FPS `115.2 s` (0/2 won, place 2.0 — collision divergence noted by author).
- **Caveats / defects found (`RaceDirector.cpp:93-153`):**
  1. `StepRace(float Step)` calls `LatchInput()` / `LatchAutoInput()` (`lines 110-114`) **before** `Phase == Count && Clock >= 0.f` clears `bHold = false` (`line 116`) and **before** `Drive(Step)` computes new inputs (`line 148`). This delays race-start release by 1 tick (`16.7 ms`), and at **30 FPS** (where the `while` loop executes `StepRace` twice in one render frame with zero physics substeps between Pass 1 and Pass 2), Pass 2 overwrites Pass 1's latched `Shared` input before physics reads it and runs `Drive`/`Watch`/`Rank` twice on identical stale car positions.
  2. `PlayerKeys(Dt)` (`line 93`) runs once per render frame outside `StepRace`, so human flying-start `GasAge` integrates on render `Dt` while `Clock` steps on quantized 60 Hz `StepRace`.

### 11. PR #400 (`fix/bosses-and-finale-bugs`, merged into `next`) — Holds with `LoadField` wrong-tower fallback caveat

- **What was tested:** Built `review/pr-400` (`0f380faf`), passed `node sim/check-data.mjs`, passed `python3 harness/harness.py saves` (**37/37**), and ran a 4-case multi-map 30/60/120 FPS scenario (`Dam` Wave 30 at 30 & 120 FPS, `Moon` Wave 30 with `LifeguardPost 6/2`, `Coast` 2-boss `SurfVan` + `KiteCaptain` with `LifeguardPost 6/2` at 30 FPS) — all 4 completed with 0 crashes.
- **Caveat (`Game/Source/WipeoutBuggy/FreshBosses.cpp:886-906`):** `LoadField()` resolves hushed towers by `"square"`, then `(x, y)`, and then unconditionally runs `if (!W) W = Round->Tower(Index);`. If a save recorded `"square"`/`x`/`y` for a tower that was subsequently removed or failed to restore, the unconditional index fallback silently attaches the hush timer to whatever other tower now occupies that `Index`. The fallback should only run when neither `"square"` nor `"x"`/`"y"` was present (legacy saves).

### 12. PR #398 (`save-and-continue`, **open**) — Holds with minor RNG & README caveats

- **What was tested:** Built `review/pr-398` (`62b2a87b`), passed `node sim/check-data.mjs`, passed `python3 harness/harness.py saves` (**44/44**, including all 7 new `continue_*` regression tests).
- **Caveats:**
  1. `Game/Source/WipeoutBuggy/RoundSave.cpp:789-795` (`PutMoment`): saves and restores `R.Dice` and `R.Chests->Dice` across `R.StartWave()`, but does not save/restore `R.Surfers->Dice` or `ASurprises::Dice` if `StartWave()` consumes from them.
  2. `docs/README.md:172` retains a leftover `||||||| 10af01e5` diff3 merge conflict marker from `next`.

### 13. PR #402 (`harness-uneven-frames`, merged into `next`) — Holds with validation and `unclamped` physics caveats

- **What was tested:** Built `review/pr-402` (`6196c851`), passed `node sim/check-data.mjs`, ran `harness/scenarios/first-look.txt -n 1 --frames "jitter 8-25, spike 50-250 every 4, pause 3 at 15"` (Easy/Medium/Hard all 1/1 won, 0 broken), and tested edge inputs against `scenario.check_frames()`.
- **Caveats:**
  1. `harness/engine/Engine.cpp:312`: unconditionally caps `PhysicsLeft_ += FMath::Min(Dt, 0.05);` even when `frames: unclamped` is requested or when running below 20 FPS, desyncing physics elapsed time from `W->TimeSeconds`.
  2. `harness/scenario.py:341-346` vs. `harness/FrameClock.h:128-159`: `check_frames()` accepts `spike 100 every 0` and `pause 0 at 5` (silently ignored in `FrameClock.h` because `Period > 0` / `Dur > 0` fails), and accepts `jitter 0-0` (which `FrameClock.h:128` clamps to `0.5 ms` = **2000 FPS**). Direct `HARNESS_FRAMES="garbage"` is also silently ignored as `steady`.

### 14. PR #372 (`fix/faster-firing-weapons`, merged into `next`) — Earlier revision failed 30 FPS Flamingo; updated revision holds with caveats

- **What was tested:**
  - **Initial revision (`e7e25fff`):** Built, ran `faster-firing-weapons.txt`, `check-data.mjs`, plus 11-case adversarial (30/60/120 FPS, `Interval = 0` & `0.05`, `Redwater` empty, `Dam` 400 surfers, F1 toggle off) and 24-round 30/60/120 FPS comparison on unmodified L5 `InflatableFlamingo` + `FasterFiring 3`:
    - **Before PR #372 (`FasterTrails=0`):** 30 FPS `22,312`, 60 FPS `22,444`, 120 FPS `22,838` (2.4% spread).
    - **Revision `e7e25fff` (`Pace = 160 * Sqrt(1/Interval) * RateNow()`):** 30 FPS **`44,625`** vs 60 FPS **`68,381`** vs 120 FPS **`71,400`** (**-37.5% damage loss at 30 FPS** due to `430 cm`/frame orbit step tunneling past surfers); at `Interval = 0.05` (`600 deg/s` cap): 30 FPS **`36,750`** vs 60 FPS **`77,700`** vs 120 FPS **`88,200`** (**-58.3% at 30 FPS**).
  - **Updated revision (`b17e8958`, merged):** Rebuilt and re-ran the same 24-round 30/60/120 FPS test after the author removed `Sqrt(1/Interval)` from `MoveBirds`:
    - Normal L5 `InflatableFlamingo` + `FasterFiring 3`: 30 FPS `39,244`, 60 FPS `36,750`, 120 FPS `36,750` — **now holds cleanly** on normal builds.
- **Remaining caveats (`ArsenalWeapons.cpp:781-799, 1147-1186`):** `MoveBirds` still uses single-point overlap without arc sweeping (so pushing `RateNow()` to the `600 deg/s` cap via F1 rate slider still tunnels at 30 FPS), and `FireTrail` `Step = 0.08f` still quantizes differently at 30 vs. 120 FPS under extreme `Interval = 0.05` + `FasterFiring 3` (`259,890` vs `720,166` in moving-driver test).

### 15. PR #349 & PR #363 (merged into `next`) — Unthrottled `> 512` prune scans in `CornTrick` and `ToppsAct`

- **File & line:** `Game/Source/WipeoutBuggy/CornTrick.cpp:102-104`, `Game/Source/WipeoutBuggy/ToppsAct.cpp:95`.
- **What goes wrong:** Correctness holds (tested across 650-surfer stress rounds on `Corn` and `Coast`), but when > 512 **living** surfers are simultaneously in the set, the `if (Set.Num() > 512)` prune runs on **every surfer** in `CornTrick::Way()` and **every tower tick** in `ToppsAct::Think()`, removing 0 entries each time (O(N^2) per tick in `CornTrick::Way()`).

### 16. PR #375 (`claude/project-thread-dcy3mv`, merged into `next`) — `count.py lost` blames wave 1 on car-only losses

- **File & line:** `harness/count.py:138`.
- **Proven live reproducer:** Running `python3 harness/count.py lost` on a `.jsonl` containing a car-only loss (`result: "car wrecked"`, `wave: 12`, `lost: [[0.0, 10, 5, 10, 10]] * 12`):
  - Observed: `the wave that cost the tank most: 1 (1 times)` even though the tank lost `0.0` in every wave. Empty `.jsonl` and all-won `.jsonl` exited `0` cleanly.

### 17. Remaining PRs audited (`#334, #336, #339, #340, #346–#348, #351, #357, #360, #366, #370, #374, #376–#378, #395, #399, #401`)

- **PR #336 (`Handbag.cpp`, closed/bundled into `#363`):** Original PR #336 clamped OOB `owner`/`surfer` to the last tower/surfer instead of none, capped bags at 32 (dropping healthy bags), and capped `TwistValue` at `1e6`. `#363` fixed all four (`200` bags, `1000000` upper bound failing `IsValidIndex`, `[-1e9, 1e9]`). Minor remaining gap: `fighters` array has no iteration cap.
- **PR #339 (`RaceDirector.cpp`, merged via `#363`):** **Holds with minor gap.** Confirmed live: `Remember(75.5)`, invalid rejections (`NaN`/`Inf`/`-5`/`0`/`86401`), and 400-digit `+Inf` `.copy.txt` fallback all pass; `BestOn` does not heal corrupt `Coast.txt` (`len=400`), and failed `Move()` leaks `.new.txt`.
- **PR #340 (`harness/Saves.cpp`, merged via `#363`):** **Test gaps.** `#363` raised caps to `200`/`200`/`200`/`2000` without raising test inputs (`100`/`100`/`80`/`2`), making cap assertions vacuous; `ViewPretend = -50` is vacuous (`DriversViewPage.cpp:67` already turns `<1` into `-1.f`); `Remember()` is untested.
- **PR #377 (`fix/effect-overwrites`, merged into `next`):** **Holds with minor edge.** Preserves stronger `Brittle`, `ShatterShare`, `Burn`, `WetUntil`. Minor edge at `TowerActor.cpp:1045`: `Hot >= S.Burn` overwrites `S.BurnUntil = HitNow + Stat("BurnSeconds")` even when `Hot == S.Burn` and the existing `BurnUntil` is longer; using `FMath::Max` on equal DPS avoids shortening burn.
- **PR #357 (`docs/findings/endless-long.md`, closed/bundled) & PR #360 (`docs/findings/hitches.md`, merged via `#363`):** **Docs inaccuracies.**
  - `#357`: misdescribes merged PR `#325` as O(1) head-index pop (`RoundGame.cpp:522-532` still uses `RemoveAt(0, Popped)`), lists closed PRs `#343/#344/#345`, wrong line numbers (`Crowd.cpp:1376-1382` vs `1422-1428`), wrong function name (`OnHit` vs `SurferHurt`), and false claim that `Robbed` survives `RoundClock::SendHome` (`Crowd.Clear()` resets `Robbed`).
  - `#360`: wrong class name (`ASoftSpots` vs `USoftSpots`), drifted line numbers (`Crowd.cpp:852` vs `861`, `RoundGame.cpp:345` vs `346`, `RoundScreens.cpp:1312-1330` vs `1331-1332`, `BuggyPawn.cpp:1087-1130` vs `1089-1135`), false claim `AArsenal::Floors` is not cleared across level changes (it is a non-static `AActor` member), and classifies `#329`/`#341` as zero-behavior-change despite their bugs above.
- **PR #401 (`docs/findings/surprises-and-bosses.md`, merged into `next`):** **Holds** (clean multi-map audit + scenario; left a stray `||||||| 458b2bd2` marker in `docs/README.md`).
- **PR #334 (`Profile.cpp`), PR #346 (`CrowdLookups.h` — live-tested empty, `+-1e7f`, deliberate shelf collisions, grow/shrink/grow), PR #347 (`WeaponSunscreen.cpp`, minor unthrottled `>500` scan during 0.5 s cooldown), PR #348 (`AirportTrick.cpp`), PR #351 (`ArsenalWeapons.cpp`, `ChainRings.{h,cpp}`):** **Hold.** Built and tested inside `#363` (37/37 `saves` + 10-case multi-map 30/120 FPS 650-surfer stress test across all 8 maps).
- **PR #366 (`SpeedSwitches.cpp`, `docs/how-to-run.md`, merged into `next`):** **Holds** (verified both new CVars `r.VRS.NaniteEmitGBuffer` and `r.Nanite.Streaming.GPURequestsBufferMinSize`, all 7 switch keys/choice indices/save keys; GPU visuals not testable in headless harness).
- **PR #370 (`docs/findings/races.md`), PR #374 (`docs/findings/sanitizers.md`), PR #376 (`fix/motorcycle-delivery`), PR #378 (`fix/area-and-count`), PR #395 (`docs/findings/cars-and-drivers.md`):** **Hold** (code/citation verified against `origin/next`; PR #376 `FNewCars::Reset()` clears `M.Delivered` via `FMemory()`, PR #378 `SendOut` keeps `D.Seat in {0, 1}` for any `Many`).
- **PR #399 (`claude/project-thread-r4qnw5`, merged into `next`):** **Holds** (built cleanly in harness + `check-data.mjs` pass; 2-file Linux warning/compile fix).

---

## What was tested and what was not tested

- **Tested (headless Linux C++ harness + standalone probes):**
  - Built and ran `node sim/check-data.mjs` on `review/pr-363` (`3ec6a571`), `review/pr-365` (`7d1f5a03`), `review/pr-372` (both `e7e25fff` and updated `b17e8958`), `review/pr-388` (`4878177f`), `review/pr-398` (`62b2a87b`), `review/pr-399` (`b0da7f1d`), `review/pr-400` (`0f380faf`), `review/pr-402` (`6196c851`), and `origin/next` (`458b2bd2`).
  - `python3 harness/harness.py saves` on `#363` (37/37), `#398` (44/44), `#400` (37/37).
  - Multi-map 30/60/120 FPS + empty/huge adversarial scenarios across all 8 defense maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`) and 2 exported race tracks (`SaltRush`, `PipeDream`).
  - Compiled C++ adversarial reproducers for `#332`, `#335`, `#337`, `#338`, `#339`, `#346`, `#365` (`RouteFinder.cpp`), `#367` (`LootField.cpp`), plus live harness scenarios for `#364` (`WeaponDanceFloor.cpp`), `#372`, `#388`, `#402`, and Python edge-case test for `#375`.
  - Seeded scenario `harness/scenarios/second-reader-repros.txt` verified on `origin/next`.
- **Not tested:**
  - Unreal Engine Editor / Windows MSVC build, GPU rendering (`PR #366` Nanite/VRS/water/bloom switches), live Slate F1 UI, and `AWildlife::Tick` with real `wildlife.json` (`PR #329`).
  - Race tracks `DownTheDrain`, `AbandonShip`, `ShortCut`, `FinalBoardingCall`, `BlackRun` on `#388` (not exported in `harness/maps/`; `SaltRush` and `PipeDream` were run).
  - Updated `#388` (`d296de7b`) visual interpolation (`DrawItems`/`DrawBridges`) was code-reviewed only (logic tested on `4878177f`).
  - Standalone builds of `#376` and `#378` (code-reviewed; merged into `next` before standalone build turn).
  - Newly opened PRs `#403`–`#415` (`fix/merge-tsunami-pinball`, `test-uncovered-scenarios`, `fix/random-player-findings`, `docs/tires-soft-ground-proposal`, `fix-uneven-step`, `claude/project-thread-dcy3mv` #412, `test-mechanics-suite`, `docs/findings-progress`, `docs-untested-code-audit`), which opened after the audit cutoff.
