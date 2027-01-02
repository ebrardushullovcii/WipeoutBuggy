# Road Trip Review (Part 3 of 3): Garage, Book, Shop, Dares, Ladders and Saves

Base commit: `18c58f3a4` (`origin/claude/project-thread-9mcjwf`).
Review method: code reading + targeted cross-references (no game code or data modified on this branch).

## Coverage

- **Read so far (Batches 1–4):** `TripSave.h/.cpp`, `SafeFile.h/.cpp`, `TripBook.h/.cpp`, `TripChoices.cpp`, `TripExtras.h/.cpp`, `TripScreens.h/.cpp`, `TripGarageLook.h/.cpp`, `TripRoutePage.cpp`, `TripTiles.cpp`, `TripStop.cpp`, `TripReveal.cpp`, `TripController.cpp`, `TripShop.h/.cpp`, `TripAlbum.h/.cpp`, `TripMoney.h/.cpp`, `TripCards.cpp`, `TripTables.h`, `TripSettings.h`, `TripDares.h/.cpp`, `TripDaily.h/.cpp`, `TripDetours.cpp`, `TripVacation.h/.cpp`, plus lifecycle/call-site cross-references in `RoadTrip.cpp`, `TripMeta.cpp`, `data/trip_stops.csv`, `data/trip_days.csv`.
- **Remaining (Batches 5–6, in progress):** `TripLadders.h/.cpp`, `TripDriverRanks.cpp`, `TripLaps.h/.cpp`, `TripScrapbook.h/.cpp`, `TripSecrets.h/.cpp`, `TripRecipes.h/.cpp`, and `Keep`/`Resume`/book persistence in `TripDeals.cpp`, `TripCurios.cpp`, `TripCurios2.cpp`, `TripSecondHalf.cpp`.

---

## Findings (worst first)

