# Review of PR 890: One Passport for All Four Modes

**Scope reviewed:**
- **Read in full (all 116 non-image files in `origin/claude/project-thread-t1dmgl...origin/claude/project-thread-lvbk1u` plus surrounding code):**
  - Core passport & cross-mode: `Passport.h/.cpp`, `PassportGifts.h/.cpp`, `Crossing.h/.cpp`, `Barefoot.h/.cpp`, `GiftShow.h/.cpp`, `RoundOfWeek.h/.cpp`, `Today.h`.
  - Saves, cloud sync & mode bridges: `SafeFile.h/.cpp`, `SaveSteps.h/.cpp`, `CloudSaves.h/.cpp`, `Profile.h/.cpp`, `ModeTrophies.h/.cpp`, `TripBook.h/.cpp`, `TripSave.cpp`, `TripMeta.cpp`, `TripDaily.cpp`, `TripDares.cpp`, `TripLadders.cpp`, `TripAlbum.cpp`, `TripRoutePage.cpp`, `TripScreens.cpp`, `TripStop.cpp`, `RoadTrip.cpp`, `TideBoard.h/.cpp`, `TideClub.cpp`, `TideCareer.cpp`, `TideCrew.h/.cpp`, `TideIslesPage.cpp`, `TidePages.cpp`, `TideShelf.cpp`, `TideTalentShow.cpp`, `MenuTide.cpp`, `RaceClub.h/.cpp`, `RaceClubSigns.cpp`, `RaceDirector.cpp`, `RoundGame.h`, `Arsenal.h`, `GameData.cpp`, `GameSettings.h/.cpp`.
  - Achievements & stores: `Trophies.h/.cpp`, `TrophyDesk.h/.cpp`, `TrophyPage.cpp`, `Stores.h/.cpp`, `StoreSteam.cpp`, `StoreApple.cpp`, `WipeoutBuggy.Build.cs`, `Game/Config/DefaultGame.ini`, `.github/workflows/build-check.yml`, `stores/make.py`, `stores/README.md`, `stores/steam/*.csv`, `stores/apple/*.csv`.
  - Menus, input & F1: `MenuPassport.cpp`, `MenuPassportTest.cpp`, `MenuToday.cpp`, `MenuTrophies.cpp`, `MenuTrophyTest.cpp`, `MenuScreens.h/.cpp`, `MenuContinue.cpp`, `MenuPhone.cpp`, `MenuPrep.cpp`, `MenuRaceClub.cpp`, `MenuResults.cpp`, `MenuWayRaces.cpp`, `MenuTest.h/.cpp`, `ButtonBindings.inl`, `TouchControls.cpp`, `TunePanel.h/.cpp`, `EndlessScreen.cpp`.
  - Data, scripts, shims, tests & docs: `data/passport.csv`, `data/passport_gifts.csv`, `data/trophies.csv`, `data/boards.csv`, `data/garage_points.csv`, `data/README.md`, `sim/check-data.mjs`, `sim/passport.mjs`, `harness/TrophyTests.cpp`, `harness/ModeTests.cpp`, `harness/Main.cpp`, `harness/Makefile`, `harness/MenuShots.cpp`, `harness/Stage.cpp`, `harness/SteamTry.cpp`, `harness/engine/Later.h`, `harness/engine/steam/steam_api.h`, `harness/harness.py`, `harness/tideweb/shim/*`, `docs/four-modes.md`, `docs/store-features.md`, `docs/decisions.md`, `docs/endless-code.md`, `docs/how-to-run.md`, `docs/race-club.md`, `docs/README.md`.
- **Not reviewed / not tested:** Generated icon binaries (`stores/steam/icons/*.png`, `stores/apple/icons/*.jpg`) were not visually inspected; no C++ build, harness run, Steamworks call, or iOS/Game Center runtime test was executed (read-only review).

Findings are ordered **worst first**.

---

## Critical

### 1. Road Trip cloud sync silently drops all `Done` unlocks/dares/challenges and `Tricks` (wrong JSON type)
- **Where:** `Game/Source/WipeoutBuggy/ModeTrophies.cpp:314-327` (`MergeBook`), compared with `Game/Source/WipeoutBuggy/TripBook.cpp:154-163, 197, 212` and `harness/TrophyTests.cpp:643-644`.
- **Severity:** Critical — guaranteed data loss on every Road Trip cloud sync.
- **What is wrong:** `FTripBook::Write()` serializes `Done` (completed challenges, unlocked routes, cards, features, dares, and cars) and `Tricks` (evolved tricks) as **JSON objects** (`{"CoastRoad": 1, ...}`), and `FTripBook::Read()` reads them via `TryGetObjectField`. However, `MergeBook()` calls `TryGetArrayField(Part, List)` for both `"Done"` and `"Tricks"`:
  ```cpp
  for (const TCHAR* Part : { TEXT("Done"), TEXT("Tricks") })
  {
      const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
      if (!Theirs.TryGetArrayField(Part, List)) continue;
  ```
  On every real `RoadTripBook.json`, `TryGetArrayField` returns `false`, so `Done` and `Tricks` are **never merged**. `BookOfTwo()` in `harness/TrophyTests.cpp:643-644` missed this because it hand-wrote `"Done":["First","Mine"]` as a JSON array instead of round-tripping through `FTripBook::Write()` / `FTripBook::Read()`.
