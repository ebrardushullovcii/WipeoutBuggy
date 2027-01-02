# Review of PR 887 (`origin/claude/project-thread-4cjhg6...origin/claude/project-thread-r9ai8x`)

**Status (in progress — Batch 1 of 4):**
- **Read:** `Arsenal.h`, `Barefoot.h/.cpp`, `ButtonBindings.inl`, `Crossing.h/.cpp`, `GameData.cpp`, `GameSettings.h`, `GiftShow.h/.cpp`, `MenuContinue.cpp`, `MenuPassport.cpp`, `MenuPassportTest.cpp`, `MenuPhone.cpp`, `MenuPrep.cpp`, `MenuRaceClub.h/.cpp`, `MenuRaceClubPhone.cpp`, `MenuResults.cpp`, `MenuScreens.h/.cpp`, `MenuToday.cpp`, `MenuWay.h/.cpp`, `MenuWayModes.cpp`, `MenuWayRaces.cpp`, `Passport.h/.cpp`, `PassportGifts.h/.cpp`, `RaceClub.h/.cpp`, `RaceClubDirector.cpp`, `RaceClubSigns.cpp`, `RaceDirector.cpp`, `RoundGame.h`, `RoundOfWeek.h/.cpp`, `Today.h`, `TouchControls.cpp`, `TunePanel.h/.cpp` (and checked `FxField.h`, `Trophies.cpp:580-600`).
- **Not yet read:** Batch 2 (`CloudSaves.*`, `Profile.*`, `SaveSteps.*`, `SafeFile.*`, `Stores.*`, `StoreApple.cpp`, `StoreSteam.cpp`, `WipeoutBuggy.Build.cs`, `DefaultGame.ini`, `Tide*`, `Trip*`), Batch 3 (`Trophies.*`, `ModeTrophies.*`, `TrophyDesk.*`, `TrophyPage.cpp`, `MenuTrophies.cpp`, `MenuTrophyTest.cpp`, `MenuTest.*`, `harness/*`), Batch 4 (`data/*`, `stores/*`, `sim/*`, `.github/workflows/build-check.yml`, `docs/*`).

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

### 2. Race Club desktop Cups page: "Barefoot" button overlaps "To the start" (`Go`) by 178 px at 1920x1080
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

