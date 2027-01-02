# Tower Defense — Job 25: Three More Islands

- **Branch:** `tide-jobs/25-three-more-islands-vm9`
- **Start commit:** `befa6b4a191a19e3554555e643a7f99d4d38531d` (`origin/claude/project-thread-u5ix0m`)
- **Merged upstream base:** `e83f3d55a` (`origin/claude/project-thread-u5ix0m`, with wave health `.62 / .75 / .83`, Hard/FarIslands rebalance, `TideQuirks`, `TideMaker`, `TideRace`/`TideCourses`, `TideWeek`, and `harness/tide/rules.sh`)
- **Status:** Complete — Surfer King decoupling plus all three islands (**14: Roundabout**, **15: Shifting Sands**, **16: Twin Tanks**), `Maps = 26`, `Throne = 25`, `ExtraMaps = 3`, `FarFirst = 15`.
- **Hands-off files (NOT edited — exact changes listed in "What the screen needs"):** `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`.

---

## 1. Surfer King Island Decoupling

Removed every hardcoded assumption that `The King's Stage` lives at index `12` (or that there are a fixed number of regular islands):

- `Game/Source/WipeoutBuggy/TideIslands.h`: `constexpr int ExtraMaps = 3;`, `constexpr int FarFirst = 12 + ExtraMaps;`, `constexpr int Maps = FarFirst + FarMaps + 1;` (`26`), `constexpr int Throne = Maps - 1;` (`25`), `constexpr bool IsThrone(int Map)`, `static_assert(FarFirst + FarMaps == Throne)`.
- `Game/Source/WipeoutBuggy/TideIslands.cpp`: `The King's Stage` stays last at `Throne` (`Opens = ThroneAfter`).
- `Game/Source/WipeoutBuggy/TideRules.cpp`: replaced fixed-length daily island table with a coprime-step formula `(2 + Step * (D % Throne)) % Throne` that preserves the exact original 12-island order when `Throne == 12`, visits every regular island evenly without consecutive repeats, and never selects `Throne`.
- `Game/Source/WipeoutBuggy/TideWaves.cpp`: `static_assert` ensuring regular + extra + far islands match `Throne` ahead of `Court()`.
- `harness/tide/check.sh`, `towers.cpp`, `endless_report.cpp`, `fuzz.cpp`, `audit_prizes_workshop.cpp`, `audit_rules_jobs.cpp`: derive `Maps`/`Throne` dynamically instead of hardcoding `12`/`13`.
- `harness/tide/check_islands.cpp`: standalone 200-game bit-for-bit invariance checksum (`checksum 200`) and full island rule verification (`verify`) covering `Throne`, `Daily`, `Roundabout`, `Shifting Sands`, and `Twin Tanks`.

---

## 2. Island 14 — Roundabout (Closes a Ring)

- **Index:** `12` (Slot `0` in `TideMoreIslands.cpp`; already merged into upstream `u5ix0m`).
- **Description:** `"Once round the ring, and a second turn when the sign spins."` (`Tier::Medium`, `Opens = 2`, `Health = 1.24f`, `Pace = 1.f`).
- **Road shape:** Enters from the west beach `{42, 545}` into `{265, 545}`, circles clockwise around a closed 360-degree ring (`{265,545} -> {390,290} -> {725,215} -> {1060,290} -> {1185,545} -> {1060,800} -> {725,870} -> {390,800} -> {265,545}`), repeats the north arc to `{1185, 545}`, and exits east to the tank at `{1345, 545}`.
- **Pools:** Central lagoon `{725, 545}` (`r = 105`), west meadow pools `{195, 355}` and `{195, 735}` (`r = 36`).
- **Special squares (7, closest `120 px`):** Mergeable pair on inner north arc (`{665, 345}` ForCrowds, `{785, 345}` ForStrong), plus `{435, 545}` ForSlow, `{1015, 545}` ForFar, `{725, 745}` ForFlyers, `{265, 325}` ForXp, `{1175, 765}` ForHelp.
- **Event — `Missed the exit` (`Happens::Roundabout`, `First = 3`, `Every = 4`, `At = 12s`, `Lasts = 16s`):** Non-boss surfers reaching the NE exit arc (`RingSpan(Road).Exit`) step back by one full lap (`Exit - Start`) onto the identical curve on pass 1 (no visual teleport, at most once per event, bosses immune, `StepStart` synced).
- **Bosses:** `Surf van` (W10), `Shark rider` (W20), `Baggage` (W30).
- **Six own waves:** `Turning circle`, `Wrong lane`, `Indicator off`, `Ring road rush`, `Lost in the loop`, `Rush hour ring`.
- **Four jobs:** `Full circle` (Dry, Med+), `Centre lane` (Few 5, Med+), `One more lap` (Merge 2, Med+), `Roundabout jam` (Ram 200, Med+).
- **Top view:** [`tide-25-roundabout-topview.png`](tide-25-roundabout-topview.png)
  `Roundabout       top  7.2  steepest 0.31  road hidden  0.0%  places hidden  0.0%  starts -41  squares 7, closest 120`
