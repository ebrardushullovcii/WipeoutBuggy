# Tower Defense — Job 25: Three More Islands

- **Branch:** `tide-jobs/25-three-more-islands-vm9`
- **Start commit:** `befa6b4a191a19e3554555e643a7f99d4d38531d` (`origin/claude/project-thread-u5ix0m`)
- **Status:** Part 1 complete and pushed (Surfer king decoupling + Island 14: **Roundabout**). Islands 15 (changing road) and 16 (two tanks) follow after Road Trip Job 22 per coordinator queue order.
- **Hands-off files (NOT edited — exact changes listed in "What the screen needs"):** `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`.

---

## 1. Surfer King Island Decoupling (Commit 1)

Removed every place in editable code and harness tools that assumed The King's Stage was hardcoded at index `12` (or that there were exactly `13` islands):

- `Game/Source/WipeoutBuggy/TideIslands.h`: `constexpr int Throne = Maps - 1;`, added `constexpr bool IsThrone(int Map)`, updated `WavesOn()`.
- `Game/Source/WipeoutBuggy/TideIslands.cpp`: changed `The King's Stage` `Opens` from literal `12` to `Throne`.
- `Game/Source/WipeoutBuggy/TideRules.cpp`: replaced fixed 12-element `Order[Throne]` in `Daily()` with a coprime-step formula `(2 + Step * (D % Throne)) % Throne` (selecting the smallest `Step >= 5` coprime to `Throne`: `Step = 5` for 12/13/14 regular islands, `Step = 7` for 15), preserving the exact original 12-island daily order when `Throne == 12` and visiting every regular island evenly without consecutive repeats or ever selecting `Throne`.
- `Game/Source/WipeoutBuggy/TideWaves.cpp`: added compile-time `static_assert` ensuring regular islands + `ExtraMaps == Throne` ahead of `Court()`.
- `harness/tide/check.sh`: derived `MAPS` and `THRONE=$((MAPS - 1))` from `TideIslands.h` instead of hardcoding `0..11` and `/12`.
- `harness/tide/towers.cpp`, `endless_report.cpp`, `fuzz.cpp`, `audit_prizes_workshop.cpp`, `audit_rules_jobs.cpp`: replaced literal `12`/`13` assumptions with `Maps`/`Throne`/`IsThrone`.
- `harness/tide/check_islands.cpp`: added standalone invariance checksum (`checksum 200`) and island verification suite (`verify`).

---

## 2. Island 14 — Roundabout (Closes a Ring)

- **Index:** `12` (ahead of `The King's Stage` at `Throne = 13`, `Maps = 14`).
- **New files:** `Game/Source/WipeoutBuggy/TideMoreIslands.h`, `Game/Source/WipeoutBuggy/TideMoreIslands.cpp`.
- **Minimal shared hooks:** 1-line table entries in `TideIslands.cpp`, `TideEvents.cpp`, `TideShape.cpp`, `TideCareer.cpp`, `TideWaves.cpp`, `TideLooks.cpp` (required by `static_assert(UE_ARRAY_COUNT(All) == Tide::Maps)`), 1-line event enum `Happens::Roundabout` in `TideEvents.h`, 1-line `friend` hook in `TideDefense.h`, and 1-line call to `HandleExtraEvent` in `TideEvents.cpp`.
- **Build lines updated:** `harness/tide/check.sh`, `docs/tower-defense.md`, and all `harness/tide/*.cpp` build comments now include `MoreIslands`.

### Road Shape & Mechanic
- **Description:** `"Once round the ring, and a second turn when the sign spins."` (`Tier::Medium`, `Opens = 2`, `Health = 1.24f`, `Pace = 1.f`).
- **Closed ring geometry:** Enters from the west beach `{42, 545}` into the west junction `{265, 545}`, circles clockwise around a full 360-degree closed ring (`{265,545} -> {390,290} -> {725,215} -> {1060,290} -> {1185,545} -> {1060,800} -> {725,870} -> {390,800} -> {265,545}`), repeats the north arc to `{1185, 545}`, and exits east to the tank at `{1345, 545}`.
- **Pools:** Central roundabout lagoon `{725, 545}` (radius `105`) plus two flanking west meadow tide pools `{195, 355}` and `{195, 735}` (radius `36`).
- **Special squares (7, closest `120 px`):** Mergeable pair on the inner north ring (`{665, 345}` ForCrowds, `{785, 345}` ForStrong — covering both north passes), plus `{435, 545}` ForSlow, `{1015, 545}` ForFar, `{725, 745}` ForFlyers, `{265, 325}` ForXp, `{1175, 765}` ForHelp.
- **Island event — `Missed the exit` (`Happens::Roundabout`, waves 3, 7, 11, ..., `At = 12s`, `Lasts = 16s`):**
  - Sign: `"The exit sign is spinning. Surfers at the exit go round again!"`
  - Tip: `"Put your heavy hitters on the north side of the ring."`
  - Non-boss surfers reaching the shared NE arc (`{1060, 290}`, `RingSpan(Road).Exit`) while active are steered back by one full lap (`Exit - Start`) onto the exact same curve on pass 1 (zero visual teleport), circling south around the closed ring once more. Tracked in `Act.Done` so each surfer loops at most once per event, bosses are immune, and `StepStart` is synced so `Stuck` does not spike.
