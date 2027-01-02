# Review of Old Progress: Version 13.9, iPhone Saves, Loaders, and Migrations

**Reviewed:** `origin/claude/project-thread-4cjhg6` at commit `f417623b9` against version 13.9 (`origin/main` at `66e7260bd`), the iPhone version (`origin/join/ios-into-next` at `630a5b37a`), and earlier 13.6/13.7 save formats in Git history.
**What was read:** Every persistent-file loader, saver, and migration across all four modes, plus data-table diffs (`data/*.csv`) from 13.7/13.9/iPhone to `f417623b9`: `SafeFile.{h,cpp}`, `SaveSteps.{h,cpp}`, `PlayLog.cpp`, `Profile.{h,cpp}`, `RoundSave.{h,cpp}` (including `Endless.cpp`, `Handbag.cpp`, `MapTrick.cpp`, `WaterShow.cpp`, `TowerFlight.h`), `GameSettings.{h,cpp}`, `ButtonBindings.inl`, `PhoneApp.cpp`, `PhoneHeat.cpp`, `PhonePicture.cpp`, `FirstStart.cpp`, `BuildIsland.cpp`, `TunePanel.cpp`, `TankHats.cpp`, `Newcomers.cpp`, `MenuContinue.cpp`, `RaceDirector.cpp`, `RaceFeel.{h,cpp}`, `RaceSetup.{h,cpp}`, `RaceClub.{h,cpp}`, `RaceClubDirector.cpp`, `RaceClubGhost.cpp`, `MenuRaceClub.cpp`, `Trophies.{h,cpp}`, `CloudSaves.{h,cpp}`, `ModeTrophies.cpp`, `TideBoard.{h,cpp}`, `TideMakerShow.cpp`, `TideMakerCode.cpp`, `TideWeekShow.cpp`, `TideWeek.cpp`, `TideBook.cpp`, `TideCurseShow.cpp`, `TideCurses.cpp`, `RoadTrip.cpp`, `TripBook.cpp`, `TripSave.cpp`, `TripVacation.cpp`, `TripExtras.cpp`, `TripSecondHalf.cpp`, `TripCarRules.cpp`, `TripRecipes.cpp`, `TripLaps.cpp`, `TripCurios.cpp`, `TripCurios2.cpp`, `TripDares.cpp`, `TripLadders.cpp`, `TripDetours.cpp`, `TripDeals.cpp`, `TripScrapbook.cpp`, `TripSecrets.cpp`, and `docs/release.md`. Also skimmed all prior review/check reports on `origin/vm/review-*`, `origin/vm/check-*`, and `origin/trip-jobs/4-10-windows-by-reading` to omit duplicates.
**What was not read / not tested:** No C++ build or harness binary was run (reading and thinking only). Binary asset files and live iOS `UserSettingsDir()` behavior were not executed.

Findings are ordered **worst first**. Items already reported by earlier reviews (`review-886`, `check-886`, `review-887`, `check-887`, `review-890`, `check-890`, `review-tide-rules-and-saves`, `review-trip-garage-and-saves`, `review-leaving-and-coming-back`) are omitted unless this review identifies a distinct, unreported scope or defect.

---

## Critical: Crashes and Silent Progress Loss

### 1. `FTideBoard::Resume()` pops `Bits.Last()` without re-checking `Bits.Num() > 10`, crashing out-of-bounds on `Bits[9]`
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:240, 249-255, 264-268`
- **How bad:** Critical — hard crash (`TArray` out-of-bounds assertion) when loading a truncated or malformed `TideGame.json` whose 10th pipe-separated field contains 12 comma-separated tokens; also a latent forward-compatibility trap if `Extra` ever grows to `>= 13` comma-separated fields.
- **How to trigger:**
  1. Load a `TideGame.json` where `Game` has 10 `|`-separated fields (passing `if (Bits.Num() < 10) return false;` at line 240) and the 10th field (`Bits[9]`, the seed slot) has 12 comma-separated tokens.
  2. Line 249–250 parses `Bits.Last()` into `Count` and executes `if (Count.Num() == 12) Bits.Pop();`, shrinking `Bits.Num()` to `9`.
  3. Line 255 evaluates `unsigned(N(9))` -> `Bits[9]` out-of-bounds crash.
  4. Separately, when `bExtra` is true (`Extra.Num() == 9`), `Extra` is never popped from `Bits`, so the tower loop (`for (int I = 10; I < Bits.Num(); ++I)`) also visits `Extra` (only skipped today because `Of.Num() == 9 < 13`; adding 4 fields to `Extra` in a future update would cause `Resume()` to parse `Extra` as a tower or hero).
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -246,10 +246,11 @@ bool FTideBoard::Resume()
 	const auto N = [&Bits](int I) { return FCString::Atoi(*Bits[I]); };
 	TArray<FString> Extra;
 	TArray<FString> Count;
-	Bits.Last().ParseIntoArray(Count,TEXT(","));
-	if (Count.Num() == 12) Bits.Pop();
-	Bits.Last().ParseIntoArray(Extra,TEXT(","));
+	if (Bits.Num() > 10) { Bits.Last().ParseIntoArray(Count,TEXT(",")); if (Count.Num() == 12) Bits.Pop(); }
+	if (Bits.Num() > 10) Bits.Last().ParseIntoArray(Extra,TEXT(","));
 	const bool bExtra = Extra.Num() == 9;
+	if (bExtra) Bits.Pop();
 	Day = bExtra ? FCString::Atoi(*Extra[0]) : -1;
```

---

