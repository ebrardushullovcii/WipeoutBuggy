# Review of PR 887 (`origin/claude/project-thread-4cjhg6...origin/claude/project-thread-r9ai8x`)

**Status (in progress — Batches 1, 2 & 3 of 4):**
- **Read (Batch 1):** `Arsenal.h`, `Barefoot.h/.cpp`, `ButtonBindings.inl`, `Crossing.h/.cpp`, `GameData.cpp`, `GameSettings.h`, `GiftShow.h/.cpp`, `MenuContinue.cpp`, `MenuPassport.cpp`, `MenuPassportTest.cpp`, `MenuPhone.cpp`, `MenuPrep.cpp`, `MenuRaceClub.h/.cpp`, `MenuRaceClubPhone.cpp`, `MenuResults.cpp`, `MenuScreens.h/.cpp`, `MenuToday.cpp`, `MenuWay.h/.cpp`, `MenuWayModes.cpp`, `MenuWayRaces.cpp`, `Passport.h/.cpp`, `PassportGifts.h/.cpp`, `RaceClub.h/.cpp`, `RaceClubDirector.cpp`, `RaceClubSigns.cpp`, `RaceDirector.cpp`, `RoundGame.h`, `RoundOfWeek.h/.cpp`, `Today.h`, `TouchControls.cpp`, `TunePanel.h/.cpp` (and checked `FxField.h`).
- **Read (Batch 2):** `CloudSaves.h/.cpp`, `Profile.h/.cpp`, `SaveSteps.h/.cpp`, `SafeFile.h/.cpp`, `Stores.h/.cpp`, `StoreApple.cpp`, `StoreSteam.cpp`, `WipeoutBuggy.Build.cs`, `Game/Config/DefaultGame.ini`, `TideBoard.h/.cpp`, `TideClub.cpp`, `TideCrew.h/.cpp`, `TideIslesPage.cpp`, `TidePages.cpp`, `TideShelf.cpp`, `TideTalentShow.cpp`, `TripBook.h/.cpp`, `TripDaily.cpp`, `TripDares.cpp`, `TripRoutePage.cpp`, `TripScreens.cpp`, `TripWalk.cpp` (and checked `RoundSave.cpp`, `RoadTrip.cpp`, `TripSave.cpp`).
- **Read (Batch 3):** `Trophies.h/.cpp`, `ModeTrophies.h/.cpp`, `TrophyDesk.h/.cpp`, `TrophyPage.cpp`, `MenuTrophies.cpp`, `MenuTrophyTest.cpp`, `MenuTest.h/.cpp`, `harness/Main.cpp`, `harness/Makefile`, `harness/MenuShots.cpp`, `harness/ModeTests.cpp`, `harness/Stage.cpp`, `harness/SteamTry.cpp`, `harness/TrophyTests.cpp`, `harness/engine/Later.h`, `harness/engine/steam/steam_api.h`, `harness/harness.py`, `harness/tideweb/shim/{Barefoot,Crossing,GiftShow,MenuScreens,ModeTrophies,Passport}.h`.
- **Not yet read:** Batch 4 (`data/*`, `stores/*`, `sim/*`, `.github/workflows/build-check.yml`, `docs/*`).

Findings are ordered worst first.

---

## High

### 1. Race Club races never call `FTrophyWatch::RaceEnds` / `RaceEnded` — missing achievements, leaderboards, and F1-spoil guard
- **Where:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:852, 865-868` and `Game/Source/WipeoutBuggy/RaceClubDirector.cpp:70-109` (see `Trophies.cpp:586-599`).
- **How to trigger:** Finish any Race Club race (Cup, Time Trial, Duel, Race of the Day, or Free Race). `ARaceDirector::EndRace()` takes the early branch `if (bSetup) { EndSetup(); return; }` on line 852 and returns before lines 865–868.
- **Impact (High):**
  - `FTrophyWatch::RaceEnded(...)` is never called for any Race Club race, so `StyleInRace` (`RaceStyle` achievement), `LastPlaces` (`LastPlace` achievement), `CartRaces` (`CartRace` achievement), and all `Race_<Track>` store leaderboard submissions (`Trophies.cpp:591-595`) are completely unreachable from the Race Club (and since maps now open without a gate race, most players only race in the Race Club).
  - `FTrophyWatch::RaceEnds(*this, bOtherNumbers)` is never called before `FRaceClub::Settle` / `Mine->FinishRace` in `EndSetup()`, so `FTrophies::Spoil(...)` is never set when F1 rules were altered during a Race Club race, and `FTrophies::Look()` / `Keep()` / `Spoil(false)` are skipped on race end.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceClubDirector.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClubDirector.cpp
@@ -10,6 +10,7 @@
 #include "RaceRival.h"
 #include "RaceSound.h"
 #include "RaceTrack.h"
 #include "SignKit.h"
+#include "Trophies.h"
 
 void ARaceDirector::Give(const FRaceSetup& To)
@@ -94,13 +95,18 @@ void ARaceDirector::EndSetup()
 	for (const int32 Id : Final) Names.Add(Racers[Id].bPlayer ? FName("You") : Racers[Id].Row.Name);
 	const bool bCounts = !bTrial || bClean;
 	bSettled = bCounts;
+	FTrophyWatch::RaceEnds(*this, bOtherNumbers);
 	const FRaceClubPay Club = bCounts ? FRaceClub::Settle(*Mine, FRaceClub::Now, Names, bHome, Me.Time, Record) : FRaceClubPay();
 	for (const FRaceClubPay::FLine& L : Club.Lines) ResultLines.Add({ L.Text, L.Points, L.Plain });
 	Total += Club.Points;
-	if (!bHome && !Me.bGone) { Mine->Keep(); GaragePoints = Total; return; }
+	if (!bHome && !Me.bGone) { FTrophies::Get().Spoil(false); Mine->Keep(); GaragePoints = Total; return; }
 
 	const bool bBeat = bWon && Setup.Rivals > 0;
 	const FPay Paid = Mine->FinishRace(Course2, bBeat, StyleHits, bNewBest && !bTrial ? Record : NAME_None, BestTime, Setup.IsPlain());
+	FTrophyWatch::RaceEnded(Course2, Me.Car ? Me.Car->Model().Name : NAME_None, bBeat, bHome && Setup.Rivals > 0 && Place == Racers.Num(), Setup.Rivals > 0 ? StyleHits : 0, Me.Time, bNewBest && !bTrial);
 	const auto Pay = [](const TCHAR* Name) { return FMath::RoundToInt(FGameData::Get().Table("garage_points").Get(Name).Num("Points")); };
```
*(Note: verify whether `Trial` new bests should submit to `Race_<Track>` or a separate board; the diff above keeps `bNewBest && !bTrial` so Time Trials without rivals do not overwrite normal race records or trigger `LastPlace`/`StyleInRace`.)*

