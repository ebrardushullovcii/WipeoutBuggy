# Review of PR 890: One Passport for All Four Modes

**Scope reviewed (checkpoint 1 — Parts 1–4 of 6):**
- **Read in full:** `docs/four-modes.md`, `docs/store-features.md`, `data/passport.csv`, `data/passport_gifts.csv`, `data/boards.csv`, `data/trophies.csv` (lines 45–95), `Passport.h/.cpp`, `PassportGifts.h/.cpp`, `Crossing.h/.cpp`, `Barefoot.h/.cpp`, `GiftShow.h/.cpp`, `RoundOfWeek.h/.cpp`, `Today.h`, `SafeFile.h/.cpp`, `SaveSteps.h/.cpp`, `CloudSaves.h/.cpp`, `Profile.h/.cpp`, `ModeTrophies.h/.cpp`, `Trophies.h/.cpp`, `TrophyDesk.h/.cpp`, `TrophyPage.cpp`, `Stores.h/.cpp`, `StoreSteam.cpp`, `StoreApple.cpp`, `Arsenal.h`, `GameData.cpp`, `GameSettings.h`, `RoundGame.h`, `RaceClub.h/.cpp`, `RaceClubSigns.cpp`, `RaceDirector.cpp`, `TripBook.h/.cpp`, `TripDaily.cpp`, `TripDares.cpp`, `TripLadders.cpp`, `TripAlbum.cpp`, `TripMeta.cpp`, `TripRoutePage.cpp`, `TripScreens.cpp`, `TripStop.cpp`, `TideBoard.h/.cpp`, `TideClub.cpp`, `TideCareer.cpp`, `TideIslesPage.cpp`, `TidePages.cpp`, `TideShelf.cpp`, `TideTalentShow.cpp`.
- **Not yet read (next checkpoints):** Part 5 (Menus, UI, Input, Phone & F1: `MenuPassport*.cpp`, `MenuToday.cpp`, `MenuTrophies.cpp`, `MenuTrophyTest.cpp`, `MenuScreens.*`, `MenuContinue.cpp`, `MenuPhone.cpp`, `MenuPrep.cpp`, `MenuRaceClub.cpp`, `MenuResults.cpp`, `MenuWayRaces.cpp`, `MenuTest.*`, `ButtonBindings.inl`, `TouchControls.cpp`, `TunePanel.*`); Part 6 (Build, Stores, Data Checks, Shims & Harness Tests: `WipeoutBuggy.Build.cs`, `DefaultGame.ini`, `.github/workflows/build-check.yml`, `sim/check-data.mjs`, `sim/passport.mjs`, `stores/*`, `harness/*`, `data/garage_points.csv`, `data/trophies.csv` lines 1–44, remaining `docs/*`).
- **Testing:** Read-only code review (no build or runtime execution).

Findings are ordered **worst first**.

---

## Critical

### 1. Road Trip cloud sync silently drops all `Done` unlocks/dares/challenges and `Tricks` (wrong JSON type)
- **Where:** `Game/Source/WipeoutBuggy/ModeTrophies.cpp:314-327` (`MergeBook`), compared with `Game/Source/WipeoutBuggy/TripBook.cpp:154-163, 197, 212`.
- **Severity:** Critical — guaranteed data loss on every Road Trip cloud sync.
- **What is wrong:** `FTripBook::Write()` writes `Done` (completed challenges, unlocked routes, cards, features, dares, cars) and `Tricks` (evolved weapon/trick flags) as **JSON objects** mapping name to `1` (`{"CoastRoad": 1, ...}`), and `FTripBook::Read()` reads them via `TryGetObjectField`. However, `MergeBook()` in `ModeTrophies.cpp` tries to read both fields with `TryGetArrayField`:
  ```cpp
  for (const TCHAR* Part : { TEXT("Done"), TEXT("Tricks") })
  {
      const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
      if (!Theirs.TryGetArrayField(Part, List)) continue;
  ```
  On every real `RoadTripBook.json`, `TryGetArrayField` returns `false`, so `Done` and `Tricks` are **never merged**.