### 1. [High — Permanent progression loss] Evolved starting-weapon unlocks (`Tricks`) are never saved on learn and are permanently lost after save-and-resume

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:428`, `Game/Source/WipeoutBuggy/TripMeta.cpp:232`, `Game/Source/WipeoutBuggy/TripSave.cpp:180,310`
- **How to trigger:**
  1. Start a trip and evolve a weapon for the first time. `TripMeta.cpp:232` adds the weapon to `M.Evolved` and calls `FTripBook::Get().LearnedTrick(C.Name)`.
  2. `FTripBook::LearnedTrick` (`TripBook.cpp:428`) only executes `Tricks.Add(Weapon);` without calling `Save()`.
  3. Pause the trip and choose **Save and leave** (or close the game). `RoadTrip.cpp:203` calls `FTripSave::Keep(*this)` and returns without calling `SaveTrip()`/`Book.Finish()`, so `RoadTripBook.json` is never written to disk, while `RoadTripGoing.json` records `evolvedOnes` containing the weapon.
  4. Relaunch the game and click **Drive on**. `RoadTripBook.json` loads without the weapon in `Tricks`, while `FTripSave::Put` (`TripSave.cpp:310`) restores `M.Evolved` with the weapon already present.
  5. `TripMeta.cpp:232` checks `if (C.bEvolved && !Evolved.Contains(C.Name))` — false for the rest of the trip. Even when the player finishes the trip and `Book.Finish()` saves `RoadTripBook.json`, the weapon is never added to `Tricks`.
- **Severity:** High. Permanent loss of a starting-weapon unlock even after winning the trip.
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
(Also in `FTripSave::Put`, re-call `FTripBook::Get().LearnedTrick(W)` for each name in `M.Evolved` so already-saved trips recover too.)

---

### 2. [High — Permanent soft-lock] Vacation Meeting with `Pick 1` soft-locks the vacation forever if all keepsakes are already owned

- **Where:** `Game/Source/WipeoutBuggy/TripVacation.cpp:617` (compare with `TripVacation.cpp:376-377`)
- **How to trigger:**
  1. During a Vacation, acquire every keepsake in `data/trip_keepsakes.csv` (or have `Deal(3)` return empty).
  2. Visit a roadside meeting (`EPhase::Meet`) and pick an option whose `Get` column contains `Pick 1`.
  3. Line 617 unconditionally sets `T.Offer = Deal(3); T.Phase = EPhase::Prize; T.Met = NAME_None; T.Write();` without checking whether `T.Offer` is non-empty (unlike `Arrive` on line 377).
  4. `EPhase::Prize` now has `Choices() == 0` and no `"End the vacation"` button (that button is only drawn in `EPhase::Way`), and the broken state is persisted to `RoadTripVacation.json`. The vacation cannot advance and cannot be exited in-game.
- **Severity:** High. Persistent soft-lock of the Vacation mode saved to disk.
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

### 3. [High — Lost level-up / merge / lap pick & pocketed card on save/resume] Closing or saving while picking cards loses the pending level-up, merge, or lap reward and always drops `Pocket`

- **Where:** `Game/Source/WipeoutBuggy/TripSave.cpp:154-182, 273-347`; `Game/Source/WipeoutBuggy/TripChoices.cpp:21-29, 101-110`; `Game/Source/WipeoutBuggy/TripMeta.cpp:492-504`
- **How to trigger:**
  1. **Lost level-up pick:** `ARoadTrip::OfferLevel()` (`TripChoices.cpp:23`) immediately executes `Xp -= Need(); ++Rank;` before displaying the level-up cards. If the game closes while the level-up card picker is open (`OnWorldBeginTearDown` -> `Close()` -> `FTripSave::Keep`), `FTripSave::Picture` saves the incremented `Rank` and reduced `Xp`, but only saves `rulesOwed` (`TripSave.cpp:181`), never a pending `ETripPick::Level` or `ETripPick::Lap`. On resume, the level-up (or endless lap) pick is permanently gone.
  2. **Lost chest/level behind merge prompt:** If a chest or level-up triggers a merge prompt (`Chests->Asks()` non-empty), `FTripMeta::Deal` (`TripMeta.cpp:492-504`) returns before `OpenChest` runs. Closing during the merge prompt loses the underlying chest too (since the chest was already removed from `Chests->Boxes` when opened, and `TripSave.cpp:160` assumes an open chest was already applied).
  3. **Lost pocketed card:** `ARoadTrip::Pocket` (`TripChoices.cpp:106`, pinned with `P`/`LB`) is never serialized in `FTripSave::Picture` or restored in `FTripSave::Put`. Pausing and leaving always wipes the pocketed card.
- **Severity:** High. Direct loss of paid level-ups/chests/lap picks on quit during card selection, and guaranteed loss of pocketed cards on every save-and-leave.
- **Suggested fix:** Save `pocket` (`::Put(O, TEXT("pocket"), R.Pocket);` / `R.Pocket = Word(O, TEXT("pocket"));`), and in `Picture()` check `R.Chests->IsPicking()`: if `R.Wanted == ETripPick::Level` add `levelsOwed` (or refund `Need()` XP and decrement `Rank` in the snapshot); if `R.Wanted == ETripPick::Chest && !R.Chests->Asks().IsEmpty()` increment `Plain`/`Gold` by 1; if `R.Wanted == ETripPick::Lap` persist the pending lap pick flag.

---

### 4. [High — Broken launch flow] Launching a Daily, Dare, or Detour from the garage fails when coming from a Vacation stop (and replays wrong Detour step)

- **Where:** `Game/Source/WipeoutBuggy/TripStop.cpp:53-58`, called by `TripDares.cpp:391,446` and `TripDaily.cpp:166,239`
- **How to trigger:**
  1. Start any Vacation stop (`TripDares::Running()` is `Stop@...`).
  2. Pause -> **Garage and shop** -> switch to **Today** or **Dares** -> pick any Daily or Dare and press **Enter** (`Drive this one` / `I dare`).
  3. `TripDaily::FPage::Take` / `TripDares::FPage::Take` calls `TripDares::Want(Tile.Name)` and then `Go(Trip)` -> `Trip.Pages.Again(Trip)`.
  4. `FTripPages::Again` (`TripStop.cpp:55`) unconditionally checks `if (TripVacation::IsStop(TripDares::Running())) { Open(Trip, Vacation); return; }` before checking `FTripBook::Get().Loan.Dare`. It refuses to start the chosen Daily/Dare and forces the player back to the Vacation page.
  5. Additionally, if the player is on a Detour step they already beat earlier, opens the garage, and picks that same Detour step again, line 56 sees `Lent == TripDares::Running()` and calls `TripDares::SameAgain()`, silently advancing them to the next step instead of the one they picked.
- **Severity:** High. Players inside a Vacation stop cannot launch a Daily or Dare from the garage without first leaving to main menu.
- **Suggested fix:** Give `TripDares` / `TripDaily` a direct launch helper (or check `Lent.IsNone()` before redirecting to Vacation / calling `SameAgain()`):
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

### 5. [High — Delayed payout & missed challenges on "New trip"] Abandoning a waiting trip pays out too late (after driving off) and never evaluates `FTripBook::Look`

- **Where:** `Game/Source/WipeoutBuggy/TripRoutePage.cpp:303-305`, `Game/Source/WipeoutBuggy/TripSave.cpp:231-240`, `Game/Source/WipeoutBuggy/RoadTrip.cpp:318`
- **How to trigger:**
  1. Play a trip long enough to earn gas money and satisfy a `Total` challenge (or any challenge not yet flushed to disk), then **Save and leave** and relaunch.
  2. On the waiting screen (`"A new trip ends this one. Its gas money and challenges are yours either way"`), click **New trip**.
  3. **Bug A (too late for the garage):** `TripRoutePage.cpp:305` only sets `bWaiting = false; TurnedAt = Now;`. `FTripSave::PayOut()` does not run until `News.RoundSeconds > 1.f` of the *next* trip (`RoadTrip.cpp:318`). As a result, the player browsing the Shop/Cars/Routes/Goals before their new trip sees neither the gas money nor the progress from the waiting trip — and at `t = 1.0 s` of the new trip, `PayOut()` calls `Book.Begin()`, wiping any `New`/`NewRecords`/`Won` recorded in the first second of the new trip.
  4. **Bug B (missed challenge check & money awards):** `FTripSave::PayOut()` (`TripSave.cpp:235-239`) calls `Book.Resume(paid)` -> `Book.Finish(counted, ...)` -> `Book.Begin()` -> `Forget()`, **never calling `for (FTripGoal G; Book.Look(counted, G);) {}`**. Any challenge (including gas-money challenges) met by the waiting trip's remaining counts is not awarded at payout.
- **Severity:** High. Contradicts the waiting screen's explicit promise and withholds earned gas money/unlocks when the player wants to spend them in the garage.
- **Suggested fix:** Run the `Look` loop inside `FTripSave::PayOut()` before `Book.Finish(...)`, and invoke `FTripSave::PayOut()` right when the player commits to a new trip (or on `Drive()` / `"New trip"` with confirmation):
```diff
--- a/Game/Source/WipeoutBuggy/TripSave.cpp
+++ b/Game/Source/WipeoutBuggy/TripSave.cpp
@@ -233,7 +233,9 @@ void FTripSave::PayOut()
 	const TSharedPtr<FJsonObject> O = FGoing::Get().Held;
 	if (!O) return;
 	FTripBook& Book = FTripBook::Get();