- **Existing plants, rocks & buildings (`TideLooks.cpp` `Roundabout()`):**
  - Ground & light: `Lagoon()` (`Materials/MI_Ground_Grass`, `Noon`).
  - Plants: `Plants/Palm_##_LOD0`, `Plants/Citrus_##_LOD0`, `Plants/Myrtle_##_LOD0`, `Plants/Heliconia_##_LOD0`, `Plants/Agave_##_LOD0`, `Plants/Dune_##_LOD0`, `Plants/Oats_##_LOD0`, `Plants/Poppy_##_LOD0`, `Maps/Airport/Plants/Tulip_00_LOD0`.
  - Rocks: `Map/Tuff_##` (`EStone::Boulder`).
  - Buildings & landmarks: `Map/Town_house_1/2`, `Maps/Redwater/Meshes/Drum_beach_hut_0/1/2`, `Map/Sunbreak_Light`, `Maps/Dam/Meshes/Drum_lost_cone`, `Maps/Dam/Meshes/Drum_sign_shortcut`, `Maps/Redwater/Meshes/Regatta_boat_3/5`, `Maps/Redwater/Meshes/Fishing_boat_Hope`, `Maps/Ship/Meshes/Duck_boat`, `Maps/Ship/Meshes/Cloud_0/1/2`, `Stone/#`.

---

## 3. Island 15 — Shifting Sands (Road Changes During the Game)

- **Index:** `13` (Slot `1` in `TideMoreIslands.cpp`).
- **Description:** `"The tide carves a new road every few waves. Watch the sand."` (`Tier::Hard`, `Opens = 2`, `Health = 0.435f`, `Pace = 1.f`).
- **Road shape & changing-road mechanic:**
  - Enters from west beach `{42, 545}` through the shared west fork `{215, 545}`, reshapes across **three distinct channels** (`ShiftWaypoints(0..2)`), and converges at `{1210, 545}` to the east tank `{1345, 545}`:
    - **Course 0 (North Dune):** sweeps north (`{285,240} -> {540,205} -> {650,350} -> {860,350} -> {970,205} -> {1185,265}`).
    - **Course 1 (South Dune):** sweeps south (`{285,850} -> {540,885} -> {650,740} -> {860,740} -> {970,885} -> {1185,825}`).
    - **Course 2 (Cross-Cut S-Channel):** enters north-west (`{285,240} -> {540,205} -> {650,350}`), cuts diagonally across the central plateau (`{755,545}`), and exits south-east (`{860,740} -> {970,885} -> {1185,825}`).
  - **All three channels stay tower-free:** `Match::Ground()` checks `ExtraRoadBlocked(Map, P)` (76 px clearance on every channel in `ShiftTrails()`), so a shifting road can never cut through an already-built tower.
  - **Resume & mid-wave safety:** `SyncExtraRoad(*this)` in `Match::Support()` and `Match::Skip()` ensures saved/skipped games always start each wave on the exact active course; `ApplyShiftCourse()` rescales live `Pack`, `Things`, and `Surge` along the new length ratio if a shift triggers with units present.
  - **Robots aware of all channels:** `Spot()` and `Place4()` in `harness/tide/play.cpp` score against `ExtraAllRoads(Game.Map)` when non-empty (zero effect on all other islands; `Game.Begin` seed untouched).
