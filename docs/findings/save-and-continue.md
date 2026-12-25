# Save and Continue Audit

Full-round and mid-wave comparison of playing straight through versus saving and continuing across all eight maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`), multiple seeds, cars, drivers, difficulties, endless waves, and mid-wave snapshots (`FRoundSave::Snap` / `LoadOther`).

Every difference below is separated into **clear bugs (fixed in this PR with regression tests in `harness/Saves.cpp`)** and **player-visible design behaviors (reported only, not changed)**.

---

## 1. Clear Bugs Fixed (Worst First)

### 1.1 Unsaved / Corrupted RNG Streams Across Save & Continue

- **Files & lines:** `Game/Source/WipeoutBuggy/RoundSave.cpp` (`Picture` / `Load`), `Crowd.h`, `Arsenal.h`, `Surprises.cpp`, `Dustin.cpp`, `RunawayChest.cpp`
- **What happened:**
  - `FRoundSave::Load()` calls `R.Restart()` before restoring `R.RoundSeed`. `Restart()` assigns `RoundSeed = FMath::Rand()` and initializes `R.Surfers->Dice` with that random seed; `Load()` never restored `R.Surfers->Dice`, so crowd RNG became non-deterministic on every reload.
  - `R.Weapons->Start()` reset `AArsenal::Dice` to `RoundSeed * 31 + 7` on every load (seen as `arsenalDice: <state> -> 38` on seed `1` across all 8 maps), replaying the same crits, bounce targets, and explosion rolls after every continue.
  - `ASurprises::Dice`, `FDustin::Dice`, and `FRunawayChest::Dice` were reset to `Seed * 19 + 7` on every load.
  - `ATowerActor::Dice` (including merged towers in `MergedTowers.cpp`) was re-seeded from `Seed + Index * 31 + 7` on every `Build()` instead of continuing from its saved stream.
- **Repro (before fix):** All 8 maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`), `seed=1`, `Easy`, `nonstop=0`, `Buggy`, `NanaNitro`, save after wave 1: immediate `crowdDice` random divergence and `arsenalDice -> 38` on wave 1; wave 2 diverges in XP, car HP, towers, or weapons on all 8 maps. Worst outcome flips with `nonstop=0`:
  - `Dam`, `Medium`, `TowTruck` / `Pinchy`, `seed=4`, `nonstop=0`: continuous `Lost w13 (kills=2111)` vs save-every-wave `Won w30 (tank=579, kills=37108)`.
  - `Coast`, `Medium`, `Motorcycle` / `SirFloats`, `seed=2`, `nonstop=0`: continuous `Lost w29 (kills=27709)` vs save-every-wave `Lost w18 (kills=3996)`.
  - `Ship`, `Medium`, `IceCreamTruck` / `LuckyLou`, `seed=5`, `nonstop=0`: continuous `Lost w27 (car wrecked, kills=11370)` vs save-every-wave `Lost w30 (tank destroyed, kills=17632)`.
- **Fix:** Save and restore `crowdDice`, `arsenalDice` (after `R.Weapons->Start`), per-tower and merged-tower `dice` (after `Build`/`Merge`), and `surprises.dice`, `dustin.dice`, and `chestDice`.
- **Test:** `continue_rng_and_mainroad_preserved`, `continue_towers_multiwave_exact_match` (`harness/Saves.cpp`).

### 1.2 Mid-Wave `Snap()` / `LoadOther()` Drops Chest Plan, Shield, Items, Tower Earnings, Water Tide, and Map Event Clock

