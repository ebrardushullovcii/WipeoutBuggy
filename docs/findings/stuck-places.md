# Places where things get stuck (all eight maps)

Findings from a systematic agent audit on 25 December 2026 across all 8 maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`). Nothing in here changes map layouts or `data/` balance tables; the seven code bugs found during this audit are fixed in [PR #390](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/390), and all map-layout and wave-schedule issues are reported below with coordinates, seeds, and reproduction steps.

> **The chests are repaired since 28 December.** All 96 spots were driven at with a new buggy, 14 moved, and the game goes by `data/map_loot_spots.csv` now. The spot numbers and places of chests below are the old ones.

## Scope and method

Every check ran on the headless C++ harness (`harness/build/play`) against all 8 exported solid-ground maps (`harness/maps/*.bin`) and all 9 walking grids (`data/ground-*.bin.gz`, including `ground-airport-flight9.bin.gz`):

- **Exhaustive static sweep (all 8 maps):**
  - Every marked tower square (**296 squares** total): distance to every road (`31 m` and `38 m` radii), road height delta, walkable-cell coverage, `FBuildRules::Look()` ("build anywhere") status, `ARoundGame::CanBuild()` for every Ready tower, `TowerFit::Room()` runway clearance for `RampTower` and `LifeguardPost`, and `FRouteFinder` car reachability.
  - Every map loot spot (**96 spots** total): `DropAround()` edge score, `bGold` flag, ground-height mismatch (`z - ground_z`), `FWalkGrid::CanWalk()`, and `FRouteFinder` car reachability.
  - Every road (**32 roads** total), metre by metre: `CanWalk()`, `Left()`, road width (`Room()`), and vertical cliff jumps.
  - Every `FWalkGrid` water stage and all **17 gates** (`-1` direct to tank at `2 m` stride, gates `0..15` at `6 m` stride), plus an exact NumPy scan of all 9 `data/ground-*.bin.gz` grids for walkable cells with zero downhill neighbours.
- **Live multi-seed full rounds (96 rounds total, 12 per map):**
  - **64 Normal 30-wave Medium rounds** (`seeds 1..8`, `skill 0.9`, 32 towers, full star/chest chasing).
  - **32 Normal 32-wave Easy rounds** (`seeds 101..104`, including endless waves 31–32 and late bosses/map events).
  - Tracked every surfer (`OOR` out-of-reach >10 s, `STILL` <2.5 m over 12 s, `CIRCLE` >=15 m path with <5 m net displacement over 15 s), every tower square's live surfer-seconds within `31 m` and `38 m`, every map & dropped chest (opened vs. missed), and every XP star (collected vs. faded unreachable).
  - Note: Surfers in `HitTank` standing against the solid tank wall (`r < 18 m`), `MelonDad` stopping intentionally at `ThrowFrom` (`45 m`), `Beachcomber` running back along his road with a full sack, `ChainSurfer` circling the car, and `LordThermidor` crab-stepping were verified as intended behaviour and excluded from stuck counts.

---

## Worst first: code bugs fixed in PR #390

All seven code bugs below are fixed with one commit per finding in [PR #390](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/390):

| # | Severity | Code location | What went wrong | Failing case(s) before fix | Before -> After (verified) |
|---|---|---|---|---|---|
| 1 | **High** | [`Crowd.cpp:1032-1045`](../../Game/Source/WipeoutBuggy/Crowd.cpp#L1032-L1045) | `ESurferMood::Slide` (`ACrowd::Push`, e.g. `WaterCannon` Flood Wave / `GiantFan`) slid armored surfers backwards past road start (`m = 0`) with no `Grid.CanWalk()` check, pushing them 30–90 m into deep water or behind walls (`OOR`). | `Coast` s1 w21 `@(-167.5, -57.8)` & w29 `@(250.9, 13.4)` (**3,737** OOR in 8 seeds); `Redwater` s1 w29 `@(263.4, -75.8)` (**147** OOR); `Corn` s6 w22 `@(-309.6, 56.4)`; `Airport` s7 w25 `@(-108.0, -6.3)`; `Ship` s1 w29 `@(202.2, -195.7)`; `Moon` s6 w29 `@(-4.5, 315.1)`. | Non-tank OOR: `Coast s1` **301 -> 0**; `Redwater s1` **19 -> 1**. |
| 2 | **High** | [`CrowdWalk.cpp:324-336`](../../Game/Source/WipeoutBuggy/CrowdWalk.cpp#L324-L336) | `ACrowd::Heading()` never checked `Grid.CanWalk()` ahead of smoothed `Down` or 2x2-downsampled `Rough` gate vectors (unlike `ACrowd::Trails()`), steering roaming surfers straight over cliffs (`Z - Floor > 130 cm` -> `KnockDown` -> `OOR`). | **7,688** starting cells across 7/8 maps walked off cliffs in static `WalkGrid` simulation (`Dam`: 6,959; `Coast`: 290; `Redwater`: 199; `Ship`: 151; `Corn`: 60; `Airport`: 23; `Moon`: 6). | Total `WalkGrid` failures: **7,772 -> 168 (-97.8%)** (`Corn 60->0`, `Airport 23->0`, `Moon 6->0`, `Coast 312->1`, `Dam 6,977->115`, `Ship 151->4`, `Redwater 243->48`). |
| 3 | **High** | [`DamFinale.h:62`](../../Game/Source/WipeoutBuggy/DamFinale.h#L62), [`DamFinale.cpp:179`](../../Game/Source/WipeoutBuggy/DamFinale.cpp#L179), [`Crowd.cpp:761`](../../Game/Source/WipeoutBuggy/Crowd.cpp#L761) | `Crowd.cpp:761` passed raw `Round->Wave()` to `Grid.UseWave()`, while `data/ground-dam.bin.gz` uses the 15-wave schedule (`[1, 4, 7, 11, 15]`) mapped by `ADamFinale::WaveOfFifteen()`. On Normal 30-wave rounds, `WalkGrid` drained 3–15 waves early (dry `-50 m` at w15 vs. real mid-w30), sending roaming surfers underwater and letting `BuildAnywhere` place towers underwater. | `Dam` Normal waves 4–6 (15 m vs. 20 m lake), 7–13 (10 m vs. 15 m), 11–21 (5 m vs. 10 m), 15–30 (`-50 m` vs. 5–10 m). | `ADamFinale::GridWave()` keeps `WalkGrid` locked to the real lake stage across all round lengths and F1 stage overrides. |
| 4 | **High** | [`WalkGrid.cpp:80,88-105,157`](../../Game/Source/WipeoutBuggy/WalkGrid.cpp#L80-L157) | `FWalkGrid` water-edge (`>`) and diagonal/cm-rounding checks mismatched `art/map-coast/source/grid.py`, leaving **122 walkable cells** (`Coast`: 61, `Ship`: 34, `Redwater`: 22, `Dam`: 5) with `Far > 0` yet zero downhill neighbours so `Down()` and `Lowest()` returned zero and roaming surfers looped in place. | `Coast`: `(-5.5, 2.5) -> (-6.1, 4.3, z=0.6)` (22 cells, `net15=0.1 m`); `Redwater`: `(-7.5, 174.5) -> (-0.5, 173.7)` & `(-13.5, 170.5) -> (-13.3, 173.8)` (44 cells, `net15=0.0–0.6 m`). | Dead-minimum `LOOP_OR_WALL` cells across all 8 maps: **66 -> 0** (`Coast 22->0`, `Redwater 44->0`). |
| 5 | **Medium** | [`RoundGame.cpp:848-851`](../../Game/Source/WipeoutBuggy/RoundGame.cpp#L848-L851) | `ARoundGame::SurferBeaten()` only traced `Weapons->Floor()` for `bFlies || bBoss`. Regular surfers killed in `Fly`, `Held`, or `Ride` (tornadoes, rams, ramps, geysers, Moon `WHY` low-gravity) dropped XP stars permanently floating 4–15 m in mid-air (unreachable above 9 m pickup height). | `Moon` s1 w17 `@(-215.5, 69.3, z=28.0, gdz=9.3 m)` & s2 w17 `@(236.1, 71.5, gdz=9.9 m)` (**470** unreachable stars in 8 seeds); `Coast` s3 w24 `@(55.4, 120.7, gdz=10.5 m)` (**328**); `Redwater` s6 w24 `@(107.9, 158.0, gdz=11.2 m)`. | Floating stars (`gdz > 4 m`): `Coast s1` **54 -> 0**, `Corn s5` **4 -> 0**, `Moon s1` **16 -> 0**. |
| 6 | **Medium** | [`RunawayChest.h:99`](../../Game/Source/WipeoutBuggy/RunawayChest.h#L99), [`RunawayChest.cpp:65,156`](../../Game/Source/WipeoutBuggy/RunawayChest.cpp#L156) | `FRunawayChest::CanStand()` checked `Grid.CanWalk()` but ignored `ADriveMap::PlayMin..PlayMax` where `BuggyPawn` resets the car. On 5/8 maps (`Redwater`, `Corn`, `Airport`, `Ski`, `Moon`), the Runaway Chest fled out of bounds and dug in, dropping its 6 consolation XP stars outside the playable box (`in=0`). | `Redwater` s1 w13 `@(336.4, 291.3)`; `Corn` s5 w27 `@(-331.2, -287.7)`; `Airport` s1 w13 `@(240.2, -287.8)`; `Ski` s2 w16 `@(335.8, 211.7)`; `Moon` s3 w15 `@(119.9, -287.6)` (**153** out-of-bounds stars in 64 Medium rounds). | Out-of-bounds stars: `Redwater s1` **6 -> 0**, `Corn s5` **6 -> 0**. |
| 7 | **Low** | [`CornLanes.h:79-87`](../../Game/Source/WipeoutBuggy/CornLanes.h#L79-L87) | `FCornLanes::Spread()` rejects steps with `\|Z[i] - Z[j]\| > 0.84 * L + 0.3`, but `FCornLanes::Down()` omitted that guard, letting lane-following surfers steer straight across a steep drop. | Code mismatch between `CornLanes.h:79` and `CornLanes.h:140`. | Both functions now share the exact same steep-step guard. |

---

## Worst first: report-only map layout and schedule issues (not changed in code)

These require map geometry (`.blend` / exported markers) or `data/` schedule edits and are therefore **reported only**:

1. **`Dam` Road 4 opens 4.2 m underwater at Normal waves 19–20 (`data/wave_scaling.csv` vs. `data/finale.json`):** `wave_scaling.csv` sets `RoadsOpen = 4` at Normal wave 19, while `ADamFinale::WaveOfFifteen(19..20) = 10` keeps the lake at **10 m** until wave 21 (`WaveOfFifteen(21) = 11` drops it to 5 m). Road 4 starts at `(45.0, 275.0, z=5.8)`, so for two full waves surfers spawn on the water surface 4.2 m above the road bed and every dropped star and boss chest (`DropChest MISSED (55.2, 272.6, z=10.0)` in `s5 w19`, `286` faded stars `@(50.7, 267.7, z=10.0)` in `s1 w20`) sits in 4.2 m deep water where the car gets water-recovered (`MaxWaterDepth = 1.1 m`).
2. **Six jump-only roof/arch golden loot spots are unreachable by ground driving and missed 85–100% of the time across 96 rounds:**
   - `Coast` Loot #5 (`Gorge Flight`, `(21.0, -44.0, z=23.3)`): **0 / 16 opened (0%)**, `+13.4 m` above ground.
   - `Dam` Loot #11 (`Long jump`, `(52.9, -243.2, z=40.1)`): **0 / 17 opened (0%)**, `+12.9 m` above ground.
   - `Corn` Loot #4 (`(30.0, 214.0, z=27.3)`): **0 / 25 opened (0%)**, `+18.2 m` above ground.
   - `Moon` Loot #4 (`(64.0, -206.0, z=42.9)`): **0 / 22 opened (0%)**, `+27.3 m` above ground.
   - `Airport` Loot #4 (`(228.0, 16.0, z=17.6)`): **2 / 23 opened (9%)**, `+10.6 m` above ground.
   - `Redwater` Loot #11 (`Long jump`, `(-12.0, -203.0, z=15.4)`): **3 / 23 opened (13%)**, `+15.8 m` above ground.
   - `Ski` Loot #4 (`(107.5, 168.7, z=37.3)`): **4 / 26 opened (15%)**, `+8.1 m` above ground.
   - `Coast` Loot #11 (`Windmill`, `(66.0, 221.0, z=21.8)`): **6 / 31 opened (19%)**, `+10.5 m` above ground — also note `data/map_loot_spots.csv` lists `Coast_Loot_12` at `(66, 202)` while the level marker is at `(66, 221)` (**19 m offset**).
   *(Note: these are flagged `bGold = 1` as intentional jump spots, so human players with ramps/geysers may reach some of them, whereas `FRouteFinder` / the test car cannot; `Moon` Loot #4 at `+27.3 m` and `Corn` Loot #4 at `+18.2 m` should be checked in Unreal to confirm a human ramp line exists.)*
3. **`Corn` Site #23 (`(-109.6, 186.9, z=11.2)`) overlaps `Corn_Gnorman_1` (8.3 m away):** `FBuildRules::Look()` rejects it with `"Something is in the way"` (`Finds->IsTaken()`). Marked-square building bypasses `FBuildRules`, so a tower placed on Site #23 sits visually right beside/overlapping Gnorman's find spot.
4. **Remote tower squares with no road in 38 m and -75% to -92% live surfer traffic:** Most severe on **`Ski`** (**17 / 35** squares >38 m from any road; `#25` at 70.1 m gets `-85%` traffic, `#24` gets `-84%`, `#26` gets `-82%`, `#19` is 73.0 m away), **`Dam`** (`#15` `-91%`, `#13` `-91%`, `#12` `-85%`, `#14` `-82%`), **`Airport`** (**10 / 35** squares >38 m; `#23` `-92%`, `#21` `-82%`), **`Corn`** (`#13` `-84%`, `#15` `-79%`, `#12` `-76%`), **`Moon`** (`#10` `-80%`, `#11` `-79%`), **`Redwater`** (`#13` `-79%`, `#15` `-77%`), and **`Ship`** (7 squares >38 m from any road, though roaming surfers keep `#1/#5/#27/#39/#41` near median while `#4/#8/#13/#38/#43` drop to `-66%..-71%`).
5. **Marked squares where `RampTower` fails `CanBuild()` or `RampTower`/`LifeguardPost` has 0 m front or back drive-through runway:** **18 squares** fail `RampTower` (`Coast`: 9, `Ski`: 4, `Dam`: 3, `Corn`: 1, `Airport`: 1), and **7 squares** have a 0 m front or back runway on `LifeguardPost`/`RampTower` (`Coast` `#5, #6, #22, #34`; `Dam` `#20, #23`; `Airport` `#6`).
6. **`Dam` early-wave water-locked loot spots:** In waves 1–6 (lake at 20 m), `Loot #2` (`(-38.0, 238.0)`, 129 m across deep water), `Loot #4` (`(-58.0, 146.0)`, 40.5 m across water), and `Loot #5` (`(212.0, 238.0)`, 39.7 m across water) are surrounded by deep water (`ALootField::PlanWave()` can still pick them before the lake drops, though over a full 30-wave round after draining they open 68–100%).
7. **Residual 1-cell cliff/seam spots in `data/ground-*.bin.gz` after PR #390 (`168` cells total across 4 maps):** After PR #390 cuts `WalkGrid` failures by 97.8% (`7,772 -> 168`), a handful of narrow 1 m ledges on `Dam` (115 cells, e.g. `(-329.8, -51.0, z=42.6)` dam rim and `(-172.9, -154.2, z=42.5)`), `Redwater` (48 cells, e.g. `(209.8, -208.8)` and `(-285.7, 179.9)` canyon ledges), `Ship` (4 cells along upper-deck stairs `(15.0, 128.0)` / `(-42.9, 125.9)`), and `Coast` (1 cell) still sit adjacent to steep drops where a single continuous step can fall off the ledge.

---

## Per-map lists

Coordinates are in **map metres `(X, Y, Z)`** matching `data/map_*.csv` (game `Y = -MapY`). Live tower traffic is summed `surfer-seconds` within `31 m` (`hits_31m`) and `38 m` (`hits_38m`) across all 8 Medium 30-wave rounds (`live8`), compared against that map's median square.

### 1. Coast (35 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - **Behind Road 1 landing (`(-167.5, -57.8, z=5.1)` to `(-178.0, -58.6, z=2.6)`):** `WaterCannon` / `GiantFan` `Slide` pushed armored surfers off the beach into deep sea (`live8 s1 w21 t=853.3s` & `w24 t=1016.5s`, 1,240+ events across 8 seeds) — **fixed in PR #390** (`s1` non-tank OOR `301 -> 0`).
  - **Behind Road 2 landing (`(235.5, 18.3, z=2.1)` to `(253.6, 14.8, z=3.5)`):** Same `Slide` push off Road 2 (`live8 s1 w29 t=1478.9s` & `1558.9s`, `s2 w30 t=1892.2s`, 1,960+ events across 8 seeds) — **fixed in PR #390**.
  - **Behind Road 3 landing (`(-231.1, 169.8, z=2.3)`):** Same `Slide` push off Road 3 (`live8 s2 w27 t=1409.0s`, 74 events; `easy4 s102 w30 t=1221.9s`) — **fixed in PR #390**.
  - **Dead-minimum walk loop (`(-5.5, 2.5) -> (-6.1, 4.3, z=0.6)`):** 22 walkable cells looped forever (`net15 = 0.1 m`) due to `WalkGrid` diagonal/water mismatch — **fixed in PR #390** (`22 -> 0`).
  - **Roaming cliff drops (`(20.0, 108.2, z=17.0)`, `(-102.9, -73.3, z=1.0)`, `(183.0, 91.1, z=9.3)`):** 290 cells walked off cliffs in `Heading()` — **fixed in PR #390** (`290 -> 1`).
- **Tower squares with problems (live8 median `31 m` = 51,736):**
  - **Low traffic (`-65%..-67%`):** `#5 (13.0, 72.0, z=16.5)` (`16,983`, `-67%`), `#2 (60.4, 122.6, z=16.5)` (`17,350`, `-66%`), `#12 (71.7, 53.3, z=14.1)` (`17,343`, `-66%`), `#9 (34.8, 20.2, z=11.4)` (`18,049`, `-65%`), `#14 (87.3, 62.3, z=14.1)` (`18,086`, `-65%`).
  - **Fail `RampTower` `CanBuild()` (9 squares):** `#5 (13.0, 72.0)`, `#6 (-59.0, -35.0)`, `#18 (185.0, 39.0)`, `#19 (161.0, 6.0)`, `#20 (115.0, 92.0)`, `#21 (-137.0, 170.0)`, `#22 (-38.0, 83.0)`, `#34 (58.0, 258.0)`, `#35 (-6.0, 210.0)`.
  - **`LifeguardPost` 0 m runway (blocked front or back, 4 squares):** `#5` `(f=9, b=0)`, `#6` `(f=0, b=9)`, `#22` `(f=0, b=7)`, `#34` `(f=9, b=0)`.
- **Chests and XP stars:**
  - **Loot #5 (`Gorge Flight`, `(21.0, -44.0, z=23.3)`, gold):** opened **0 / 16 (0%)**, `+13.4 m` above ground (`live8 s4 w20 t=872.6s`, `easy4 s101 w1 t=28.0s`).
  - **Loot #11 (`Windmill`, `(66.0, 221.0, z=21.8)`, gold):** opened **6 / 31 (19%)**, `+10.5 m` above ground (`live8 s2 w25 t=1083.1s`). CSV `Coast_Loot_12` is at `(66, 202)` — **19 m south** of the `.bin` marker.
  - **Floating airborne XP stars:** 328 faded unreachable stars in `live8` (e.g. `s3 w24 @(55.4, 120.7, z=26.9, gdz=10.5 m)`, `s2 w30 @(2.8, 29.3, z=23.1, gdz=7.7 m)`) — **fixed in PR #390** (`s1` `54 -> 0`).

### 2. Redwater (35 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - **Behind Road 1/2/3 starts (`(263.4, -75.8, z=15.1)`, `(-263.0, -127.7, z=8.9)`, `(-263.9, 78.9, z=7.5)`):** `Slide` pushed armored surfers backwards past `m = 0` (`live8 s1 w29 t=1553.6s`, `s2 w23 t=997.9s`, `s1 w17 t=619.2s`; **147** OOR events across 8 seeds) — **fixed in PR #390** (`s1` `19 -> 1`).
  - **Dead-minimum walk loops (`(-7.5, 174.5) -> (-0.5, 173.7, z=13.7)` and `(-13.5, 170.5) -> (-13.3, 173.8, z=13.7)`):** 44 walkable cells looped forever (`net15 = 0.0–0.6 m`) — **fixed in PR #390** (`44 -> 0`).
  - **Canyon-rim cliff drops (`(209.8, -208.8, z=8.8)`, `(-285.7, 179.9, z=7.7)`, `(-59.0, -12.9, z=7.9)`):** 199 cells walked off cliffs before fix, reduced to **48** narrow 1 m canyon-rim cells after PR #390.
- **Tower squares with problems (live8 median `31 m` = 25,972):**
  - **No road in 38 m & lowest traffic:** `#13 (-9.0, -86.0, z=10.8)` (`road = 39.4 m`, `31m = 5,556` `-79%`, `38m = 8,646`), `#15 (9.0, -86.0, z=10.8)` (`road = 40.0 m`, `31m = 6,034` `-77%`, `38m = 9,511`).
  - **Low traffic (`-65%..-71%`):** `#12 (-9.0, -68.0, z=10.8)` (`7,521`, `-71%`), `#24 (-215.4, 107.6, z=7.8)` (`7,957`, `-69%`, `road = 35.1 m`), `#11 (-93.0, -102.2, z=11.7)` (`8,408`, `-68%`), `#14 (9.0, -68.0, z=10.8)` (`9,037`, `-65%`).
- **Chests and XP stars:**
  - **Loot #11 (`Long jump`, `(-12.0, -203.0, z=15.4)`, gold):** opened **3 / 23 (13%)**, `+15.8 m` above ground (`live8 s6 w22 t=832.4s`, `s1 w10 t=308.1s`).
  - **Out-of-bounds Runaway Chest stars:** 25 faded `in=0` stars in `live8` + 14 in `easy4` (e.g. `live8 s1 w13 @(336.4, 291.3)`, `s3 w18 @(345.7, 291.9)`, `s8 w24 @(-144.4, 291.0)`) — **fixed in PR #390** (`s1` `6 -> 0`).
  - **Floating airborne XP stars:** e.g. `live8 s6 w24 @(107.9, 158.0, z=14.2, gdz=11.2 m)` — **fixed in PR #390**.

### 3. Dam (43 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - **WalkGrid water stage desync (Normal waves 4–30):** `Crowd.cpp:761` drained `WalkGrid` 3–15 waves before `ADamFinale` drained the lake (sending roaming surfers into water and enabling `BuildAnywhere` underwater) — **fixed in PR #390**.
  - **Dam-wall & basin cliff drops (`(-168.8, 279.0, z=11.2)` 168 cells, `(-224.6, 158.8, z=17.5)` 40 cells, `(-38.9, 151.1, z=19.3)` 24 cells, `(-330.0, -52.0, z=42.6)`):** **6,959** starting cells walked off cliffs before fix; PR #390 reduces this by **98.4%** (`6,977 -> 115`, leaving only 100 narrow rim cells and 15 timeout cells).
  - **Behind Road 1/3 starts (`(-207.3, 147.5, z=18.0)`, `(-169.4, 238.8, z=15.4)`):** `Slide`/knockback `OOR` in `live8 s2 w24 t=1174.4s` & `w27 t=1496.0s` — **fixed in PR #390**.
  - **Road 4 spawns underwater at Normal waves 19–20 (report-only, `data/` schedule):** Road 4 starts at `(45.0, 275.0, z=5.8)` while the lake stays at `10.0 m` until wave 21 (`s1 w20`, `s5 w19`, `easy4 s101 w20`).
- **Tower squares with problems (live8 median `31 m` = 45,323):**
  - **Very low traffic (`-77%..-91%`, south-of-tank cluster):** `#15 (9.0, -82.0, z=26.2)` (`road = 38.3 m`, `31m = 3,997` `-91%`, `38m = 7,013`), `#13 (-9.0, -82.0, z=26.2)` (`road = 35.3 m`, `31m = 4,055` `-91%`), `#12 (-9.0, -64.0, z=26.2)` (`6,765`, `-85%`), `#14 (9.0, -64.0, z=26.2)` (`8,323`, `-82%`), `#41 (-35.0, -37.0, z=26.1)` (`9,371`, `-79%`), `#3 (-32.0, -8.0, z=26.1)` (`10,376`, `-77%`), `#40 (-49.0, -22.0, z=25.9)` (`10,500`, `-77%`).
  - **Fail `RampTower` `CanBuild()` (3 squares):** `#20 (232.0, 83.0, z=17.2)`, `#36 (39.0, 9.0, z=26.1)`, `#42 (38.0, -15.0, z=26.1)`.
  - **0 m back runway:** `#20` (`LifeguardPost` `f=9, b=0`) and `#23 (-172.5, 89.2, z=17.1)` (`RampTower` `f=9, b=0` and `LifeguardPost` `f=9, b=0`).
  - *(Note: `#19, #20, #22, #23, #24, #32, #33` are intentionally submerged in wave 1 and open as the lake drops; once dry they get `+211%..+442%` traffic.)*
- **Chests and XP stars:**
  - **Loot #11 (`Long jump`, `(52.9, -243.2, z=40.1)`, gold):** opened **0 / 17 (0%)**, `+12.9 m` above ground (`live8 s3 w8 t=384.4s`, `easy4 s102 w19 t=779.1s`).
  - **Early-wave water-locked loot spots (waves 1–6 while lake = 20 m):** `Loot #2 (-38.0, 238.0, z=27.0)` (`rf_dist = 129.0 m` across water), `Loot #4 (-58.0, 146.0, z=21.5)` (`40.5 m`), `Loot #5 (212.0, 238.0, z=28.4)` (`39.7 m`).
  - **Flooded Road 4 dropped chests & stars (waves 19–20):** `DropChest MISSED (55.2, 272.6, z=10.0)` (`live8 s5 w19 t=887.5s`) and `286` faded stars `@(50.7, 267.7, z=10.0, gdz=4.1 m)` (`live8 s1 w20 t=885.3s`, `easy4 s101 w20 t=852.8s`).

### 4. Ship (43 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - **Off-deck slide (`(202.2, -195.7, z=0.3)`):** `Slide` pushed `SurferKitchen` off Road 2 onto the outer hull/net above `ThrowBack`'s `z <= -0.5 m` threshold (`live8 s1 w29 t=1545.6s`) — **fixed in PR #390**.
  - **Deck-rail & stair cliff drops (`(15.0, 128.0, z=12.9)`, `(-42.6, 125.7, z=14.7)`, `(70.9, -127.6, z=12.8)`, `(-244.2, 31.3, z=20.4)`):** 151 cells walked off edges before fix — **fixed in PR #390** (`151 -> 4`).
- **Tower squares with problems (live8 median `31 m` = 26,421):**
  - **No road in 38 m (7 squares):** `#2 (-19.4, -100.9, z=12.8)` (`road = 71.9 m`, `-30%`), `#5 (-53.0, -94.0, z=13.9)` (`70.0 m`, `+0%`), `#41 (-34.0, -79.0, z=14.6)` (`57.2 m`, `+11%`), `#1 (-10.6, -85.1, z=12.8)` (`56.5 m`, `-3%`), `#4 (15.0, 103.0, z=12.8)` (`46.5 m`, `-66%`), `#27 (-11.5, -54.1, z=13.0)` (`41.5 m`, `-4%`), `#39 (-80.0, 22.0, z=13.8)` (`40.0 m`, `+0%`). *(Because Ship's deck is wide open, roaming surfers still feed the south-side sites near median, while the north-side sites starve.)*
  - **Lowest traffic (`-66%..-71%`, north side):** `#43 (-7.0, 86.0, z=16.1)` (`7,716`, `-71%`), `#38 (-31.0, 25.0, z=13.9)` (`8,011`, `-70%`), `#8 (-30.7, 89.5, z=15.0)` (`8,192`, `-69%`), `#4 (15.0, 103.0, z=12.8)` (`9,022`, `-66%`), `#13 (-3.6, 58.6, z=13.1)` (`9,038`, `-66%`).
- **Chests and XP stars:**
  - **Map loot spots:** All 12 map loot spots opened well (>50%) across all 12 seeds.
  - **Floating airborne XP stars:** 81 faded unreachable stars in `live8` + 47 in `easy4` (e.g. `live8 s2 w29 @(91.7, -0.2, z=25.5, gdz=8.3 m)`, `easy4 s102 w23 @(-214.2, -161.7, gdz=8.5 m)`) — **fixed in PR #390**.

### 5. Corn (35 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - **Behind Road 1 & Road 3 starts (`(-307.4, 64.6)` to `(-327.5, 73.7)` and `(-91.4, 292.0)` to `(-95.7, 323.6)`):** `Slide` pushed armored `SurferKitchen` and `TireRoller` 50–85 m behind road start off the walkable grid (`live8 s2 w24 t=1000.5s`, `s3 w26 t=1253.8s`, `s6 w22 t=901.9s`, `s7 w28 t=1402.6s`; 12 non-tank OOR events) — **fixed in PR #390**.
  - **WalkGrid cliff drops (`(32.9, -70.0)`, `(-214.7, -146.9)`):** 60 cells before fix — **fixed in PR #390** (`60 -> 0`).
  - **`FCornLanes::Down()` missing steep-step guard** — **fixed in PR #390**.
- **Tower squares with problems (live8 median `31 m` = 41,355):**
  - **Overlaps Gnorman (`Corn_Gnorman_1` at 8.3 m):** `#23 (-109.6, 186.9, z=11.2)` — `FBuildRules::Look()` reports `"Something is in the way"`.
  - **No road in 38 m & lowest traffic (`-76%..-84%`, south of tank):** `#13 (-9.0, -86.0, z=9.5)` (`road = 57.6 m`, `31m = 6,468` `-84%`), `#15 (9.0, -86.0, z=9.5)` (`road = 47.3 m`, `31m = 8,495` `-79%`), `#12 (-9.0, -68.0, z=9.5)` (`road = 41.4 m`, `31m = 9,881` `-76%`), `#1 (64.0, 12.8, z=13.4)` (`road = 38.6 m`, `-34%`).
  - **Low traffic (`-68%..-72%`):** `#4 (-41.0, -14.0, z=4.9)` (`11,652`, `-72%`), `#14 (9.0, -68.0, z=9.5)` (`11,916`, `-71%`), `#3 (-40.0, 14.0, z=5.8)` (`13,247`, `-68%`).
  - **Fail `RampTower` `CanBuild()`:** `#20 (86.0, -50.0, z=8.8)`.
- **Chests and XP stars:**
  - **Loot #4 (`(30.0, 214.0, z=27.3)`, gold):** opened **0 / 25 (0%)**, `+18.2 m` above ground (`live8 s1 w20 t=770.5s`, `easy4 s101 w18 t=600.5s`).
  - **Loot #9 (`(250.0, -100.0, z=5.3)`, normal):** opened **8 / 17 (47%)** (far corner of map, `live8 s4 w20 t=815.0s`).
  - **Out-of-bounds Runaway Chest stars:** 47 faded `in=0` stars in `live8` + 14 in `easy4` (e.g. `live8 s5 w27 @(-331.2, -287.7)`, `s7 w15 @(336.7, 289.4)`, `s3 w22 @(125.5, -285.5)`) — **fixed in PR #390** (`s5` `6 -> 0`).
  - **Floating airborne XP stars:** e.g. `live8 s3 w25 @(49.3, 74.2, z=16.8, gdz=10.8 m)` — **fixed in PR #390** (`s5` `4 -> 0`).

### 6. Airport (35 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - **Terminal / Flight 9 obstacle edge (`(-108.0, -6.3, z=8.4)`, `(-109.5, 1.8, z=8.4)`):** `Slide` pushed `SurferKitchen` and `RubberSurfer` into unwalkable geometry (`live8 s7 w25 t=1052.8s`, `s1 w28 t=1347.2s`, 6 events) — **fixed in PR #390**.
  - **WalkGrid cliff drops (`(-69.1, 2.1, z=4.3)`, `(108.9, 118.8, z=8.6)`):** 23 cells before fix — **fixed in PR #390** (`23 -> 0`).
  - *(Verified `ground-airport-flight9.bin.gz`: 2,374 raised-Z cells on Flight 9, 0 dead local minima, 0 blocked tower squares or loot spots.)*
- **Tower squares with problems (live8 median `31 m` = 35,495):**
  - **No road in 38 m (10 squares):** `#12 (25.0, 83.0, z=6.6)` (`road = 66.6 m`, `-55%`), `#14 (43.0, 83.0, z=6.6)` (`60.2 m`, `-47%`), `#13 (25.0, 65.0, z=6.6)` (`49.6 m`, `-37%`), `#27 (-9.0, -77.2, z=10.2)` (`47.8 m`, `+3%`), `#28 (9.0, -77.2, z=10.2)` (`45.6 m`, `+0%`), `#29 (0.0, -61.6, z=10.2)` (`43.9 m`, `+10%`), `#15 (43.0, 65.0, z=6.6)` (`43.4 m`, `-29%`), `#9 (-112.0, 70.4, z=9.2)` (`40.4 m`, `-4%`), **`#23 (-198.0, -75.0, z=7.9)` (`39.7 m`, `31m = 2,934` `-92%`!!)**, **`#21 (-146.0, -178.0, z=11.9)` (`39.5 m`, `31m = 6,270` `-82%`)**.
  - **Low traffic (`-74%` at 31 m):** `#33 (105.6, -206.9, z=11.1)` (`9,140` at 31 m, jumps to `80,656` at 38 m because `road = 35.0 m`).
  - **Fail `RampTower` `CanBuild()`:** `#18 (182.0, 78.0, z=10.6)`.
  - **0 m back runway (`f=9, b=0`) on both `RampTower` and `LifeguardPost`:** `#6 (-222.0, 102.0, z=6.6)`.
- **Chests and XP stars:**
  - **Loot #4 (`(228.0, 16.0, z=17.6)`, gold):** opened **2 / 23 (9%)** (0/14 in `live8`, 2/9 in `easy4`), `+10.6 m` above ground (`live8 s2 w14 t=508.3s`, `s8 w18 t=637.2s`).
  - **Out-of-bounds Runaway Chest stars:** 30 faded `in=0` stars in `live8` + 15 in `easy4` (e.g. `live8 s1 w13 @(240.2, -287.8)`, `s5 w18 @(-64.0, 287.2)`, `s7 w17 @(335.9, -283.2)`) — **fixed in PR #390**.
  - **Floating airborne XP stars:** e.g. `live8 s5 w25 @(118.7, 119.6, z=17.7, gdz=7.6 m)`, `easy4 s101 w23 @(-2.6, 41.8, z=19.0, gdz=9.0 m)` — **fixed in PR #390**.

### 7. Ski (35 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - Cleanest `WalkGrid` of all 8 maps (**0** static `WalkGrid` failures before and after fix, and only 1 non-tank OOR event across 12 live rounds at `(10.1, 14.9)` beside the tank).
- **Tower squares with problems (live8 median `31 m` = 10,330 — lowest median of all 8 maps):**
  - **17 of 35 squares are >38 m from any road:**
    - `#19 (112.0, 113.0, z=18.3)`: `road = 73.0 m`, `31m = 4,733` (`-54%`), `38m = 7,987`.
    - **`#25 (-198.0, -89.0, z=32.1)`**: `road = 70.1 m`, `31m = 1,513` (**`-85%`**), `38m = 2,455`.
    - `#12 (-1.0, 73.0, z=8.2)`: `road = 56.6 m`, `31m = 6,842` (`-34%`).
    - **`#26 (-198.0, -107.0, z=32.1)`**: `road = 54.4 m`, `31m = 1,848` (**`-82%`**), `38m = 3,248`.
    - `#21 (-152.0, -92.0, z=23.2)`: `road = 54.0 m`, `31m = 7,259` (`-30%`), also **fails `RampTower`**.
    - `#9 (-72.0, 96.4, z=11.1)` (`53.1 m`, `-39%`), `#14 (17.0, 73.0, z=8.2)` (`52.3 m`, `-38%`), `#30 (146.4, -105.1, z=22.5)` (`51.5 m`, `z_diff = -9.8 m`), `#32 (120.5, -50.2, z=13.2)` (`51.4 m`, `-20%`), `#18 (150.0, 104.0, z=22.4)` (`48.9 m`), `#17 (165.1, 137.2, z=34.2)` (`47.1 m`, `-31%`), `#7 (-137.5, 121.1, z=25.2)` (`44.3 m`), `#13 (-1.0, 55.0, z=8.2)` (`42.1 m`), **`#24 (-139.5, -187.1, z=35.6)` (`40.2 m`, `z_diff = +8.9 m`, `31m = 1,655` `-84%`)**, `#11 (-63.0, 80.8, z=11.1)` (`39.0 m`), `#35 (178.0, -116.0, z=29.3)` (`39.0 m`), `#33 (111.5, -65.8, z=13.2)` (`38.5 m`).
  - **Fail `RampTower` `CanBuild()` (4 squares):** `#6 (-184.0, 160.0, z=35.4)`, `#21 (-152.0, -92.0, z=23.2)`, `#31 (149.6, -122.9, z=22.5, z_diff=-9.8 m)`, `#34 (102.0, -114.0, z=20.4)`.
- **Chests and XP stars:**
  - **Loot #4 (`(107.5, 168.7, z=37.3)`, gold):** opened **4 / 26 (15%)** (4/16 in `live8`, 0/10 in `easy4`), `+8.1 m` above ground (`live8 s3 w4 t=126.6s`, `easy4 s101 w19 t=622.2s`).
  - **Out-of-bounds Runaway Chest stars:** 36 faded `in=0` stars in `live8` + 15 in `easy4` (e.g. `live8 s2 w16 @(335.8, 211.7)`, `s3 w18 @(-340.1, -72.1)`, `s4 w21 @(-339.8, 281.0)`) — **fixed in PR #390**.
  - **Floating airborne XP stars:** e.g. `easy4 s104 w25 @(169.1, 36.1, z=29.2, gdz=10.7 m)` — **fixed in PR #390**.

### 8. Moon (35 sites, 12 loot spots, 4 roads)

- **Surfers getting stuck / out of reach:**
  - **Behind Road 4 start (`(26.4, 292.0)`, `(-4.5, 315.1)`, `(8.4, 314.4)`) and crater rim beside Road 3 (`(-8.3, -118.1, z=17.5)`):** `Slide` pushed armored `SurferKitchen` off Road 4/3 (`live8 s4 w25 t=1074.1s`, `s6 w27 t=1358.4s`, `s6 w29 t=1648.0s`; 6 non-tank OOR events) — **fixed in PR #390**.
  - **WalkGrid cliff drops:** 6 cells before fix — **fixed in PR #390** (`6 -> 0`).
- **Tower squares with problems (live8 median `31 m` = 41,683):**
  - **No road in 38 m & lowest traffic (`-73%..-80%`, west/southwest cluster):** **`#10 (-121.0, -31.2, z=16.6)`** (`road = 39.3 m`, `31m = 8,293` `-80%`, `38m = 13,036`), `#11 (-103.0, -31.2, z=16.6)` (`road = 37.1 m`, `8,722`, `-79%`), `#9 (-112.0, -15.6, z=16.6)` (`10,250`, `-75%`), `#5 (-46.0, -26.0, z=19.7)` (`11,375`, `-73%`), plus `#29 (39.0, 83.2, z=14.5)` (`road = 38.6 m`, `-12%`).
- **Chests and XP stars:**
  - **Loot #4 (`(64.0, -206.0, z=42.9)`, gold):** opened **0 / 22 (0%)**, **`+27.3 m` above ground** (`live8 s1 w24 t=977.2s`, `s7 w29 t=1420.7s`, `easy4 s101 w6 t=171.3s`).
  - **Floating XP stars during `WHY` low-gravity event (waves 17 & 30):** **470** faded unreachable stars in `live8` + 43 in `easy4` (`live8 s2 w17 @(-248.4, 80.6, z=25.3, gdz=7.0 m)`, `s1 w17 @(-215.5, 69.3, z=28.0, gdz=9.3 m)`, `s2 w17 @(236.1, 71.5, z=25.2, gdz=9.9 m)`, `easy4 s101 w30 @(-242.8, 77.2, gdz=7.5 m)`) — **fixed in PR #390** (`s1` `16 -> 0`).
  - **Out-of-bounds Runaway Chest stars:** 15 faded `in=0` stars in `live8` (e.g. `live8 s3 w15 @(119.9, -287.6)`, `s6 w22 @(-337.3, 42.8)`) — **fixed in PR #390**.

---

## Reproducing the findings

A small seeded scenario file is included at [`harness/scenarios/stuck-places.txt`](../../harness/scenarios/stuck-places.txt) covering the main failing cases (`Coast` Flood Wave slide off Road 2, `Coast` off-road `WalkGrid` roaming, `Dam` Road 4 flooded at Normal waves 19–20, `Moon` wave-17 `WHY` floating stars, and `Redwater` wave-13 Runaway Chest edge chase):

```bash
python3 harness/harness.py build
python3 harness/harness.py run harness/scenarios/stuck-places.txt
```

To check data consistency:

```bash
node sim/check-data.mjs
```

## What was tested and what was not tested

- **Tested:** All 8 exported maps in the Linux clang headless harness (`harness/build/play`), all 296 tower squares, all 96 map loot spots, all 32 roads, all 9 `data/ground-*.bin.gz` grids across every water stage and 17 gates, 96 full live rounds (64 Medium 30-wave + 32 Easy 32-wave), `node sim/check-data.mjs`, `python3 harness/harness.py saves` (37/37), `harness/scenarios/stuck-places.txt`, `first-look.txt`, `against-unreal.txt`, and apples-to-apples before/after verification of all 7 fixes in PR #390.
- **Not tested:** Unreal Engine Editor, Windows packaged build (`Build.ps1`), visual inspection of human ramp/geyser approaches to the jump-only golden roof loot spots (`Coast` #5/#11, `Redwater` #11, `Dam` #11, `Corn` #4, `Airport` #4, `Ski` #4, `Moon` #4), or manual human driving in Unreal.