- **How to trigger:** Complete any Road Trip dare, route unlock, card unlock, or trick on Device A, let cloud sync run, and open the game on Device B. `Totals`, `Money`, and `Bought` sync, but every entry in `Done` and `Tricks` is missing on Device B (and locked content stays locked).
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

### 2. Missing, reset, or rolled-back mode save permanently locks `bAll` achievements via unclamped `Given`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:348-356` (`ProfileSaved`), `376` (`Now`), `435` (`ForgetAll`).
- **Severity:** Critical — permanently breaks achievements across all four modes when one mode's save is deleted, lost, rolled back, or reset (`FTripBook::Forget()`, `StartFresh()`, or corrupt file fallback).
- **What is wrong:** `Given` (persisted in `Trophies.json`) stores baseline offsets subtracted in `Now(T)`: `Numbers.Has.FindRef(T.Stat) - Given.FindRef(T.Stat)`.
  1. `ProfileSaved()` only shrinks `Given` when `bAsked == true` (line 348). On startup (`bAsked == false`), `Given` is never clamped to `Numbers.Has`.
  2. `ProfileSaved()` only adjusts `Given` for Wipeout `UProfile` stats — it **never** shrinks `Given` for `TowerDefense` (`Tide.json`) or `RoadTrip` (`RoadTripBook.json`) stats even while running.
  3. `ForgetAll()` populates `Given = Numbers.Has` for every stat across all 4 modes. If any mode's save file is later missing, corrupted, or reset (e.g., `RoadTripBook.json` deleted or `FTripBook::Forget()`), `Numbers.Has[Stat]` drops to `0` while `Given[Stat]` stays at the old value. Every `bAll` achievement (`CarsAll`, `DriversAll`, `StarsAll`, `TideAll`, `RoutesAll`, `DaresAll`, etc.) then caps at `Totals - Given < Totals`, making it **permanently unobtainable**.
- **How to trigger:** Run F1 `Forget all achievements` (or otherwise have non-zero `Given` in `Trophies.json`), then delete or reset `RoadTripBook.json` or `Tide.json` (or `Profile.json` before launch). Re-earn every route/car/star from scratch: `Now(T)` stops short of `Need(T)` by `Given[Stat]`.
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

### 3. `StoreApple.cpp` uses Objective-C++ in a `.cpp` file and exceeds iCloud KVS 64 KB per-key limit
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:6, 12, 33, 45, 75, 90, 145`.
- **Severity:** Critical on iOS/macOS Apple builds (compile break if compiled as C++, plus silent iCloud save failure above 64 KB). *(Note: `WipeoutBuggy.Build.cs` not yet checked in checkpoint 1; file-extension issue will be cross-checked against `Build.cs` in Part 6.)*
- **What is wrong:**
  1. `StoreApple.cpp` contains Objective-C++ (`#import <GameKit/GameKit.h>`, `[GKLocalPlayer localPlayer]`, ObjC blocks `^(...)`, `@[...]`, `retain`/`release`) in a `.cpp` file rather than `.mm`. Unless UBT explicitly overrides language mode for this file, Clang compiles `.cpp` as C++ and fails on iOS.
  2. Line 145 caps a single cloud letter at `200000` characters (`if (!bCloud || Text.Len() > 200000) return false;`), but Apple's `NSUbiquitousKeyValueStore` enforces a hard **64 KB (`65536` UTF-8 bytes) per-key limit** (1 MB total across all keys). A letter containing `Profile` + `RoadTrip` + `TowerDefense` + `Trophies` + `hats` + `met` + `times` exceeding 64 KB will be silently dropped by iCloud KVS while `Write()` still returns `true`.
  3. Lines 102–106: `Ask()` dispatches `Then` asynchronously onto the game thread capturing raw `L->Store` and caller's `Then` lambda without checking whether the caller (e.g. a Slate menu widget) is still alive. *(Caller lifetime to be verified in `MenuTrophies.cpp` in Part 5.)*