---

### 2. Cloud save merge silently discards a waiting mid-round save because `UProfile::PlayedElsewhere` is never populated
- **Where:** `Game/Source/WipeoutBuggy/Profile.h:147, 284`, `Game/Source/WipeoutBuggy/Profile.cpp:275-276`, and `Game/Source/WipeoutBuggy/CloudSaves.cpp:156-162` (callers in `RoundSave.cpp:262, 279, 290, 292`).
- **How to trigger:** Leave a Wipeout round mid-game on Computer A (creates a checkpoint with `finishPayout == Me.Payouts()`). Play and finish at least one round on Computer B with Cloud Saves on. Return to Computer A so `FCloudSaves::Join` merges Computer B's letter.
- **Impact (High — lost saved round):** `UProfile::Payouts()` returns `Played + EndlessPaid - PlayedElsewhere`, and `FCloudSaves::PlayedElsewhere(*Raw)` was written specifically so rounds played on other devices don't invalidate Computer A's waiting round. However, `UProfile::ReadAll()` never assigns `PlayedElsewhere = FCloudSaves::PlayedElsewhere(*Raw);`, so `PlayedElsewhere` stays `0` forever. After merging Computer B's round, `Played` increases, `Me.Payouts()` no longer equals `finishPayout`, and `RoundSave.cpp:279, 290, 292` treats Computer A's waiting round as already paid out and discards it.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/Profile.cpp
+++ b/Game/Source/WipeoutBuggy/Profile.cpp
@@ -274,6 +274,7 @@ void UProfile::ReadAll()
 	for (const FName N : New) if (CanUse(KDriver, N)) Welcome.Add(N);
 	const TSharedPtr<FJsonObject> All = Look(Raw, TEXT("totals"));
 	Played = Whole(All, TEXT("rounds")); EndlessPaid = Whole(All, TEXT("endlessPaid")); Wins = Whole(All, TEXT("wins")); Kills = Whole(All, TEXT("surfers")); Flips = Whole(All, TEXT("flips")); Earned = Whole(All, TEXT("pointsEarned")); Seconds = Whole(All, TEXT("seconds"));
