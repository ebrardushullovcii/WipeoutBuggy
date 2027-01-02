# Race Mode Review: What It Says vs. What It Does

- **Base commit:** `f417623b9` (`origin/claude/project-thread-4cjhg6`, unified four-mode build)
- **Method:** Code and data-table reading only (no builds, no counts, no edits to game code or data on this branch).
- **Files read:**
  - **Data tables:** `data/race_items.csv`, `data/race_cups.csv`, `data/race_modes.csv`, `data/race_rules.csv`, `data/race_classes.csv`, `data/race_ranks.csv`, `data/race_medals.csv`, `data/race_points.csv`, `data/race_types.csv`, `data/race_tracks.csv`, `data/race_rivals.csv`, `data/race_duels.csv`, `data/race_belts.csv`, `data/race_places.csv`, `data/race_moved.csv`, `data/cars.csv`, `data/car_extras.csv`, `data/secret_cars.csv`, `data/drivers.csv`, `data/garage_points.csv`, `data/garage_upgrades.csv`, `data/modes.csv`, `data/unlocks.csv`, `data/trophies.csv`.
  - **Race Club & menus:** `Game/Source/WipeoutBuggy/RaceClub.cpp`, `MenuRaceClub.cpp`, `MenuRaceClubPhone.cpp`, `RaceClubDirector.cpp`, `RaceClubScreens.cpp`, `RaceClubSigns.cpp`, `RaceClubPage.cpp`, `RaceClubGhost.cpp`, `MenuWayRaces.cpp`, `MenuRaces.cpp`, `MenuPrep.cpp`, `MenuRaceCar.h`, `MenuBook.cpp` (car entries).
  - **Race rules, physics & HUD:** `Game/Source/WipeoutBuggy/RaceDirector.cpp`, `RaceController.cpp`, `RaceScreens.cpp`, `RaceSetup.cpp`, `RaceData.cpp`, `RaceBonuses.h`, `RacePage.cpp`, `RaceFeel.cpp`, `RaceHunt.cpp`, `RaceBrain.cpp`, `RaceRival.cpp`, `RacePlane.cpp`, `RaceLean.cpp`, `RaceBelts.cpp`, `RaceCorn.cpp`, `PipeDreamShows.cpp`, `FadingAir.cpp`, `DrainFlood.cpp`, `TouchControls.cpp`, `BuggyPawn.h`, `BuggySim.cpp`, `CarModels.cpp`, `NewCars.cpp`, `Profile.cpp`, `Trophies.cpp`.
- **Not read / not present on `f417623b9`:**
  - **Racing with Friends** (`RaceNet*`, `FRaceHomeLink`, `FRaceEpicLink`, PR 889) is **not present** in commit `f417623b9`. Only Race Club and the main game's races exist on this commit, so Racing with Friends could not be audited here.
  - Blender track sources under `art/race-*` were not checked out; track-tip station checks rely on C++ actors and `data/race_*.csv`.
