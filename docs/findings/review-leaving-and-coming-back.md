# Leaving and Coming Back Review (`f417623b9`)

**Commit reviewed:** `origin/claude/project-thread-4cjhg6` at `f417623b9`  
**Method:** Code reading only (no game code/data edited; no builds or harness runs).  
**Deduplication:** Findings already reported in `origin/vm/review-*`, `origin/vm/check-*`, and `origin/trip-jobs/4-10-windows-by-reading` (including `review-886-achievements-cloud-saves.md`, `review-887-race-club.md`, `review-889-race-with-friends.md`, `review-890-passport.md`, `review-tide-menus.md`, `review-tide-rules-and-saves.md`, `review-tide-islands.md`, `review-trip-garage-and-saves.md`, `review-trip-bosses-and-lands.md`, `review-trip-weapons-and-merges.md`, `trip-4-10-windows-by-reading.md`, and `save-and-continue.md`) are intentionally omitted.

**What was read:**
- **Shared lifecycle, input & saves:** `SaveWriter.cpp`, `SafeFile.cpp` (top), `Profile.cpp` (save/destroy/payouts), `PhoneApp.cpp` (`FRaceResume`, `FPhoneApp`), `WorldOff.cpp`, `HeldKeys.h/.cpp`, `PcComfortPage.cpp`, `SoundBoard.cpp`, `EngineSound.cpp`, `MenuWay.cpp`, `GameSettings.cpp` (unfocused volume).
- **Main mode (Wipeout):** `RoundController.cpp`, `MenuScreens.cpp`, `MenuPhone.cpp`, `MenuContinue.cpp`, `MenuResults.cpp`, `RoundSave.cpp` (lifecycle/write/finish/cash-in/picture), `RoundGame.cpp` (`Restart`, tick/pause), `DamFinale.cpp`, `FinaleEnd.cpp`, `Endless.cpp`.
- **Races & Race Club:** `RaceController.cpp`, `RaceGameMode.cpp`, `RaceDirector.cpp` (`Restart`, `EndPlay`), `RaceClubDirector.cpp`, `RaceClub.cpp` (cup/retry/prize), `RaceFlight.cpp`, `RaceSound.cpp`, `RaceScreens.cpp` (pause), `RaceSettings.cpp` (open/close/input), `DrainFlood.cpp`.
- **Tower Defense:** `TideBoard.cpp`, `TideWorld.cpp`, `TideWheel.cpp`, `TideRaceShow.cpp`, `TideRaceWorld.cpp`, `TideWeekShow.cpp`, `TidePages.cpp`, `TideShelf.cpp`, `TideClub.cpp`, `TideCurses.cpp`, `TideSound.cpp`, `MenuTide.cpp` (audio/destructor).
- **Road Trip (Survival):** `RoadTrip.cpp`, `TripController.cpp`, `TripSave.cpp`, `TripScreens.cpp`, `TripGarageLook.cpp`, `TripStop.cpp`, `TripChoices.cpp`, `TripMeta.cpp`, `TripRoute.cpp`, `TripBook.cpp`, `TripSound.cpp`, `TripHud.cpp`, `TripMoments.cpp`, `TripExtras.cpp`, `TripDares.cpp`, `TripDaily.cpp`, `TripDeals.cpp`, `TripVacation.cpp`, `TripLaps.cpp`, `TripSecrets.cpp`, `TripCurios.cpp`, `TripCurios2.cpp`, `TripLadders.cpp`.

**What was not read in full:**
- `MapActors.cpp` / `ADriveMap::Travel` internals, `Tutorial.cpp` / `FirstHour.cpp` mid-tutorial edge cases, `BuggyPawn.cpp` full body beyond audio/`EndPlay`/`SetBlur`, `Items.cpp` full body, `Surprises.cpp` / `MapTricks.cpp` / `MovingWater.cpp`, `TideMakerShow.cpp` full editor lifecycle, `TripScrapbook.cpp` / `TripRecipes.cpp` full bodies, `TripDetours.cpp`, and `TideRace.cpp`.

---

## Findings (worst first)

### 1. [Critical — Tower Defense] Tower Defense never pauses on Alt+Tab, window loss, iOS background, laptop sleep, or gamepad disconnect; driving keys stick held down; iOS backgrounding skips TD save and music ignores `MusicScale()`