- **Pools:** Two flanking west pools `{185, 325}` and `{185, 765}` (`r = 30`).
- **Special squares (7, closest `115 px`):** Mergeable pair on west-central mesa (`{440, 545}` ForCrowds, `{555, 545}` ForStrong), east-central pair (`{965, 545}` ForSlow, `{1080, 545}` ForFar), north/south dune coves (`{755, 225}` ForFlyers, `{755, 865}` ForHelp), and west fork (`{325, 545}` ForXp).
- **Event — `Shifting sands` (`Happens::ShiftRoad`, `First = 2`, `Every = 2`, `At = 0s`):**
  - Sign: `"The wind is moving the dunes. A new road opens!"`
  - Tip: `"Hold the middle plateau so your towers reach every road."`
  - Rotates `ShiftCourse(G, Wave)` (`(Wave / 2) % 3` normally, `Wave % 3` when `Tune.Events >= 2`, stays Course 0 when `Tune.Events == 0`).
- **Bosses:** `Captain` (W10), `Giant` (W20), `Thermidor` (W30).
- **Six own waves:** `Shifting dunes`, `Sand in your shoes`, `Desert mirage`, `Dune buggy jam`, `Quicksand`, `Dust devil`.
- **Four jobs:** `Steady ground` (Dry, Med+), `Middle earth` (Few 5, Med+), `Dune basher` (Ram 220, Med+), `Shifted gears` (Merge 2, Med+).
- **Top view:** [`tide-25-shifting-sands-topview.png`](tide-25-shifting-sands-topview.png) (shows active North Dune channel + dashed South Dune and Cross-Cut S-Channel corridors).
  `Shifting Sands   top 15.5  steepest 0.26  road hidden  0.0%  places hidden  0.0%  starts -40  squares 7, closest 115`
- **Existing plants, rocks & buildings (`TideLooks.cpp` `ShiftingSands()`):**
  - Ground & light: `Desert()` (`Maps/Redwater/Materials/MI_Ground_Sand`, road `Materials/MI_Ground_Dirt`, `Red` lighting).
  - Plants: `Maps/Redwater/Plants/Joshua_##_LOD0`, `Plants/Saguaro_##_LOD0`, `Maps/Redwater/Plants/Paddle_##_LOD0`, `Maps/Redwater/Plants/Barrel_##_LOD0`, `Maps/Redwater/Plants/Ocotillo_##_LOD0`, `Plants/Agave_##_LOD0`, `Maps/Redwater/Plants/Goldgrass_##_LOD0`, `Maps/Redwater/Plants/Marigold_##_LOD0`.
  - Rocks: `Maps/Redwater/Meshes/Red_rock_boulders_0`, `Maps/Redwater/Meshes/Red_rock_balanced_#`.
  - Buildings & landmarks: `Maps/Redwater/Meshes/Mining_house_0/1/2`, `Map/Wind_pump` (`{1030, 415}`, Stand `r = 22`), `Maps/Redwater/Meshes/The_Drip` (`{485, 675}`, Stand `r = 22`), `Maps/Redwater/Meshes/Red_butte_0/1/2`, `Maps/Dam/Meshes/Stranded_barge`, `Maps/Redwater/Meshes/Whale_skeleton`, `Maps/Airport/Meshes/Windsock_float`, `Maps/Redwater/Meshes/Evening_cloud_0/1/2`.

---

## 4. Island 16 — Twin Tanks (Two Separate Tanks)

- **Index:** `14` (Slot `2` in `TideMoreIslands.cpp`).
- **Description:** `"Two roads, two tanks. Hold the middle or split your crew."` (`Tier::Expert`, `Opens = 5`, `Health = 0.345f`, `Pace = 1.f`).
- **Road shape & two-tank rules:**
  - Two full roads enter from the west coast (`{42, 465}` and `{42, 625}`), curve wide north/south, pinch together at a central waist (`{755, 415}` and `{755, 675}`), then split east onto two distinct headlands ending at **two separate tanks 500 px apart**:
    - North tank: `{1330, 295}`
    - South tank: `{1330, 795}`
  - **Shared two-tank helper:** Added `TankSpots(int Map)` in `TideMoreIslands.h/.cpp` (deduplicating endpoints within 40 px across `Islands[Map].Roads`) and `Match::NearTank(Point P, float Margin)` in `TideDefense.h/.cpp`.
  - Wired `NearTank()` into `Match::Ground()` (123 px tower clearance around every tank), `TideHeroes.cpp` (`RouteDry` 104, `Solid10` 88, `CanSqueeze` 88, `Rolls` 92 — so the driver steers cleanly around both tanks), and `Match::Ring()` (Backwash fires from every tank spot, and Echo triggers from all tank spots). Zero behaviour change on all single-tank islands (bit-for-bit invariance verified below).
