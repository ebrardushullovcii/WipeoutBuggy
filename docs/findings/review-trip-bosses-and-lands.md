# Road Trip Review (Part 2 of 3): Bosses and Lands

- **Branch / commit reviewed:** `origin/claude/project-thread-9mcjwf` at `18c58f3a47e722a68b59737e2c6fde0ecd2ed057`
- **Method:** Static code and table review (plus read-only Python cross-checks of `data/trip_*.csv` against `data/enemies.csv` and `TripScenery.cpp` rules). No game code or data was modified on this branch, and no live harness runs were executed.
- **Files read completely (Part 2 — bosses, foes, lands, routes, world):**
  - Bosses & foes: `Game/Source/WipeoutBuggy/TripFoes.h`, `TripFoes.cpp`, `TripBosses.cpp`, `TripPatterns.cpp`, `TripHunt.cpp`, `TripSecondHalf.h`, `TripSecondHalf.cpp`, `TripFolk.h`, `TripFolk.cpp`, `TripPacks.cpp`, `TripMoments.cpp`, `TripFoesPage.cpp`
  - Lands, routes & world: `Game/Source/WipeoutBuggy/RoadTrip.h`, `RoadTrip.cpp`, `EndlessLand.h`, `EndlessLand.cpp`, `EndlessLandNew.cpp`, `TripZones.cpp`, `TripGround.h`, `TripGround.cpp`, `TripScenery.h`, `TripScenery.cpp`, `TripLight.h`, `TripLight.cpp`, `TripLands.cpp`, `TripLandPage.cpp`, `TripPowers.cpp`, `TripRoute.h`, `TripRoute.cpp`, `TripRouteTune.cpp`, `TripRoutePage.cpp`, `TripExits.h`, `TripExits.cpp`, `TripShows.h`, `TripShows.cpp`, `TripShowsNew.cpp`, `TripToys.h`, `TripToys.cpp`, `TripStops.cpp`, `TripJobs.h`, `TripJobs.cpp`, `TripSecrets.h`, `TripSecrets.cpp`, `TripDetours.h`, `TripDetours.cpp`, `TripVacation.h`, `TripVacation.cpp`, `TripLaps.h`, `TripLaps.cpp`, `TripSave.cpp`, `TripSettings.h`, `TripTables.h`, `ModeMusic.cpp`
  - Cross-checked interfaces in neighboring files: `TripDares.cpp` (boss/land/vacation rules), `TripBook.cpp` (route unlocks and goals), `TripMeta.cpp` (`BossDown` / `BossCount` hook), `Crowd.cpp` (`Gather` and `Hurt`)
  - Tables read and cross-checked: `data/trip_bosses.csv`, `data/trip_second_half.csv`, `data/trip_minutes.csv`, `data/trip_zones.csv`, `data/trip_routes.csv`, `data/trip_levels.csv`, `data/trip_light.csv`, `data/trip_exits.csv`, `data/trip_shows.csv`, `data/trip_toys.csv`, `data/trip_secrets.csv`, `data/trip_stops.csv`, `data/trip_vacations.csv`, `data/trip_laps.csv`, `data/trip_jobs.csv`, `data/trip_detours.csv`, `data/trip_places.csv`, `data/trip_scenery.csv`, `data/trip_dares.csv`, `data/trip_luggage.csv`, `data/trip_goals.csv`, `data/trip_challenges.csv`
- **Intentionally left to Parts 1 & 3 (not reviewed here):** weapons/cards/sets/gold/recipes (`TripCards*`, `TripSets*`, `TripGold*`, `TripRecipes*`, `TripArm*`), cars/drivers/ladders/specials/stunts (`TripCarRules*`, `TripLadders*`, `TripDriverRanks*`, `TripSpecial*`, `TripStunts*`), garage/HUD/stop screens/sound/film (`TripScreens*`, `TripTiles*`, `TripHud*`, `TripStop*`, `TripSound*`, `TripFilm*`, `TripWalk*`, `TripDeals*`, `TripShop*`, `TripScrapbook*`, `TripDaily*`).

---

## Critical

### 1. Diving bosses (`SharkRider`, `PlanetGouda`) can stay permanently underground (`S.bUnder = true`) when a move aborts at >130 m
- **Where:** `Game/Source/WipeoutBuggy/TripBosses.cpp:136`, `195`, `264`
- **How to trigger:** Fight `SharkRider` or `PlanetGouda` (both set `B.bDives = true` at line 38). While the boss is mid-`"Dive"` or mid-`"Leap"` (`Part` between `0.12` and `0.97`, so line 264 sets `S.bUnder = true`), boost or bounce more than 130 m away (for example off a trampoline or ramp). Line 195 fires `if (Far > 130.f) { Done(); return; }`.
- **How bad:** **Critical.** `Done()` (line 136) clears `B.Act`, `S.Boss.Act`, and `S.Lift`, **but never clears `S.bUnder`**. `ACrowd::IsFoe` (`Crowd.h:514`) returns `false` while `S.bUnder` is true, so all weapons, ramming, camera targeting, and second-half collisions ignore the boss until he happens to finish another `"Dive"` or `"Leap"` cleanly. In the meantime he still walks/chases/attacks while completely untargetable and invulnerable. (Compare `Bosses.cpp:79` in normal rounds, which explicitly resets `S.bUnder = false` whenever a boss is not diving.)
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripBosses.cpp
+++ b/Game/Source/WipeoutBuggy/TripBosses.cpp
@@ -133,7 +133,7 @@ void FTripFoes::Fight(ARoadTrip& Trip, FTripBoss& B, float Dt)
 		Trip.HealCar(Trip.MaxHealth * (B.Lasts > 2.f ? .35f : .15f));
 	}
 	if (FTripSecondHalf::Step(Trip, *this, S, B, Dt)) return;
-	const auto Done = [&] { B.Act = NAME_None; B.Time = 0.f; B.Rest = (2.6f - .7f * B.Phase) * TripSettings::BossRest; S.Boss.Act = EBossAct::None; S.Lift = 0.f; };
+	const auto Done = [&] { B.Act = NAME_None; B.Time = 0.f; B.Rest = (2.6f - .7f * B.Phase) * TripSettings::BossRest; S.Boss.Act = EBossAct::None; S.Lift = 0.f; S.bUnder = false; };
 	const auto Kids = [&](FName Who, int32 Count, float Ring)