- **Intentionally omitted (already covered by earlier reviews on `origin/vm/review-*` and `origin/vm/check-*`):**
  - `FTrophyWatch::RaceEnds` / `RaceEnded` not called in `RaceClubDirector.cpp` (`review-887-race-club.md` #1).
  - Race Club desktop Cups page `Barefoot` overlap and `RaceDirector::DressPlayer` F1 Stage 2 `bShoes` (`review-887-race-club.md` #6, #15).
  - `data/race_places.csv:73,75,78` (`Kerbs`, `First DROP`, `Second DROP`) and `data/race_tracks.csv:6` / `data/unlocks.csv` text issues (`review-all-texts.md`).
  - All PR 889 Racing with Friends findings (`review-889-race-with-friends.md`).

---

## Summary Table (Worst First)

| # | Severity | What It Says (`file:line`) | What Code / Data Actually Does (`file:line`) |
|---|---|---|---|
| 1 | **High** | Race Garage during a Time Trial displays negative **downgrade** previews labeled `"This race: Top X to Y km/h, Acceleration -...%"` for parts at levels 0–8, and `"In rounds: ..."` for level 9→10 (`MenuPrep.cpp:722-726, 1382-1386, 993-999`). | `RaceCarFor()` starts from `FCarModel::Levels(2)` (all Level 10, `CarModels.cpp:137`) and overwrites one part with `O.Level` (1–9), comparing Level 10 against Level 1–9. Meanwhile Time Trials force `Stage = 2` (Level 10 on every part, `RaceDirector.cpp:308-310`), so garage upgrades never affect that Time Trial. |
| 2 | **High** | Ride Picker and Race Garage show full car health (`"Health %.0f"`, `"Car health %.0f"`, `"Health %.0f to %.0f"`) even when `"Handle with Care"` is active (`MenuPrep.cpp:659, 989, 1094`). | `HandleWithCare` sets `Health = 0.5` (`data/race_modes.csv:7`, used in Odd Sock Cup leg 4 and Free Race), halving `X.MostHealth` at `RaceDirector.cpp:222`. |
| 3 | **High** | With F1 `"Brand new car"` (`PickedCar() == 0`), Ride Picker and Garage preview Level 0 stats for a Time Trial (`MenuPrep.cpp:943-944`). | `RaceDirector.cpp:308` prioritizes `Setup.bFullCar` over `Panel->PickedCar()`, putting the player in a fully maxed (Level 10) car on the track. |
| 4 | **High** | Cups page always shows full first-time Gold / Silver / Bronze bolt prizes (e.g. `1,500 / 900 / 450` or `2,400 / 1,440 / 720`) even when the player already owns a trophy in that cup and class (`MenuRaceClub.cpp:287-293`, `MenuRaceClubPhone.cpp:158-163`). | `FRaceClub::TakePrize` pays `Worth(Trophy) - Worth(Had)` for an upgrade, `0` for an equal/worse non-Gold trophy, and only `Again * Times` (10% of Gold, e.g. `150` / `240`) for a repeat Gold (`RaceClub.cpp:267-271`). |
| 5 | **High** | Pause → Restart confirmation in a Cup with 0 retries left says `"No second tries left in this cup."` yet still displays the red `"Race again"` button (`RaceScreens.cpp:706-707`). | Clicking `"Race again"` runs `ARaceController::Again()`, which fails `FRaceClub::DriveAgain()`, plays `ui_denied`, and refuses to restart (`RaceController.cpp:212-216`). |
| 6 | **High** | Race Garage (`!Racing.IsNone()`) still shows `"Trick: ..."` and the car's favorite-ground boost (`"Drifts/Tricks fill 35% more boost on ..."`) (`MenuPrep.cpp:704-705, 1365-1366`). | Car tricks (`FCarTrick`, `RoundGame.h:387`) and favorite-ground boosts (`FNewCars::GroundBonus`, `NewCars.cpp:162, 176, 366`) exist only in Wipeout rounds (`ARoundGame`); neither does anything in any race. |
| 7 | **Medium-High** | `"Bottomless Tank"` rule says `"Boost never runs dry. Neither does theirs."` (`data/race_modes.csv:6`). | `StepRules()` adds `0.12/s` boost (`RaceClubDirector.cpp:35`), while boosting drains `1 / BoostSeconds` (`0.15/s`–`0.42/s`, `BuggySim.cpp:276`). Boost empties in ~4.7 s on a stock Buggy and still runs dry on every maxed car. |
| 8 | **Medium-High** | `data/race_rules.csv:5` (`CarHealth = 100`) says `"The player's life ring. At zero the car wipes out"`. | `RaceDirector.cpp:175` loads `CarHealth`, then `ApplyRaceCar()` (`RaceDirector.cpp:338`) unconditionally overwrites `Me.Type.Toughness = Info.Health` from `cars.csv` + Armor upgrades. Editing `CarHealth` has no effect in real races. |
| 9 | **Medium-High** | `data/race_rules.csv:77` (`GiveUpSeconds = 40`) says `"The race ends this long after the first one finishes"`. | `RaceDirector.cpp:499` gates `GiveUpSeconds` on `(PlayerId < 0 || bBot)`. Human players never trigger it; races run until `MostSeconds` (400 s). |
| 10 | **Medium** | `data/race_items.csv:2` sets `Balloon` `Seconds = 3`; line 5 sets `Gull` `Reach = 400` m and `Seconds = 0`. | `Balloon` ignores `Row.Seconds` (`T.Life = Clamp(Dist / Row.Speed + 0.35f, 0.5f, 1.7f)`, `RaceDirector.cpp:1275`). `Gull` ignores `Row.Reach` (targets any unfinished racer at any distance) and `Row.Seconds` (hardcodes `T.Life = 9.f`, `RaceDirector.cpp:1299-1308`). |
| 11 | **Medium** | `data/race_rules.csv:29` sets `BridgeDamage = 35` health with no player-only qualifier. | `RaceDirector.cpp:1582` applies `R("BridgeDamage")` only to the player; rivals always take hardcoded `200.f` (instant wipeout regardless of `BridgeDamage` or `Toughness`). |
| 12 | **Medium** | Rival hunt edge-warning says `"About to ram you"` for every attack except `Squeeze` (`RaceDirector.cpp:1653`). | `FRaceHunt` runs five moves (`Ram`, `Tail`, `Squeeze`, `Block`, `Brake`, `RaceHunt.cpp:92, 249-250`). When a rival ahead performs `Block` or `Brake`, the warning falsely says `"About to ram you"`. |
| 13 | **Medium** | Cup timeout result always says `"Time ran out. Last place still brings a point."` (`RaceClubScreens.cpp:76`). | Unfinished racers are ranked by track distance `Spot.S` (`RaceDirector.cpp:568, 842`) and awarded `FRaceClub::PointsFor(Place)` (`RaceClub.cpp:216, 357-360`). If rivals are behind you at timeout, you finish higher than last and earn 2+ points. |
| 14 | **Medium** | Time Trial result says `"The bedsheet was quicker. It doesn't even have eyes."` whenever `!IsNewBest()`, and `"The bedsheet got there without you."` on timeout (`RaceClubScreens.cpp:78`). | When any F1 rule was touched (`!bClean`), `bNewBest` is forced `false` (`RaceClubDirector.cpp:81-86`), so the game says the ghost was quicker even if you beat it or have no ghost (`HasGhost() == false`, `RaceClubGhost.cpp:83-92`). Timeout also mentions the ghost when none exists. |
| 15 | **Medium** | Free Race loss says `"Nobody writes this one down. Once more?"` (`RaceClubScreens.cpp:85`), contradicting the Free Race page (`"Just a race, and it pays like one."`, `MenuRaceClub.cpp:498`). | Free Race writes `seen.<Course>` and `count.races` (`RaceClub.cpp:348-350`), records a new `BestTime` when `Setup.IsPlain()` (`RaceClubDirector.cpp:82-87`), saves `FinishRace`, and pays `RaceFinish` + `StyleHits` garage points (`RaceClubDirector.cpp:102-108`). |
| 16 | **Low-Medium** | With 0 garage points, Race Ride Picker says `"Clear a wave to earn points"` and Desktop Race Garage says `"Clear waves to earn points"` (`MenuPrep.cpp:1134, 1414`). | Races have no waves; players earn garage points by finishing races, winning cups/duels/medals, or scoring style hits (`data/garage_points.csv:11-15`). |
| 17 | **Low-Medium** | `"Bad Mood"` says `"All seven woke up on the wrong side of the surfboard"` (`data/race_modes.csv:8`, shown in Free Race at `MenuRaceClub.cpp:473`, `MenuRaceClubPhone.cpp:328`); Daily loss says `"until midnight"` (`RaceClubScreens.cpp:82`). | Free Race lets you pick 1–6 rivals (`MenuRaceClub.cpp:105`) with `BadMood` active. Daily resets at **UTC** midnight (`FDateTime::UtcNow()`, `RaceClub.cpp:320`, `RaceClubSigns.cpp:130`), not local midnight. |
| 18 | **Low** | (a) F1 `"Take an item (Enter)"` toast hardcodes `": press E"` (`RacePage.cpp:78`); (b) Free Race shows `"THIS RACE IN ONE LINE"` with no copy/input UI (`MenuRaceClub.cpp:500-502`, `MenuRaceClubPhone.cpp:351-353`); (c) Cup lock text omits unlocking via Wipeout race wins (`MenuRaceClub.cpp:239, 309`, `MenuRaceClubPhone.cpp:154`); (d) Welcome modal omits opening courses via Cups (`MenuRaceClub.cpp:605`); (e) F1 ram/driver toggles don't apply live mid-race (`RacePage.cpp:84-86`). | (a) Ignores custom `EAct::Item` bindings and gamepad; (b) `FRaceSetup::FromText` is only reachable via `-RaceClub=` CLI (`RaceClub.cpp:295-296`) or phone resume (`PhoneApp.cpp:90`); (c) `FRaceClub::IsCupOpen` opens a cup if all its courses were won in Wipeout (`RaceClub.cpp:143`); (d) `IsCourseOpen` opens courses seen in any club race (`RaceClub.cpp:155, 348`); (e) lines 84–86 omit `R->TuneAgain()`. |

---

## Detailed Findings (Worst First)

### 1. Race Garage shows backwards downgrade previews during a Time Trial and claims upgrades affect `"This race"` (High)

- **Says:** `Game/Source/WipeoutBuggy/MenuPrep.cpp:722-726` (Phone Garage), `MenuPrep.cpp:1382-1386` (Desktop Garage), `MenuPrep.cpp:965-999` (`FMenuRaceCar::UpgradeOffer` & `SMenuScreens::RaceCarFor`).
- **Does:** `Game/Source/WipeoutBuggy/CarModels.cpp:137` (`FCarModel::Levels(2)` returns Level 10 for all four parts) and `Game/Source/WipeoutBuggy/RaceDirector.cpp:308-310` (`const int32 Stage = bSetup && Setup.bFullCar ? 2 : ...;`).
- **How to trigger:** Open Race Club → Time Trials → `"Pick a car"` (sets `ClubRace->Setup.bFullCar = true` via `FRaceClub::TrialRace`, `RaceClub.cpp:287`) → open `"Upgrades"` (`EMenu::Garage`) on any car whose parts are below Level 10.
  - `BeforeUpgrade = RaceCarFor(Pick.Car)` builds a car with **all parts at Level 10** (`MenuPrep.cpp:995`).
  - For each part card, `RaceCarFor(Pick.Car, C.Name, O.Level)` starts from **Level 10** and overwrites that single part with `O.Level` (e.g. `1` for an unupgraded part).
  - `BeforeUpgrade.UpgradeOffer(Next)` then compares Level 10 against Level 1, displaying a **downgrade** labeled `"This race: Top 108.5 to 79.2 km/h, Acceleration -...%"` (negative percentages on every stat!).
  - When a part is at Level 9 (`O.Level == 10`), `Next == BeforeUpgrade`, so `UpgradeOffer()` returns empty and falls back to `"In rounds: ..."` even for Engine/Tires upgrades that affect normal races.
  - Worse, Time Trials force `Stage = 2` (`FCarModel::Levels(2)`) regardless of garage ownership, so buying an upgrade does **nothing** for `"This race"` at all.
- **How bad:** High — directly misleads players with negative upgrade numbers on the main garage screen when entering from Time Trials.
- **Suggested fix:** When `ClubRace && ClubRace->Setup.bFullCar`, do not run the `"This race:"` diff against `FCarModel::Levels(2)` — either show `"Time trial uses every part maxed. In other races: "` using `Me().Levels(Pick.Car)`, or compute `RaceCarFor` with `Me().Levels(Car)` when `Part` is being previewed and clarify that Time Trials lend all parts maxed:

```diff
--- a/Game/Source/WipeoutBuggy/MenuPrep.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPrep.cpp
@@ -722,7 +722,8 @@ void SMenuScreens::PhoneGarage(FPainter& P)
 		if (!Racing.IsNone() && !bFull)
 		{
-			Says = BeforeUpgrade.UpgradeOffer(RaceCarFor(Pick.Car, C.Name, O.Level));
+			if (ClubRace && ClubRace->Setup.bFullCar) Says = TEXT("Maxed in time trials. Otherwise: ") + Small(O.What);
+			else Says = BeforeUpgrade.UpgradeOffer(RaceCarFor(Pick.Car, C.Name, O.Level));
 			if (Says.IsEmpty()) Says = TEXT("In rounds: ") + Small(O.What);
 		}
@@ -1382,7 +1383,8 @@ void SMenuScreens::Garage(FPainter& P)
 		if (!Racing.IsNone() && !bFull)
 		{
-			Says = BeforeUpgrade.UpgradeOffer(RaceCarFor(Pick.Car, C.Name, O.Level));
+			if (ClubRace && ClubRace->Setup.bFullCar) Says = TEXT("Maxed in time trials. Otherwise: ") + Small(O.What);
+			else Says = BeforeUpgrade.UpgradeOffer(RaceCarFor(Pick.Car, C.Name, O.Level));
 			if (Says.IsEmpty()) Says = TEXT("In rounds: ") + Small(O.What);
 		}
```

---

### 2. Race Ride Picker and Race Garage show full car health in `"Handle with Care"` (High)

- **Says:** `Game/Source/WipeoutBuggy/MenuPrep.cpp:659` (Phone Ride Picker: `"Health %.0f"`), `MenuPrep.cpp:1094` (Desktop Ride Picker: `"Car health %.0f"`), `MenuPrep.cpp:989` (Garage Armor upgrade preview: `"Health %.0f to %.0f"`).
- **Does:** `data/race_modes.csv:7` sets `Health = 0.5` for `HandleWithCare` (used in Odd Sock Cup leg 4 `AbandonShip:HandleWithCare` and selectable in Free Race), and `Game/Source/WipeoutBuggy/RaceDirector.cpp:222` applies `X.MostHealth = X.Type.Toughness * (bSetup ? Setup.Rules().Health : 1.f);`.
- **How to trigger:** Start Odd Sock Cup leg 4 or a Free Race with `"Handle with Care"` rules and inspect any car in the Ride Picker or Garage. The UI shows e.g. `91` HP for a stock Buggy (or `120` HP for Monster Truck) and `"Health 91 to 109"` for Armor 1, whereas the car enters the race with `45.5` HP (`60` HP for Monster Truck; `54.5` with Armor 1).
- **How bad:** High — doubles the advertised car durability in a fragile-car rule mode where health is the defining mechanic.
- **Suggested fix:** Multiply `Out.Health` by `ClubRace->Setup.Rules().Health` inside `SMenuScreens::RaceCarFor()` (`MenuPrep.cpp:993-999`):

```diff
--- a/Game/Source/WipeoutBuggy/MenuPrep.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPrep.cpp
@@ -995,5 +995,7 @@ FMenuRaceCar SMenuScreens::RaceCarFor(FName Car, FName Part, int32 Level) const
 	TMap<FName, int32> Levels = ClubRace && ClubRace->Setup.bFullCar ? FCarModel::Levels(2) : Me().Levels(Car);
 	if (!Part.IsNone()) Levels.Add(Part, Level);
 	const UGameInstance* Game = Owner.IsValid() ? Owner->GetGameInstance() : nullptr;
-	return FMenuRaceCar::Preview(Racing, Car, Pick.Driver, Levels, Game ? Game->GetSubsystem<UTunePanel>() : nullptr);
+	FMenuRaceCar Out = FMenuRaceCar::Preview(Racing, Car, Pick.Driver, Levels, Game ? Game->GetSubsystem<UTunePanel>() : nullptr);
+	if (ClubRace) Out.Health *= ClubRace->Setup.Rules().Health;
+	return Out;
 }
```

---

### 3. Time Trial Ride Picker shows Level 0 stats when F1 `"Brand new car"` is selected, while the track gives a maxed car (High)

- **Says:** `Game/Source/WipeoutBuggy/MenuPrep.cpp:943-944` (`FMenuRaceCar::Preview`): `Stage = Panel ? Panel->PickedCar() : 1;`, ignoring the passed `Levels` whenever `Stage != 1`.
- **Does:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:308`: `const int32 Stage = bSetup && Setup.bFullCar ? 2 : Panel ? Panel->PickedCar() : 1;` — `Setup.bFullCar` overrides `Panel->PickedCar()`.
- **How to trigger:** Set F1 car stage to `"Brand new car"` (`PickedCar() == 0`), then enter Race Club → Time Trials → `"Pick a car"`. `RaceCarFor()` passes `FCarModel::Levels(2)` (all Level 10), but `Preview()` discards it and shows Level 0 top speed/boost/health, while launching the Time Trial puts you in a Level 10 car.
- **How bad:** High — direct contradiction between preview stats and live car physics whenever the F1 car-stage test switch is active.
- **Suggested fix:** Pass `bFullCar` (or `Panel` as `nullptr` when `bFullCar` is true, or an explicit `bool bForceLevels`) into `FMenuRaceCar::Preview` so `bFullCar` wins over `Panel->PickedCar()`, matching `RaceDirector.cpp:308`:

```diff
--- a/Game/Source/WipeoutBuggy/MenuPrep.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPrep.cpp
@@ -941,7 +941,7 @@ void SMenuScreens::Difficulty(FPainter& P)
-FMenuRaceCar FMenuRaceCar::Preview(FName Race, FName Car, FName Driver, const TMap<FName, int32>& Levels, const UTunePanel* Panel)
+FMenuRaceCar FMenuRaceCar::Preview(FName Race, FName Car, FName Driver, const TMap<FName, int32>& Levels, const UTunePanel* Panel, bool bFullCar)
 {
-	const int32 Stage = Panel ? Panel->PickedCar() : 1;
+	const int32 Stage = bFullCar ? 2 : Panel ? Panel->PickedCar() : 1;
 	FCarInfo Info = FGameData::Get().Car(Car, Stage == 1 ? FCarStart::Levels(Levels) : FCarModel::Levels(Stage));
@@ -995,5 +995,5 @@ FMenuRaceCar SMenuScreens::RaceCarFor(FName Car, FName Part, int32 Level) const
 	const bool bFull = ClubRace && ClubRace->Setup.bFullCar;
 	TMap<FName, int32> Levels = bFull ? FCarModel::Levels(2) : Me().Levels(Car);
 	if (!Part.IsNone()) Levels.Add(Part, Level);
 	const UGameInstance* Game = Owner.IsValid() ? Owner->GetGameInstance() : nullptr;
-	return FMenuRaceCar::Preview(Racing, Car, Pick.Driver, Levels, Game ? Game->GetSubsystem<UTunePanel>() : nullptr);
+	return FMenuRaceCar::Preview(Racing, Car, Pick.Driver, Levels, Game ? Game->GetSubsystem<UTunePanel>() : nullptr, bFull);
 }
```

---

### 4. Cups page always displays full first-time Gold/Silver/Bronze bolt prizes even after a trophy is already won (High)

- **Says:** `Game/Source/WipeoutBuggy/MenuRaceClub.cpp:287-293` (Desktop Cups) and `MenuRaceClubPhone.cpp:158-163` (Phone Cups) always display `FMath::RoundToInt(C.Prize[i] * Chosen.Prize)` beside the Gold, Silver, and Bronze duck icons (e.g. `1,500 / 900 / 450` for The Whole Tank on Salty, `2,400 / 1,440 / 720` on Storm Warning) with no adjustment or note for already-owned trophies.
- **Does:** `Game/Source/WipeoutBuggy/RaceClub.cpp:267-271` (`FRaceClub::TakePrize`):
  - Upgrading from `Had` to a better trophy pays only `Worth(Out.Trophy) - Worth(Had)`.
  - Winning the same or worse Bronze/Silver trophy pays **`0`**.
  - Repeating a Gold win pays only `FMath::RoundToInt(C->Again * Times)` (10% of the advertised Gold prize, e.g. `150` instead of `1,500` on Salty, `240` instead of `2,400` on Storm Warning).
- **How to trigger:** Win Silver (or Gold) in any Cup and class, return to the Cups tab, and select that same Cup and class. The screen still promises the full first-time payout for all three ducks, then pays the difference, `0`, or `Again` on the podium.
- **How bad:** High — players re-running a 7-race Whole Tank cup expecting `2,400` bolts get `240` (or `0` for a repeat Silver/Bronze), which feels like a missing payout bug.
- **Suggested fix:** Compute each trophy slot's actual payout using the same formula as `FRaceClub::TakePrize` (`Had = FRaceClub::Trophy(Me, C.Name, Class)`), showing `Worth(Trophy) - Worth(Had)` for unowned higher trophies, `C.Again * Chosen.Prize` for an already-owned Gold, and `0` (or a checkmark) for already-matched Bronze/Silver:

```diff
--- a/Game/Source/WipeoutBuggy/MenuRaceClub.cpp
+++ b/Game/Source/WipeoutBuggy/MenuRaceClub.cpp
@@ -286,10 +286,14 @@ void FRaceClubPage::PaintCups(FPainter& P)
 	// What it's worth. A better trophy than before pays the difference.
 	const FRaceClassRow& Chosen = FRaceClassRow::Of(Class);
+	const int32 Had = FRaceClub::Trophy(Me, C.Name, Class);
+	const auto Worth = [&](int32 T) { return T > 0 ? FMath::RoundToInt(C.Prize[4 - T] * Chosen.Prize) : 0; };
 	for (int32 i = 1; i <= 3; ++i)
 	{
+		const int32 T = 4 - i;
+		const int32 Pay = T > Had ? Worth(T) - Worth(Had) : T == 3 ? FMath::RoundToInt(C.Again * Chosen.Prize) : 0;
 		const FVector2f L(In.X + (i - 1) * Room / 3.f, PrizeY);
-		Trophy(P, 4 - i, L, 78);
-		P.Text(Number(FMath::RoundToInt(C.Prize[i] * Chosen.Prize)), L + FVector2f(90, 14), EFont::Black, 42);
-		Menu.Bolt(P, L + FVector2f(98 + Measure(Number(FMath::RoundToInt(C.Prize[i] * Chosen.Prize)), Font(EFont::Black, 42)).X, 22), 36);
+		Trophy(P, T, L, 78);
+		P.Text(Number(Pay), L + FVector2f(90, 14), EFont::Black, 42);
+		Menu.Bolt(P, L + FVector2f(98 + Measure(Number(Pay), Font(EFont::Black, 42)).X, 22), 36);
 	}
```
*(Apply the same calculation in `MenuRaceClubPhone.cpp:156-163`.)*

---

### 5. Pause Restart confirmation in a Cup with 0 retries left still shows a red `"Race again"` button that does nothing (High)

- **Says:** `Game/Source/WipeoutBuggy/RaceScreens.cpp:706-707`: when `Again < 0` (`Cup.Again == 0`, `RaceController.cpp:201`) and the player chooses `"Race again"` from Pause, the modal says `"No second tries left in this cup."` right above a red `"Race again"` button (`[C] { C->Again(); }`).
- **Does:** `Game/Source/WipeoutBuggy/RaceController.cpp:212-216`: `FRaceClub::DriveAgain(*Mine, Race->HasSettled())` returns `false`, plays `"ui_denied"`, and leaves the player on the pause screen.
- **How to trigger:** Start any Cup, use both retries (`MostAgain = 2`), start the next leg, wait past GO, press Pause → `"Race again"`. The dialog says `"No second tries left in this cup."` and still highlights `"Race again"`.
- **How bad:** High — dead primary action button directly contradicting the warning text above it.
- **Suggested fix:** Omit the `"Race again"` button when `!bLeave && Again < 0 && Race->GetPhase() != ERacePhase::Count` (or disable/hide `"Race again"` on the main pause list at line 709 when `Again < 0 && Race->GetPhase() != ERacePhase::Count`):

```diff
--- a/Game/Source/WipeoutBuggy/RaceScreens.cpp
+++ b/Game/Source/WipeoutBuggy/RaceScreens.cpp
@@ -705,4 +705,5 @@ void SRaceScreens::Pause(const FPainter& P) const
 		const int32 Again = C ? C->AgainLeft() : 99;
 		P.Text(Again == 99 || Race->GetPhase() == ERacePhase::Count ? FString(TEXT("This race won't count.")) : bLeave ? FString(TEXT("The cup waits for you at the club.")) : Again < 0 ? FString(TEXT("No second tries left in this cup.")) : FString::Printf(TEXT("That's one of your %d second tries in this cup."), Again), At + FVector2f(380, 108), EFont::Bold, 31, Cream, EAlign::Center);
-		Buttons = { { "Resume", TEXT("Cancel"), EPlate::Mustard, [Self] { Self->PausePage(EAsk::Nothing); } }, bLeave ? FButton{ "Leave", TEXT("Back to the club"), EPlate::Red, [C] { C->Leave(); } } : FButton{ "Leave", TEXT("Race again"), EPlate::Red, [C] { C->Again(); } } };
+		Buttons = { { "Resume", TEXT("Cancel"), EPlate::Mustard, [Self] { Self->PausePage(EAsk::Nothing); } } };
+		if (bLeave) Buttons.Add({ "Leave", TEXT("Back to the club"), EPlate::Red, [C] { C->Leave(); } });
+		else if (Again > 0 || Race->GetPhase() == ERacePhase::Count) Buttons.Add({ "Leave", TEXT("Race again"), EPlate::Red, [C] { C->Again(); } });
 	}
```

---

### 6. Race Garage displays `"Trick: ..."` and favorite-ground boost lines even though neither exists in Race mode (High)

- **Says:** `Game/Source/WipeoutBuggy/MenuPrep.cpp:704-705` (Phone Garage) and `MenuPrep.cpp:1365-1366` (Desktop Garage) unconditionally display `"Trick: " + Details.Trick` (e.g. `"Trick: Crowd surf"`, `"Trick: Belly flop"`) and `Details.Ground` (`data/car_extras.csv`, e.g. `"Drifts fill 35% more boost on sand"`, `"Tricks fill 35% more boost on asphalt"`), even when entered from a race (`!Racing.IsNone()`). By contrast, Desktop & Phone Ride Pickers explicitly hide both behind `if (!Racing.IsNone())` (`MenuPrep.cpp:642-661, 1085-1119`).
- **Does:**
  - `FCarTrick` exists solely as a member of `ARoundGame` (`Game/Source/WipeoutBuggy/RoundGame.h:387`). `ARaceDirector` and `ARaceController` have no trick system; pressing the trick action does nothing in a race.
  - `FNewCars::GroundBonus()` is called only from `FNewCars::Advance(ARoundGame&, float)` (`NewCars.cpp:176`) and `FNewCars::Landed(ARoundGame&, ...)` (`NewCars.cpp:366`). Neither runs in `ARaceDirector`, so favorite-ground drift/trick boost bonuses never apply in Race mode.
- **How to trigger:** Enter Race Club → pick any race → Ride Picker → `"Upgrades"` (Garage). The car header promises a Trick and a Favorite Ground boost that never function in races.
- **How bad:** High — players picking or upgrading cars for a sandy or snowy race (e.g. Salt Rush / Black Run) are told their car gets a +35% favorite-ground boost and a special trick that are completely inactive in Race mode.
- **Suggested fix:** Gate lines 704–705 and 1365–1366 on `if (Racing.IsNone())` (matching the Ride Picker), or label them `"In rounds: ..."`:

```diff
--- a/Game/Source/WipeoutBuggy/MenuPrep.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPrep.cpp
@@ -702,4 +702,4 @@ void SMenuScreens::PhoneGarage(FPainter& P)
 		const FCarWords Details = WordsOfCar(K.Name);
 		Fitted(P, K.Title, { 14 + Left * .5f, Top }, Left - 20, EFont::Sign, 54, Mustard, EAlign::Center, 6);
-		if (!Details.Trick.IsEmpty()) Fitted(P, TEXT("Trick: ") + Details.Trick, { 14 + Left * .5f, Top + 78 }, Left - 20, EFont::ExtraBold, 32, Cream, EAlign::Center, 4);
-		if (!Details.Ground.IsEmpty()) Fitted(P, Details.Ground, { 14 + Left * .5f, Top + 120 }, Left - 20, EFont::ExtraBold, 29, Mustard, EAlign::Center, 4);
+		if (Racing.IsNone() && !Details.Trick.IsEmpty()) Fitted(P, TEXT("Trick: ") + Details.Trick, { 14 + Left * .5f, Top + 78 }, Left - 20, EFont::ExtraBold, 32, Cream, EAlign::Center, 4);
+		if (Racing.IsNone() && !Details.Ground.IsEmpty()) Fitted(P, Details.Ground, { 14 + Left * .5f, Top + 120 }, Left - 20, EFont::ExtraBold, 29, Mustard, EAlign::Center, 4);
 	}
