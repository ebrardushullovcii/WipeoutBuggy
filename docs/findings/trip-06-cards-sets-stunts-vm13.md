# Road Trip Job 6 — Cards, Sets, Stunts, and Merges (WIP: Code Audit Complete, Win-Rate Counts Pending)

- **Branch:** `trip-jobs/06-cards-sets-stunts-vm13`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Scope:** Every row in `data/trip_cards.csv` (49 cards: 9 stunts, 24 souvenirs, 12 boss rules, 4 tune-ups), every row in `data/trip_sets.csv` (8 sets), every stunt in `TripStunts.cpp`, and all 15 available merges in `data/super_weapons.csv` (`StormGrid` is excluded because it requires towers).

## 1. Code vs Text Audit — Confirmed Bugs & Mismatches (Worst First)

1. **`Loadout.cpp:108-127` + `TripMeta.cpp:109` — `GiantMode` downgrades `WideLoad` (`CarSize 1.45` overwritten to `1.25`):**
   - `data/trip_cards.csv:37` defines `WideLoad` with `Stat=CarSize, Value=1.45` ("A much bigger car that flattens the small ones and takes 35% more hits").
   - `FLoadout::Recount` applies `AFinds::Blessings` (`Loadout.cpp:118`) BEFORE `Effects` (`Loadout.cpp:119-126`), and assigns `Power.CarSize = V;` (overwrite). Taking `GiantMode` level 1 (`CarSize 1.25`) while carrying `WideLoad` **shrinks** the car from `1.45x` to `1.25x`!
   - Also applies to any future `CarSize` or `CritDamage` additive blessing in `AFinds::Blessings`.

2. **`TripStunts.cpp:243-248` + `RoadTrip.cpp` — `SecondSpare` fails to save the car from any lethal hit dropping from `>= 22%` HP straight to `<= 0%`:**
   - `data/trip_cards.csv:33`: "Saves you once when the car is nearly wrecked".
   - `TripStunts::Step` only checks `Trip.CarHealth() < Trip.CarMax() * .22f && Meta.UseUp("SecondSpare")` *after* `ARoadTrip::HurtCar` has already reduced `Health` to `0` and ended the trip (`IsOver() == true` halts `Tick` before `Meta.Step` runs). Any single boss hit or spike exceeding 22% HP kills the player with `SecondSpare` still unused.

3. **`WeaponFireBrigade.cpp:196` + `WeaponMerge.cpp:90-96` — `FireBrigade` never heals the car in Road Trip, and `FMergeAct::TankAt()` targets `(0, 0)`:**
   - In Road Trip `Round().Tank() == nullptr`, so `Round().TankShare()` returns `0.f < 0.999f` and `Round().Map().Tank` is `(0, 0)`.
   - `FireBrigade` (`WeaponFireBrigade.cpp:196`) sets `bTank = true` and throws every healing bucket toward a nonexistent tank at `(0, 0)` until `Given >= MostPerWave` (resetting every 60s minute-wave) — the car is **never** healed.
   - `FMergeAct::TankAt()` returning `(0, 0)` also misdirects `Sharknado` spare sharks (`WeaponSharknado.cpp:95`), `GhostArmy` babysitter (`WeaponGhostArmy.cpp:321,350`), and `SlipAndSlide` coffin sleds (`WeaponSlipAndSlide.cpp:266`) to world origin `(0, 0)` miles behind the car.

4. **`TripSets.cpp:281-295` + `data/trip_sets.csv:6` — `Ram` set tier 3 (`At6`) "Bosses feel every ram" is unimplemented dead code:**
   - `NextBossRam` is decremented on `TripSets.cpp:281` and never read anywhere. Only `FTripMeta::BossRam()` exists (a linear multiplier `1 + .25 * Tier("Ram")` across tiers 1/2/3 with no special `At6` boss-ram trigger).

5. **`TripSets.cpp:244-246` + `data/trip_sets.csv:4` — `Animals` set tier 3 (`At6`) "Feeding time comes twice as often" still requires 60 kills:**
   - `At4`: "after every 60 knockouts all animals go wild for 5 seconds". `At6`: "Feeding time comes twice as often and repairs the car a little".
   - Line 246 halves `WildRest` (`19.f -> 10.f`), but line 244 still gates on `WildKills >= 60` instead of `WildKills >= (T >= 3 ? 30 : 60)`.

6. **`TripStunts.cpp:231-232` + `TripSets.cpp:107,109` — `SnowGlobe` makes surfers cheer/dance instead of freezing (`FrozenUntil` never set):**
   - `data/trip_cards.csv:27`: "Freezes everybody around you every 20 seconds".
   - `TripStunts.cpp:232` sets `S->StopUntil` and `S->StopClip = ESurferClip::Cheer` without setting `S->FrozenUntil`.
   - Result: wrong animation (surfers cheer instead of freezing), fails to trigger `Water` set's `Now < S.FrozenUntil` damage bonus (`TripSets.cpp:107`) even though `SnowGlobe` belongs to `Water`, and accidentally triggers `Party` At6 (`StopClip == ESurferClip::Cheer`, +75% damage) instead!

