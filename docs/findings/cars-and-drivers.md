# Audit: Every Car and Driver

Audits all **15 cars** (`data/cars.csv`, `data/car_extras.csv`, `data/garage_stats.csv`, `data/garage_upgrades.csv`) and all **15 drivers** (`data/drivers.csv`) against their player-facing garage/book text (`MenuBook.cpp`, `MenuPrep.cpp`) and C++ implementation.

Every testable bonus was measured with vs. without in small seeded scenarios on `Coast` (seed 1 unless noted) using the headless C++ harness:
- [`harness/scenarios/promises-drivers.txt`](../../harness/scenarios/promises-drivers.txt)
- [`harness/scenarios/promises-cars-towers.txt`](../../harness/scenarios/promises-cars-towers.txt)
- [`harness/scenarios/promises-cars-tricks.txt`](../../harness/scenarios/promises-cars-tricks.txt)
- [`harness/scenarios/promises-cars-garage.txt`](../../harness/scenarios/promises-cars-garage.txt)

Findings are ordered **worst first**. Clear bugs where the code ignored a bonus were fixed in separate PRs; cases where text and code disagree (or where player-noticeable design intent is involved) are reported below without changing either.

---

## 1. Clear Bugs (Fixed in Separate PRs)

### 1.1 `Motorcycle` `Delivery` tower bonus was completely unimplemented (`WRONG` — 0% instead of +35%) — Fixed in PR #376