- **Pools:** Eastern harbour bay `{1235, 545}` (`r = 56`, separating the twin tank piers) and central-west inlet `{385, 545}` (`r = 36`).
- **Special squares (7, closest `120 px`):** Mergeable pair in the central waist (`{695, 545}` ForCrowds, `{815, 545}` ForStrong), west plaza (`{235, 545}` ForXp), and symmetric north/south approaches (`{575, 385}` ForSlow, `{575, 705}` ForFlyers, `{1090, 425}` ForFar, `{1090, 665}` ForHelp).
- **Event — `Change of plans` (`Happens::SplitRush`, `First = 3`, `Every = 3`, `At = 10s`, `Lasts = 16s`):**
  - Sign: `"The harbour horn blows! Surfers at the waist switch to the other tank!"`
  - Tip: `"Guard both tanks, not just the road they started on."`
  - Non-boss surfers passing through the central waist (`Share in [0.46, 0.56]`) flip `U.Way = (U.Way + 1) % Roads.size()` onto the opposite road heading for the other tank, at most once per event (`Act.Done`), bosses immune, `StepStart` synced so `Stuck` does not spike.
- **Bosses:** `Brenda` (W10), `Klaus` (W20), `Gouda` (W30).
- **Six own waves:** `Double booking`, `Port and starboard`, `Two-way harbour`, `Split shift`, `Crossed lines`, `Full harbour`.
- **Four jobs:** `Both tanks safe` (Dry, Med+), `Two halves` (Merge 2, Med+), `Harbour patrol` (Ram 220, Med+), `Split crew` (Few 6, Hard+).
- **Top view:** [`tide-25-twin-tanks-topview.png`](tide-25-twin-tanks-topview.png) (shows both eastern piers and both `TANK` markers).
  `Twin Tanks       top 13.7  steepest 0.26  road hidden  0.0%  places hidden  0.0%  starts -45 -45  squares 7, closest 120`
- **Existing plants, rocks & buildings (`TideLooks.cpp` `TwinTanks()`):**
  - Ground & light: `Snow()` (`Maps/Ski/Materials/MI_Ground_Grass`, `SeaMorning` lighting).
  - Plants: `Maps/Ski/Plants/Snowfir_##_LOD0`, `Maps/Ski/Plants/Youngfir_##_LOD0`.
  - Rocks: `Maps/Ski/Meshes/Snow_heap_#`, `Map/Tuff_##`.
  - Buildings & landmarks: `Maps/Ski/Meshes/Chalet_0/1/2` (+ `_windows`), `Maps/Ski/Meshes/Church` (+ `_windows`), `Maps/Ski/Meshes/Frozen_bar`, `Maps/Dam/Meshes/Sluice_gate_1_steel/ribs/beacons` (`{950, 545}`, Stand `r = 24`), `Maps/Redwater/Meshes/Fishing_boat_Hope` (`{1235, 545}`, Stand `r = 26`), `Maps/Redwater/Meshes/Express_ferry`, `Maps/Redwater/Meshes/Submarine_Optimist`, `Maps/Ship/Meshes/Lifeboat_on_cranes` (twin pier cranes at `{1420, 220}` and `{1420, 870}`), `Maps/Redwater/Meshes/Harbour_gate`, `Maps/Redwater/Meshes/Harbour_flag`, `Maps/Ski/Meshes/Winter_cloud_0/1`, `Maps/Ski/Meshes/Mountains_2`, `Stone/#`.

---

## 5. Proof & Measurements

### A. Bit-for-Bit Invariance on Original 13 Islands (200 games)
Command:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -pthread -Wshadow -I$S harness/tide/check_islands.cpp $(bash harness/tide/rules.sh) -o /tmp/check_islands
/tmp/check_islands checksum 200
```
- **On merged upstream `497b33a3f` (`Maps=24, Throne=23`, before Shifting Sands & Twin Tanks):** `original-200-games checksum=c4e34fd011a4e13f wins=125/200`
- **With Shifting Sands + Twin Tanks + `NearTank()` (`Maps=26, Throne=25`):** `original-200-games checksum=c4e34fd011a4e13f wins=125/200` — **bit-for-bit identical**.

### B. 200-Game Robot Win Rates (wave health `.62 / .75 / .83`, per-game seed)
Command:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -pthread -Wshadow -I$S harness/tide/play.cpp $(bash harness/tide/rules.sh) -o /tmp/play
/tmp/play 200 1 1 1 <map> <bot> <level>
```