@@ -1363,4 +1363,4 @@ void SMenuScreens::Garage(FPainter& P)
 		P.Text(K.Title, { W * .5f, 104 }, EFont::Sign, Px, Mustard, EAlign::Center, 6, 5);
 		const FCarWords Details = WordsOfCar(K.Name);
-		if (!Details.Trick.IsEmpty()) P.Text(TEXT("Trick: ") + Details.Trick, { W * .5f, 192 }, EFont::ExtraBold, 30, Cream, EAlign::Center, 4);
-		if (!Details.Ground.IsEmpty()) Fitted(P, Details.Ground, { W * .5f, 234 }, Room, EFont::ExtraBold, 26, Mustard, EAlign::Center, 4); // outlined like the line above, because the sky behind it is light
+		if (Racing.IsNone() && !Details.Trick.IsEmpty()) P.Text(TEXT("Trick: ") + Details.Trick, { W * .5f, 192 }, EFont::ExtraBold, 30, Cream, EAlign::Center, 4);
+		if (Racing.IsNone() && !Details.Ground.IsEmpty()) Fitted(P, Details.Ground, { W * .5f, 234 }, Room, EFont::ExtraBold, 26, Mustard, EAlign::Center, 4); // outlined like the line above, because the sky behind it is light
 	}
```

---

### 7. `"Bottomless Tank"` claims `"Boost never runs dry. Neither does theirs."`, yet boost still runs dry on every car (Medium-High)

- **Says:** `data/race_modes.csv:6`: `BottomlessTank,Bottomless Tank,All,1,1,1,0.12,0,0,7,Boost never runs dry. Neither does theirs.` (shown on the Odd Sock Cup leg 3 card, Free Race picker, Daily Race card, and the race start callout).
- **Does:** `Game/Source/WipeoutBuggy/RaceClubDirector.cpp:35` adds `Rules.Tank * Step` = `0.12/s` to the boost meter, while `Game/Source/WipeoutBuggy/BuggySim.cpp:276` subtracts `Dt / (T.BoostSeconds + ExtraBoostSeconds)` while boosting:
  - Stock Buggy (`BoostSeconds = 3.0`): net drain `0.333 - 0.12 = 0.213/s` → empties a full tank in **4.7 s** (and starting 35% tank in 1.6 s).
  - Stock Dragster (`BoostSeconds = 2.4`): net drain `0.417 - 0.12 = 0.297/s` → empties in **3.4 s**.
  - Maxed Motorcycle (`BoostSeconds = 6.6`): net drain `0.152 - 0.12 = 0.032/s` → still drains to 0!
  - Rivals (`data/race_types.csv:2-4`, `BoostSeconds = 2.4–3.2`): drain `0.31–0.42/s` vs `0.12/s` refill → their boost runs dry too.
- **How to trigger:** Play Odd Sock Cup leg 3 (`ShortCut:BottomlessTank`) or Free Race → `"Bottomless Tank"` and hold Boost. The bar visibly empties and boost shuts off.
- **How bad:** Medium-High — the rule title and description promise infinite boost, while the table implements a steady +12%/s trickle refill.
- **Suggested fix:** Either reword `data/race_modes.csv:6` (e.g. `"The boost tank fills itself. So does theirs."`) or, if truly infinite boost is intended, set `Tank` high enough (`>= 0.5`) or top up boost in `StepRules()` (needs designer call — do not change balance without approval).

---

### 8. `data/race_rules.csv:5` (`CarHealth = 100`) is dead/overwritten in every real race (Medium-High)

- **Says:** `data/race_rules.csv:5`: `CarHealth,100,health,The player's life ring. At zero the car wipes out`.
- **Does:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:175` initializes `X.Type.Toughness = Data.Rule("CarHealth");`, and then `Restart()` → `DressPlayer()` → `ApplyRaceCar()` (`RaceDirector.cpp:338`) unconditionally overwrites `Me.Type.Toughness = Info.Health;` using the car's `data/cars.csv` `Health` (`59`–`120`, up to `225` with Armor upgrades).
- **How to trigger:** Edit `CarHealth` in `data/race_rules.csv` and start any race (with any car). The player's life ring still uses `Info.Health`, never `CarHealth` (only test runs with `TestCar.IsNone() && TestDriver.IsNone()` skip `ApplyRaceCar`).
- **How bad:** Medium-High — misleading balance knob in `data/race_rules.csv`; anyone tuning `CarHealth` sees zero effect in real races.
- **Suggested fix:** Update `data/race_rules.csv:5` description to note it is only a fallback when no car table entry is applied (or remove the unused rule and have `RaceDirector.cpp:175` read `FCarInfo` directly).

---

### 9. `data/race_rules.csv:77` (`GiveUpSeconds = 40`) is disabled for human players (Medium-High)

- **Says:** `data/race_rules.csv:77`: `GiveUpSeconds,40,seconds,The race ends this long after the first one finishes`.
- **Does:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:499`:
  `if (bAll || (FirstFinish >= 0.f && Clock - FirstFinish > R("GiveUpSeconds") && (PlayerId < 0 || bBot)) || Clock > MostSeconds) EndRace();`
  The `PlayerId < 0 || bBot` guard disables `GiveUpSeconds` whenever a human player is racing. After rivals finish, a human player can keep driving until `MostSeconds` (400 s).
