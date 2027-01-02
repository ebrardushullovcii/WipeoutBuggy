# Road Trip: Says vs Does Review (`f417623b9`)

**Scope read:** Base commit `f417623b9` (`origin/claude/project-thread-4cjhg6`). Read all Road Trip gameplay, UI, and F1 C++ files and data tables:
- **Weapons, merges, and shared loadout/effects:** `data/trip_arms.csv`, `trip_arm_levels.csv`, `trip_arm_evolutions.csv`, `trip_arm_evolution_stats.csv`, `trip_arm_merges.csv`, `trip_arm_effects.csv`, `trip_arm_leaves.csv`, `trip_arm_signs.csv`, `trip_weapons.csv`, `effects.csv`, `rules.csv`, `drivers.csv`, `WeaponAngryGoose.cpp`, `WeaponLostProperty.cpp`, `WeaponBathTime.cpp`, `WeaponBusLine.cpp`, `WeaponHoldTheLine.cpp`, `WeaponLoanShark.cpp`, `WeaponPassTheCorn.cpp`, `WeaponCraterMice.cpp`, `WeaponMovingHouse.cpp`, `WeaponConferenceCall.cpp`, `WeaponPyramidScheme.cpp`, `WeaponWildGooseChase.cpp`, `WeaponGarageSale.cpp`, `WeaponNightBus.cpp`, `WeaponCouchPotato.cpp`, `WeaponPawnShop.cpp`, `WeaponCouchSurfing.cpp`, `WeaponMovingDay.cpp`, `WeaponBlockbuster.cpp`, `WeaponBathtubRegatta.cpp`, `WeaponSwissCheese.cpp`, `WeaponGrandFinale.cpp`, `TripArms.cpp`, `Loadout.cpp`, `Loadout.h`, `Arsenal.cpp` (Road Trip & chain/duration hooks), `ArsenalWeapons.cpp`, `CarEffects.cpp`, `Crowd.cpp` (`Chill`/`Hurt`), `BuggyPawn.h/.cpp` (`SetSize`), `RoundGame.cpp` (`TakeCar`/`SeatDriver`/`MoveDrops`), `GameData.cpp` (`Table`/`TripTable`).
- **Cards, sets, curios, recipes, shop, cars, drivers, ranks, specials:** `data/trip_cards.csv`, `trip_keepsakes.csv`, `trip_sets.csv`, `trip_recipes.csv`, `trip_cars.csv`, `trip_drivers.csv`, `trip_ranks.csv`, `trip_specials.csv`, `trip_shop.csv`, `trip_features.csv`, `TripCards.cpp`, `TripGold.cpp`, `TripMeta.cpp`, `TripPowers.cpp`, `TripSets.cpp`, `TripStunts.cpp`, `TripCurios.cpp`, `TripCurios2.cpp`, `TripRecipes.cpp`, `TripCarRules.cpp`, `TripDriver.cpp`, `TripDriverRanks.cpp`, `TripLadders.cpp`, `TripLadders.h`, `TripSpecial.cpp`, `TripSpecial.h`, `TripShop.cpp`.
- **Bosses, foes, shows, lands, toys, secrets, events:** `data/trip_bosses.csv`, `trip_second_half.csv`, `trip_shows.csv`, `trip_minutes.csv`, `trip_zones.csv`, `trip_toys.csv`, `trip_secrets.csv`, `trip_parcels.csv`, `TripBosses.cpp`, `TripPatterns.cpp`, `TripSecondHalf.cpp`, `TripFoes.cpp`, `TripFolk.cpp`, `TripHunt.cpp`, `TripPacks.cpp`, `TripShows.cpp`, `TripShowsNew.cpp`, `TripLands.cpp`, `TripZones.cpp`, `TripToys.cpp`, `TripSecrets.cpp`, `TripExits.cpp`, `TripMoments.cpp`, `TripFeel.cpp`.
- **Dares, routes, levels, luggage, detours, deals, laps, jobs, daily, vacations, scrapbook, book, HUD, garage, F1 pages:** `data/trip_dares.csv`, `trip_routes.csv`, `trip_levels.csv`, `trip_luggage.csv`, `trip_detours.csv`, `trip_deals.csv`, `trip_laps.csv`, `trip_jobs.csv`, `trip_days.csv`, `trip_vacations.csv`, `trip_stops.csv`, `trip_meetings.csv`, `trip_awards.csv`, `trip_challenges.csv`, `trip_goals.csv`, `trip_letters.csv`, `RoadTrip.cpp`, `TripDares.cpp`, `TripDetours.cpp`, `TripDeals.cpp`, `TripLaps.cpp`, `TripJobs.cpp`, `TripRoute.cpp`, `TripChoices.cpp`, `TripMoney.cpp`, `TripDaily.cpp`, `TripVacation.cpp`, `TripStops.cpp`, `TripScrapbook.cpp`, `TripBook.cpp`, `TripAlbum.cpp`, `TripTips.cpp`, `TripHud.cpp`, `TripStop.cpp`, `TripDeck.cpp`, `TripScreens.cpp`, `TripGarageLook.cpp`, `TripRoutePage.cpp`, `TripTiles.cpp`, `TripReveal.cpp`, `TripSettings.h`, `TripPages.cpp`, `TripMetaPage.cpp`, `TripFoesPage.cpp`, `TripLandPage.cpp`, `TripRouteTune.cpp`.
- **Not read (non-tooltip / low-level rendering, audio, persistence, test harnesses):** `TripController.cpp`, `TripExtras.cpp`, `TripFilm.cpp`, `TripGround.cpp`, `TripLight.cpp`, `TripSave.cpp`, `TripScenery.cpp`, `TripSound.cpp`, `TripTest.cpp`, `TripWalk.cpp`.

*(Findings already covered in `origin/vm/review-all-texts`, `origin/vm/review-trip-weapons-and-merges`, `origin/vm/review-trip-bosses-and-lands`, `origin/vm/review-trip-garage-and-saves`, and `origin/trip-jobs/4-10-windows-by-reading` are excluded.)*

---

## Summary Table (Worst First)

