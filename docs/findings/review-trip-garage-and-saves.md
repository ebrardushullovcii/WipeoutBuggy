# Road Trip Review (Part 3 of 3): Garage, Book, Shop, Dares, Ladders and Saves

Base commit: `18c58f3a4` (`origin/claude/project-thread-9mcjwf`).
Review method: full code reading across Part 3 + targeted cross-references to trip lifecycle (`RoadTrip.cpp`, `TripMeta.cpp`, `data/trip_*.csv`). No game code or data was modified on this branch.

## Coverage

- **Read in full:** `TripSave.h/.cpp`, `SafeFile.h/.cpp`, `TripBook.h/.cpp`, `TripChoices.cpp`, `TripExtras.h/.cpp`, `TripScreens.h/.cpp`, `TripGarageLook.h/.cpp`, `TripRoutePage.cpp`, `TripTiles.cpp`, `TripStop.cpp`, `TripReveal.cpp`, `TripController.cpp`, `TripShop.h/.cpp`, `TripAlbum.h/.cpp`, `TripMoney.h/.cpp`, `TripCards.cpp`, `TripTables.h`, `TripSettings.h`, `TripDares.h/.cpp`, `TripDaily.h/.cpp`, `TripDetours.cpp`, `TripVacation.h/.cpp`, `TripLadders.h/.cpp`, `TripDriverRanks.cpp`, `TripScrapbook.cpp`, `TripRecipes.cpp`.
- **Read in targeted sections (persistence, garage pages, book/save integration):** `TripLaps.h/.cpp`, `TripSecrets.cpp`, `TripDeals.cpp`, `TripCurios.cpp`, `TripCurios2.cpp`, `TripCarRules.cpp`, `TripSecondHalf.cpp`, `RoadTrip.cpp`, `TripMeta.cpp`, `data/trip_stops.csv`, `data/trip_days.csv`.
- **Not read (outside Part 3 scope):** driving/world/crowd/boss/combat/scenery/audio/HUD files (`TripGround*`, `TripFoes*`, `TripHunt*`, `TripBosses*`, `TripShows*`, `TripScenery*`, `TripSound*`, `TripHud*`, `TripMetaPage*`, etc.).

---

## Findings (worst first)

### 1. [Critical — Permanent progression loss] Evolved starting-weapon unlocks (`Tricks`) are never saved on learn and are permanently lost after save-and-resume

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:428`, `Game/Source/WipeoutBuggy/TripMeta.cpp:232`, `Game/Source/WipeoutBuggy/TripSave.cpp:180,310`
- **How to trigger:**
  1. Start a trip and evolve a weapon for the first time. `TripMeta.cpp:232` adds the weapon to `M.Evolved` and calls `FTripBook::Get().LearnedTrick(C.Name)`.
  2. `FTripBook::LearnedTrick` (`TripBook.cpp:428`) executes `Tricks.Add(Weapon);` without calling `Save()`.
  3. Pause and choose **Save and leave** (or quit the game). `RoadTrip.cpp:203` calls `FTripSave::Keep(*this)` and returns without calling `SaveTrip()`/`Book.Finish()`, so `RoadTripBook.json` is never written to disk, while `RoadTripGoing.json` records `evolvedOnes` containing the weapon.
  4. Relaunch and click **Drive on**. `RoadTripBook.json` loads without the weapon in `Tricks`, while `FTripSave::Put` (`TripSave.cpp:310`) restores `M.Evolved` with the weapon already present.
  5. `TripMeta.cpp:232` checks `if (C.bEvolved && !Evolved.Contains(C.Name))` — false for the rest of the trip. Even after winning the trip, the weapon is never added to `Tricks`.
- **Severity:** Critical. Permanent loss of a starting-weapon unlock even after finishing the trip.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripBook.cpp
+++ b/Game/Source/WipeoutBuggy/TripBook.cpp
@@ -425,7 +425,7 @@ void FTripBook::Finish(const TMap<FName, float>& Trip, FName Car, FName Driver,
 	Save();
 }
 
-void FTripBook::LearnedTrick(FName Weapon) { Tricks.Add(Weapon); }
+void FTripBook::LearnedTrick(FName Weapon) { if (!Tricks.Contains(Weapon)) { Tricks.Add(Weapon); Save(); } }
```
Also call `for (const FName W : M.Evolved) FTripBook::Get().LearnedTrick(W);` in `FTripSave::Put` so already-saved trips recover too.

---

### 2. [Critical — Permanent soft-lock] Vacation Meeting with `Pick 1` soft-locks the vacation forever if all keepsakes are already owned

- **Where:** `Game/Source/WipeoutBuggy/TripVacation.cpp:617` (compare with `TripVacation.cpp:376-377`)
- **How to trigger:**
  1. During a Vacation, acquire every keepsake in `data/trip_keepsakes.csv` so `Deal(3)` returns empty.
  2. Visit a roadside meeting (`EPhase::Meet`) and choose an option whose `Get` column contains `Pick 1`.
  3. Line 617 unconditionally sets `T.Offer = Deal(3); T.Phase = EPhase::Prize; T.Met = NAME_None; T.Write();` without checking `T.Offer.Num()` (unlike `Arrive` on line 377).
  4. `EPhase::Prize` now has `Choices() == 0`, no `"End the vacation"` button (only shown in `EPhase::Way`), and the broken state is saved to `RoadTripVacation.json`. The vacation is permanently stuck.