- **How to trigger:** (1) Compile for iOS. (2) Sync a mature save whose combined JSON letter exceeds 65,536 bytes on iOS iCloud KVS.

---

## High

### 4. Cross-mode Survival unlocks create phantom free Wipeout garage points on cloud sync
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:187-200` (`UProfile::CostOf`), `Game/Source/WipeoutBuggy/Crossing.cpp:36-47` (`Crossing::Settle`), `Game/Source/WipeoutBuggy/CloudSaves.cpp:112, 274`.
- **Severity:** High — corrupts the shared Wipeout garage economy on cloud sync (up to ~37,100 phantom free points).
- **What is wrong:** `UProfile::CostOf()` computes total garage spend by summing `PriceOf(Car)` for every non-secret car in `unlocked.cars`, assuming each was bought with Wipeout points. `Crossing::Settle()` unlocks top-ladder Survival cars into `UProfile` (`Me.Unlock("Car", C)`) for **0 points**.
  - When Device A unlocks a car via Survival ladder (`points = 0`, `CostOf = 2500`, so `Gross = 2500`) and syncs to Device B (which also has the Survival save or had `points = 1000`, `CostOf = 0`), `CloudSaves::Stamp` stamps `Gross = points + CostOf` into each device's share.
  - Because `Crossing::Settle()` runs independently on Device B after `ModeTrophies` merges `RoadTrip`, Device B's `CostOf` jumps by `2500` while Device A's share already recorded `2500` in `Gross`: `ShareOf(Gross) - CostOf` turns the free cross-mode unlock into **real spendable Wipeout points** (and if both devices settle the same crossed cars, each device stamps its own `CostOf` into its own `shares[device].points`, duplicating the car prices into the point balance).
- **How to trigger:** Reach top ladder step on an expensive car in Survival on Device A (not yet bought in Wipeout), sync to Device B, play a round/trigger `Crossing::Settle()` on Device B, then sync again. Wipeout `points` increases by the full Wipeout price of the crossed car(s).
- **Suggested fix:** Track cars unlocked for free (e.g., via `Crossing` / Survival) in a separate set in `Profile.json` (or exclude cars whose `Crossing::CarWon()` is true unless explicitly recorded as bought with points) so `CostOf()` only counts cars actually paid for with Wipeout points.

### 5. Cloud sync leaks old-era `RoadTrip` and `TowerDefense` saves across a "Start Fresh" era boundary
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:362-390` (`FCloudSaves::Join`).
- **Severity:** High — breaks "Start Fresh" across devices and resurrects old crossed cars/drivers/Gnorman into a brand-new Wipeout save.
- **What is wrong:** `FCloudSaves::Join()` gates `Profile`, `hats`, and `met` on `if (bSameEra)` (lines 377–380), **but does NOT gate `modes` (`RoadTrip` and `TowerDefense`) on `bSameEra` (line 388):**
  ```cpp
  if (const FObj All_ = At(*L.Root, TEXT("modes"))) for (const auto& M : Modes()) if (const FObj Theirs = At(*All_, M.Key.ToString())) M.Value.Read(*Theirs);
  ```
  1. If a player starts fresh on Device A (Era 2), Device B's older Era 1 letter still merges its old `RoadTrip` and `TowerDefense` saves into Device A.
  2. Immediately afterward, `Crossing::Settle()` reads those merged Survival/Tower Defense saves and unlocks old cars, drivers, and Gnorman back into Device A's brand-new Era 2 `Profile`.
  3. Additionally, on line 364, `IsEmpty(*Profile)` only inspects Wipeout's `Profile` fields. If Device B only played Survival or Tower Defense (never Wipeout), `IsEmpty(*Profile)` is `true`, so Device B silently adopts Era 2 without prompting while keeping its Era 1 `RoadTrip`/`TowerDefense` saves, and then posts them under Era 2.