- **Files & lines:** `Game/Source/WipeoutBuggy/RoundSave.cpp` (`Snap` / `PutMoment`), `Items.h`, `MapEventClock.h`, `MapTrick.h`, `MapTrick.cpp`, `MovingWater.h`, `MovingWater.cpp`
- **What happened:** `FRoundSave::PutMoment()` calls `R.StartWave()` when restoring an in-progress wave (`fights: true`), which:
  1. Calls `Chests->PlanWave()`, rolling a brand-new mid-wave chest schedule from the mid-wave `LootDice` instead of restoring the remaining `Chests->Plan` — causing completely different weapons and effects within the same wave on all 8 maps (e.g., `Redwater` w5 `PersonalWave:3 -> PersonalWave:5`, `Dam` w5 `PersonalWave:3 -> PersonalWave:5`, `Ship` w5 `RubberDuckArmy:2` missing, `Ski` w19 `FlipFlopLauncher:2 -> GhostCars:3`).
  2. Overwrites every tower's `EarnedAtWaveStart` and `EarnedLastWave` (`RoundGame.cpp:400`).
  3. Resets `SirFloats`'s one-hit-per-wave shield (`R.bShield = true`), granting a free second shield in the same wave.
  4. Refills `AItemThrower` charges (`Thrower->Fill()`), granting extra Grandpa / Goat throws in the same wave.
  5. Drops `FGroup::EscortDelay` on queued spawns and leaves `R.WaveSize` recomputed without already-spawned/defeated surfers.
  6. Never saves `AMapTricks::Clock`, so mid-wave reloads during map big events (`Corn` w17, `Moon` w17, `Ship` w19, `Ski` w19, `Airport` w21) reset the event clock and can re-trigger `EventBegins()` (including duplicate golden chests).
  7. Never saves `AMovingWater::Water`, so mid-wave reloads during Storm Tide (`Coast` w21) or Flood (`Redwater` w17) drop the water back to `Low` and reset `Water.Seconds` to `0`, re-stalling surfers at the shore (`AMovingWater::HoldSurfers()`).
- **Fix:** Preserve tower `EarnedAtWaveStart` / `EarnedLastWave` across `StartWave()`; save and restore `plan` (`Chests->Plan`), `escort` (`FGroup::EscortDelay`), `shield`, `waveSize`, `items` / `itemWait` (`AItemThrower`), `mapEvent` (`AMapTricks::Clock` via `ApplyRestored`), and `water` (`AMovingWater::Water` via `ApplyRestored`, updating `Map->WaterLevel`, `Sea`, floaters, and `Publish()`).
- **Tests:** `continue_midwave_snap_fidelity`, `continue_midwave_water_and_event` (`harness/Saves.cpp`).

### 1.3 Clamantha (`Bank`) Wave-End Interest Payout and Free Upgrade Lost on Same-Frame Wave-Clear Save

- **Files & lines:** `Game/Source/WipeoutBuggy/TowerAct.h`, `ClamAct.cpp`, `RoundGame.cpp` (`CheckEnd`)
- **What happened:** `ARoundGame::CheckEnd()` transitions `Phase` from `Fighting` to `Ready` at the end of `ARoundGame::Tick()`, while `FClamAct::Think()` checks `(!bFights && bFought && !R.IsOver())` on the next tick. Saving on the wave-clear frame (or immediately on entering `Ready` before towers tick again) saves the un-paid `Vault` and omits the free-upgrade `Dividend()`. After `Load()`, `bFought` is `false`, so both the wave's interest payout and its free upgrade are silently lost.
- **Fix:** Add `virtual void WaveCleared() {}` to `FTowerAct`, implement it in `FClamAct` (`if (T.IsKnockedOut() || !bFought || R.IsOver()) return; bFought = false; Pay(); Dividend(false);`), and call it on active, non-hidden, non-KO towers in `ARoundGame::CheckEnd()` right when `Phase` becomes `Ready`.
- **Test:** `continue_clamantha_wave_clear` (`harness/Saves.cpp`).

### 1.4 `R.WaveNow` Still `0` When Weapons and Finds Load, and Weapon `BornWave` Never Saved

- **Files & lines:** `Game/Source/WipeoutBuggy/RoundSave.cpp` (`Picture` / `Load`)
- **What happened:** `Load()` restored `R.WaveNow` after `R.SeatDriver()` (which calls `R.Weapons->Refresh()`, setting every new `FGun::BornWave = Round->Wave() == 0`) and after `Finds->PutBack(K)` (which calls `AddUp()` and compares `CurseEnds <= WavesDone()` while `WavesDone()` is still `0`). Every loaded super weapon (`Tsunami`, `FireTornado`, `StormGrid`, etc.) jumped immediately to max wave-growth scale (`Arsenal.cpp:626`), and expired wheel curses were briefly treated as active during `PutBack()`.
- **Fix:** Save `bornWave` via `R.Weapons->BornIn(C.Name)` in `Picture()`; restore `R.bEndless`, `R.WaveNow`, and `AddExtraWave()` before weapons, towers, and finds in `Load()`; restore each weapon's `BornWave` via `R.Weapons->SetBornIn()` (defaulting to `R.WaveNow` for older saves).
- **Test:** `continue_weapon_bornwave_and_finds` (`harness/Saves.cpp`).