| Island (index, Health) | Bot 1 Easy | Bot 1 Medium | Bot 1 Hard | Bot 1 Storm | Bot 2 Hard | Bot 4 (careful) Hard |
|---|---:|---:|---:|---:|---:|---:|
| **Roundabout** (`12`, `1.24f`, upstream) | — | 92% (18.8 lives) | 59% (12.1 lives) | 3% (0.5 lives) | — | 92% (17.1 lives) |
| **Shifting Sands** (`13`, `0.435f`, Hard) | 100% (30.1) | **82%** (15.7) | **64%** (13.1) | **24%** (4.1) | 91% (19.7) | **100%** (19.6) |
| **Twin Tanks** (`14`, `0.345f`, Expert) | 100% (28.7) | **82%** (15.7) | **67%** (13.7) | **33%** (5.5) | 93% (19.5) | **99%** (19.6) |

*(Target bands: average robot ~80% Medium, ~62–63% Hard, ~15% Storm; careful robot 88–100% Hard.)*

### C. Full Checks (`check.sh`, `run-tests.sh`, `clang++ -Wshadow-all`)
- `clang++ -std=c++20 -fsyntax-only -Wshadow-all -Werror=shadow-all -I Game/Source/WipeoutBuggy` on all 8 modified `Tide*.cpp` files (`TideAttack`, `TideCareer`, `TideDefense`, `TideEvents`, `TideHeroes`, `TideIslands`, `TideMoreIslands`, `TideShape`): **0 warnings, 0 errors**.
- `harness/build/tide/check_islands verify`: **`all island checks passed`** (verifies `Throne`, `Daily`, `Roundabout`, `Shifting Sands` course rotation / tower blocking / resume sync, and `Twin Tanks` two-tank clearance / `NearTank` / `SplitRush` lane switching).
- `harness/build/tide/check_islands checksum 200` on `e83f3d55a`: `original-200-games checksum=2f5204266dcac917 wins=130/200 (Maps=26 Throne=25)`.
- `bash harness/tide/run-tests.sh` (on `497b33a3f` with all 3 islands): **`ALL TIDE TESTS PASSED`** (`towers`: `all checks passed`; `stay`: `1408 checks passed, 0 failed`; `weekly`: `good`; `board_stay`: `107 checks passed, 0 failed`).
- `harness/tide/check.sh` on merged `e83f3d55a` (all 25 regular islands):
  - `good  towers`
  - `good  merges`
  - `good  legends`
  - `good  talents`
  - `good  races`
  - `good  quirks`
  - `good  islands`
  - `good  weekly`
  - `good  fuzz`
  - `good  maker`
  - `good  drawn`
  - `good  level 1: the average robot wins 76% (should be 68 to 92)`
  - `good  level 2: the average robot wins 52% (should be 44 to 76)`
  - `good  level 3: the average robot wins 9% (should be 4 to 30)`

---

## 6. What the Screen Needs (Hands-off UI/Unreal Files)