- **How to trigger:** Start any race as a human player, stop on the road, and let rivals finish. Wait > 40 s after 1st place crosses the finish line — the race does not end until 400 s (`MostSeconds`).
- **How bad:** Medium-High — table description contradicts live behavior; a designer tuning `GiveUpSeconds` expecting to limit post-finish waiting for players will see no change.
- **Suggested fix:** Clarify `data/race_rules.csv:77` `"What"` text to `"Bot and demo races end this long after the first one finishes"` (if human players are intentionally allowed to finish at their own pace up to `MostSeconds`).

---

### 10. `data/race_items.csv` `Balloon` `Seconds` and `Gull` `Reach` / `Seconds` contradict hardcoded values in `RaceDirector.cpp` (Medium)

- **Says:**
  - `data/race_items.csv:2`: `Balloon` has `Seconds = 3`.
  - `data/race_items.csv:5`: `Gull` has `Reach = 400` m and `Seconds = 0`.
- **Does:**
  - `Game/Source/WipeoutBuggy/RaceDirector.cpp:1275`: `Balloon` never reads `Row.Seconds`; it computes `T.Life = FMath::Clamp(Dist / Row.Speed + 0.35f, 0.5f, 1.7f);` (capped at 1.7 s, not 3 s).
  - `Game/Source/WipeoutBuggy/RaceDirector.cpp:1299-1308`: `Gull` never checks `Row.Reach` (400 m) — it loops over all unfinished racers at any distance — and ignores `Row.Seconds` (`0`), hardcoding `T.Life = 9.f;`.