| # | Severity | Item | What the text says | What code / data actually does | Text file:line | Code / data file:line |
|---|---|---|---|---|---|---|
| 1 | Critical | `DucksOnly` trophy (`Golden duck`) & `LuckyDice` lap prize (`CritDamage`) | `"Hard hits are 4% harder on every trip"` / `"hard hits deal 50% more"` | `Loadout.cpp` replaces `Power.CritDamage` (default `2.5`) with the summed Road Trip value instead of adding to it: `Golden duck` permanently sets every crit on every future trip to **0.04x** (96% damage loss), and `LuckyDice` sets crits to **0.5x** (half of a normal hit) | `data/trip_dares.csv:19`, `data/trip_laps.csv:22` | `Game/Source/WipeoutBuggy/Loadout.cpp:110`, `Loadout.h:53`, `TripMeta.cpp:129,137`, `TripDares.cpp:189`, `TripLaps.cpp:292` |
| 2 | Critical | `TravelIron`, `RoadHog`, `ExtraLarge`, `GrowthSpurt`, `PocketSize` (`CarSize`) | `"A slightly bigger car"` (`+0.06`) / `"Car grows a quarter bigger"` (`+0.25`) / `"The car grows and grows"` (`0.22/min`) / `"The car gets a tenth bigger every minute"` (`0.1/min`) / `"The car is half as big"` (`-0.55`) | `Loadout.cpp` replaces `Power.CarSize` (default `1.0`) with the raw sum from `TripMeta` and `BuggyPawn` does not clamp `Size`: `TravelIron` shrinks the car to **6% size**, `RoadHog` shrinks it to **25% size**, `ExtraLarge` and `GrowthSpurt` start at **0% (invisible)** (reaching `1.0x` only at 4m 33s / 10m 00s), and `PocketSize` sets **-0.55x (inverted/negative scale)** | `data/trip_keepsakes.csv:21`, `data/trip_laps.csv:23`, `data/trip_dares.csv:7,21`, `data/trip_days.csv:7` | `Game/Source/WipeoutBuggy/Loadout.cpp:111`, `BuggyPawn.h:159`, `BuggyPawn.cpp:1144`, `TripMeta.cpp:129,137,266`, `TripDares.cpp:190,192,238` |
| 3 | High | `PopcornHarvester` per-level trait & Rank 1 (`ExplodeChance`) | `"More surfers pop with every level"` / `"1% more surfers pop when beaten"` | Without the `ChainReaction` effect card, `Power.ExplodeHealthShare` stays **`0.f`**. `Arsenal.cpp` queues and plays the blast particles/sound, then calls `Crowd->Hurt(*S, 0.f, ...)`, which returns immediately at `Crowd.cpp:2118` — **0 damage and 0 knockback** | `data/trip_cars.csv:13`, `data/trip_ranks.csv:112` | `Game/Source/WipeoutBuggy/Loadout.h:54`, `Arsenal.cpp:901-903,1068-1077`, `Crowd.cpp:2118` |
| 4 | High | `BossHealth` stat (`CheeseRush`, `StraightToTheKing`, `BossBuffet`, `GymBoss`, `RoyalGuard`) | `"A smaller boss every 70 seconds"` (`BossBuffet`, `-0.45`) / `"Bosses take half as much again to beat"` (`GymBoss`, `+0.5`) / `"Bosses take 60% more to beat"` (`RoyalGuard`, `+0.6`) / `CheeseRush` (`+3`) & `StraightToTheKing` (`+3.5`) | `BossHealth` never scales boss spawn `MaxHealth` (`TripBosses.cpp:31`), adaptive `BossLength` (`TripPatterns.cpp:271`), or `Size` — it ONLY scales the DPS-cap duration `BossLasts` (`TripFoes.cpp:349`). `BossBuffet` bosses are full size and full HP; non-capped builds see 0% HP change on `GymBoss`/`RoyalGuard`; and `CheeseRush` / `StraightToTheKing` cap weapon DPS to **5 min** / **16.9 min** kill times inside 3-min / 5-min dares | `data/trip_days.csv:5`, `data/trip_luggage.csv:6`, `data/trip_detours.csv:11`, `data/trip_dares.csv:35,36` | `Game/Source/WipeoutBuggy/TripFoes.cpp:349`, `TripBosses.cpp:31`, `TripPatterns.cpp:271`, `TripSettings.h:51,55`, `data/trip_bosses.csv:10,11` |
| 5 | High | `HeadStart` shop upgrade Level 2 (`Packed the night before`) | `"Start with one more card to pick with every level"` | Adds `Shop.FindRef("HeadStart") * Trip.Need()` (`2 * 18 = 36 XP`) at start. Level 1 costs `18 XP` and Level 2 costs `42 XP` (`TripChoices.cpp:14`), so Level 2 (costing 600 gas) still gives only **1** starting card pick + `18/42` XP | `data/trip_shop.csv:29` | `Game/Source/WipeoutBuggy/TripMeta.cpp:76`, `TripChoices.cpp:14` |
| 6 | High | `Party` set (6 of a kind) | `"A bigger beat every 7 seconds and dancers take 75% more"` | Only boosts damage when `S.StopClip == ESurferClip::Cheer`; real dancing weapons and recipes (`DiscoBall`, `DanceFloor`, `BeachOrchestra`, `SaturdayNight`, `GrandFinale`, `CongaLine`) use `DancePoint`/`DanceSwim`/`DanceTwist`, so actual dancers get **+0%** | `data/trip_sets.csv:5` | `Game/Source/WipeoutBuggy/TripSets.cpp:109`, `ArsenalWeapons.cpp:1023,1028`, `WeaponDanceFloor.cpp:168,187`, `TripRecipes.cpp:192,198`, `WeaponGrandFinale.cpp:44` |
| 7 | High | `"A whole level"` / `"Two levels"` / `"Level up"` XP prizes (jobs, exits, `ScrapSwap` deal) | `"A whole level"` / `"Two levels"` / `"Level up and +18% damage"` | Awards `Max(Need() - Xp, 1)` (or `2.1 * (Need() - Xp)` for `"Two levels"`) instead of a full level's XP; near a level-up this pays as little as **1 XP**, and `"Two levels"` at >52% bar pays **less than 1 level** | `Game/Source/WipeoutBuggy/TripJobs.cpp:41`, `TripRoute.cpp:75`, `data/trip_deals.csv:6` | `Game/Source/WipeoutBuggy/TripJobs.cpp:142`, `TripRoute.cpp:242`, `TripDeals.cpp:349-350` |
| 8 | High | `AngryGoose` Level 5 | `"Both are always in a bad mood"` | `WeaponAngryGoose.cpp` never checks `Level() >= 5` for anger; `Anger` still starts at `0`, decays at `-0.25/s` while idle, and resets to `0` after every honk | `data/trip_arm_levels.csv:26` | `Game/Source/WipeoutBuggy/WeaponAngryGoose.cpp:38-123` |
| 9 | High | `LoanShark` | `"Everything that hits them is collected again, with interest"` | Collects only **50%** of damage taken (`Interest = 0.5f`), capped at `14x` base bite (`W.Damage * 14.f`) | `data/trip_arms.csv:4` | `Game/Source/WipeoutBuggy/WeaponLoanShark.cpp:28,139` |
| 10 | Medium | `Motorcycle` per-level trait | `"A little luckier with every level. Fast, but ramming hurts it"` | Grants `CritChance` (`+0.8%/level`, max `+24%`), **0 `Luck`** (`LostLuggage` uses the same word `"Luckier"` for actual `Luck`) | `data/trip_cars.csv:3` | `data/trip_cars.csv:3` (`Stat=CritChance, PerLevel=0.008, Most=0.24`), `TripMeta.cpp:133-134` |
| 11 | Medium | `MovingHouse` + `Duration` (`CoolBox`, `LongerLasting`, `SwanBoat`) | `"Trails and tornadoes last 12% longer"` / `"Everything lasts 2% longer"` | Divides orbit angular speed by `W.Seconds` (`2*PI / W.Seconds`), so `Duration` buffs make `MovingHouse` **orbit slower** and deal less DPS | `data/trip_cards.csv:23`, `data/trip_cars.csv:9`, `data/trip_dares.csv:30` | `Game/Source/WipeoutBuggy/WeaponMovingHouse.cpp:33`, `Arsenal.cpp:746` |
| 12 | Medium | `Pinchy` driver special (`Pinch of luck`) | `"Every hit is a critical hit for 6 seconds"` | Applies a flat `2.5x` damage multiplier in `FTripSpecial::More()` instead of forcing crits: ignores `CritDamage` upgrades and stacks multiplicatively with real crits (`6.25x`+) | `data/trip_specials.csv:6` | `Game/Source/WipeoutBuggy/TripSpecial.cpp:40`, `Loadout.h:53` |
| 13 | Medium | `EliteBet` roadside deal | `Get: "3x gas and a chest"` / `Cost: "Stake 15 gas and beat in 28s"` | Can be taken with **0 gas** yet refunds `15` gas on leaving the land; losing silently hits the car for **10% MaxHealth** + spawns 12 surfers; winning silently adds 65% remaining-level XP + 25% repair | `data/trip_deals.csv:4` | `Game/Source/WipeoutBuggy/TripDeals.cpp:318-323,406-423,506-511` |
| 14 | Medium | `EarlyBoss` roadside deal | `Get: "Double boss prize"` / `Cost: "Boss wakes right now"` | Silently buffs the spawned boss's `MaxHealth` by **+15%** (`ParamA = 0.15`), unmentioned in `Cost` | `data/trip_deals.csv:5` | `Game/Source/WipeoutBuggy/TripDeals.cpp:334-336` |
| 15 | Medium | `FlashFlood` land show | `"Jump over it or drive up a hill"` | Hit check tests `GroundedWheels == 0 && (P.Z - FloorAt(P)) > 170.f`; driving up a hill stays on `FloorAt(P)` and still gets hit | `data/trip_shows.csv:5` | `Game/Source/WipeoutBuggy/TripShows.cpp:187,199` |
| 16 | Medium | `Speed` set (6 of a kind) | `"Half the wait and twice the reach"` | Cuts wait in half (`3.0 s` -> `1.5 s`), but only grows boom length `3800` -> `5600` (**1.47x**, not 2x) and width `440` -> `560` (**1.27x**) | `data/trip_sets.csv:8` | `Game/Source/WipeoutBuggy/TripSets.cpp:150,302` |
| 17 | Medium | `Pinata` (`Paper donkey`) & `CrystalBall` | `"Every boss or 150 knockouts bursts in confetti and a shower of stars"` / `"Drive into it for a burst and stars"` | Star XP is hard-capped at `16 XP`/`18 XP` per star (`96`/`108 XP` total — <1% of a late-game level where `Need()` reaches `9,540+`), and `Pinata` has an undocumented `14 s` cooldown that silently drops twin-boss / rapid-kill triggers plus an undocumented `+3%` heal | `data/trip_cards.csv:103,104` | `Game/Source/WipeoutBuggy/TripCurios.cpp:147,156,623,660` |
| 18 | Medium | `Magnet` shop upgrade (`Bigger magnet`) | `"Picks up stars and money almost a metre farther away with every level"` | Stars gain `+0.8 m` per level (`RoundGame.cpp:1779`), but `TripMoney.cpp:47` multiplies `PickupRadius` by `0.6f`, so coins gain only **`+0.48 m`** per level (less than half a metre) | `data/trip_shop.csv:35` | `Game/Source/WipeoutBuggy/TripMoney.cpp:47`, `RoundGame.cpp:1779` |
| 19 | Low | License plates & `StampHard` goal use `"wipeout"` instead of `"Storm"` | `"Finish a trip on wipeout with this car"` / `"Wipeout"` badge / `"Get the wipeout stamp of any vacation"` | Level 4's display name in `data/trip_levels.csv:5` and `data/trip_awards.csv:5` is **`Storm`** (internal ID `Wipeout`); `TripScrapbook.cpp:30` and `data/trip_goals.csv:295` leak the internal name `"wipeout"` | `Game/Source/WipeoutBuggy/TripScrapbook.cpp:30,341-343`, `data/trip_goals.csv:295` | `data/trip_levels.csv:5`, `data/trip_awards.csv:5` |
| 20 | Low | `FTripBook::NameOf` & `TripAlbum::TileOf` call `Table()` instead of `TripTable()` | Challenge reward labels (`"Weapon: CouchSurfing"`, `"At level 2: LoanShark"`) | `TripBook.cpp:112` and `TripAlbum.cpp:193` look up weapons via `FGameData::Table()` (which omits `trip_arms.csv` while `bTripArms == false`) instead of `TripTable()`. If `FTripBook::All()` caches `Infos` before a trip starts (e.g. via F1 menu `TripMetaPage.cpp:126`), all 30 Road Trip weapon goals (`data/trip_goals.csv:322-351`) permanently show raw CamelCase IDs until `FTripBook::Reload()` | `data/trip_goals.csv:322-351` | `Game/Source/WipeoutBuggy/TripBook.cpp:81,112`, `TripAlbum.cpp:193`, `GameData.cpp:218-230` |
| 21 | Low | `TollRoad` rule | `"Every chest holds one more prize"` | Clamped to `5` (`FMath::Min(..., 5)`), so 5-prize jackpot chests gain **0** extra prizes | `data/trip_cards.csv:45` | `Game/Source/WipeoutBuggy/TripMeta.cpp:457` |
| 22 | Low | `SnowChains` route line | `"Hills and snow and everything you throw covers more ground"` | Activates `RoadWorks` (`Area +0.5`, `FireRate -0.15`), omitting the **-15% fire rate** penalty on the route card (unlike `LastCall` which states its drawback) | `data/trip_routes.csv:8` | `data/trip_routes.csv:8`, `data/trip_cards.csv:38` |