```

### 2. Vacation soft-locks in `EPhase::Meet` if the player picks a keepsake-choice option after owning all keepsakes
- **Where:** `Game/Source/WipeoutBuggy/TripVacation.cpp:617` (compare `377`)
- **How to trigger:** In a vacation where the player has already collected all keepsakes (so `Deal(3)` returns an empty array), visit a `Meet` stop and choose an option whose `M->Get[i]` contains `Pick` (causing `GiveAll()` to return `true`).
- **How bad:** **Critical (permanent soft-lock).** Unlike `Arrive()` at line 377 (`T.Phase = T.Offer.Num() ? EPhase::Prize : EPhase::Way;`), line 617 unconditionally enters `EPhase::Prize` with `T.Offer` empty. `TripVacation::Choices()` returns `T.Offer.Num()` (`0`), and `EPhase::Prize` has no fallback button to return to the map, leaving the vacation screen stuck with zero selectable options.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripVacation.cpp
+++ b/Game/Source/WipeoutBuggy/TripVacation.cpp
@@ -614,7 +614,11 @@ bool TripVacation::Choose(ARoadTrip& Trip, int32 i)
 	{
 		const FMeeting* M = Named(Meetings(), T.Met);
 		if (!M || CostOf(M->Get[i]) > T.Cash) return false;
-		if (GiveAll(M->Get[i])) { T.Offer = Deal(3); T.Phase = EPhase::Prize; T.Met = NAME_None; T.Write(); return true; }
+		if (GiveAll(M->Get[i]))
+		{
+			T.Offer = Deal(3); T.Phase = T.Offer.Num() ? EPhase::Prize : EPhase::Way; T.Met = NAME_None; T.Write();
+			return true;
+		}
 		const FString News = T.News; OnTheRoad(); T.News = News; T.Write();
 		return true;
 	}
```

---

## High

### 3. Single `BossId` breaks multi-boss fights (`TwinBoss`, `Pairs` luggage/detour/vacation, Endless `Bosses` curse, F1 `CallBoss`)
- **Where:** `Game/Source/WipeoutBuggy/TripHunt.cpp:358-365`, `375-379`, `394`, `451`; `Game/Source/WipeoutBuggy/TripMoments.cpp:17-18`, `46-47`, `80`; `Game/Source/WipeoutBuggy/TripMeta.cpp:193`, `220-228`; `Game/Source/WipeoutBuggy/TripLaps.cpp:329-338`, `453-457`
- **How to trigger:** Fight any pair of bosses — Endless Lap 2+ (`DoubleShift` / `TwinBoss`), Endless `Bosses` curse (`TripHunt.cpp:377`), `InPairs` luggage, `TwoForOne` detour, `Honeymoon` vacation, or F1 `CallBoss`.
- **How bad:** **High.** `ARoadTrip` tracks only one `int32 BossId`, even though `Foes.Alive` holds multiple bosses. Concretely:
  1. **Wrong dangers deleted on kill:** When Boss B spawns while Boss A (`BossId`) is alive, `SendBoss` calls `BossLands(BossB)` which overwrites `Moment.Who` with Boss B's name (`TripMoments.cpp:18`). When Boss A later dies, `BossFalls` (`TripMoments.cpp:47`) deletes `D.By == Moment.Who` — wiping **Boss B's** telegraphed attacks while leaving dead Boss A's attacks live!
  2. **Lost boss count, heals, rules, rolls, and `LapTwinBounty`:** Only the death of `BossId` increments `BossCount` (`TripHunt.cpp:360`). Killing the second boss never increments `BossCount`, never grants the 30%/10% kill heal, never grants `RulesOwed` / `Rolls` / `BossHeal`, and never calls `TripExtras::BossDown` (`TripMeta.cpp:226`). As a direct result, `TripLaps.cpp:329-338` (`LapTwinBounty`, which checks `++PairBossCount; if (PairBossCount % 2 == 0)`) drops a gold chest only **once per two pairs (4 bosses)** instead of once per pair.
  3. **Premature end-of-boss state:** If Boss A (`BossId`) dies first while Boss B is still alive, `BossId` becomes `0`. Immediately: crowd throttling drops (`Busy` jumps from `0.4f` to `1.0f`, `TripHunt.cpp:394`), `CrossRoad` (`379`), land shows (`TripShows.cpp:250`, `TripLands.cpp:30`), road-job offers (`TripJobs.cpp:169`), and restricted minute events (`TripHunt.cpp:451`) fire on top of Boss B, the HUD boss bar disappears, and `BossId == 0` allows `SkipToBoss` / `NoBreather` to spawn yet another boss while Boss B is still fighting.
- **Suggested fix:** Track every boss in `Foes.Alive` (or promote `BossId` to the next surviving boss and count every boss death in `Foes.Alive`), and clean up dangers by dead surfer `Owner` ID instead of `Moment.Who`:
```diff
--- a/Game/Source/WipeoutBuggy/TripMoments.cpp
+++ b/Game/Source/WipeoutBuggy/TripMoments.cpp
@@ -44,7 +44,7 @@ void ARoadTrip::BossFalls(const FString& Name, const FString& Line)
 	Hurts.Reset();
 	// What the boss had still thrown doesn't come down any more.
 	const FName Its = Moment.Who;
-	if (!Surfers->Find(BossId)) Foes.Dangers.RemoveAll([Its](const FTripDanger& D) { return D.By == Its; });
+	Foes.Dangers.RemoveAll([this, Its](const FTripDanger& D) { return D.Owner ? !Surfers->Find(D.Owner) : D.By == Its; });
 	Effects->Confetti(At + FVector(0., 0., 300.), 60);
```
```diff
--- a/Game/Source/WipeoutBuggy/TripHunt.cpp
+++ b/Game/Source/WipeoutBuggy/TripHunt.cpp
@@ -357,13 +357,26 @@ void ARoadTrip::Hunt(float Dt)
 	const bool bBreath = InMinute > 54.f;
-	if (BossId && !Surfers->Find(BossId))
+	// Note: count every boss removed from Foes.Alive (in TripFoes.cpp:344) or keep a dead-boss list,
+	// and promote BossId to the next surviving boss in Foes.Alive before clearing BossId to 0.
+	if (BossId && !Surfers->Find(BossId))
 	{
-		BossId = 0; ++BossCount;
+		BossId = 0;
+		for (const FTripBoss& B : Foes.Alive) if (Surfers->Find(B.Id)) { BossId = B.Id; break; }
+		++BossCount;
```
*(Note: To count Boss B when Boss B dies before Boss A, `FTripFoes::Step` at `TripFoes.cpp:344` should record removed boss IDs/names before `Alive.RemoveAll(...)`, and `Hunt` + `TripMeta` should process each killed boss rather than only `BossId` / single `BossGone`.)*