- **How to trigger:** Launch a `Gull` when more than 400 m behind the pack (it still targets and flies across the entire map for up to 9 s), or edit `Balloon` `Seconds` / `Gull` `Reach` / `Gull` `Seconds` in `data/race_items.csv` (no effect).
- **How bad:** Medium — silent mismatch between the data table and item simulation; tuning those CSV cells does nothing.
- **Suggested fix:** Either read `Row.Seconds` (max flight cap for `Balloon`, lifetime for `Gull`) and check `FMath::Abs(D) <= Row.Reach` (if `Row.Reach > 0`) in `RaceDirector.cpp:1275, 1300-1308`, or update `data/race_items.csv:2,5` to match the real values (`1.7` / `0` / `9`).

---

### 11. `data/race_rules.csv:29` (`BridgeDamage = 35`) only applies to the player; rivals always take `200` (Medium)

- **Says:** `data/race_rules.csv:29`: `BridgeDamage,35,health,` (no player-only qualifier).
- **Does:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:1582`:
  `Hit(X, B.By, X.bPlayer ? R("BridgeDamage") : 200.f, ...)`
  Every rival (`Toughness` 28–95 in `data/race_types.csv:2-4`) always takes hardcoded `200.f` damage (guaranteed wipeout), ignoring `BridgeDamage`.
- **How to trigger:** Drop a bridge on a Shark Boat rival (`Toughness = 95`); it wipes out in one hit even though `BridgeDamage` is `35`.
- **How bad:** Medium — undocumented asymmetry in `race_rules.csv`; lowering `BridgeDamage` never lets tough rivals survive a bridge drop.
- **Suggested fix:** Document `"Damage to the player from a falling bridge (rivals always wipe out)"` in `data/race_rules.csv:29` (or add a `RivalBridgeDamage` rule if tuning is wanted).

---

### 12. Rival hunt edge-warning labels `Block` and `Brake` attacks as `"About to ram you"` (Medium)

- **Says:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:1653`:
  `H.Move == EHuntMove::Squeeze ? TEXT("Pushing you off") : TEXT("About to ram you")`