- **Severity:** Critical. Persistent soft-lock saved to disk.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripVacation.cpp
+++ b/Game/Source/WipeoutBuggy/TripVacation.cpp
@@ -614,7 +614,12 @@ bool FTripVacation::Choose(ARoadTrip& Trip, int32 i)
 	{
 		const FMeeting* M = Named(Meetings(), T.Met);
 		if (!M || CostOf(M->Get[i]) > T.Cash) return false;
-		if (GiveAll(M->Get[i])) { T.Offer = Deal(3); T.Phase = EPhase::Prize; T.Met = NAME_None; T.Write(); return true; }
+		if (GiveAll(M->Get[i]))
+		{
+			T.Offer = Deal(3);
+			T.Phase = T.Offer.Num() ? EPhase::Prize : EPhase::Way;
+			T.Met = NAME_None; T.Write(); return true;
+		}
 		const FString News = T.News; OnTheRoad(); T.News = News; T.Write();
 		return true;
 	}
```

---

### 3. [High — Permanent challenge lockout on crash/early exit] Four features latch a one-time `Book.SetNote(...)` on disk immediately while leaving the challenge counter in RAM only

- **Where:**
  - `Game/Source/WipeoutBuggy/TripScrapbook.cpp:227-231` (`Letter.Done.<Driver>` vs `Trip.Upgrades().Count("Letters", 1.f)`)
  - `Game/Source/WipeoutBuggy/TripRecipes.cpp:298-300` (`Recipe.<Name>` vs `Trip.Meta.Count("Recipes", 1.f)`)
  - `Game/Source/WipeoutBuggy/TripSecrets.cpp:458-459` (`Secret.Done.<Zone>` vs `Trip.Upgrades().Count("Secrets", 1.f)`)
  - `Game/Source/WipeoutBuggy/TripLaps.cpp:214-217` (`LapRoute.<Route>` vs `Trip.Meta.Count("LapRoutes", 1.f)`)
- **How to trigger:** Answer a driver letter, discover a recipe, solve a land secret, or finish a first lap on a route. The `SetNote(...)` immediately writes the completion flag to `RoadTripBook.json` on disk, while the matching challenge counter (`Letters`, `Recipes`, `Secrets`, `LapRoutes`) is only incremented in `Trip.Meta.Counted` (RAM). If the game crashes before `FTripSave::Keep` or `Book.Finish()` — or exits before `t = 1s` (`!bBegan`) — the `Note` stays latched `>= 1` on disk forever while `Book.Totals` never receives the `+1`. Repeating the action later sees the note already set and skips `Count(...)`, permanently locking out any "complete all N" challenge.
- **Severity:** High. Can permanently lock a save out of 100% completion challenges.
- **Suggested fix:** Sync those four totals directly from their authoritative `Notes` counts (e.g. `Meta.Best` or reconciling `Totals` against `LettersAnswered()`, `TripRecipes::Found()`, `TripSecrets::SolvedCount()`, and counted `LapRoute.*` notes in `FTripBook::Finish` / `End`), instead of relying on one-shot RAM increments that can desync from disk-persisted `Notes`.

---

### 4. [High — Crash / check-failure on save load] Unchecked JSON getters and array element dereferences in `Resume()` methods

- **Where:**
  - `Game/Source/WipeoutBuggy/TripCarRules.cpp:606-611` (`V->TryGetObject`, `(*O)->GetStringField`, `GetBoolField`, `GetNumberField`)
  - `Game/Source/WipeoutBuggy/TripRecipes.cpp:360` (`(*L)[0]->AsNumber()`, `(*L)[1]->AsNumber()`)
  - `Game/Source/WipeoutBuggy/TripCurios2.cpp:721` (`(*L)[i]->AsNumber()`)
- **How to trigger:** Load a `RoadTripGoing.json` where an entry in `extras.Ladders.carRules`, `extras.Recipes.<name>`, or `extras.Curios2.<name>` is missing a field, has a `null` array element, or has a mismatched type (e.g. from an older save schema or partial edit). In Unreal Engine, `FJsonObject::GetStringField`/`GetNumberField`/`GetBoolField` and `FJsonValue::AsNumber()` assert/crash on missing fields or invalid pointers (every other `Resume()` uses `V.IsValid()` + `TryGet*Field`).
- **Severity:** High. Hard crash on loading an older or slightly malformed `RoadTripGoing.json`.
- **Suggested fix:** Replace `Get*Field` and `AsNumber` with `IsValid()` + `TryGet*Field` / `TryGetNumber` with safe defaults:
```diff
--- a/Game/Source/WipeoutBuggy/TripCarRules.cpp
+++ b/Game/Source/WipeoutBuggy/TripCarRules.cpp
@@ -603,12 +603,17 @@ void FTripCarRules::Resume(const FJsonObject& From)
 	for (const TSharedPtr<FJsonValue>& V : *List)
 	{
 		const TSharedPtr<FJsonObject>* O = nullptr;
-		if (!V->TryGetObject(O)) continue;
-		const FName Car(*(*O)->GetStringField(TEXT("car"))); const bool bBig = (*O)->GetBoolField(TEXT("big"));
+		if (!V.IsValid() || !V->TryGetObject(O)) continue;
+		FString CarStr, Label; bool bBig = false; double N = 0., M = 0., A = 0.;
+		if (!(*O)->TryGetStringField(TEXT("car"), CarStr) || CarStr.IsEmpty()) continue;
+		(*O)->TryGetBoolField(TEXT("big"), bBig);
+		(*O)->TryGetNumberField(TEXT("n"), N); (*O)->TryGetNumberField(TEXT("m"), M); (*O)->TryGetNumberField(TEXT("a"), A);
+		(*O)->TryGetStringField(TEXT("label"), Label);
+		const FName Car(*CarStr);
 		FRule* R = On.FindByPredicate([&](const FRule& X) { return X.Car == Car && X.bBig == bBig; });
 		if (!R) { FRule New; New.Car = Car; New.bBig = bBig; R = &On.Add_GetRef(New); }
-		R->N = int32((*O)->GetNumberField(TEXT("n"))); R->M = int32((*O)->GetNumberField(TEXT("m"))); R->A = float((*O)->GetNumberField(TEXT("a")));
-		const FString Label = (*O)->GetStringField(TEXT("label")); R->Label = Label == TEXT("None") ? FName() : FName(*Label);
+		R->N = int32(N); R->M = int32(M); R->A = float(A);
+		R->Label = Label.IsEmpty() || Label == TEXT("None") ? FName() : FName(*Label);
 	}
 }