### 3. `AGiftShow::Tick` freezes 3D celebration models and particles in the world when no roof gift is equipped
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:90-104`.
- **How to trigger:** Equip any Passport victory show (e.g., `DiscoBall`, `Bandleader`, `Flamingo`, `Crab`, `UFO`, `Confetti`, `Fireworks`, `Fountains`), leave the Roof slot empty (`Nothing`), win a Wipeout round or race, and either:
  1. Click "Play again" while the celebration is still running (`Age >= 0.f`), or
  2. Wait until `Age > ShowSeconds` (9 s) while confetti/fireworks/splashes are still in flight.
- **Impact (Medium-High):**
  - On "Play again", line 92 sets `Age = -1.f`. Because `Up == nullptr` and `Worn.IsNone()`, line 96 (`if (!Up && Age < 0.f && Worn.IsNone()) return;`) returns **before** `Plays.Begin()/Plays.End()` and before `Fx` is cleared/advanced. All spawned celebration meshes (`DiscoBall` + 6 dancers, 10 crabs, 7 bandleaders, etc.) and active `AFxField` beams/particles remain frozen on the map for the entire next round.
  - On natural expiry (`Age > ShowSeconds`), `DrawShow` sets `Age = -1.f`, `Plays.End()` hides the meshes, and on the next tick line 96 stops calling `Fx->Advance(Dt); Fx->Draw();`, leaving in-flight particles frozen in mid-air forever (since `AFxField` does not tick by itself).
- **Suggested fix:** Track whether a show was active/needs cleanup and clear `Fx` when a new game starts or a show finishes:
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
*(Alternatively, instead of clearing `Fx` immediately at `ShowSeconds`, keep advancing `Fx` for ~2 s after `Age` expires so the final burst finishes falling naturally.)*

---

## Medium

### 4. `MenuPassport.cpp`: clicking an owned Horn plays BOTH the old and new horns at once and double-counts `Honks`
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

### 5. `RaceDirector::DressPlayer`: F1 "Finished car" (`Stage == 2`) leaves `FRaceClub::bShoes == false` and can grant a Barefoot cup footprint with a maxed car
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

### 6. Phone title screen: `Passport` and `Today` buttons overlap the mode signs on 16:9 and 4:3 touch screens
- **Where:** `Game/Source/WipeoutBuggy/MenuPhone.cpp:45, 151, 162-165`.
- **How to trigger:** Open the Title screen in touch mode (`-faketouches` or tablet/16:9 phone, where `PhoneSheet(800, 1300)` gives `W = 1422` on 16:9 or `W = 1300` on 4:3 iPad).
- **Impact (Medium):** `FMenuWay::Signs(*this, P, 644, 292, 440, 132)` draws the three mode cards across `X = [644, 1084]`, `Y = [292, ~720]`. `Passport` and `Today` are placed at `X = W - 428` (`994` on 16:9, `872` on 4:3) and `Y = H - 350` / `H - 250` (`450..634`), overlapping the mode signs by 90 px on 16:9 and 200 px on 4:3 (only ultra-wide phones with `W >= 1512`, i.e. aspect >= 1.89:1, clear them).
- **Suggested fix:** Narrow or shift the right-hand cluster, or stack `Trophies`, `Passport`, `Today`, `F1`, `Credits` in a single column on `W < 1530` (or shrink `FMenuWay::Signs` width when `W - 440 - 644 < 448`).

---

### 7. Opening Race of the Day from `Today` steals keyboard/gamepad focus from the Race Club welcome modal (and from `EMenu::Meet`)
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

### 8. Cosmetic and read-only F1 lines on the new Passport / Barefoot / Round of the Week pages spoil achievements (`UTunePanel::RulesTouched`)
- **Where:** `Game/Source/WipeoutBuggy/TunePanel.cpp:311-322`, `PassportGifts.cpp:144, 157-158`, `Passport.cpp:117-128`, `Barefoot.cpp:93`, `RoundOfWeek.cpp:66-72`.
- **How to trigger:** During an active round, open F1 -> `Passport gifts` and press `"Honk"` or `"Start the show"` (or press Enter on any read-only info line like `"Stamps"`, `"Footprints"`, `"Gifts you have"`, `"Its towers"`).
- **Impact (Medium):** None of `"Passport"`, `"Passport gifts"`, `"Barefoot"`, or `"Round of the week"` are in `UTunePanel::ChangesRules`'s `Harmless` set. Every `P.Action(...)` sets `L.Press`, so `ChangesRules` returns `true` unless `.Looks()` is set — incrementing `UTunePanel::RulesTouched` and spoiling achievements, passport time, and barefoot footprints for the round just for pressing Honk or checking a status readout.
- **Suggested fix:** Add `.Looks()` to all read-only status `P.Action` lines and to the pure cosmetic actions (`"Honk"`, `"Start the show"`) on those four pages (leaving `.Careful()` cheat/test actions such as `"Add an hour of play"`, `"Finish a game of the day"`, `"Leave footprints everywhere"`, `"Another gift to pick"` as rule-changing).

---

## Low

### 9. `AGiftShow::Tick` honks on `Gamepad_DPad_Right` / `T` while on the unpaused Results screen or inside the F1 menu
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:84-88`.
- **How to trigger:** Finish a Wipeout round (`EMenu::Result`, where `Mood == 0` so the world stays unpaused) and press `Gamepad_DPad_Right` to move between the result buttons (`Play again` / `Change towers` / `Garage`), or open F1 while driving and adjust a line with `Gamepad_DPad_Right`.
- **Impact (Low):** `PC->WasInputKeyJustPressed(K)` reads player input directly even when Slate menus or F1 consumed the key, causing the car to honk and increment `Honks` on every right-step in the Results or F1 menu.
- **Suggested fix:** Check that neither `SMenuScreens` (`IsOpen()`) nor `UTunePanel` (`IsOpen()`) is open before reading `EAct::Horn` in `AGiftShow::Tick`.