- **Does:** `Game/Source/WipeoutBuggy/RaceHunt.cpp:92, 249-250` runs five distinct rival attacks (`Ram`, `Tail`, `Squeeze`, `Block`, `Brake`, matching F1 `RacePage.cpp:139`: `"Get in my way"`, `"Brake in front of me"`). When a rival ahead weaves into your lane (`Block`) or brake-checks you (`Brake`), the HUD edge-warning falsely says `"About to ram you"`.
- **How to trigger:** Trigger `"Get in my way"` or `"Brake in front of me"` from F1 → Race rivals → `"Attack me now"`, or let a rival ahead perform `Block`/`Brake` during a race. The HUD warning says `"About to ram you"`.
- **How bad:** Medium — gives the player the wrong defensive cue (expecting a side/rear ram instead of a brake-check or lane block ahead).
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/RaceDirector.cpp
+++ b/Game/Source/WipeoutBuggy/RaceDirector.cpp
@@ -1650,4 +1650,5 @@ void ARaceDirector::MakeWarnings()
 		const FRaceAttack& H = X.Brain.Hunt;
 		if (X.bPlayer || !H.IsOn() || X.Down > 0.f) continue;
 		const float Angle = AngleTo(X.Pos);
-		Warnings.Add({ Angle, ERaceItem::None, X.Id, true, H.Move == EHuntMove::Squeeze ? TEXT("Pushing you off") : TEXT("About to ram you"), X.Pos, X.Id });
+		const TCHAR* Tag = H.Move == EHuntMove::Squeeze ? TEXT("Pushing you off") : H.Move == EHuntMove::Block ? TEXT("Cutting you off") : H.Move == EHuntMove::Brake ? TEXT("Braking ahead") : TEXT("About to ram you");
+		Warnings.Add({ Angle, ERaceItem::None, X.Id, true, Tag, X.Pos, X.Id });
 	}
