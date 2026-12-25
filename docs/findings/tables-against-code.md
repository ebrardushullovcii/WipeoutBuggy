# Tables against code audit (`data/*.csv` vs `Game/Source/WipeoutBuggy`)

**Findings by an agent, 25 December 2026.** Not decided by the owner. Full audit of all 75 CSV tables in `data/` against the C++ game code in `Game/Source/WipeoutBuggy/` (and `Game/Config/DefaultBuggy.ini`) on `next` (`d8ec6f49`). **No files in `data/` or `Game/Source/` were changed** — table and gameplay discrepancies are reported below, and `sim/check-data.mjs` was extended so new table-vs-code drift fails CI immediately while pre-existing findings are surfaced under `node sim/check-data.mjs todo`.

---

## Summary of findings

| # | Class | Table(s) | Summary |
|---|---|---|---|
| 1 | Silent override + unread columns | `data/items.csv` | 6 of 18 columns (`PerWave`, `Uses`, `Seconds`, `Speed`, `WakeCount`, `Ready`) are never read in C++, and `Goat.WorksAfter = 0.5` is silently replaced by hardcoded `0.4` s |
| 2 | Silent clamp | `data/weapon_levels.csv`, `data/tower_stats.csv`, `data/rules.csv` | 6 `Slow`/`BigSlow` values (`0.60`–`0.70`) exceed `rules.MostSlow = 0.55` and are silently clamped to `0.55` against normal surfers (`SlowTaken = 1`) |
| 3 | Silent clamp | `data/cars.csv`, `data/garage_stats.csv` | `SoftGroundSlowdown` hits the `0.5` surface floor in `FCarInfo::Drive` on 9 of 15 cars; on 5 cars, paid Tires upgrades stay silently clamped on Mud/Water |
| 4 | Silent override / ignored stats | `data/weapon_levels.csv` | `Interval` is ignored on 4 continuous weapons (`InflatableFlamingo`, `FireTrail`, `SunscreenSlick`, `SlipAndSlide`); `Bounces = 1` on `BoomerangSurfboard`/`StormGrid` and `Seconds = 0.5` on `GhostArmy` are unread |
| 5 | Unread rows (Ready features) | `data/merge_effect_stats.csv` | 17 rows for `Tsunami` (13) and `Pinball` (4) are never read in C++ (neither merge effect exists in code, even though both super weapons are `Ready = True`) |
| 6 | Unreachable row + dangling ref | `data/find_spots.csv` | `SaltRush_Cart` (`CartWheel` #4) uses `Map = SaltRush` (a race track, not in `maps.csv`), where `AFinds` never runs; `CartWheel` #3 is absent from `find_spots.csv` |
| 7 | Unread rows on Ready towers | `data/tower_stats.csv` | `Lighthouse_Base_0_Interval = 1` and `LifeguardPost_Base_0_Interval = 2` are never read by `GlareAct.cpp` / `WhistlerAct.cpp` |
| 8 | Unread rules | `data/rules.csv` | `DragDamageShare = 1` and `EndlessBossEvery = 5` are never read in C++ (`sim/` only) |
| 9 | Unread strip/paint rows | `data/strips.csv`, `data/strip_paints.csv` | 10 strips (loaded eagerly on `BeginPlay`) and 4 strip paints are never referenced in C++ |
| 10 | Silent fallback trap | `data/race_tracks.csv`, `data/weapon_levels.csv`, `data/wave_scaling.csv` | `RivalWait <= 0`, `Size <= 0`, and `XpMultiplier <= 0` are silently replaced with `1.0` instead of honoring `0` |
| 11 | Positional CSV parser | `data/merge_effect_stats.csv` | `WeaponMerge.cpp` reads columns by index (`Cells[0..3]`), ignoring column headers |
| 12 | C++ vs `sim/` column split | `data/boss_moves.csv` | C++ never reads the `Stat` column (looks up by row `Name`), while `sim/` reads `Stat`; 25 of 46 classic-boss rows have `Name != {Boss}_{Stat}` |
| 13 | Unread columns in C++ | `data/car_extras.csv`, `data/unlocks.csv`, `data/drivers.csv`, etc. | `car_extras.TowerBonus`, 12 of 14 `unlocks.Needs` driver challenge keys, `drivers.Stat = Random`, `towers.Squares`, `map_roads.BuggyDriveM`, `endless_waves.Step`, `strips.Columns`/`Rows`, and doc/tool columns are unread in C++ |
| 14 | Intentionally gated / shelved rows | `data/waves.csv`, `data/car_extras.csv`, `data/tank_hats.csv`, `data/secret_cars.csv` | 150 `waves.csv` rows have `Mode = Off`; 8 cars in `car_extras.csv`, `MoonCheese` in `tank_hats.csv`, and `ShoppingCart` in `secret_cars.csv` have `Ready = False` |

---

## Detailed findings, worst first

### 1. `data/items.csv`: 6 of 18 columns never read in C++, and `Goat.WorksAfter = 0.5` silently replaced by `0.4` s

- **Table:** `data/items.csv:2-3` (`Grandpa`, `Goat`):
  - Columns never read by `Items` C++: `PerWave` (`1`), `Uses` (`15`), `Seconds` (`30`), `Speed` (`14`), `WakeCount` (`4`), `Ready` (`True`).
  - Silently replaced value: `data/items.csv:3` sets `Goat.WorksAfter = 0.5`.
- **Code:**
  - `Game/Source/WipeoutBuggy/Items.h:76,82-83,94`: hardcodes `PerWave = 1`, `SleepsBelow = 4`, `GoatButts = 15.f`, `GoatSeconds = 30.f`, `GoatSpeed = 14.f`, `bInGame = true`.
  - `Game/Source/WipeoutBuggy/Items.cpp:20,33-37,56,61`: hardcodes `Names[2] = { "Grandpa", "Goat" }`; `InData()` is only called for `Reach`, `Ring`, `WorksAfter` (slot 0 only), `HealthShare`, `BossShare`, `PushBack`, `StopSeconds`, `WakeReach`, `WakeSeconds`.
  - `Game/Source/WipeoutBuggy/ItemActs.cpp:18,173,180,202`: `GoatRuns` never calls `InData(1, "WorksAfter")`; it uses `constexpr float GoatWakes = .4f` (20% faster than the table's `0.5` s).
- **Impact:** Editing `PerWave`, `Uses`, `Seconds`, `Speed`, `WakeCount`, `Ready`, or `Goat.WorksAfter` in `data/items.csv` has zero effect in the game. Setting `Ready = False` does not disable either item.
- **How to repeat:**
  - Static check: `node sim/check-data.mjs todo` (lists all 6 unread `items.csv` columns).
  - Code inspection: `rg -n 'InData\(' Game/Source/WipeoutBuggy/`.

### 2. `Slow` / `BigSlow` values above `rules.MostSlow = 0.55` silently clamped on normal surfers

- **Table:**
  - `data/rules.csv:33`: `MostSlow = 0.55`.
  - `data/weapon_levels.csv:99-101`: `BlackHoleDrain_3` (`Slow = 0.6`), `BlackHoleDrain_4` (`Slow = 0.65`), `BlackHoleDrain_5` (`Slow = 0.7`).
  - `data/weapon_levels.csv:161`: `AlienAbduction_1` (`Slow = 0.7`).
  - `data/weapon_levels.csv:164`: `SlipAndSlide_1` (`Slow = 0.6`).
  - `data/tower_stats.csv:239`: `Whirlpool_Base_0_BigSlow = 0.65`.
- **Code:**
  - `Game/Source/WipeoutBuggy/Crowd.cpp:1579-1583` (`ACrowd::Chill`): `Share = FMath::Min(Round->Rule("MostSlow"), Share * S.Info->SlowTaken);`.
  - Called via `Arsenal.cpp:703` (`Touch`, invoked by `Strike` in `WeaponBlackHoleDrain.cpp:282`, `WeaponAlienAbduction.cpp:256`, `WeaponSlipAndSlide.cpp:249`) and `GurgleAct.cpp:269,289,299`.
- **Impact:** Against normal surfers (`SlowTaken = 1.0`), any `Slow` above `0.55` is silently reduced to `0.55`. `BlackHoleDrain` levels 3, 4, and 5 therefore deal identical slow (`0.55`) to standard crowds; values above `0.55` only take effect against slow-resistant enemies (`SlowTaken < 1.0`, such as bosses at `0.5`).
- **How to repeat:**
  - Static check: `node sim/check-data.mjs todo`.
  - Harness scenario: `python3 harness/harness.py run harness/scenarios/tables-against-code.txt` (variants `BlackHoleDrain_Slow_070`, `BlackHoleDrain_Slow_055`, `BlackHoleDrain_Slow_070_Unclamped` — see Measured Harness Results below).

### 3. `SoftGroundSlowdown` hits the `0.5` surface floor in `FCarInfo::Drive`, nullifying early Tires upgrades on Mud/Water

- **Table:** `data/cars.csv` (`SoftGroundSlowdown` column) and `data/garage_stats.csv` (`Stat = SoftGroundSlowdown`).
- **Code:**
  - `Game/Source/WipeoutBuggy/GameData.cpp:394-399` (`FCarInfo::Drive`):
    ```cpp
    for (FBuggySurface* S : { &T.Sand, &T.Mud, &T.Water })
    {
        S->TopSpeed = FMath::Max(1.f - (1.f - S->TopSpeed) * Slow, 0.5f);
        S->Accel    = FMath::Max(1.f - (1.f - S->Accel)    * Slow, 0.5f);
        S->Grip *= Grip;
    }
    ```
  - `Game/Config/DefaultBuggy.ini:6-8`: `Sand` (`TopSpeed=0.87, Accel=0.84`), `Mud` (`TopSpeed=0.74, Accel=0.76`), `Water` (`TopSpeed=0.78, Accel=0.82`).
- **Impact:** Any `SoftGroundSlowdown` above `1.923` (`Mud.TopSpeed`), `2.083` (`Mud.Accel`), `2.273` (`Water.TopSpeed`), `2.778` (`Water.Accel`), or `3.125` (`Sand.Accel`) is silently floored at `0.5`.
  - Base `SoftGroundSlowdown` hits this floor on 9 of 15 cars (`Buggy` 2.5, `Motorcycle` 2.9, `BumperCar` 2.2, `SwanBoat` 2.2, `Dragster` 3.2, `StretchLimo` 2.1, `RunawayPiano` 2.8, `LostLuggage` 3.2, `FlyingSaucer` 2.4).
  - On 5 cars, **paid Tires garage upgrades** lower `SoftGroundSlowdown` while staying above `1.923`, so Mud/Water speed stays pinned at `0.5` across multiple upgrade levels:
    - `Motorcycle`: Tires levels 0–6 (`2.9` → `2.47` at L2 → `2.03` at L5) all stay clamped to `0.5` on `Mud.TopSpeed` (and L0–L4 on `Mud.Accel` & `Water.TopSpeed`).
    - `Dragster` & `LostLuggage`: Tires levels 0–4 (`3.2` → `2.35` at L2) stay clamped to `0.5` on `Mud.TopSpeed`, `Mud.Accel`, and `Water.TopSpeed` (base `3.2` also clamps `Sand.Accel`).
    - `RunawayPiano`: Tires levels 0–4 (`2.8` → `2.05` at L2) stay clamped to `0.5` on `Mud.TopSpeed`.
    - `FlyingSaucer`: Tires levels 0–4 (`2.4` → `2.04` at L2) stay clamped to `0.5` on `Mud.TopSpeed`.
  - *(Those upgrades still improve `Sand.TopSpeed`, where the clamp threshold is `3.846`.)*
- **How to repeat:** `node sim/check-data.mjs todo` (checks `garage_stats.csv` against `DefaultBuggy.ini` `Mud.TopSpeed`).

### 4. `data/weapon_levels.csv`: `Interval`, `Bounces`, and `Seconds` ignored or hardcoded on 6 Ready weapons

- **Table & Code:**
  - `InflatableFlamingo` (`data/weapon_levels.csv:127-131`): `Interval` drops `1.6 → 1.4 → 1.3 → 1.2 → 1.1` across levels 1–5, but `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:43` returns `false` and `MoveBirds` (`:1148,1183`) hardcodes `Pace = 160.f` deg/s and `Rest = T + 1.2` s.
  - `FireTrail` (`data/weapon_levels.csv:32-36`): `Interval = 0.2` at all 5 levels, but `ArsenalWeapons.cpp:36` is a no-op (`return true;`) and `MoveFire` (`:789`) hardcodes `F.Next = T + 0.25` s (25% slower tick than the table).
  - `SunscreenSlick` (`data/weapon_levels.csv:117-121`): `Interval = 0.25` at all 5 levels, but `WeaponSunscreen.cpp:62,153` ignores `Interval` and hardcodes per-surfer rest `Rest = T + 0.5` s.
  - `SlipAndSlide` (`data/weapon_levels.csv:164`): `Interval = 0.25`, but `WeaponSlipAndSlide.cpp:41,244,249` ignores `Interval` and hardcodes `Portion = 0.5` s (scaling `Damage` by `0.5` as DPS).
  - `BoomerangSurfboard` (`data/weapon_levels.csv:27-31`) & `StormGrid` (`data/weapon_levels.csv:160`): `Bounces = 1` is never read (`ArsenalWeapons.cpp:505-587`, `WeaponStormGrid.cpp`).
  - `GhostArmy` (`data/weapon_levels.csv:155`): `Seconds = 0.5` is never read (`WeaponGhostArmy.cpp` reads `StandSeconds = 12` from `data/merge_effect_stats.csv:23`).
- **How to repeat:** `python3 harness/harness.py run harness/scenarios/tables-against-code.txt` (`Flamingo_Interval_Default` vs `Flamingo_Interval_10x`).

### 5. `data/merge_effect_stats.csv`: 17 rows for `Tsunami` (13) and `Pinball` (4) are never read in C++

- **Table:**
  - `data/merge_effect_stats.csv:8-20`: `Tsunami_On`, `Tsunami_Enemies`, `Tsunami_TankLost`, `Tsunami_HeapMetres`, `Tsunami_DizzySeconds`, `Tsunami_CalmSeconds`, `Tsunami_SoakedTaken`, `Tsunami_SoakedSeconds`, `Tsunami_WeakShare`, `Tsunami_WeakSeconds`, `Tsunami_FlyerMetres`, `Tsunami_FlyerSeconds`, `Tsunami_BossMetres`.
  - `data/merge_effect_stats.csv:102-105`: `Pinball_On`, `Pinball_Hits`, `Pinball_PerWave`, `Pinball_ChestSeconds`.
  - Both `Tsunami` (`data/weapons.csv:37`) and `Pinball` (`data/weapons.csv:32`) are `Ready = True` in `weapons.csv` and `super_weapons.csv`.
- **Code:** Neither super weapon has an `FMergeEffect` / `FMergeAct` implementation anywhere in `Game/Source/WipeoutBuggy/` (the other 14 super weapons each have a dedicated `Weapon<Name>.cpp`). Because `WeaponMerge.cpp:129,140` iterates `FMergeEffect::All()`, none of these 17 rows even appear on the F1 `Merge effects` or `Merge numbers` pages.
- **How to repeat:**
  - Static check: `node sim/check-data.mjs todo`.
  - Harness scenario: `python3 harness/harness.py run harness/scenarios/tables-against-code.txt` (`Tsunami_Effect_On` vs `Tsunami_Effect_Off`).

### 6. `data/find_spots.csv:63` (`SaltRush_Cart`): dangling `Map = SaltRush` row that can never come up

- **Table:** `data/find_spots.csv:63` defines `SaltRush_Cart` (`Map = SaltRush`, `Kind = CartWheel`, `Number = 4`). Also note `find_spots.csv` defines `CartWheel` #1 (`Coast_Cart`, line 7), #2 (`Redwater_Cart`, line 16), and #4 (`SaltRush_Cart`, line 63), with no `CartWheel` #3 row in the table (relying on a level actor marker if placed on Dam).
- **Code:** `Game/Source/WipeoutBuggy/Finds.cpp:132-141` only runs inside `ARoundGame` (`RoundGame.cpp:142`) and filters rows by `R.Name("Map") != Round->MapName()`. `SaltRush` is a race track in `data/race_tracks.csv:2`, not a round map in `data/maps.csv`, and no race code spawns `AFinds` or reads `find_spots.csv`. As a result, `SaltRush_Cart` can never spawn, and `AFinds::WheelsFound` (`Finds.cpp:848`, which requires wheels 1–4) cannot reach 4 from `find_spots.csv`. (`ShoppingCart` in `data/secret_cars.csv:2` is currently `Ready = False`.)
- **How to repeat:** `node sim/check-data.mjs todo` and `rg -n 'CartWheel' data/find_spots.csv Game/Source/WipeoutBuggy/`.

### 7. `data/tower_stats.csv:335, 379`: `Interval` on Ready towers `Lighthouse` and `LifeguardPost` is never read

- **Table:** `data/tower_stats.csv:335` (`Lighthouse_Base_0_Interval = 1`) and `data/tower_stats.csv:379` (`LifeguardPost_Base_0_Interval = 2`). Both towers are `Ready = True` in `data/towers.csv:9-10`.
- **Code:** `ATowerActor::Think` (`TowerActor.cpp:959-975`) delegates to `Act->Think(...)` when an `Act` exists; `GlareAct.cpp` (`Lighthouse`) uses continuous beam ticking + `SweepSeconds`, and `WhistlerAct.cpp` (`LifeguardPost`) uses `GuardEvery`, `RingEvery`, `CarryEvery`, `RepairEvery`. Neither file reads `"Interval"` or calls `ShoreKit::Rest()`. *(Previously missed by `sim/check-data.mjs:249` because `"Interval"` appears in `TowerActor.cpp` for other towers.)*
- **How to repeat:**
  - Static check: `node sim/check-data.mjs todo`.
  - Harness scenario: `python3 harness/harness.py run harness/scenarios/tables-against-code.txt` (`Lighthouse_Interval_*`, `LifeguardPost_Interval_*`).

### 8. `data/rules.csv:8, 51`: 2 rules never read in C++

- **Table & Code:**
  - `data/rules.csv:8`: `DragDamageShare = 1` — read by `sim/` only; zero C++ references. (Matches `docs/decisions.md:230`: C++ tow-truck chain applies weapon damage once on release rather than scaling per-second drag damage.)
  - `data/rules.csv:51`: `EndlessBossEvery = 5` — checked by `sim/check-data.mjs` against `endless_waves.csv` length and read by `sim/`, but never read in C++; `GameData.cpp:333` cycles `Steps[(Extra - 1) % Steps.Num()]` directly by row count.
- **How to repeat:** `node sim/check-data.mjs todo`.

### 9. `data/strips.csv` (10 rows) and `data/strip_paints.csv` (4 rows) never referenced in C++

- **Table:**
  - `data/strips.csv` lines 7 (`Water_Mist`), 8 (`Puddle`), 10 (`Slush_Bits`), 11 (`Foam_Pop`), 12 (`Foam_Front`), 23 (`Spark_Spray`), 24 (`Twinkle`), 26 (`Fog_Creep`), 27 (`Cold_Breath`), 29 (`Smoke_Column`).
  - `data/strip_paints.csv` lines 3 (`River`), 4 (`DamLake`), 11 (`Bubblegum`), 28 (`Steam`).
- **Code:** `Game/Source/WipeoutBuggy/FxStrips.cpp:74-88,111-118` loads every row of `strips.csv` on `BeginPlay` and eagerly tries to load its material and allocate an `FInstancePool`, even though no C++ code ever requests those 10 strip names. The 4 paints are referenced by neither `strips.csv` nor any C++ file.
- **How to repeat:** `node sim/check-data.mjs todo`.

### 10. Silent `<= 0` fallback traps (currently no active row triggers them)

- **Code:**
  - `Game/Source/WipeoutBuggy/RaceData.cpp:100`: `if (T.RivalWait <= 0.f) T.RivalWait = 1.f;` — setting `RivalWait = 0` in `data/race_tracks.csv` to disable rubber-banding silently turns it full on (`1.0`).
  - `Game/Source/WipeoutBuggy/GameData.cpp:199`: `if (const float Z = R.Num("Size"); Z > 0.f) L.Size = Z;` — `Size <= 0` in `data/weapon_levels.csv` silently becomes `1.0`.
  - `Game/Source/WipeoutBuggy/GameData.cpp:317`: `if (const float X = R.Num("XpMultiplier"); X > 0.f) W.XpMultiplier = X;` — `XpMultiplier <= 0` in `data/wave_scaling.csv` silently becomes `1.0`.
- **Guard added:** `sim/check-data.mjs` now rejects `<= 0` in all three columns so no table edit can silently fall into these defaults.

### 11. `data/merge_effect_stats.csv`: positional column parsing ignores header names

- **Code:** `Game/Source/WipeoutBuggy/WeaponMerge.cpp:37-40` splits each line by `,` and reads `Cells[0]`, `Cells[1]`, `Cells[2]`, `Cells[3]` directly without looking up column headers (and without quote handling). Reordering or inserting a column in `data/merge_effect_stats.csv` would silently corrupt every value.

### 12. `data/boss_moves.csv`: C++ ignores `Stat` column and reads row `Name`, while `sim/` reads `Stat`

- **Table:** On the 5 original bosses (`data/boss_moves.csv:2-47`), 25 of 46 rows have `Name != {Boss}_{Stat}` (e.g., line 2 `SurfVan_DropEvery` vs `DropEverySeconds`, line 17 `BoardGiant_Shield` vs `FrontDamageTaken`, line 41 `SurferKing_Step1` vs `FirstStepBelow`). All 124 rows for the 5 newer bosses (lines 48–171) have `Name == {Boss}_{Stat}`.
- **Code:** `BossMoves.h:20`, `BossMoves.cpp:22`, and `FreshBosses.cpp:62-64` construct `{Boss}_{Suffix}` and look up `Table("boss_moves").Find(Row)` by `Name` — the `Stat` column is never read in C++. Meanwhile `sim/load.mjs:75` indexes by `b.Stat`. This previously caused 7 false-positive `todo` entries in `sim/check-data.mjs` (now fixed by checking `boss_moves` against actual boss C++ keys).

### 13. Columns nobody reads in C++ (full inventory across all 75 tables)

| Table | Column(s) unread in C++ | Read by `sim/` or tools? | Notes |
|---|---|---|---|
| `data/items.csv` | `PerWave`, `Uses`, `Seconds`, `Speed`, `WakeCount`, `Ready` | `Uses`/`Seconds`/`Speed`/`PerWave` in `sim/`/tools; `WakeCount` nowhere | Hardcoded in `Items.h:76,82-83,94` & `Items.cpp:20` (see #1) |
| `data/car_extras.csv` | `TowerBonus` | `sim/` only | C++ switches on car `Name` (`NewCars.cpp`, `HomeCars.cpp`, `Trucks.cpp`) and reads `TowerBonusValue`/`Radius`/`Seconds` |
| `data/boss_moves.csv` | `Stat` | `sim/` only | C++ looks up by row `Name` (see #12) |
| `data/unlocks.csv` | `Needs` (12 of 14 driver challenges) | `sim/` partially | `Challenges.cpp:40-41` only checks `Needs` for `IdleWave` & `WinWithRepairs`; the other 12 driver unlocks (`SeaDives`..`JumpSecondsOnMap`) switch on hardcoded driver `Name` |
| `data/drivers.csv` | `Stat = Random` (`Kevin`, line 11) | `sim/` | `RoundGame.cpp:263` hardcodes `if (Driver != "Kevin")` by `Name` instead of `Stat == "Random"` |
| `data/endless_waves.csv` | `Step` | `sim/load.mjs:40` | `GameData.cpp:333` indexes by row position `(Extra - 1) % Steps.Num()` |
| `data/towers.csv` | `Squares` | `sim/` & tools | Every tower occupies 1 square in C++ |
| `data/map_roads.csv` | `BuggyDriveM` | `sim/` only | `RoadMap.cpp` reads `LengthM` and `StartZ`, not `BuggyDriveM` |
| `data/strips.csv` | `Columns`, `Rows` | `Game/Tools/` / art | `FxStrips.cpp:80` reads `FramesPerLook` and `Looks` |
| `data/balance_before.csv` | `Now`, `Why` | `sim/check-data.mjs`, `sim/balance-before.mjs` | `GameData.cpp:103` reads `Table`, `Row`, `Column`, `Before` |
| `data/race_tracks.csv` | `Art` | `Game/Tools/build_race.py`, `Import-Race.ps1` | Blender source path for race build scripts |
| `data/find_spots.csv` | `Where` | Tools/docs | Human location note |
| `data/garage_points.csv` | `PerWhat` | Nowhere | Human unit description |
| `data/rules.csv`, `race_rules.csv`, `endless.csv`, `finds.csv`, `surprises.csv`, `finale.csv`, `map_guards.csv`, `wheel_fields.csv` | `Unit`, `What` | Tools/docs | Human documentation columns |

### 14. Intentionally shelved or `Ready = False` rows (cannot come up in normal play)

- `data/waves.csv`: **150 of 1,670 rows** have `Mode = Off` (40 `N*`, 55 `R*`, 55 `D*`; `GameData.cpp:312-322` only loads map `WaveMode`s and `Playtest`).
- `data/car_extras.csv:3,5-11`: **8 of 15 cars** (`Motorcycle`, `TowTruck`, `IceCreamTruck`, `Lawnmower`, `BumperCar`, `SwanBoat`, `Dragster`, `StretchLimo`) have `Ready = False` (`Profile.cpp:245` gates them out, along with their 320 `garage_upgrades.csv` rows and 448+ `garage_stats.csv` rows).
- `data/tank_hats.csv:4`: `MoonCheese` has `Ready = False` (`TankHats.cpp:153,184`).
- `data/secret_cars.csv:2`: `ShoppingCart` has `Ready = False` (`Finds.cpp:955`).
- Special non-entity sentinels verified as intentional: `data/enemy_moves.csv:67` (`All_RobbedSeconds`, `Enemy = All`, read by `SpecialEnemies.cpp:506`) and `data/finale_things.csv` (`Surfer` holds passenger character slugs `coco`/`kip`/`luna`/`june`/`bo`/`finn` used as `Rider_<slug>` in `FinaleEnd.cpp:493`).

---

## Measured harness results (`harness/scenarios/tables-against-code.txt`)

Run on `audit/tables-against-code` (`d8ec6f49`) with `python3 harness/harness.py run harness/scenarios/tables-against-code.txt` (`seed: 1`, `rounds: 1`, Coast Medium wave 6, 25 s):

| Case | Setup | Measured result (`seed: 1`, 25 s) | Proof |
|---|---|---|---|
| `BlackHoleDrain_Slow_070` | `Damage=1`, `Slow=0.70`, `MostSlow=0.55` (default) | 18 beaten, 145 dmg, car lost 4 (lowest 97%), fell 61% / 28% / 11% | Baseline |
| `BlackHoleDrain_Slow_055` | `Damage=1`, `Slow=0.55`, `MostSlow=0.55` | 18 beaten, 145 dmg, car lost 4 (lowest 97%), fell 61% / 28% / 11% | Bit-for-bit identical to `0.70` (`MostSlow=0.55` silently clamps `0.60`/`0.65`/`0.70`) |
| `BlackHoleDrain_Slow_070_Unclamped` | `Damage=1`, `Slow=0.70`, `MostSlow=0.75` | 17 beaten, 145 dmg, car lost 15 (lowest 88%), fell 71% / 12% / 18% | Different outcome once the `MostSlow` ceiling is lifted |
| `Flamingo_Interval_Default` vs `Flamingo_Interval_10x` | `InflatableFlamingo_5.Interval = 1.1` vs `11` | Both: 19 beaten, 120 dmg (`InflatableFlamingo` 58%, `Bowling` 42%), car 100%, 0.2 min | Bit-for-bit identical (`Interval` is never read by `InflatableFlamingo`) |
| `Lighthouse_Interval_Default` vs `Lighthouse_Interval_10x` | `Lighthouse` on square 7, `Interval = 1` vs `10` | Both: 14 beaten, 143 dmg (`Lighthouse` 100%, 2.6 dmg/XP), car lost 68 (lowest 46%), 0.4 min | Bit-for-bit identical (`Interval` is never read by `GlareAct.cpp`) |
| `LifeguardPost_Interval_Default` vs `LifeguardPost_Interval_10x` | `LifeguardPost` on square 7, `Interval = 2` vs `20` | Both: 18 beaten, 123 dmg (`LifeguardPost` 100%, 2.5 dmg/XP), car lost 19 (lowest 85%), 0.3 min | Bit-for-bit identical (`Interval` is never read by `WhistlerAct.cpp`) |
| `Tsunami_Effect_On` vs `Tsunami_Effect_Off` | `Tsunami_On = 1` vs `0` | Both: 50 beaten, 315 dmg (`Tsunami` 90%, `Bowling` 10%), fell 72% / 11% / 7% / 11%, 0.1 min | Bit-for-bit identical (`merge_effect_stats` `Tsunami_*` rows are never read) |

---

## New checks added to `sim/check-data.mjs`

All checks pass (`node sim/check-data.mjs` exits `0`) without modifying any CSV in `data/`. Pre-existing findings above are routed to `node sim/check-data.mjs todo` so CI stays green while **any new regression fails immediately (exit `1`)** — and fixing any pre-existing gap shrinks `todo` cleanly without breaking CI.

1. **Extended cross-table references:** `merge_effect_stats` (`Weapon` -> `super_weapons`, `Name === Weapon_Stat`), `merged_looks` <-> `merged_towers`, `enemy_moves.Enemy` -> `enemies` (allowing `All`), `boss_tips.Name` -> bosses, `map_events`/`map_tricks`/`map_zones`/`wildlife`/`floating_things` -> `maps`, `map_guards.Map` -> `maps`/`race_tracks`, `find_spots.Map` -> `maps`, `finale_bosses.Enemy` -> `enemies`, `finale_cars`/`duck_places` -> `cars`/`secret_cars`, `race_belts`/`race_places` -> `race_tracks`, `race_rivals.Type` -> `race_types`, `race_tracks.OpensMap` -> `maps`, `secret_cars.Like` -> `cars`, `strips.Paint` -> `strip_paints`, `tank_hats` `Map`/`Foe`, and `weapons.LongerLastingStat` (`Reach`/`Damage`/`Seconds`/`Bounces`) + `LongerLastingShare` consistency.
2. **Code -> Table lookups:** verifies every C++ `Table("X")`, `Table("X").Find/Get("Y")`, `Rule("X")`, `FRaceData::Rule/PlainRule/TryRule("X")`, `FFinalePlan::Rule("X")`, `FMergeNumbers::Get/Value`, `FMapTables::Number/Lines/Zone/Zones`, `FMapValue`, `FBossMoves::Num/Usual`, and `FFreshBosses::Num` call points to an existing table/row.
3. **Columns & rows unread in C++:** comment-stripped, char-literal-safe C++ string extraction (independent of `data/README.md`) checking unread columns across all 75 tables + dedicated `items.csv` check, plus unread rows/stats in `rules`, `race_rules`, `finale`, `endless`, `finds`, `surprises`, `merge_effect_stats` (per merge file), `weapon_evolution_stats`, `boss_moves` (fixing the 7 legacy false positives), `enemy_moves`, per-tower `tower_stats.Interval`, `strips`, and `strip_paints`.
4. **Silently clamped/replaced values & unreachable rows:** `MostSlow` clamp on `weapon_levels.Slow` and `tower_stats` `Slow`/`IceRoadSlow`/`BigSlow`/`LimpSlow`, `SoftGroundSlowdown` `0.5` floor on paid Tires `garage_stats` upgrades against `DefaultBuggy.ini`, `race_tracks.RivalWait <= 0`, `weapon_levels.Size <= 0`, `wave_scaling.XpMultiplier <= 0`, `map_tricks.Value` outside `[Least, Most]`, `tower_bars.UpgradesOwned >= 6 + OffPathTiers`, and `waves.Mode` validation.

---

## Proposal: Soft-ground Tires upgrades on the five clamped cars (Finding #3)

**Proposal by an agent, 25 December 2026.** Not applied; no files in `data/` or `Game/Source/` changed.

### What every car pays (`data/garage_upgrades.csv`)

Every car pays the exact same garage points for the three soft-ground Tires levels (`SoftGroundSlowdown` + `SoftGroundGrip`):

| Tires level | Direct cost | Cumulative Tires cost (L1..Ln) | Card promise |
|---|---:|---:|---|
| **L2** | `55` pts | `85` pts | `"X% faster on sand with Y% more grip. Mud and water too"` |
| **L5** | `175` pts | `480` pts | `"X% faster on sand with Y% more grip. Mud and water too"` |
| **L7** | `290` pts | `1,000` pts | `"X% faster on sand with Y% more grip. Mud and water too"` |

### What the five clamped cars get today vs the other ten cars (for the same `55` / `175` / `290` pts)

`GameData.cpp:394-399` computes `TopSpeed = max(1 - (1 - S) * Slow, 0.5)` and `Accel = max(1 - (1 - A) * Slow, 0.5)` against `DefaultBuggy.ini:6-8` (`Sand = 0.87/0.84`, `Mud = 0.74/0.76`, `Water = 0.78/0.82`). `Mud.TopSpeed` clamps at `Slow >= 1.923`, `Mud.Accel` at `2.083`, `Water.TopSpeed` at `2.273`, and `Water.Accel` at `2.778`.

| Car (`Ready`) | Base `Slow` | L2 (`55` pts) `Slow` -> Sand / **Mud** / **Water** TopSpeed | L5 (`175` pts) `Slow` -> Sand / **Mud** / **Water** TopSpeed | L7 (`290` pts) `Slow` -> Sand / **Mud** / **Water** TopSpeed |
|---|---:|---|---|---|
| **`Motorcycle`** (`False`) | `2.90` | `2.47` -> `+9.0%` / **`+0.0%`** / **`+0.0%`** *(Mud Accel `+0.0%`)* | `2.03` -> `+8.4%` / **`+0.0%`** / `+10.7%` *(still clamped after `480` pts!)* | `1.60` -> `+7.6%` / `+16.8%` / `+17.1%` |
| **`Dragster`** (`False`) | `3.20` | `2.35` -> `+18.9%` / **`+0.0%`** / **`+0.0%`** *(Mud Accel `+0.0%`)* | `1.49` -> `+16.1%` / `+22.5%` / `+34.4%` | `0.64` -> `+13.7%` / `+36.1%` / `+27.8%` |
| **`LostLuggage`** (`True`) | `3.20` | `2.35` -> `+18.9%` / **`+0.0%`** / **`+0.0%`** *(Mud Accel `+0.0%`)* | `1.49` -> `+16.1%` / `+22.5%` / `+34.4%` | `0.64` -> `+13.7%` / `+36.1%` / `+27.8%` |
| **`RunawayPiano`** (`True`) | `2.80` | `2.05` -> `+15.3%` / **`+0.0%`** / `+9.8%` *(Mud Accel `+1.6%`)* | `1.31` -> `+13.1%` / `+31.9%` / `+29.7%` | `0.56` -> `+11.8%` / `+29.6%` / `+23.2%` |
| **`FlyingSaucer`** (`True`) | `2.40` | `2.04` -> `+6.8%` / **`+0.0%`** / `+10.2%` *(Mud Accel `+2.1%`)* | `1.68` -> `+6.4%` / `+12.6%` / `+14.4%` | `1.32` -> `+6.0%` / `+16.6%` / `+12.6%` |
| *Other 10 cars (comparison):* | | | | |
| `Buggy` (`True`, L0 partial clamp) | `2.50` | `1.83` -> `+12.9%` / `+4.8%` / `+19.5%` | `1.17` -> `+11.3%` / `+32.7%` / `+24.3%` | `0.50` -> `+10.3%` / `+25.0%` / `+19.8%` |
| `BumperCar`, `SwanBoat` (`False`) | `2.20` | `1.61` -> `+10.7%` / `+16.3%` / `+25.2%` | `1.03` -> `+9.5%` / `+25.9%` / `+19.8%` | `0.44` -> `+8.9%` / `+21.0%` / `+16.8%` |
| `StretchLimo` (`False`) | `2.10` | `1.54` -> `+10.0%` / `+19.9%` / `+22.9%` | `0.98` -> `+9.1%` / `+24.3%` / `+18.6%` | `0.42` -> `+8.3%` / `+19.5%` / `+15.7%` |
| `TowTruck`, `IceCreamTruck` (`False`) | `1.90` | `1.40` -> `+8.6%` / `+25.7%` / `+18.9%` | `0.90` -> `+7.9%` / `+20.4%` / `+15.9%` | `0.40` -> `+7.4%` / `+17.0%` / `+13.7%` |
| `Lawnmower` (`False`) | `1.60` | `1.17` -> `+7.1%` / `+19.1%` / `+14.6%` | `0.75` -> `+6.4%` / `+15.7%` / `+12.4%` | `0.32` -> `+6.2%` / `+13.9%` / `+11.3%` |
| `MonsterTruck` (`True`) | `1.50` | `1.00` -> `+8.1%` / `+21.3%` / `+16.4%` | `0.50` -> `+7.5%` / `+17.6%` / `+14.1%` | `0.00` -> `+7.0%` / `+14.9%` / `+12.4%` |
| `PopcornHarvester` (`True`)* | `1.40` | `0.93` -> `+7.5%` / `+19.2%`* / `+14.9%` | `0.47` -> `+6.8%` / `+15.8%`* / `+12.7%` | `0.00` -> `+6.5%` / `+13.9%`* / `+11.5%` |
| `SnowCat` (`True`) | `1.30` | `0.87` -> `+6.7%` / `+16.9%` / `+13.2%` | `0.43` -> `+6.4%` / `+14.8%` / `+12.0%` | `0.00` -> `+5.9%` / `+12.6%` / `+10.4%` |

*\*Note: `PopcornHarvester`'s `C.Feel` (`CarsHome.cpp:70`) intentionally raises `Mud.TopSpeed` to at least `0.96`, so Mud is already fast at L0 ("Corn and mud don't slow it").*

### What to set: two options

#### Option A (Recommended — data-only edit for the 5 cars, keeps `GameData.cpp`'s linear formula and `0.5` floor)

Lower `SoftGroundSlowdown` in `data/cars.csv` and `data/garage_stats.csv` for the five cars so **L2 is always strictly below `1.923`**, while preserving each car's identity (still slowest on Sand/Mud at L0, and keeping the exact current L7 end state for `Dragster`, `LostLuggage`, and `RunawayPiano`). Refresh the Sand `%` text in `data/garage_upgrades.csv` for those 15 rows to match.

| Car | Current `L0 / L2 / L5 / L7` | Proposed `L0 / L2 / L5 / L7` | Proposed L2 (`55` pts) Sand / Mud / Water | Proposed L5 (`175` pts) Sand / Mud / Water | Proposed L7 (`290` pts) Sand / Mud / Water |
|---|---|---|---|---|---|
| `Motorcycle` | `2.90 / 2.47 / 2.03 / 1.60` | **`2.10 / 1.75 / 1.40 / 1.05`** | `+6.3% / +9.0% / +14.3%` | `+5.9% / +16.7% / +12.5%` | `+5.6% / +14.3% / +11.1%` |
| `Dragster` | `3.20 / 2.35 / 1.49 / 0.64` | **`2.20 / 1.68 / 1.16 / 0.64`** | `+9.5% / +12.6% / +22.2%` | `+8.6% / +24.0% / +18.1%` | `+8.0% / +19.4% / +15.4%` |
| `RunawayPiano` | `2.80 / 2.05 / 1.31 / 0.56` | **`2.10 / 1.59 / 1.07 / 0.56`** | `+9.1% / +17.3% / +20.9%` | `+8.5% / +23.0% / +17.6%` | `+7.7% / +18.4% / +14.7%` |
| `LostLuggage` | `3.20 / 2.35 / 1.49 / 0.64` | **`2.20 / 1.68 / 1.16 / 0.64`** | `+9.5% / +12.6% / +22.2%` | `+8.6% / +24.0% / +18.1%` | `+8.0% / +19.4% / +15.4%` |
| `FlyingSaucer` | `2.40 / 2.04 / 1.68 / 1.32` | **`2.05 / 1.75 / 1.45 / 1.15`** | `+5.3% / +9.0% / +12.0%` | `+5.0% / +14.3% / +10.7%` | `+4.8% / +12.5% / +9.7%` |

*(Zero impact on the other 10 cars, zero C++ changes, immediately clears all 6 `SoftGroundSlowdown` `todo` items in `sim/check-data.mjs`.)*

#### Option B (Code-only alternative — smooth curve in `GameData.cpp:396-397`, zero CSV number edits)

Replace the clipped linear formula `FMath::Max(1.f - (1.f - S) * Slow, 0.5f)` with a smooth hyperbolic slowdown `FMath::Max(1.f / (1.f + (1.f / S - 1.f) * Slow), 0.35f)`:

- Exact match at `Slow = 0` (`1.0`) and `Slow = 1` (`S`, matching `DefaultBuggy.ini`).
- Keeps every existing `data/cars.csv` and `data/garage_stats.csv` number untouched, while removing the flatline at every tier (L2 Mud / Water gains with current CSV values: `Motorcycle` `+8.1% / +7.1%`, `Dragster` & `LostLuggage` `+16.4% / +14.4%`, `RunawayPiano` `+15.3% / +13.4%`, `FlyingSaucer` `+7.4% / +6.4%`, `Buggy` `+14.3% / +12.5%`).
- **Tradeoff:** slightly softens Sand/Mud/Water penalties on all 15 cars for `Slow > 1` (e.g. `LostLuggage` L0 Sand `0.584 -> 0.677`), so Sand `%` labels in `garage_upgrades.csv` would also shift slightly and `sim/check-data.mjs` + `sim/` would need to mirror the new curve.

**Recommendation:** **Option A** — it touches only the 5 clamped cars, keeps the driving model and the other 10 cars untouched, keeps `sim/` and `GameData.cpp` aligned, and makes every `55` / `175` / `290` pt Tires purchase deliver real gains on Sand, Mud, and Water.