---

## Detailed Findings

### 1. Critical — `CritDamage` replace bug breaks `DucksOnly` trophy (`Golden duck`) permanently and turns `LuckyDice` into a 5x crit nerf
- **Where:** `data/trip_dares.csv:19`, `data/trip_laps.csv:22` vs `Game/Source/WipeoutBuggy/Loadout.cpp:110`, `Loadout.h:53`, `TripMeta.cpp:129,137`, `TripDares.cpp:189`, `TripLaps.cpp:292`.
- **How to trigger:**
  1. Win the `DucksOnly` dare (`Nothing but ducks`) to earn the `Golden duck` trophy (`CritDamage = 0.04`). Start any ordinary Road Trip without the `CriticalHit` effect. `TripDares::Stats` calls `Put("CritDamage", 0.04f)`, `TripMeta::AddUp` copies `Sums` to `AFinds::Blessings`, and `FLoadout::AddUp` runs `else if (Stat == "CritDamage") Power.CritDamage = V;` — overwriting the default `2.5f` with `0.04f`. Every critical hit on every future trip deals **4% of normal damage**.
  2. In Endless Laps, pick the `LuckyDice` lap prize (`CritChance +0.25, CritDamage +0.5`). Without the `CriticalHit` effect, `Power.CritDamage` becomes `0.5f` (or `0.54f` with `Golden duck`) — every crit deals **half** of a non-crit hit instead of `3.0x`.
- **How bad:** Critical. Winning a dare permanently cripples critical hits across all future trips (and even worse on crit-focused builds like `Motorcycle` or `LuckyDice`).
- **Suggested fix:** Because `Loadout.cpp` uses `CritDamage` as a replacement value for `effects.csv` (`CriticalHit` sets `2.5 / 2.75 / 3.0`), make `AFinds::Blessings` additive onto `Power.CritDamage` in `FLoadout::AddUp` (only replacing for `Effects`):
```diff
--- a/Game/Source/WipeoutBuggy/Loadout.cpp
+++ b/Game/Source/WipeoutBuggy/Loadout.cpp
@@ -106,11 +106,11 @@ void FLoadout::AddUp()
 		else if (Stat == "SnackChance") Power.SnackChance += V;
 		else if (Stat == "Thorns") Power.Thorns += V;
 		// These replace the usual number instead of adding to it.
 		else if (Stat == "ExtraHitShare") Power.ExtraHitShare = V;
-		else if (Stat == "CritDamage") Power.CritDamage = V;
+		else if (Stat == "CritDamage") Power.CritDamage = bAdding ? Power.CritDamage + V : V;
 		else if (Stat == "CarSize") Power.CarSize = V;
```
*(Or store `CritDamage` in `TripMeta` and add `Sums.FindRef("CritDamage")` after `Load.Recount()` so it also survives picking the `CriticalHit` effect.)*

---