+	PlayedElsewhere = FCloudSaves::PlayedElsewhere(*Raw);
 	{
 		const TSharedPtr<FJsonObject> Start = Look(Raw, TEXT("firstHour"));
```

---

### 3. `FModeTrophies::MergeBook` drops Road Trip dailies, detours, lap records, secrets, and ladder summaries on Cloud Save merge
- **Where:** `Game/Source/WipeoutBuggy/ModeTrophies.cpp:312-313` (compare `TripDaily.cpp:174, 178`, `TripDetours.cpp:131`, `TripLaps.cpp:194-216`, `TripSecrets.cpp:188, 431, 453`, `TripLadders.cpp:81, 324`, `TripDares.cpp:440`).
- **How to trigger:** Play Road Trip on two computers (`!bEmpty` on both) and earn a Daily/Weekly medal, complete a Detour step, set a Lap record, solve a Secret, or earn ladder perk/summary notes on one computer, then merge via Cloud Saves.
- **Impact (High — silent progress loss across devices):** Line 313 only merges `Notes` keys matching `N.StartsWith(TEXT("Ladder.")) || bEmpty`. The comment assumes everything else in `Notes` is per-device luggage (`Packed`), but Road Trip actually stores Daily/Weekly medals & bests (`Day_*`, `Week_*`, `Best.*`), Detour steps (`Detour.*`), Lap records (`LapBest.*`, `LapDone.*`), Secret discoveries/solved flags/looks, and `LadderSteps` / `LadderFullCars` / `LadderFullDrivers` / `LadderRules` in `Notes`. None of these merge between two active devices.
- **Suggested fix:** Exclude only per-device luggage keys (and `Mix.Hand`) instead of whitelisting only `"Ladder."`:
```diff
--- a/Game/Source/WipeoutBuggy/ModeTrophies.cpp
+++ b/Game/Source/WipeoutBuggy/ModeTrophies.cpp
@@ -310,7 +310,12 @@ bool FModeTrophies::MergeBook(FJsonObject& Mine, const FJsonObject& Theirs, cons
 	for (const TCHAR* Part : { TEXT("Bests"), TEXT("CarBest") })
 		if (const FObj From = At(Theirs, Part)) { const TSharedRef<FJsonObject> Into = Open(Mine, Part); for (const FString& N : Keys(*From)) Did(Most(*Into, *From, N)); }
 	// How far every car and driver has come. What is packed stays as it is on each computer.
-	if (const FObj From = At(Theirs, TEXT("Notes"))) { const TSharedRef<FJsonObject> Into = Open(Mine, TEXT("Notes")); for (const FString& N : Keys(*From)) if (N.StartsWith(TEXT("Ladder.")) || bEmpty) Did(Most(*Into, *From, N)); }
+	if (const FObj From = At(Theirs, TEXT("Notes")))
+	{
+		const TSharedRef<FJsonObject> Into = Open(Mine, TEXT("Notes"));
+		for (const FString& N : Keys(*From))
+			if (bEmpty || (!N.StartsWith(TEXT("Bag.")) && N != TEXT("Packed") && N != TEXT("Mix.Hand"))) Did(Most(*Into, *From, N));
+	}
```
*(Verify the exact prefix returned by `FBag::Key()` in `TripDares.cpp` — e.g., `Bag.` — and exclude `SecretLook.*` toggles if per-device cosmetic toggles shouldn't overwrite local preferences.)*

---

### 4. `UTrophyDesk` leaks `STrophySign` viewport widgets and stacks duplicate signs on top of each other
- **Where:** `Game/Source/WipeoutBuggy/TrophyDesk.cpp:65-73, 77-87, 97`.
- **How to trigger:** Trigger two or more achievement/passport/crossing notification signs in the same map (e.g., earn 2+ achievements in a round, or trigger `"Show its sign"` twice in F1).
- **Impact (High — viewport widget leak + N× stacked rendering):** On line 97, when a sign finishes (`Sign.Age > SignStays`), `UTrophyDesk::Tick` runs `Sign = FSign(); Board.Reset(); HungIn.Reset();` **without** removing `Board` from `UGameViewportClient`. Because `View->AddViewportWidgetContent` holds its own strong `TSharedRef`, the old `STrophySign` stays alive in the viewport. On the next notification, `Hang()` sees `Board == nullptr` and `HungIn == nullptr`, so it skips `RemoveViewportWidgetContent` and adds *another* `STrophySign` to the viewport. Every subsequent sign in that map paints N copies stacked on top of each other (multiplying draw cost and over-darkening drop shadows) until level travel. `Deinitialize()` also never removes `Board`.
- **Suggested fix:** Remove `Board` from the viewport when retiring it (or keep `Board` attached once per world since `STrophySign::OnPaint` already no-ops when `Sign.Age < 0.f`), and remove it in `Deinitialize()`:
```diff
--- a/Game/Source/WipeoutBuggy/TrophyDesk.cpp
+++ b/Game/Source/WipeoutBuggy/TrophyDesk.cpp
@@ -65,6 +65,10 @@ void UTrophyDesk::Deinitialize()
 {
 	if (Ticker.IsValid()) FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
 	Ticker.Reset();
+	if (Board)
+		if (UWorld* World = HungIn.Get())
+			if (UGameViewportClient* View = World->GetGameViewport()) View->RemoveViewportWidgetContent(Board.ToSharedRef());
+	Board.Reset(); HungIn.Reset();
 	IGameStore& Store = FStores::Get();
 	HandOver(Store);
 	FTrophies::Get().Keep(false);
@@ -94,7 +98,7 @@ bool UTrophyDesk::Tick(float Dt)
 	AGiftShow::Watch(GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr);
 	FTrophies& All = FTrophies::Get();
 	Dt = FMath::Min(Dt, .1f);
-	if (Sign.Age >= 0.f && (Sign.Age += Dt) > SignStays) { Sign = FSign(); Board.Reset(); HungIn.Reset(); }
+	if (Sign.Age >= 0.f && (Sign.Age += Dt) > SignStays) Sign = FSign();
 	if (Sign.Age < 0.f && (All.News.Num() || All.Found || More.Num()))
```

---

### 5. Tower Defense `FTideBoard::Resume()` restores `bBare` AFTER `Begin()` already applied upgrades/souvenirs to `Game.Tune`
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:173-180, 219, 272, 436-437`.
- **How to trigger:**
  1. Start a Barefoot Tower Defense island (`Barefoot::bOn = true`), leave mid-game so it saves (`Also("bare") = "1"`), restart the game (`Barefoot::bOn` resets to `false`), and click **Continue**.
  2. Or start a normal Tower Defense island (`Barefoot::bOn = false`), leave mid-game, toggle `Barefoot` ON on the island screen, and click **Continue**.
- **Impact (High — wrong gameplay rules + unearned Barefoot footprint):** `Resume()` calls `Begin(...)` on line 219, which sets `bBare = Barefoot::bOn && Day < 0;` and initializes `Game.Tune.Gifts = Taken(); Game.Tune.Shop = Improved();` (and max tank lives `Game.Full` inside `Game.Begin(...)`) from the *current menu toggle*, not the saved game. `ResumeMore()` only restores `bBare = Also(TEXT("bare")).Len() > 0;` on line 272 and never updates `Game.Tune` or `Game.Full`.
  - In case 1, the resumed Barefoot game plays with all workshop upgrades and souvenirs enabled, yet `Save()` (line 86) sees `bBare == true` (`!Taken() && !Improved()`) and awards a Barefoot footprint anyway.
  - In case 2, the resumed normal game loses all of the player's workshop upgrades and souvenirs.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -173,7 +173,6 @@ void FTideBoard::KeepMore()
 void FTideBoard::ResumeMore()
 {
 	bPlayful = bPretend = Also(TEXT("free")).Len() > 0;
-	bBare = Also(TEXT("bare")).Len() > 0;
 	TArray<FString> Sand;
 	Also(TEXT("bag")).ParseIntoArray(Sand,TEXT(","));
 	if (Sand.Num() == 2) { Game.Helped = FMath::Clamp(FCString::Atoi(*Sand[0]),0,Tide::MostHelp); Game.Bags = FMath::Clamp(FCString::Atoi(*Sand[1]),0,Tide::Sandbags); }
@@ -216,7 +215,10 @@ bool FTideBoard::Resume()
 	Bits.Last().ParseIntoArray(Extra,TEXT(","));
 	const bool bExtra = Extra.Num() == 9;
 	Day = bExtra ? FCString::Atoi(*Extra[0]) : -1;
-	Begin(Which,FMath::Clamp(N(1),0,Tide::Levels-1),FMath::Clamp(N(8),0,Tide::Twisted-1),unsigned(N(9)),bExtra ? FCString::Atoi(*Extra[1]) : 0);
+	{
+		const TGuardValue<bool> WasBare(Barefoot::bOn, Also(TEXT("bare")).Len() > 0);
+		Begin(Which,FMath::Clamp(N(1),0,Tide::Levels-1),FMath::Clamp(N(8),0,Tide::Twisted-1),unsigned(N(9)),bExtra ? FCString::Atoi(*Extra[1]) : 0);
+	}
 	bHelped = bExtra && FCString::Atoi(*Extra[3]) != 0;
```

---

### 6. Race Club desktop Cups page: "Barefoot" button overlaps "To the start" (`Go`) by 178 px at 1920x1080
- **Where:** `Game/Source/WipeoutBuggy/MenuRaceClub.cpp:257`, `MenuRaceClub.cpp:279`, and `MenuRaceClub.cpp:186`.
- **How to trigger:** On desktop (`1920x1080`), start any Race Club cup, return to the Race Club Cups tab while the cup is still in progress (`bWaits && !Run.IsOver()`).
- **Impact (High — broken layout / unclickable overlap on default 16:9 desktop):**
  - `Left = 366`, `ListWide = 560` -> `At.X = 950`, `In.X = 984`.
  - `"Drop"` (`Give up`, line 279) occupies `X = [984, 1254]`.
  - `"Barefoot"` (line 257) is placed at `In.X + 290 = 1274` with width `300`, occupying **`X = [1274, 1574]`**.
  - `"Go"` (`To the start`, line 186) is placed at `W - 30 - 34 - 460 = 1396` with width `460`, occupying **`X = [1396, 1856]`**.
  - The two buttons directly overlap across `X = [1396, 1574]` (**178 px** at 1920x1080; even worse on narrower screens).
- **Suggested fix:** Place `Barefoot::Button` in the top-right of the cup header (just as `MenuRaceClubPhone.cpp:117-119` already does), reserving room beside `C.Title`:
```diff
--- a/Game/Source/WipeoutBuggy/MenuRaceClub.cpp
+++ b/Game/Source/WipeoutBuggy/MenuRaceClub.cpp
@@ -253,8 +253,9 @@ void FRaceClubPage::PaintCups(FPainter& P)
 	const FVector2f At(Left + ListWide + 24, TopY), Size(W - 30 - At.X, H - 30 - TopY), In = At + FVector2f(34, 24);
 	const float Room = Size.X - 68;
 	P.Plate(EPlate::Rivets, At, Size);
-	Fit(P, C.Title, In, Room, EFont::Sign, 56, Mustard);
-	Barefoot::Button(Menu, P, { In.X + (bWaits && !Run.IsOver() ? 290.f : 0.f), H - 30 - 30 - 84 }, { 300, 72 }, "Races", C.Name, true);
+	const float Shoes = 300.f;
+	Fit(P, C.Title, In, Room - Shoes - 20.f, EFont::Sign, 56, Mustard);
+	Barefoot::Button(Menu, P, { In.X + Room - Shoes, In.Y - 2.f }, { Shoes, 72 }, "Races", C.Name, false);
```

---

### 7. `AGiftShow::Tick` freezes 3D celebration models and particles in the world when no roof gift is equipped
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:90-104`.
- **How to trigger:** Equip any Passport victory show (e.g., `DiscoBall`, `Bandleader`, `Flamingo`, `Crab`, `UFO`, `Confetti`, `Fireworks`, `Fountains`), leave the Roof slot empty (`Nothing`), win a Wipeout round or race, and either:
  1. Click "Play again" while the celebration is still running (`Age >= 0.f`), or
  2. Wait until `Age > ShowSeconds` (9 s) while confetti/fireworks/splashes are still in flight.
  *(Also happens in Tower Defense via `TideCrew.cpp:718`, where `Car == nullptr` so leaving/restarting never cancels `Age` and particles freeze after `ShowSeconds`.)*
- **Impact (Medium-High):**
  - On "Play again", line 92 sets `Age = -1.f`. Because `Up == nullptr` and `Worn.IsNone()`, line 96 (`if (!Up && Age < 0.f && Worn.IsNone()) return;`) returns **before** `Plays.Begin()/Plays.End()` and before `Fx` is cleared/advanced. All spawned celebration meshes (`DiscoBall` + 6 dancers, 10 crabs, 7 bandleaders, etc.) and active `AFxField` beams/particles remain frozen on the map for the entire next round.
  - On natural expiry (`Age > ShowSeconds`), `DrawShow` sets `Age = -1.f`, `Plays.End()` hides the meshes, and on the next tick line 96 stops calling `Fx->Advance(Dt); Fx->Draw();`, leaving in-flight particles frozen in mid-air forever (since `AFxField` does not tick by itself).
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/GiftShow.cpp
+++ b/Game/Source/WipeoutBuggy/GiftShow.cpp
@@ -89,14 +89,17 @@ void AGiftShow::Tick(float)
 
 	const bool bNow = Car && HasWon();
 	if (bNow && !bWon) Celebrate();
-	if (Car && !bNow && bWon) Age = -1.f; // the next game begins
+	const bool bEnded = Car && !bNow && bWon && Age >= 0.f;
+	if (bEnded) { Age = -1.f; if (Fx) Fx->Clear(); } // the next game begins
 	bWon = bNow;
 
 	const FPassportGift* Up = Car ? PassportGifts::Worn(EGift::Roof) : nullptr;
-	if (!Up && Age < 0.f && Worn.IsNone()) return;
+	const bool bFx = Fx && (Age >= 0.f || !Show.IsNone());
+	if (!Up && Age < 0.f && Worn.IsNone() && !bEnded && !bFx) return;
 	if (!bSet) { bSet = true; Plays.Setup(this); }
 	Plays.Begin();
 	Worn = Up ? Up->Name : NAME_None;
 	if (Up) DrawRoof(*Car);
 	if (Age >= 0.f) DrawShow(Dt);
+	else if (!Show.IsNone()) { Show = NAME_None; if (Fx) Fx->Clear(); }
 	Plays.End();
 	if (Fx) { Fx->Advance(Dt); Fx->Draw(); }
 }
```

---

## Medium

### 8. Tower Defense Barefoot check `Level >= 2` excludes Medium (off-by-one)
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:86` (compare `TideIslesPage.cpp:195` and `Barefoot.h:10`).
- **How to trigger:** Win any Tower Defense island on **Medium** (`Level == 1`) with Barefoot on (or with zero souvenirs and zero workshop upgrades).
- **Impact (Medium):** Tower Defense difficulty levels are 0-based (`0` = Easy, `1` = Medium, `2` = Hard, `3` = Storm; see `TideIslesPage.cpp:195`). `Level >= 2` skips Medium as well as Easy, denying the Barefoot footprint even though `Barefoot.h:10` says *"On Easy and on Beach Day there are none"* and the other three modes all award footprints on Medium.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -83,7 +83,7 @@ void FTideBoard::Save()
 	FillBag(bWon && !Game.Play && Day < 0 && Best[Island][Level] == 0);
 	Newest = -1;
 	if (bWon && Day >= 0) WinDay();
-	if (bWon && Day < 0 && !Game.Play && Level >= 2 && !Taken() && !Improved()) Barefoot::Win("TowerDefense",FName(*FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)).Replace(TEXT(" "),TEXT(""))));
+	if (bWon && Day < 0 && !Game.Play && Level >= 1 && !Taken() && !Improved()) Barefoot::Win("TowerDefense",FName(*FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)).Replace(TEXT(" "),TEXT(""))));
 	if (Game.Play)