### 4. Vacation Stop 1 ignores the map's chosen land (`S.Land`), and later stops leak an unfinished second-half boss into the next stop
- **Where:** `Game/Source/WipeoutBuggy/TripVacation.cpp:444-474` (and `335-352`, `548`)
- **How to trigger:**
  - *Part A:* Start any vacation and pick a Row 0 stop whose `S.Land` differs from `V->Route`'s starting land (e.g. pick a non-start land on the vacation map).
  - *Part B:* Finish a non-boss vacation stop (e.g. a Kills or Minutes stop) while a boss is alive and in its second half (`<= 50%` HP), then proceed to the next driving stop.
- **How bad:** **High.**
  - *Part A:* On Row 0, `T.Car` is `nullptr`, so `GoTo()` skips lines 446–472 (where `O->SetStringField("land", S.Land)` lives). `TripVacation::Make()` only sets `Out.Route = V->Route`, never `S.Land`. Stop 1 therefore always launches in the route's default start land rather than the land shown on the vacation map.
  - *Part B:* On Row >= 1, `GoTo()` copies `T.Car` (`FTripSave::Picture(Trip)`) and clears `exits` and `won`, **but forgets to remove `"secondHalfBosses"`** (written by `FTripSecondHalf::Keep` at `TripSecondHalf.cpp:442`). When the next stop resumes, `FTripSecondHalf::Resume` (`TripSecondHalf.cpp:458`) immediately respawns the previous stop's half-dead boss 45 m in front of the car at second 0 of the new stop.
- **Suggested fix:** Remove `"secondHalfBosses"` in `GoTo()` (exact fix below); for Part A, add an optional `FName Land` field on `FTripDare` / `FTripBook::FLoan` (checked in `RoadTrip.cpp` when building the initial `FEndlessLand`) and set `Out.Land = S.Land;` in `TripVacation::Make`.
```diff
--- a/Game/Source/WipeoutBuggy/TripVacation.cpp
+++ b/Game/Source/WipeoutBuggy/TripVacation.cpp
@@ -453,6 +453,7 @@ namespace
 			double From = 0.; if (Counted) (*Counted)->TryGetNumberField(D.Count.ToString(), From);
 			O->SetStringField(TEXT("land"), S.Land.ToString()); O->SetStringField(TEXT("level"), D.Level.ToString());
 			O->SetNumberField(TEXT("moves"), Num(TEXT("moves")) + 1.); O->SetBoolField(TEXT("exits"), false); O->SetBoolField(TEXT("won"), false);
+			O->RemoveField(TEXT("secondHalfBosses"));
```

### 5. Streamed nearby tiles stay non-solid until the car crosses another 96 m tile boundary
- **Where:** `Game/Source/WipeoutBuggy/TripGround.cpp:793-801` (compare `404`, `652-700`)
- **How to trigger:** Start a trip or change lands (`Change()` builds `-1..1` synchronously), then boost rapidly across tile borders so an adjacent tile (`Distance(It.Key(), Center) <= 1`) finishes async generation in `Jobs` *after* the car has already stepped into the new `Center` tile.
- **How bad:** **High.** `Follow()` calls `Harden()` only when `Here != Center` (line 793) or when `bWasSolid` toggles (line 812). When an async tile arrives at line 798 (`Place(It.Key(), MoveTemp(Tile), true)`), `Harden()` is never called. Every `Big` solid house/rock/pillar on that newly placed neighbor tile has no `UCapsuleComponent` and is absent from `Hard` — letting the car and surfers pass straight through solid buildings until the car crosses another 96 m tile border.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripGround.cpp
+++ b/Game/Source/WipeoutBuggy/TripGround.cpp
@@ -795,7 +795,11 @@ namespace
 			}
 			for (auto It = Jobs.CreateIterator(); It; ++It) if (It.Value().IsReady())
 			{
-				if (Distance(It.Key(), Here) <= Radius) { auto Tile = It.Value().Get(); Place(It.Key(), MoveTemp(Tile), true); }
+				if (Distance(It.Key(), Here) <= Radius)
+				{
+					auto Tile = It.Value().Get(); Place(It.Key(), MoveTemp(Tile), true);
+					if (Distance(It.Key(), Center) <= 1) Harden();
+				}
 				It.RemoveCurrent();
 				break; // at most one render upload and collision cook per picture
 			}