### 2. Critical — `CarSize` replace bug shrinks the car on `TravelIron` (`0.06x`), `RoadHog` (`0.25x`), `ExtraLarge` & `GrowthSpurt` (`0.0x`), and inverts it on `PocketSize` (`-0.55x`)
- **Where:** `data/trip_keepsakes.csv:21`, `data/trip_laps.csv:23`, `data/trip_dares.csv:7,21`, `data/trip_days.csv:7` vs `Game/Source/WipeoutBuggy/Loadout.cpp:111`, `BuggyPawn.h:159`, `BuggyPawn.cpp:1144`, `TripMeta.cpp:129,137,266`, `TripDares.cpp:190,192,238`, `TripCarRules.cpp:550`.
- **How to trigger:**
  1. Equip the `TravelIron` keepsake (`CarSize = 0.06`) without `WideLoad` or `GiantMode`: `Sums["CarSize"] = 0.06` -> `Load.Power.CarSize = 0.06f` -> `Trip.Buggy->SetSize(0.06f)`. The car shrinks to **6% size** instead of growing 6%.
  2. Pick `RoadHog` lap prize (`CarSize = 0.25`) without `WideLoad`/`GiantMode`: car shrinks to **25% size** instead of `1.25x`.
  3. Start `ExtraLarge` dare (`Grow .22`) or `GrowthSpurt` daily (`Grow .1`): at `t = 0`, `GrownAt = 0.f`, so `Put("CarSize", 0.f)` sets `Power.CarSize = 0.f` (**invisible car**). `ExtraLarge` stays below `1.0x` for 4m 33s of its 6-minute dare; `GrowthSpurt` stays below `1.0x` for the **entire 10-minute Gold medal run**.
  4. Start the `PocketSize` dare (`CarSize -.55`): `Sums["CarSize"] = -0.55` -> `Power.CarSize = -0.55f` -> `ABuggyPawn::SetSize(-0.55f)` with no clamp (**negative/inverted scale** instead of `0.45x`).
- **How bad:** Critical. Every Road Trip additive `CarSize` source other than `WideLoad` (`1.45`) and `MonsterTruck10` (which manually added `1.f +` when `!WideLoad`) produces a tiny, zero-sized, or negatively scaled car.
- **Suggested fix:** Make all Road Trip `CarSize` entries deltas (`WideLoad` `+0.45`, `MonsterTruck10` `+.09f * R.N`, `TravelIron` `+0.06`, `RoadHog` `+0.25`, `Grow` `+rate * GrownAt`, `PocketSize` `-0.55`), add `Sums.FindRef("CarSize")` to `Power.CarSize` instead of replacing, and clamp `CarSize` / `SetSize` to `>= 0.35f`:
```diff
--- a/Game/Source/WipeoutBuggy/TripMeta.cpp
+++ b/Game/Source/WipeoutBuggy/TripMeta.cpp
@@ -263,7 +263,7 @@ void FTripMeta::Step(ARoadTrip& Trip, float Dt)
 	const float Easy = (1.f - .8f * Stunts.Snow) * (Stunts.bRamming ? .3f : 1.f);
 	Trip.CarInfo.RamSlowdown = RamSlowdown * Easy * (Trip.Buggy->GetState().bBoosting ? .3f : 1.f); // boost ploughs through a crowd
 	 Trip.CarInfo.RamDamageTaken = RamTaken * Easy * TripSettings::RamDents;
-	if (const float Size = Load.Power.CarSize * (1.f + .3f * Stunts.Snow); FMath::Abs(Size - SizeNow) > .02f) { SizeNow = Size; Trip.Buggy->SetSize(Size); }
+	if (const float Size = FMath::Max(Load.Power.CarSize, .35f) * (1.f + .3f * Stunts.Snow); FMath::Abs(Size - SizeNow) > .02f) { SizeNow = Size; Trip.Buggy->SetSize(Size); }
```
*(Plus convert `CarSize` handling for `Blessings` to additive `Power.CarSize = FMath::Max(Power.CarSize + V, 0.35f)` and update `WideLoad` `1.45 -> 0.45` and `TripCarRules.cpp:550` `1.f + .09f * R.N -> .09f * R.N`.)*

---