```

---

### 5. [High — Crash with negative/large seed] Out-of-bounds negative array index in `FTripScrapbook::Step` when picking a friend parcel

- **Where:** `Game/Source/WipeoutBuggy/TripScrapbook.cpp:271`
- **How to trigger:** Have at least one driver friend (`Friends().Num() > 0`) and drive past `ParcelMinute` with a negative `-TripSeed=` or a large `int32` seed (`> 306783378`, where `Trip.Seed() * 7 + Sent * 5` overflows signed 32-bit int to a negative value). C++ `% All.Num()` preserves the negative sign, indexing `All[negative]`.
- **Severity:** High. Out-of-bounds memory read / crash on affected seeds.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripScrapbook.cpp
+++ b/Game/Source/WipeoutBuggy/TripScrapbook.cpp
@@ -268,7 +268,7 @@ struct FTripScrapbook : FTripExtra
 		const TArray<FName> All = Friends();
 		// One parcel, and a second one later for somebody with many friends.
 		const int32 Due = !All.Num() || Minute < ParcelMinute ? 0 : All.Num() >= 8 && Minute >= ParcelMinute * 3.f ? 2 : 1;
-		if (Sent < Due) { ++Sent; Parcel(Trip, All[(Trip.Seed() * 7 + Sent * 5) % All.Num()]); }
+		if (Sent < Due) { ++Sent; Parcel(Trip, All[uint32(Trip.Seed() * 7 + Sent * 5) % uint32(All.Num())]); }
 	}
```

---

### 6. [High — Lost level-up / lap / merge pick & pocketed card on save/resume] Closing while picking cards loses the pending level-up, lap prize, or pre-merge chest, and always drops `Pocket`

- **Where:** `Game/Source/WipeoutBuggy/TripSave.cpp:154-182, 273-347`; `Game/Source/WipeoutBuggy/TripChoices.cpp:21-29, 101-110`; `Game/Source/WipeoutBuggy/TripMeta.cpp:492-504`; `Game/Source/WipeoutBuggy/TripLaps.cpp:578,774`
- **How to trigger:**
  1. **Lost level-up pick:** `ARoadTrip::OfferLevel()` (`TripChoices.cpp:23`) immediately runs `Xp -= Need(); ++Rank;` before displaying cards. Closing the game while the level-up picker is open saves the incremented `Rank` and reduced `Xp`, but only saves `rulesOwed` (`TripSave.cpp:181`), never a pending `ETripPick::Level`. On resume, the level-up pick is permanently gone.
  2. **Lost endless lap prize:** `TripLaps.cpp:774` decrements `PrizesOwed` when *dealing* cards, and `TripLaps.cpp:578` writes `PrizesOwed` without adding `+ (Trip.Meta.About() == ETripPick::Lap ? 1 : 0)`. Closing while choosing a lap prize permanently loses it.
  3. **Lost chest behind merge prompt:** If a chest triggers a merge prompt (`Chests->Asks()` non-empty), `FTripMeta::Deal` (`TripMeta.cpp:492-504`) returns before `OpenChest` runs. Closing during the merge prompt loses the underlying chest (`TripSave.cpp:160` assumes any open chest was already applied).
  4. **Lost pocketed card:** `ARoadTrip::Pocket` (`TripChoices.cpp:106`) is never saved or restored in `TripSave.cpp`, so every save-and-leave drops the pocketed card.