```

---

### 9. F1 rule changes during Tower Defense or Road Trip never spoil `FTrophies`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:482, 495-496`, `TideBoard.cpp`, `RoadTrip.cpp` (compare `Barefoot.h:12`, `Passport.h:23`).
- **How to trigger:** Change any rule-affecting F1 setting (e.g. enemy health, tower damage, speed) during a Tower Defense or Road Trip game, then play/win.
- **Impact (Medium):** `FTrophies::Spoil(...)` is only called from `FTrophyWatch::Watch` (for non-quiet `ARoundGame`) and `FTrophyWatch::RaceEnds`. In Tower Defense, `Round.bQuiet` is `true`, so `Trophies.cpp:482` actively calls `All.Spoil(false)` every frame; in Road Trip, `FTrophyWatch` does not run at all. As a result, F1-altered Tower Defense and Road Trip games still count for Passport play time, `Passport::DayDone`, Barefoot footprints, and all mode achievements.
- **Suggested fix:** Check `OtherRules` / `UTunePanel::RulesTouched` when Tower Defense (`FTideBoard`) or Road Trip (`ARoadTrip`) starts/ticks/finishes, and call `FTrophies::Get().Spoil(...)` around their progress and payouts instead of unconditionally clearing `Spoil(false)` when `Round.bQuiet` is true.