```

---

### 13. Cup timeout message always says `"Last place still brings a point."` even when you earn 2+ points (Medium)

- **Says:** `Game/Source/WipeoutBuggy/RaceClubScreens.cpp:76`:
  `return !bHome ? TEXT("Time ran out. Last place still brings a point.") : ...`
- **Does:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:568, 842` ranks unfinished racers by track distance `Spot.S`, and `RaceClub.cpp:216, 357-360` awards `FRaceClub::PointsFor(Place)` (`+2`, `+3`, etc. whenever one or more rivals are behind you at timeout).
- **How to trigger:** In any Cup race (or with F1 `"A race is over after"` set to 20 s), drive ahead of at least one rival when time runs out. The result breakdown row shows `+2`..`+10` cup points while the headline text directly above it says `"Time ran out. Last place still brings a point."`.
- **How bad:** Medium — direct contradiction on the same result card between the narrative line and the points line below it.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/RaceClubScreens.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClubScreens.cpp
@@ -75,2 +75,2 @@ FString SRaceScreens::ClubWords() const
 	case ERaceFor::Cup:
-		return !bHome ? TEXT("Time ran out. Last place still brings a point.") : bWon ? TEXT("Ten points for you. The others say it was the wind.") : FString::Printf(TEXT("%d points for the cup. Every one of them counts."), FRaceClub::PointsFor(Me->Place));
+		return !bHome ? (Me->Place >= Race->GetRacers().Num() ? FString(TEXT("Time ran out. Last place still brings a point.")) : FString::Printf(TEXT("Time ran out. %d points for the cup."), FRaceClub::PointsFor(Me->Place))) : bWon ? TEXT("Ten points for you. The others say it was the wind.") : FString::Printf(TEXT("%d points for the cup. Every one of them counts."), FRaceClub::PointsFor(Me->Place));
```

---

### 14. Time Trial result says `"The bedsheet was quicker"` on F1-modified new records or when no ghost exists (Medium)

- **Says:** `Game/Source/WipeoutBuggy/RaceClubScreens.cpp:78`:
  `return !bHome ? TEXT("Time ran out. The bedsheet got there without you.") : Race->IsNewBest() ? TEXT("From now on this drive is the one under the bedsheet.") : TEXT("The bedsheet was quicker. It doesn't even have eyes.");`
- **Does:**
  - `Game/Source/WipeoutBuggy/RaceClubDirector.cpp:81-86` forces `bNewBest = false` whenever `!bClean` (`bOtherNumbers || !FRaceFeel::Counts()`). If a player changes any F1 setting and finishes a Time Trial — even on their very first drive (no ghost!) or 20 seconds faster than their best — the result screen says `"The bedsheet was quicker. It doesn't even have eyes."` and line 86 shows `"Your time. Best: 2:55.0"` next to a faster time like `2:35.0` with no explanation that F1 rules disqualified the record.
  - On a first-ever Time Trial where no ghost exists (`ARaceClubGhost::HasGhost() == false`, `RaceClubGhost.cpp:83-92`), running out of time still says `"Time ran out. The bedsheet got there without you."`.
- **How to trigger:** Change any F1 race rule (or turn off `"Longer courses"`), run a Time Trial on a fresh course (or beat your record), and finish; or time out on a course with no saved ghost.
- **How bad:** Medium — confusing false feedback when testing with F1 settings or timing out on a first attempt.
- **Suggested fix:** Check `bClean` (expose `IsClean()` on `ARaceDirector`) and `ARaceClubGhost::HasGhost()` in `SRaceScreens::ClubWords()` (`RaceClubScreens.cpp:78`), e.g. `"Changed F1 rules, so this drive isn't kept under the bedsheet."` when `!bClean` and `"Time ran out."` when `!HasGhost()`.

---

### 15. Free Race loss says `"Nobody writes this one down. Once more?"`, contradicting both the Free Race tab and what is saved/paid (Medium)

- **Says:** `Game/Source/WipeoutBuggy/RaceClubScreens.cpp:85`: `"Nobody writes this one down. Once more?"` on a non-1st-place Free Race finish. By contrast, the Free Race tab itself says `"No cup, no trophy. Just a race, and it pays like one."` (`MenuRaceClub.cpp:498`, `MenuRaceClubPhone.cpp:350`).
- **Does:** Finishing a Free Race in 2nd–8th **does** write to the save and pay points:
  - `FRaceClub::Settle` (`RaceClub.cpp:348-350`) saves `seen.<Course>` (opening the course permanently) and increments `count.races` (shown on Your Card).
  - `ARaceDirector::EndSetup` (`RaceClubDirector.cpp:82-87, 102-108`) writes a new `BestTime` / `PendingTimes` record whenever `Setup.IsPlain()`, calls `Mine->FinishRace(...)`, and pays `RaceFinish` (10) + up to 40 `StyleHits` garage points.
- **How to trigger:** Finish 2nd–8th in any Free Race from Race Club. The headline says `"Nobody writes this one down. Once more?"` right above the `"Your time"` / `"Finishing at all: +10"` / `"Style hits"` lines and a saved `count.races` increment.
- **How bad:** Medium — directly contradicts the points breakdown on the same screen and the Free Race page description.
- **Suggested fix:** Reword `RaceClubScreens.cpp:85` to e.g. `"No cup, no harm done. Once more?"`.

---

### 16. Race Ride Picker and Desktop Race Garage say `"Clear a wave to earn points"` / `"Clear waves to earn points"` (Low-Medium)

- **Says:**
  - `Game/Source/WipeoutBuggy/MenuPrep.cpp:1134` (Desktop Ride Picker, when viewing an unowned car with 0 garage points): `"Clear a wave to earn points"`.
  - `Game/Source/WipeoutBuggy/MenuPrep.cpp:1414` (Desktop Garage, when `IsNew()`): `"Clear waves to earn points"`.
- **Does:** When entered from Race Club or a race (`!Racing.IsNone()`), the player is in Race mode, where there are no waves; garage points come from finishing races, style hits, medals, duels, and cups (`data/garage_points.csv:11-15`).
- **How to trigger:** With a fresh profile (0 garage points), open Race Club → pick any race → Ride Picker → hover an unowned car, or open Upgrades (Garage).
- **How bad:** Low-Medium — copy-paste Wipeout text leaking into Race menus.
- **Suggested fix:** Check `Racing.IsNone()` at both lines and say `"Finish a race to earn points"` / `"Finish races to earn points"` when `!Racing.IsNone()`.

---

### 17. `"Bad Mood"` hardcodes `"All seven"` in Free Race; Daily Race says `"until midnight"` while resetting at UTC midnight (Low-Medium)

- **Says:**
  - `data/race_modes.csv:8`: `BadMood` line says `"All seven woke up on the wrong side of the surfboard. Guess whose fault it is."` (displayed in Free Race at `MenuRaceClub.cpp:473`, `MenuRaceClubPhone.cpp:328` and on the race start callout at `RaceClubDirector.cpp:28`).
  - `Game/Source/WipeoutBuggy/RaceClubScreens.cpp:82`: Daily Race loss says `"You can try again until midnight, as often as you like."`.
- **Does:**
  - In Free Race, row 3 lets the player select `1` to `7` rivals (`MenuRaceClub.cpp:105`) while `BadMood` is chosen, so `"All seven..."` is shown right above `"HOW MANY: 1"` (or `2`–`6`).
  - `FRaceClub::Today()` (`RaceClub.cpp:320`) and `ClubSigns::UntilTomorrow()` (`RaceClubSigns.cpp:130`) use `FDateTime::UtcNow()`, so the Daily Race resets at **UTC midnight** (which can be afternoon or evening in non-UTC time zones, disagreeing with local `"midnight"`).
- **How to trigger:** Open Race Club → Free Race → select `Bad Mood` and set `HOW MANY` to `1`; or play Race of the Day in a non-UTC time zone and compare `"Next one in X h Y min"` on the Daily tab against `"until midnight"` on the result screen.
- **How bad:** Low-Medium — visible mismatch on the same screen (`Bad Mood` + `1` rival) and time-zone confusion for Daily players outside UTC.
- **Suggested fix:** Reword `data/race_modes.csv:8` to `"They woke up on the wrong side of the surfboard. Guess whose fault it is."`, and reword `RaceClubScreens.cpp:82` to `"You can try again until tomorrow's race, as often as you like."`.

---

### 18. Minor UI & F1 text omissions and hardcodes (Low)

1. **F1 `"Take an item (Enter)"` toast hardcodes `": press E"`**
   - **Says:** `Game/Source/WipeoutBuggy/RacePage.cpp:78`: `Me->Say(FString(Items[Item]) + TEXT(": press E"));`.
   - **Does:** Item use is bound to `EAct::Item` (which can be rebound on keyboard or played on gamepad/touch), not hardcoded `E`. Use `FGameSettings::Get().Hint(EAct::Item)`.
2. **Free Race displays `"THIS RACE IN ONE LINE"` with no copy button and no in-game input to play a friend's line**
   - **Says:** `Game/Source/WipeoutBuggy/MenuRaceClub.cpp:500-502` & `MenuRaceClubPhone.cpp:351-353` show `"THIS RACE IN ONE LINE"` and `Own.ToText()` (comment: `// The same race for a friend: everything about it in one line.`).
   - **Does:** On `f417623b9`, `FRaceSetup::FromText` is only called from the `-RaceClub=` command-line argument (`RaceClub.cpp:295-296`) and mobile app-resume (`PhoneApp.cpp:90`). There is no way to copy or enter that line inside the menus.