- **Severity:** High. Direct loss of paid level-ups/lap prizes/chests on quit during card selection, and guaranteed loss of pocketed cards on every save-and-leave.
- **Suggested fix:** Serialize `R.Pocket` in `Picture()`/`Put()`; in `Picture()`, if `R.Chests->IsPicking()`, account for `R.Wanted == ETripPick::Level` (save owed level pick or restore `Rank - 1` + `Need()` XP), `R.Wanted == ETripPick::Chest && !R.Chests->Asks().IsEmpty()` (`++Plain` / `++Gold`), and in `FTripLaps::Keep` write `PrizesOwed + (bLapScreenOpen ? 1 : 0)`.

---

### 7. [High — Broken launch flow] Launching a Daily, Dare, or Detour from the garage fails when coming from a Vacation stop (and replays wrong Detour step)

- **Where:** `Game/Source/WipeoutBuggy/TripStop.cpp:53-58`, called by `TripDares.cpp:391,446` and `TripDaily.cpp:166,239`
- **How to trigger:**
  1. Start any Vacation stop (`TripDares::Running()` is `Stop@...`).
  2. Pause -> **Garage and shop** -> open **Today** or **Dares** -> pick any Daily or Dare -> press **Enter** (`Drive this one` / `I dare`).
  3. `Take` sets `TripDares::Want(Tile.Name)` and calls `Trip.Pages.Again(Trip)`.
  4. `FTripPages::Again` (`TripStop.cpp:55`) unconditionally checks `if (TripVacation::IsStop(TripDares::Running())) { Open(Trip, Vacation); return; }` before inspecting `FTripBook::Get().Loan.Dare`, refusing to launch the chosen Daily/Dare and yanking the player back to the Vacation tab.
  5. Similarly, if the player is on a Detour step they already beat earlier, opens the garage, and picks that same step, line 56 sees `Lent == TripDares::Running()` and calls `TripDares::SameAgain()`, jumping them to the next step instead.
- **Severity:** High. Players cannot start a Daily or Dare from the garage while in a Vacation stop.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripStop.cpp
+++ b/Game/Source/WipeoutBuggy/TripStop.cpp
@@ -52,8 +52,11 @@ void FTripPages::GoOn(ARoadTrip& Trip)
 
 void FTripPages::Again(ARoadTrip& Trip)
 {
-	if (TripVacation::IsStop(TripDares::Running())) { Open(Trip, Vacation); return; } // the map says what comes next
-	if (const FName Lent = FTripBook::Get().Loan.Dare; Lent.IsNone() || Lent == TripDares::Running()) TripDares::SameAgain();
+	const FName Lent = FTripBook::Get().Loan.Dare;
+	const bool bPicked = !Lent.IsNone() && Lent != TripDares::Running();
+	if (!bPicked && TripVacation::IsStop(TripDares::Running())) { Open(Trip, Vacation); return; } // the map says what comes next
+	if (!bPicked) TripDares::SameAgain();
+	bOpen = bWaiting = false;
 	Trip.bGivesUp = true; Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
 }
