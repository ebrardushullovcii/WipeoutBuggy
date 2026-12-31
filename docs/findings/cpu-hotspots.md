# Processor-time hotspots

## 31 December 2026 · Wave 30 on Coast, Dam and Ship

For a baseline, build #861 on top of #843. Use the commands under [One slow step](../harness.md#one-slow-step-in-a-late-fight). Two seeds per map, 35 upgraded towers, six weapons with Ghost Cars, 1,033 to 1,074 live surfers at peak. This is a deliberately crowded custom wave. There were 10,626 steps in combat. The other steps include the lead-in. Across the six rounds, 17,832 sampled state hashes and the other result fields matched after each retained change, excluding only elapsed time.

**What stood out.** Sampling stacks first pointed to static collision queries. Whole-step and per-tower counts then separated several different problems. On Coast the Hermit Crab's route search alone used 131.5 million instructions on a single step. Most world steps in combat took about a tenth that much. On the Dam the largest spikes were the worker that rebuilds paths as water drops, which runs synchronously in the harness. The first merge had a separate one-time animation read, measured in [Loading](../loading.md#a-first-tower-merge-and-the-end-of-a-round).

Apple Silicon process instructions in millions. Each row uses the highest **combat** step across both seeds. The last column also includes the loading, height and crowd-grid changes. Counts include the harness physics implementation and can vary slightly with system load.

| Map | Before | Gate lookup | Then Hermit Crab | Final |
|---|---:|---:|---:|---:|
| Coast | 151.0 | 148.2 | 135.8 | 135.3 |
| Dam | 152.4 | 152.2 | 103.7 | 103.7 |
| Ship | 210.4 | 210.5 | 184.7 | 186.4 |

The gate search now expands around the desired point with the same row-order tie break. It also drops an unused copy of up to 1 MiB of distances per rebuild. A separate comparison of every gate coordinate and distance on the 13 grid layouts (five Dam water levels, two Airport layouts and six other maps) matched. Loading and building them took 4.59 → 4.04 billion instructions, down 12%. Across both Dam starts the most expensive setup step fell from 557 to 505 million. Precomputing every edge had no advantage and used more memory, so it stayed out.

For a crab looking for a route, an empty larger box can prove several smaller wall checks are clear. The heights and the search order are unchanged. A positive overlap still needs the original test. The gains were concentrated in occasional long searches. Testing an earlier exit for target selection and a different Max Volume cache didn't give a clear overall win, so neither shipped.

For ground queries, walkers can reuse a cached four-corner result. Weapon floor samples stop at two equal nonzero heights when the third cannot change the median or cache contents. The paired run immediately before and after this change averaged 15.44 → 14.90 million instructions per combat step. The crowd grid now reuses its count array as a write cursor without changing the order in each cell. A focused 3,000-fill test at 1,000 entries, omitting every 17th and looking in one cell per fill, took 169.2 → 157.0 million instructions for the 3 m grid and 135.8 → 132.7 million for the 12 m grid. This saves 10 KiB of scratch space for that pair at 1,000 entries.

**All changes together** brought the mean combat step from 15.23 to 14.91 million instructions (2.1% less) and p99 from 25.15 to 24.36 million (3.1% less). The worst single combat step went from 210.4 to 186.4 million (11.4% less). The six wave starts, six boss arrivals and nine chest openings peaked at 21.0 → 21.7, 28.0 → 27.1 and 19.0 → 17.8 million respectively. Those are whole steps with other work going on as well. There is no clear gain on wave starts. The Dam still has periodic work during the water change. Its combat p99 stayed near 61 million.