7. **`WeaponKraken.cpp:192` — `Kraken` merge signature effect ("Next wave he can close one entrance") is a no-op in Road Trip:**
   - Road Trip has no map entrance roads (`Map().Roads` is only a 3 m synthetic road), so closing an entrance has no effect.

8. **`WeaponPinball.cpp:91-92` & `WeaponTsunami.cpp:193-209` — Per-wave merge limits reset every 60 seconds in Road Trip:**
   - Because `ARoadTrip::WaveNow` increments every 60s, `Pinball` can award up to 2 chests per minute (potentially 40 chests in a 20-minute trip!) and `Tsunami`'s `Big One` triggers every single minute (because `QueueLeft() == 0` is always true in Road Trip). Combined with `TollRoad` (+1 prize/chest) and `LuckyPenny`, `Pinball` is a game-breaking chest printer in Road Trip.

## 2. Complete Card-by-Card Code vs Text Verification (`data/trip_cards.csv`, 49 rows)

- **Stunts (9):**
  - `SidewaysSplash` (`TripStunts.cpp:84-90`): matches text (drift >= 0.35s, scales up to 2.5s).
  - `BatteringRam` (`TripStunts.cpp:95-115`, `TripMeta.cpp:216-218`): matches text (boosting throws surfers ahead every 0.08s and reduces ram slowdown/dents by 70%).
  - `CloseShave` (`TripStunts.cpp:285-313`): matches text (near misses within `[Box.Y+45, Box.Y+330]` trigger bang at 14/11/8 shaves + boost refill).
  - `FlipBombs` (`TripStunts.cpp:183-210`): matches text (every half flip drops `3 + L + ExtraCount` water bombs).
  - `Doughnut` (`TripStunts.cpp:251-283`): matches text (full 345° circle with radius <= 32 m blasts everyone inside). Note: not a member of any set in `data/trip_sets.csv`.
  - `Slipstream` (`TripStunts.cpp:142-154`): matches text (at `>= 88%` top speed knocks surfers behind every 0.3s).
  - `Snowball` (`TripStunts.cpp:172-177`, `TripMeta.cpp:215-219`): matches text (ramming builds `Snow` up to 0.6/0.8/1.0, boosting ram damage up to 6x, cutting slowdown/dents by up to 80%, and growing car size up to +30%).
  - `BunnyHop` (`TripStunts.cpp:211-212,315-332`, `TripMeta.cpp:212`): matches text (consecutive clean jumps within 2.6s stack `HopDamage` up to +80%/+140%/+220% weapon damage + landing shockwave + boost).
  - `Backfire` (`TripStunts.cpp:130-137`): matches text (boost >= 0.5s ends in fireball behind car).
- **Souvenirs (24):** All 18 stat souvenirs (`AirFreshener`, `SpareTire`, `FuzzyDice`, `Bobblehead`, `RacingStripes`, `BumperSticker`, `CupHolder`, `RoofRack`, `Sunroof`, `JerryCan`, `DuctTape`, `FishingMagnet`, `CoolBox`, `LuckyPenny`, `SpareKey`, `GardenGnome`, `CrackedWindshield`, `Trophy`) match text in `TripMeta.cpp` / `Loadout.cpp` (note `SpareKey` adds `Rolls += 2` in `TripMeta.cpp:476`). Among the 6 active souvenirs: `HotSauce`, `WhoopeeCushion`, `VacuumCleaner`, `SpeedTicket` match text (boss cap `0.8% + 0.4%*N` on `SpeedTicket` is intentional); `SnowGlobe` (#6) and `SecondSpare` (#2) have verified bugs above.
- **Boss Rules (12):** `NoSpeedLimit`, `LowGravity`, `RoadWorks`, `ExpressLane`, `WildAnimals`, `FreeParking`, `Passengers`, `SlipperyRoad`, `DeadEnd`, `TollRoad`, `ScenicRoute` match text; `WideLoad` has verified `CarSize` overwrite bug with `GiantMode` (#1).
- **Tune-ups (4):** `TuneDamage`, `TuneRate`, `TuneHealth` (+8% MaxHealth + 25% heal in `TripMeta.cpp:479`), `TuneArea` match text.

## 3. Win-Rate & Broken-Combo Measurements (Pending Harness Link & Runs)

- Pending: link `harness/build/play` on `bb7ded2ac`, fix verified bugs (#1–#6) one commit each with proof, and run 24-trip first-look + 200-trip set/merge/combo measurements.