```

---

### 8. [High — Delayed payout, missed challenges, lost letter progress, and double-counted ladder ranks on "New trip"] `FTripSave::PayOut` skips `Book.Look`, runs too late for the garage, and leaves `Ladders` and `Scrapbook` baselines out of sync

- **Where:** `Game/Source/WipeoutBuggy/TripRoutePage.cpp:303-305`, `Game/Source/WipeoutBuggy/TripSave.cpp:231-240`, `Game/Source/WipeoutBuggy/RoadTrip.cpp:318`, `Game/Source/WipeoutBuggy/TripLadders.cpp:241,319-325,342`, `Game/Source/WipeoutBuggy/TripScrapbook.cpp:216-222,243,286-290`
- **How to trigger:** Play a trip that earns gas money, advances a `Total`-scope driver letter, and climbs a car/driver ladder step; choose **Save and leave**, relaunch, and click **New trip**:
  1. **Too late for the garage:** `TripRoutePage.cpp:305` only sets `bWaiting = false;`. `FTripSave::PayOut()` does not run until `News.RoundSeconds > 1.f` of the *next* trip (`RoadTrip.cpp:318`). The player cannot spend the waiting trip's gas money or use its unlocks in the garage before starting the new trip — and at `t = 1.0 s` of the new trip, `PayOut()` calls `Book.Begin()`, clearing any `New`/`NewRecords`/`Won` recorded in the first second of the new trip.
  2. **Missed challenge checks & money awards:** `PayOut()` (`TripSave.cpp:235-239`) calls `Book.Finish(...)` without running `for (FTripGoal G; Book.Look(Counted, G);) {}`, so challenges (including gas-money awards) satisfied by the waiting trip's remaining counts are not awarded on payout.
  3. **Lost letter progress (`TripScrapbook.cpp:216-222, 286-290`):** `FTripScrapbook::Keep` does not call `Commit(Trip)`. When `PayOut()` adds `Counted` to `Book.Totals`, `Letter.At.<Driver>` is never updated, and on the next trip `CheckLetter` (`line 243`) overwrites `Letter.From.<Driver>` with the new `Book.Total(...)`, permanently losing all letter progress from the abandoned saved trip.
  4. **Double-counted ladder ranks (`TripLadders.cpp:342, 319-325`):** `FTripLadders::Keep` banks miles (`Ladder.<Car>`) into `RoadTripBook.json` immediately, and `PayOut()` adds `Counted["Ranks"]` (and `FullCars`/`FullDrivers`/`CarRules`) to `Book.Totals`, **without** updating `Book.Note("LadderSteps")` (which only happens in `FTripLadders::End`). On the next trip, `Start` reads the old `LadderSteps` baseline (`0`) while `CountUp` sees the already-banked step (`1`), counting the same rank a second time in `Book.Totals["Ranks"]`.
- **Severity:** High. Causes four separate progression/accounting bugs whenever a player abandons a waiting trip via **New trip**.
- **Suggested fix:**
  - In `FTripSave::PayOut()`: run `for (FTripGoal G; Book.Look(Counted, G);) {}` before `Book.Finish(...)`, and sync `LadderSteps`/`LadderFullCars`/`LadderFullDrivers`/`LadderRules` notes (or call a small `TripExtras::PayOut` hook).
  - In `FTripScrapbook::Keep`: call `const_cast<FTripScrapbook*>(this)->Commit(Trip)` (or store `At` cleanly before saving).
  - Call `FTripSave::PayOut()` when the player commits to starting a new trip in `FTripPages::Drive()` (before `StartTrip`), rather than mid-tick at `t = 1s` of the next trip.

---

### 9. [High — Save/resume exploit & state mismatch] Extra Luggage is not saved in `RoadTripGoing`; toggling luggage in the mid-trip garage alters an active trip on resume

- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:143-153, 329-351`
- **How to trigger:**
  1. Start an ordinary trip with **no** extra luggage packed (no penalties).
  2. Pause right before the King -> **Garage and shop** -> **Dares** -> **Extra luggage** -> pack all luggage bags -> press `Escape` -> **Save and leave** -> relaunch -> **Drive on**.
  3. `FTripDares::Resume` (`TripDares.cpp:340`) calls `Take(D)`, which reads the *current* garage `Notes` (`IsPacked(B)`), retroactively granting the full luggage `Pay` bonus and `LuggageWin` challenge credit on the final boss. Unpacking mid-trip removes luggage penalties on resume.
  4. Also, saving and resuming during a boss's second half with `Pairs` (`TripDares.cpp:254`) or endless Lap 2+ (`TripLaps.cpp:580,604`, where `PairForBoss` saves a runtime `FSurfer::Id` that changes on respawn) mismatches the resumed boss's new ID and spawns duplicate pair bosses.
- **Severity:** High. State corruption and progression exploit on save-and-resume.
- **Suggested fix:** Serialize the active packed luggage bag names (and `Pay`) in `FTripDares::Keep` and restore them in `FTripDares::Resume`; clear `PairForBoss` / `PairFor` to match any resumed `SecondHalf` boss ID rather than saving raw surfer IDs.

---

### 10. [High — Broken garage layout] 11th card on Routes (`"Surprise me"`) overflows behind `"How hard?"` / `"Easy"` and off-screen; unreachable by mouse

- **Where:** `Game/Source/WipeoutBuggy/TripScreens.cpp:92`, `Game/Source/WipeoutBuggy/TripRoutePage.cpp:92, 117, 126`
- **How to trigger:** Open the garage on the **Route** page at any resolution. `data/trip_routes.csv` has 10 routes (`11` cards with `"Surprise me"`), while `FTripPages::Columns()` hardcodes `5` and `PaintRoutes` sizes 2 rows above `"How hard?"`. Card 10 (`"Surprise me"`) draws on row 2 behind `"How hard?"` / `"Easy"`, clips past the bottom of the screen, and is occluded from mouse hover/click.
- **Severity:** High. Visible broken overlap on the first garage screen at every resolution.
- **Suggested fix:** Return `FMath::Max((TripRoutes::All().Num() + 2) / 2, 5)` from `Columns()` on `Routes`, clamp `StarStep` to `(TileW - 46.f) / FMath::Max(Levels.Num(), 1)`, and use `EFont::ExtraBold` at `26` with `TileW - 16.f` width for route card titles.

---

### 11. [High — Unreachable UI controls] Mouse wheel cannot scroll to a partial last row (including `"Give it all back"` in the Shop)