- **How to trigger:** Play Survival/Tower Defense on Device A and Device B (Era 1). On Device A, choose Start Fresh (Era 2) and sync. Device B's Era 1 `RoadTrip` and `TowerDefense` progress merges into Device A, and `Crossing::Settle()` re-unlocks those cars/drivers in Wipeout.
- **Suggested fix:** Gate `modes` merge on `if (bSameEra)` in `CloudSaves.cpp:388` (if `StartFresh` is meant to be an era boundary for modes too), or document and ensure `Crossing::Settle()` / `IsEmpty()` handle per-mode eras consistently.

### 6. Cloud sync ignores updates from `TowerDefense`, `RoadTrip`, `Trophies`, `hats`, `met`, and `times` — and permanently drops a `TowerDefense` sync if `FTideBoard::Live` is open
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:333, 374-392` (`Join`), `Game/Source/WipeoutBuggy/Profile.cpp:170-185` (`TakeInCloud`), `Game/Source/WipeoutBuggy/ModeTrophies.cpp:173` (`ReadTide`).
- **Severity:** High — cloud sync silently skips saving/checking newly synced mode & trophy data and can drop Tower Defense cloud updates until restart.
- **What is wrong:**
  1. In `CloudSaves.cpp:379-389`, merging `hats`, `met`, `times`, `modes`, or `trophies` never sets `bAny = true`. Only changes inside Wipeout `Profile` set `bAny`.
  2. In `UProfile::TakeInCloud()` (`Profile.cpp:179`), `if (!bCame) return false;` returns early when `bAny` is `false`: it skips `FTrophies::Get().Look()` (so achievements earned via summed `Counts` like `Kilometres`, `PlaySeconds`, `PassportDays`, or via synced `RoadTrip`/`TowerDefense` progress are not awarded on sync) and skips `FTrophies::Get().Keep()` (leaving `Trophies.json` dirty in memory until a later write or clean exit).
  3. In `CloudSaves.cpp:333`, `SeenNews = Store.News();` runs unconditionally at the start of `Join()`. If `FTideBoard::Live != nullptr` when `Join()` runs, `ModeTrophies.cpp:173` (`ReadTide`) silently returns without merging `TowerDefense` (`if (FTideBoard::Live) return;`). Because `SeenNews` was already updated, `HasNews()` becomes `false`, so leaving Tower Defense back to the Title screen will **not** re-run `Join()` and that Tower Defense cloud update is skipped until another cloud event or restart.
- **How to trigger:** Play only Tower Defense or Road Trip on Device B and sync. Open Device A (which has no Wipeout `Profile` changes): `TakeInCloud()` returns `false`, `FTrophies::Look()` does not fire for newly crossed thresholds, and if Tower Defense was open on Device A when the cloud notice arrived, the TD merge is silently skipped and `HasNews()` clears.
- **Suggested fix:** Have `Mode.Read()` and `FTrophies::TakeIn()` return `bool` (whether anything changed) and OR them into `bAny` (or run `FTrophies::Get().Look()` and `Keep()` after `Join()` whenever `FTrophies` changed); do not advance `SeenNews` if `ReadTide` had to defer due to `FTideBoard::Live != nullptr` (or mark a pending flag checked when `FTideBoard` closes).

### 7. `FTrophyWatch::Watch` runs during Road Trip (`ARoadTrip`), cross-contaminating Wipeout achievements and double-counting `Kilometres`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:477-584` (`FTrophyWatch::Watch`), called from `Game/Source/WipeoutBuggy/MenuScreens.cpp:159`.
- **Severity:** High — playing Survival/Road Trip unlocks Wipeout-specific achievements and double-counts distance driven.
- **What is wrong:** `ARoadTrip` subclasses `ARoundGame`, and `SMenuScreens::Watch()` (`MenuScreens.cpp:159`) passes `*Round` directly to `TrophyEyes.Watch(*Round, ...)`. Line 551 explicitly checks `!Round.IsA<ARoadTrip>()` for Barefoot, confirming `Watch()` executes every frame during Road Trip — yet **none of the other counters or bests check `!Round.IsA<ARoadTrip>()`**:
  - `WavesCleared` and `IdleWaves` increment during Road Trip (every 60 s wave tick).
  - `BossLandings`, `ItemHits`, `RamsInRound` (500 rams — Wipeout achievement, trivial in Road Trip), `BiggestCrowd` (1,500), `LongestAir` (4 s), `FlipsInRound`, `EvolvedAtOnce`, `SeaDives`, and `DriftSeconds` all record Road Trip gameplay into Wipeout/global achievements.
  - **`Kilometres` is double-counted:** Road Trip already tracks its own kilometres in `TripBook`, and `Trophies.cpp:580` ALSO adds `Metres / 1000.` into Wipeout's `Kilometres` stat!