- **Bosses (waves 10, 20, 30):** `Surf van`, `Shark rider`, `Baggage`.
- **Six own waves:** `Turning circle` (W16), `Wrong lane` (W22), `Indicator off` (W25), `Ring road rush` (W32), `Lost in the loop` (W35), `Rush hour ring` (W38).
- **Four jobs:** `Full circle` (Dry, Medium+), `Centre lane` (Few 5, Medium+), `One more lap` (Merge 2, Medium+), `Roundabout jam` (Ram 200, Medium+).

### Top View Drawn by Code
- Rendered via `harness/tide/shape.cpp`: [`tide-25-roundabout-topview.png`](tide-25-roundabout-topview.png)
- Shape check output:
  `Roundabout       top  7.2  steepest 0.31  road hidden  0.0%  places hidden  0.0%  starts -41  squares 7, closest 120`

### Existing Plants, Rocks, and Buildings (all verified in `TideLooks.cpp`)
- **Ground & Light:** `Lagoon()` base (`Materials/MI_Ground_Grass`, `Noon` lighting).
- **Plants:** `Plants/Palm_##_LOD0`, `Plants/Citrus_##_LOD0`, `Plants/Myrtle_##_LOD0`, `Plants/Heliconia_##_LOD0`, `Plants/Agave_##_LOD0`, `Plants/Dune_##_LOD0`, `Plants/Oats_##_LOD0`, `Plants/Poppy_##_LOD0`.
- **Rocks & Stacks:** `Map/Tuff_##` (8 variants).
- **Buildings (`Homes`):** `Map/Town_house_2`, `Maps/Redwater/Meshes/Drum_beach_hut_0/1/2`, `Map/Sunbreak_Light`.
- **Landmarks (`Marks` & `Stands`):**
  - Central lagoon monument `{725, 545}` (`Stand` radius 36 inside lagoon pool): `Maps/Dam/Meshes/Town_fountain`, `Town_fountain_fish`, `Town_fountain_steps`.
  - NE lighthouse `{1225, 295}` (`Stand` radius 24): `Map/Sunbreak_Light`.
  - Exit-sign landmark `{1240, 465}`: `Maps/Dam/Meshes/Drum_sign_shortcut`.
  - Water boats: `Maps/Redwater/Meshes/Regatta_boat_3`, `Maps/Redwater/Meshes/Fishing_boat_Hope`, `Maps/Ship/Meshes/Duck_boat`.
  - Road cones (`Finds`): `Maps/Dam/Meshes/Drum_lost_cone`, plus coastal `Parasol_1/2`, `Deck_chairs`, `Rowing_boat_#`, `Drum_buoy_#`.

---

## 3. Proof & Measurements

### A. Bit-for-Bit Invariance on Original 13 Islands (200 games)
Command:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -pthread -Wshadow -Werror=shadow -I$S harness/tide/check_islands.cpp \
  $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,MoreIslands,Career,Waves,Events,Shape}.cpp -o /tmp/check_islands