```

### 6. `WorldTour` route requires all 9 lands (including `Park`) while the garage says "Drive through all eight lands" (`8 / 8` stays locked)
- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:575`, `589-590`; `data/trip_routes.csv:10`
- **How to trigger:** Visit the 8 original lands (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`) without visiting `Park`, then open the route picker in the garage.
- **How bad:** **High (misleading / appears broken).** `TripTables::Lands()` (`TripTables.h:49-54`) reads every row of `data/trip_zones.csv`, which now has **9** lands (including `Park`). `IsRouteOpen("WorldTour")` checks all 9 entries (`TripBook.cpp:575`), so it returns `false` until `Park` is also visited. Meanwhile `TripBook.cpp:589` hardcodes `C.How = TEXT("Drive through all eight lands"); C.Need = 8.f;` while summing all 9 lands into `C.Now`. The player sees `8 / 8` on the locked World Tour card with no indication that Lunatic Park is required. In addition, `data/trip_routes.csv:10` (`WorldTour`) still omits `Park` from its `Lands` column (`Redwater|Dam|Corn|Ship|Airport|Ski`), and `data/trip_challenges.csv:29` still reads `"See all 8 kinds of land in one trip"`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripBook.cpp
+++ b/Game/Source/WipeoutBuggy/TripBook.cpp
@@ -586,8 +586,9 @@ TArray<FTripChoice> FTripBook::Routes() const
 		C.Name = R.Name; C.Title = R.Title; C.What = R.Line; C.bPicked = R.Name == Picked; C.bOpen = IsRouteOpen(R.Name);
 		if (!C.bOpen && R.Opens == "All")
 		{
-			C.How = TEXT("Drive through all eight lands"); C.Need = 8.f;
-			for (const FName L : TripTables::Lands()) C.Now += Totals.FindRef(FName(*(TEXT("Land@") + L.ToString()))) > 0.f;
+			const TArray<FName> AllLands = TripTables::Lands();
+			C.How = FString::Printf(TEXT("Drive through all %d lands"), AllLands.Num()); C.Need = float(AllLands.Num());
+			for (const FName L : AllLands) C.Now += Totals.FindRef(FName(*(TEXT("Land@") + L.ToString()))) > 0.f;
 		}
```

### 7. Single-frame burst damage can kill a boss inside `ACrowd::Hurt`, bypassing both `BossLasts` and `SurferKing`'s kneeling finish
- **Where:** `Game/Source/WipeoutBuggy/Crowd.cpp:2118`, `2125`; `Game/Source/WipeoutBuggy/TripFoes.cpp:344-356`; `Game/Source/WipeoutBuggy/TripPatterns.cpp:278-291`
- **How to trigger:** Fight `SurferKing` (or any boss near low HP) with a high-burst late-game build (e.g. merged/gold weapons or flip-triggered `Weapons->FireNow()`). Deal `>= 5%` of `SurferKing`'s `MaxHealth` in a single frame when he is kneeling at 5% HP (or drop him from `> 5%` to `<= 0` in one frame).
- **How bad:** **High.** Both the `BossLasts` per-second damage cap (`TripFoes.cpp:349-356`) and `SurferKing`'s 5% HP floor while kneeling (`TripPatterns.cpp:278-291`) run *after the fact* inside `FTripFoes::Step()`. However, `ACrowd::Hurt` (`Crowd.cpp:2125`) immediately calls `Beat(S, From)` whenever `S.Health <= 0.001f`, setting `S.bDead = true`. On the next `FTripFoes::Step()`, line 344 (`Alive.RemoveAll(...)`) deletes the boss before either clamp runs. Thus:
  - A strong single-frame weapon burst kills `SurferKing` from range, skipping his `"is on his knees / Finish it with the car!"` sequence even while he is already kneeling at 5% HP.
  - Any boss whose remaining HP is exceeded in a single frame bypasses the `BossLasts` cap entirely.
- **Suggested fix:** Enforce a floor inside `ACrowd::Hurt` (or via a `bBoss` check only when Road Trip is active so normal rounds are unchanged) whenever a Road Trip boss has not been rammed to death — e.g., clamp `S.Health` at `FMath::Max(1.f, ...)` in Road Trip until `FTripFoes::Step` applies `B.Spare` / kneeling and explicitly calls `Beat` when legitimate kill damage lands. *(Not writing an inline diff because `Crowd.cpp` is shared with normal rounds and requires careful gating so normal rounds stay bit-identical.)*

### 8. `TripLaps`: `QuickWarn` twist double-applies to `HotTail`, `WaveWall`, and `MeteorRing`
- **Where:** `Game/Source/WipeoutBuggy/TripLaps.cpp:448`, `460-477`, `530`, `561`
- **How to trigger:** Reach Endless Lap 3+ (so `QuickWarn` is active, setting `WarnScale = 0.8f`) alongside `HotTail` (Lap 1), `WaveWall` (Lap 6), or `MeteorRing` (Lap 8).
- **How bad:** **High (unfair late-lap warnings).**
  - `HotTail` (line 448) pre-multiplies radius by `1.12f` and warning time by `WarnScale` (`0.8f`), and then 12 lines later on the **same tick**, the `QuickWarn` loop (lines 460–477) sees `D.Born > SeenDangerBorn` and multiplies `Span *= 0.8` and `D.Radius *= 1.12f` **a second time** (`0.64x` warning time, `1.254x` radius!).
  - `WaveWall` (line 530) and `MeteorRing` (line 561) run *after* `SeenDangerBorn = MaxSeen` (line 476), so they pre-apply `WarnScale` (`0.8f`) and then get caught by `QuickWarn` on the **very next frame**, reducing their warning time to `0.64x` and widening their radius by `1.12x` (also desynchronizing `WaveWall`'s warning lane from the fixed-speed `FBossWave`).
- **Suggested fix:** Remove the manual `WarnScale` / `1.12f` from `HotTail`, `WaveWall`, and `MeteorRing` so the `QuickWarn` loop handles all dangers once, and run the `QuickWarn` loop *after* `WaveWall` and `MeteorRing` (at the end of `Step`):
```diff
--- a/Game/Source/WipeoutBuggy/TripLaps.cpp
+++ b/Game/Source/WipeoutBuggy/TripLaps.cpp
@@ -445,7 +445,7 @@ struct FTripLaps : FTripExtra
 			{
 				NextBurn = Time + 1.6f / RateMult;
 				const FVector CarAt = Trip.Buggy->GetActorLocation();
-				Trip.Foes.Mark(Trip, FTripDanger::EKind::Circle, FVector2f(float(CarAt.X), float(CarAt.Y)), 380.f * (HasTwist("QuickWarn") ? 1.12f : 1.f), 1.05f * WarnScale, 11.f * LapPressure, "HotTail", 0);
+				Trip.Foes.Mark(Trip, FTripDanger::EKind::Circle, FVector2f(float(CarAt.X), float(CarAt.Y)), 380.f, 1.05f, 11.f * LapPressure, "HotTail", 0);
 			}
 		}
@@ -527,7 +527,7 @@ struct FTripLaps : FTripExtra
 				Wave.Pos = FVector(Origin.X, Origin.Y, Trip.FloorAt(Origin));
 				Wave.CarDamage = 11.f * TripSettings::Danger * (.72f + .078f * Trip.Heat()) * Trip.Foes.LateHits(Trip) * LapPressure;
 				Trip.Surfers->SendWave(Wave);
-				Trip.Foes.Lane(Trip, Origin, Across, 9500.f, 1200.f, 1.4f * WarnScale, "RedTide", 0);
+				Trip.Foes.Lane(Trip, Origin, Across, 9500.f, 1200.f, 1.4f, "RedTide", 0);
 			}
 		}
@@ -549,7 +549,7 @@ struct FTripLaps : FTripExtra
 			if (Time >= NextRing)
 			{
 				NextRing = Time + 9.5f / RateMult;
-				const float Flight = 1.35f * WarnScale;
+				const float Flight = 1.35f;
 				const FVector2f Mid = Trip.Foes.Soon(Trip, Flight);
```
*(Also move the `if (HasTwist("QuickWarn")) { ... }` block below `MeteorRing` so `HotTail`, `WaveWall`, and `MeteorRing` are all scaled on the exact frame they spawn rather than a frame late.)*

### 9. Park boss `RiggedRita` is missing from `data/trip_second_half.csv` and `TripSecondHalf.cpp`
- **Where:** `data/trip_bosses.csv:12`; `data/trip_second_half.csv`; `Game/Source/WipeoutBuggy/TripSecondHalf.cpp:208`, `220`, `424`; `Game/Source/WipeoutBuggy/TripSave.cpp:188`
- **How to trigger:** Fight `RiggedRita` (Lunatic Park's boss) past 50% HP, or use F1 `TriggerNow`, or save and resume while fighting her below 50% HP.
- **How bad:** **High.** Every other boss (10 of 11) has a row in `data/trip_second_half.csv` and behavior in `TripSecondHalf.cpp`. `RiggedRita` has neither, so:
  - She never gets a second-half mechanic.
  - Because `TripSave.cpp:188` persists mid-fight boss HP *only* through `FTripSecondHalf::Keep` (which skips `!B.SecondHalf.bActive`), saving and resuming during a `RiggedRita` fight below 50% HP loses the boss completely (or resets the fight).
- **Suggested fix:** Add a `RiggedRita` row to `data/trip_second_half.csv` and a corresponding second-half mechanic in `TripSecondHalf.cpp` (e.g. claw-machine grab/drop pattern matching her theme).

---

## Medium

### 10. Saving and resuming mid-second-half restores raw `H.State` without active timers/spots, causing instant slams or free `"Scrambled eggs!"` opens
- **Where:** `Game/Source/WipeoutBuggy/TripSecondHalf.cpp:435`, `458`, `486`, `385-388`, `591`
- **How to trigger:** Save and exit during a boss's active second-half attack (`H.State > 0`) — for example:
  - `BigBrenda` after smashing 2 of 3 golden eggs (`H.State == 3`), or
  - `BoardGiant` / `ExcessBaggage` / `CuckooKlaus` / `PlanetGouda` / `KiteCaptain` / `SurferKing` during their active phase (`H.State == 1`).
  Then resume the trip.
- **How bad:** **Medium.** `Keep()` saves `state` (`H.State`) but does **not** save `ActiveLeft`, `bAlive[]`, `Spot[]`, `Dir[]`, `Fuse[]`, or `bRampOpen`. On `Resume()`:
  - For `BigBrenda` saved with `H.State == 3`, `bAlive[0..2]` are all `false`, so on frame 1 `Remaining == 0 && H.State > 2` triggers `RewardAnswer(..., "Scrambled eggs!")` (`TripSecondHalf.cpp:385-388`), awarding free bonus stars, boost, and an immediate vulnerable stun window.
  - For `BoardGiant` saved with `H.State == 1`, `ActiveLeft` is `0`, so line 591 immediately fires `Finish()` and chains straight into `"Slam"` on frame 1 if within 27 m.
  - Calling `Trip.Foes.SendBoss(...)` at line 458 also replays `BossLands` (arrival fanfare, screen shake, crowd knockback, and boss banner) on every reload.
- **Suggested fix:** Reset `Found->SecondHalf.State = 0;` on resume so every resumed second-half boss restarts cleanly from its saved `Next` cooldown timer without half-initialized active state:
```diff
--- a/Game/Source/WipeoutBuggy/TripSecondHalf.cpp
+++ b/Game/Source/WipeoutBuggy/TripSecondHalf.cpp
@@ -483,7 +483,7 @@ void FTripSecondHalf::Resume(ARoadTrip& Trip, const FJsonObject& From)
 		Found->Spin = float(Spin);
 		Found->SecondHalf.bActive = true;
 		Found->SecondHalf.bRewound = bRewound;
-		Found->SecondHalf.State = State;
+		Found->SecondHalf.State = 0; // active spots/fuses/timers are not saved, so start cleanly from cooldown
 		Found->SecondHalf.Answered = Answered;
 		Found->SecondHalf.Next = FMath::Max(float(Next), .5f);
```

### 11. Twin-boss tracking breaks across save/resume (`PairFor` unsaved in `TripDares.cpp`; raw runtime `Surfer.Id` saved in `TripLaps.cpp`)
- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:252-255`, `329-351`; `Game/Source/WipeoutBuggy/TripLaps.cpp:453-457`, `580`, `604`
- **How to trigger:**
  - *`TripDares`:* Play with `InPairs` luggage, `TwoForOne` detour, or `Honeymoon` vacation; save while a boss is alive in its second half and resume.
  - *`TripLaps`:* Play Endless Lap 2+ (`TwinBoss`), save while a boss is alive, and resume.
- **How bad:** **Medium.**
  - In `TripDares.cpp`, `PairFor` is not persisted and has no `BossesAlive() < 2` guard: on resume with a second-half boss pair already restored, `PairFor == 0 != Trip.BossId` spawns a **third** boss immediately.
  - In `TripLaps.cpp`, `PairForBoss` saves and restores the raw runtime `Surfer.Id` (`TripLaps.cpp:580, 604`). Surfer IDs restart from 1 on reload, so if a new boss happens to receive the same numeric ID as the saved `PairForBoss`, its twin is silently skipped.
- **Suggested fix:** Guard `TripDares.cpp:254` with `Trip.Foes.BossesAlive() < 2`, and clear `PairForBoss = 0` on resume in `TripLaps.cpp` (relying on `Trip.Foes.BossesAlive() < 2` if both bosses were resumed):
```diff
--- a/Game/Source/WipeoutBuggy/TripDares.cpp
+++ b/Game/Source/WipeoutBuggy/TripDares.cpp
@@ -251,7 +251,7 @@ struct FTripDares : FTripExtra
 		if (const FTripRule* R = Rule("Boss"); R && !bCalled && R->Args.Num() && Time >= R->Num(1) && !Trip.BossId) { bCalled = true; Trip.CallBoss(FName(*R->Args[0])); }
 		if (Rule("Pairs"))
 		{
-			if (Trip.BossId && PairFor != Trip.BossId) { PairFor = Trip.BossId; Trip.Foes.SendBoss(Trip, 70.f); }
+			if (Trip.BossId && PairFor != Trip.BossId) { PairFor = Trip.BossId; if (Trip.Foes.BossesAlive() < 2) Trip.Foes.SendBoss(Trip, 70.f); }
 		}
```
```diff
--- a/Game/Source/WipeoutBuggy/TripLaps.cpp
+++ b/Game/Source/WipeoutBuggy/TripLaps.cpp
@@ -601,7 +601,7 @@ struct FTripLaps : FTripExtra
 		if (From.TryGetNumberField(TEXT("completed"), V)) Completed = int32(V);
 		if (From.TryGetNumberField(TEXT("owed"), V)) PrizesOwed = int32(V);
 		if (From.TryGetNumberField(TEXT("startAt"), V)) StartAt = float(V);
-		if (From.TryGetNumberField(TEXT("pairFor"), V)) PairForBoss = int32(V);
+		PairForBoss = 0; // runtime surfer IDs reset on reload; BossesAlive() < 2 guards against duplicating a resumed pair
```

### 12. `FTripShows::NewLand()` leaks Rigged Rita's claw `UStaticMeshComponent`s (`Drops`) across land transitions
- **Where:** `Game/Source/WipeoutBuggy/TripShows.cpp:39-45`; `Game/Source/WipeoutBuggy/TripShowsNew.cpp:79-121`
- **How to trigger:** Switch lands (`ARoadTrip::Visit`, e.g. via F1 or taking an exit right after a Park claw drop starts) while a claw in `FTripShows::Drops` is still descending or retracting.
- **How bad:** **Medium (component / visual leak).** `FTripShows::NewLand()` destroys `Live` meshes and resets `Bits`, but never touches `Drops`. The claw's `Open` and `Shut` `UStaticMeshComponent`s stay alive and keep stepping/rendering in the new land.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripShows.cpp
+++ b/Game/Source/WipeoutBuggy/TripShows.cpp
@@ -39,7 +39,8 @@ void FTripShows::Start(ARoadTrip& Trip)
 void FTripShows::NewLand()
 {
 	for (FLive& L : Live) Remove(L);
-	Live.Reset(); Bits.Reset();
+	for (FDrop& D : Drops) { if (IsValid(D.Open)) D.Open->DestroyComponent(); if (IsValid(D.Shut)) D.Shut->DestroyComponent(); }
+	Live.Reset(); Bits.Reset(); Drops.Reset();
 	Next = FMath::Min(TripSettings::ShowEvery * .4f, 30.f);
 	Turn = 0;
 }
```

### 13. Land secrets stay stuck on the previous stretch when re-entering the same land kind, and F1 hardcodes `"%d of 8 found"` with 9 secrets
- **Where:** `Game/Source/WipeoutBuggy/TripSecrets.cpp:438`, `965`, `987-1005`
- **How to trigger:**
  1. Take an exit (or use F1 `Visit`) from a land to another stretch of the **same** land kind (for example `Coast` -> `Coast` via `Stay`, or F1 reload of current land).
  2. Open F1 Secrets page after finding secrets (especially all 9 including Lunatic Park).
- **How bad:** **Medium.**
  1. Line 438 checks `if (Zone == NewZone && Active != nullptr) return;` without checking whether `Trip.Land.Get()` changed (compare `TripToys.cpp:73` which stores `const FEndlessLand* Land` to detect new stretches). As a result, the secret keeps the **old land's** `Anchor` and `Points` (wrong coordinates/heights for the newly seeded terrain) and keeps `bSolvedHere = true`.
  2. Line 965 prints `FString::Printf(TEXT("%d of 8 found"), TripSecrets::SolvedCount())` even though `data/trip_secrets.csv` now has **9** rows (displaying `"9 of 8 found"`).
  3. `TripSecrets::Current()` (lines 987–1005) leaves `Out.Kind` unset (empty `FName`), even though `FTripSecretSpot` exposes `Kind`.
- **Suggested fix:** Store `const FEndlessLand* BuiltFor = nullptr;` on `FTripSecrets` and check `BuiltFor == Trip.Land.Get()`, use `AllDefs().Num()` at line 965, and assign `Out.Kind = S.Active->Kind;` in `Current()`:
```diff
--- a/Game/Source/WipeoutBuggy/TripSecrets.cpp
+++ b/Game/Source/WipeoutBuggy/TripSecrets.cpp
@@ -435,9 +435,10 @@ struct FTripSecrets : FTripExtra
 			FTripBook& Book = FTripBook::Get();
 			Book.SetNote(NoteVisits(NewZone), Book.Note(NoteVisits(NewZone)) + 1.f);
 		}
-		if (Zone == NewZone && Active != nullptr) return;
+		if (BuiltFor == Trip.Land.Get() && Zone == NewZone && Active != nullptr) return;
 		ResetActive();
+		BuiltFor = Trip.Land.Get();
 		Zone = NewZone;
@@ -962,7 +963,7 @@ namespace
 		P.Action(TEXT("Drive to this land's secret"), [Trip] { if (ARoadTrip* T = Trip()) TripSecrets::TeleportTo(*T); },
 			[] { const FTripSecretSpot S = TripSecrets::Current(); return S.bActive ? S.Title + TEXT(" (") + S.Status + TEXT(")") : FString(TEXT("None")); }).Live().When(OnTripWorld);
 		P.Action(TEXT("Finish this land's secret now"), [Trip] { if (ARoadTrip* T = Trip()) TripSecrets::CompleteNow(*T); },
-			[] { return FString::Printf(TEXT("%d of 8 found"), TripSecrets::SolvedCount()); }).Live().When(OnTripWorld);
+			[] { return FString::Printf(TEXT("%d of %d found"), TripSecrets::SolvedCount(), AllDefs().Num()); }).Live().When(OnTripWorld);
@@ -991,6 +992,7 @@ FTripSecretSpot TripSecrets::Current()
 	if (!S.Active) return Out;
 	Out.Name = S.Active->Name;
 	Out.Zone = S.Active->Zone;
+	Out.Kind = S.Active->Kind;
 	Out.Title = S.Active->Title;
```

### 14. Amusement Park (`Park`) is missing from `FModeMusic::Lands()`, falling back to Coast music
- **Where:** `Game/Source/WipeoutBuggy/ModeMusic.cpp:31-35`, `46` (called via `TripPowers.cpp:106-108`)
- **How to trigger:** Drive into Lunatic Park (`NightShift` route or exit to `Park`).
- **How bad:** **Medium.** `FModeMusic::Lands()` only lists the original 8 lands (`Coast..Moon`). `Lands().IndexOfByKey("Park")` returns `INDEX_NONE` (`-1`), which `FMath::Max(..., 0)` clamps to `0`, so Lunatic Park plays `Coast`'s road song and Coast's map pieces instead of its own music. *(Guess: if no `music_trip_park_*` audio assets exist yet, this may be an intentional placeholder until the Park tracks are imported — verify against audio assets before changing.)*

### 15. `ARoadTrip::Blast()` and Corn's burn trait deal tiny unscaled flat damage (14–60) against surfers that scale via `ToughNow()`
- **Where:** `Game/Source/WipeoutBuggy/TripPowers.cpp:33-40`, `60`, `66`, `153`, `157`, `162`, `170`; `Game/Source/WipeoutBuggy/TripStops.cpp:56`; `Game/Source/WipeoutBuggy/TripSecrets.cpp:495`
- **How to trigger:** Trigger any land trait (`Coast` boost 14 dmg, `Redwater` drift 18 dmg, `Dam` boost 16 dmg, `Corn` exhaust burn 15 dps, `Ski` landing 50+30*flips dmg, `Park` landing 45+30*flips dmg), a Boost sight (`60 + 20 * WaveNow`), or the `BuoyBell` secret perk (35 dmg) past minute 2 of a trip.
- **How bad:** **Medium (land traits effectively do nothing past minute 1).** Unlike `TripFoes.cpp:407` (`60 * ToughNow()`), `TripFoes.cpp:706` (`40 * ToughNow()`), `TripFolk.cpp:148` (`70 * ToughNow()`), and `TripLaps.cpp:345` (`40 * ToughNow()`), `ARoadTrip::Blast()` passes raw flat numbers straight to `Surfers->Hurt(*S, Damage, ...)`. By minute 5+, surfers have thousands to tens of thousands of HP, making 14–60 flat damage `< 0.1%` of surfer health.
- **Suggested fix:** Scale `Blast()` damage (and Corn's burn at `TripPowers.cpp:170`) by `ToughNow()` (or document if `Blast` is meant to knock/flash rather than deal damage):
```diff
--- a/Game/Source/WipeoutBuggy/TripPowers.cpp
+++ b/Game/Source/WipeoutBuggy/TripPowers.cpp
@@ -34,8 +34,9 @@ void ARoadTrip::Blast(float Metres, float Damage)
 {
 	const FVector P = Buggy->GetActorLocation();
 	const float Radius = Metres * 100.f;
+	const float Scaled = Damage * ToughNow();
 	for (FSurfer* S : Surfers->Gather(FVector2f(P.X, P.Y), Radius))
-		Surfers->Hurt(*S, Damage, { INDEX_NONE, "Ram" });
+		Surfers->Hurt(*S, Scaled, { INDEX_NONE, "Ram" });
 	Effects->Ring(P, Radius, FLinearColor(.22f, .86f, 1.f), .4f);
 }
@@ -167,7 +168,7 @@ void ARoadTrip::ChangeLand(float Dt)
 			const FVector2f Back = Ahead(-5.f);
 			for (FSurfer* S : Surfers->Gather(Back, 740.f))
 			{
-				S->Burn = FMath::Max(S->Burn, 15.f);
+				S->Burn = FMath::Max(S->Burn, 15.f * ToughNow());
 				S->BurnUntil = FMath::Max(S->BurnUntil, Surfers->Clock() + 2.);
 			}
```

### 16. Sight compass arrow goes blank whenever the nearest sight is already completed
- **Where:** `Game/Source/WipeoutBuggy/TripStops.cpp:18-20`; `Game/Source/WipeoutBuggy/TripGround.cpp:919-928`
- **How to trigger:** Complete any sight (`DoneStops.Add(Patch)`). Stay closer to that finished sight than to the next unfinished sight.
- **How bad:** **Medium.** `Ground->NearestSight()` returns the nearest sight in `Sights` regardless of `DoneStops`. `StopStep()` then hits `if (DoneStops.Contains(Patch)) { StopHeld = 0.f; return; }` with `StopName` still empty, hiding the HUD sight pointer until the player blindly drives closer to another sight (even when `bNeedsFix` is true and the player is desperately looking for a repair sight). Compare `VisitSight()` at `TripStops.cpp:135`, which properly skips `DoneStops`.
- **Suggested fix:** Add a `const TSet<FIntPoint>* Skip = nullptr` parameter to `NearestSight` (or filter `DoneStops` inside it) so `StopStep()` always points to the nearest *unfinished* sight:
```diff
--- a/Game/Source/WipeoutBuggy/TripGround.cpp
+++ b/Game/Source/WipeoutBuggy/TripGround.cpp
@@ -916,11 +916,12 @@ namespace
 			return bAny;
 		}
 
-		bool NearestSight(const FVector& At, FIntPoint& Patch, FLandThing& Thing) const override
+		bool NearestSight(const FVector& At, FIntPoint& Patch, FLandThing& Thing, const TSet<FIntPoint>* Skip = nullptr) const override
 		{
 			double Best = TNumericLimits<double>::Max();
 			for (const auto& Pair : Sights)
 			{
+				if (Skip && Skip->Contains(Pair.Key)) continue;
 				const double D = FVector::DistSquared2D(Pair.Value.Thing.At, At);
 				if (D < Best) { Best = D; Patch = Pair.Key; Thing = Pair.Value.Thing; }
 			}
```
*(Update the virtual declaration in `TripGround.h` and pass `&DoneStops` from `TripStops.cpp:18`.)*

### 17. `TripGround` indexes `M.Lift[Part]` with compacted `G.Parts` index instead of original piece index when any mesh fails to load
- **Where:** `Game/Source/WipeoutBuggy/TripGround.cpp:227`, `279`, `290-303` (compare `213-217`, `416`)
- **How to trigger:** Have a multi-piece model in `trip_scenery.csv` or `trip_places.csv` where an earlier piece has a missing/null `UStaticMesh` and a later piece has a non-zero `^Lift` (or a `trip_toys.csv` row targeting a specific `Part` index).
- **How bad:** **Medium (latent visual/toy misalignment).** `Take()` (lines 290–303) skips null meshes (`if (!Shape.Get()) continue;`), compacting `G.Parts`. However, `Plant()` (line 279) and `Pose()` for tile instances (line 227) pass the compacted `G.Parts` index straight into `Stand(T, Part)` (`M.Lift[Part]`) and compare `Part == i`, unlike `Pose()` for sights (lines 213–217) which tracks the original piece index `P` separately.
- **Suggested fix:** Store `TArray<int32> PieceOf;` alongside `G.Parts` in `FGroup`, populate `G.PieceOf.Add(PieceIdx)` in `Take()`, and pass `G.PieceOf[i]` to `Stand(...)` and toy `Part` comparisons.

---

## Low

### 18. `TripSecondHalf` scales `TripSettings::Warning` inconsistently across bosses
- **Where:** `Game/Source/WipeoutBuggy/TripSecondHalf.cpp:87`, `111`, `319`, `367`, `536`, `546`, `553`, `609`, `654`, `777`
- **How to trigger:** Change the F1 `"How long you're warned"` (`TripSettings::Warning`) slider away from `1.0` and fight bosses past 50% HP.
- **How bad:** **Low.** `Foes.Mark`, `Foes.Lane`, and `Foes.Throw` all multiply their warning argument by `TripSettings::Warning`. Three second-half attacks (`ExcessBaggage` line 536, `KiteCaptain` line 654, `SurferKing` line 777) divide `Warn` by `FMath::Max(TripSettings::Warning, .1f)` so only `SecondHalfWarn` applies, while the other 7 calls (`SurfVan` 87, `SharkRider` 111 & 319, `BigBrenda` 367, `CuckooKlaus` 546, `PlanetGouda` 553, `BoardGiant` 609) pass `Warn` directly and get scaled by `SecondHalfWarn * Warning`. Pick one convention (dividing by `Warning` in all 10, or in none) so the F1 sliders behave predictably.

### 19. `TripBosses.cpp:25` reset fallback can pick `SurferKing` (`Land == "Last"`) before `BossGoal`
- **Where:** `Game/Source/WipeoutBuggy/TripBosses.cpp:24-25`; `data/trip_bosses.csv:11` (`SurferKing` has `From = 5`, `Land = Last`)
- **How to trigger:** Raise F1 `BossGoal` above 6 (e.g. 12), or play with `Pairs` / `CallBoss` so `Met` fills up with all 10 regular bosses while `Turn >= 5 && Turn < BossGoal - 1`.
- **How bad:** **Low.** Line 24 correctly filters `(B.Land != "Last" || Turn >= TripSettings::BossGoal)`, but when `Can.IsEmpty()`, line 25 resets `Met` and refills `Can` using only `if (B.From <= Turn)` — omitting the `Land != "Last"` check and allowing `SurferKing` to spawn early.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripBosses.cpp
+++ b/Game/Source/WipeoutBuggy/TripBosses.cpp
@@ -22,7 +22,7 @@ FSurfer& FTripFoes::SendBoss(ARoadTrip& Trip, float Metres, FName Want)
 	{
 		TArray<const FTripBossInfo*> Can;
 		for (const FTripBossInfo& B : Bosses) if (B.From <= Turn && !Met.Contains(B.Name) && (B.Land != "Last" || Turn >= TripSettings::BossGoal)) Can.Add(&B);
-		if (Can.IsEmpty()) { Met.Reset(); for (const FTripBossInfo& B : Bosses) if (B.From <= Turn) Can.Add(&B); }
+		if (Can.IsEmpty()) { Met.Reset(); for (const FTripBossInfo& B : Bosses) if (B.From <= Turn && (B.Land != "Last" || Turn >= TripSettings::BossGoal)) Can.Add(&B); }
 		if (Can.Num()) Who = Can[Trip.Dice.RandRange(0, Can.Num() - 1)];
 	}
```

### 20. An already-spawned road-job offer is not cleared when a boss arrives
- **Where:** `Game/Source/WipeoutBuggy/TripJobs.cpp:160`, `169`
- **How to trigger:** Have a road job offered (`bOffered == true`) shortly before a boss arrives (e.g., via `SkipToBoss`, `Bosses` dare, `NoBreather` twist, or a late boss spawn), then drive through the offer ring while the boss is active.
- **How bad:** **Low.** Line 169 blocks *creating* a new offer while `Trip.BossId != 0`, and line 160 cancels an existing offer when `Trip.Journey.IsOpen()`, but line 160 forgets to check `Trip.BossId`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripJobs.cpp
+++ b/Game/Source/WipeoutBuggy/TripJobs.cpp
@@ -157,7 +157,7 @@ void FTripJobs::Step(ARoadTrip& Trip, float Dt)
 	Since += Dt;
 	if (bOffered)
 	{
-		if (Trip.Journey.IsOpen()) { bOffered = false; Places.Reset(); NextIn = Gap * .5f; return; }
+		if (Trip.Journey.IsOpen() || Trip.BossId) { bOffered = false; Places.Reset(); NextIn = Gap * .5f; return; }
 		if (FVector::Dist2D(Car, Places[0]) < Wide * 100.f) { Start(Trip); return; }
```

### 21. `TripDares`: `Air` and `Hops` rules share the same `GroundFor` timer
- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:211-221`
- **How to trigger:** Combine `Air` and `Hops` in the same trip (currently `HotFeet` dare uses `Air 4` and `BunnyDay` daily uses `Hops 7`; no single current row combines both, so this is latent unless luggage/detours/dares ever combine them).
- **How bad:** **Low (latent).** Both blocks read, increment, and reset the same `GroundFor` float, causing double-speed accumulation and `Hops` resetting `Air`'s grounded timer.
- **Suggested fix:** Use a separate `HopGroundFor` member for the `Hops` block.

---

## Verified Clean (Cross-Checks That Passed)
- `data/trip_places.csv` (388 rows): 0 model-deduplication collisions on `TripScenery.cpp:65`'s `(Zone, Kind, Pieces, Scale, Solid)` key (note: `Sink`, `SolidHigh`, `PostX`, `PostY`, and `Lift` are not in the dedup predicate, so future rows that vary only those fields would collide).
- `data/trip_toys.csv` (31 rows): all 31 toy `Name` values match an `FLandModel::Name` from `trip_scenery.csv` or `trip_places.csv`, and all `Part` indices are in range.
- `data/trip_secrets.csv` (9 rows): all 9 `Zone` / `Sight` / `Place` references exist in `trip_zones.csv`, `trip_scenery.csv` (`Kind == Sight`), and `trip_places.csv`.
- `data/trip_minutes.csv` (50 rows): all `Land` and `Mix` enemy names match `data/trip_zones.csv` and `data/enemies.csv`. (Note: `Park` has no land-specific event in `TripLands.cpp`, relying instead on `LooseWheel` and `Fireworks` in `data/trip_shows.csv`.)
- `data/trip_bosses.csv` (11 rows): all 11 boss names match `data/enemies.csv`.