### 1.5 Unsaved `ARoundGame::MainRoads` History and Car `Haunt` Position

- **Files & lines:** `Game/Source/WipeoutBuggy/RoundSave.cpp` (`Picture` / `Load`)
- **What happened:** `ARoundGame::Restart()` clears `MainRoads` and sets `bHaunted = false`. After loading at wave `>= 11` (`MainRoadFromWave`), `MainRoad()` had no memory of the previous wave's main road (allowing the same road to be picked twice in a row) or the car's `Haunt` average position (causing immediate `mainRoad` mismatches such as `2 -> 1` on `Ship` w19 and `0 -> 1` across multi-road waves).
- **Fix:** Save and restore `mainRoads` (wave -> road, capped at 256 entries, clamped to `[0, Roads.Num()-1]`) and `haunt` (`x`, `y`, setting `bHaunted = true`).
- **Test:** `continue_rng_and_mainroad_preserved` (`harness/Saves.cpp`).

### 1.6 Unsaved Declined-Merge Cooldown (`ALootField::Rested`) and Global Ice Age Cooldown (`ARoundGame::LastIceAge`)

- **Files & lines:** `Game/Source/WipeoutBuggy/RoundSave.cpp` (`Picture` / `Load`), `RoundGame.cpp` (`Restart`)
- **What happened:**
  - Choosing "Keep both" on a super-weapon merge records `Rested.Add(SuperName, Load.Clock)` for 120 seconds (`docs/decisions.md`), which was cleared on `Load()`, causing the very next chest to re-ask immediately.
  - `ARoundGame::Restart()` never reset `LastIceAge`, and because `Load()` resets the round clock to `0.0 < LastIceAge`, `IceAgeCanCome()` (`Now < LastIceAge || Now >= LastIceAge + IceAgeRest()`) immediately returned `true`, clearing the global Ice Age cooldown on every reload.
- **Fix:** Save and restore active `restedMerges` relative to `Load.Clock`; reset `LastIceAge = -1000.` in `ARoundGame::Restart()` and save/restore remaining `iceAgeLeft` in `RoundSave.cpp`.
- **Test:** `continue_rested_merges_and_iceage` (`harness/Saves.cpp`).

---

## 2. Player-Visible Design Behaviors (Reported Only — Not Changed)

These differences come from intentional or player-visible design choices and were **not** modified:

1. **Nonstop waves (`FNonstop::bOn = true`, default) drop leftover surfers on between-wave Save & Continue (`docs/nonstop-waves.md`, `docs/round-save.md`):**
   - When a wave becomes `Ready` with up to 10% of its surfers still alive (`FNonstop::IsNearlyOver`), between-wave `Keep()` does not save live surfers; `Load()` clears the crowd (`surfersAlive: 4..26 -> 0` every wave).
   - Over a 30-wave `Medium` (`nonstop=1`, `Buggy` / `NanaNitro`, `seed=1`) round, saving after every wave drops thousands of kills and their XP and flips final outcomes:
     - `Coast`: continuous `Won w30 (tank=294, kills=32830)` vs save-every-wave `Lost w30 (tank=0, kills=25778)` (-7,052 kills)
     - `Ship`: continuous `Lost w24 (kills=6178)` vs save-every-wave `Won w30 (tank=801, kills=14338)`
     - `Corn`: continuous `Lost w23 (kills=7606)` vs save-every-wave `Won w30 (tank=984, kills=23018)`
     - `Dam`: continuous `Lost w19 (kills=5417)` vs save-every-wave `Lost w30 (kills=30567)`
     - `Moon`: continuous `Lost w18 (kills=4057)` vs save-every-wave `Lost w16 (kills=2618)`
     - `Redwater`: continuous `Lost w29 (kills=19411)` vs save-every-wave `Lost w30 (kills=18689)`
     - `Ski`: continuous `Won w30 (tank=777, kills=25324)` vs save-every-wave `Won w30 (tank=634, kills=19715)` (-5,609 kills)
     - `Airport`: continuous `Lost w16 (kills=2672)` vs save-every-wave `Lost w16 (kills=2086)`
   - **Decision needed:** Either accept that Continue clears the leftover 10% of the previous wave, or save/award leftover surfers on between-wave save.