- **Where:** `Game/Source/WipeoutBuggy/TripScreens.cpp:193-197`
- **How to trigger:** Open any scrolling shelf with a partial last row (e.g. **Shop** `All` has 63 tiles at 6 columns -> 3 tiles on the last row; also affects **Album**, **Weapons**, **Leave at home**, **Challenges**, **Dares**, **Scrapbook**). Hover a trailing column of the second-to-last row and scroll down. Line 196 checks `Selected + Wide < N` instead of `Selected / Wide < (N - 1) / Wide` (unlike `Down` arrow on line 187), so scrolling does nothing and the last row is unreachable by mouse wheel.
- **Severity:** High. Mouse users cannot reach `"Give it all back"` or other bottom-row tiles without first moving horizontally to the left columns.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripScreens.cpp
+++ b/Game/Source/WipeoutBuggy/TripScreens.cpp
@@ -193,7 +193,12 @@ bool FTripPages::Press(ARoadTrip& Trip, const FKey& Key)
 	else if (Key == EKeys::MouseScrollUp || Key == EKeys::MouseScrollDown)
 	{
 		// A row further, and the same place in it.
-		if (Key == EKeys::MouseScrollUp ? Selected >= Wide : Selected + Wide < N) { const int32 By = Key == EKeys::MouseScrollUp ? -1 : 1; Selected += By * Wide; FirstRow = FMath::Max(FirstRow + By, 0); }
+		const bool bUp = Key == EKeys::MouseScrollUp;
+		if (bUp ? Selected >= Wide : N > 0 && Selected / Wide < (N - 1) / Wide)
+		{
+			const int32 By = bUp ? -1 : 1;
+			Selected = FMath::Clamp(Selected + By * Wide, 0, N - 1);
+			FirstRow = FMath::Max(FirstRow + By, 0);
+		}
 	}
```

---

### 12. [High — Silent downgrade of bought/earned upgrades] Choosing a car's ladder alternate first weapon clamps its starting level down to 2, discarding Shop `GunLevel` and `Skill3` bonuses

- **Where:** `Game/Source/WipeoutBuggy/TripLadders.cpp:247-252` (compare with `TripMeta.cpp:67-69`)
- **How to trigger:** Unlock an alternate starting weapon on a car's ladder (`Ranks` page -> `"Another first weapon"`), buy `GunLevel` in the Shop and/or unlock `Skill`/`Skill3` so your starting weapon starts at level 3 or 4 (`TripMeta.cpp:67-69`), and start a trip.
- **What happens:** `TripLadders.cpp:251` runs `Load.Weapons[0].Level = FMath::Min(Level, 2);`, clamping the level down to `2` (and `TripMeta.cpp:68` already computed `Skills.FindRef(...)` for the *old* default weapon rather than `Gun`).
- **Severity:** High. Picking an unlocked ladder weapon silently nerfs the player's shop and mastery upgrades.
- **Suggested fix:** Preserve `FMath::Min(Level, 4)` (or recompute `GunRank` cleanly using `Gun`'s own `Skill`/`Skill3` bonus instead of capping at `2`).

---

### 13. [Medium — Broken display & wrong count] Pause screen prints `"-1 bosses down so far"` while the first boss is alive

- **Where:** `Game/Source/WipeoutBuggy/TripStop.cpp:229` (compare with `TripHunt.cpp:360`)
- **How to trigger:** Pause while the first boss is alive (`R.BossCount == 0` and `Boss != nullptr`). `TripHunt.cpp:360` only increments `BossCount` after a boss dies, so `R.BossCount - (Boss ? 1 : 0)` evaluates to `-1` and prints `"-1 bosses down so far. Six of them and 20 minutes win the trip."` (and under-counts by 1 during every subsequent boss fight).
- **Severity:** Medium. Obvious negative number in the pause screen on every trip's first boss.
- **Suggested fix:** Pass `R.BossCount` directly to `Few(...)` on `TripStop.cpp:229`.

---

### 14. [Medium — Misleading progress bar] `Around the world` route shows 8/8 (100% full) while still locked because there are 9 lands

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:575, 587-591`
- **How to trigger:** Visit 8 of the 9 lands in `data/trip_zones.csv` (`Park` is the 9th) and inspect `Around the world` on the Route page. `IsRouteOpen` requires all 9 lands, while `Routes()` hardcodes `"Drive through all eight lands"` and `C.Need = 8.f` while summing all 9 lands into `C.Now`.
- **Severity:** Medium. Confuses players with a 100%-full progress bar on a locked route.
- **Suggested fix:** Use `const TArray<FName> AllLands = TripTables::Lands(); C.Need = float(AllLands.Num());` and format `AllLands.Num()` in `C.How`.

---