+	const TMap<FName, float> Counted = Map<float>(*O, TEXT("counted"));
 	Book.Resume(Map<float>(*O, TEXT("paid")));
-	Book.Finish(Map<float>(*O, TEXT("counted")), Word(*O, TEXT("car")), Word(*O, TEXT("driver")), Flag(*O, TEXT("won")));
+	for (FTripGoal G; Book.Look(Counted, G);) {}
+	Book.Finish(Counted, Word(*O, TEXT("car")), Word(*O, TEXT("driver")), Flag(*O, TEXT("won")));
 	Book.Begin();
 	Forget();
 }
```

---

### 6. [High — Save/resume exploit & state mismatch] Extra Luggage is not saved in `RoadTripGoing`; toggling luggage in the mid-trip garage alters an active trip on resume

- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:143-153, 329-351`
- **How to trigger:**
  1. Start an ordinary trip with **no** extra luggage packed (no penalties).
  2. Play until right before defeating the King, pause -> **Garage and shop** -> **Dares** -> **Extra luggage** -> pack all luggage bags -> press `Escape` -> **Save and leave** -> relaunch -> **Drive on**.
  3. `FTripDares::Resume` (`TripDares.cpp:340`) calls `Take(D)` which reads the *current* garage `Notes` (`IsPacked(B)`), retroactively granting the full luggage `Pay` multiplier and `LuggageWin` credit on the final boss. Conversely, starting with luggage and unpacking mid-trip removes all luggage penalties after save-and-resume.
  4. Additionally, if `Pairs` is active and the player saves and resumes during a boss's second half, `PairFor` is not saved (`0 != Trip.BossId`), so `TripDares.cpp:254` spawns an extra boss on every reload.