---

### 10. Cloud save `MergeClub` syncs the per-device `"shoes"` mark and can spoil an active Barefoot cup on another device
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:137` and `Game/Source/WipeoutBuggy/RaceClub.cpp:209, 275, 363`.
- **How to trigger:** Drive any cup leg with garage upgrades on Device A (`raceClub.marks["shoes"] = 1`). Start a Barefoot cup on Device B (`BeginCup` sets `marks["shoes"] = 0`). Before finishing the cup on Device B, let Cloud Saves merge Device A's letter.
- **Impact (Medium):** `MergeClub` takes `Most(*Into, From, N)` for every key in `raceClub.marks` except `count.*`, `daily.place`, and `daily.time`. That includes `"shoes"`, overwriting Device B's `0` with `1` from Device A's unrelated cup. When Device B wins its Barefoot cup, `TakePrize` (`RaceClub.cpp:275`) sees `Mark(P, "shoes") == 1` and silently withholds the Barefoot footprint.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/CloudSaves.cpp
+++ b/Game/Source/WipeoutBuggy/CloudSaves.cpp
@@ -134,7 +134,7 @@ namespace
 		const double Day = NumIn(*Into, TEXT("daily.day")), DayThere = Num(From, TEXT("daily.day"));
 		if (DayThere > Day) { Into->SetNumberField(TEXT("daily.day"), DayThere); for (const TCHAR* N : Of) Into->SetNumberField(N, Num(From, N)); bAny = true; }
 		else if (DayThere == Day) for (const TCHAR* N : Of) Lower(*Into, From, N);
-		for (const FString& N : Keys(From)) if (!N.StartsWith(TEXT("count.")) && N != Of[0] && N != Of[1]) bAny |= Most(*Into, From, N);
+		for (const FString& N : Keys(From)) if (!N.StartsWith(TEXT("count.")) && N != Of[0] && N != Of[1] && N != TEXT("shoes")) bAny |= Most(*Into, From, N);
 		return bAny;
 	}
```

---