/tmp/check_islands checksum 200
```
- **Before (start commit `befa6b4a`, `Maps=13, Throne=12`):** `original-200-games checksum=2a9c296c7086aac6 wins=145/200`
- **After Commit 1 (decoupled `Throne`, `Maps=13, Throne=12`):** `original-200-games checksum=2a9c296c7086aac6 wins=145/200`
- **After Island 14 (`Roundabout`, `Maps=14, Throne=13`):** `original-200-games checksum=2a9c296c7086aac6 wins=145/200`

### B. Roundabout 200-Game Robot Win Rates (`Health = 1.24f`)
Command:
```bash
/tmp/play 200 1 1 1 12 <bot> <level>
```
| Robot | Level | Wins (200 games) | Avg Lives | Avg Minutes | Main Loss Waves |
|---|---|---:|---:|---:|---|
| Bot 1 (average) | Easy (0) | 100% | 30.5 | 10.6 | none |
| Bot 1 (average) | Medium (1) | 97% | 19.8 | 23.1 | 29:5, 25:1 |
| Bot 1 (average) | Hard (2) | 67% | 13.2 | 32.7 | 40:47, 25:5, 29:5 |
| Bot 1 (average) | Storm (3) | 12% | 2.0 | 33.6 | 40:86, 44:28, 30:9, 37:9 |
| Bot 2 (planner) | Hard (2) | 100% | 21.9 | 20.8 | none |
| Bot 4 (careful) | Hard (2) | 98% | 18.7 | 23.6 | 22:2, 27:1 |

### C. Full Checks (`check.sh`, `check_islands verify`, clang unity shadow check)
- `clang++ -std=c++20 -fsyntax-only -Wshadow-all -Werror=shadow-all` on unity build of all 12 plain `Tide*.cpp`: **0 warnings, 0 errors**.
- `/tmp/check_islands verify`: **`all island checks passed`**.
- `bash harness/tide/check.sh` (all 13 regular islands, including Roundabout):
  - `good  towers`
  - `good  merges`
  - `good  fuzz` (`40/40 games passed, 10 determinism replays checked, 0 failures`)
  - `good  level 1: the average robot wins 81% (should be 68 to 92)`
  - `good  level 2: the average robot wins 55% (should be 48 to 76)`
  - `good  level 3: the average robot wins 17% (should be 4 to 30)`
- **Fuzz fix included in its own commit (`Game/Source/WipeoutBuggy/TideDefense.cpp`):** `fuzz` seed 25 on `Short Cut` (`map=10`, wave 29) exposed a pre-existing car-rescue gap in `Match::Build()`: when rescuing a trapped car via `Escape = Route(Home, CarPos)`, `Build()` moved the car to `Escape.back()` whenever `Rolls(Escape.back())` held, without checking that `Route(Escape.back(), Home)` could actually get back to `Door()`. Checking `Route(Escape.back(), Home)` fixes seed 25 (`40/40` fuzz pass) with zero change to the 200-game invariance checksum (`2a9c296c7086aac6`).

---

## 4. What the Screen Needs (Hands-off UI/Unreal Files)

None of the hands-off files (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`) were edited.

1. **`Game/Source/WipeoutBuggy/MenuTide.cpp` lines 62–63 (`Tunes_[Tide::Maps]`):**
   Insert `{ "Ship", false }` (or `{ "Coast", false }`) for **Roundabout** ahead of `{ "Corn", true }` (which belongs to `The King's Stage` at `Tide::Throne`):
   ```cpp
   const FTune Tunes_[Tide::Maps] = { { "Coast", false }, { "Ship", false }, { "Corn", false }, { "Redwater", false }, { "Airport", false }, { "Coast", true }, { "Dam", true },
       { "Ski", false }, { "Ship", true }, { "Dam", false }, { "Moon", false }, { "Redwater", true }, { "Ship", false }, { "Corn", true } };
   ```
2. **`Game/Source/WipeoutBuggy/TidePaint.cpp` lines 519, 524, 608–628:**
   Already uses `Tide::Throne` dynamically (`Pages = (Tide::Throne + PerPage - 1) / PerPage`, `Need = Tide::Throne`, `Unlocked(Tide::Throne)`), so the third picker page and the Surfer King progress bar automatically update with zero logic edits. Optional comment tidy at line 608: `"behind the twelve islands"` -> `"behind the other islands"`.
3. **`Game/Source/WipeoutBuggy/TideIslandShow.cpp` (event visuals for `Happens::Roundabout`):**
   - Call `Tide::RingSpan(G.Road)` (from `TideMoreIslands.h`) to get `Span.Exit` and draw the warning ring in `Warn()` (line ~295):
     ```cpp
     case Happens::Roundabout: { const Tide::LoopSpan Span = Tide::RingSpan(G.Road); Fx->Disc(Place(G.Road.At(Span.Exit), .3f), 620.f, TideIslandShowLocal::Red, Glow * 1.3f); break; }
     ```
   - In `Play()` (line ~488): spin `Maps/Dam/Meshes/Drum_sign_shortcut` (existing prop) at `G.Road.At(Span.Exit)` (`FRotator(0, Clock * 240.f, 0)`) and pulse `Fx->Ring(...)` with `Noise("BumperBoing", .6f)` when `A.Done` grows.
4. **`docs/tower-defense.md` & browser sprites:**
   When Unreal runs, regenerate island sprite for `Roundabout` (`-TideOnly=isles -TideFrom=12`) via `harness/tideweb/sprites.py` & `pack.py`; `TideBoard.cpp` saves by island name (`ScoreKey`), so existing players' `The King's Stage` progress is preserved automatically.

### What Stays Unproven
- Unreal 3D rendering of `Roundabout` (`TideLooks.cpp` theme and `TideIslandShow.cpp` spinning sign) was checked by reading/matching verified asset names from `TideLooks.cpp`, not compiled or rendered in Unreal Engine in this Linux headless environment.
- Islands 15 (changing road) and 16 (two tanks) are queued next after Road Trip Job 22.