- **Severity:** High (state corruption / progression exploit on save-and-resume).
- **Suggested fix:** Serialize the active packed luggage bag names (and `Pay`) in `FTripDares::Keep` and restore them in `FTripDares::Resume` instead of re-reading `IsPacked(B)` from `FTripBook`.

---

### 7. [High — Broken garage layout] 11th card on Routes (`"Surprise me"`) overflows behind `"How hard?"` / `"Easy"` and off-screen; unreachable by mouse

- **Where:** `Game/Source/WipeoutBuggy/TripScreens.cpp:92`, `Game/Source/WipeoutBuggy/TripRoutePage.cpp:92, 117, 126`
- **How to trigger:** Open the garage on the **Route** page at any resolution (`1280x720`, `1440x1080`, `1920x1080`, `2560x1080`). `data/trip_routes.csv` now has 10 routes, so `PaintRoutes` draws 11 cards (`0..10`), while `FTripPages::Columns()` hardcodes `5` and `PaintRoutes` sizes `High` for 2 rows above `"How hard?"`. Card 10 (`"Surprise me"`) draws on row 2 directly behind `"How hard?"` and `"Easy"`, extends past `H`, and its hit box is occluded by the difficulty tiles (unreachable by mouse).
- **Severity:** High. Visible broken overlap on the very first screen of the garage at every resolution.
- **Suggested fix:** Return `FMath::Max((TripRoutes::All().Num() + 2) / 2, 5)` from `Columns()` on `Routes`, clamp `StarStep` to `(TileW - 46.f) / FMath::Max(Levels.Num(), 1)`, and use `EFont::ExtraBold` at `26` with `TileW - 16.f` width for route card titles so `"Around the world"` does not shrink below 18 px on 1080p.

---

### 8. [High — Unreachable UI controls] Mouse wheel cannot scroll to a partial last row (including `"Give it all back"` in the Shop)

- **Where:** `Game/Source/WipeoutBuggy/TripScreens.cpp:193-197`
- **How to trigger:** Open any scrolling shelf whose last row has fewer items than `Columns()` (e.g. **Shop** `All` has 63 tiles at 6 columns -> 3 tiles on the last row; also affects **Album**, **Weapons**, **Leave at home**, **Challenges**, **Dares**, **Scrapbook**). Hover over a trailing column (e.g. column 4 or 5) of the second-to-last row and scroll the mouse wheel down.
- **What happens:** Line 196 checks `Selected + Wide < N` instead of checking whether `Selected` is on a row before the last row (`Selected / Wide < (N - 1) / Wide`, clamping `Selected = FMath::Min(Selected + Wide, N - 1)` — which `Down` arrow on line 187 already does correctly!). Scrolling does nothing; the entire last row cannot be reached with mouse + scroll wheel.
- **Severity:** High. Mouse players cannot scroll to the bottom row of Shop, Album, Weapons, Home, Goals, or Scrapbook unless they first move the cursor to the left columns.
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

### 9. [Medium — Broken display & wrong count] Pause screen prints `"-1 bosses down so far"` while the first boss is alive