- **How to trigger:** Play a Road Trip (Survival) session and drive/ram enemies for a few minutes. Wipeout achievements (`RamsInRound`, `WavesCleared`, `FarDrive`, `DriftSeconds`, etc.) progress and unlock from Road Trip.
- **Suggested fix:** Guard Wipeout-only tracking at the top of `FTrophyWatch::Watch()` (or in `MenuScreens.cpp:159`) with `if (Round.IsA<ARoadTrip>()) return;` (keeping any truly global driving stats like `SeaDives`/`DriftSeconds`/`FlipsInRound` only if explicitly intended for Survival, and never double-counting `WavesCleared`, `RamsInRound`, `CleanWins`, `SmallWins`, `RoundsLost`, or `Kilometres`).

### 8. Passport Victory Show (`AGiftShow`) never plays when winning Survival (`ARoadTrip`)
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:74` (`AGiftShow::HasWon`), compared with `Game/Source/WipeoutBuggy/TripHunt.cpp:362`.
- **Severity:** High — entire category of Passport gifts ("Victory show" rewards) is dead in one of the four modes.
- **What is wrong:** `AGiftShow::HasWon()` checks:
  ```cpp
  for (TActorIterator<ARoundGame> It(World); It; ++It) if (It->GetPhase() == ERoundPhase::Won) return true;
  ```
  `ARoadTrip` never transitions `Phase` to `ERoundPhase::Won` — winning a trip sets `bWonTrip = bAtFinish = true` (`TripHunt.cpp:362`) while `Phase` remains `ERoundPhase::Fighting`. Consequently `HasWon()` always returns `false` in Survival.
- **How to trigger:** Equip any Passport Victory Show gift, start a Survival trip, beat all 6 bosses and reach 20 minutes (`bWonTrip = true`). No victory show plays.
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
  @@ -71,7 +72,11 @@ bool AGiftShow::HasWon(UWorld* World)
   {
   	if (!World) return false;
  -	for (TActorIterator<ARoundGame> It(World); It; ++It) if (It->GetPhase() == ERoundPhase::Won) return true;
  +	for (TActorIterator<ARoundGame> It(World); It; ++It)
  +	{
  +		if (It->GetPhase() == ERoundPhase::Won) return true;
  +		if (const ARoadTrip* Trip = Cast<ARoadTrip>(*It); Trip && Trip->bWonTrip) return true;
  +	}
   	for (TActorIterator<ARaceDirector> It(World); It; ++It) if (It->IsFinished() && It->PlayerWon()) return true;
   	return false;
   }
  ```