### 2. Unchecked string and JSON-key lengths passed to `FName(*...)` crash Unreal (`check(Len < NAME_SIZE)`) in Road Trip, Race Club, Race Ghost, and Race Setup loaders
- **Where:**
  - `Game/Source/WipeoutBuggy/TripBook.cpp:151, 217` (`Take()` passes `P.Key` directly to `FName(*FString(P.Key))`; `Name()` passes `S` directly to `FName(*S)`)
  - `Game/Source/WipeoutBuggy/TripSave.cpp:39, 53, 83, 259` (`Word()`, `Words()`, `Map()`, `Before()`)
  - `Game/Source/WipeoutBuggy/TripVacation.cpp:135, 159, 160, 163, 246-247` (`Names()`, `Read()`, `SplitStop()`)
  - `Game/Source/WipeoutBuggy/TripSecondHalf.cpp:455`, `TripDares.cpp:339`, `TripLaps.cpp:610-611`, `TripSecrets.cpp:878`, `TripDeals.cpp:630`
  - `Game/Source/WipeoutBuggy/RaceClub.cpp:168, 186` (`FRaceCupRow::Of(*Name)`, `FRaceClassRow::Of(*Class)` construct `FName` implicitly with no length guard)
  - `Game/Source/WipeoutBuggy/RaceClubGhost.cpp:88` (`OldCar = *Car;`)
  - `Game/Source/WipeoutBuggy/RaceSetup.cpp:68` (`Name()` passes `P[1]`, `P[4]`, `P[6]`, `P[7]`, `P[8]` directly to `FName(*S)`)