### 11. `FModeTrophies::MergeTide` merges `DayWins` with `max` instead of per-device shares, losing daily wins and shells
- **Where:** `Game/Source/WipeoutBuggy/ModeTrophies.cpp:54, 85, 224`.
- **How to trigger:** Win Tower Defense's Game of the Day on Monday on Computer A (`DayWins = 1`) and on Tuesday on Computer B (`DayWins = 1`) before syncing.
- **Impact (Medium):** Line 224 takes `Most(Mine, Theirs, "DayWins")`, so `DayWins` stays `1` instead of `2`. Both computers lose one day toward `TideDays` (`DayWeek`) and lose `Tide::ShellsDay` workshop shells (`Shells()` on line 54).
- **Suggested fix:** Either record won day indices (or keep per-device `DayWins` shares in `TideCloud`, or sum when `DayLast != DayThere` with per-device shares like `CloudSaves`/`MergeBook`).

---

### 12. `FSteamStore` permanently deadlocks `bBusy` if any Steam leaderboard call returns `k_uAPICallInvalid`
- **Where:** `Game/Source/WipeoutBuggy/StoreSteam.cpp:70-93, 109-124`.
- **How to trigger:** In a Steam build (`WB_STEAM=1`), call `Post` or `Ask` when Steam is offline/disconnected or a leaderboard API call returns `k_uAPICallInvalid` (`0`).
- **Impact (Medium):** `Post` and `Ask` set `bBusy = true` before calling `Find`/`UploadLeaderboardScore`/`DownloadLeaderboardEntries`. If any of those returns `k_uAPICallInvalid`, `CCallResult::Set(0, ...)` never fires `OnFound`/`OnPosted`/`OnRows`, so `bBusy` stays `true` for the rest of the session (blocking all subsequent leaderboard submissions and queries) and the caller's `Done` callback is never invoked (leaving `UTrophyDesk::bOnItsWay` stuck `true` too).
- **Suggested fix:** Check the returned `SteamAPICall_t` against `k_uAPICallInvalid` in `Find`, `Post`, and `Ask`; if invalid, reset `bBusy = false` and invoke `Done(false)` / `Done(false, {})` immediately.

---

### 13. `UProfile::CostOf` counts free `Crossing`-unlocked cars as paid garage points, duplicating points across devices in Cloud Saves
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:315-327`, `Game/Source/WipeoutBuggy/Crossing.cpp:33-47`, and `Game/Source/WipeoutBuggy/CloudSaves.cpp:112, 274`.
- **How to trigger:** Reach the top Survival ladder step for a buyable car on two devices (or sync Survival first so both devices run `Crossing::Settle` before merging profiles), giving both devices that car in `unlocked.cars` without spending garage points.
- **Impact (Medium):** `UProfile::CostOf` adds `PriceOf(Car)` for every non-secret car in `unlocked.cars`. Both devices therefore add `PriceOf(Car)` to their own `shares[Device].points` gross total. When the two letters merge, `ShareOf(Gross) - UProfile::CostOf(Mine)` subtracts `PriceOf(Car)` only once, granting `PriceOf(Car)` extra garage points out of thin air per shared free car.
- **Suggested fix:** Track cars actually bought with garage points separately (or store a `pointsSpent` counter in `Profile` instead of inferring spend from `unlocked.cars`).

---

### 14. `MenuPassport.cpp`: clicking an owned Horn plays BOTH the old and new horns at once and double-counts `Honks`
- **Where:** `Game/Source/WipeoutBuggy/MenuPassport.cpp:253-260`.
- **How to trigger:** Open `Title -> Passport -> Horns` and click any owned horn (including `"The usual horn"`).
- **Impact (Medium):** Line 256 calls `PassportGifts::Honk(World(), nullptr)` (playing the *previously* worn horn and incrementing `Honks` by 1), line 258 equips the clicked horn, and line 259 calls `PassportGifts::Honk(World())` again on the same frame (playing the *new* horn on top of the old one and incrementing `Honks` a second time).
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/MenuPassport.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPassport.cpp
@@ -253,8 +253,7 @@ void SMenuScreens::GiftShelf(FPainter& P, FVector2f At, FVector2f Size)
 		Add(Id, Here, Card, [this, G, bHas]
 		{
 			// Horns can be listened to before somebody has them.
-			if (GiftTab == int32(EGift::Horn)) PassportGifts::Honk(World(), bHas ? nullptr : G);
-			if (!bHas) { if (GiftTab != int32(EGift::Horn)) Sound(TEXT("ui_denied"), 2); return; }
+			if (!bHas) { if (GiftTab == int32(EGift::Horn)) PassportGifts::Honk(World(), G); else Sound(TEXT("ui_denied"), 2); return; }
 			PassportGifts::Wear(EGift(GiftTab), G ? G->Name : NAME_None);
 			if (GiftTab == int32(EGift::Horn)) PassportGifts::Honk(World()); else Sound(TEXT("ui_click"), 3);
 		}, true);
```

---