### 9. Survival Barefoot footprint requires the switch (contradicts spec) AND Survival cloud sync double-counts Ladder totals / omits Daily medals
- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:328`; `Game/Source/WipeoutBuggy/ModeTrophies.cpp:124, 313`; `Game/Source/WipeoutBuggy/TripLadders.cpp:224-229, 241, 324`; `Game/Source/WipeoutBuggy/TripDaily.cpp`.
- **Severity:** High — breaks Barefoot promise in Survival and corrupts Ladder progress / loses Daily medals on cloud sync.
- **What is wrong:**
  1. **Barefoot without switch broken (`TripDares.cpp:328`):** `Barefoot::Win("Survival", ...)` is only called when `Mine == "Barefoot"` (the Barefoot switch is turned on). A player who owns nothing in the Survival shop (and has no ladder steps or dare trophies) and wins a Medium/Hard route *without* flipping the switch gets no Barefoot footprint — contradicting `Barefoot.h:10` ("Somebody who wins with nothing bought leaves one without the switch too") and the behavior of Wipeout (`Trophies.cpp:551`), Tower Defense (`TideBoard.cpp:86`), and Races (`RaceClub.cpp:273`).
  2. **Ladder double-counting on cloud sync (`ModeTrophies.cpp:313` + `TripLadders.cpp:224-229`):** `MergeBook` only copies `Notes` keys starting with `"Ladder."` (per-car step counts like `Ladder.Buggy`), skipping the baseline `Notes` keys `LadderSteps`, `LadderFullCars`, `LadderFullDrivers`, `LadderRules`, and `LadderRule.*` (as well as `TripDaily`'s `Day@*`/`Week@*` medal notes!). On Device B, after `Ladder.Buggy` syncs from Device A, `Notes["LadderSteps"]` is still `0`, so the next trip's `TripLadders::End` computes `Delta = Steps - 0`, **double-counting every synced ladder step into `Totals` (`Ranks`, `FullCars`, `FullDrivers`, `CarRules`)** and then syncing those inflated totals back to Device A.
  3. **F1 price tune corrupts cloud money math (`ModeTrophies.cpp:124`):** `Spent(B)` multiplies owned shop items by live `TripSettings::Prices` (an F1 tuning multiplier) instead of base CSV prices, so cloud money reconciliation produces wrong balances if F1 `Prices != 1.f`.
- **How to trigger:** (1) On a fresh Survival save, win CoastRoad on Medium with Barefoot switch OFF -> no footprint. (2) Advance 3 ladder steps on Device A, sync to Device B, finish 1 trip on Device B -> `Totals["Ranks"]` jumps by +3 extra (double-counted). (3) Win a Survival daily medal on Device A and sync -> `Day@*`/`Week@*` note is missing on Device B.

### 10. `Footprints` total is under-counted after cloud sync across devices
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:284` (`FTrophies::TakeIn`), `Game/Source/WipeoutBuggy/Barefoot.cpp:17, 23`.
- **Severity:** High — Barefoot count achievement (`Footprints`) can fail to unlock even after earning all required footprints across two devices.
- **What is wrong:** Each footprint is stored in `Bests` as `Foot_<Mode>_<Place> = 1`, and the count is cached as `Bests["Footprints"] = Count()`. `FTrophies::TakeIn()` merges `Bests` with `max(Mine, Theirs)`. If Device A earns 5 footprints (`Footprints = 5`) and Device B earns 5 *different* footprints (`Footprints = 5`), after sync both devices hold 10 distinct `Foot_*` keys, **but `Bests["Footprints"]` stays `5`** (`max(5, 5)`).
- **How to trigger:** Earn barefoot footprints on different maps/routes/islands/cups on two devices and cloud-sync. `Barefoot::Count()` reports the true union, while `Bests["Footprints"]` (used by `Trophies`) stays at the single-device max until another barefoot win happens.
- **Suggested fix:** After merging `Bests` in `FTrophies::TakeIn()` (line 284):
  ```cpp
  const int32 Feet = BestsLike(TEXT("Foot_"));
  if (Feet > Bests.FindRef("Footprints")) { Bests.Add("Footprints", Feet); bDirty = true; }
  ```

---

## Medium