2. **Car teleports back to `PlayerStart` and resets boost on between-wave Continue (`RoundGame.cpp:238`):**
   - `Restart()` calls `Buggy->BackToStart()`, moving the car 50–290 m from where the player finished the wave. That changes which chests/XP stars and crowds the car reaches first in the next wave (already visible on wave 2 of `Easy`, `nonstop=0` across all 8 maps).
   - **Decision needed:** Confirm whether starting each continued wave from `PlayerStart` is desired (predictable safe spot) or whether between-wave saves should also keep car position/boost.
3. **Nonstop countdown resets from 3–6 s to 20 s (`NonstopFirstSeconds`) on Continue:**
   - Explicitly documented in `docs/nonstop-waves.md` so the player has time to orient after loading.
4. **Mid-wave Quit & Continue rewinds to the last wave break (`docs/round-save.md`):**
   - Leaving during a wave (`midquit`, tested on `Coast` w5 at 12 s) resumes at the wave-4 save. Because the between-wave save does not freeze the player's future input, replaying wave 5 from `PlayerStart` produces a different trajectory, XP, and tower upgrades by wave 8 (`xp=207 vs 37`).
5. **Player-mowed corn lanes (`CornTrick.cpp` `Trail` / `Field`) are not saved between waves:**
   - Only the permanent Harvest combine paths restore via `EventPast()`; manually mowed player shortcuts regrow after Continue.
6. **Already documented exclusions (`docs/round-save.md`):**
   - Endless swap undo, seen endless reactions, and sold tower free-upgrade slots are intentionally omitted.

---

## 3. Baseline Pre-Fix Sweep Summary (Unmodified `next` at `87c5d805`)

All 8 maps were tested end-to-end with an automated A/B harness runner comparing continuous play vs save-and-load:

| Sweep | Scope | Result before fixes |
|---|---|---|
| Easy, `nonstop=0`, `Buggy` / `NanaNitro`, `seed=1`, save every wave (30 waves) | All 8 maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`) | All 8 won w30; **all 8 diverged at w2** (`crowdDice` random, `arsenalDice -> 38`, `haunt` lost, car reset to `PlayerStart`) |
| Medium, `nonstop=1` (default), `Buggy` / `NanaNitro`, `seed=1`, save every wave | All 8 maps | **3 outcome flips** (`Coast` Won->Lost, `Ship` Lost->Won, `Corn` Lost->Won); all 8 lost 4–26 surfers per wave |
| Medium, `nonstop=0`, varied cars/drivers/seeds | `Coast`/`Motorcycle`/`SirFloats` s2, `Redwater`/`MonsterTruck`/`Kevin` s3, `Dam`/`TowTruck`/`Pinchy` s4, `Ship`/`IceCreamTruck`/`LuckyLou` s5 | **1 outcome flip** (`Dam` Lost w13 -> Won w30); `Coast` Lost w29 -> w18; `Ship` car wreck w27 -> tank loss w30 |
| Endless, `Easy`, `nonstop=0`, `Buggy` / `Kevin`, `seed=7` | `Coast` (past w40) | Diverged at w2; `base` at w42 vs `cont` at w45 |
| Mid-wave `Snap`/`LoadOther` at w5 (10 s) and big-event waves (`Coast` w21, `Redwater` w17, `Corn` w17, `Moon` w17, `Ship` w19, `Ski` w19, `Airport` w21) | All 8 maps | **All 8 diverged within the same wave** (`Chests->Plan` re-rolled, `weaponBornWave -> 0`, `mainRoad` flipped on `Ship` w19, `AMovingWater` dropped to Low on `Coast` w21 & `Redwater` w17, `AMapTricks::Clock` reset) |

---

## 4. How to Repeat & Verification

- **Regression tests (run in GitHub CI):**
  ```bash
  python3 harness/harness.py build
  python3 harness/harness.py saves
  node sim/check-data.mjs
  python3 Game/Tools/speed_check.py lint
  ```
- **What was tested:** Headless C++ harness on Linux (`python3 harness/harness.py build`, `python3 harness/harness.py saves` — all 44 tests passing, including the 7 new save-and-continue tests verified to fail before the fixes and pass after; `harness/scenarios/first-look.txt`; `node sim/check-data.mjs`; `speed_check.py lint`; pre-fix multi-map A/B sweeps on all 8 freshly exported maps).
- **What was not tested:** Unreal Engine Editor / packaged Windows or Mac builds, UI/Slate visual rendering, and GPU `speed_check.py count`.