- **Promise (`data/car_extras.csv:3`, shown in `MenuBook.cpp:638`):** `TowerBonus = Delivery`, `TowerBonusValue = 0.35`, `TowerBonusRadius = 20`, `TowerBonusSeconds = 6` — *"Race past a tower and it fires faster for a while"*.
- **Cause:** `NewCars.cpp`, `HomeCars.cpp`, `Trucks.cpp`, and `TowTower.cpp` implemented tower bonuses for 14 of the 15 cars; `Motorcycle`'s `Delivery` had no C++ implementation anywhere in `Game/Source/WipeoutBuggy/`.
- **Repro:** `harness/scenarios/promises-cars-towers.txt`, variants `Motorcycle_Delivery_Off` vs `Motorcycle_Delivery_On` (`Coast`, seed 1, 12 s, `player: driver`, `place: -115 -13 0 18` racing past `WaterCannon 0/0` on square 7 with 40 high-HP `SurferNoodles`).
- **Measured before / after:**
  - Before (on `next`): `Motorcycle_Delivery_Off` `tdmg = 103.5` vs `Motorcycle_Delivery_On` `tdmg = 103.5` (**+0%** in 25 s).
  - After (PR #376, `NewCars.cpp` + F1 controls in `TowersPage.cpp`): `Motorcycle_Delivery_Off` `tdmg = 52.9` (23 shots) -> `Motorcycle_Delivery_On` `tdmg = 64.4` (28 shots, **+21.7%** over 12 s) -> F1 `DeliveryMore = 100%` `tdmg = 103.5` (45 shots, **+95.7%**), with identical car ram damage (`16.5`) in all three.

### 1.2 `Kevin` (`Random`) bonus ignored on save restore and in harness scenarios (`WRONG` — 0% bonus) — Fixed in PR #379

- **Promise (`data/drivers.csv:11`):** `Stat = Random`, `Op = Set`, `Value = 1` — *"Gets one of the others' bonuses at random every round"*.
- **Cause:**
  1. `Game/Source/WipeoutBuggy/RoundSave.cpp:418`: `if (const FName Who = Word(TEXT("acting")); S.Driver == "Kevin" && D.Table("drivers").Find(Who)) R.Acting = Who;` did not reject `Who == "Kevin"`. Because `"Kevin"` exists in `data/drivers.csv`, restoring a save/snapshot with `"acting": "Kevin"` overwrote the random driver chosen by `R.Restart()` (`WhoActs("Kevin")`) back to `"Kevin"`, which applies zero bonus in `TakeCar()` and `SeatDriver()`.
  2. `harness/scenario.py:352`: always wrote `"acting": one.get("driver", "NanaNitro")`, pinning `"acting": "Kevin"` on every Kevin scenario.
- **Repro:** `harness/scenarios/promises-drivers.txt`, variants `Kevin_Off` vs `Kevin_On` (`Coast`, seeds 1–5, `moments: yes`).
- **Measured before / after:**
  - Before (on `next`): `Kevin_On` had `acting = "Kevin"` on every seed and identical damage/damage-taken to `Kevin_Off` (`cdmg = 1200.6`, `car_lost = 92.4` in 25 s).
  - After (PR #379, `RoundSave.cpp:418` + `harness/scenario.py:352`): seeds 1–5 pick real non-Kevin drivers (`CaptainCrumbs`, `ScaredyCrow`, `ProfessorPuddle`, `TinaTorque`, `CaptainCrumbs`) with active effects (e.g. seed 2 `ScaredyCrow` `cdmg 847.8 -> 110287.6`, seed 3 `ProfessorPuddle` `cdmg 1128.6 -> 1176.0`, seed 4 `TinaTorque` `car_lost 39.8 -> 35.8`, exact `-10.0%`).

---

## 2. Text-vs-Code Disagreements & Partial Gaps (Reported Only — Neither Changed)

### 2.1 Five older cars' `FavoriteGround` bonuses are disabled by default (`NewCars.h:60`, `NewCars.cpp:68`)

- **Affected cars:** `Buggy` (Grass, 1.4x Both), `Motorcycle` (Dirt, 1.4x Both), `MonsterTruck` (Sand, 1.6x Tricks), `TowTruck` (Dirt, 1.6x Drifts), `IceCreamTruck` (Sand, 1.4x Both).
- **Disagreement:** `MenuBook.cpp:637` displays `"Loves <ground>: <GroundWhat>"` for all 15 cars, including these five. In `NewCars.h:60`, `FNewCars::bOlderCars = false` (*"Off, because their driving is right as it is"*, matching `docs/new-car-code.md:149`), and `NewCars.cpp:68` returns `0.f` whenever `!FNewCars::Is(Name) && !FNewCars::bOlderCars`.
- **Repro:** `harness/scenarios/promises-cars-garage.txt`, `*_Ground_Default` vs `*_Ground_OlderOn` (`Coast`, seed 1, 20 s):
  - `Buggy`: `boost_percent` `5.5%` (default) vs `7.0%` (F1 on)
  - `Motorcycle`: `boost_percent` `3.5%` (default) vs `9.2%` (F1 on)
  - `MonsterTruck`: `boost_percent` `5.8%` (default) vs `5.9%` (F1 on)
  - `TowTruck`: `boost_percent` `5.8%` (default) vs `6.8%` (F1 on)
- **Decision needed:** Either flip `bOlderCars = true` or hide the `Loves ...` line for those five cars until enabled.

### 2.2 `BellaForte` (`BoostRefill +12%`) ignored in races and in favorite-ground drift refill

- **Races (`Game/Source/WipeoutBuggy/RaceDirector.cpp:234-236`):** Comment says *"Every driver is good at something. In a race that counts as far as it is about the car."* Code only multiplies `Info.Stats` when `Op == "Multiply"` (so `NanaNitro` `BoostSeconds * 1.15` works), but ignores `BellaForte` (`BoostRefill`, `Op = Add`, `0.12`) because `BoostRefill` is applied via `ABuggyPawn::SetBoostTank(0.f, ...)` rather than `Info.Stats`. `RaceDirector::DressPlayer()` also ignores `ARoundGame::bDriverBonus` and never resolves `Kevin` via `WhoActs`. *(Code audit only — could not be measured in `harness/race.py` because `RaceDirector.cpp:209` skips the driver block when `IsTest()` is true.)*
- **Favorite-ground drift refill (`Game/Source/WipeoutBuggy/NewCars.cpp:162`):** Adds `More * Car->Tuning().DriftBoostPerSecond * ... * Dt` without multiplying by `Sim.BoostGain` (unlike normal drifting in `BuggySim.cpp:332` and jump/favorite-ground landings in `BuggyPawn.cpp:473` + `NewCars.cpp:314`). So `BellaForte` boosts normal drifting, jump landings, and favorite-ground jump landings by +12%, but not the extra favorite-ground drift slice.

### 2.3 `ProfessorPuddle` (`Duration +12%`): text promises pets last 12% longer, but pets scale Damage/Reach or nothing

- **Promise (`data/drivers.csv:7`):** *"Trails and tornadoes and pets last 12% longer"*.
- **Code (`data/weapons.csv`, `Loadout.cpp`):**
  - Trails, tornadoes, and pools (`FireTrail`, `SunscreenSlick`, `TornadoDrift`, `BlackHoleDrain`, `FireTornado`, `Sharknado`, `AlienAbduction`, `SlipAndSlide`) map `LongerLastingStat = Seconds * 1` -> **+12% duration** (measured on `BlackHoleDrain`: `583.2 -> 1007.4` dmg).
  - Permanent orbiters/pets map `Duration` to other stats: `SharkPack`, `CrabCrew`, `SeagullSwarm`, `GiantOctopus`, `InflatableFlamingo`, `GhostCars` get **Damage** (`+4.2%` or `+4.8%`; measured on `SharkPack`: `138.6 -> 144.4`, `+4.18%`), `RubberDuckArmy` gets **Reach** (`+4.8%`), and `HarpoonChain` (towing dogs) + `UFO` have `LongerLastingStat = None * 0` (**0% effect**; measured on `HarpoonChain`: `175.5 -> 175.5`).
- **Repro:** `harness/scenarios/promises-drivers.txt`, `ProfessorPuddle_Pool_*`, `ProfessorPuddle_Pet_*`, `ProfessorPuddle_Harpoon_*`.

### 2.4 `SnowCat` `Hairball`: text says it grows on knockovers, code grows it with distance rolled

- **Promise (`data/car_extras.csv:12`):** *"Coughs up a hairball that rolls ahead and grows with everybody it knocks over"*.
- **Code (`Game/Source/WipeoutBuggy/HomeCarTricks.cpp:120`):** `B.Fat = FMath::Min(B.Fat + Far / 100.f * FHomeCars::BallGrows, Most);` — grows strictly with distance traveled; the surfer hit loop (`HomeCarTricks.cpp:128-136`) never increases `B.Fat`.

### 2.5 `RunawayPiano` surface mismatch between `Wood` handling and Ship's `Deck` (`Dirt`)

- **Promise (`data/car_extras.csv:14`):** *"Drifts on dirt and decks fill a lot more boost"* (`FavoriteGround = Dirt`).
- **Code:** Ship's main deck exports as `Dirt` (`sim/drive/export_world.py:61`, verified during export: `Ship_ground: Dirt=221596, Sand=162404`), so `FavoriteGround = Dirt` DOES trigger on Ship's deck, but does NOT trigger on cedar wooden boardwalks (`EBuggyGround::Wood`). Meanwhile `CarsHome.cpp:96` buffs `T.Wood.Grip` and `T.Wood.TopSpeed`, which applies only to `EBuggyGround::Wood` and not to Ship's `Dirt` deck.

### 2.6 Minor scope notes (working as coded, worth knowing)

- **`IceCreamTruck` `TowerBonusRadius = 35` (`data/car_extras.csv:6`) is unread (`Trucks.cpp:287-292`):** `FTrucks::Queued` gives +25% tower damage to any tower hitting a queuing surfer regardless of distance (generous, not a loss).
- **`Brrnard` (`HitSlow +8%`)** applies only on car weapon hits (`AArsenal::Wound`), not ramming or car tricks.
- **`ScaredyCrow` (`Thorns 8%`)** skips ramming damage (`Who = nullptr` at `RoundGame.cpp:1008`) and deals `0.08 * ThornBossShare (0.03) = 0.24%` max HP to bosses (`CarEffects.cpp:147`).
- **`CaptainCrumbs` (`PickupRadius * 1.3`)** and **`NanaNitro` (`BoostSeconds * 1.15`)** multiply the car's base+garage stat (`RoundGame.cpp:168`), not additive `Magnet` meters or `LongerBoost` seconds.
- **Harness starting-weapon caveat (`harness/Rounds.cpp:346-349`):** `FRoundSave::Snap` snaps `cameWith: PersonalWave` from Buggy before state overrides apply, so harness scenarios testing non-Buggy cars need `set: cars.Buggy.StartingWeapon = ...` or `drop`/`weapon` (as in `harness/scenarios/ice-cream-truck.txt`). In real rounds (`RoundGame.cpp:212-221`), all 15 cars equip their own `data/cars.csv` `StartingWeapon` (all 15 verified valid and `Ready=True`).

---

## 3. Driver Audit Table (All 15 Drivers)

| Driver | Text (`data/drivers.csv`) | Stat / Op / Value | Status | Measured (`Off` -> `On`, Coast seed 1) | Code reference |
| --- | --- | --- | --- | --- | --- |
| `Kevin` | Gets one of the others' bonuses at random every round | `Random` Set `1` | **WRONG (fixed PR #379)** | Before: `acting=Kevin`, `cdmg 1200.6 -> 1200.6` (0%). After PR #379 (seeds 1–5): picks non-Kevin drivers with real bonuses (`lost 39.8 -> 35.8` on seed 4) | `RoundGame.cpp:260`, `RoundSave.cpp:418`, `harness/scenario.py:352` |
| `BellaForte` | Boost fills 12% faster | `BoostRefill` Add `0.12` | **OK in rounds; WRONG in races & fav-ground drift** | Rounds: `boost% 4.9% -> 5.3%` (identical `drift% 14.3%`). Races: ignored (`RaceDirector.cpp:235`). Fav-ground drift: ignored (`NewCars.cpp:162`) | `CarEffects.cpp:178`, `BuggySim.cpp:332`, `RaceDirector.cpp:235`, `NewCars.cpp:162` |
| `ProfessorPuddle` | Trails and tornadoes and pets last 12% longer | `Duration` Add `0.12` | **TEXT DISAGREES (pets)** | Pool (`BlackHoleDrain`): `583.2 -> 1007.4` (**OK**). Pet (`SharkPack`): `138.6 -> 144.4` (+4.18% Damage, not duration). `HarpoonChain`: `175.5 -> 175.5` (0%) | `Loadout.cpp`, `data/weapons.csv` (`LongerLastingStat`) |
| `NanaNitro` | Boost lasts 15% longer | `BoostSeconds` Multiply `1.15` | **OK** | `boost% 3.8% -> 4.9%`, `cdmg 294.9 -> 364.5` | `RoundGame.cpp:168`, `GameData.cpp:362`, `RaceDirector.cpp:235` |
| `BigTuna` | Weapons cover 10% more ground | `Area` Add `0.1` | **OK** | `BeachBall` dmg `14.4 -> 43.2` | `RoundGame.cpp:255`, `Loadout.cpp` |
| `DJCoconut` | Weapons fire 8% faster | `FireRate` Add `0.08` | **OK** | `PopcornCannon` shots `37 -> 41`, dmg `1144.2 -> 1323.0` | `RoundGame.cpp:255`, `Loadout.cpp` |
| `CaptainCrumbs` | Picks up XP from 30% farther away | `PickupRadius` Multiply `1.3` | **OK** | `xp_earned 7.4 -> 25.9` at 5.8 m distance (5.0 m -> 6.5 m radius) | `RoundGame.cpp:168-169` |
| `Pinchy` | 6% chance to hit for 2.5 times the damage | `CritChance` Add `0.06` | **OK** | `PopcornCannon` 37 shots both: dmg `1293.0 -> 1369.5` | `RoundGame.cpp:255`, `Arsenal.cpp` |
| `TinaTorque` | The car takes 10% less damage | `DamageTaken` Add `-0.1` | **OK** | `car_lost 35.1 -> 31.6` (exact `-10.0%`) | `RoundGame.cpp:255`, `RoundGame.cpp:1008` |
| `LuckyLou` | Rare loot is a bit more common | `Luck` Add `0.12` | **OK** | 20 rounds (63 chests, 189 offers): lv>=2 offers `108 (57.1%) -> 112 (59.3%)`, avg level `1.894 -> 1.915` | `RoundGame.cpp:255`, `Loadout.cpp` |
| `SirFloats` | Ignores the first hit of every wave | `IgnoreFirstHit` Set `1` | **OK** | `car_lost 23.4 -> 21.5` (blocks first 1.9 dmg hit) | `RoundGame.cpp:257`, `RoundGame.cpp:354` |
| `Brrnard` | Everyone you hit walks 8% slower for 3 seconds | `HitSlow` Add `0.08` | **OK** (car weapons only) | `SquirtGun` `207.0 -> 219.0`, `car_lost 104.1 -> 101.8`, `xp 0.0 -> 6.8` | `RoundGame.cpp:255`, `Arsenal.cpp` |
| `ScaredyCrow` | Whoever hits the car gets a fright and loses 8% of their health | `Thorns` Add `0.08` | **OK** (contact hits; skips ramming) | `CactusHug` dmg `0.0 -> 147.5` | `RoundGame.cpp:255`, `CarEffects.cpp:147` |
| `CaptainJetlag` | Up to 12% more damage the faster you drive | `DamageAtTopSpeed` Add `0.12` | **OK** | `PopcornCannon` 22 shots at 5.3 m/s: dmg `723.9 -> 747.7` (`+3.29%`, matching `5.3/19.6 * 12% = 3.24%`) | `RoundGame.cpp:255`, `Arsenal.cpp` |
| `AuntieGravity` | 30% more damage in the air and shortly after landing | `AirDamage` Add `0.3` | **OK** | `PopcornCannon` 37 shots during TeaTime hops: dmg `976 -> 1115` | `RoundGame.cpp:255`, `Arsenal.cpp` |

---

## 4. Car Audit Tables (All 15 Cars)

### 4.1 Garage Upgrades & Base Stats (`cars.csv`, `garage_stats.csv`, `garage_upgrades.csv`)

- **Data consistency check:** All **600 rows** of `data/garage_upgrades.csv` (15 cars x 4 parts x 10 levels) were programmatically verified against `data/garage_stats.csv`, `data/cars.csv`, `Game/Config/DefaultBuggy.ini`, and `data/rules.csv`: **0 mismatches**.
- **Starting weapons:** All 15 cars' `StartingWeapon` entries in `data/cars.csv` exist in `data/weapons.csv` with `Ready = True` and are equipped in `ARoundGame::Restart` (`RoundGame.cpp:212-221`).
- **Harness scaling (`promises-cars-garage.txt`, `garage: 0` vs `garage: 2`):** Every car's `car_max` HP matches `cars.csv` L0 and `garage_stats.csv` L10 exactly, and speed / boost / ram damage scale up cleanly:

| Car | StartingWeapon | `garage: 0` HP -> `garage: 2` HP | Status |
| --- | --- | --- | --- |
| `Buggy` | `PersonalWave` | `100 -> 160` | **OK** |
| `Motorcycle` | `FireTrail` | `70 -> 115` | **OK** |
| `MonsterTruck` | `Shockwave` | `140 -> 210` | **OK** |
| `TowTruck` | `HarpoonChain` | `120 -> 185` | **OK** |
| `IceCreamTruck` | `SunscreenSlick` | `105 -> 165` | **OK** |
| `Lawnmower` | `SawWheels` | `95 -> 145` | **OK** |
| `BumperCar` | `BeachBall` | `105 -> 165` | **OK** |
| `SwanBoat` | `RubberDuckArmy` | `100 -> 155` | **OK** |
| `Dragster` | `RocketExhaust` | `85 -> 130` | **OK** |
| `StretchLimo` | `LoudSpeakers` | `135 -> 215` | **OK** |
| `SnowCat` | `SnowballCannon` | `125 -> 195` | **OK** |
| `PopcornHarvester` | `PopcornCannon` | `130 -> 205` | **OK** |
| `RunawayPiano` | `DiscoBall` | `110 -> 175` | **OK** |
| `LostLuggage` | `BoomerangSurfboard` | `95 -> 150` | **OK** |
| `FlyingSaucer` | `UFO` | `90 -> 145` | **OK** |

### 4.2 Car Tower Bonuses (`data/car_extras.csv`)

| Car | TowerBonus | Promise | Status | Measured (`Off` -> `On`, Coast seed 1) | Code reference |
| --- | --- | --- | --- | --- | --- |
| `Motorcycle` | `Delivery` | +35% tower fire rate for 6 s within 20 m | **WRONG (fixed PR #376)** | Before: `tdmg 103.5 -> 103.5` (0%). After PR #376: `tdmg 52.9 -> 64.4` (+21.7% in 12 s) | `NewCars.cpp` (PR #376) |
| `Buggy` | `BarSpeed` | +25% tower bar fill within 40 m | **OK** | `earned 5.0 -> 6.3` (+26%) | `NewCars.cpp:166,285` |
| `MonsterTruck` | `Bodyguard` | -50% tower damage within 40 m | **OK** | Tower HP at 10 s: `0 (KO) -> 32`, `tdmg 71.3 -> 112.7` | `NewCars.cpp:170,291`, `TowerActor.cpp:815` |
| `TowTruck` | `MoveTower` | Tow a tower with upgrades to another square | **OK** | Moved `WaterCannon 3/0` sq 7 -> sq 8 keeping `a=3` | `TowTower.cpp` |
| `IceCreamTruck` | `Queue` | +25% tower damage to queuing surfers | **OK** (`Radius=35` unread) | `tdmg 372.6 -> 425.5` | `Trucks.cpp:287-292` |
| `Lawnmower` | `Compost` | Hay bale into tower repairs 3% max HP | **OK** | Tower HP after 2 bales: `35.12 -> 41.72` (exact `+6.60 = 2 * 3% * 110`) | `NewCarTricks.cpp:260-266` |
| `BumperCar` | `BouncyCastle` | Touch tower to bounce surfers for 8 s | **OK** | `car_lost 23.4 -> 15.6` | `NewCars.cpp:181-201` |
| `SwanBoat` | `LongNeck` | +20% tower reach within 35 m | **OK** | `tdmg 43.7 -> 55.2` | `NewCars.cpp:203-213,263-276` |
| `Dragster` | `BurntRubber` | Tire marks near towers slow surfers 30% | **OK** | `tdmg 103.5 -> 108.1` | `NewCars.cpp:214-233` |
| `StretchLimo` | `VIP` | +50% kill XP from closest tower within 40 m | **OK** | `xp_earned 27.8 -> 41.6` (exact `+50%`) | `NewCars.cpp:234-240,278-283` |
| `SnowCat` | `Purr` | +0.8%/s tower repair within 35 m | **OK** | Tower HP at 7 s: `60.08 -> 62.94` (`+2.86 HP`) | `HomeCars.cpp:104-111` |
| `PopcornHarvester` | `FreeSamples` | Surfers near tower stop 1.2 s every 6 s | **OK** | `car_lost 44.9 -> 42.9` | `HomeCars.cpp:114-127` |
| `RunawayPiano` | `Encore` | Extra tower shot every 5 s within 30 m | **OK** | `tdmg 39.1 -> 57.5` | `HomeCars.cpp:128-134` |
| `LostLuggage` | `LostAndFound` | +6% tower bar when racing past within 12 m | **OK** | `earned 4.1 -> 5.3` (exact `+1.2 = 6% * 20`) | `HomeCars.cpp:135-142` |
| `FlyingSaucer` | `TractorBeam` | Beam lifts surfers away from nearby towers | **OK** | `car_lost 33.2 -> 11.7` | `HomeCars.cpp:144-156` |

### 4.3 Car Tricks (`data/car_extras.csv`)

| Car | Trick | Status | Measured (`Off` -> `On`, Coast seed 1) | Code reference |
| --- | --- | --- | --- | --- |
| `Buggy` | `CrowdSurf` | **COULDN'T TEST** (no F1 trigger; harness robot doesn't press trick key) | Code verified in `CarTrick.cpp` | `CarTrick.cpp:54-115` |
| `MonsterTruck` | `BellyFlop` | **COULDN'T TEST** (no F1 trigger; requires mid-air press) | Code verified in `CarTrick.cpp` | `CarTrick.cpp:54-150` |
| `Motorcycle` | `Wheelie` | **OK** | `PopcornCannon` `8 -> 9` shots, `cdmg 135.0 -> 156.6` | `CarTricksMore.cpp:159,195-235` |
| `TowTruck` | `HammerThrow` | **OK** | Trick dmg `0 -> 672` | `CarTricksMore.cpp` |
| `IceCreamTruck` | `DroppedScoop` | **OK** | Trick dmg `0 -> 588` | `CarTricksMore.cpp` |
| `Lawnmower` | `FreshCut` | **OK** | Trick dmg `0 -> 28` | `NewCarTricks.cpp` |
| `BumperCar` | `DingDing` | **OK** | `129 Ram -> 187 Ram + 412 Trick` | `NewCarTricks.cpp` |
| `SwanBoat` | `UglyTakeoff` | **OK** | Trick dmg `0 -> 252` | `NewCarTricks.cpp` |
| `Dragster` | `ParasolBrake` | **OK** | Trick dmg `0 -> 470` | `NewCarTricks.cpp` |
| `StretchLimo` | `RedCarpet` | **OK** | Trick dmg `0 -> 302` | `NewCarTricks.cpp` |
| `SnowCat` | `Hairball` | **OK (TEXT DISAGREES on growth)** | Trick dmg `0 -> 168`; grows by distance, not knockovers | `HomeCarTricks.cpp:57-143` |
| `PopcornHarvester` | `HotPopcorn` | **OK** | Trick dmg `0 -> 588` | `HomeCarTricks.cpp:147-211` |
| `RunawayPiano` | `HighNote` | **OK** | Trick dmg `0 -> 588` | `HomeCarTricks.cpp:215-260` |
| `LostLuggage` | `DirtyLaundry` | **OK** | Trick dmg `0 -> 403` | `HomeCarTricks.cpp` |
| `FlyingSaucer` | `TeaTime` | **OK** | Trick dmg `0 -> 500` | `HomeCarTricks.cpp` |

### 4.4 Favorite Grounds & Special Car Traits

| Car | FavoriteGround / For / Boost | Status | Measured (`Off/Default` -> `On`, Coast seed 1) | Code reference |
| --- | --- | --- | --- | --- |
| `Buggy` | Grass / Both / 1.4x | **OFF BY DEFAULT (`bOlderCars=false`)** | `boost% 5.5% -> 7.0%` when F1 older-cars switch is on | `NewCars.h:60`, `NewCars.cpp:68` |
| `Motorcycle` | Dirt / Both / 1.4x | **OFF BY DEFAULT (`bOlderCars=false`)** | `boost% 3.5% -> 9.2%` when F1 older-cars switch is on | `NewCars.h:60`, `NewCars.cpp:68` |
| `MonsterTruck` | Sand / Tricks / 1.6x | **OFF BY DEFAULT (`bOlderCars=false`)** | `boost% 5.8% -> 5.9%` when F1 older-cars switch is on | `NewCars.h:60`, `NewCars.cpp:68` |
| `TowTruck` | Dirt / Drifts / 1.6x | **OFF BY DEFAULT (`bOlderCars=false`)** | `boost% 5.8% -> 6.8%` when F1 older-cars switch is on | `NewCars.h:60`, `NewCars.cpp:68` |
| `IceCreamTruck` | Sand / Both / 1.4x | **OFF BY DEFAULT & COULDN'T TRIGGER SAND** | AI driver stayed on Dirt roads on Coast and Redwater (`boost% 3.1 -> 3.1`); code gated by `bOlderCars=false` | `NewCars.h:60`, `NewCars.cpp:68` |
| `Lawnmower` | Grass / Both / 1.4x | **OK** | `drift% 4.6 -> 3.6`, `cdmg 0.0 -> 21.2` | `NewCars.cpp:65-73,160-164` |
| `BumperCar` | Sand / Both / 1.4x | **OK** | `boost% 6.3% -> 6.7%` | `NewCars.cpp:65-73,160-164` |
| `SwanBoat` | Water / Both / 1.4x | **COULDN'T TEST** (AI driver stays out of water) | `boost% 9.1% -> 9.1%`; code verified in `NewCars.cpp:59,65-73` | `NewCars.cpp:59,65-73` |
| `Dragster` | Dirt / Both / 1.4x | **OK** | `boost% 4.9% -> 5.3%` | `NewCars.cpp:65-73,160-164` |
| `StretchLimo` | Dirt / Both / 1.4x | **OK** | `boost% 7.6% -> 8.5%` | `NewCars.cpp:65-73,160-164` |
| `SnowCat` | Grass (incl. Ski snow) / Both / 1.4x | **OK** | `boost% 7.1% -> 8.6%` (`Ski_valley_ground` snow exports as `Grass`) | `NewCars.cpp:65-73,160-164` |
| `PopcornHarvester` | Dirt / Both / 1.4x | **OK** | `boost% 6.3% -> 7.0%` | `NewCars.cpp:65-73,160-164` |
| `RunawayPiano` | Dirt (incl. Ship deck) / Drifts / 1.6x | **OK (see 2.5 on `Wood`)** | `boost% 7.8% -> 10.6%` (`Ship_ground` deck exports as `Dirt`) | `NewCars.cpp:65-73`, `CarsHome.cpp:96` |
| `LostLuggage` | Dirt (incl. Airport tarmac) / Both / 1.4x | **OK** | `boost% 6.9% -> 7.5%` (`Airport_ground` tarmac exports as `Dirt`) | `NewCars.cpp:65-73,160-164` |
| `FlyingSaucer` | Dirt (incl. Moon dust) / Tricks / 1.6x | **OK** | `boost% 13.1% -> 15.1%` (`Moon_ground` dust exports as `Dirt`) | `NewCars.cpp:65-73,311-317` |

**Special car traits tested:**
- `MonsterTruck` (`RamSlowdown` crowd crusher): **OK** — `car_lost 37.4 -> 36.4` (`promises-cars-garage.txt`).
- `TowTruck` (chain towing surfers): **OK** — `HarpoonChain` dmg `94 -> 408`, total `cdmg 661.8 -> 1339.9` (`promises-cars-garage.txt`).
- `IceCreamTruck` (music luring surfers to queue): **OK** — `car_lost 80.7 -> 28.7` (`promises-cars-garage.txt`).
- `Lawnmower` bag/burp (`NewCars.cpp:297-309`), `BumperCar` wall bounce (`NewCars.cpp:349-365`), `StretchLimo` drift tail sweep (`NewCars.cpp:243-259`), and the 5 home cars' map-force resistances (`HomeCars.cpp:19-40`: `SnowCat` ice grip, `PopcornHarvester` corn speed, `RunawayPiano` ship lean pull, `LostLuggage` airport belt carry, `FlyingSaucer` moon air gravity): **COULDN'T TEST** in Coast scenarios; verified by code inspection.

---

## 5. What Was Tested and What Wasn't

- **Tested in the headless C++ harness (`Coast`, seeded):**
  - All 15 drivers (with vs. without bonus), including `LuckyLou` across 20 rounds and `Kevin` across 5 seeds before & after PR #379.
  - All 15 cars' `TowerBonus` (with vs. without), including `Motorcycle` `Delivery` before & after PR #376.
  - All 13 F1-triggerable car tricks (with vs. without).
  - All 15 cars' garage upgrade scaling (`garage: 0` vs `garage: 2`), plus 13 of 15 cars' `FavoriteGround` (including the 5 older cars' `bOlderCars` default vs F1 toggle) and 3 special truck traits (`CrowdCrusher`, `Chain`, `Music`).
  - All 600 rows of `data/garage_upgrades.csv` checked against `data/garage_stats.csv`, `data/cars.csv`, `DefaultBuggy.ini`, and `data/rules.csv`; `node sim/check-data.mjs`.
- **Not tested in the harness (code inspection only):**
  - `Buggy` `CrowdSurf` and `MonsterTruck` `BellyFlop` tricks (no F1 trigger action; harness AI does not press the trick key).
  - `IceCreamTruck` (Sand) and `SwanBoat` (Water) `FavoriteGround` boost gain (harness AI driver stayed on Dirt roads).
  - Driver bonuses inside races (`RaceDirector::DressPlayer`, skipped in `-RaceTest=1` test mode).
  - Home cars' per-map force modifiers (`HomeCars.cpp:19-40` on Ski/Corn/Ship/Airport/Moon), `BumperCar` wall bounce, `StretchLimo` drift sweep, and Unreal UI/FX rendering.