### 15. [Medium — Stale state after reset] `FTripBook::Forget()` fails to reset `Running` and `Won`

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:231-236`
- **How to trigger:** Call `FTripBook::Get().Forget()` after any trip has populated `Running` or `Won`. `Earned()`, `Total(Count)`, `Best(Count)`, `NowOf(G)`, and `IsRouteOpen(...)` keep reporting the wiped trip's numbers and unlocked lands until a new trip starts.
- **Severity:** Medium. Phantom progress and earned money after resetting the book.
- **Suggested fix:** Add `Running.Reset(); Won = 0.f;` in `FTripBook::Forget()`.

---

### 16. [Medium — Merge artifact breaks shop prize icons] Duplicate unreachable `if` branches in `TripAlbum::TileOf` overwrite shop icons with nonexistent `shop-*` names

- **Where:** `Game/Source/WipeoutBuggy/TripAlbum.cpp:182-191`
- **How to trigger:** Inspect any `"In the shop: ..."` challenge on **Challenges**, **Almost there**, or **Reveal**. Lines 182–185 duplicate and shadow lines 187–191. Line 182 constructs nonexistent icon names (`"shop-" + FLootScreen::Icon(Name)`) instead of reading `R.Text("Icon")` from `trip_shop.csv` (line 187, unreachable), causing every shop-unlock prize to display a generic fallback star.
- **Severity:** Medium. Visible icon regression across three screens.
- **Suggested fix:** Remove lines 182–185 so lines 187–191 execute (preserving `T.Color = Sign::Hex(0x2E8B57)` on the `Ware` branch).

---

### 17. [Medium — Shared timer corruption] Dare rules `Air` and `Hops` share the same `GroundFor` counter

- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:211-221`
- **How to trigger:** Any trip with both `Air` and `Hops` active simultaneously (e.g. combined Weekly headlines or Detour + Luggage). Both mutate `GroundFor`, advancing it at 2x speed and resetting each other's timers.
- **Severity:** Medium. Corrupts rule timers when both rules coexist.
- **Suggested fix:** Add a separate `float HopFor = 0.f;` member for `Hops`.

---

### 18. [Medium — Input / navigation bugs] `Escape` on waiting screen leaves `bOpen` set; `F`/Gamepad `X` forgets `FirstRow = 0`; `Won` screen translates keys as `Menus` instead of `Results`

- **Where:**
  - `Game/Source/WipeoutBuggy/TripStop.cpp:60-65` (`Leave`) & `TripScreens.cpp:175`
  - `Game/Source/WipeoutBuggy/TripScreens.cpp:191` (`F` / `Gamepad_FaceButton_Left`)
  - `Game/Source/WipeoutBuggy/TripController.cpp:58` (`InputKey`)
- **How to trigger:**
  1. Press `Escape` / Gamepad `B` on the waiting screen: `Leave(Trip)` does not clear `bOpen = bWaiting = false;`.
  2. Scroll down on a filtered shelf and press `F` or Gamepad `X`: `Selected` resets to `0`, but `FirstRow` stays non-zero (unlike mouse click at `TripGarageLook.cpp:200`).
  3. Rebind Results keys and win a trip (`Trip->bAtFinish == true`, `Trip->IsOver() == false`): `TripController.cpp:58` only uses `EButtonGroup::Results` when `Trip->IsOver()`, so the Victory screen uses `EButtonGroup::Menus`.
- **Severity:** Medium.
- **Suggested fix:** Clear `bOpen = bWaiting = false;` in `Leave()`; add `FirstRow = 0;` on `TripScreens.cpp:191`; use `(Trip->IsOver() || Trip->bAtFinish)` on `TripController.cpp:58`.

---

### 19. [Medium — Stale world coordinates on resume] `TripDeals`, `TripCurios`, and `TripSecrets` restore pre-save world `(X, Y, Z)` coordinates even though the car respawns at `Land->Start()`

- **Where:** `Game/Source/WipeoutBuggy/TripDeals.cpp:634-636`, `Game/Source/WipeoutBuggy/TripCurios.cpp:758-762`, `Game/Source/WipeoutBuggy/TripSecrets.cpp:877,886-900`, `RoadTrip.cpp:115-116`
- **How to trigger:** Drive 1–2 km from the start of a stretch while an active roadside deal (`OfferSpot`), a `Curios` Omen spot (`OmenAt`), or a land secret (`Anchor`/`Points`) is active near the car; **Save and leave** and **Drive on**.
- **What happens:** `RoadTrip.cpp:115-116` places the car back at `Land->Start()` (near origin), while `TripDeals::Resume`, `TripCurios::Resume`, and `TripSecrets::Resume` restore the old absolute world coordinates kilometres away (and `TripDeals` does not re-project `OfferSpot.Z` onto `Trip.FloorAt`). Also, `TripSecrets::Resume` passes `bCountVisit = false` without adding `Zone` to `SeenThisTrip`, so the very next `Step` (`TripSecrets.cpp:578`) increments `Secret.Seen.<Zone>` by `+1` on every single save-and-resume (allowing Hint 3/3 to be farmed by pausing and resuming 3 times in one trip).
- **Severity:** Medium. Resumed deals/omens/secrets teleport far behind/away from the player, and secret hints can be farmed by save/reloading.
- **Suggested fix:** Store `OfferSpot`/`OmenAt` relative to the car (or re-anchor ahead of `Land->Start()` on resume), and in `TripSecrets::Resume` add `SeenThisTrip.Add(Zone);`.