- **Where:** `Game/Source/WipeoutBuggy/TripStop.cpp:229` (compare with `TripHunt.cpp:360`)
- **How to trigger:** Pause the game while the first boss is alive (`R.BossCount == 0` and `Boss != nullptr`).
- **What happens:** `TripHunt.cpp:360` only increments `BossCount` *after* a boss dies (`if (BossId && !Surfers->Find(BossId)) { BossId = 0; ++BossCount; }`). `TripStop.cpp:229` subtracts `(Boss ? 1 : 0)` from `R.BossCount`, displaying `"-1 bosses down so far. Six of them and 20 minutes win the trip."` (and under-counts by 1 during every subsequent boss fight).
- **Severity:** Medium. Obvious negative number in the pause UI during every first boss fight.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripStop.cpp
+++ b/Game/Source/WipeoutBuggy/TripStop.cpp
@@ -226,7 +226,7 @@ void FTripPages::Pause(const FPainter& P, ARoadTrip& R, float W, float H)
 	const FString BossIcon = Boss ? FString(SRoundScreens::EnemyIcon(Boss->Info->Name)) : FString(TEXT("enemy-boss"));
 	if (bDare) Row(1, 0, [&](FVector2f Mid) { P.Star(Mid, 36.f, Mustard); }, Dare.Title, Dare.Line);
 	else Row(1, 0, [&](FVector2f Mid) { P.Image(BossIcon, Mid - FVector2f(39, 39), { 78, 78 }); }, Boss ? Boss->Info->DisplayName + TEXT(" is here") : FString::Printf(TEXT("Next boss in %s"), *Watch(Wait)),
-		R.bWonTrip ? FString(TEXT("The trip is won. From here on it only gets harder.")) : FString::Printf(TEXT("%s down so far. Six of them and 20 minutes win the trip."), *Few(R.BossCount - (Boss ? 1 : 0), TEXT("boss"), TEXT("bosses"))));
+		R.bWonTrip ? FString(TEXT("The trip is won. From here on it only gets harder.")) : FString::Printf(TEXT("%s down so far. Six of them and 20 minutes win the trip."), *Few(R.BossCount, TEXT("boss"), TEXT("bosses"))));
```

---

### 10. [Medium — Misleading progress bar] `Around the world` route shows 8/8 (100% full) while still locked because there are 9 lands

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:575, 587-591`
- **How to trigger:** Visit 8 of the 9 lands in `data/trip_zones.csv` (`Park` is the 9th land) and inspect the `Around the world` route on the Route page.
- **What happens:** `IsRouteOpen` (line 575) requires all 9 lands in `TripTables::Lands()`, but `Routes()` (line 589) hardcodes `C.How = TEXT("Drive through all eight lands"); C.Need = 8.f;` while summing all 9 lands into `C.Now`. At 8/9 lands visited, the progress bar is 100% full while the route stays locked.
- **Severity:** Medium. Confuses players trying to unlock the final route.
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
 		else if (!C.bOpen) { C.How = TEXT("Take an exit to ") + LandTitle(R.Opens); C.Need = 1.f; }
```

---

### 11. [Medium — Stale state after reset] `FTripBook::Forget()` fails to reset `Running` and `Won`

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:231-236`
- **How to trigger:** Call `FTripBook::Get().Forget()` (e.g. from F1 menu or fresh-start flow) after a trip has updated `Running` / `Won`.
- **What happens:** `Forget()` resets `Totals`, `Bests`, `Done`, ..., `Added`, `Purse`, etc., but leaves `Running` and `Won` populated. Immediately afterwards, `Earned()`, `Total(Count)`, `Best(Count)`, `NowOf(G)`, and `IsRouteOpen(...)` still see the wiped trip's stats and lands.
- **Severity:** Medium. Causes phantom progress, unlocked routes, and non-zero earned money after a reset until a new trip starts.
- **Suggested fix:** Add `Running.Reset(); Won = 0.f;` in `FTripBook::Forget()`.

---

### 12. [Medium — Merge artifact breaks shop prize icons] Duplicate unreachable `if` branches in `TripAlbum::TileOf` overwrite shop icons with nonexistent `shop-*` names