- **How to trigger:** Complete any Road Trip challenge, dare, route unlock, card unlock, or trick on Device A, cloud-sync, and open the game on Device B. `Totals`, `Money`, and `Bought` sync, while every entry in `Done` and `Tricks` is missing on Device B (leaving unlocked content locked).
- **Suggested fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/ModeTrophies.cpp
  +++ b/Game/Source/WipeoutBuggy/ModeTrophies.cpp
  @@ -311,18 +311,15 @@ namespace
   			if (const FObj Theirs = At(Theirs_, TEXT("Notes")))
   				for (const auto& One : Theirs->Values) if (One.Key.StartsWith(TEXT("Ladder."))) bChanged |= Most(*Open(Mine, TEXT("Notes")), Theirs, One.Key);
   			// Unlocked routes, dares and tricks come from both computers.
  -			for (const TCHAR* Part : { TEXT("Done"), TEXT("Tricks") })
  +			for (const TCHAR* Part : { TEXT("Done"), TEXT("Tricks") })
   			{
  -				const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
  -				if (!Theirs.TryGetArrayField(Part, List)) continue;
  -				TArray<TSharedPtr<FJsonValue>> All;
  -				if (const TArray<TSharedPtr<FJsonValue>>* Have = nullptr; Mine.TryGetArrayField(Part, Have)) All = *Have;
  -				TSet<FString> Seen;
  -				FString S;
  -				for (const TSharedPtr<FJsonValue>& V : All) if (V && V->TryGetString(S)) Seen.Add(S);
  -				const int32 Was = All.Num();
  -				for (const TSharedPtr<FJsonValue>& V : *List) if (V && V->Type == EJson::String && V->TryGetString(S) && !S.IsEmpty() && !Seen.Contains(S)) { All.Add(MakeShared<FJsonValueString>(S)); Seen.Add(S); }
  -				if (All.Num() != Was) { Mine.SetArrayField(Part, All); bChanged = true; }
  +				if (const FObj Src = At(Theirs_, Part))
  +				{
  +					const TSharedRef<FJsonObject> Dst = Open(Mine, Part);
  +					for (const auto& One : Src->Values) bChanged |= Most(*Dst, Src, One.Key);
  +				}
   			}
  ```
  (Also update `BookOfTwo()` in `harness/TrophyTests.cpp:643-652` to use real `FTripBook` object JSON.)

### 2. Missing, reset, or rolled-back mode save permanently locks `bAll` achievements via unclamped `Given`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:348-356` (`ProfileSaved`), `376` (`Now`), `435` (`ForgetAll`).
- **Severity:** Critical — permanently breaks `bAll` achievements across all four modes when one mode's save is deleted, lost, rolled back, or reset (`FTripBook::Forget()`, `StartFresh()`, or corrupt-file fallback).
- **What is wrong:** `Given` (persisted in `Trophies.json`) stores baseline offsets subtracted in `Now(T)`: `Numbers.Has.FindRef(T.Stat) - Given.FindRef(T.Stat)`.
  1. `ProfileSaved()` only shrinks `Given` when `bAsked == true` (line 348). On startup (`bAsked == false`), `Given` is never clamped to `Numbers.Has`.
  2. `ProfileSaved()` only adjusts `Given` for Wipeout `UProfile` stats — it **never** shrinks `Given` for `TowerDefense` (`Tide.json`) or `RoadTrip` (`RoadTripBook.json`) stats even while running.
  3. `ForgetAll()` populates `Given = Numbers.Has` for every stat across all 4 modes. If any mode's save is later missing, corrupted, or reset, `Numbers.Has[Stat]` drops to `0` while `Given[Stat]` keeps the old baseline. Every `bAll` achievement (`CarsAll`, `DriversAll`, `StarsAll`, `MapsWonHard`, `HatsAll`, `SupersAll`, `MergesAll`, `TideAll`, `RoutesAll`, `DaresAll`, etc.) then caps at `Totals - Given < Totals`, making it **permanently unobtainable**.
- **How to trigger:** Populate `Given` (via F1 `Forget all achievements` or F1 unlock/restore), then delete or reset `RoadTripBook.json` or `Tide.json` (or `Profile.json` before launch). Re-earn every route/car/star from scratch: `Now(T)` stops short of `Need(T)` by `Given[Stat]`.
- **Suggested fix:** Clamp `Given` against `Numbers.Has` inside `FTrophies::Ask()` after all providers run:
  ```diff
  --- a/Game/Source/WipeoutBuggy/Trophies.cpp
  +++ b/Game/Source/WipeoutBuggy/Trophies.cpp
  @@ -338,6 +338,16 @@ void FTrophies::Ask()
   	Numbers = FTrophyNumbers();
   	for (const auto& P : Providers()) P.Value(Numbers);
   	bAsked = true;
  +	for (auto It = Given.CreateIterator(); It; ++It)
  +	{
  +		const double Have = Numbers.Has.FindRef(It.Key());
  +		if (Have < It.Value())
  +		{
  +			if (Have <= 0.) It.RemoveCurrent();
  +			else It.Value() = Have;
  +			bDirty = true;
  +		}
  +	}
   }
  ```