- **How bad:** Critical — in Unreal Engine, `FName(const TCHAR*)` asserts `Len < NAME_SIZE` (`1024`) and aborts the process. Every older loader (`Profile.cpp`, `RoundSave.cpp`, `TankHats.cpp`, `Newcomers.cpp`, `Trophies.cpp`, `ButtonBindings.inl`, `PhoneApp.cpp`) guards `S.Len() < NAME_SIZE`, whereas all Road Trip, Race Club, Race Ghost, and Race Setup loaders omit it (distinct from `review-trip-garage-and-saves` #4, which only flagged `GetStringField`/`AsNumber` in `TripCarRules`/`TripRecipes`/`TripCurios2`).
- **How to trigger:** Open a `RoadTripBook.json`, `RoadTripGoing.json`, `RoadTripVacation.json`, `Profile.json` (`raceClub.cup`), `ghost-*.json`, or pasted/saved `FRaceSetup` code where any string field or JSON key is `>= 1024` characters -> immediate UE `FName` assertion crash.
- **Suggested fix:** Guard `!S.IsEmpty() && S.Len() < NAME_SIZE` before every `FName(*...)` conversion in these loaders:
```diff
--- a/Game/Source/WipeoutBuggy/TripBook.cpp
+++ b/Game/Source/WipeoutBuggy/TripBook.cpp
@@ -148,7 +148,7 @@ namespace
 	{
 		Of.Reset();
 		const TSharedPtr<FJsonObject>* O = nullptr;
-		if (Root->TryGetObjectField(Field, O)) for (const auto& P : (*O)->Values) { double V = 0.; if (P.Value.IsValid() && P.Value->TryGetNumber(V)) Of.Add(FName(*FString(P.Key)), float(V)); }
+		if (Root->TryGetObjectField(Field, O)) for (const auto& P : (*O)->Values) { double V = 0.; if (!P.Key.IsEmpty() && P.Key.Len() < NAME_SIZE && P.Value.IsValid() && P.Value->TryGetNumber(V) && FMath::IsFinite(V)) Of.Add(FName(*FString(P.Key)), float(FMath::Clamp(V, -1.e15, 1.e15))); }
 	}
@@ -214,7 +214,7 @@ bool FTripBook::Read(const FString& From)
-	const auto Name = [&Root](const TCHAR* Field) { FString S; return Root->TryGetStringField(Field, S) ? FName(*S) : FName(); };
+	const auto Name = [&Root](const TCHAR* Field) { FString S; return Root->TryGetStringField(Field, S) && !S.IsEmpty() && S.Len() < NAME_SIZE ? FName(*S) : FName(); };
--- a/Game/Source/WipeoutBuggy/TripSave.cpp
+++ b/Game/Source/WipeoutBuggy/TripSave.cpp
@@ -36,10 +36,10 @@ namespace
-	FName Word(const FJson& O, const TCHAR* Of) { FString V; return O.TryGetStringField(Of, V) && !V.IsEmpty() ? FName(*V) : NAME_None; }
+	FName Word(const FJson& O, const TCHAR* Of) { FString V; return O.TryGetStringField(Of, V) && !V.IsEmpty() && V.Len() < NAME_SIZE ? FName(*V) : NAME_None; }
@@ -50,7 +50,7 @@ namespace
-		if (O.TryGetArrayField(Of, All)) for (const auto& V : *All) if (V.IsValid() && V->TryGetString(S) && !S.IsEmpty()) Out.Add(FName(*S));
+		if (O.TryGetArrayField(Of, All)) for (const auto& V : *All) if (V.IsValid() && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Out.Add(FName(*S));
@@ -80,7 +80,7 @@ namespace
-		if (O.TryGetObjectField(Of, In)) for (const auto& P : (*In)->Values) if (P.Value.IsValid() && P.Value->TryGetNumber(V)) Out.Add(FName(*FString(P.Key)), T(V));
+		if (O.TryGetObjectField(Of, In)) for (const auto& P : (*In)->Values) if (!P.Key.IsEmpty() && P.Key.Len() < NAME_SIZE && P.Value.IsValid() && P.Value->TryGetNumber(V) && FMath::IsFinite(V)) Out.Add(FName(*FString(P.Key)), T(FMath::Clamp(V, -1.e15, 1.e15)));
--- a/Game/Source/WipeoutBuggy/RaceClub.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClub.cpp
@@ -164,7 +164,7 @@ FRaceCupRun FRaceClub::Run(const UProfile& P)
 	const TSharedPtr<FJsonObject> O = Part(P, TEXT("cup"));
 	FString Name, Class;
-	if (!O || !O->TryGetStringField(TEXT("name"), Name) || !O->TryGetStringField(TEXT("class"), Class)) return Run;
+	if (!O || !O->TryGetStringField(TEXT("name"), Name) || !O->TryGetStringField(TEXT("class"), Class) || Name.Len() >= NAME_SIZE || Class.Len() >= NAME_SIZE) return Run;
--- a/Game/Source/WipeoutBuggy/RaceClubGhost.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClubGhost.cpp
@@ -85,7 +85,7 @@ void ARaceClubGhost::Load()
 	FString Way, Car;
-	if (O->TryGetStringField(TEXT("way"), Way) && O->TryGetStringField(TEXT("car"), Car) && Unpack(Way, Old)) OldCar = *Car; else Old.Reset();
+	if (O->TryGetStringField(TEXT("way"), Way) && O->TryGetStringField(TEXT("car"), Car) && Car.Len() < NAME_SIZE && Unpack(Way, Old)) OldCar = *Car; else Old.Reset();
--- a/Game/Source/WipeoutBuggy/RaceSetup.cpp
+++ b/Game/Source/WipeoutBuggy/RaceSetup.cpp
@@ -65,7 +65,7 @@ bool FRaceSetup::FromText(const FString& Text, FRaceSetup& Out)
 	if ((P[2] != TEXT("L") && P[2] != TEXT("S")) || (P[9] != TEXT("F") && P[9] != TEXT("O"))) return false;
-	const auto Name = [](const FString& S) { return S == TEXT("Any") ? FName() : FName(*S); };
+	const auto Name = [](const FString& S) { return S == TEXT("Any") || S.Len() >= NAME_SIZE ? FName() : FName(*S); };
```
*(Apply the same `Len() < NAME_SIZE` guard in `TripSave.cpp:259`, `TripVacation.cpp:135, 159, 163, 246`, `TripSecondHalf.cpp:455`, `TripDares.cpp:339`, `TripLaps.cpp:610-611`, `TripSecrets.cpp:878`, and `TripDeals.cpp:630`.)*

---

### 3. Pre-`122ee89a5` mode saves without `"version"` are still rejected as corrupt on load, and all 13 remaining `FSafeFile`-backed files overwrite `"version"` back to `1`, breaking future `FSaveSteps` migrations
- **Where:**
  - `Game/Source/WipeoutBuggy/SafeFile.cpp:55-57, 83-85, 175-182`; `Game/Source/WipeoutBuggy/SafeFile.h:26`
  - `Game/Source/WipeoutBuggy/GameSettings.cpp:232`; `TankHats.cpp:39`; `Newcomers.cpp:42`; `RoundSave.cpp:209`; `PhoneApp.cpp:103, 117`; `RaceClubGhost.cpp:99`; `TideBoard.cpp:115, 158`; `TideMakerShow.cpp:86`; `TripSave.cpp:137`; `TripVacation.cpp:139`; `TripBook.cpp:193-204`; `RoadTrip.cpp:213-221`
- **How bad:** Critical (progress wipe for any player with a pre-`122ee89a5` Road Trip or Tower Defense save; latent repeat-migration corruption across all four modes as soon as any v2 migration is added).
  - *(Note: `review-886` #9 only flagged `Profile.cpp:360`, `Trophies.cpp:199`, and `CloudSaves.cpp:270`. Both defects below were not covered there.)*
- **How to trigger:**
  1. **Existing pre-`122ee89a5` mode saves wiped on load:** Commit `122ee89a5` added `if (!Root->HasField(TEXT("version"))) Root->SetNumberField(TEXT("version"), 1);` inside `FSafeFile::MakeText()` (`SafeFile.cpp:178`) because Road Trip and Tower Defense files had been written without a `"version"` field. That only fixes newly written files. Any existing `RoadTrip.json`, `RoadTripBook.json`, `RoadTripGoing.json`, `RoadTripVacation.json`, `Tide.json`, `TideGame.json`, or `TideMine.json` saved before `122ee89a5` is **still rejected by `FSafeFile::Read()` (`SafeFile.cpp:55-57`)**, moved aside as `.broken-*`, and reset to empty.
  2. **All 13 other `FSafeFile` saves overwrite `"version"` to `1`:** `GameSettings.cpp:232`, `TankHats.cpp:39`, `Newcomers.cpp:42`, `RoundSave.cpp:209`, `PhoneApp.cpp:103, 117`, and `RaceClubGhost.cpp:99` hardcode `SetNumberField(TEXT("version"), 1)`, while `TideBoard`, `TideMakerShow`, `TripSave`, `TripVacation`, `TripBook`, and `RoadTrip` write fresh `MakeShared<FJsonObject>()` roots without `"version"` so `MakeText()` stamps `1` (it cannot call `FSaveSteps::Now(Name)` because `MakeText` does not know `Name`). Worse than `Profile.cpp:360`, these files do not even take `FMath::Max` with the loaded version: once a v2 `FSaveSteps` migration is added for any of them, **every save overwrites `"version"` back to `1`**, so every subsequent launch re-runs the v1→v2 migration and creates another `.before-v2-*` backup (and a newer-version file is downgraded to v1 on save).
- **Suggested fix:** Stamp `FMath::Max(FSaveSteps::Of(*Root), FSaveSteps::Now(Name))` inside `FSafeFile::Save()` (and track the loaded version for files that rebuild their JSON from scratch), and let `FSafeFile::Read()` treat a missing `"version"` field on a non-empty legacy mode JSON object as version `1` (while still rejecting non-numeric, non-finite, or `< 1` `"version"` fields):
```diff
--- a/Game/Source/WipeoutBuggy/SafeFile.h
+++ b/Game/Source/WipeoutBuggy/SafeFile.h
@@ -23,7 +23,7 @@ public:
 	TSharedRef<FJsonObject> Load(EFound& Found, FCheck Check = nullptr);
 	/** Found a file from a newer version of the game. Somebody went back to an older one. */
 	bool bFromNewer = false;
-	bool Save(const TSharedRef<FJsonObject>& Root) { return SaveText(MakeText(Root)); }
+	bool Save(const TSharedRef<FJsonObject>& Root);
 	/** The two halves of that. A detached snapshot can do both on the writer thread, see SaveWriter.h. */
 	static FString MakeText(const TSharedRef<FJsonObject>& Root);
--- a/Game/Source/WipeoutBuggy/SafeFile.cpp
+++ b/Game/Source/WipeoutBuggy/SafeFile.cpp
@@ -52,9 +52,11 @@ TSharedPtr<FJsonObject> FSafeFile::Read(const FString& File)
 	FString Text;
 	TSharedPtr<FJsonObject> Root;
 	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return nullptr;
 	const TSharedPtr<FJsonValue> Ver = Root->TryGetField(TEXT("version"));
+	if (!Ver) return Root->Values.Num() ? Root : nullptr; // Road Trip and Tower Defense files written before 122ee89a5 had no version field
 	double Version = 0.0;
 	return Ver && Ver->Type == EJson::Number && Ver->TryGetNumber(Version) && FMath::IsFinite(Version) && Version >= 1.0 ? Root : nullptr;
 }
@@ -174,6 +176,12 @@ bool FSafeFile::Slowly()
 	return Rest > 0.f;
 }
 
+bool FSafeFile::Save(const TSharedRef<FJsonObject>& Root)
+{
+	Root->SetNumberField(TEXT("version"), FMath::Max(FSaveSteps::Of(*Root), FSaveSteps::Now(Name)));
+	return SaveText(MakeText(Root));
+}
```
*(Also remove the hardcoded `SetNumberField(TEXT("version"), 1)` lines in `GameSettings.cpp:232`, `TankHats.cpp:39`, `Newcomers.cpp:42`, `PhoneApp.cpp:103, 117`, `RaceClubGhost.cpp:99`, and use `FSaveSteps::Now(TEXT("Round"))` in `RoundSave.cpp:209` and `FSaveSteps::Now(BookName)` in `TripBook.cpp:195`.)*

---

## High: Leaderboard Poisoning on 13.9 Upgrade, Out-of-Range / Type Crashes, and Silent Settings Loss

### 4. `FTrophies::ProfileSaved()` backfills 13.9 short-track race times onto public long-track leaderboards when `RaceFast = 0` was saved in 13.9 `DrivingTune.json`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:334-340, 567`; `Game/Source/WipeoutBuggy/RaceFeel.h:74`; `Game/Source/WipeoutBuggy/RaceFeel.cpp:176`
- **How bad:** High — poisons public Steam / Game Center leaderboards with ~2× faster legacy short-track times (~45 s vs ~95 s) on first upgrade from version 13.9 (and skips real long-track times if `RaceFast = 0` is active at startup).
- **How to trigger:**
  1. In version 13.9, switch F1 `FASTER RACES` off (`RaceFast = 0` saved in `DrivingTune.json`) and set a best time on the short ~2 km track (`SaltRush.txt`, e.g., `45.0 s`).
  2. Open the 13.9 save in this version (`Trophies.json` does not exist yet -> `bFirst = true`) when `UTunePanel::Initialize()` runs before `UProfile::Initialize()` (which becomes deterministic once `review-886` #18's `InitializeDependency<UTunePanel>()` is added).
  3. `UTunePanel::Load()` sets `FRaceFeel::bFast = false`.
  4. `FTrophies::ProfileSaved()` (`Trophies.cpp:338`) calls `Who.RaceTime(FRaceFeel::RecordOf(B.Of))`. Because `FRaceFeel::RecordOf(Track)` (`RaceFeel.h:74`) depends on the live F1 switch `bFast`, it returns `"SaltRush"` instead of `"SaltRushLong"`.
  5. `Scores.Add("Race_SaltRush", 45000)` permanently stores the short-track time and submits it to the public long-track leaderboard!
- **Suggested fix:** Add a `FRaceFeel::BoardRecord(FName Track)` that ignores live F1 switches (`RecordName(Track, HasLong(Track), false)`) and use it for both backfill (`Trophies.cpp:338`) and live leaderboard submission (`Trophies.cpp:567`):
```diff
--- a/Game/Source/WipeoutBuggy/RaceFeel.h
+++ b/Game/Source/WipeoutBuggy/RaceFeel.h
@@ -72,6 +72,8 @@ struct FRaceFeel
 	 * The old one stays and shows again whenever the track is as it was. For the menu, before a race, and for the race that is loaded.
 	 */
 	static FName RecordOf(FName Track) { return RecordName(Track, bFast && HasLong(Track), LongerFor(Track) > 1.f); }
+	/** The standard record name for public leaderboards, unaffected by live F1 toggles. */
+	static FName BoardRecord(FName Track) { return RecordName(Track, HasLong(Track), false); }
 	static FName RecordNow(FName Track) { return RecordName(Track, IsLong(), IsFast()); }
--- a/Game/Source/WipeoutBuggy/Trophies.cpp
+++ b/Game/Source/WipeoutBuggy/Trophies.cpp
@@ -335,7 +335,7 @@ void FTrophies::ProfileSaved(const UProfile& Who)
 		for (const FBoard& B : Boards())
 		{
 			// Records from before there were leaderboards. A race time was never kept with other numbers than the usual ones.
-			const int32 Old = B.bTime ? FMath::RoundToInt32(Who.RaceTime(FRaceFeel::RecordOf(B.Of)) * 1000.f) : Who.BestExtra(B.Of);
+			const int32 Old = B.bTime ? FMath::RoundToInt32(Who.RaceTime(FRaceFeel::BoardRecord(B.Of)) * 1000.f) : Who.BestExtra(B.Of);
 			if (Old > 0) { Scores.Add(B.Name, Old); bDirty = true; }
 		}
```

---

### 5. Unchecked `AsString()`/`AsNumber()`, C++ UB on `NaN`/huge numbers, and missing bounds checks across Tower Defense, Road Trip, and Race Club loaders
- **Where:**
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:74` — `V->AsString()` asserts/logs error on non-string elements in `"Islands"` instead of `V->TryGetString(S)`.
  - `Game/Source/WipeoutBuggy/RaceClub.cpp:172-174, 181` — `V->AsNumber()` asserts on non-number elements in `raceClub.cup.places` and returns `0`, which `FMath::Clamp(..., 1, 8)` turns into **1st place (`1`)** instead of last place (`8`); `Done` and `Again` lack `FMath::IsFinite` before `FMath::RoundToInt`.
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:43-72, 255-307` — calls `Data->TryGetNumberField(Key, int32&)` (UB on `NaN`/`Inf`/`> INT_MAX`), leaves `Gifted` (`:57`), `Learned` (`:58`), and `LastDay` (`:69`) completely unclamped (negative `Gifted` makes `Shells()` negative and breaks workshop purchases), and `Resume()` (`:281-307`) leaves `Game.Coins`, `Game.Popped`, `Game.Charge`, `T.Paid`, `T.Learned`, `T.Kills`, and `T.Dealt` unclamped.
  - `Game/Source/WipeoutBuggy/TideCurseShow.cpp:128` + `TideCurses.cpp:34` — `int(Bits[0][I] - TEXT('0'))` produces a negative `Rank` for any character `< '0'`, which `Match::Hex()` treats as `"increment rank by 1"` instead of `0`.
  - `Game/Source/WipeoutBuggy/TripBook.cpp:151, 214-216` — `Take()` casts `double` to `float` with no `IsFinite` or range clamp (`1e308` overflows to `+Inf`, poisoning `Totals`, `Bests`, `Bought`, `Paid`, `Notes`); `Purse = FMath::Max(float(Has), 0.f)` allows `+Inf` and `NaN`.
  - `Game/Source/WipeoutBuggy/TripSave.cpp:36-37, 68, 83, 278-344` — `Num()`, `Whole()`, `Wholes()`, and `Map()` have zero `IsFinite` or range clamps (`ExactSeconds` can be negative or `NaN`, producing negative `WaveNow`/`LastMinute`; `TravelXp`, `LastBoss`, `Rolls`, `RulesOwed`, and `Load.Own` damage/area/rate/count accept negative, `NaN`, or `+Inf` values).
  - `Game/Source/WipeoutBuggy/TripVacation.cpp:156, 160-165` — `Num()` has no `IsFinite` check (`int32(NaN)` / `int32(1e20)` is C++ UB), `Heal` is unclamped, and `Way` has no length cap.
  - `Game/Source/WipeoutBuggy/TripSecondHalf.cpp:465-489`, `TripLaps.cpp:598-607`, `TripDeals.cpp:610-623`, `TripCurios.cpp:743-760`, `TripDares.cpp:342-347`, `TripDetours.cpp:145-146`, `TripLadders.cpp:348-349`, `TripSecrets.cpp:882-898` — no `IsFinite` or range bounds on restored floats/ints (e.g., `TripSecrets.cpp:886-898` passes arbitrary/huge/`NaN` `ax`/`ay`/`px`/`py` straight into `Trip.FloorAt()`).
  - *(Omitted `TripCarRules.cpp:606-611`, `TripRecipes.cpp:360`, and `TripCurios2.cpp:721`, already reported in `review-trip-garage-and-saves` #4.)*
- **How bad:** High — UE assertion crash on wrong-type JSON values (`TideMakerShow`, `RaceClub`), free 1st-place finishes on corrupt cup entries (`RaceClub`), negative-shell lockout (`TideBoard`), or `NaN`/`+Inf` currency and world coordinates (`Trip*`).
- **How to trigger:** Load a save with a wrong-type entry in `TideMine.json` (`Islands: [null]`) or `Profile.json` (`raceClub.cup.places.You: ["bad"]`), a negative `Gifted` in `Tide.json`, or `1e308` / negative values in `RoadTripBook.json` / `RoadTripGoing.json` / `RoadTripVacation.json`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -71,7 +71,8 @@ void FTideMaker::Load()
 	if (Data->TryGetArrayField(TEXT("Islands"), List)) for (const TSharedPtr<FJsonValue>& V : *List)
 	{
 		Tide::Draft One;
-		if (Mine.Num() < MostMine && V.IsValid() && Tide::ReadCode(Plain(V->AsString()), One, true) == Tide::Reading::Good) Mine.Add(One);
+		FString Code;
+		if (Mine.Num() < MostMine && V.IsValid() && V->TryGetString(Code) && Tide::ReadCode(Plain(Code), One, true) == Tide::Reading::Good) Mine.Add(One);
 	}
--- a/Game/Source/WipeoutBuggy/RaceClub.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClub.cpp
@@ -170,15 +170,16 @@ FRaceCupRun FRaceClub::Run(const UProfile& P)
 	if (!Cup || !O->TryGetObjectField(TEXT("places"), Places)) return Run;
 	double Done = 0., Again = 0.;
 	O->TryGetNumberField(TEXT("done"), Done); O->TryGetNumberField(TEXT("again"), Again);
-	Run.Done = FMath::Clamp(FMath::RoundToInt(Done), 0, Cup->Legs.Num());
-	Run.Again = FMath::Clamp(FMath::RoundToInt(Again), 0, MostAgain);
+	Run.Done = FMath::IsFinite(Done) ? FMath::Clamp(FMath::RoundToInt(FMath::Clamp(Done, 0., double(Cup->Legs.Num()))), 0, Cup->Legs.Num()) : 0;
+	Run.Again = FMath::IsFinite(Again) ? FMath::Clamp(FMath::RoundToInt(FMath::Clamp(Again, 0., double(MostAgain))), 0, MostAgain) : 0;
 	TArray<FName> Everybody = { You };
 	for (const FRaceRivalRow& R : FRaceData::Get().Rivals) Everybody.Add(R.Name);
 	for (const FName Who : Everybody)
 	{
 		TArray<int32>& Theirs = Run.Places.Add(Who);
 		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
-		if ((*Places)->TryGetArrayField(Who.ToString(), List)) for (const TSharedPtr<FJsonValue>& V : *List) Theirs.Add(FMath::Clamp(V.IsValid() ? FMath::RoundToInt(V->AsNumber()) : 8, 1, 8));
+		double Place = 8.;
+		if ((*Places)->TryGetArrayField(Who.ToString(), List)) for (const TSharedPtr<FJsonValue>& V : *List) Theirs.Add(V.IsValid() && V->TryGetNumber(Place) && FMath::IsFinite(Place) ? FMath::Clamp(FMath::RoundToInt(FMath::Clamp(Place, 1., 8.)), 1, 8) : 8);
--- a/Game/Source/WipeoutBuggy/TideCurseShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideCurseShow.cpp
@@ -125,7 +125,7 @@ void FTideBoard::ResumeCurses()
 	TArray<FString> Bits;
 	Also(TEXT("curses")).ParseIntoArray(Bits,TEXT(","));
 	if (Bits.Num() != 3) return;
-	for (int I = 0; I < Tide::Curses && I < Bits[0].Len(); ++I) Game.Hex(Tide::Curse(I),int(Bits[0][I]-TEXT('0')));
+	for (int I = 0; I < Tide::Curses && I < Bits[0].Len(); ++I) Game.Hex(Tide::Curse(I),FMath::Clamp(int(Bits[0][I]-TEXT('0')),0,Tide::CurseTop));
--- a/Game/Source/WipeoutBuggy/TripBook.cpp
+++ b/Game/Source/WipeoutBuggy/TripBook.cpp
@@ -214,7 +214,7 @@ bool FTripBook::Read(const FString& From)
 	double Hand = 0.; Root->TryGetNumberField(TEXT("Hand"), Hand);
 	bOldHand = Hand == 1. || (Hand == 0. && Totals.FindRef("Trips") > 0.f);
-	double Has = 0.; Root->TryGetNumberField(TEXT("Money"), Has); Purse = FMath::Max(float(Has), 0.f);
+	double Has = 0.; Purse = Root->TryGetNumberField(TEXT("Money"), Has) && FMath::IsFinite(Has) ? float(FMath::Clamp(Has, 0., 1.e9)) : 0.f;
--- a/Game/Source/WipeoutBuggy/TripSave.cpp
+++ b/Game/Source/WipeoutBuggy/TripSave.cpp
@@ -33,8 +33,8 @@ namespace
 	using FJson = FJsonObject;
-	float Num(const FJson& O, const TCHAR* Of, float Or = 0.f) { double V = Or; return O.TryGetNumberField(Of, V) ? float(V) : Or; }
-	int32 Whole(const FJson& O, const TCHAR* Of, int32 Or = 0) { int32 V = Or; return O.TryGetNumberField(Of, V) ? V : Or; }
+	float Num(const FJson& O, const TCHAR* Of, float Or = 0.f) { double V = Or; return O.TryGetNumberField(Of, V) && FMath::IsFinite(V) ? float(FMath::Clamp(V, -1.e9, 1.e9)) : Or; }
+	int32 Whole(const FJson& O, const TCHAR* Of, int32 Or = 0) { double V = Or; return O.TryGetNumberField(Of, V) && FMath::IsFinite(V) ? int32(FMath::RoundToInt64(FMath::Clamp(V, double(MIN_int32), double(MAX_int32)))) : Or; }
```
*(Apply the same finite-and-clamped `double` read helper in `TideBoard.cpp:43-72` — clamping `Gifted >= 0`, `Learned >= 0`, etc. — and in `TripVacation.cpp:156` + the `TripExtra::Resume` helpers.)*

---

### 6. `FGameSettings::Save()` replaces `"values"` with a fresh object, silently deleting unrecognized iPhone, PC, or newer-version settings keys
- **Where:** `Game/Source/WipeoutBuggy/GameSettings.cpp:233-234, 259`
- **How bad:** High (data loss when opening an iPhone `Settings.json` on PC, a PC `Settings.json` on a phone, or a newer version's `Settings.json` on an older version — contradicts the preservation rule used in `Profile.cpp` and `TripBook.cpp`).
- **How to trigger:**
  1. Take an iPhone `Settings.json` containing touch/phone keys (`heat`, `pace`, `pic_*`, `cards`, `tsize`, `tsee`, `tstick`, `tsteer`, `tleft`, `tbuzz`, `autonew`, `autoseen`, `tplace*`) — or a newer version's `Settings.json` containing a new setting inside `"values"`.
  2. Open it in a build where those rows are not in `All` (e.g., PC without `FPhoneHeat::On()` / `Fingers::Has()`, or an older version) and change any setting so `FGameSettings::Save()` runs.
  3. Line 233 constructs a brand-new `V = MakeShared<FJsonObject>()` with only the rows currently in `All`, and line 259 replaces `Raw->SetObjectField(TEXT("values"), V)` — permanently erasing all unrecognized keys inside `"values"`.
- **Suggested fix:** Preserve existing unknown keys inside `"values"` by mutating the existing `"values"` object in `Raw`:
```diff
--- a/Game/Source/WipeoutBuggy/GameSettings.cpp
+++ b/Game/Source/WipeoutBuggy/GameSettings.cpp
@@ -230,7 +230,9 @@ const FSettingRow* FGameSettings::Row(FName Key)
 void FGameSettings::Save()
 {
 	Raw->SetNumberField(TEXT("version"), 1);
-	const TSharedRef<FJsonObject> V = MakeShared<FJsonObject>(), B = MakeShared<FJsonObject>();
+	const TSharedPtr<FJsonObject>* Existing = nullptr;
+	const TSharedRef<FJsonObject> V = Raw->TryGetObjectField(TEXT("values"), Existing) && Existing && *Existing ? Existing->ToSharedRef() : MakeShared<FJsonObject>();
+	const TSharedRef<FJsonObject> B = MakeShared<FJsonObject>();
 	for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows) V->SetNumberField(R.Key.ToString(), Values[R.Key]);
```

---

## Medium: Save Hygiene, Split Legacy Files, and Ghost Validation

### 7. `UProfile::Club() const` inserts an empty `"raceClub": {}` object into `Raw` on read-only queries of a 13.9 / iPhone save
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:865`; `Game/Source/WipeoutBuggy/RaceClub.cpp:15-27`
- **How bad:** Medium — violates `const` semantics and mutates a 13.9 / iPhone `Profile.json` on disk with an empty `"raceClub": {}` section as soon as any read-only check (`FRaceResume::Has`, `FRaceClub::IsCourseOpen`, `FRaceClub::Run`) runs on the title screen before the player ever opens Race Club.
- **How to trigger:** Open a 13.9 or iPhone `Profile.json` (which has no `"raceClub"` key) in this version. Title screen calls `HasContinue()` -> `FRaceResume::Has()` / `FRaceClub::Run(Me)` -> `Part(P, "cup")` -> `P.Club()` -> `Child(Raw.ToSharedRef(), TEXT("raceClub"))`, which immediately adds `"raceClub": {}` to `Raw`.
- **Suggested fix:** Make `UProfile::Club() const` read-only via `Look(Raw, TEXT("raceClub"))` and add a non-`const` `UProfile::EditClub()` using `Child(Raw.ToSharedRef(), TEXT("raceClub"))` for `RaceClub.cpp`'s `Make()` and `KeepRun()`:
```diff
--- a/Game/Source/WipeoutBuggy/Profile.cpp
+++ b/Game/Source/WipeoutBuggy/Profile.cpp
@@ -862,7 +862,8 @@ FPay UProfile::FinishEndless(FName Map, FName Difficulty, int32 Extra)
 	return Pay;
 }
 
-TSharedPtr<FJsonObject> UProfile::Club() const { return Child(Raw.ToSharedRef(), TEXT("raceClub")); }
+TSharedPtr<FJsonObject> UProfile::Club() const { return Look(Raw, TEXT("raceClub")); }
+TSharedRef<FJsonObject> UProfile::EditClub() { return Child(Raw.ToSharedRef(), TEXT("raceClub")); }
--- a/Game/Source/WipeoutBuggy/RaceClub.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClub.cpp
@@ -22,7 +22,7 @@ namespace
 	{
 		if (const TSharedPtr<FJsonObject> Is = Part(P, Name)) return Is.ToSharedRef();
 		const TSharedRef<FJsonObject> New = MakeShared<FJsonObject>();
-		P.Club()->SetObjectField(Name, New);
+		P.EditClub()->SetObjectField(Name, New);
 		return New;
 	}
@@ -190,7 +190,7 @@ FRaceCupRun FRaceClub::Run(const UProfile& P)
 void FRaceClub::KeepRun(UProfile& P, const FRaceCupRun& Run)
 {
-	if (!Run.IsOn()) { P.Club()->RemoveField(TEXT("cup")); return; }
+	if (!Run.IsOn()) { if (const TSharedPtr<FJsonObject> C = P.Club()) C->RemoveField(TEXT("cup")); return; }
@@ -200,7 +200,7 @@ void FRaceClub::KeepRun(UProfile& P, const FRaceCupRun& Run)
 	O->SetObjectField(TEXT("places"), Places);
-	P.Club()->SetObjectField(TEXT("cup"), O);
+	P.EditClub()->SetObjectField(TEXT("cup"), O);
 }
```

---

### 8. `ARoadTrip` still reads/writes a separate legacy `RoadTrip.json` alongside `RoadTripBook.json` that is never cleared by `FTripBook::Forget()` or synced by Cloud Saves
- **Where:** `Game/Source/WipeoutBuggy/RoadTrip.cpp:162-166, 178, 213-221`; `Game/Source/WipeoutBuggy/TripBook.cpp:34, 233-238`; `Game/Source/WipeoutBuggy/ModeTrophies.cpp:145, 198`
- **How bad:** Medium — split-brain progress between two files (`RoadTrip.json` vs `RoadTripBook.json`). `RoadTrip.json` stores `Postcards`, `Best` (best kills shown on trip start at `RoadTrip.cpp:178`: `"Your best: %d knocked out"`), and `Cleared`. `FTripBook::Forget()` only clears `RoadTripBook.json`, and `FCloudSaves` (`ModeTrophies.cpp`) only syncs `RoadTripBook.json`, so after a reset or on a second device `RoadTrip.json` shows stale or zero kill records and postcard flags.
- **How to trigger:** Complete a Road Trip (sets `RoadTrip.json` `Best = 5000`), reset Road Trip via F1 (`FTripBook::Forget()`), start a new trip -> banner still says `"Your best: 5000 knocked out"`. Or sync Road Trip to PC B via Cloud Saves -> PC B gets `RoadTripBook.json` (`Bests.Kills`), while `RoadTrip.json` has `Best = 0`.
- **Suggested fix:** Read the start-of-trip kill record from `FTripBook::Get().Best("Kills")` (taking `FMath::Max` with any legacy `RoadTrip.json` `Best` once) or delete/clear `RoadTrip.json` in `FTripBook::Forget()` and remove the duplicate record.

---

### 9. `ARaceClubGhost::Unpack()` silently converts invalid hex characters to `0` and accepts non-monotonic `S`, breaking binary search in `Lead()`
- **Where:** `Game/Source/WipeoutBuggy/RaceClubGhost.cpp:42-47, 65-79, 138-141`
- **How bad:** Medium — a corrupted or hand-edited `ghost-*.json` is accepted as a valid ghost with zeroed coordinates/angles or out-of-order track stations `S`, causing `ARaceClubGhost::Lead()`'s binary search (`:138-141`) to display bogus ahead/behind split times.
- **How to trigger:** Put non-hex characters (or uppercase hex `A-F`) or decreasing `S` values in `"way"` inside `ghost-SaltRushLong.json` -> `Unpack()` returns `true` instead of rejecting the corrupt ghost.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceClubGhost.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClubGhost.cpp
@@ -40,10 +40,13 @@ namespace
-	int32 Take(const FString& From, int32& At)
+	bool Take(const FString& From, int32& At, int32& Out)
 	{
 		int32 V = 0;
-		for (int32 i = 0; i < 4; ++i) { const TCHAR C = From[At++]; V = V * 16 + (C >= TEXT('a') && C <= TEXT('f') ? C - TEXT('a') + 10 : C >= TEXT('0') && C <= TEXT('9') ? C - TEXT('0') : 0); }
-		return V;
+		for (int32 i = 0; i < 4; ++i)
+		{
+			const TCHAR C = From[At++];
+			if (C >= TEXT('a') && C <= TEXT('f')) V = V * 16 + (C - TEXT('a') + 10);
+			else if (C >= TEXT('0') && C <= TEXT('9')) V = V * 16 + (C - TEXT('0'));
+			else return false;
+		}
+		Out = V;
+		return true;
 	}
@@ -69,13 +72,15 @@ bool ARaceClubGhost::Unpack(const FString& Text, TArray<FMoment>& Into)
 	for (int32 At = 0; At < Text.Len(); )
 	{
 		FMoment& M = Into.AddDefaulted_GetRef();
-		const auto Place = [&] { return double((Take(Text, At) - Half) * Step); };
-		const auto Angle = [&] { return double(Take(Text, At) - Half) / 180.; };
-		M.At.X = Place(); M.At.Y = Place(); M.At.Z = Place();
-		M.Turn.Pitch = Angle(); M.Turn.Yaw = Angle(); M.Turn.Roll = Angle();
-		M.S = Take(Text, At) * .1f;
+		int32 Raw[7] = {};
+		for (int32 k = 0; k < 7; ++k) if (!Take(Text, At, Raw[k])) { Into.Reset(); return false; }
+		M.At.X = double((Raw[0] - Half) * Step); M.At.Y = double((Raw[1] - Half) * Step); M.At.Z = double((Raw[2] - Half) * Step);
+		M.Turn.Pitch = double(Raw[3] - Half) / 180.; M.Turn.Yaw = double(Raw[4] - Half) / 180.; M.Turn.Roll = double(Raw[5] - Half) / 180.;
+		M.S = Raw[6] * .1f;
+		if (Into.Num() > 1 && M.S < Into[Into.Num() - 2].S) { Into.Reset(); return false; }
 	}
```

---

## Low: Minor Legacy Migration Edge Cases

### 10. Minor legacy `Settings.json` edge cases: off-step `voice` on pre-`motorvol` migration and invalid ones-digits in `autonew`
- **Where:** `Game/Source/WipeoutBuggy/GameSettings.cpp:153, 213`; `Game/Source/WipeoutBuggy/BuildIsland.cpp:348-355`
- **How bad:** Low — cosmetic/validation polish only.
- **Details:**
  1. In `GameSettings.cpp:213`, migrating a pre-`motorvol` `Settings.json` computes `Values["voice"] = FMath::RoundToInt32(Values["sfx"] * Values["voice"] / 100.f);` (e.g., `80 * 70 / 100 = 56`), which is not a multiple of the `voice` slider's step (`10`), leaving the slider stepping through `46, 56, 66...` until reset. Rounding to the nearest 10 (`FMath::RoundToInt32(Values["sfx"] * Values["voice"] / 1000.f) * 10`) keeps it on-grid.
  2. In `GameSettings.cpp:153`, `autonew` (iPhone tower auto-upgrade preset encoded as `left * 10 + right`, each `0..6`) is validated as a raw slider `0..66`, accepting values with ones-digit `7..9` (e.g., `48`). `ARoundGame::ToggleGoal()` (`RoundGame.cpp:2021`) safely rejects `Tier > 6`, so this never crashes — it simply drops the right-path auto-goal silently instead of clamping `Steps % 10` to `6`.

---

## Verified Clean for Version 13.9 and iPhone Saves

The following 13.9 (`66e7260bd`) and iPhone (`630a5b37a`) upgrade paths were checked in full and work cleanly in `f417623b9`:
- **`Profile.json` map-unlock migration (`Race_*` -> `Map_*`):** `data/unlocks.csv` replaced `Race_<Map>` (`StarsForRace`) with `Map_<Map>` (`StarsForMap`), but `Profile.json` never stored `Race_<Map>` IDs (only bare map names in `unlocked.maps`). `UProfile::Owns(KMap, Name)` (`Profile.cpp:531`) derives map ownership from `StarsOn(MapBefore(Name))` and `Open[KMap]`, so a 13.9/iPhone player who beat Coast without winning `SaltRush` automatically unlocks `Redwater`, and `AddMaps()` (`Profile.cpp:621-626`) checks `StarsBefore < StarsForMap()` and `!Had->Contains(Map)` so `NewMap` (+250 pts) is neither doubled nor lost. `FRaceClub::IsCourseOpen()` (`RaceClub.cpp:155`) and `IsCupOpen()` (`:143`) carry forward existing `RacesWon` and map unlocks, and `MenuRaceClub.cpp:552` / `MenuRaceClubPhone.cpp:402` display existing `<Track>Long.txt` race best times alongside new Time Trial records.
- **`Profile.json` `CheckProfile` & unknown/renamed IDs:** No car, driver, tower, map, hat, enemy, or weapon internal ID was removed or renamed between 13.9/iPhone and `f417623b9` (`Sharknado` changed only its `DisplayName` to `Shark-go-round`, keeping its internal ID `Sharknado` in `weapons.csv` and `super_weapons.csv`). `CheckProfile()` ignores new/unknown sections (`raceClub`, `cloud`, `pendingFinish`, `towersByMap`, `raceTimesToWrite`, `chestPoints`, `buildLessons`).
- **`Round.json` mid-round checkpoints & Dam `pendingFinish`:** Diff from 13.9/iPhone to `f417623b9` in `RoundSave.cpp` only added `R.Beat.RealLeft = R.Beat.Left;` and changed in-memory `TowerFlight` ownership; the JSON schema is 100% compatible with 13.9 and iPhone `Round.json` files (apart from the already-reported `PlayedElsewhere` cloud-sync bug in `review-886` #2).
- **iPhone `Race.json` (`FRaceResume`):** An interrupted iPhone race (`{"version": 1, "race": "SaltRush"}` without `"for"`, `"name"`, `"setup"`) cleanly falls back in `PhoneApp.cpp:84-91` to `ERaceFor::Free` with default `FRaceSetup` (`bLong = true, Rivals = 7, Rule = "Classic", Class = "Salty"`).
- **13.9 `Settings.json` & iPhone `Settings.json` load path:** `ButtonBindings.inl` is unchanged since 13.9 (`Boost`/`boost` case migration works; `buttons`/`shortcuts` split from 13.6/13.7 works); iPhone's `ownPicture: true` cleanup (`GameSettings.cpp:432`) and 120 Hz -> 60 Hz `pace` fallback (`:122, 207`) work cleanly (aside from Finding #6 wiping unknown `"values"` keys on save).
- **13.9 `DrivingTune.json`:** The two removed F1 keys (`AllRaces`, `StarsForRace`) are silently ignored by `UTunePanel::Load()` (`TunePanel.cpp:913`) and cleanly omitted on `Save()` (aside from Finding #4 if `RaceFast = 0` was saved).
- **`Hats.json`, `Newcomers.json`, `<Track>Long.txt`, and `TideMakerCode.cpp` (`ISLE` codes):** All checked; `TideMakerCode.cpp:116-242` validates checksum, version (`Made > Version -> Reading::Newer`), bit bounds, and trailing padding bits cleanly.
- **`WipeoutBuggyStore` save folder isolation (`SafeFile.cpp:20`):** Intentional for Steam builds (`docs/release.md:26`), not an accidental regression.