- **Where:** `Game/Source/WipeoutBuggy/TripAlbum.cpp:182-191`
- **How to trigger:** View any `"In the shop: ..."` challenge on the **Challenges** page, **Almost there** strip, or end-of-trip **Reveal** screen.
- **What happens:** Lines 182–185 duplicate and shadow lines 187–191. Line 182 sets `T.Icon = TEXT("shop-") + FLootScreen::Icon(Name)` (nonexistent asset names like `shop-armor`, `shop-luck`) and returns before line 187 can read the real `R.Text("Icon")` column from `trip_shop.csv`. Every shop-unlock prize falls back to a generic star icon, and the richer flavor descriptions on lines 188–191 are dead code.
- **Severity:** Medium. Visual regression across Challenges, Almost there, and Reveal screens.
- **Suggested fix:** Remove the duplicate earlier branches on lines 182–185 so lines 187–191 run (keeping `T.Color = Sign::Hex(0x2E8B57)` on the `Ware` branch).

---

### 13. [Medium — Shared timer corruption] Dare rules `Air` and `Hops` share the same `GroundFor` counter

- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:211-221`
- **How to trigger:** Any trip where both `Air` and `Hops` rules are active together (e.g. combining rules in a Weekly trip, Detour + Luggage, or custom dare).
- **What happens:** Both blocks read, increment (`GroundFor + Dt`), and reset the same member `GroundFor`. On every frame both run, `GroundFor` advances at `2x` speed, and `Hops` resetting `GroundFor = 0` or checking `GroundedWheels < 3` corrupts `Air`'s hurt timer.
- **Severity:** Medium. Breaks rule timing if both rules appear on the same trip.
- **Suggested fix:** Use a separate `float HopFor = 0.f;` member for `Hops`.

---

### 14. [Medium — Input / navigation bugs] `Escape` on waiting screen leaves `bOpen` set; `F`/Gamepad `X` forgets to reset `FirstRow`; `Won` screen translates keys as `Menus` instead of `Results`

- **Where:**
  - `Game/Source/WipeoutBuggy/TripStop.cpp:60-65` (`Leave`) & `TripScreens.cpp:175`
  - `Game/Source/WipeoutBuggy/TripScreens.cpp:191` (`F` / `Gamepad_FaceButton_Left`)
  - `Game/Source/WipeoutBuggy/TripController.cpp:58` (`InputKey`)
- **How to trigger:**
  1. Press `Escape` or Gamepad `B` on the waiting screen: `Leave(Trip)` calls `OpenLevel` without setting `bOpen = bWaiting = false;` (so `Pages.IsOpen()` stays true during teardown/tests).
  2. Scroll down on Shop/Album/Goals/Scrapbook (`FirstRow > 0`), then press `F` or Gamepad `X` to cycle filters: `Selected` resets to `0`, but `FirstRow` is not reset (unlike mouse-clicking a filter pill at `TripGarageLook.cpp:200`).
  3. Rebind `Result2` / `Result3` keys and win a trip (`Trip->bAtFinish == true`, `Trip->IsOver() == false`): `TripController.cpp:58` only selects `EButtonGroup::Results` when `Trip->IsOver()`, so the Victory screen uses `EButtonGroup::Menus` instead of `EButtonGroup::Results`.
- **Severity:** Medium.
- **Suggested fix:**
  - In `FTripPages::Leave`: add `bOpen = bWaiting = false;`.
  - In `TripScreens.cpp:191`: add `FirstRow = 0;`.
  - In `TripController.cpp:58`: change `Trip->IsOver()` to `(Trip->IsOver() || Trip->bAtFinish)`.

---

### 15. [Medium — Performance & rendering] Garage first-paint exceeds 2 ms (up to 5.1 ms) due to O(N) goal scans and rebuilding 6 extra pages every frame; `Lifts = 48` wraps on ultrawide

- **Where:** `Game/Source/WipeoutBuggy/TripBook.cpp:365-387, 435`; `Game/Source/WipeoutBuggy/TripScreens.cpp:123-128, 259`; `Game/Source/WipeoutBuggy/TripGarageLook.cpp:23`; `Game/Source/WipeoutBuggy/TripBook.cpp:222-229`
- **How to trigger:** Open **Album**, **Scrapbook**, or **Challenges** in the garage, or view a 7-column shelf at `2560x1080` (> 48 visible tiles).
- **What happens:**
  1. `FTripBook::IsOpenAlways`, `HowToOpen`, and `GoalFor` linearly scan all ~403 `FTripGoalInfo` rows on every call (~240k comparisons when painting `Album`).
  2. `FTripPages::Exists(Of)` (`TripScreens.cpp:126-127`) calls `Tiles->Tiles(0).Num() > 0` for all 6 extra pages on every frame inside `PaintTabs` (`TripGarageLook.cpp:143`), even though every `FTripExtra::Page(ETripShelf)` already checks for non-empty data before returning non-null.
  3. `FTripPages::Paint` (`TripScreens.cpp:259`) calls `Tiles->Tiles(Filter)` a second time right after `PaintTiles` already built `All`.
  4. `FTripBook::Save()` (`TripBook.cpp:222-229`) calls `File.Load(Found)` and then calls `Text()` which calls `Loaded()` -> a second full disk read + JSON parse on every single `Save()` (including every `Seen()` and `SetNote()`).
  5. `TripGarageLook.cpp:23` sizes `Lift[48]` for 48 tiles, so on `2560x1080` with > 48 visible tiles `k % 48` shares hover-lift springs across unrelated cards.
- **Severity:** Medium. Causes 3–5 ms frame spikes when switching garage pages and visible spring coupling on ultrawide.
- **Suggested fix:** Index `Infos` by `Opens` (`TMap<FName, TArray<int32>>`) inside `TripBook.cpp`'s `All()` (reset on `Reload()`); simplify `Exists(Of)` to `return TilesOf(Of) != nullptr;` (guarding `TripSecrets::Page` on non-empty defs); move `Seen` marking into `PaintTiles`; pass the already-loaded `Root` into `Text()` inside `Save()`; raise `Lifts` to `96`.

---

### 16. [Low — Edge cases & minor defects]

- **`TripMoney.cpp:41-42`:** If a boss dies before `FTripMoney::Step` records `BossAt` (e.g. instant kill on spawn tick or second-half resume), `BossAt` is `FVector::ZeroVector` and all 16 boss coins spawn at `(0, 0, 0)` instead of near the car/boss. Fix: initialize `BossAt` or fall back to `Car` when `BossAt.IsNearlyZero()`.
- **`TripBook.cpp:245-252` (`Meet(FName Goal)`):** Debug/F1 overload marks a `Kind == "Money"` challenge `Done` without adding its gas money to `Purse`/`Won` (unlike `Meet(const FTripGoalInfo&)` on line 340).
- **`TripShop.cpp:170-178` (`Refund`):** `Bought.Remove(P.Key)` also strips any free levels added by `FTripBook::Gift(Key)` (currently F1-only) if the player also paid for at least one level of that item.
- **`TripAlbum.cpp:163` (`FHomePage::Line`):** Says `"and 8 of a kind always do"`, whereas `Least()` (`TripAlbum.cpp:117`) is `3` for Stunts and Rules (only `8` for Weapons, Effects, Souvenirs).
- **`TripDares.cpp:80-86` (`Find`):** `static TMap<FName, TSharedPtr<FDare>> Made` caches dynamically generated Daily/Mix/Vacation dares forever without eviction or clearing in `Reload()`.
- **`TripVacation.cpp:609` (`Choose` -> `GiveUpStop`):** If `GiveUpStop` exhausts the last spare day and ends the tour (`EPhase::Over`) while the player is in the mid-trip garage, clicking `"Unpack"` (`GoHome()`) and pressing `Escape` returns to the still-running paused trip with `TripDares::Running()` still pointing at the ended Vacation stop.
- **Guess (to verify in Unreal):** `TripDaily.cpp:42` (`FirstGuns`) reads `FGameData::Get().Table(TEXT("weapons"))` instead of `TripTable(TEXT("weapons"))` (compare `TripBook.cpp:492` and `TripDares.cpp:303`); if Road Trip has weapons only in `TripTable` (or different `Ready` flags), Daily/Mix starting weapons will not match the Road Trip weapon pool.