None of the hands-off files (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`) were edited. Below are the exact integration points for all three islands on top of `e83f3d55a`:

1. **`Game/Source/WipeoutBuggy/MenuTide.cpp` lines 79–81 (`Tunes_[Tide::Maps]`):**
   Insert `{ "Redwater", false }` (Shifting Sands) and `{ "Ski", true }` (Twin Tanks) right after Roundabout's `{ "Airport", true }` and before the 10 `FarIslands` entries so `Tunes_` has all `Tide::Maps` (`26`) entries:
   ```cpp
   const FTune Tunes_[Tide::Maps] = { { "Coast", false }, { "Ship", false }, { "Corn", false }, { "Redwater", false }, { "Airport", false }, { "Coast", true }, { "Dam", true },
       { "Ski", false }, { "Ship", true }, { "Dam", false }, { "Moon", false }, { "Redwater", true }, { "Airport", true }, { "Redwater", false }, { "Ski", true },
       { "Ship", false }, { "Coast", false }, { "Airport", false }, { "Dam", true }, { "Corn", false }, { "Dam", false }, { "Ski", true }, { "Redwater", false }, { "Ship", true }, { "Corn", false }, { "Corn", true } };
   ```
2. **`Game/Source/WipeoutBuggy/TidePaint.cpp` line 259 (2D board tank icon) & mini preview (`Little`):**
   - `TidePaint` already draws `Game.Roads` dynamically every frame, so `Shifting Sands` road shifts render automatically on the 2D board. Optionally draw faint dashed sand lines for the upcoming course via `Tide::ShiftWaypoints(Game.Chosen(Game.Wave + 1))`.
   - At line 259, replace the single `const FVector2f End = V(Game.Road.Nodes.back());` with a loop over `for (const Tide::Point Spot : Tide::TankSpots(Game.Map))` so both tanks draw on **Twin Tanks**.
3. **`Game/Source/WipeoutBuggy/TideBoard.cpp` line 492 (2D plant rim exclusion):**
   Replace `Tide::Distance({C.X,C.Y},Game.Road.Nodes.back()) > 130` with `!Game.NearTank({C.X, C.Y}, 130.f)` so decorative plants keep clear of both tanks on **Twin Tanks**.
4. **`Game/Source/WipeoutBuggy/TideLand.cpp` line 1040 (`Hides` tree clearing) & road repaint:**
   - Line 1040: check every road endpoint `for (const auto& R : Form.Roads) if (FVector2D::Distance(Q, ToWorld({ R.Nodes.back().X, R.Nodes.back().Y })) < 2300.) return true;` so trees clear around both tanks on **Twin Tanks**. (`TideLand.cpp` already loops over all `Form.Roads` for ground protection.)
   - For **Shifting Sands**: repaint/rebuild the road strip whenever `Match->Act.Number` changes on `Happens::ShiftRoad` (reading `Match->Roads[0]`), and optionally paint faint dry dune tracks along `Tide::ExtraAllRoads(Map)` so players can read all three channels from wave 1.
5. **`Game/Source/WipeoutBuggy/TideCrew.cpp` lines 122 & 1187 (3D tank actors & road update):**
   - Loop over `Tide::TankSpots(Match->Map)` when spawning `ATankActor` so **Twin Tanks** shows two tanks sharing `Round->TankHealth` / `TankLook()` and reacting together on win/loss.
   - When `Events[Match->Map].What == Happens::ShiftRoad` and `Match->Act.Number` advances, trigger road spline refresh on `TideLand`.
6. **`Game/Source/WipeoutBuggy/TideIslandShow.cpp` lines 295 (`Warn`) & 484 (`Play`):**
   - `Happens::Roundabout` is already wired upstream.
   - Add `Happens::ShiftRoad`:
     - In `Warn()`: highlight the upcoming course (`Tide::ExtraAllRoads(G.Map)[G.Chosen(G.Wave + 1)]`) with `Road(..., TideIslandShowLocal::Red, Glow * .7f)`.
     - In `Play()`: on `bNew`, burst warm sand puffs along `G.Roads[0]` and play `Noise("TornadoEnd", .6f)`.
   - Add `Happens::SplitRush`:
     - In `Warn()`: draw pulsing warning rings at the waist on both roads (`G.Roads[0].At(Len * .5f)` and `G.Roads[1].At(Len * .5f)`).
     - In `Play()`: on `bNew`, pulse `Fx->Ring(...)` and play `Noise("VanHorn")`; when `A.Done` grows, play `Noise("BumperBoing", .5f)`.
7. **`harness/tideweb/TideScene.h` lines 217 & 247 (browser 2D renderer):**
   Loop over `Tide::TankSpots(G.Map)` when drawing the tank sprite and health bar so both tanks appear in browser play.
8. **Island sprites:** When Unreal runs, generate island preview cards for `Shifting Sands` and `Twin Tanks` (`-TideOnly=isles -TideFrom=13 -TideTo=14`) via `harness/tideweb/sprites.py` & `pack.py`. (`TideBoard.cpp` keys saves by island name `ScoreKey`, so existing players' `The King's Stage` progress is preserved.)

### What Stays Unproven
- Unreal Engine 3D compilation and visual rendering of `ShiftingSands()` and `TwinTanks()` in `TideLooks.cpp` (and the hands-off screen changes in `MenuTide.cpp`, `TideCrew.cpp`, `TideLand.cpp`, `TideIslandShow.cpp`) were verified by asset-path inspection against existing `TideLooks.cpp` entries, not compiled or rendered inside Unreal in this headless Linux environment.