### 11. Cloud sync overwrites an in-progress Barefoot Race Cup's `shoes` flag
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:137` (`MergeClub`), `Game/Source/WipeoutBuggy/RaceClub.cpp:210, 273, 349`.
- **Severity:** Medium — syncing between devices silently invalidates a Barefoot race cup in progress.
- **What is wrong:** `RaceClub` records whether any garage upgrades were used during the current cup as `raceClub.marks.shoes` (`0` or `1`). `CloudSaves::MergeClub()` merges every key under `raceClub.marks` (except `count.*`, `daily.place`, `daily.time`) using `Most()`. If Device A ran a normal upgraded cup (`shoes = 1`), syncing onto Device B while Device B is halfway through a Barefoot cup (`shoes = 0`) overwrites `shoes` to `1`, denying the Races Barefoot footprint at the end of the cup.
- **Also in `CloudSaves.cpp:271`:** `Merge()` recomputes `raceClub.marks["count.trophies"]` as the count of `cup.* > 0` keys, whereas `RaceClub.cpp:271` increments `count.trophies` on every medal tier upgrade (Bronze -> Silver -> Gold), so cloud sync can reduce `count.trophies`.
- **Suggested fix:** Exclude `"shoes"` from `MergeClub` (keep it local to the in-progress cup on each device, just as `cup` state is already kept local).

### 12. `UTrophyDesk` leaks an `STrophySign` viewport widget on every toast and stacks duplicates
- **Where:** `Game/Source/WipeoutBuggy/TrophyDesk.cpp:83, 97`.
- **Severity:** Medium — memory/widget leak and visual stacking on every achievement/gift notification.
- **What is wrong:** Line 83 adds `Board` to the game viewport via `View->AddViewportWidgetContent(Board.ToSharedRef(), 950)`, but when the toast expires on line 97:
  ```cpp
  Board.Reset(); HungIn.Reset();
  ```
  it drops the `TSharedPtr` **without calling `View->RemoveViewportWidgetContent(...)`**. The viewport holds its own `TSharedRef`, so the widget stays alive and mounted in the viewport forever, piling up with every toast.
- **How to trigger:** Earn two or more achievements/gifts in a session (or trigger F1 `Give` twice). Old `STrophySign` widgets remain attached to the viewport.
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

### 13. Victory show particles freeze mid-air when the show ends without a worn Roof gift
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:96, 103, 158`.
- **Severity:** Medium — visual bug: confetti/fireworks/fountain particles freeze permanently in mid-air after `ShowSeconds`.
- **What is wrong:** When `Age > ShowSeconds`, `DrawShow()` sets `Age = -1.f` (line 158). On the very next frame, `Tick()` checks `if (!Up && Worn.IsNone()) return;` (line 96) *before* calling `Fx->Advance(Dt); Fx->Draw();` (line 103). If the player has no Roof gift equipped, `Fx` stops advancing and leaves all remaining live particles frozen on screen.
- **How to trigger:** Unequip any Roof gift, equip a Victory Show gift, win a round or race, and wait past `ShowSeconds` (8 s). Remaining particles freeze in place.
- **Suggested fix:** Check whether `Fx` still has live particles (or keep advancing `Fx` for a tail window after `Age` ends, or call `Fx->Clear()` when stopping).

### 14. `RoundOfWeek::Ended` writes `WeekWave` even on F1-spoiled rounds, and loses credit across Sunday→Monday midnight
- **Where:** `Game/Source/WipeoutBuggy/RoundOfWeek.cpp:35-42, 50-58`.
- **Severity:** Medium — spoiled F1 rounds record `WeekWave`, and legit Sunday-night rounds lose credit after midnight.
- **What is wrong:**
  1. Line 52 writes `FTrophies::Get().Best("WeekWave", Round.Wave());` **before** line 53 checks `if (Mine.IsSpoiled()) return;` (only `FTrophies::Get().bSpoiled` would block it, not `Mine.IsSpoiled()` if the two differ).
  2. `Is(Round)` (line 40) compares `Round.GetSetup()` against `Pick()` (the *current* week at finish time). A player who starts Round of the Week Sunday at 23:50 and wins Monday at 00:05 fails `Is(Round)` because `Pick()` has rolled to the new week, losing both `WeekWave` and `Passport::DayDone("Wipeout")`.