### 15. `RaceDirector::DressPlayer`: F1 "Finished car" (`Stage == 2`) leaves `FRaceClub::bShoes == false` and can grant a Barefoot cup footprint with a maxed car
- **Where:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:308-314` and `Game/Source/WipeoutBuggy/RaceClub.cpp:275, 363`.
- **How to trigger:** In F1 menu, pick `"Finished car"` (`Panel->PickedCar() == 2`), then win a Race Club Cup (on a class other than `Beach`).
- **Impact (Medium):** When `Stage == 2`, `bGarage` is `false`, so `Bought` is an empty map -> `FRaceClub::bShoes` is set to `false` even though `RaceLevels = FCarModel::Levels(2)` gives a fully upgraded car. `FRaceClub::Settle` never marks `"shoes" = 1`, and `TakePrize` (which runs back on the menu after the race, where `FTrophies::IsSpoiled()` is `false`) awards `Barefoot::Win("Races", C->Name)`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceDirector.cpp
+++ b/Game/Source/WipeoutBuggy/RaceDirector.cpp
@@ -309,7 +309,7 @@ void ARaceDirector::DressPlayer()
 	const int32 Stage = bSetup && Setup.bFullCar ? 2 : Panel ? Panel->PickedCar() : 1;
 	const bool bGarage = Mine && Stage == 1;
 	const TMap<FName, int32> Bought = bGarage && !(Barefoot::bOn && FRaceClub::Now.For == ERaceFor::Cup) ? Mine->Levels(Which) : TMap<FName, int32>();
-	FRaceClub::bShoes = false;
+	FRaceClub::bShoes = !bGarage && Stage > 0;
 	for (const TPair<FName, int32>& L : Bought) FRaceClub::bShoes |= L.Value > 0;
 	RaceLevels = bGarage ? FCarStart::Levels(Bought) : FCarModel::Levels(Stage);
 	ApplyRaceCar(Driver, bGarage ? Panel : nullptr);
```

---

### 16. Phone title screen: `Passport` and `Today` buttons overlap the mode signs on 16:9 and 4:3 touch screens
- **Where:** `Game/Source/WipeoutBuggy/MenuPhone.cpp:45, 151, 162-165`.
- **How to trigger:** Open the Title screen in touch mode (`-faketouches` or tablet/16:9 phone, where `PhoneSheet(800, 1300)` gives `W = 1422` on 16:9 or `W = 1300` on 4:3 iPad).
- **Impact (Medium):** `FMenuWay::Signs(*this, P, 644, 292, 440, 132)` draws the three mode cards across `X = [644, 1084]`, `Y = [292, ~720]`. `Passport` and `Today` are placed at `X = W - 428` (`994` on 16:9, `872` on 4:3) and `Y = H - 350` / `H - 250` (`450..634`), overlapping the mode signs by 90 px on 16:9 and 200 px on 4:3 (only ultra-wide phones with `W >= 1512`, i.e. aspect >= 1.89:1, clear them).
- **Suggested fix:** Narrow or shift the right-hand cluster, or stack `Trophies`, `Passport`, `Today`, `F1`, `Credits` in a single column when `W < 1530` (or shrink `FMenuWay::Signs` width to fit `W - 448 - 644`).

---

### 17. Opening Race of the Day from `Today` steals keyboard/gamepad focus from the Race Club welcome modal (and from `EMenu::Meet`)
- **Where:** `Game/Source/WipeoutBuggy/MenuToday.cpp:118`, `MenuRaceClub.cpp:22-31, 633-641`, `MenuScreens.cpp:213, 231`.
- **How to trigger:**
  1. On a fresh profile that has not visited the Race Club yet (`!Mark("met")`), open `Title -> Today` and select the Race of the Day card.
  2. Or unlock a new driver (`Me().NewDrivers().Num() > 0`), have previously visited the Race Club (`M.ClubPage != nullptr`), then open `Today` and select Race of the Day.
- **Impact (Medium):**
  - In case 1, `M.Open(EMenu::Races)` opens the Race Club welcome overlay (`bWelcome = true`) and focuses `"Thanks"`. Immediately afterward, `MenuToday.cpp:118` calls `M.ClubPage->Show(FRaceClubPage::Daily)`, which calls `Spots.ForgetButtons(); Spots.Focus("Go");`. Because `PaintWelcome()` only registers `"Thanks"`, Enter/A on keyboard or gamepad stops working on the welcome popup until the user steps focus or clicks with the mouse (and `Welcomed()` then resets to `Cups`, losing `Daily`).
  - In case 2, `M.Open(EMenu::Races)` redirects to `EMenu::Meet` (focusing `"Take"`), and line 118 still calls `M.ClubPage->Show(FRaceClubPage::Daily)`, wiping `"Take"` focus on the Meet screen.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/MenuToday.cpp
+++ b/Game/Source/WipeoutBuggy/MenuToday.cpp
@@ -115,7 +115,7 @@ struct FTodayGames
 		G.What = [] { const FRaceSetup S = Daily().Setup; return S.Rules().Title + (S.FixedCar.IsNone() ? FString() : TEXT(", in the ") + NameIn(TEXT("cars"), S.FixedCar).ToLower()) + TEXT(". ") + S.Rules().Line; };
 		G.Status = [] { const UProfile* P = SMenuScreens::ClubPlayer(); return P && FRaceClub::DroveToday(*P) ? FString::Printf(TEXT("Your best: place %d"), FRaceClub::Mark(*P, TEXT("daily.place"))) : FString(TEXT("Cross the finish line")); };
 		G.Done = [] { const UProfile* P = SMenuScreens::ClubPlayer(); return P && FRaceClub::DroveToday(*P); };
-		G.Go = [](SMenuScreens& M) { M.Open(EMenu::Races); if (M.ClubPage) M.ClubPage->Show(FRaceClubPage::Daily); };
+		G.Go = [](SMenuScreens& M) { M.Open(EMenu::Races); if (M.Current() == EMenu::Races && M.ClubPage && !M.ClubPage->bWelcome) M.ClubPage->Show(FRaceClubPage::Daily); };
 		return G;
 	}