These numbers cannot predict Windows FPS. On a four-core machine use the packaged Development game with `WipeoutBuggy.exe -SpeedTest=crowd_1000+late_coast+late_dam+late_ship -SpeedSeconds=30 -SpeedWarmup=10 -SpeedTag=weak-cpu -nosound -RenderOffscreen`. The first scene uses 1,000 surfers and 45 towers on Redwater. The late scenes use 600 surfers and 35 towers with each map’s event. Check the game thread, worker time and the long frames. Run the [memory checks](../other-computers.md#a-friend-with-8-gb-of-ram-and-4-gb-on-the-card) separately.

## Earlier measurements on Coast (heavy fights, late waves, endless)

Measured on Linux in the C++ game harness (`harness/build/play`) using `perf` sampling and `perf stat -e task-clock:u`. The earlier tests ran on `Coast`; other maps, races, and endless waves 30–60 are profiled separately.

All delivered code optimizations preserve exact simulation results seed for seed: every seed's harness JSON output was compared recursively before and after (ignoring only wall-clock `took` and `rule broken` wall-clock timestamps).

---

## 1. How to repeat the measurements

### Build the harness with frame pointers (for `perf` call graphs)

```bash
python3 harness/harness.py build
```

If you want full DWARF/frame-pointer call stacks with `perf record --call-graph fp`, build once with `-fno-omit-frame-pointer` (use the normal `harness.py build` for clean `perf stat` timings):

```bash
make -C harness clean OUT=build
make -C harness OUT=build GAME="$PWD/Game/Source/WipeoutBuggy" CXXFLAGS='-O2 -fno-omit-frame-pointer -g' -j4
```

### Heavy 700-surfer / 35-tower scenario (`heavy-700-35.txt`)

Save the following scenario (runs Wave 15 Hard on `Coast`, reaching up to ~894 surfers alive against 35 upgraded towers):

```text
name: Heavy fight 700 surfers 35 towers
map: Coast
difficulty: Hard
waves: 15-15
seconds: 75
xp: 5000
set: rules.MostEnemiesAlive.Value = 750
set: enemies.Surfer.Health = *6
set: enemies.SurferNoodles.Health = *4
set: enemies.SurferKitchen.Health = *3
set: enemies.CarHunter.Health = *4
set: enemies.TowerBreaker.Health = *3
set: enemies.KiteSurfer.Health = *4
set: enemies.CrowdCarrier.Health = *3
tower: WaterCannon 6/2 on square 1
tower: Freezer 6/2 on square 2
tower: GiantFan 6/2 on square 3
tower: LightningTower 6/2 on square 4
tower: Decoy 6/2 on square 5
tower: Whirlpool 6/2 on square 6
tower: Bank 6/2 on square 7
tower: Lighthouse 6/2 on square 8
tower: LifeguardPost 6/2 on square 9
tower: MaxVolume 6/2 on square 10
tower: UrchinNursery 6/2 on square 11
tower: HermitCrab 6/2 on square 12
tower: ShirtCannon 6/2 on square 13
tower: Signpost 6/2 on square 14
tower: WaterCannon 2/6 on square 15
tower: Freezer 2/6 on square 16
tower: GiantFan 2/6 on square 17
tower: LightningTower 2/6 on square 18
tower: Decoy 2/6 on square 19
tower: Whirlpool 2/6 on square 20
tower: Bank 2/6 on square 21
tower: Lighthouse 2/6 on square 22
tower: LifeguardPost 2/6 on square 23
tower: MaxVolume 2/6 on square 24
tower: UrchinNursery 2/6 on square 25
tower: HermitCrab 2/6 on square 26
tower: ShirtCannon 2/6 on square 27
tower: Signpost 2/6 on square 28
tower: WaterCannon 6/2 on square 29
tower: Freezer 6/2 on square 30
tower: GiantFan 6/2 on square 31
tower: LightningTower 6/2 on square 32
tower: Whirlpool 6/2 on square 33
tower: Lighthouse 6/2 on square 34
tower: MaxVolume 6/2 on square 35
weapon: Tsunami 5
weapon: Pinball 5
weapon: StormGrid 5
weapon: SharkPack 5
weapon: MeteorLanding 5
weapon: LaserHeadlights 5
effect: MoreAtOnce 3
effect: BiggerArea 3
effect: FasterFiring 3
effect: LongerLasting 3
effect: Bounce 3
effect: ChainReaction 3
wave 15: 400 Surfer in groups of 40 on road 1 from 0 over 20
wave 15: 400 Surfer in groups of 40 on road 2 from 0 over 20
wave 15: 350 SurferNoodles in groups of 35 on road 3 from 0 over 20
wave 15: 350 SurferKitchen in groups of 35 on road 4 from 0 over 20
wave 15: 120 CarHunter in groups of 20 on road 1 from 3 over 25
wave 15: 120 KiteSurfer in groups of 20 on road 2 from 3 over 25
wave 15: 80 TowerBreaker in groups of 10 on road 3 from 5 over 25
wave 15: 80 CrowdCarrier in groups of 10 on road 4 from 5 over 25
wave 15: 2 BoardGiant in groups of 1 on road 1 from 10 over 15
rounds: 1
```

### Exact `perf` commands

Record call graphs (works even under `kernel.perf_event_paranoid=2` using user-only `cpu-clock:u` and `--user-callchains`):

```bash
perf record -e cpu-clock:u -F 999 --call-graph fp --user-callchains -o perf-heavy.data -- \
  python3 harness/harness.py run heavy-700-35.txt -n 4 -j 1 --seed 1

perf record -e cpu-clock:u -F 999 --call-graph fp --user-callchains -o perf-endless.data -- \
  python3 harness/harness.py run harness/scenarios/endless.txt -n 2 -j 1 --seed 1

perf record -e cpu-clock:u -F 999 --call-graph fp --user-callchains -o perf-lastwaves.data -- \
  python3 harness/harness.py run harness/scenarios/last-waves.txt -n 4 -j 1 --seed 1
```

Inspect inclusive and self rankings for the `play` binary:

```bash
perf report -i perf-heavy.data --stdio --dsos=play --children --no-call-graph --percent-limit 0.3
perf report -i perf-heavy.data --stdio --dsos=play --no-children --no-call-graph --percent-limit 0.3
perf report -i perf-heavy.data --stdio --dsos=play --children --call-graph fractal,1.0,caller --symbol-filter="FName::FName"
```

Measure before/after user CPU time deterministically on a single worker:

```bash
perf stat -e task-clock:u -- python3 harness/harness.py run heavy-700-35.txt -n 4 -j 1 --seed 1
perf stat -e task-clock:u -- python3 harness/harness.py run harness/scenarios/endless.txt -n 2 -j 1 --seed 1
perf stat -e task-clock:u -- python3 harness/harness.py run harness/scenarios/last-waves.txt -n 4 -j 1 --seed 1
```

---

## 2. Ranked `Game/Source/WipeoutBuggy` CPU Hotspots (Baseline on `next`)

Measured before our optimizations on `origin/next` (inclusive CPU share of `play`; self share noted where relevant):

| Rank | Function / Area (`Game/Source/WipeoutBuggy`) | `endless.txt` (W1–25, up to 642 surfers / 27T) | `last-waves.txt` (W11–15 Hard) | `heavy-700-35` (W15 Hard, up to 894 surfers / 35T) | Outcome |
|---:|---|---:|---:|---:|---|
| 1 | `ACrowd::Advance` (`Crowd.cpp`, `CrowdFast.cpp`, `CrowdLookups.h`, `Crowd.h`) — `StepCrowd` (13.59% / 10.27% / 3.62%), `FillCells` (5.18% / 4.06% / 2.06%), `Gather` (1.55% / — / 3.31%), `Ground` + `FindQuad` (2.72% / 3.13% / 4.60%) | **26.83%** | **20.23%** | **15.12%** | `FillCells`/`Gather` fixed in **PR #346** (`a9879d8e`); `StepCrowd`/`Ground` reported |
| 2 | `AArsenal::SampleFloorQuad` / `AArsenal::Floor` → `UWorld::Ray_` (`Arsenal.cpp:387-490`) | 2.98% | 5.70% | **8.38%** | Reported only (see §4) |
| 3 | `AMovingWater::Tick` → `ASea::SetLevel` → `ASea::ShowShore` → `ASea::FindShore` → `Spread` (`Sea.cpp:44-54, 164-218`, `Spread` 5.61% self) | **7.16%** | — | ~2.6% | Fixed in **PR #326** (`75e0578a`) |
| 4 | Hot-path `FName("literal")` string lookups & uncached table scans (`FGameData::TowerBar`, `MaxAct`, `StormTowers`, `NewerEnemies`, `TowerActor`) | ~5.0% | ~4.1% | **~7.0%** | Fixed in **PR #365** (commits 2, 3, 5, 6, 7) |
| 5 | `ATowerActor::Animate` / `FTowerAct::Animate` / `ApplyActPoses` (`TowerActor.cpp:677, 1251`, `TowerAct.cpp`) | 1.88% | — | **5.68%** | Reported only (visual animation) |
| 6 | `FViewCull::Current(const UWorld*)` (`ViewCull.cpp:102-332`, called by `AFxField::Star`, `UPuffField::TickComponent`, `DrawWater`, `PropArt`) | ~2.5% | **3.35%** | **~4.5%** | Fixed in **PR #365** (commit 1); `CameraPlace` follow-up reported |
| 7 | `FRouteFinder::Find` (`RouteFinder.cpp:43-81`) | 0.54% | **3.07%** self | 0.41% | Fixed in **PR #365** (commit 4) |
| 8 | `UPuffField::TickComponent` (`PuffField.cpp:106-221`) | 2.47% | 2.50% | 2.24% | Partially helped by **PR #365** commit 1; rest reported |
| 9 | `FOuchAct::Always` (`OuchAct.cpp:123-155, 324-344`, 1.60% self) | — | — | 2.05% | Dominated by `C->Near` (helped by **PR #346**) |
| 10 | `FWalkGrid::FLayer::Spread` + `FWalkGrid::Left` (`WalkGrid.cpp:39`, `CrowdWalk.cpp`) | ~1.5% | ~2.1% | ~1.5% | Reported only |

**Context on harness-only (non-`Game/Source`) overhead in the same profiles:**
- `UWorld::Physics_` + `Contacts` + `SweepTri`: ~6–16% (harness collision/physics stand-in)
- `FTriMesh::Build()`: 1.48–5.30% (one-time map load per process)
- `FRound::Watch`: 0.67–1.36% (harness telemetry)

---

## 3. Pull Requests Delivered & Measured Gains

Every PR was tested with `python3 harness/harness.py build`, `node sim/check-data.mjs`, `.githooks/pre-commit`, GitHub Actions CI (`check` and `limits`), and exact seed-for-seed JSON comparison across all 10 seeds.

### PR #326 — `Sea.cpp` shoreline distance transform (Merged into `next`: `75e0578a`)
- **Link:** https://github.com/ebrardushullovcii/WipeoutBuggy/pull/326
- **File:** `Game/Source/WipeoutBuggy/Sea.cpp`
- **Fix:** Split `Spread()` into border vs bounds-check-free interior pointer loops, skipping fixed `0.f` cells (~50%) while keeping identical neighbor min order; raw pointers + hoisted scale in `FindShore()`.
- **Speedup (vs `c01e267f`, median of 2 repeats, exact match on all 10 seeds):**
  - `endless.txt` (`-n 2 -j 1 --seed 1`): **86,634.1 ms → 81,121.9 ms (+6.36% faster)**
  - `heavy-700-35` (`-n 4 -j 1 --seed 1`): **25,103.3 ms → 24,450.4 ms (+2.60% faster)**
  - `last-waves.txt` (`-n 4 -j 1 --seed 1`): **25,335.7 ms → 25,382.4 ms (-0.18%, noise; no storm tide in W11–15)**

### PR #346 — `FCrowdCells` layout, fused fill pass & `WideCells` sizing (Landed in `next`: `a9879d8e`)
- **Link:** https://github.com/ebrardushullovcii/WipeoutBuggy/pull/346
- **Files:** `Game/Source/WipeoutBuggy/CrowdLookups.h`, `Game/Source/WipeoutBuggy/Crowd.h`
- **Fix:** Pre-store `Shelf` and packed `uint64` key in `FPut`, fuse `First` prefix sum + `Next` init into one pass, unify `Where`/`Who` into `FEntry { uint64 Key; int32 Index; }` with empty-shelf early-out, and right-size `WideCells` to `FCrowdCells<1200, 256, 4>`.
- **Speedup (vs `55606675`, exact match on all 10 seeds):**
  - `last-waves.txt` (`-n 4 -j 1 --seed 1`): **26,687.1 ms → 25,126.2 ms (+5.85% faster)**
  - `heavy-700-35` (`-n 4 -j 1 --seed 1`): **24,678.9 ms → 23,370.2 ms (+5.30% faster)**
  - `endless.txt` (`-n 2 -j 1 --seed 1`): **85,857.3 ms → 84,329.8 ms (+1.78% faster)**

### PR #365 — Bundled hot-path optimizations (7 commits, CI Green on `next`)
- **Link:** https://github.com/ebrardushullovcii/WipeoutBuggy/pull/365
- **Commits (one per finding):**
  1. `ViewCull.cpp` — Cache per-frame `PC`/`ARoundController`/`ABuggyPawn` lookup and compare `FQuat` directly before converting `FQuat -> FRotator -> FRotationMatrix`. (Isolated delta on `842b0c5b`: `last-waves` **+5.32%**, `endless` **+3.37%**, `heavy-700-35` **+0.55%**.)
  2. `MaxAct.cpp` — Cache `FName` keys (`PepRadius`, `PepDamage`, `Ram`, `Trick`, `TowerAssistShare`), compute `Tower.Stat(PepRadius)` once in `FMax::Reach`, and cache per-tower `Hear()` results keyed on `(Tower, TowerLoc, Now, Rev, TalkerSig, F1 sliders)`. (Delta over Commit 1: `heavy-700-35` **+3.45%**.)
  3. `StormTowers.cpp` — Cache all `FName` stat/timer/sound keys and hoist loop-invariant `Stat()`/`Rule()` lookups out of surfer loops in `ThinkFan`/`ThinkLightning`; remove duplicate `First(InRange)`. (Delta over Commit 2: `heavy-700-35` **+2.66%**.)
  4. `RouteFinder.cpp` — `thread_local` generation-stamped scratch arrays (`Seen`/`Block`/`Cost`/`Before`/`Open`), eliminate per-call `TMap<int32, float> Extra` and inner-loop `%`/`/` divisions while preserving exact A* costs and tie order. (Delta over Commit 3: `last-waves` **+2.64%**, `heavy-700-35` **+0.68%**.)
  5. `NewerEnemies.cpp` — Cache `FName` rule/sound keys in `ThroughArmor`, `ArmorLeast`, `Takes`, `Advance`, `Health`.
  6. `TowerActor.cpp` — Cache `FName` keys and hoist loop-invariant `Stat()` lookups in `ThinkCannon`, `ThinkFreezer`, `HurtTower`.
  7. `GameData.h`, `GameData.cpp` — Precompute `TowerBars` array and `MaxTowerBarOwned` in `FGameData::Load()` (copied in `TakeOver()`) for O(1) `TowerBar(Owned)`. (Delta over Commit 6: `endless` **+1.76%**.)
- **Cumulative speedup (rebased onto `next` `8944df2f`, exact match on all 10 seeds):**
  - `heavy-700-35` (`-n 4 -j 1 --seed 1`): **23,640.4 ms → 21,936.6 ms (+7.21% faster)**
  - `endless.txt` (`-n 2 -j 1 --seed 1`): **51,280.5 ms → 47,881.5 ms (+6.63% faster)**
  - `last-waves.txt` (`-n 4 -j 1 --seed 1`): **23,661.7 ms → 22,866.7 ms (+3.36% faster)**

---

## 4. Reported-Only Findings (Worst First)

1. **`FCrowdFast::StepCrowd` (`Game/Source/WipeoutBuggy/CrowdFast.cpp:17`) — 13.59% incl / 9.22% self (`endless`), 10.27% incl / 6.70% self (`last-waves`), 3.62% incl (`heavy-700-35`)**
   - **What happens:** Core per-surfer separation and steering loop over all active surfers each tick.
   - **Why not changed:** Reordering neighbor accumulation or changing approximations alters floating-point rounding and surfer trajectories, which breaks seed-for-seed identity.
   - **Repro:** `harness/scenarios/endless.txt -n 2 -j 1 --seed 1`.

2. **`AArsenal::SampleFloorQuad` / `AArsenal::Floor` (`Game/Source/WipeoutBuggy/Arsenal.cpp:387, 478`) — 8.38% incl (`heavy-700-35`), 5.70% (`last-waves`), 2.98% (`endless`)**
   - **What happens:** Cold-cache population of 1 m ground cells × 3 vertical line traces per 4 m Z-band (`Level = FloorToInt(FromZ / 400.f)`), triggered by `AArsenal::DrawWeapons`, `FCalmView::Begin` (`WeaponCalm.h:131`), and `AArsenal::MoveTides`. Warmed-up share drops in longer runs (`endless`).
   - **Why not changed:** Cannot be merged blindly with `ACrowd::Heights` because trace start Z differs (`(Level + 1) * 400 + 120` vs `FromZ + 220`), which can change resolved heights under bridges/roofs.
   - **Repro:** `heavy-700-35.txt -n 4 -j 1 --seed 1`.

3. **`ATowerActor::Animate` / `ATowerActor::ApplyActPoses` / `FTowerAct::Animate` (`Game/Source/WipeoutBuggy/TowerActor.cpp:677, 1251`, `TowerAct.cpp`) — 5.68% incl (`heavy-700-35`), 1.88% (`endless`)**
   - **What happens:** Per-frame pose computation and transform application across 35 animated towers.
   - **Why not changed:** Visual animation code; changing update cadence or culling is player-visible.
   - **Repro:** `heavy-700-35.txt -n 4 -j 1 --seed 1`.

4. **`UPuffField::TickComponent` (`Game/Source/WipeoutBuggy/PuffField.cpp:106`) — 2.50% (`last-waves`), 2.47% (`endless`), 2.24% (`heavy-700-35`)**
   - **What happens:** Per-puff `Pow`/`Sqrt`/`Dist` math and view culling every frame.
   - **Why not changed:** Visual particle tick (its `FViewCull::Current` calls were already accelerated by PR #365 commit 1).
   - **Repro:** `harness/scenarios/last-waves.txt -n 4 -j 1 --seed 1`.

5. **`FWalkGrid::FLayer::Spread` + `FWalkGrid::Left` (`Game/Source/WipeoutBuggy/WalkGrid.cpp:39`, `CrowdWalk.cpp`) — ~1.5–2.1%**
   - **What happens:** Flow-field BFS recomputation when towers/gates change and per-surfer distance queries.
   - **Repro:** `harness/scenarios/last-waves.txt -n 4 -j 1 --seed 1`.

6. **`ATowerActor::ThinkFan` `PullRange` scan (`Game/Source/WipeoutBuggy/StormTowers.cpp:75`) — ~1.7% self (`endless`)**
   - **What happens:** Every Tailwind-3 Giant Fan queries `C->Near(Here, Pull * 100.f * Reach, ...)` across `WideCells` every tick even when no flying surfers (`bFlies`) are alive.
   - **Suggested follow-up:** Maintain a live flyer counter in `ACrowd` and skip the `C->Near` scan when `LiveFlyers == 0` (deferred while `Crowd.h` was in PR #346).
   - **Repro:** `harness/scenarios/endless.txt -n 2 -j 1 --seed 1`.

7. **`ABuggyPawn::CameraPlace()` (`Game/Source/WipeoutBuggy/BuggyPawn.cpp:348`)**
   - **What happens:** Returns `FTransform(Camera->GetComponentQuat(), Camera->GetComponentLocation())`, calling `GetComponentTransform()` twice on every `FViewCull::Current` cache miss/check.
   - **Suggested follow-up:** Fetch `const FTransform& T = Camera->GetComponentTransform()` once and return `FTransform(T.GetRotation(), T.GetLocation())`.

8. **`ASea::ShowShore()` wall-clock throttle note (`Game/Source/WipeoutBuggy/Sea.cpp:164`)**
   - **Observation:** Throttles shore rebuilds using wall-clock `FPlatformTime::Seconds()` (`NextShore = Time + 0.2`) and runs asynchronously via `UE::Tasks::Launch` in Unreal, whereas the harness executes tasks synchronously on the main thread (so `Sea.cpp` appears heavier in harness CPU share than on Unreal's game thread).

---

## 5. What Was Tested & What Was Not Tested

- **Tested:**
  - Clean Linux C++ harness builds (`python3 harness/harness.py build`)
  - `node sim/check-data.mjs` and `.githooks/pre-commit`
  - Exact per-seed JSON comparison and `perf stat -e task-clock:u` timings on `heavy-700-35` (4 seeds), `harness/scenarios/endless.txt` (2 seeds), and `harness/scenarios/last-waves.txt` (4 seeds)
  - GitHub Actions CI (`check` and `limits`) green on PR #326, PR #346, and PR #365
- **Not tested:**
  - Unreal Engine Editor or shipping builds on Windows/Mac
  - Live PC game-thread / render-thread / GPU frame times