3. **Locked Cup text omits the alternate Wipeout unlock path**
   - **Says:** `MenuRaceClub.cpp:239, 309` & `MenuRaceClubPhone.cpp:154`: `"First a duck from the <PrevCup>"` / `"Win a duck in the <PrevCup> first."`.
   - **Does:** `RaceClub.cpp:143` (`FRaceClub::IsCupOpen`) also unlocks a cup automatically if the player has won all of its courses in Wipeout (`P.HasWonRace(L.Course)`), without needing any duck from `C.Needs`.
4. **Race Club Welcome modal omits opening courses via Cups**
   - **Says:** `MenuRaceClub.cpp:605`: `"The first one is open. Every new map you reach brings its own course."` (or `"More courses open with every new map."`), whereas Time Trials (`MenuRaceClub.cpp:344`) accurately says `"Race here once, in a cup or on the way to a map."`.
   - **Does:** `RaceClub.cpp:155, 348` marks `seen.<Course>` on any Cup/Daily/Duel finish, opening courses for Time Trials and Free Race without reaching the map in Wipeout.
5. **F1 Race ram/driver toggles do not re-apply live mid-race**
   - **Says:** `RacePage.cpp:84-86` (`"Garage upgrades count for ramming and taking a ram"`, `"How much cars differ in ramming"`, `"Drivers use their race bonuses"`).
   - **Does:** Unlike the car handling rules on lines 196–226, lines 84–86 mutate `FRaceBonuses::bGarageRam`, `RamDifference`, and `bDrivers` without calling `R->TuneAgain()`, so `ARaceDirector::ApplyRaceCar()` does not re-run until the race is restarted or another tuning slider triggers `SeenTuning = -1`.

---

## Verified Clean (Not Reported as Contradictions)

- `MenuRaces.cpp:46` touch flying start (`"Press boost just before GO"`) matches `TouchControls.cpp:430` (Boost maps to `Throttle = 1.f` during countdown).
- `RaceBonuses.h:19, 56` Bella Forte (`"Boost fills 12% faster"`) matches `BuggyPawn.h:162` (`Sim.BoostGain = 1.f + ExtraRefill`).
- `RaceScreens.cpp:694` Duel pause (`Racers[0].Row.Title + " is checking their hair"`) matches `RaceDirector.cpp:147-183` (rivals are added first, player last, so `Racers[0]` is always the rival).
- `RaceScreens.cpp:707` `"Back to the club"` on Leave matches `RaceController.cpp:246` (`SMenuScreens::FirstPage = EMenu::Races`, which opens the Race Club screen).
- `MenuRaceClub.cpp:544-558` Club Card `"In a race"` vs `"Time trial"` times and `FRaceClub::MostStamps()` (`5*4 + 7*3 + 7*1 = 48`) match `RaceClub.cpp:107-115` and `data/race_ranks.csv` (`40` stamps for Tank Champion).
- `PipeDreamShows.cpp:142-143` (`bBoothSolid = true` gives solid `BlockAll` collision on the toll booth while the paper tears cleanly at `PaperHigh = 4.2 m`) matches `MenuRaces.cpp:40` (`"Steer around the toll booth. It stops your car."`).