- **Where:**
  - `Game/Source/WipeoutBuggy/RoundController.cpp:124-156` (`ReleaseControls`, `PauseForPad`, `PauseForWindow`)
  - `Game/Source/WipeoutBuggy/MenuResults.cpp:31-35` (`SMenuScreens::PauseGame`)
  - `Game/Source/WipeoutBuggy/MenuPhone.cpp:143-169` (`SMenuScreens::PhoneSaves`, `PhoneLeaves`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:536-560` (`FTideBoard::Update`)
  - `Game/Source/WipeoutBuggy/TideWheel.cpp:45-66` (`FTideBoard::Drive`)
  - `Game/Source/WipeoutBuggy/MenuTide.cpp:141` (`FTideBoard::Band`)
- **What is wrong:**
  Tower Defense runs inside `SMenuScreens` with `Page == EMenu::Defense`, which means `Menus->IsOpen()` is always `true`. Every focus-loss, sleep, pad-disconnect, and iOS-background guard assumes `Menus->IsOpen()` implies a static menu:
  1. `ARoundController::PauseForWindow()` (`RoundController.cpp:152`) exits immediately at `if (!Menus || Menus->IsOpen()) return;` without pausing `Defense` (`Defense->bPaused = true`).
  2. `ARoundController::PauseForPad()` (`RoundController.cpp:146`) calls `Menus->PauseGame(true)`, which immediately returns at `MenuResults.cpp:33` (`if (IsOpen() || !Round || Round->IsOver()) return;`).
  3. `ARoundController::ReleaseControls()` (`RoundController.cpp:124-140`) calls `Menus->MouseUp()`, `Car->ForgetKeys()`, and `FlushPressedKeys()`, but never clears `Defense->Pressed`. When the player Alt-Tabs while driving (`bWheel == true` or during a TD race), the OS sends `IE_Released` to the other window, so throttle/steer/boost keys stay permanently stuck in `FTideBoard::Pressed` (`TideWheel.cpp:48`).
  4. `FTideBoard::Update()` (`TideBoard.cpp:536-560`) ticks unconditionally without checking `WindowAway()`, so waves, bosses, and island races keep running and destroy the tank while Alt-Tabbed, backgrounded on iOS, woken from laptop sleep, or after a gamepad disconnects.
  5. On iOS, `SMenuScreens::PhoneSaves()` (`MenuPhone.cpp:143-154`) saves `UProfile` and Wipeout's `KeepForLater()`, but never calls `Defense->Keep()` (dropping between-wave state that doesn't auto-save, such as `Aim()` targeting changes or hero moves) and `FTideBoard::Band()` (`MenuTide.cpp:141`) omits `FPhoneApp::MusicScale()` (unlike `MenuScreens.cpp:196` and `SoundBoard.cpp:720`), so TD battle music plays over the user's own iOS audio.
- **How to trigger:**
  1. Start any Tower Defense island and launch Wave 1 (optionally switch to driving mode with `B` and hold `W`).
  2. Alt+Tab to another window (or disconnect the gamepad, or switch apps on iOS).
  3. Wait 10 seconds and return: the wave continued running unpaused (surfers leaked into the tank), and if you were driving, `W` remains stuck held down until pressed and released again.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RoundController.cpp
+++ b/Game/Source/WipeoutBuggy/RoundController.cpp
@@ -132,7 +132,7 @@ void ARoundController::ReleaseControls()
 	Touched.Reset(); BuildFingers.Reset(); PageFinger = INDEX_NONE;
 	if (Touch) Touch->LetGo();
 	DragType = NAME_None;
-	if (Menus) Menus->MouseUp();
+	if (Menus) { Menus->MouseUp(); Menus->ReleaseDefense(); }
 	if (Panel) Panel->ReleaseHeld();
 	if (Round && Round->Items()) Round->Items()->Cancel();
 	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
@@ -143,13 +143,14 @@ void ARoundController::PauseForPad()
 {
 	ReleaseControls();
 	if (Fingers::Has() && !FPhoneApp::HasPad()) { bPadNow = false; Fingers::Note(false); }
-	if (Menus) Menus->PauseGame(true);
+	if (Menus) { Menus->PauseDefense(); Menus->PauseGame(true); }
 }
 
 void ARoundController::PauseForWindow(const TCHAR* Why)
 {
 	ReleaseControls();
+	if (Menus && Menus->PauseDefense()) { UE_LOG(LogTemp, Display, TEXT("Tower defense paused: the window %s"), Why); return; }
 	if (!Menus || Menus->IsOpen()) return;
 	Menus->PauseGame();
 	// The PC's tests of Alt+Tab look for this line.
--- a/Game/Source/WipeoutBuggy/MenuPhone.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPhone.cpp
@@ -149,6 +149,7 @@ void SMenuScreens::PhoneSaves()
 		PayResult();
 	}
 	Me().Keep();
+	if (Page == EMenu::Defense && Defense) Defense->Keep();
 	if (!Round->IsOver() && !Round->FromMoment()) KeepForLater();
 	FTankHats::RetrySave();
 }
--- a/Game/Source/WipeoutBuggy/MenuTide.cpp
+++ b/Game/Source/WipeoutBuggy/MenuTide.cpp
@@ -138,7 +138,7 @@ void FTideBoard::Band()
 		if (!Band_[I])
 			if (USoundWave* S = Tone(I ? FMapMusic::Layer(Piece_, I - 1) : FModeMusic::Tune(FModeMusic::ETune::TideBuild)))
 				if (UAudioComponent* C = UGameplayStatics::SpawnSound2D(World, S, .0001f, 1.f, 0.f, nullptr, true, false)) { C->bIsUISound = true; Band_[I].Reset(C); }
-		if (Band_[I]) Band_[I]->SetVolumeMultiplier(FMath::Max(Mixed[I] * Tunes * FTideSound::Song() * FGameSettings::Live.Music, .0001f));
+		if (Band_[I]) Band_[I]->SetVolumeMultiplier(FMath::Max(Mixed[I] * Tunes * FTideSound::Song() * FGameSettings::Live.Music * FPhoneApp::MusicScale(), .0001f));
 	}
```
  (Where `SMenuScreens::ReleaseDefense()` clears `Defense->Pressed` and `Defense->Held`, and `SMenuScreens::PauseDefense()` sets `Defense->bPaused = true` when `Page == EMenu::Defense && Defense && !Defense->bSetup && !Defense->Game.Finished()` and returns `true`; also check `M.Owner.IsValid() && M.Owner->WindowAway()` in `FTideBoard::Update` to pause if loaded/started unfocused.)

---

### 2. [Critical — Road Trip] `ATripController` misses iOS deactivate/background/save/keep-awake hooks, Windows sleep detection, unfocused-window checks after load or land transitions, and `Held.Interrupt()` / rumble cleanup on `PauseAway()`

- **Where:**
  - `Game/Source/WipeoutBuggy/TripController.cpp:21-56, 79-118`
  - `Game/Source/WipeoutBuggy/TripRoute.cpp:186` (`FTripJourney::Between`)
  - `Game/Source/WipeoutBuggy/PcComfortPage.cpp:16-20`
- **What is wrong:**
  Compared to `ARoundController` (`RoundController.cpp:92-156`, `MenuScreens.cpp:57-67`) and `ARaceController` (`RaceController.cpp:56-75, 131-152, 330-352`), `ATripController` is missing almost all leave/return safeguards:
  1. **iOS background / phone call / Jetsam loss:** `ATripController` never binds `FCoreDelegates::ApplicationWillDeactivateDelegate`, `ApplicationWillEnterBackgroundDelegate`, `FPhoneApp::SetSaveHook`, or `FPhoneApp::SetPlaying`. Backgrounding the app on iOS never pauses the trip and never calls `FTripSave::Keep(*Trip)` / `FTripBook::Get().Save()`, so an OS background kill loses the entire active Road Trip; and screen auto-lock stays enabled during play.
  2. **Laptop sleep / hibernate:** `Held.Woke()` is never called in `BeginPlay` or `PlayerTick`, so resuming from Windows sleep keeps driving unpaused into the crowd.
  3. **Alt+Tab during land transition or loading unpauses into live combat while unfocused:** `PauseAway()` (`TripController.cpp:45`) returns without pausing when `Trip->Journey.IsBetween()` is true (the 1.2–8.5 s transition between lands). When `FTripJourney::Between()` finishes (`TripRoute.cpp:186`), it unconditionally calls `UGameplayStatics::SetGamePaused(&Trip, false)`. Because `ATripController::PlayerTick` has no `!FSlateApplication::Get().IsActive()` check (unlike `RoundController.cpp:491` and `RaceController.cpp:330`), the car spawns into the new land and takes damage while the game is still Alt-Tabbed. The same happens if the player Alt-Tabs while `Trip->bSettling` is true during level load.
  4. **Missing input/rumble release on focus loss:** `PauseAway()` never calls `Held.Interrupt()`, `PadRumble::Stop(this)`, `Car->ForgetKeys()`, or `FlushPressedKeys()`, and `InputKey()` (`TripController.cpp:56`) never checks `!FSlateApplication::Get().IsActive()` (allowing stray input while unfocused). `PcComfortPage.cpp:16-20` also only handles `ARoundController` and `ARaceController`, so the F1 `"Try losing focus while driving"` / `"Try losing the gamepad while driving"` actions do nothing in Road Trip.
- **How to trigger:**
  - *Desktop land-transition Alt+Tab:* Drive through an exit gate in Road Trip; while the between-lands screen is up, Alt+Tab to another window and wait 10 seconds. `Between()` unpauses the game while unfocused and surfers hit/kill the car in the background.
  - *Desktop sleep:* Close laptop lid mid-Road-Trip and reopen; the trip resumes unpaused.
  - *iOS background:* Drive >20 s in Road Trip, swipe home / receive a phone call, and let iOS reclaim the background process; `RoadTripGoing` was never saved.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripController.cpp
+++ b/Game/Source/WipeoutBuggy/TripController.cpp
@@ -34,6 +34,8 @@ void ATripController::BeginPlay()
 	if (FApp::IsUnattended() || !FSlateApplication::IsInitialized()) return;
+	bWatchesWindow = true;
+	Held.Woke();
 	// Nobody should lose a trip to a doorbell: it waits when its window goes away.
 	WindowFocus = FSlateApplication::Get().OnApplicationActivationStateChanged().AddWeakLambda(this, [this](const bool bActive)
 	{
@@ -42,10 +44,16 @@ void ATripController::BeginPlay()
 
 void ATripController::PauseAway()
 {
+	PadRumble::Stop(this);
+	Held.Interrupt();
+	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
+	FlushPressedKeys();
 	ARoadTrip* Trip = ARoadTrip::In(GetWorld());
 	if (Trip && !Trip->Test && Trip->Loot() && !Trip->Pages.WantsMouse(*Trip) && !Trip->Journey.IsBetween()) Trip->PauseTrip();
 }
@@ -56,6 +64,7 @@ void ATripController::EndPlay(const EEndPlayReason::Type Reason)
 bool ATripController::InputKey(const FInputKeyEventArgs& Args)
 {
+	if (bWatchesWindow && FSlateApplication::IsInitialized() && !FSlateApplication::Get().IsActive()) return true;
 	const FKey& K = Args.Key;
@@ -85,6 +94,9 @@ void ATripController::PlayerTick(float Dt)
 	if (!Trip || !Car) return;
+	if (bWatchesWindow && Held.Woke()) PauseAway();
+	if (bWatchesWindow && !Trip->bSettling && !Trip->Journey.IsBetween() && !Trip->Pages.WantsMouse(*Trip) && FSlateApplication::IsInitialized() && !FSlateApplication::Get().IsActive()) PauseAway();
 	const UTunePanel* Tune = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
```
  (Also bind `FCoreDelegates::ApplicationWillDeactivateDelegate`, `ApplicationWillEnterBackgroundDelegate`, `FPhoneApp::SetSaveHook`, and `FPhoneApp::SetPlaying` in `ATripController::BeginPlay`/`EndPlay`/`PlayerTick` matching `ARaceController`, calling `FTripSave::Keep(*Trip)` and `FTripBook::Get().Save()` on deactivate/background, and wire `ATripController` into `PcComfortPage.cpp:16-20`.)

---

### 3. [High — Road Trip] Vacation spare-day bypass & infinite farming via "Save and leave" (`>= 20 s`) or Alt+F4 — and silent spare-day loss when clicking "Save and leave" under 20 s

- **Where:**
  - `Game/Source/WipeoutBuggy/TripStop.cpp:172-173` (`FTripPages::Pause`)
  - `Game/Source/WipeoutBuggy/RoadTrip.cpp:198-212` (`ARoadTrip::Close`, `SaveTrip`)
  - `Game/Source/WipeoutBuggy/TripSave.cpp:197-203, 213, 231-240` (`Keep`, `GoOnFrom`, `PayOut`)
  - `Game/Source/WipeoutBuggy/TripDares.cpp:493-500` (`TripDares::GiveUpStop`)
  - `Game/Source/WipeoutBuggy/TripVacation.cpp:444-475, 605-611` (`GoTo`, `FTripVacation::Choose`)
- **What is wrong:**
  Two mirror-image bugs come from `TripStop.cpp:172` and `FTripSave` not coordinating with `FTripVacation`:
  1. **Bypassing spare-day loss + infinite farming (`>= 20 s` or Alt+F4):**
     When leaving a Vacation driving stop after 20 s via **Pause -> Save and leave** (`TripStop.cpp:172`) or **Alt+F4** (`OnWorldBeginTearDown` -> `ARoadTrip::Close()`), `bGivesUp` is `false` and `FTripSave::Keep(*this)` returns `true`, so `Close()` returns at `RoadTrip.cpp:203` without calling `SaveTrip()` -> `Meta.End()` -> `TripVacation::Arrive(..., false)`. `T.Spare` in `RoadTripVacation.json` is never decremented. When the player re-enters Road Trip, the background garage trip calls `TripDares::Start()` with `Loan.Dare == NAME_None`, clearing `Only().Mine`. If the player chooses **"Start fresh"** (or skips continuing) and opens **Vacation -> Under way**, `FTripVacation::Choose` (`TripVacation.cpp:609`) calls `TripDares::GiveUpStop(Trip)`, which inspects `Find(Only().Mine)` (`TripDares.cpp:495`) -> `nullptr` -> returns `false`! The player can then pick the same stop (or a different lane on the map) with **zero spare days lost**, and `GoTo()` -> `FTripSave::GoOnFrom(O)` (`TripVacation.cpp:471`) calls `FTripSave::PayOut()` (`TripSave.cpp:213`), paying out all gas money, kills, and counters farmed during the aborted attempt!
  2. **Silent trip & spare-day destruction (`< 20 s`):**
     When `FTripSave::bOn` is true, `TripStop.cpp:172` unconditionally shows **"Save and leave"** with **no confirmation dialog** (`Ask(...)`). If the player clicks **"Save and leave"** during the first 19.9 seconds of a trip (`RoundSeconds < 20.f`), `FTripSave::Keep()` (`TripSave.cpp:199`) returns `false` and `ARoadTrip::Close()` (`RoadTrip.cpp:203-204`) silently falls through to `SaveTrip()` — throwing away the trip without saving, and on a Vacation stop silently charging a spare day (or ending the entire Vacation if `Spare == 0`) even though the button promised "Save and leave".
- **How to trigger:**
  - *Exploit:* Start Stop 2 of a Vacation. Drive >20 s, farm gas money/kills, take damage down to 5% HP. Press `Escape` -> click **Save and leave**. Re-enter Road Trip -> dismiss the saved-trip prompt -> open **Vacation** -> pick the same stop (or another lane). Zero spare days are lost, the car starts at Stop 1's saved HP, and the aborted attempt's gas money/kills are paid into `FTripBook`.
  - *Silent loss:* Start any Road Trip or Vacation stop, pause at 10 seconds, click **Save and leave**. No warning appears, no save is created, and on a Vacation stop 1 spare day is silently deducted.
- **Suggested fix:**
  1. In `TripStop.cpp:172`, check `if (FTripSave::bOn && R.News.RoundSeconds >= 20.f)` for `"Save and leave"`, otherwise show `"Leave trip"` with the confirmation dialog (and mention the spare-day cost when `TripVacation::IsStop(TripDares::Running())`).
  2. Persist the currently-launched driving stop name (e.g., `FName ActiveStop`) in `FTour` (`RoadTripVacation.json`) inside `GoTo()` and clear it in `TripVacation::Arrive()`. If the player starts a stop from the Vacation map while `ActiveStop` is non-empty (even after leaving to the garage/title), deduct the spare day via `Arrive(..., false)` before launching the new stop (and call `FTripSave::Forget()` instead of `FTripSave::PayOut()` if the waiting save belongs to that aborted `ActiveStop`).

---

### 4. [High — Road Trip] Quitting or Alt+F4 during a land transition (`FTripJourney::Between()`) permanently loses all carried-over chests and the chosen exit perk

- **Where:**
  - `Game/Source/WipeoutBuggy/TripRoute.cpp:179-193, 196-247` (`Between`, `LeaveLand`, `Arrive`, `Reward`)
  - `Game/Source/WipeoutBuggy/TripSave.cpp:148-163` (`FTripSave::Picture`)
  - `Game/Source/WipeoutBuggy/RoadTrip.cpp:198-205` (`ARoadTrip::Close`)
- **What is wrong:**
  When the car drives through an exit gate (`FTripJourney::Take()`), `FTripJourney::Between()` (`TripRoute.cpp:179-193`) holds a black transition screen while the next land streams in (1.2 s up to 8.5 s if terrain streaming is slow):
  - At `Cover >= 0.35f`, `Arrive(Trip)` (`TripRoute.cpp:182`) runs `Trip.LeaveLand(Chests, GoldChests)`, which counts all uncollected chests into `FTripJourney::Chests` and `GoldChests` and **clears `Trip.Chests->Boxes`** (`TripRoute.cpp:200`), then moves the car to `Next.Zone`.
  - `Reward(Trip)` (which re-drops those carried-over chests and grants the chosen exit perk: Golden Chest, Full Repair, A Whole Level, or Gas Money) does **not** run until `Leave >= 0.35f` (`TripRoute.cpp:191`), followed by `FTripSave::Keep(Trip)` (`TripRoute.cpp:192`).
  - If the player closes the window / hits Alt+F4 during the window `[Cover >= 0.35s, Leave < 0.35s]`, `OnWorldBeginTearDown` calls `ARoadTrip::Close()` -> `FTripSave::Keep(*this)`. Because `FTripSave::Picture()` (`TripSave.cpp:161-163`) only counts `R.Chests->Boxes` (now empty) and never serializes `Journey.Chests`, `Journey.GoldChests`, or pending `Journey.Next.Perk`, the saved file records the new land with 0 chests and no exits — permanently losing all carried-over chests and the exit perk when the player continues.
- **How to trigger:**
  1. Beat a boss in Road Trip (>20 s into the run), leave 1+ chests on the ground, and drive into an exit gate (e.g. Full Repair or Golden Chest).
  2. About 0.5–1.0 s into the between-lands cover screen (after `Cover >= 0.35f` and before the cover fades out), press Alt+F4 / close the window.
  3. Reopen Road Trip and click **Continue**. You spawn in the new land with 0 carried-over chests and no exit perk.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripRoute.cpp
+++ b/Game/Source/WipeoutBuggy/TripRoute.cpp
@@ -188,7 +188,7 @@ void FTripJourney::Between(ARoadTrip& Trip, float RealDt)
 	const FTransform To = Trip.Land->Start();
 	Trip.Buggy->PlaceAt(To.GetLocation(), To.GetRotation().GetForwardVector(), 17.f);
 	Trip.Buggy->AddBoost(1.f);
-	Reward(Trip);
+	if (!bRewarded) { bRewarded = true; Reward(Trip); }
 	FTripSave::Keep(Trip);
 }
```
  And in `ARoadTrip::Close()` (`RoadTrip.cpp:203`), if `Journey.IsBetween() && Journey.HasMoved() && !Journey.HasRewarded()`, grant the pending `Reward(*this)` (or include `Journey.Chests` / `Journey.GoldChests` and apply non-chest perks) before calling `FTripSave::Keep(*this)`.

---

### 5. [High — Road Trip] Clicking "Start a new trip" or pressing Space/Enter after opening "Garage and shop" or "Challenges" from the mid-trip Pause menu abandons the active trip with zero confirmation

- **Where:**
  - `Game/Source/WipeoutBuggy/TripScreens.cpp:153-164, 228-235` (`FTripPages::Drive`, `Press`)
  - `Game/Source/WipeoutBuggy/TripGarageLook.cpp:172-188` (`FTripPages::PaintDrive`)
  - `Game/Source/WipeoutBuggy/TripStop.cpp:168-171` (`FTripPages::Pause`)
- **What is wrong:**
  On the Road Trip Pause menu, clicking **"Start over"** (`TripStop.cpp:171`) pops up a confirmation dialog (`Ask(TEXT("Start a new trip?"), TEXT("Start over"), ...)`). However, if the player opens **"Garage and shop"** (`TripStop.cpp:168`) or **"Challenges"** (`TripStop.cpp:169`) from the Pause menu to check challenge progress or browse the shop:
  - Clicking the big mustard `"Start a new trip"` button (`TripGarageLook.cpp:187`), pressing `Space` / `Gamepad Start` / `Y` (`TripScreens.cpp:230-234`), or pressing `Enter` / `A` on an already-picked Car, Driver, Weapon, or Badge (`TripScreens.cpp:228`) calls `FTripPages::Drive(Trip)` (`TripScreens.cpp:153-164`).
  - Because `Trip.News.RoundSeconds > 0.f`, line 161 is skipped and lines 162–163 immediately execute `Trip.bGivesUp = true; Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());` with **no confirmation dialog** — calling `SaveTrip()` + `FTripSave::Forget()` and immediately wiping out a 15+ minute run (and charging a Vacation spare day if mid-stop).
- **How to trigger:**
  1. Play Road Trip for several minutes, press `Escape`, click **Garage and shop** (or **Challenges**).
  2. Press `Space` (or click the bottom-right mustard button, or switch to Cars and press `Enter` on your current car).
  3. The active trip is immediately destroyed and replaced with a brand-new trip without asking.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripScreens.cpp
+++ b/Game/Source/WipeoutBuggy/TripScreens.cpp
@@ -154,13 +154,16 @@ void FTripPages::Drive(ARoadTrip& Trip)
 {
 	const FTripBook& Book = FTripBook::Get();
 	bOpen = false;
+	const auto Go = [this, &Trip]
+	{
+		TripDares::Want(NAME_None);
+		Trip.bGivesUp = true;
+		Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
+	};
+	if (Trip.News.RoundSeconds > 0.f && !Trip.IsOver() && !Trip.bAtFinish) { Ask(TEXT("Start a new trip?"), TEXT("Start over"), Go); return; }
-	if (!TripDares::Running().IsNone()) { TripDares::Want(NAME_None); Trip.bGivesUp = true; Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld()); return; } // an ordinary trip again
+	if (!TripDares::Running().IsNone()) { Go(); return; } // an ordinary trip again
 	TripDares::Want(NAME_None);
 	const FName Gun = Book.Weapon();
 	// The trip behind the garage hasn't begun and is the right one already.
 	if (Trip.News.RoundSeconds <= 0.f && Trip.Setup.Car == Book.Car() && Trip.Setup.Driver == Book.Driver() && Trip.Journey.Route.Name == Book.Route() && Trip.Journey.Level.Name == Book.Hardness() && Gun == Trip.Meta.FirstGun()) { UGameplayStatics::SetGamePaused(&Trip, false); return; }
-	Trip.bGivesUp = true;
-	Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
+	Go();
 }
```
  (Note: `TripStop.cpp:151` paints `Question(...)` when `Asked.Yes` is set and `IsStopped(R)` is true, which is already true when opening the garage from the Pause menu because `bPauseTrip == true`.)

---

### 6. [High — Tower Defense] Using a Beach Bag item mid-wave immediately persists `--Bag[Which]` to disk while `Keep()` no-ops mid-wave, permanently losing the item on leave, crash, or wave retry

- **Where:**
  - `Game/Source/WipeoutBuggy/TideClub.cpp:125-135` (`FTideBoard::UseHelper`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:144-161, 419-429, 844-849` (`Keep`, `TryAgain`, `Back`)
- **What is wrong:**
  `FTideBoard::UseHelper()` (`TideClub.cpp:129-134`) immediately decrements the persistent inventory `--Bag[Which]`, commits it to `TideScores.json` via `Write()`, and calls `Keep()`. However, `FTideBoard::Keep()` (`TideBoard.cpp:147`) returns without saving whenever `Game.State != Tide::Phase::Ready` (i.e. whenever a wave is in progress). If the player uses a Beach Bag helper mid-wave (e.g., Ice, Night Bus, Sandbags, Full Moon, Picnic, Drinks) and then:
  - leaves via `Escape -> Leave` (`"You can continue later, from the start of this wave."`),
  - crashes / hits Alt+F4, or
  - loses the wave and clicks **"Only that wave again, for one star"** (`TryAgain()`, which reloads `Lost` = the pre-wave `Kept` save),
  the wave restarts from before the helper was used — with its effect, XP, or sandbags gone — while the persistent `Bag[Which]` count remains permanently decremented on disk.
- **How to trigger:**
  1. On a regular Tower Defense island with at least 1 Beach Bag helper (e.g., Picnic or Ice), start Wave 2.
  2. Mid-wave, press `V` and use the helper (`Bag[Which]` drops by 1 and `TideScores.json` is written).
  3. Press `Escape` -> **Leave** (or let the wave fail and click **Only that wave again**), then **Continue**.
  4. Wave 2 starts fresh without the helper's effect/XP, and the Beach Bag item is permanently gone.
- **Suggested fix:**
  Track per-wave tentative consumption (`int PendingBag[Tide::Helpers] = {}` reset in `Begin()` and `Launch()`): when `Game.State == Tide::Phase::Running`, decrement `Bag[Which]` in memory and increment `PendingBag[Which]` without calling `Write()` yet; commit `PendingBag` via `Write()` when the wave clears or the match finishes (and refund `Bag[I] += PendingBag[I]` in `Back()`'s `OnYes` and `TryAgain()`). When `Game.State == Tide::Phase::Ready`, keep the existing `Write(); Keep();` behavior since `Keep()` actually persists the board.

---

### 7. [High — Races / Race Club] Leaving a Race Club Cup leg via "Leave race" (or Alt+F4) bypasses the `Cup.Again` second-try limit for unlimited free retries

- **Where:**
  - `Game/Source/WipeoutBuggy/RaceController.cpp:204-225, 242-249` (`Again`, `Leave`)
  - `Game/Source/WipeoutBuggy/RaceClub.cpp:247-256` (`FRaceClub::DriveAgain`)
  - `Game/Source/WipeoutBuggy/RaceScreens.cpp:705-707` (`SRaceScreens::Pause`)
- **What is wrong:**
  A Race Club Cup gives a limited number of second tries (`Cup.Again`), enforced by `ARaceController::Again()` -> `FRaceClub::DriveAgain()` (`RaceController.cpp:212`). Once `Cup.Again == 0`, the pause menu disables restarting (`"No second tries left in this cup."`). However, clicking **Pause -> Leave race -> Back to the club** (`RaceController.cpp:242-249`) — or pressing **Alt+F4** mid-race — never decrements `Cup.Again` and never advances `Cup.Done`. Returning to the club (or clicking **Continue** on Title after Alt+F4) starts the exact same cup leg fresh with all `Cup.Again` tries intact, making the retry limit trivially bypassable on every leg as long as the player leaves before crossing the finish line.  
  *(Note: `RaceScreens.cpp:706` currently displays `"The cup waits for you at the club."`, so the lead agent should decide whether leaving mid-leg is meant to be free or should consume a retry / record a forfeit.)*
- **How to trigger:**
  1. Start any Race Club Cup and drive into Leg 1 (or use all second tries so `"No second tries left in this cup."` blocks **Race again**).
  2. When falling behind near the end of the race, press `Escape` -> **Leave race** -> **Back to the club** (or press Alt+F4 and reopen).
  3. Re-enter the cup leg from the club (or **Continue**). The leg restarts from the grid with `Cup.Again` unchanged.
- **Suggested fix:**
  If the retry limit is meant to hold across leaving: persist a `bool bInLeg` (or `int32 StartedLeg`) field on `FRaceCupRun` when `ERacePhase::Race` begins (`Clock >= 0.f`) and clear it when `FinishCup()` settles the leg. Re-entering the same leg while `bInLeg` is set either consumes one `Cup.Again` try (matching `DriveAgain`) or, if `Cup.Again == 0`, settles the abandoned leg in 8th place before advancing.

---

### 8. [Medium — Main Mode (Wipeout)] Alt+Tabbing during the Dam Finale freezes `ADamFinale::Tick()` while leaving `UWorld`, the car, crowd, sea, and audio running unpaused; changing Game Speed during finale slow-mo clobbers time dilation

- **Where:**
  - `Game/Source/WipeoutBuggy/DamFinale.cpp:144-153, 222-224` (`Speed`, `Tick`)
  - `Game/Source/WipeoutBuggy/MenuResults.cpp:31-35` (`SMenuScreens::PauseGame`)
  - `Game/Source/WipeoutBuggy/RoundController.cpp:514` (`PlayerTick`)
- **What is wrong:**
  1. **Unpaused world with frozen finale script on Alt+Tab:** Once the final wave on Dam ends, `Round->IsOver()` is `true`, so `SMenuScreens::PauseGame()` (`MenuResults.cpp:33`) returns early and never pauses `UWorld` on Alt+Tab. `ADamFinale::Tick()` (`DamFinale.cpp:224`) tries to pause the finale on its own (`if (Now != EFinaleAct::None && (GetWorld()->IsPaused() || Player()->WindowAway() || ...)) return;`), which freezes `ADamFinale`'s timeline, camera, and triggers while leaving `UWorld`, `ABuggyPawn` (especially during the playable victory ride between `ClearAt` and `JumpAt`), `ACrowd`, `ASea`, `AFxField`, and `USoundBoard` ticking live and drifting out of sync with the frozen finale.
  2. **Time dilation clobbered during finale slow-mo:** While `ADamFinale::bSlow == true`, changing Game Speed in Settings or `UTunePanel::TimeScale` hits `RoundController.cpp:514` (`UGameplayStatics::SetGlobalTimeDilation(this, SeenSpeed * UTunePanel::TimeScale)`), overwriting the finale's slow-mo while `ADamFinale::bSlow` stays `true`.
- **How to trigger:**
  1. Beat Wave 10 on Dam (or trigger the finale via F1) so `EFinaleAct::Win` starts.
  2. During the victory ride, Alt+Tab to another window for 5 seconds, then return. `ADamFinale` stayed frozen while the car, sea, crowd, and audio kept running unpaused.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/DamFinale.cpp
+++ b/Game/Source/WipeoutBuggy/DamFinale.cpp
@@ -221,7 +221,14 @@ void ADamFinale::Tick(float Dt)
 	if ((Now != EFinaleAct::None || bLoneCard) && Menu() && Menu()->IsOpen() && Menu()->Current() != EMenu::Pause) Finish(false);
 	// The normal pause menu no longer opens once the fight is over. Hold both the
 	// real-time clock and the input here while a report or another window is in front.
-	if (Now != EFinaleAct::None && (GetWorld()->IsPaused() || Player()->WindowAway() || (Menu() && Menu()->Current() == EMenu::Pause))) return;
+	const bool bAwayHold = Now != EFinaleAct::None && Player()->WindowAway();
+	if (bAwayHold && !GetWorld()->IsPaused()) { bPausedForAway = true; UGameplayStatics::SetGamePaused(this, true); }
+	else if (!bAwayHold && bPausedForAway) { bPausedForAway = false; if (!Menu() || !Menu()->IsOpen()) UGameplayStatics::SetGamePaused(this, false); }
+	if (Now != EFinaleAct::None && (GetWorld()->IsPaused() || bAwayHold || (Menu() && Menu()->Current() == EMenu::Pause))) return;
```
  (Reset `bPausedForAway` and unpause in `Finish()` / `EndPlay()` as well, and skip `RoundController.cpp:514` or apply `ADamFinale`'s slow-mo factor when `ADamFinale` is actively slowing time.)

---

### 9. [Medium — Main Mode / Races] Continuing an interrupted race from Title sets `bGoing = true` without updating `GoAt`, immediately flashing `EMenu::Map` and prewarming a Wipeout map on the next Slate frame before deferred `OpenLevel` runs

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuContinue.cpp:54-70` (`SMenuScreens::Continue`)
  - `Game/Source/WipeoutBuggy/MenuScreens.cpp:114, 234, 739, 757` (`Tick`, `Open`, `DriveOff`, `Title`)
- **What is wrong:**
  `SMenuScreens::DriveOff()` (`MenuScreens.cpp:739`) sets `bGoing = true; GoAt = Now;` so `Tick()` plays the 0.76 s title drive-off animation before opening `EMenu::Map`. In `SMenuScreens::Continue()` (`MenuContinue.cpp:65`), resuming an interrupted race (`FRaceResume`) sets `bGoing = true;` to block double-clicks while `OpenLevel` runs, **without** setting `GoAt = Now`. Because `UGameplayStatics::OpenLevel` is deferred until the next engine tick, the next Slate `Tick()` (`MenuScreens.cpp:114`) evaluates `if (Page == EMenu::Title && bGoing && Now - GoAt > PlayTime)` — immediately true because `GoAt` is `0.0` (or stale) — which clears `bGoing = false` and calls `Open(EMenu::Map)`. That flashes the Maps screen over the Title, runs `FPhoneQuickStart::PrewarmMap(...)` (`MenuScreens.cpp:234`) for a Wipeout map the player is not loading, clears `ClubRace`, and re-enables clicks before the level transition executes.
- **How to trigger:**
  1. Start any Race, wait 1 second (so `FRaceResume` writes `Race.json`), and press Alt+F4.
  2. Relaunch the game; on the Title screen, click **Continue** (showing the interrupted race).
  3. On the frame before the race loads, the Title snaps to the Maps page (`EMenu::Map`) and triggers `PrewarmMap`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/MenuContinue.cpp
+++ b/Game/Source/WipeoutBuggy/MenuContinue.cpp
@@ -62,7 +62,7 @@ void SMenuScreens::Continue()
 		if (Owner.IsValid() && IsRaceThere(Race.Setup.Course))
 		{
 			Sound(TEXT("ui_click"), 3);
-			bGoing = true;
+			bGoing = true; GoAt = Now + 60.0; // deferred OpenLevel owns travel; never transition to EMenu::Map
 			FRaceClub::Next = Race;
 			UGameplayStatics::OpenLevel(Owner.Get(), FName(*Race.Setup.Level()));
 			return;
```
  (Or even cleaner: use a dedicated `bool bTraveling = false;` flag checked in `Continue()` / `Press()` so `Title()`'s car animation `Go = bGoing ? Now - GoAt : 0.f` is not affected at all.)

---

### 10. [Medium — Races] Clicking "Race again" during the pre-race grid flyover (`EFlight::Grid`) never stops `ARaceFlight`, leaving `ARaceDirector` tick disabled until the stale flyover finishes

- **Where:**
  - `Game/Source/WipeoutBuggy/RaceController.cpp:204-225` (`ARaceController::Again`)
  - `Game/Source/WipeoutBuggy/RaceFlight.cpp:76, 88-103, 251-263` (`Tick`, `Again`, `StartGrid`, `Stop`)
- **What is wrong:**
  `ARaceFlight::StartGrid()` (`RaceFlight.cpp:102`) disables director ticking (`Race->SetActorTickEnabled(false)`). When the player pauses during the grid flyover and clicks **Race again**, `ARaceController::Again()` (`RaceController.cpp:223`) calls `Race->Restart()` (resetting `Phase = ERacePhase::Count`) without stopping `ARaceFlight`. On the next frame, `ARaceFlight::Tick()` (`RaceFlight.cpp:76`) only calls `Stop()` when `Flight == EFlight::Grid && Phase != ERacePhase::Count` — which is false because `Phase` is still `Count`! Consequently, the camera remains stuck in the stale flyover from its previous `Age` and `ARaceDirector` remains unable to tick until the old flyover times out (contrast `ARaceFlight::Again()` at `RaceFlight.cpp:91`, which explicitly calls `Stop()` before `Race->Restart()`).
- **How to trigger:**
  1. Start any Race so the grid flyover (`EFlight::Grid`) begins.
  2. Press `Escape` -> **Race again** -> **Race again**.
  3. The race does not restart to the player's car/countdown immediately; the stale grid flyover keeps running with `ARaceDirector` tick disabled until its remaining duration expires.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceController.cpp
+++ b/Game/Source/WipeoutBuggy/RaceController.cpp
@@ -220,7 +220,11 @@ void ARaceController::Again()
 	SetPause(false);
 	if (ABuggyPawn* Car = Cast<ABuggyPawn>(GetPawn())) Car->ForgetKeys();
 	FlushPressedKeys();
-	if (ARaceDirector* Race = GetRace()) { if (Race->GetSound()) Race->GetSound()->Hold(false); Race->Restart(); }
+	if (ARaceDirector* Race = GetRace())
+	{
+		if (ARaceFlight* Flight = ARaceFlight::Of(GetWorld())) Flight->Stop();
+		if (Race->GetSound()) Race->GetSound()->Hold(false);
+		Race->Restart();
+	}
 	FWorldOff::Update(GetWorld());
 }
```

---

### 11. [Low–Medium — Tower Defense] `FTideBoard::Back()` leaves `bPaused`, `bWheel`, `bCourses`, `bBag`, and `Pressed` dirty on `bSetup = true`, and `SMenuScreens::AtWheel()` omits `!Defense->bSetup`

- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:842-849` (`FTideBoard::Back`)
  - `Game/Source/WipeoutBuggy/TideWheel.cpp:9` (`SMenuScreens::AtWheel`)
  - `Game/Source/WipeoutBuggy/RoundController.cpp:361`
  - `Game/Source/WipeoutBuggy/MenuScreens.cpp:257`
- **What is wrong:**
  Leaving a Tower Defense match back to the island setup screen (`TideBoard.cpp:843, 848`) only sets `bSetup = true` without resetting `bPaused`, `bWheel`, `bCourses`, `bBag`, `bMerge`, `Selected`, `Tool`, or `Pressed` (or parking the hero via `AtWheel(M, false)`). Meanwhile `SMenuScreens::AtWheel()` (`TideWheel.cpp:9`) returns `Page == EMenu::Defense && Defense && Defense->bWheel` without checking `!Defense->bSetup`. If `bSetup` becomes `true` while `bWheel` is still `true` (for example via the end-screen F1 action or any future direct back path), `MenuScreens.cpp:257` intercepts input on the Island Setup page and sends it to `Defense->WheelKey()` instead of menu navigation, and `RoundController.cpp:361` keeps feeding `Defense->Hold()`.
- **How to trigger:**
  In a Tower Defense match while driving (`bWheel == true`), trigger a finish (or leave to `bSetup = true` without going through `Escape` in `WheelKey`): `AtWheel()` stays `true` while on `bSetup`, hijacking keys on the island picker. *(Note: normal gameplay hides the on-screen Back button while `bWheel == true` at `TidePaint.cpp:630` and Escape exits `bWheel` first, so this is mainly defensive hygiene plus a fix for F1/direct-setup transitions.)*
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TideWheel.cpp
+++ b/Game/Source/WipeoutBuggy/TideWheel.cpp
@@ -6,7 +6,7 @@
 #include "SignKit.h"
 #include "TideIslands.h"
 
-bool SMenuScreens::AtWheel() const { return Page == EMenu::Defense && Defense && Defense->bWheel; }
+bool SMenuScreens::AtWheel() const { return Page == EMenu::Defense && Defense && !Defense->bSetup && Defense->bWheel; }
 void SMenuScreens::Hold(FKey Key, bool bDown) { if (Defense) Defense->Hold(Key,bDown); }
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -840,12 +840,13 @@ void FTideBoard::Back(SMenuScreens& M)
 	if (Game.Gnome.Is == Tide::Angler::InHand) { Game.Gnome = Tide::Angler(); return; }
 	if (Selected >= 0 || Tool >= 0) { Selected = Tool = -1; return; }
 	const FName Next = Drawn() ? "MakerPlay" : "StartTide";
-	if (Game.Finished() || (!Game.Wave && Bare())) { bSetup = true; M.Spots.Focus(Next); return; }
+	const auto Leave = [this, &M, Next] { AtWheel(M, false); bPaused = bCourses = bBag = bMerge = false; Selected = Tool = -1; Pressed.Reset(); bSetup = true; M.Spots.Focus(Next); };
+	if (Game.Finished() || (!Game.Wave && Bare())) { Leave(); return; }
 	SMenuScreens::FAsk Ask;
 	Ask.Title = TEXT("Leave now?");
 	Ask.Text = Game.State == Tide::Phase::Ready ? TEXT("You can continue this game later.") : TEXT("You can continue later, from the start of this wave.");
 	Ask.Yes = TEXT("Leave"); Ask.No = TEXT("Keep playing");
-	Ask.OnYes = [this,&M,Next] { bSetup = true; M.Spots.Focus(Next); };
+	Ask.OnYes = Leave;
 	M.Ask(MoveTemp(Ask));
 }
```

---

## Verified Clean (Cross-Checks That Passed)

- **Async `FSaveWriter` shutdown (`SaveWriter.cpp:14-23`, `Profile.cpp:334, 978`):** `OnPreExit` calls `Wait()`, `ApplicationWillTerminate` waits up to 5 s, `OnHandleSystemError` waits up to 3 s, and `UProfile::BeginDestroy()` calls `Wait()` before destroying `File`.
- **Wipeout & Road Trip pause audio (`RoundGame.cpp:89`, `SoundBoard.cpp:845-868`, `GameSettings.cpp:528`):** `ARoundGame` (and `ARoadTrip`) have `bTickEvenWhenPaused = true`, so `Sounds->Follow()` runs while paused and fades crowd, weapon, item, and alarm loops down to 0; desktop Alt+Tab muting is handled globally via `FApp::SetUnfocusedVolumeMultiplier`.
- **Race pause audio & `FDrainFlood` reset (`RaceSound.cpp:88-93`, `DrainFlood.cpp:225`):** `URaceSound::Hold()` pauses all non-UI sounds, loops, and rival motors; `FDrainFlood` automatically calls `PutBack()` whenever `Race.GetClock() < 0.f`.
- **Road Trip `"Keep going"` after win (`TripStop.cpp:48`):** `FTripPages::GoOn()` properly clears `Trip.bAtFinish = Trip.bPauseTrip = Trip.bSaved = false;` so closing later still saves/pays out.
- **Road Trip Elite Bet on resume (`TripDeals.cpp:500-505`):** `BetEliteId == 0` on resume cleanly respawns the bet elite rather than auto-winning.
- **Viewport widget cleanup (`RoundController.cpp:178-181`, `RaceController.cpp:163-164`, `TripHud.cpp:620`, `ATideRace::EndPlay`):** All four modes remove their viewport widgets and reset static flags (`bAtCar`, `bHeroAway`, `FWorldOff`, `FPhoneApp::SetPlaying(false)`) on `EndPlay` (with `ATripController` missing `SetPlaying` as noted in #2).
- **Tower Defense `Day` flag reset (`TideIslesPage.cpp:153`, `TideClub.cpp:180`, `TideWeekShow.cpp:191`):** Starting a normal island, free play, or weekly show resets `Day = -1` before calling `Begin()`.