```

---

### 18. Cosmetic and read-only F1 lines on the new Passport / Barefoot / Round of the Week pages spoil achievements (`UTunePanel::RulesTouched`)
- **Where:** `Game/Source/WipeoutBuggy/TunePanel.cpp:311-322`, `PassportGifts.cpp:144, 157-158`, `Passport.cpp:117-128`, `Barefoot.cpp:93`, `RoundOfWeek.cpp:66-72`.
- **How to trigger:** During an active round, open F1 -> `Passport gifts` and press `"Honk"` or `"Start the show"` (or press Enter on any read-only info line like `"Stamps"`, `"Footprints"`, `"Gifts you have"`, `"Its towers"`).
- **Impact (Medium):** None of `"Passport"`, `"Passport gifts"`, `"Barefoot"`, or `"Round of the week"` are in `UTunePanel::ChangesRules`'s `Harmless` set. Every `P.Action(...)` sets `L.Press`, so `ChangesRules` returns `true` unless `.Looks()` is set — incrementing `UTunePanel::RulesTouched` and spoiling achievements, passport time, and barefoot footprints for the round just for pressing Honk or checking a status readout.
- **Suggested fix:** Add `.Looks()` to all read-only status `P.Action` lines and to the pure cosmetic actions (`"Honk"`, `"Start the show"`) on those four pages (leaving `.Careful()` cheat/test actions such as `"Add an hour of play"`, `"Finish a game of the day"`, `"Leave footprints everywhere"`, `"Another gift to pick"` as rule-changing).

---

### 19. Survival does not award a Barefoot footprint when winning with nothing bought unless the Barefoot switch was flipped
- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:325-330` (compare `Barefoot.h:10`).
- **How to trigger:** On a new Survival profile (zero shop purchases, zero ladder bonuses, zero trophies), win a Medium or Hard Survival route without toggling the Barefoot switch on.
- **Impact (Medium — inconsistent with `Barefoot.h:10` and the other 3 modes):** `Barefoot.h:10` states *"Somebody who wins with nothing bought leaves one without the switch too, because it's the same thing."* Wipeout (`Trophies.cpp:551`), Tower Defense (`TideBoard.cpp:86`), and Races (`RaceClub.cpp:275`) all award a footprint automatically when nothing bought was active, but Survival only awards `Barefoot::Win("Survival", ...)` inside `else if (Mine == Bare)` (`TripDares.cpp:328`), returning early on line 326 whenever `Mine` is `NAME_None`.
- **Suggested fix:** Check at ordinary trip win (`Mine.IsNone() && Trip.bWonTrip && Trip.Journey.Level.Name != "Easy"`) whether the player has zero shop purchases / ladder bonuses / trophies active, and call `Barefoot::Win("Survival", Trip.Journey.Route.Name)`.

---

## Low

### 20. `FSteamStore` never overrides `Flush()` and shuts down without calling `StoreStats()`
- **Where:** `Game/Source/WipeoutBuggy/StoreSteam.cpp:34, 42-48` and `Game/Source/WipeoutBuggy/Stores.h:40`.
- **How to trigger:** Progress a Steam stat (stored only every 120 s in `Tick`) or unlock an achievement and close the game before the next `Tick`.
- **Impact (Low):** `IGameStore::Flush()` is a no-op on `FSteamStore`, and `~FSteamStore()` calls `SteamAPI_Shutdown()` directly even when `bUnstored` is `true`, delaying stat/achievement delivery until the next launch.
- **Suggested fix:** Override `Flush()` on `FSteamStore` to call `if (bUnstored && SteamUserStats() && SteamUserStats()->StoreStats()) bUnstored = bUrgent = false;` and invoke `Flush()` in `~FSteamStore()` before `SteamAPI_Shutdown()`.

---

### 21. `AGiftShow::Tick` honks on `Gamepad_DPad_Right` / `T` while on the unpaused Results screen or inside the F1 menu
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:84-88`.
- **How to trigger:** Finish a Wipeout round (`EMenu::Result`, where `Mood == 0` so the world stays unpaused) and press `Gamepad_DPad_Right` to move between the result buttons (`Play again` / `Change towers` / `Garage`), or open F1 while driving and adjust a line with `Gamepad_DPad_Right`.
- **Impact (Low):** `PC->WasInputKeyJustPressed(K)` reads player input directly even when Slate menus or F1 consumed the key, causing the car to honk and increment `Honks` on every right-step in the Results or F1 menu.
- **Suggested fix:** Check that neither `SMenuScreens` (`IsOpen()`) nor `UTunePanel` (`IsOpen()`) is open before reading `EAct::Horn` in `AGiftShow::Tick`.

---

### 22. `PhoneTrophies` draws cloud status text unfitted, clipping past the right edge on phones
- **Where:** `Game/Source/WipeoutBuggy/MenuTrophies.cpp:170` (compare desktop `MenuTrophies.cpp:224`).
- **How to trigger:** Open `Title -> Achievements` on a phone (`PhoneSheet(820, 1500)`) with Cloud Saves enabled (or with the multi-account warning).
- **Impact (Low):** Line 170 uses `P.Text(FCloudSaves::Get().Says(), ...)` instead of `Fitted(...)`, so longer status strings overflow past the right margin.
- **Suggested fix:** Replace `P.Text` on line 170 with `Fitted(P, FCloudSaves::Get().Says(), { X0 + Many + 40.f, Y0 - 46 }, Wide - Many - 44.f, EFont::Bold, 25, Cream);`.

---

### 23. `UTrophyDesk::Told` is not cleared on F1 `"Forget all achievements"`
- **Where:** `Game/Source/WipeoutBuggy/TrophyPage.cpp:59-60` and `Game/Source/WipeoutBuggy/TrophyDesk.cpp:160`.
- **How to trigger:** Earn progress on a counted achievement while connected to a store, trigger F1 `"Forget all achievements, in the store too"`, then earn the same progress fraction again before restarting.
- **Impact (Low):** `UTrophyDesk::Told` still holds the previous step value, so `HandOver` skips `Store.Progress(...)` for that step until restart.
- **Suggested fix:** Clear `Told` inside `ForgetAll` (or via a `UTrophyDesk::ResetTold()` called from `TrophyPage.cpp:60`).