### 3. High — `PopcornHarvester` car trait and Rank 1 (`ExplodeChance`) fire 0-damage cosmetic explosions unless `ChainReaction` is also owned
- **Where:** `data/trip_cars.csv:13`, `data/trip_ranks.csv:112` vs `Game/Source/WipeoutBuggy/Loadout.h:54`, `Arsenal.cpp:901-903,1068-1077`, `Crowd.cpp:2118` (compare `CarEffects.cpp:201` for `SnackHeal`'s fallback).
- **How to trigger:** Buy `PopcornHarvester` (950 gas money; `"More surfers pop with every level"`, `ExplodeChance +0.004/lvl`, max `0.12`) or unlock its Rank 1 (`ExplodeChance +0.01`) and start a trip without taking the `ChainReaction` effect card. `Load.Power.ExplodeHealthShare` stays `0.f` (`Loadout.h:54`). When a surfer dies, `Arsenal.cpp:903` queues `Chain.Add({ S.Pos, 400.f * (1.f + P.Area), S.MaxHealth * 0.f, Now() + 0.12 })`. At `Arsenal.cpp:1068-1077`, the burst, ring, and `ChainBoom` sound play, then `Crowd->Hurt(*S, 0.f, ...)` immediately returns `0.f` at `Crowd.cpp:2118` — **zero damage, zero kills, zero knockback**.
- **How bad:** High. The entire per-level identity of a 950-gas unlockable car (and its Rank 1 perk) does literally nothing in gameplay unless the player also rolls and picks `ChainReaction`.
- **Suggested fix:** Fall back to `ChainReaction`'s Level 1 share (`0.35f`), mirroring `CarEffects.cpp:201` for `SnackHeal`:
```diff
--- a/Game/Source/WipeoutBuggy/Arsenal.cpp
+++ b/Game/Source/WipeoutBuggy/Arsenal.cpp
@@ -899,7 +899,8 @@ void AArsenal::SurferBeaten(const FSurfer& S, const FDamageFrom& From)
 	for (const FCarried& X : Load.Weapons) if (FWeaponAct* Mine = Act(X.Name)) Mine->Beaten(S, From.IsCar() && From.Weapon == X.Name);
 	const FPower& P = Load.Power;
 	if (!From.IsCar() || P.ExplodeChance <= 0.f || Dice.FRand() >= P.ExplodeChance) return;
+	const FEffectInfo* ChainInfo = Load.Effect("ChainReaction");
+	const float Share = P.ExplodeHealthShare > 0.f ? P.ExplodeHealthShare : ChainInfo ? ChainInfo->Level2[0] : 0.35f;
 	// A moment later, so a chain reaction runs through the crowd instead of happening all at once.
-	Chain.Add({ S.Pos, 400.f * (1.f + P.Area), S.MaxHealth * P.ExplodeHealthShare, Now() + 0.12 });
+	Chain.Add({ S.Pos, 400.f * (1.f + P.Area), S.MaxHealth * Share, Now() + 0.12 });
 }
```

---

### 4. High — `BossHealth` only scales the DPS-cap timer `BossLasts`, never boss HP or size — breaking `BossBuffet`, `GymBoss`, `RoyalGuard`, `CheeseRush`, and `StraightToTheKing`
- **Where:** `data/trip_days.csv:5`, `data/trip_luggage.csv:6`, `data/trip_detours.csv:11`, `data/trip_dares.csv:35,36` vs `Game/Source/WipeoutBuggy/TripFoes.cpp:349`, `TripBosses.cpp:31`, `TripPatterns.cpp:271`, `TripSettings.h:51,55`, `data/trip_bosses.csv:10,11`.
- **How to trigger:**
  1. Start `BossBuffet` (`data/trip_days.csv:5`, `"A smaller boss every 70 seconds"`, `BossHealth -.45`): `TripBosses.cpp:31` never multiplies spawn `Wants` by `1 + BossHealth`, `S.Size` is untouched, and `TripPatterns.cpp:271` still adapts `MaxHealth` toward `BossLength = 75 s`. The boss is neither visually smaller nor lower HP — only the anti-burst DPS cap shortens to `41.25 s`.
  2. Equip `GymBoss` (`data/trip_luggage.csv:6`, `BossHealth .5`, `"Bosses take half as much again to beat"`) or play `RoyalGuard` detour (`data/trip_detours.csv:11`, `BossHealth .6`, `"Bosses take 60% more to beat"`): a build that does not hit the `75 s` DPS cap sees **zero** increase in boss toughness (only high-DPS builds get time-gated to `112.5 s` / `120 s`, or `337.5 s` / `360 s` on `SurferKing`).
  3. Start `CheeseRush` (`data/trip_dares.csv:35`, `BossHealth 3`, `PlanetGouda` spawns at `30 s`, 3-min timer = `150 s` left) or `StraightToTheKing` (`data/trip_dares.csv:36`, `BossHealth 3.5`, `SurferKing` `Lasts = 3`, spawns at `40 s`, 5-min timer = `260 s` left): `TripFoes.cpp:349` divides `MaxHealth` by `75 * B.Lasts * (1 + BossHealth)` -> **`300 s` (5 min)** weapon-damage kill floor in a 2.5-min fight on `CheeseRush`, and **`1,012.5 s` (16.9 min)** weapon-damage kill floor in a 4m 20s fight on `StraightToTheKing` (capping weapons to at most 25.7% of the king's HP before time runs out, making victory depend almost entirely on open-boss rams).
- **How bad:** High. Every `BossHealth` modifier in dares, dailies, luggage, and detours either does nothing on normal DPS, fails its visual/HP text (`BossBuffet`), or imposes an unbeatable weapon-DPS time gate inside timed boss-rush dares (`CheeseRush`, `StraightToTheKing`).
- **Suggested fix:** Apply `FMath::Max(1.f + Trip.Meta.Sum("BossHealth"), .1f)` to boss spawn health in `TripBosses.cpp:31` and adaptive `BossLength` in `TripPatterns.cpp:271` (with `BossBuffet` also scaling `S.Size` slightly if `"smaller"` is meant visually), and do NOT multiply `TripSettings::BossLasts` by huge `BossHealth` values in `TripFoes.cpp:349` (or clamp the `BossLasts` multiplier so timed dares remain winnable with weapons).

---

### 5. High — `HeadStart` shop upgrade Level 2 (`Packed the night before`) fails to grant a second starting card pick
- **Where:** `data/trip_shop.csv:29` vs `Game/Source/WipeoutBuggy/TripMeta.cpp:76`, `TripChoices.cpp:14`.
- **How to trigger:** Buy Level 2 of `Packed the night before` (`HeadStart`, `PerLevel = 1`, `Levels = 2`, Level 2 price = `600` gas money, `"Start with one more card to pick with every level"`). At trip start (`Rank == 1`), `TripChoices.cpp:14` gives `Need(1) = 18` and `Need(2) = 42`. `TripMeta.cpp:76` runs `Trip.Xp += FMath::RoundToInt(Shop.FindRef("HeadStart") * Trip.Need());` = `2 * 18 = 36 XP`. On frame 1, `OfferLevel()` consumes `18 XP` for Level 2, leaving `18 XP < 42 XP`. The player starts with only **1** card pick (same as Level 1) instead of 2.
- **How bad:** High. Paying 600 gas money for Level 2 of `HeadStart` fails to deliver its advertised second starting card pick.
- **Suggested fix:** Compute the exact XP needed for `N` consecutive level-ups starting from `Trip.Rank` (or sum `Cost(Rank + k)` for `k = 0 .. HeadStart - 1`):
```diff
--- a/Game/Source/WipeoutBuggy/TripMeta.cpp
+++ b/Game/Source/WipeoutBuggy/TripMeta.cpp
@@ -73,7 +73,13 @@ void FTripMeta::Start(ARoadTrip& Trip)
 	for (int32 i = FMath::RoundToInt(Shop.FindRef("StartSouvenirs")); i > 0; --i) if (const FTripPart* P = RandomSouvenir(0.f, false)) Add(Souvenirs, P->Name, 1);
 	Trip.Weapons->Load.MoreWeapons = FMath::RoundToInt(Shop.FindRef("WeaponPlace")); Trip.Weapons->Load.MoreEffects = FMath::RoundToInt(Shop.FindRef("EffectPlace"));
 	if (Shop.FindRef("FirstRule") > 0.f) RulesOwed = 1;
-	Trip.Xp += FMath::RoundToInt(Shop.FindRef("HeadStart") * Trip.Need());
+	const int32 WasRank = Trip.Rank;
+	for (int32 i = FMath::RoundToInt(Shop.FindRef("HeadStart")); i > 0; --i)
+	{
+		Trip.Xp += Trip.Need();
+		++Trip.Rank;
+	}
+	Trip.Rank = WasRank;
```

---

### 6. High — `Party` set At6 `"dancers take 75% more"` ignores all real dancing weapons and recipes
- **Where:** `data/trip_sets.csv:5` vs `Game/Source/WipeoutBuggy/TripSets.cpp:109` (compare `ArsenalWeapons.cpp:1023,1028`, `WeaponDanceFloor.cpp:168,187`, `TripRecipes.cpp:192,198`, `WeaponGrandFinale.cpp:44`).
- **How to trigger:** Reach 6/6 `Party` set (`Showtime`) with `DiscoBall`, `DanceFloor`, `BeachOrchestra`, or `SaturdayNight`. When those weapons/recipes make surfers dance, they set `StopClip` to `DancePoint`, `DanceSwim`, or `DanceTwist`. `FTripSets::More` checks only `S.StopClip == ESurferClip::Cheer` (which only matches `Party`'s own beat drop and unrelated cheers/bows), so dancers from every dance weapon get **1.0x** instead of **1.75x**.
- **How bad:** High. The flagship 6-piece payoff of the `Party` set fails to synergize with the set's own signature dance weapons and recipes.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripSets.cpp
+++ b/Game/Source/WipeoutBuggy/TripSets.cpp
@@ -106,7 +106,8 @@ float FTripSets::More(const ARoadTrip& Trip, const FSurfer& S, FName Weapon) con
 	const double Now = Trip.Surfers->Clock();
 	if (const int32 T = Tier("Water"); T && (Now < S.WetUntil || S.IsSlowed(Now) || Now < S.FrozenUntil)) M *= T >= 3 ? 1.6f : 1.25f;
 	if (Tier("Animals") && IsOf(Weapon, "Animals")) M *= 1.25f;
-	if (Tier("Party") >= 3 && Now < S.StopUntil && S.StopClip == ESurferClip::Cheer) M *= 1.75f;
+	const bool bDances = (Now < S.StopUntil && (S.StopClip == ESurferClip::Cheer || S.StopClip == ESurferClip::DancePoint || S.StopClip == ESurferClip::DanceSwim || S.StopClip == ESurferClip::DanceTwist))
+		|| (S.Clip == ESurferClip::DancePoint || S.Clip == ESurferClip::DanceSwim || S.Clip == ESurferClip::DanceTwist);
+	if (Tier("Party") >= 3 && bDances) M *= 1.75f;
 	return M;
 }
```

---

### 7. High — `"A whole level"` / `"Two levels"` / `"Level up"` prizes pay only `Need() - Xp` (as little as 1 XP)
- **Where:** `Game/Source/WipeoutBuggy/TripJobs.cpp:41,142`, `TripRoute.cpp:75,242`, `data/trip_deals.csv:6`, `TripDeals.cpp:349-350`.
- **How to trigger:**
  1. Be at 90% of the XP bar and drive through a `"A whole level"` exit (`ETripPerk::Stars`), take `ScrapSwap` (`"Level up"`), or finish a `Stars` job (`"A whole level"`). It awards `Max(Trip.Need() - Trip.Xp, 1)` = only **10%** of a level (or **1 XP** if a level-up is already queued).
  2. Finish a big `Stars` job (`"Two levels"`) at 80% of the XP bar: `2.1 * (Need() - Xp)` = **42% of one level** — you only gain 1 level (finishing the last 20% + 22% into the next), not 2. Even from 0 XP, on levels 5–29 where each level costs `1.2x` the previous (`TripChoices.cpp:14`), `2.1 * Need(L)` is less than `Need(L) + Need(L+1) = 2.2 * Need(L)`, so `"Two levels"` falls short even at 0 XP.
- **How bad:** High. Players choose `"A whole level"` exits, `"Two levels"` jobs, and `ScrapSwap` expecting full level-ups, and lose up to 99% of the reward based on current XP bar fill.
- **Suggested fix:** Award `float(Trip.Need())` for one whole level (and `float(Trip.Need()) * 2.2f` for two levels):
```diff
--- a/Game/Source/WipeoutBuggy/TripJobs.cpp
+++ b/Game/Source/WipeoutBuggy/TripJobs.cpp
@@ -139,7 +139,7 @@ void FTripJobs::Finish(ARoadTrip& Trip, bool bGood)
 	const FVector Car = Trip.Buggy->GetActorLocation();
 	const auto Box = [&](bool bGold) { const FVector At = Spot(Trip, Trip.Ahead(26.f, 0.f)); if (bGold) Trip.Chests->DropGold(At); else Trip.Chests->Drop(At, false, 0.f, true); };
 	if (J->Prize == "Chest") Box(bBig);
-	else if (J->Prize == "Stars") Trip.TakeStars(float(FMath::Max(Trip.Need() - Trip.Xp, 1)) * (bBig ? 2.1f : 1.f) * Pay, 0);
+	else if (J->Prize == "Stars") Trip.TakeStars(float(Trip.Need()) * (bBig ? 2.2f : 1.f) * Pay, 0);
```
*(Same change in `TripRoute.cpp:242` and `TripDeals.cpp:349-350`.)*

---

### 8. High — `AngryGoose` Level 5 promises `"Both are always in a bad mood"`, but Level 5 never locks `Anger`
- **Where:** `data/trip_arm_levels.csv:26` vs `Game/Source/WipeoutBuggy/WeaponAngryGoose.cpp:38-123`.
- **How to trigger:** Level `AngryGoose` to Level 5. Inspect `WeaponAngryGoose.cpp`: `Level()` is never checked anywhere in the file. `G.Anger` still starts at `0`, decays at `-0.25/s` while idle (`line 108`), and resets to `0` after every honk (`line 117`). Only base CSV numbers (`Interval` `0.38 -> 0.30`) change.
- **How bad:** High. The Level 5 capstone description advertises a permanent-rage mechanic that is completely absent in code.
- **Suggested fix:** Either lock `G.Anger = 1.f` when `Level() >= 5` in `WeaponAngryGoose.cpp:89-118`, or update `data/trip_arm_levels.csv:26` to describe the faster attack cadence.
```diff
--- a/Game/Source/WipeoutBuggy/WeaponAngryGoose.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponAngryGoose.cpp
@@ -105,7 +105,7 @@ class FGooseAct : public FTripArmAct
 			if (G.Honk > 0.f) { G.Honk = FMath::Max(G.Honk - Dt, 0.f); continue; }
-			if (!S) { G.Anger = FMath::Max(G.Anger - Dt * 0.25f, 0.f); continue; }
+			if (!S) { G.Anger = Level() >= 5 ? 1.f : FMath::Max(G.Anger - Dt * 0.25f, 0.f); continue; }
 			if (G.Back > 0.f || (G.Next -= Dt) > 0.f) continue;
 			// Close enough: bite, or honk when he's had enough.
 			if (Far < 310.f)
@@ -114,7 +114,7 @@ class FGooseAct : public FTripArmAct
 				if (G.Anger >= 1.f)
 				{
-					G.Anger = 0.f; G.Honk = 0.7f; G.Next = W.Interval * 1.4f;
+					G.Anger = Level() >= 5 ? 1.f : 0.f; G.Honk = 0.7f; G.Next = W.Interval * 1.4f;
```

---

### 9. High — `LoanShark` says it collects `"Everything that hits them... with interest"`, but collects only 50%
- **Where:** `data/trip_arms.csv:4` vs `Game/Source/WipeoutBuggy/WeaponLoanShark.cpp:28,139` (compare `data/trip_arm_signs.csv:4`, which accurately says `"He collects a share of what everything else did"`).
- **How to trigger:** Take `LoanShark` and deal `1000` damage to a marked boss before the debt expires. `Interest` defaults to `0.5f` (`line 28`) and `Collect()` (`line 139`) deals `D.W.Damage + FMath::Min(D.Owes * Tuned(Interest), D.W.Damage * 14.f)` = `W.Damage + 500` (50% of damage dealt, capped at `14x` base bite), NOT `100%+` ("everything... with interest").
- **How bad:** High. Misleads players on the weapon's core damage formula by a factor of `>2x`.
- **Suggested fix:** Update `data/trip_arms.csv:4` to match `data/trip_arm_signs.csv:4` and the `0.5f` constant (e.g., `"Bites the toughest one around. Half of everything that hits them is collected again when the time is up"`).

---

### 10. Medium — `Motorcycle` says `"A little luckier with every level"`, but grants `CritChance`, not `Luck`
- **Where:** `data/trip_cars.csv:3` vs `TripMeta.cpp:133-134` (compare `data/trip_cars.csv:15` `LostLuggage`: `Stat=Luck`, `"Luckier with every level"`, and `data/trip_ranks.csv:12` `Motorcycle1`: `Stat=CritChance`, `"2% more chance to hit much harder"`).
- **How to trigger:** Select `Motorcycle` in the garage. The description promises `"A little luckier with every level"` (which everywhere else in Road Trip means card/chest `Luck`), while the CSV stat is `CritChance` (`+0.8%/level`, max `+24%`).
- **How bad:** Medium. Players picking `Motorcycle` for card/chest luck get zero `Luck` and an unexplained crit-chance ramp instead.
- **Suggested fix:**
```diff
--- a/data/trip_cars.csv
+++ b/data/trip_cars.csv
@@ -1,4 +1,4 @@
 Name,Weapon,Rank,Stunt,Set,Stat,PerLevel,Most,Price,Health,What
 Buggy,None,1,SidewaysSplash,Water,Damage,0.015,0.45,0,1.1,Hits 1.5% harder with every level
-Motorcycle,None,2,CloseShave,Speed,CritChance,0.008,0.24,250,1.45,"A little luckier with every level. Fast, but ramming hurts it"
+Motorcycle,None,2,CloseShave,Speed,CritChance,0.008,0.24,250,1.45,"More chance to hit much harder with every level. Fast, but ramming hurts it"
```

---

### 11. Medium — `Duration` buffs slow down `MovingHouse`'s orbit speed
- **Where:** `data/trip_cards.csv:23`, `data/trip_cars.csv:9`, `data/trip_dares.csv:30` vs `Game/Source/WipeoutBuggy/WeaponMovingHouse.cpp:33`, `Arsenal.cpp:746`.
- **How to trigger:** Merge `CouchSurfing` + `MovingDay` into `MovingHouse`, then pick `CoolBox` (`Duration +12%`), `LongerLasting`, or play `SwanBoat` (`Duration +2.5%/lvl`). `Arsenal.cpp:746` scales `W.Seconds` up by `1 + Duration`, and `WeaponMovingHouse.cpp:33` computes `Turn += Dt * 2.f * PI / FMath::Max(W.Seconds, 0.3f) * RateNow();`. Longer `W.Seconds` slows the ride's rotation speed and reduces sweep hits per second. *(Extends the `Blockbuster`/`GrandFinale` `Duration` issue from prior reviews to `MovingHouse`.)*
- **How bad:** Medium. Taking positive `Duration` upgrades actively nerfs a merged super weapon.
- **Suggested fix:** Use `W.L->Seconds` (base orbit period from table, unaffected by `Duration`) in `WeaponMovingHouse.cpp:33`:
```diff
--- a/Game/Source/WipeoutBuggy/WeaponMovingHouse.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponMovingHouse.cpp
@@ -30,7 +30,7 @@ class FMovingHouseAct : public FTripArmAct
 		Tune += Dt;
 		Hum("trip_house_loop", CarAt(), FMath::GetMappedRangeValueClamped(FVector2f(12.f, 18.f), FVector2f(1.f, 0.35f), Tune));
 		Open = FMath::FInterpTo(Open, FMath::Clamp(0.72f + Speed / 7000.f, 0.72f, 1.1f), Dt, 2.f);
-		Turn += Dt * 2.f * PI / FMath::Max(W.Seconds, 0.3f) * RateNow();
+		Turn += Dt * 2.f * PI / FMath::Max(W.L ? W.L->Seconds : W.Seconds, 0.3f) * RateNow();
```

---

### 12. Medium — `Pinchy` special `"Every hit is a critical hit"` is a flat `2.5x` multiplier, not guaranteed crits
- **Where:** `data/trip_specials.csv:6` vs `Game/Source/WipeoutBuggy/TripSpecial.cpp:40`, `Loadout.h:53`.
- **How to trigger:** Activate Pinchy's `Pinch of luck` special with `CriticalHit` (`CritDamage = 2.5–3.0x`) or high `CritChance`. `FTripSpecial::More()` returns a flat `2.5f` instead of forcing crit chance to `100%`. Non-crits get `2.5x` (ignoring `CritDamage`), while real crits stack on top for `2.5 * CritDamage` (`6.25x` to `7.5x`), and no crit visual/audio is triggered on non-crit hits.
- **How bad:** Medium. Contradicts the tooltip both in scaling with `CritDamage` and by double-dipping with `CritChance`.
- **Suggested fix:** Either expose a `ForceCrit()` flag from `FTripSpecial` read in `AArsenal::Wound` (instead of returning `2.5f` from `More()`), or reword `data/trip_specials.csv:6` to `"Everything hits two and a half times as hard for 6 seconds"`.

---

### 13. Medium — `EliteBet` deal has 0-gas refund exploit, undocumented 10% HP loss penalty, and undocumented win heal/XP
- **Where:** `data/trip_deals.csv:4` vs `Game/Source/WipeoutBuggy/TripDeals.cpp:318-323,406-423,506-511`.
- **How to trigger:**
  1. Take `EliteBet` while carrying `0` gas money (`PaidStake = FMath::Min(PurseNow, Stake)` charges `0`), then drive through an exit to another land: `TripDeals.cpp:509` refunds `BetStake` (`15` gas) — free money from nothing.
  2. Fail to kill the marked elite within 28 s: `FinishBet(Trip, false)` spawns 12 surfers and deals **10% MaxHealth** damage (`TripDeals.cpp:418-420`), which `Cost: "Stake 15 gas and beat in 28s"` never mentions.
  3. Win the bet: silently awards 65% of remaining level XP and a 25% heal (`TripDeals.cpp:409-410`) in addition to gas and a chest.
- **How bad:** Medium. Both an exploitable refund bug and a hidden 10% HP penalty that can kill a low-health car.
- **Suggested fix:** Store `BetStake = PaidStake;` at `TripDeals.cpp:323` so leaving the land only refunds what was actually staked, and state the loss penalty in `data/trip_deals.csv:4` (or remove the undocumented 10% HP hit).

---

### 14. Medium — `EarlyBoss` deal silently gives the boss +15% MaxHealth
- **Where:** `data/trip_deals.csv:5` vs `Game/Source/WipeoutBuggy/TripDeals.cpp:334-336`.
- **How to trigger:** Take the `EarlyBoss` roadside deal (`Cost: "Boss wakes right now"`). `ApplyEarlyBoss` multiplies the spawned boss's `MaxHealth` by `1.f + Info.ParamA * RiskScale` (`1.15x`), unmentioned in `Cost`.
- **How bad:** Medium. Hidden difficulty bump on a deal whose text says the only cost is waking the boss early.
- **Suggested fix:** Update `data/trip_deals.csv:5` `Cost` to `"Tougher boss wakes right now"` (or set `ParamA` to `0` if unintended).

---

### 15. Medium — `FlashFlood` says `"Jump over it or drive up a hill"`, but driving up a hill does not dodge it
- **Where:** `data/trip_shows.csv:5` vs `Game/Source/WipeoutBuggy/TripShows.cpp:187,199`.
- **How to trigger:** Trigger `FlashFlood` in Redwater Canyon and drive onto a hill/mesa while staying on the ground inside the 26 m half-width lane. `Up = float(P.Z) - Trip.FloorAt(Flat(P))` is `~0` on any hill, and `bOver` requires `Car.GetState().GroundedWheels == 0 && Up > 170.f`, so the car still takes the full hit and toss.
- **How bad:** Medium. The on-screen warning explicitly gives advice (`"or drive up a hill"`) that fails and causes avoidable damage.
- **Suggested fix:** Either check world elevation against the wave's floor height at `Front` (`P.Z > Trip.FloorAt(Front) + 250.f`) in `TripShows.cpp:199` for `FlashFlood`, or change `data/trip_shows.csv:5` to `"Jump over it or get out of its way"`.

---

### 16. Medium — `Speed` set At6 `"twice the reach"` is actually 1.47x length (1.27x width)
- **Where:** `data/trip_sets.csv:8` vs `Game/Source/WipeoutBuggy/TripSets.cpp:150,302`.
- **How to trigger:** Reach 6/6 `Speed` set (`Speed freak`). `Fast` threshold drops from `3.f` to `1.5f` (exact `"Half the wait"`), but `Boom()` uses `Long = bFar ? 5600.f : 3800.f` (`1.47x`, not `7600.f`) and `Wide = bFar ? 560.f : 440.f` (`1.27x`).
- **How bad:** Medium. Overstates the 6-piece range upgrade by ~35%.
- **Suggested fix:** Either change `5600.f` to `7600.f` in `TripSets.cpp:150` or reword `data/trip_sets.csv:8` to `"Half the wait and half again the reach"`.

---

### 17. Medium — `Pinata` and `CrystalBall` star XP caps turn late-game `"shower of stars"` into <1% of a level, plus `Pinata`'s hidden 14 s cooldown
- **Where:** `data/trip_cards.csv:103,104` vs `Game/Source/WipeoutBuggy/TripCurios.cpp:147,156,623,660`.
- **How to trigger:** Carry `Pinata` (`Paper donkey`) or `CrystalBall` past level 18 (`Need() > 1,500`, scaling to `9,540` at level 29). `TripCurios.cpp:147` clamps each star to `16.f` (`6 * 16 = 96 XP` max) and `line 623` clamps each star to `18.f` (`6 * 18 = 108 XP` max) — less than 1% of a level. Additionally, `Pinata` enforces an undocumented `14 s` cooldown (`PinataCool = 14.f` at `line 660`), so beating twin bosses within 14 s or chaining 150-kill bursts silently skips the burst (and it also silently heals `+3%` HP at `line 156`).
- **How bad:** Medium. Both curios promise XP star showers that scale by `Need()` early on and then flatline hard mid-trip; `Pinata`'s hidden 14 s cooldown also contradicts `"Every boss or 150 knockouts"`.
- **Suggested fix:** Remove or raise the `16.f`/`18.f` upper clamps in `TripCurios.cpp:147,623` (e.g., percentage of `Need()` without a tiny flat ceiling), and exempt boss kills from `PinataCool` (or document the cooldown).

---

### 18. Medium — `Magnet` shop upgrade (`Bigger magnet`) adds only `+0.48 m` per level for coins, not `"almost a metre"`
- **Where:** `data/trip_shop.csv:35` vs `Game/Source/WipeoutBuggy/TripMoney.cpp:47`, `RoundGame.cpp:1779`.
- **How to trigger:** Buy `Bigger magnet` (`PerLevel = 0.8`, `"Picks up stars and money almost a metre farther away with every level"`). `RoundGame.cpp:1779` uses `(CarInfo.PickupRadius + Weapons->Power().PickupRadius) * 100.f` (`+0.8 m/level` for stars), whereas `TripMoney.cpp:47` uses `(3.2f + Trip.Weapons->Power().PickupRadius * .6f) * 100.f` (`+0.48 m/level` for coins — less than half a metre).
- **How bad:** Medium. Overstates the coin pickup radius gain by nearly 2x (and similarly reduces the `Magnet` effect card's coin reach to 60% of its star reach).
- **Suggested fix:** Either change `data/trip_shop.csv:35` to `"Picks up stars almost a metre farther away and coins half a metre farther with every level"`, or remove the `.6f` dampener in `TripMoney.cpp:47` (note: removing `.6f` would also widen `Magnet` effect card coin pickup).

---

### 19. Low — License plates and `StampHard` goal leak internal difficulty name `"wipeout"` instead of `"Storm"`
- **Where:** `Game/Source/WipeoutBuggy/TripScrapbook.cpp:30,341-343`, `data/trip_goals.csv:295` vs `data/trip_levels.csv:5`, `data/trip_awards.csv:5`.
- **How to trigger:** Inspect the Scrapbook's `Plates` tab (`TripScrapbook.cpp:341-343`) or the `Vacation from hell` challenge (`data/trip_goals.csv:295`). `data/trip_levels.csv:5` names difficulty 4 **`Storm`** (internal ID `Wipeout`), and `data/trip_awards.csv:5` correctly says `"Finish {T} on Storm"`, but `TripScrapbook.cpp:30` hardcodes `LevelWords[2] = TEXT("wipeout")` (producing `"Finish a trip on wipeout with this car"` and badge `"Wipeout"`), and `data/trip_goals.csv:295` says `"Get the wipeout stamp of any vacation"`.
- **How bad:** Low. Confuses players looking for a `"wipeout"` difficulty level that is named `Storm` everywhere else.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripScrapbook.cpp
+++ b/Game/Source/WipeoutBuggy/TripScrapbook.cpp
@@ -27,7 +27,7 @@ const FName TripScrapbook::PlateLevel[PlateLevels] = { "Medium", "Hard", "Wipeou
 namespace
 {
 	const TCHAR* const PlateTitles[PlateLevels] = { TEXT("Blue plate"), TEXT("Gold plate"), TEXT("Chrome plate") };
-	const TCHAR* const LevelWords[PlateLevels] = { TEXT("medium"), TEXT("hard"), TEXT("wipeout") };
+	const TCHAR* const LevelWords[PlateLevels] = { TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
```
```diff
--- a/data/trip_goals.csv
+++ b/data/trip_goals.csv
@@ -292,5 +292,5 @@
-StampHard,Vacation from hell,StampTop,Trip,4,Money,2500,StampFour,False,False,Get the wipeout stamp of any vacation
+StampHard,Vacation from hell,StampTop,Trip,4,Money,2500,StampFour,False,False,Get the Storm stamp of any vacation
```

---

### 20. Low — `FTripBook::NameOf` and `TripAlbum::TileOf` use `Table()` instead of `TripTable()`, caching raw CamelCase weapon IDs if initialized before a trip
- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:81,112`, `TripAlbum.cpp:193` vs `GameData.cpp:218-230`, `TripMetaPage.cpp:126`, `data/trip_goals.csv:322-351`.
- **How to trigger:** Open the F1 menu (`Survival upgrades` page, `TripMetaPage.cpp:126`) from the main menu before starting any Road Trip (`FGameData::bTripArms == false`). `FTripBook::All()` runs `G.Says = SaysOf(G.Kind, G.Opens)` -> `NameOf()` -> `FGameData::Get().Table(TEXT("weapons"))` (`TripBook.cpp:112`), which omits `trip_arms.csv` while `bTripArms == false`, and caches `Infos` (`bInfos = true`). All 30 Road Trip weapon challenges (`data/trip_goals.csv:322-351`) permanently display raw IDs (`"Weapon: CouchSurfing"`, `"At level 2: LoanShark"`, etc.) even after entering Road Trip, because `ARoadTrip::BeginPlay()` never calls `FTripBook::Reload()`. (Compare `TripBook.cpp:59,126`, which already use `TripTable()`.)
- **How bad:** Low. Only triggers if `FTripBook` is queried before the first Road Trip begins, then persists for the session.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripBook.cpp
+++ b/Game/Source/WipeoutBuggy/TripBook.cpp
@@ -109,7 +109,7 @@ namespace
 			return R ? R->Text("DisplayName") : Name.ToString();
 		}
 		if (const FTripPart* P = TripCards::Find(Name)) return P->Title;
-		for (const TCHAR* T : { TEXT("weapons"), TEXT("effects") }) if (const FDataRow* R = FGameData::Get().Table(T).Find(Name)) return R->Text("DisplayName");
+		for (const TCHAR* T : { TEXT("weapons"), TEXT("effects") }) if (const FDataRow* R = FGameData::Get().TripTable(T).Find(Name)) return R->Text("DisplayName");
 		return Name.ToString();
 	}
```
```diff
--- a/Game/Source/WipeoutBuggy/TripAlbum.cpp
+++ b/Game/Source/WipeoutBuggy/TripAlbum.cpp
@@ -190,7 +190,7 @@ FTripTile TripAlbum::TileOf(FName Kind, FName Name)
 	T.Icon = FLootScreen::Icon(Name);
 	if (Kind == "Skill" || Kind == "Skill3") { T.What = Kind == "Skill" ? TEXT("You know how to use it now. It starts at level 2 when it comes onto the car") : TEXT("Nobody is better with it. It starts at level 3 when it comes onto the car"); return T; }
 	if (const FTripPart* P = TripCards::Find(Name)) { T.What = P->What; return T; }
-	for (const TCHAR* Table : { TEXT("weapons"), TEXT("effects") }) if (const FDataRow* R = FGameData::Get().Table(Table).Find(Name)) { T.What = R->Text("What"); return T; }
+	for (const TCHAR* Table : { TEXT("weapons"), TEXT("effects") }) if (const FDataRow* R = FGameData::Get().TripTable(Table).Find(Name)) { T.What = R->Text("What"); return T; }
 	return T;
 }
```

---

### 21. Low — `TollRoad` `"Every chest holds one more prize"` adds 0 on 5-prize jackpot chests
- **Where:** `data/trip_cards.csv:45` vs `Game/Source/WipeoutBuggy/TripMeta.cpp:457`.
- **How to trigger:** Take `TollRoad` (or play `NightShift` route) and open a golden/jackpot chest that already rolls 5 prizes. `FMath::Min((... 5 : 3 : 1) + (Rule("TollRoad") ? 1 : 0) + ..., 5)` caps the result at `5`, giving no bonus prize.
- **How bad:** Low. Minor edge case on jackpot chests.
- **Suggested fix:** Reword `data/trip_cards.csv:45` to `"Every chest holds one more prize, up to five"` (guess: UI deck assumes max 5 keys `One..Five` at `TripChoices.cpp:114-118`, so wording fix is safer than raising the cap).

---

### 22. Low — `SnowChains` route description omits the `-15%` fire rate drawback of `RoadWorks`
- **Where:** `data/trip_routes.csv:8` vs `data/trip_cards.csv:38`.
- **How to trigger:** View `SnowChains` (`Snow chains`) on the route picker: its line says `"Hills and snow and everything you throw covers more ground"`, omitting the `-15%` fire rate penalty applied by its starting rule `RoadWorks` (contrast `LastCall`, line 7, which states both `"faster"` and `"reach less far"`, and `Cruise`, line 6, which states both `"Two more"` and `"every hit hurts more"`).
- **How bad:** Low. Minor omission on route selection (the `RoadWorks` card itself states the drawback).
- **Suggested fix:** Update `data/trip_routes.csv:8` to `"Hills and snow: weapons cover half again the ground, a little slower"`.