---

### 20. [Medium — Performance & rendering] Garage first-paint exceeds 2 ms (up to 5.1 ms); `FTripBook::Save` double-reads disk; `TripLaps` calls `Book.Cars()` every HUD frame; `Lifts = 48` wraps on ultrawide

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:222-229, 365-387, 435`; `Game/Source/WipeoutBuggy/TripScreens.cpp:123-128, 259`; `Game/Source/WipeoutBuggy/TripGarageLook.cpp:23`; `Game/Source/WipeoutBuggy/TripLaps.cpp:626,662,721`
- **What happens:**
  1. `FTripBook::IsOpenAlways`, `HowToOpen`, and `GoalFor` linearly scan all ~403 `FTripGoalInfo` rows on every call.
  2. `FTripPages::Exists(Of)` (`TripScreens.cpp:126-127`) rebuilds `Tiles(0)` for all 6 extra pages on every frame inside `PaintTabs`, even though every `FTripExtra::Page` already checks non-empty data.
  3. `FTripPages::Paint` (`TripScreens.cpp:259`) builds `Tiles(Filter)` a second time right after `PaintTiles` already built it.
  4. `FTripBook::Save()` (`TripBook.cpp:222-229`) calls `File.Load(Found)` and then `Text()` calls `Loaded()`, performing two full disk reads + JSON parses on every `Save()` (including loops of `SetNote()`).
  5. `FTripLaps::BuildRecords` (`TripLaps.cpp:626`) calls `Book.Cars()` (CSV + `IsOpen` + `GoalFor` for all cars) every frame while the Lap Board or Lap Prize screen is shown.
  6. `TripGarageLook.cpp:23` caps `Lift[48]` at 48 springs, wrapping `k % 48` on `2560x1080` shelves with > 48 visible tiles.
- **Severity:** Medium. Causes 3–5 ms garage tab-switch spikes and unnecessary disk I/O.
- **Suggested fix:** Index `Infos` by `Opens` in `TripBook.cpp`'s `All()`; simplify `Exists(Of)` to `TilesOf(Of) != nullptr`; move `Seen` marking into `PaintTiles`; avoid the duplicate `Load` in `FTripBook::Save()`; cache `BuildRecords` on lap change; raise `Lifts` to `96`.

---

### 21. [Low — Minor defects & edge cases]

- **`TripMoney.cpp:41-42`:** If a boss dies before `FTripMoney::Step` captures `BossAt` (e.g. same-tick kill or resume), `BossAt` is `FVector::ZeroVector` and all 16 boss coins spawn at world origin `(0, 0, 0)`. Fall back to `Car` when `BossAt.IsNearlyZero()`.
- **`TripLadders.cpp:99-100, 164`:** `Borrowed` (`LadderLent.All`) and `Back seat` (`LadderRides.All`) store 1-based array indices into `Cars()` / `Drivers()` instead of `FName` keys (or string/hash), so inserting or reordering a car/driver in `trip_cars.csv` / `trip_drivers.csv` shifts existing players' saved picks to a different car/driver.
- **`TripBook.cpp:245-252` (`Meet(FName Goal)`):** F1/debug overload marks `Kind == "Money"` challenges `Done` without paying `Purse`/`Won` (unlike `Meet(const FTripGoalInfo&)` at line 340).
- **`TripShop.cpp:170-178` (`Refund`):** `Bought.Remove(P.Key)` also strips any free level added by `FTripBook::Gift(Key)` (currently F1-only) if the player also paid for at least one level of that item.
- **`TripAlbum.cpp:163` (`FHomePage::Line`):** Says `"and 8 of a kind always do"`, whereas `Least()` (`TripAlbum.cpp:117`) is `3` for Stunts and Rules (only `8` for Weapons, Effects, Souvenirs).
- **`TripSecrets.cpp:965`:** F1 action label hardcodes `"%d of 8 found"` even though `Park` was added (now 9 secrets; line 243 uses `All.Num()`).
- **`TripDares.cpp:80-86` (`Find`):** `static TMap<FName, TSharedPtr<FDare>> Made` caches generated Daily/Mix/Vacation dares forever without eviction or clearing in `Reload()`.
- **`TripVacation.cpp:609` (`Choose` -> `GiveUpStop`):** If `GiveUpStop` exhausts the last spare day and ends the tour (`EPhase::Over`) while in the mid-trip garage, clicking `"Unpack"` (`GoHome()`) and pressing `Escape` returns to the paused trip with `TripDares::Running()` still pointing at the ended Vacation stop.

### Guesses (not proven in play)

- **`TripDaily.cpp:42` (`FirstGuns`):** Reads `FGameData::Get().Table(TEXT("weapons"))` instead of `TripTable(TEXT("weapons"))` (compare `TripBook.cpp:492` and `TripDares.cpp:303`). If Road Trip adds weapons or changes `Ready` flags only in the trip weapons table, Daily/Weekly/Surprise starting weapons will diverge from the Road Trip weapon pool.