### 3. `StoreApple.cpp` presents Game Center sign-in UI off the main thread and exceeds iCloud KVS's 64 KB per-key limit
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:33-40, 145`.
- **Severity:** Critical on iOS — UIKit main-thread crash/assertion on Game Center sign-in, and silent iCloud save drop above 64 KB.
- **What is wrong:**
  1. **UIKit call off main thread (lines 33–40):** GameKit invokes `GKLocalPlayer.authenticateHandler` on an arbitrary background thread. Line 38 calls `[[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet animated:YES completion:nil];` directly inside the handler without dispatching to `dispatch_get_main_queue()`. On iOS, calling `UIViewController` presentation off the main thread triggers UIKit's main-thread sanitizer / undefined behavior or crash.
  2. **iCloud KVS per-key limit exceeded (line 145):** `if (!bCloud || Text.Len() > 200000) return false;` assumes a 200 KB per-key cap, citing `SmallFilesToo` (~5 KB). However, Apple's `NSUbiquitousKeyValueStore` enforces a hard **64 KB (`65536` UTF-8 bytes) per-key limit** (1 MB total across all keys), and `SmallFilesToo` (`harness/TrophyTests.cpp:566-570`) only populated Wipeout `Profile` + `Trophies` without mature `RoadTripBook.json` (`Done`/`Totals`/`Bought`/`Paid`/`Notes`/`CarWins`/`CarBest`/`Bests`), `Tide.json`, or `RaceClub`. If a combined multi-mode letter exceeds 65,536 UTF-8 bytes, iCloud KVS silently drops the write while `PutLetter()` returns `true`.
- **How to trigger:** (1) Launch on iOS with `GameCenter=1` when not yet signed into Game Center (handler fires with `Sheet != nil` on background thread). (2) Sync a mature multi-mode save whose UTF-8 letter exceeds 65,536 bytes on iOS.
- **Suggested fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/StoreApple.cpp
  +++ b/Game/Source/WipeoutBuggy/StoreApple.cpp
  @@ -35,7 +35,10 @@ public:
   			if (Sheet)
   			{
   				// Apple's own sign-in. It comes once, and whoever closes it is asked again in the settings of the phone only.
  -				[[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet animated:YES completion:nil];
  +				dispatch_async(dispatch_get_main_queue(), ^{
  +					[[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet animated:YES completion:nil];
  +				});
   				return;
   			}
  @@ -142,8 +145,9 @@ public:
   	virtual bool PutLetter(const FString& From, const FString& Text) override
   	{
   		// All devices together get 1 MB. A letter of a full save is about 5 kB, see harness/TrophyTests.cpp.
  -		if (!bCloud || Text.Len() > 200000) return false;
  -		[Cloud setString:IdOf(Text) forKey:IdOf(LetterKey + From)];
  +		NSString* Value = IdOf(Text);
  +		if (!bCloud || [Value lengthOfBytesUsingEncoding:NSUTF8StringEncoding] > 65536) return false;
  +		[Cloud setString:Value forKey:IdOf(LetterKey + From)];
   		return true; // Apple sends it when it likes. Until then it's safe on the phone
   	}
  ```

---

## High

### 4. Cross-mode Survival car unlocks create phantom free Wipeout garage points on cloud sync
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:187-200` (`UProfile::CostOf`), `Game/Source/WipeoutBuggy/Crossing.cpp:36-47` (`Crossing::Settle`), `Game/Source/WipeoutBuggy/CloudSaves.cpp:112, 274`.
- **Severity:** High — corrupts the Wipeout garage economy on cloud sync (up to ~37,100 phantom free points across buyable cars).
- **What is wrong:** `UProfile::CostOf()` sums `PriceOf(Car)` for every non-secret car in `unlocked.cars`, assuming each was purchased with Wipeout points. `Crossing::Settle()` unlocks top-ladder Survival cars into `UProfile` (`Me.Unlock("Car", C)`) for **0 points**.
  - On Device A, settling a Survival car raises `CostOf` by `PriceOf(Car)` with `points = 0`, so `CloudSaves::Stamp` stamps `Gross = points + CostOf = PriceOf(Car)` into Device A's share.
  - When synced to Device B (where `Crossing::Settle()` also settles the same Survival car, or where Device B had its own `points`), each device stamps `CostOf` into its own `shares[device].points`. `ShareOf(Gross) - CostOf` then turns the free cross-mode unlock into **spendable Wipeout garage points** equal to the full price of every crossed car.
- **How to trigger:** Complete a car's Survival ladder on Device A (for an unowned Wipeout car), sync to Device B, trigger `Crossing::Settle()` on Device B and save, then sync back. Wipeout `points` increases by the car's Wipeout price without playing Wipeout.
- **Suggested fix:** Record cars unlocked via `Crossing::Settle()` in a separate array (e.g. `unlocked.crossedCars`) or exclude cars where `Crossing::CarWon()` is true unless explicitly recorded as bought with points, so `CostOf()` only sums cars actually paid for with Wipeout points.

### 5. Cloud sync leaks old-era `RoadTrip` and `TowerDefense` saves across a "Start Fresh" era boundary
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:362-390` (`FCloudSaves::Join`).
- **Severity:** High — breaks "Start Fresh" across devices and resurrects old crossed cars, drivers, and Gnorman into a brand-new Wipeout save.
- **What is wrong:** `FCloudSaves::Join()` gates `Profile`, `hats`, and `met` on `if (bSameEra)` (lines 377–380), **but does NOT gate `modes` (`RoadTrip` and `TowerDefense`) on `bSameEra` (line 388):**
  ```cpp
  if (const FObj All_ = At(*L.Root, TEXT("modes"))) for (const auto& M : Modes()) if (const FObj Theirs = At(*All_, M.Key.ToString())) M.Value.Read(*Theirs);
  ```
  1. When a player starts fresh on Device A (Era 2), Device B's older Era 1 letter still merges its old `RoadTrip` and `TowerDefense` saves into Device A.
  2. Immediately afterward, `Crossing::Settle()` reads those merged saves and unlocks old cars, drivers, and Gnorman back into Device A's brand-new Era 2 `Profile`.
  3. On line 364, `IsEmpty(*Profile)` only checks Wipeout's `Profile` fields (`points`, `rounds`, `stars`, `raceClub`). If Device B only played Survival or Tower Defense (never Wipeout), `IsEmpty(*Profile)` is `true`, silently jumping Device B to Era 2 without asking while keeping its Era 1 Survival/TD saves and then posting them under Era 2.
- **How to trigger:** Play Survival/Tower Defense on Devices A and B (Era 1). On Device A, choose Start Fresh (Era 2) and sync. Device B's Era 1 Survival and Tower Defense saves merge into Device A, and `Crossing::Settle()` re-unlocks those rewards in Wipeout.
- **Suggested fix:** Gate line 388 on `if (bSameEra)` (if Start Fresh resets the era across all modes) or give each mode its own era and ensure `IsEmpty()` also checks whether `RoadTrip`/`TowerDefense` have progress.

### 6. Cloud sync ignores updates from `TowerDefense`, `RoadTrip`, `Trophies`, `hats`, `met`, and `times` for `bAny` — and drops Tower Defense sync when `FTideBoard::Live` is open
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:333, 374-392` (`Join`), `Game/Source/WipeoutBuggy/Profile.cpp:170-185` (`TakeInCloud`), `Game/Source/WipeoutBuggy/ModeTrophies.cpp:173` (`ReadTide`).
- **Severity:** High — cloud sync silently skips checking/persisting newly synced mode and trophy progress and can drop Tower Defense cloud updates.
- **What is wrong:**
  1. In `CloudSaves.cpp:379-389`, merging `hats`, `met`, `times`, `modes`, or `trophies` never sets `bAny = true`. Only changes to Wipeout's `Profile` set `bAny`.
  2. In `UProfile::TakeInCloud()` (`Profile.cpp:179`), `if (!bCame) return false;` exits early whenever `bAny` is `false`: it skips `FTrophies::Get().Look()` (so achievements unlocked by summed `Counts` like `Kilometres`, `PlaySeconds`, `PassportDays`, or synced `RoadTrip`/`TowerDefense` stats don't trigger on sync), skips `FTrophies::Get().Keep()` (leaving `Trophies.json` dirty only in memory), and makes F1 "Look for news now" report "Nothing new".
  3. In `CloudSaves.cpp:333`, `SeenNews = Store.News();` runs unconditionally at the start of `Join()`. If `TakeInCloud()` is invoked while `FTideBoard::Live != nullptr` (e.g. via F1 while in Tower Defense), `ModeTrophies.cpp:173` (`ReadTide`) silently returns without merging (`if (FTideBoard::Live) return;`). Because `SeenNews` already advanced, `HasNews()` returns `false` after leaving Tower Defense back to the Title screen, so that Tower Defense update is missed until restart or another external cloud event.
- **How to trigger:** Play only Tower Defense or Road Trip on Device B and sync. On Device A (unchanged Wipeout `Profile`), `TakeInCloud()` returns `false` and neither calls `FTrophies::Look()` nor persists `Trophies.json`.
- **Suggested fix:** Return `bool` from `Mode.Read()` and `FTrophies::TakeIn()`, OR them into a `bTrophiesOrModesChanged` flag that triggers `FTrophies::Get().Look()` and `Keep()` even when Wipeout `Profile` didn't change; record a pending flag whenever `ReadTide` defers due to `FTideBoard::Live != nullptr` so it merges once Tower Defense closes.

### 7. `FTrophyWatch::Watch` runs during Road Trip (`ARoadTrip`), cross-contaminating Wipeout achievements and double-counting `Kilometres`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:477-584` (`FTrophyWatch::Watch`), called from `Game/Source/WipeoutBuggy/MenuScreens.cpp:159`.
- **Severity:** High — playing Survival/Road Trip unlocks Wipeout-only achievements and double-counts distance driven.
- **What is wrong:** `ARoadTrip` subclasses `ARoundGame`, and `SMenuScreens::Watch()` (`MenuScreens.cpp:159`) passes `*Round` directly to `TrophyEyes.Watch(*Round, ...)`. Line 551 checks `!Round.IsA<ARoadTrip>()` for Barefoot, confirming `Watch()` runs every frame during Road Trip — yet **no other counter or best in `Watch()` excludes `ARoadTrip`**:
  - `WavesCleared` and `IdleWaves` increment during Road Trip.
  - `BossLandings`, `ItemHits`, `RamsInRound` (500 rams — Wipeout `Skill` achievement, trivial in Road Trip), `BiggestCrowd` (1,500), `LongestAir` (4 s), `FlipsInRound`, `EvolvedAtOnce`, `SeaDives`, and `DriftSeconds` all record Road Trip gameplay into Wipeout achievements.
  - **`Kilometres` is double-counted:** Road Trip records its own distance in `TripBook` (`TripKilometres` -> `TripFar`), and `Trophies.cpp:580` ALSO adds `Metres / 1000.` into Wipeout's `Kilometres` (`FarDrive`).
- **How to trigger:** Play Survival/Road Trip for a few minutes and ram surfers or drive into water. Wipeout achievements (`RamRound`, `FirstWave`, `FarDrive`, `DriftHour`, etc.) progress and unlock.
- **Suggested fix:** Return early at the top of `FTrophyWatch::Watch()` when `Round.IsA<ARoadTrip>()` (or split global driving stats like `SeaDives`/`DriftSeconds` explicitly if intended to count in Survival, while excluding all Wipeout-only stats and `Kilometres`).

### 8. Passport Victory Shows (`AGiftShow`) never play when winning Survival (`ARoadTrip`)
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:74` (`AGiftShow::HasWon`), compared with `Game/Source/WipeoutBuggy/TripHunt.cpp:362`.
- **Severity:** High — an entire category of Passport gifts ("After a win" Victory Shows) never triggers in Survival.
- **What is wrong:** `AGiftShow::HasWon()` checks:
  ```cpp
  if (TActorIterator<ARoundGame> It(GetWorld()); It) return It->HasSetup() && !It->bQuiet && !It->FromMoment() && It->GetPhase() == ERoundPhase::Won;
  ```
  `ARoadTrip` never sets `Phase = ERoundPhase::Won` — winning a trip sets `bWonTrip = bAtFinish = true` (`TripHunt.cpp:362`) while `Phase` remains `ERoundPhase::Fighting`. Therefore `HasWon()` always returns `false` in Survival.
- **How to trigger:** Equip any Victory Show gift in Passport, win a Survival trip (20 min + 6 bosses). No Victory Show plays.
- **Suggested fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/GiftShow.cpp
  +++ b/Game/Source/WipeoutBuggy/GiftShow.cpp
  @@ -1,6 +1,7 @@
   #include "GiftShow.h"
   #include "Arsenal.h"
   #include "BuggyPawn.h"
  +#include "RoadTrip.h"
   #include "CarEffects.h"
  @@ -71,7 +72,11 @@ bool AGiftShow::HasWon()
   		const FRacer* Me = It->GetPlayer();
   		return Me && !It->IsTest() && It->GetPhase() == ERacePhase::Done && Me->bFinished && Me->Place == 1;
   	}
  -	if (TActorIterator<ARoundGame> It(GetWorld()); It) return It->HasSetup() && !It->bQuiet && !It->FromMoment() && It->GetPhase() == ERoundPhase::Won;
  +	if (TActorIterator<ARoundGame> It(GetWorld()); It)
  +	{
  +		if (const ARoadTrip* Trip = Cast<ARoadTrip>(*It)) return Trip->HasSetup() && !Trip->bQuiet && Trip->bWonTrip;
  +		return It->HasSetup() && !It->bQuiet && !It->FromMoment() && It->GetPhase() == ERoundPhase::Won;
  +	}
   	return false;
   }
  ```

### 9. Survival Barefoot requires the switch (contradicts spec) AND Survival cloud sync double-counts Ladder totals / drops Daily medals / uses F1 price multiplier
- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:328`; `Game/Source/WipeoutBuggy/ModeTrophies.cpp:124, 313`; `Game/Source/WipeoutBuggy/TripLadders.cpp:224-229, 241, 324`; `Game/Source/WipeoutBuggy/TripDaily.cpp`.
- **Severity:** High — breaks the Barefoot spec in Survival and corrupts Ladder totals / drops Daily medals on cloud sync.
- **What is wrong:**
  1. **Barefoot without switch broken (`TripDares.cpp:328`):** `Barefoot::Win("Survival", ...)` only runs when `Mine == "Barefoot"` (the switch was turned on). A player with nothing bought in the Survival shop, no ladder steps, and no dare trophies who wins a Medium/Hard route *without* flipping the switch earns no footprint — contradicting `Barefoot.h:10` ("Somebody who wins with nothing bought leaves one without the switch too") and Wipeout (`Trophies.cpp:551`), Tower Defense (`TideBoard.cpp:86`), and Races (`RaceClub.cpp:273`).
  2. **Ladder double-counting on cloud sync (`ModeTrophies.cpp:313` + `TripLadders.cpp:224-229`):** `MergeBook()` only merges `Notes` keys starting with `"Ladder."` (e.g. `Ladder.Buggy`), omitting the baseline `Notes` keys `LadderSteps`, `LadderFullCars`, `LadderFullDrivers`, `LadderRules`, and `LadderRule.*` (as well as `TripDaily`'s `Day@*` and `Week@*` medal notes). On Device B, after `Ladder.Buggy` syncs from Device A, `Notes["LadderSteps"]` is still `0`. On Device B's next trip, `TripLadders::End()` computes `Delta = Steps - 0`, **double-counting every synced ladder step into `Totals` (`Ranks`, `FullCars`, `FullDrivers`, `CarRules`)** and syncing those inflated totals back to Device A.
  3. **Live F1 `TripSettings::Prices` in cloud money math (`ModeTrophies.cpp:124`):** `Spent(B)` multiplies owned shop items by live F1 `TripSettings::Prices` instead of base prices, corrupting cloud money reconciliation whenever `TripSettings::Prices != 1.f`.
- **How to trigger:** (1) On a fresh Survival save, win CoastRoad on Medium with Barefoot OFF -> no footprint. (2) Advance ladder steps on Device A, sync to Device B, finish 1 trip on Device B -> `Totals["Ranks"]` double-counts Device A's steps. (3) Earn a Survival daily/weekly medal on Device A and sync -> `Day@*`/`Week@*` is missing on Device B.

### 10. `Footprints` total is under-counted after cloud sync across devices
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:284` (`FTrophies::TakeIn`), `Game/Source/WipeoutBuggy/Barefoot.cpp:17, 23`.
- **Severity:** High — `Bests["Footprints"]` lags behind the true union of footprints across devices.
- **What is wrong:** Individual footprints are stored in `Bests` as `Foot_<Mode>_<Place> = 1`, while the total is cached in `Bests["Footprints"] = Count()`. `FTrophies::TakeIn()` merges `Bests` with `max(Mine, Theirs)`. If Device A earns 5 footprints (`Footprints = 5`) and Device B earns 5 *different* footprints (`Footprints = 5`), after sync both devices hold 10 `Foot_*` entries (`Barefoot::Count() == 10`), **but `Bests["Footprints"]` stays `5`**.
- **How to trigger:** Earn barefoot footprints on different maps/routes/islands/cups on two devices and sync.
- **Suggested fix:** After line 284 in `FTrophies::TakeIn()`:
  ```diff
  --- a/Game/Source/WipeoutBuggy/Trophies.cpp
  +++ b/Game/Source/WipeoutBuggy/Trophies.cpp
  @@ -282,6 +282,8 @@ void FTrophies::TakeIn(const FJsonObject& Theirs)
   			Each(Part(*All_, *Device), [&](FName N, double V) { More(Counts.FindOrAdd(Device), N, V); });
   		}
   	Each(Part(Theirs, TEXT("bests")), [&](FName N, double V) { More(Bests, N, V); });
  +	if (const int32 Feet = BestsLike(TEXT("Foot_")); Feet > Bests.FindRef("Footprints"))
  +		{ Bests.Add("Footprints", Feet); bDirty = true; }
  ```

---

## Medium

### 11. Selecting any owned horn in Passport plays BOTH the old horn and the new horn at the same time
- **Where:** `Game/Source/WipeoutBuggy/MenuPassport.cpp:255-260` (`GiftShelf`).
- **Severity:** Medium — unmistakable audio bug on every owned horn click.
- **What is wrong:**
  ```cpp
  // Horns can be listened to before somebody has them.
  if (GiftTab == int32(EGift::Horn)) PassportGifts::Honk(World(), bHas ? nullptr : G);
  if (!bHas) { if (GiftTab != int32(EGift::Horn)) Sound(TEXT("ui_denied"), 2); return; }
  PassportGifts::Wear(EGift(GiftTab), G ? G->Name : NAME_None);
  if (GiftTab == int32(EGift::Horn)) PassportGifts::Honk(World()); else Sound(TEXT("ui_click"), 3);
  ```
  When clicking an owned horn (`bHas == true`), line 256 plays the **old** worn horn (and increments `Honks`!), line 258 equips the **new** horn, and line 259 immediately plays the **new** horn on top of it (incrementing `Honks` a second time for one click!).
- **How to trigger:** Open Passport -> Horns, click any owned horn or "The usual horn". Two horn sounds overlap immediately, and `Honks` increments by 2.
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

### 12. `HornBoo` uses `Ghost_Boo` (wrong case) and `FName` case-aliasing breaks case-sensitive sound loading
- **Where:** `data/passport_gifts.csv` (`HornBoo` row), `Game/Source/WipeoutBuggy/PassportGifts.cpp:129, 135`, `Game/Source/WipeoutBuggy/WeaponGhostCars.cpp:394`.
- **Severity:** Medium — `HornBoo` can play completely silent on case-sensitive platforms / cooked paks (iOS/Linux).
- **What is wrong:** Every `.wav` file and code sound reference (`WeaponGhostCars.cpp:326, 347`, `TideSound.cpp:39, 40`) is lowercase `ghost_boo_01`..`ghost_boo_07`. `data/passport_gifts.csv` has `Piece = Ghost_Boo` (the animation clip name from `WeaponGhostCars.cpp:394`). Furthermore, because `FPassportGift::Piece` is stored as `FName`, and Unreal's global `FName` table preserves the first-registered casing (`"Ghost_Boo"` from `WeaponGhostCars.cpp`), `G->Piece.ToString()` returns `"Ghost_Boo"` **even if the CSV is lowercased**, so `PassportGifts.cpp:135` calls `LoadObject(..., "/Game/Art/Sound/Ghost_Boo_01.Ghost_Boo_01")`.
- **How to trigger:** Preview or honk `HornBoo` in a cooked iOS or Linux build.
- **Suggested fix:** Lowercase the sound base in `PassportGifts.cpp:129` (`const FString Base = G ? G->Piece.ToString().ToLower() : FString(TEXT("title_honk"));`) and change `Ghost_Boo` to `ghost_boo` in `data/passport_gifts.csv`.

### 13. `UTrophyDesk` leaks an `STrophySign` viewport widget on every toast and stacks duplicates
- **Where:** `Game/Source/WipeoutBuggy/TrophyDesk.cpp:83, 97`.
- **Severity:** Medium — leaks a viewport Slate widget on every achievement/gift toast and stacks expired signs behind new ones.
- **What is wrong:** Line 83 mounts `Board` via `View->AddViewportWidgetContent(Board.ToSharedRef(), 950)`, but line 97 clears `Board.Reset(); HungIn.Reset();` **without calling `View->RemoveViewportWidgetContent(Board.ToSharedRef())`**. Because the viewport keeps its own `TSharedRef`, old `STrophySign` widgets remain attached forever.
- **How to trigger:** Trigger two or more achievement toasts in one session (or F1 `Give` twice).
- **Suggested fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/TrophyDesk.cpp
  +++ b/Game/Source/WipeoutBuggy/TrophyDesk.cpp
  @@ -94,7 +94,11 @@ void UTrophyDesk::Tick(float Dt)
   	AGiftShow::Watch(GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr);
   	if (Board)
   	{
   		if ((ShownFor += Dt) < SignStays) return;
  -		Board.Reset(); HungIn.Reset();
  +		if (UGameViewportClient* View = HungIn.Get()) View->RemoveViewportWidgetContent(Board.ToSharedRef());
  +		Board.Reset(); HungIn.Reset();
   	}
  ```

### 14. Cloud sync overwrites an in-progress Barefoot Race Cup's `shoes` flag and can lower `count.trophies`
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:137, 271` (`MergeClub`, `Merge`), `Game/Source/WipeoutBuggy/RaceClub.cpp:210, 271, 273, 349`.
- **Severity:** Medium — syncing between devices silently invalidates a Barefoot race cup in progress.
- **What is wrong:**
  1. `RaceClub` stores whether any garage upgrades were used in the current cup in `raceClub.marks.shoes` (`0` or `1`). `MergeClub()` merges every key in `raceClub.marks` (except `count.*`, `daily.place`, `daily.time`) using `Most()`. If Device A drove an upgraded cup (`shoes = 1`), syncing onto Device B halfway through a Barefoot cup (`shoes = 0`) overwrites `shoes` to `1`, silently denying the Races Barefoot footprint.
  2. `CloudSaves.cpp:271` recomputes `raceClub.marks["count.trophies"]` as the count of unique `cup.* > 0` keys, whereas `RaceClub.cpp:271` increments `count.trophies` on every medal tier upgrade (Bronze -> Silver -> Gold), so cloud sync can reduce `count.trophies`.
- **Suggested fix:** Exclude `"shoes"` from `MergeClub` (keep it local to the in-progress cup just like `raceClub.cup`).

### 15. Victory Show particles freeze mid-air when the show ends without a worn Roof gift
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:96, 103, 158`.
- **Severity:** Medium — confetti/firework/fountain particles freeze permanently on screen after `ShowSeconds` (8 s).
- **What is wrong:** When `Age > ShowSeconds`, `DrawShow()` sets `Age = -1.f` (line 158). On the next frame, `Tick()` hits `if (!Up && Age < 0.f && Worn.IsNone()) return;` (line 96) *before* `Fx->Advance(Dt); Fx->Draw();` (line 103). With no Roof gift worn, `Fx` stops ticking while particles are still alive, leaving them frozen mid-air.
- **How to trigger:** Unequip any Roof gift, equip `ShowConfetti`/`ShowFireworks`/`ShowFountains`, win a round or race, wait 8 seconds.
- **Suggested fix:** Clear `Fx` when stopping (or continue advancing `Fx` until its remaining particles expire before early-returning).

### 16. `RoundOfWeek::Ended` records `WeekWave` even when F1-spoiled, and loses credit across Sunday→Monday midnight
- **Where:** `Game/Source/WipeoutBuggy/RoundOfWeek.cpp:35-42, 50-58`.
- **Severity:** Medium — spoiled F1 rounds record `WeekWave`, and legit Sunday-night rounds lose credit after midnight.
- **What is wrong:**
  1. Line 52 calls `FTrophies::Get().Best("WeekWave", Round.Wave());` **before** line 53 checks `if (Mine.IsSpoiled()) return;`.
  2. `Is(Round)` (line 40) compares `Round.GetSetup()` against `Pick()` (the *current* week when the round ends). Starting Sunday 23:50 and winning Monday 00:05 makes `Is(Round)` return `false`, losing both `WeekWave` and `Passport::DayDone("Wipeout")`.
- **Suggested fix:** Move `if (Mine.IsSpoiled()) return;` above line 52, and tag `FRoundSetup` with the week index when the round starts.

### 17. `Passport::Watch` banks previous game's idle `Waiting` time at the start of the next game, and `ModesPlayed` doesn't backfill pre-passport saves
- **Where:** `Game/Source/WipeoutBuggy/Passport.cpp:71, 79-80, 91-93`.
- **Severity:** Medium — inaccurate playtime accounting and `0 of 4` progress on existing saves.
- **What is wrong:**
  1. `Passport::Watch()` keeps `static double Waiting` across games without resetting `Waiting`, `Last`, or `Before` when `Mode_` becomes `NAME_None` (menus). Returning to the same mode later with a different `Progress` immediately banks up to `MostPause` (180 s) of leftover idle time from the previous session on frame 1.
  2. `Passport::ModesPlayed()` (lines 79–80) only checks `PlaySeconds_<Mode> > 0`. Players with existing pre-PR-890 saves who already played/beat all four modes start at `0 of 4` for `FourModes` until they enter each mode again. *(Flagged for design decision: whether backfill from existing mode saves is desired.)*
- **Suggested fix (for #1):** Reset `Waiting = 0.; Last = -1.; Before = NAME_None;` whenever `Mode_.IsNone()`.

### 18. `FTrophies::ProfileSaved` can overwrite a better cloud leaderboard score when local `Trophies.json` was missing
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:364`.
- **Severity:** Medium — loses a better synced leaderboard score on a fresh device install.
- **What is wrong:** When `bFirst` is true, line 364 calls `Scores.Add(B.Name, Old);` unconditionally instead of checking `B.IsBetter(Old, Existing)`. If `Cloud.Join()` imported a better score before `ProfileSaved()` ran with `bFirst == true`, the worse legacy `Old` score overwrites it.
- **Suggested fix:** Only write `Scores.Add(B.Name, Old)` if `!Scores.Contains(B.Name) || B.IsBetter(Old, Scores[B.Name])`.

### 19. Apple Game Center `Ask()` omits the player's own rank row when outside the top 10, and never refreshes `bCloud` on iCloud account change
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:47-52, 113-120`.
- **Severity:** Medium on iOS.
- **What is wrong:**
  1. `loadEntriesForPlayerScope:range:NSMakeRange(1, 10)` returns the local player's entry separately in `Own` when they rank > 10. Lines 114–120 only iterate `Entries` and never append `Own` to `Rows`, so `MenuTrophies.cpp:325-329` (which pins the player's own row to the bottom of the leaderboard when `Own >= Lines`) never shows the player's rank outside the top 10 on iOS.
  2. `bCloud` is set once in the constructor (line 52) and never updated if `NSUbiquitousKeyValueStoreDidChangeExternallyNotification` fires with `NSUbiquitousKeyValueStoreAccountChange`.
- **Suggested fix:** After iterating `Entries` in `StoreApple.cpp:120`, if `Own != nil` and no row has `R.bMe == true`, append `Own` with `R.bMe = true`.

---

## Low

### 20. `FTrophies::TakeIn` on higher `Era` leaves `Given` unset, causing Device B to immediately re-earn forgotten achievements
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:264-269`.
- **Severity:** Low (F1 testing path).
- **What is wrong:** When Device A runs F1 `ForgetAll()` (bumping `Era` and setting `Given = Numbers.Has`), Device B's `TakeIn()` resets `Earned`, `Counts`, `Bests`, `Scores`, `Sent`, but does not update `Given = Numbers.Has`. On the next `Look()`, Device B re-earns every save-derived achievement from its local saves and syncs them back to Device A.

### 21. `ARaceDirector::DressPlayer` leaves `FRaceClub::bShoes = false` on F1 full-car stage
- **Where:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:308-315`.
- **Severity:** Low (F1/setup full-car path).
- **What is wrong:** When `Stage == 2` (`bFullCar` or F1 full car), `bGarage` is `false`, so `Bought` is empty and `FRaceClub::bShoes` stays `false` even though `RaceLevels = FCarModel::Levels(2)` gives a fully upgraded car. (Set `FRaceClub::bShoes = Stage == 2;` before the `Bought` loop.)

### 22. Tower Defense horn is hardcoded to `EKeys::N` instead of `EAct::Horn`
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:841`.
- **Severity:** Low.
- **What is wrong:** `else if (Key == EKeys::N) AGiftShow::Honk(M.World());` ignores any custom binding for `EAct::Horn` (and provides no gamepad horn binding in Tower Defense). Note `EKeys::T` is already bound to `Aim()` on line 840 in Tower Defense, so rebinding or checking `FGameSettings::Get().Uses(EAct::Horn, Key)` when it does not conflict with `Aim` (or documenting the TD-specific key) would avoid mismatch.

### 23. Phone Achievements page does not fit cloud status text to available width
- **Where:** `Game/Source/WipeoutBuggy/MenuTrophies.cpp:170`.
- **Severity:** Low (visual overflow on phone).
- **What is wrong:** `PhoneTrophies()` draws `FCloudSaves::Get().Says()` with plain `P.Text(...)` rather than `Fitted(...)` (unlike desktop line 224), so long messages like `"Your other computer has a newer version of the game. Update this one, and both come together again."` can run off the right edge of a phone screen.

### 24. Cosmetic Passport VFX and horns draw from the global `FMath::RandRange` / `FRandRange` stream during live rounds
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:21, 182, 188, 212`; `Game/Source/WipeoutBuggy/PassportGifts.cpp:128`.
- **Severity:** Low (determinism hazard).
- **What is wrong:** Calling global `FMath::RandRange` / `FRandRange` inside `PassportGifts::Honk()` and `AGiftShow::DrawShow()` advances the shared global RNG stream during gameplay whenever a player honks or plays a victory show. Use a local `FRandomStream` for cosmetic horn/show randomness so visuals and audio cannot perturb gameplay RNG.