- **How to trigger:** (1) Start Round of the Week with an F1 setting that sets `Mine.IsSpoiled()`, finish a wave. (2) Start Round of the Week before Sunday midnight and finish after Monday 00:00.
- **Suggested fix:** Check `if (Mine.IsSpoiled()) return;` before recording `WeekWave`, and store a `bWeek` flag (or the week index) on `FRoundSetup` so finishing after midnight still recognizes it as Round of the Week.

### 15. `Passport::Watch` banks previous game's idle `Waiting` time at start of next game, and `ModesPlayed` doesn't backfill pre-passport saves
- **Where:** `Game/Source/WipeoutBuggy/Passport.cpp:71, 79-80, 91-93`.
- **Severity:** Medium — inaccurate playtime accounting and confusing `0 of 4` progress on existing saves.
- **What is wrong:**
  1. `Passport::Watch()` keeps `static double Waiting` across sessions and does not reset `Waiting`/`Last`/`Before` when leaving a mode (`Mode_ == NAME_None`). Returning to the same mode later with a different `Progress` (`Progress != Last`) immediately banks up to `MostPause` (180 s) of leftover idle time from the previous session into `PlaySeconds` on the very first frame.
  2. `Passport::ModesPlayed()` (lines 79–80) counts modes where `PlaySeconds_<Mode> > 0`. Players upgrading an existing pre-PR-890 save who have already played and beaten all four modes will show `0 of 4` for `FourModes` until they enter and progress in each mode again. *(Flagged for design decision: whether backfill from existing mode saves is desired.)*
- **Suggested fix (for #1):** Reset `Waiting = 0.; Last = -1.; Before = NAME_None;` whenever `Mode_.IsNone()`.

### 16. `FTrophies::ProfileSaved` can overwrite a better cloud leaderboard score when local `Trophies.json` was missing
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:364`.
- **Severity:** Medium — loses a better synced leaderboard score on a fresh device install.
- **What is wrong:** In `ProfileSaved()`, when `bFirst` is true, line 364 writes `Scores.Add(B.Name, Old);` unconditionally instead of calling `Score(B.Name, Old)` (which checks `IsBetter`). If `Cloud.Join()` imported a better leaderboard score before `ProfileSaved()` ran with `bFirst == true`, the worse local/legacy `Old` score overwrites the better cloud score.
- **Suggested fix:** Replace `Scores.Add(B.Name, Old);` with `Score(B.Name, Old);` (keeping `Sent` unchanged if the score wasn't newly earned locally).

### 17. `FTrophies::TakeIn` on higher `Era` does not reset `Given`, and `ARaceDirector::DressPlayer` leaves `FRaceClub::bShoes = false` on F1 full-car stage
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:264-269`; `Game/Source/WipeoutBuggy/RaceDirector.cpp:308-315`; `Game/Source/WipeoutBuggy/TideBoard.cpp:838`.
- **Severity:** Low/Medium.
- **What is wrong:**
  1. `Trophies.cpp:267`: When `TakeIn` sees `E > Era` (another computer ran F1 `ForgetAll`), it resets `Earned`, `Counts`, `Bests`, `Scores`, `Sent`, but does **not** set `Given = Numbers.Has` (nor clear old `Given`), so Device B immediately re-earns every save-derived achievement on the next `Look()` and syncs them back to Device A.
  2. `RaceDirector.cpp:311-313`: When `Stage == 2` (`bFullCar` / F1 full car), `bGarage` is `false`, so `Bought` is empty and `FRaceClub::bShoes` stays `false` even though `RaceLevels = FCarModel::Levels(2)` gives a fully upgraded car. (F1-spoiled races should not earn Barefoot, or `bShoes` should be `true` whenever `Stage == 2`.)
  3. `TideBoard.cpp:838`: Horn in Tower Defense is hardcoded to `Key == EKeys::N` instead of checking `EAct::Horn` via `FGameSettings::Get()`, ignoring custom keybinds and gamepad bindings.
  4. `GiftShow.cpp:21, 182, 188, 212` and `PassportGifts.cpp:128`: Use global `FMath::RandRange` / `FRandRange` during live rounds (cosmetic VFX/horn touching the shared global RNG stream).
