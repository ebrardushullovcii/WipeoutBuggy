# Windows and Shipping Review (by Reading)

**Commit reviewed:** `f417623b9` (`origin/claude/project-thread-4cjhg6`)  
**What was read:** All 1,142 C++ headers and sources under `Game/Source/WipeoutBuggy/` (main game, races, Tower Defense, Road Trip), `Game/Plugins/WildPicture/`, `Game/WipeoutBuggy.uproject`, `Game/Config/{DefaultGame.ini,DefaultEngine.ini,Windows/*}`, `Game/Tools/{Build.ps1,make_zip.py,make_store.py,check_package.py,build_trip.py,build_trip_lands.py}`, and `data/*.csv`. Skimmed all prior review branches (`origin/vm/review-*`, `origin/vm/check-*`, `origin/trip-jobs/4-10-windows-by-reading`, `docs/findings/tide-13-windows-review.md`, `docs/findings/tide-14-unreal-review-by-reading.md`) and omitted issues already reported there (such as Trip `NO_LOGGING` unused vars in `TripFilm.cpp`/`TripWalk.cpp`, `HornBoo` case-aliasing, `StoreSteam.cpp` lifecycle bugs, `RaceNet.cpp` uptime wrap, and Tide `C4458`/`C4883` items).  
**What was not checked / could not be verified by reading alone:** No Windows MSVC or UE 5.9 Shipping compile/cook/package was executed on this Linux machine. Binary `.uasset`/`.umap` files and `.ttf` glyph tables were not inspected; any inference about engine-internal UE 5.9 macros or font glyph coverage is explicitly marked as a **Guess**.

---

## 1. Critical — `/Game/Art/Trip` (Amusement Park) is missing from `DefaultGame.ini` `DirectoriesToAlwaysCook` (plus 6 dynamically loaded map folders)

- **Where:** `Game/Config/DefaultGame.ini:57-93`, `Game/Tools/Build.ps1:94-96`, `Game/Tools/build_trip_lands.py:9`, `Game/Source/WipeoutBuggy/TripShowsNew.cpp:21-22,90`, `data/trip_scenery.csv`, `data/trip_places.csv`, `data/trip_exits.csv:29`
- **How to trigger:**
  1. Import the Amusement Park assets into `Game/Content/Art/Trip/` (as `build_trip_lands.py:9` writes them) and run `Game/Tools/Build.ps1 -Shipping` (or package from the Editor / `RunUAT BuildCookRun`).
  2. With `Build.ps1`: line 95 immediately throws `"Content\Art\Trip did not get into the package. Add it to DefaultGame.ini."` and aborts packaging.
  3. With direct `RunUAT` / Editor packaging: packaging succeeds, but because Road Trip runs on `Blank.umap` and loads all Park assets dynamically by string path (`Trip/Park/*`), none of the 121 CSV-referenced meshes or the 3 C++-referenced event meshes (`Rolling_wheel`, `Firework`, `Claw_open`/`Claw_shut`) are cooked into the Shipping `.pak`/IoStore. Driving into the Park land in Shipping leaves scenery, sights, exits, and events invisible while working in Editor.
  4. **Related exposure (same file):** `data/trip_*.csv` also dynamically loads 180 mesh/plant paths under six map subfolders that are NOT in `DirectoriesToAlwaysCook`:
     - `/Game/Art/Maps/Airport/Plants` (5 refs, e.g. `trip_scenery.csv:80` `Blossom_00_LOD0`)
     - `/Game/Art/Maps/Corn/Meshes` (38 refs, e.g. `trip_exits.csv:19` `Gate_County_Fair`)
     - `/Game/Art/Maps/Dam/Meshes` (41 refs, e.g. `trip_exits.csv:11` `Lake_Gauge`)
     - `/Game/Art/Maps/Dam/Plants` (8 refs, e.g. `trip_scenery.csv:59` `Fir_00_LOD0`)
     - `/Game/Art/Maps/Moon/Meshes` (45 refs, e.g. `trip_exits.csv:5` `Black_Run_arrival`)
     - `/Game/Art/Maps/Ship/Meshes` (43 refs, e.g. `trip_exits.csv:16` `Gate`)  
     Any mesh or `_LOD0` plant in those folders that is not statically placed in its main-game `.umap` will be silently dropped in Shipping (the same reason `Corn/Plants`, `Redwater/*`, `Ski/*`, and `Airport/Meshes` had to be listed explicitly at `DefaultGame.ini:83,86-92`).
- **How bad:** Critical — blocks Windows Shipping packaging via `Build.ps1` once Park art is imported, or ships an empty Park land (and potentially missing Road Trip props/plants on Airport/Corn/Dam/Moon/Ship) in packaged builds.
- **Suggested fix:**
```diff
--- a/Game/Config/DefaultGame.ini
+++ b/Game/Config/DefaultGame.ini
@@ -90,6 +90,13 @@
 +DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Ski/Meshes")
 +DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Ski/Plants")
 +DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Airport/Meshes")
++DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Airport/Plants")
++DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Corn/Meshes")
++DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Dam/Meshes")
++DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Dam/Plants")
++DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Moon/Meshes")
++DirectoriesToAlwaysCook=(Path="/Game/Art/Maps/Ship/Meshes")
++DirectoriesToAlwaysCook=(Path="/Game/Art/Trip")
 +DirectoriesToAlwaysCook=(Path="/Engine/BasicShapes")
 +DirectoriesToAlwaysStageAsNonUFS=(Path="Data")
 +DirectoriesToAlwaysStageAsNonUFS=(Path="UI/Fonts")
```

---

## 2. High — 10 file-scope static constructors register UE global delegates (Monolithic Shipping Static Initialization Order Fiasco)

- **Where:**
  - `Game/Source/WipeoutBuggy/WorldOff.cpp:297-315` (`FCoreUObjectDelegates::PreLoadMap`, `FWorldDelegates::OnWorldBeginTearDown`, `FCoreDelegates::ApplicationWillDeactivateDelegate`, `ApplicationWillEnterBackgroundDelegate`, `ApplicationHasReactivatedDelegate`, `OnPreExit`)
  - `Game/Source/WipeoutBuggy/TreeFade.cpp:83-89` (`FCoreUObjectDelegates::PreLoadMap`)
  - `Game/Source/WipeoutBuggy/HeightOccluder.cpp:29-35` (`FCoreUObjectDelegates::PreLoadMap`)
  - `Game/Source/WipeoutBuggy/PhoneApp.cpp:519-525` (`FCoreUObjectDelegates::PreLoadMap`)
  - `Game/Source/WipeoutBuggy/PhoneCpu.cpp:19-25` (`FCoreUObjectDelegates::PreLoadMap`)
  - `Game/Source/WipeoutBuggy/PhoneLab.cpp:90-95` (`FCoreDelegates::OnPostEngineInit`)
  - `Game/Source/WipeoutBuggy/PhonePace.cpp:52-63` (`FCoreUObjectDelegates::PreLoadMap`)
  - `Game/Source/WipeoutBuggy/PhoneSettings.cpp:71-77` (`FCoreDelegates::OnPostEngineInit`)
  - `Game/Source/WipeoutBuggy/PhoneSleep.cpp:17-23` (`FCoreUObjectDelegates::PreLoadMap`)
  - `Game/Source/WipeoutBuggy/PhoneUnseen.cpp:36-54` (`FCoreUObjectDelegates::PreLoadMap`)
- **How to trigger:** Build and link a **monolithic** target (Windows Shipping/Development standalone `.exe`, or iOS `.app`). Unlike the modular Editor build — where `UnrealEditor-Core.dll`, `CoreUObject.dll`, and `Engine.dll` finish CRT static initialization before `UnrealEditor-WipeoutBuggy.dll` is loaded — a monolithic Shipping `.exe` merges all engine and game `.obj` files into one `.CRT$XCU` initializer table with no guaranteed cross-TU ordering.
- **How bad:** High — classic C++ Static Initialization Order Fiasco (SIOF) that never reproduces in Editor. If any of these 10 `.obj` files initializes before `CoreDelegates.cpp.obj`, `UObjectGlobals.cpp.obj`, or `World.cpp.obj`:
  1. Calling `.AddLambda(...)` / `.AddStatic(...)` writes into an unconstructed `TMulticastDelegate` (allocating heap memory during CRT init before `GMalloc` is ready or locking an uninitialized `FRWLock`), risking a startup crash or heap corruption; or
  2. The engine's delegate constructor runs *after* the game's static constructor and re-initializes the delegate to empty, silently dropping the hook (so `FWorldOff::Reset()`, `FTreeFade::Reset()`, `FHeightOccluder::Reset()`, `FPhoneSettings::ApplyOnStart`, etc. never execute in Shipping, leaving stale `bDisableWorldRendering` or MPC/occluder state across map loads).
- **Suggested fix:** Register all 10 hooks either inside `FWipeoutBuggyModule::StartupModule()` (`WipeoutBuggy.cpp:173`, which already calls `FPhoneQuickStart::Begin()`, `FFrameBlackBox::RegisterDelegates()`, etc.) or via `FDelayedAutoRegisterHelper(EDelayedRegisterRunPhase::EndOfEngineInit, ...)` (already used in `WipeoutBuggy.cpp:40`, `OneGame.cpp`, `LongPictures.cpp`, `WildMoving.cpp`). Example for `WorldOff.cpp`:
```diff
--- a/Game/Source/WipeoutBuggy/WorldOff.cpp
+++ b/Game/Source/WipeoutBuggy/WorldOff.cpp
@@ -11,6 +11,7 @@
 #include "Misc/CommandLine.h"
 #include "Misc/CoreDelegates.h"
+#include "Misc/DelayedAutoRegister.h"
 #include "Misc/Parse.h"
@@ -294,10 +295,8 @@
 #endif
 
-	static struct FLifecycleHooks
-	{
-		FLifecycleHooks()
-		{
+	static FDelayedAutoRegisterHelper LifecycleHooks(EDelayedRegisterRunPhase::StartOfEnginePreInit, []
+	{
 			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FWorldOff::Reset(); });
 			FWorldDelegates::OnWorldBeginTearDown.AddLambda([](UWorld*) { FWorldOff::Reset(); });
 			FCoreDelegates::ApplicationWillDeactivateDelegate.AddLambda([] { FWorldOff::SetBackground(true); });
@@ -311,8 +310,7 @@
 				SoftCache.Reset();
 			});
 #endif
-		}
-	} LifecycleHooksInstance;
+	});
```
*(Apply the same `FDelayedAutoRegisterHelper` or `StartupModule()` pattern to the other 9 files.)*

---

## 3. High — Packaged Shipping `FName` case-aliasing (`WITH_CASE_PRESERVING_NAME == 0`) drops user settings in `GameSettings.cpp`

- **Where:** `Game/Source/WipeoutBuggy/GameSettings.cpp:73-159, 171, 177, 192-208, 216, 234` vs `Game/Source/WipeoutBuggy/GameData.cpp:112` and `data/*.csv`
- **How to trigger:**
  1. In Editor (`WITH_CASE_PRESERVING_NAME == 1`), `FName::ToString()` preserves each literal's exact casing, so `GameSettings::Save()` (`GameSettings.cpp:234`) writes `"level"`, `"mode"`, `"speed"`, `"count"`, `"fps"`, `"bright"`, `"pace"`, `"cam"`, `"all"`, `"cards"`, etc. in lowercase.
  2. In Packaged Shipping (`WITH_CASE_PRESERVING_NAME == 0`), `FName::ToString()` returns whichever capitalization was **first** entered into the global `FName` table during that process.
  3. `GameSettings.cpp:88, 192, 198-202` already hit this exact bug for `"engine"` (UE registered `"Engine"` first) and `"Boost"` (`card_signs.csv` registered `"Boost"` first, unless the PC comfort page opened `FGameSettings` before `FGameData::Load()`).
  4. However, `GameSettings.cpp:203` left case-sensitive `(*Is)->TryGetNumberField(R.Key.ToString(), V)` for all other 54 keys, and `GameSettings.cpp:171, 177` do the same for `firstPicture` (`FName("mode").ToString()`). Meanwhile, `GameData.cpp:112` turns every CSV column header into an `FName`, and engine UObject reflection registers common capitalized names at startup:
     - `level` (`Keep the horizon level`) vs `ULevel` (`Level`) and CSV headers in `modes.csv`, `endless.csv`, `garage_stats.csv`, `weapon_levels.csv`
     - `mode` (`Screen`: Fullscreen/Borderless/Window, also in `firstPicture`) vs CSV headers in `waves.csv`, `wave_scaling.csv`, `trophies.csv` and engine `Mode` properties
     - `speed` (`TD Game speed`) vs CSV headers in `enemies.csv`, `items.csv`, `merged_looks.csv`, `race_items.csv` and `trip_sets.csv:9` (`Speed`)
     - `count` (`Countdown after pause`) vs CSV headers in `waves.csv`, `weapon_levels.csv`, `wildlife.csv`, `trip_goals.csv`
     - `fps` (`Frame limit`) vs `strips.csv` header `Fps`
     - `bright` (`Brightness`) vs `strip_paints.csv` header `Bright`
     - `pace` (`Phone FPS`) vs `race_classes.csv`, `race_modes.csv`, `race_rivals.csv`, `trip_bosses.csv` header `Pace`
     - `cam` (`Camera`) vs `LookFilm.h` (`Cam`)
     - `all` (`Master volume`), `cards`, `shake`, `calm`, `signs`, `dead`, `gas` also have capitalized tokens in `data/*.csv` (`All`, `Cards`, `Shake`, `Calm`, `Signs`, `Dead`, `Gas`).
  5. Whenever a player's `Settings.json` was saved on a launch where `FGameSettings` initialized before `FGameData` (e.g. first-run comfort page / `FirstQuality()`), or from an Editor/earlier build, and a later Shipping launch registers the capitalized `FName` first (or vice versa), `TryGetNumberField(R.Key.ToString(), V)` misses the key in the case-sensitive `FJsonObject` map and silently resets those settings to default on startup.
- **How bad:** High — silently wipes player comfort, display mode, FPS cap, brightness, horizon-level, and TD game-speed settings across Shipping updates or between first-run and subsequent launches.
- **Suggested fix:** Never depend on `FName::ToString()` casing for JSON keys in `Settings.json`. Normalize written keys with `.ToLower()` (keeping `"Boost"` readable by matching case-insensitively on load):
```diff
--- a/Game/Source/WipeoutBuggy/GameSettings.cpp
+++ b/Game/Source/WipeoutBuggy/GameSettings.cpp
@@ -168,15 +168,24 @@
 		if (!Raw->TryGetObjectField(TEXT("firstPicture"), First))
 		{
 			const TSharedRef<FJsonObject> F = MakeShared<FJsonObject>();
-			for (const FName Key : { FName("mode"), FName("res") }) F->SetNumberField(Key.ToString(), Values.FindRef(Key));
+			for (const FName Key : { FName("mode"), FName("res") }) F->SetNumberField(Key.ToString().ToLower(), Values.FindRef(Key));
 			Raw->SetObjectField(TEXT("firstPicture"), F);
 		}
 		else for (FSettingPage& P : All) for (FSettingRow& R : P.Rows)
 		{
 			double V = 0.;
-			if ((R.Key != "mode" && R.Key != "res") || !(*First)->TryGetNumberField(R.Key.ToString(), V) || !FMath::IsFinite(V)) continue;
+			const FString Lower = R.Key.ToString().ToLower();
+			if (R.Key != "mode" && R.Key != "res") continue;
+			bool bRead = false;
+			for (const auto& Entry : (*First)->Values)
+				if (Entry.Key.Equals(Lower, ESearchCase::IgnoreCase) && Entry.Value.IsValid() && Entry.Value->TryGetNumber(V)) { bRead = true; break; }
+			if (!bRead || !FMath::IsFinite(V)) continue;
 			const int32 N = FMath::RoundToInt32(FMath::Clamp(V, 0., 1e9));
 			if (R.Options.ContainsByPredicate([N](const auto& O) { return O.Key == N; })) R.Default = Values[R.Key] = N;
 		}
@@ -194,14 +203,14 @@
 	if (bHasValues)
+	{
+		TMap<FName, double> ByKey;
+		for (const auto& Entry : (*Is)->Values)
+			if (double Val = 0.; Entry.Value.IsValid() && Entry.Value->TryGetNumber(Val) && FMath::IsFinite(Val))
+				ByKey.Add(FName(*Entry.Key), Val);
 		for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows)
 		{
-			double V;
-			// Older settings may have written the lower-case spelling. JSON keys are case-sensitive.
-			if (R.Key == "Boost")
-			{
-				if (!(*Is)->TryGetNumberField(TEXT("Boost"), V) && !(*Is)->TryGetNumberField(TEXT("boost"), V)) continue;
-			}
-			else if (!(*Is)->TryGetNumberField(R.Key.ToString(), V)) continue;
-			if (!FMath::IsFinite(V)) continue;
-			const int32 N = FMath::RoundToInt32(FMath::Clamp(V, -1e9, 1e9));
+			const double* FoundVal = ByKey.Find(R.Key);
+			if (!FoundVal) continue;
+			const int32 N = FMath::RoundToInt32(FMath::Clamp(*FoundVal, -1e9, 1e9));
 			// A resolution this screen doesn't have, or a choice from another version, falls back to the default.
 			if (R.IsSlider() ? N >= R.Least && N <= R.Most : R.Options.ContainsByPredicate([N](const auto& O) { return O.Key == N; })) Values[R.Key] = N;
 		}
+	}
@@ -231,7 +240,7 @@
 {
 	Raw->SetNumberField(TEXT("version"), 1);
 	const TSharedRef<FJsonObject> V = MakeShared<FJsonObject>(), B = MakeShared<FJsonObject>();
-	for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows) V->SetNumberField(R.Key.ToString(), Values[R.Key]);
+	for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows) V->SetNumberField(R.Key.ToString().ToLower(), Values[R.Key]);
```
*(Same case-insensitive lookup should be applied to `firstQuality` at line 187 and `bOldVolumes` / `camspeed` / `camstick` at lines 192 and 216.)*

---

## 4. High — Touch UI exposes the F1 developer/cheat menu in Store and Friends Shipping builds

- **Where:**
  - `Game/Source/WipeoutBuggy/Fingers.cpp:35-40, 64-68`
  - `Game/Source/WipeoutBuggy/MenuPhone.cpp:138`
  - `Game/Source/WipeoutBuggy/MenuResults.cpp:174`
  - `Game/Source/WipeoutBuggy/RaceScreens.cpp:725-732`
  - Compare intended Shipping gate: `Game/Source/WipeoutBuggy/TunePanel.cpp:482` (`static bool bOn = !UPlayLog::ForOthers();`)
- **How to trigger:**
  1. Run a Store or Friends Shipping build (`UPlayLog::ForOthers() == true`, e.g., iOS Shipping build or Windows Shipping Store/Friends build launched with `-faketouches`).
  2. `UTunePanel::KeysOn()` starts `false` so players cannot open the F1 cheat/debug menu with the keyboard.
  3. However, `MenuPhone.cpp:138`, `MenuResults.cpp:174`, and `RaceScreens.cpp:725-732` unconditionally draw an `"F1 menu"` button whenever touch UI is active, without checking `UTunePanel::KeysOn()`.
  4. Worse, `Fingers::OpenF1()` (`Fingers.cpp:38`) unconditionally sets `UTunePanel::KeysOn() = true;` before sending `EKeys::F1`, and the 3-finger 1-second hold gesture (`Fingers.cpp:64-68`, wired from `RoundController.cpp:209` and `RaceController.cpp:278`) calls `OpenF1()` unconditionally too.
- **How bad:** High — any player on a touch/phone Shipping Store build (or Windows Store/Friends build with `-faketouches`) sees an `"F1 menu"` button on the main menu and pause screens and can unlock all developer cheats (invincibility, XP, unlocks, wave skip) permanently for the session.
- **Suggested fix:** Gate the touch buttons and `Fingers::OpenF1()` / `Fingers::Three()` on `UTunePanel::KeysOn()` (so `-TuneKeys` or non-Store/Friends builds still have full F1 access, while Store/Friends Shipping hides it):
```diff
--- a/Game/Source/WipeoutBuggy/Fingers.cpp
+++ b/Game/Source/WipeoutBuggy/Fingers.cpp
@@ -35,8 +35,8 @@
 	void OpenF1(const APlayerController* Who)
 	{
+		if (!UTunePanel::KeysOn()) return;
 		UTunePanel* F1 = Who && Who->GetGameInstance() ? Who->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
-		UTunePanel::KeysOn() = true;
 		if (F1) F1->Key(EKeys::F1);
 	}
--- a/Game/Source/WipeoutBuggy/MenuPhone.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPhone.cpp
@@ -135,7 +135,7 @@
 	Grid.Reset();
 	DriverBadge(P);
-	Button(P, "F1", EPlate::Teal, { W - 214, H - 250 }, { 200, 84 }, TEXT("F1 menu"), 30, [this] { Fingers::OpenF1(Owner.Get()); }, nullptr, true);
+	if (UTunePanel::KeysOn()) Button(P, "F1", EPlate::Teal, { W - 214, H - 250 }, { 200, 84 }, TEXT("F1 menu"), 30, [this] { Fingers::OpenF1(Owner.Get()); }, nullptr, true);
 	Button(P, "Trophies", EPlate::Teal, { W - 214, H - 350 }, { 200, 84 }, TEXT("Achievements"), 24, [this] { OpenTrophies(); }, nullptr, true);
--- a/Game/Source/WipeoutBuggy/MenuResults.cpp
+++ b/Game/Source/WipeoutBuggy/MenuResults.cpp
@@ -171,7 +171,7 @@
 	Grid.Reset();
-	if (bTouch) Button(P, "F1", EPlate::Teal, { W - 214, 14 }, { 200, 92 }, TEXT("F1 menu"), 32, [this] { Fingers::OpenF1(Owner.Get()); }, nullptr, true);
+	if (bTouch && UTunePanel::KeysOn()) Button(P, "F1", EPlate::Teal, { W - 214, 14 }, { 200, 92 }, TEXT("F1 menu"), 32, [this] { Fingers::OpenF1(Owner.Get()); }, nullptr, true);
--- a/Game/Source/WipeoutBuggy/RaceScreens.cpp
+++ b/Game/Source/WipeoutBuggy/RaceScreens.cpp
@@ -722,7 +722,7 @@
 	if (!bAsk && !bTouch) Controls(P, { W * .5f + 310, 240 }, .9f);
-	if (!bAsk && bTouch)
+	if (!bAsk && bTouch && UTunePanel::KeysOn())
```

---

## 5. Medium-High — `FText::AsNumber()` formats Tower Defense numbers using the Windows OS regional locale

- **Where:**
  - `Game/Source/WipeoutBuggy/TideBook.cpp:156` (`FText::AsNumber(Toll[Who]).ToString()`)
  - `Game/Source/WipeoutBuggy/TideCard.cpp:573` (`FText::AsNumber(int(T.Dealt)).ToString()`)
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:36` (`*FText::AsNumber(V).ToString() + Uni(K.Unit)`)
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1117` (`FText::AsNumber(...).ToString()`)
- **How to trigger:** Run the Windows game with Windows Region format set to a non-English locale (e.g. German `de-DE`, French `fr-FR`, Spanish `es-ES`, Arabic `ar-EG`), open Tower Defense, view the Book (`TideBook`), inspect a Legendary tower with >= 1,000 damage (`TideCard`), or open the Island Maker rules (`TideMakerShow`).
- **How bad:** Medium-High — the entire game is English-only and every other screen formats integers with C-locale `FString::Printf(TEXT("%d"), ...)` (or explicit comma grouping). Because `FText::AsNumber()` uses ICU with the OS default locale:
  - On `de-DE` / `es-ES` / `it-IT` / `tr-TR` Windows, `1500` formats as `"1.500"` inside English sentences (`"1.500 damage so far"`, `"Starts with 1.500 XP"`), which English readers misread as `1.5`.
  - On `fr-FR` / `fi-FI` / `pl-PL` Windows, ICU inserts U+202F (narrow no-break space) or U+00A0 as the grouping separator. **[Guess]** Because the game uses custom Latin TTF fonts (`BowlbyOne-Regular.ttf`, `BarlowSemiCondensed-*.ttf`) rather than system fallback fonts, U+202F or non-Latin digits (Arabic/Thai locales) may render as missing-glyph tofu boxes (`□`) unless those fonts include those codepoints.
- **Suggested fix:** Format with an explicit invariant/English helper (or `FText::AsNumber(Value, nullptr, FInternationalization::Get().GetInvariantCulture())` / a tiny comma-grouping `FString` helper) at all 4 sites. Example using `FString::FormatAsNumber(int32)` (which uses `,` unconditionally, independent of OS locale):
```diff
--- a/Game/Source/WipeoutBuggy/TideBook.cpp
+++ b/Game/Source/WipeoutBuggy/TideBook.cpp
@@ -153,7 +153,7 @@
-		P.Text(FString::Printf(TEXT("Beaten so far: %s"), *FText::AsNumber(Toll[Who]).ToString()), { R, At.Y + 296 }, EFont::Black, 29, Mustard);
+		P.Text(FString::Printf(TEXT("Beaten so far: %s"), *FString::FormatAsNumber(Toll[Who])), { R, At.Y + 296 }, EFont::Black, 29, Mustard);
--- a/Game/Source/WipeoutBuggy/TideCard.cpp
+++ b/Game/Source/WipeoutBuggy/TideCard.cpp
@@ -570,7 +570,7 @@
-	P.Text(FString::Printf(TEXT("%s damage so far"),*FText::AsNumber(int(T.Dealt)).ToString()),At+FVector2f(Size.X*.5f,340),EFont::Black,26,Cream,EAlign::Center);
+	P.Text(FString::Printf(TEXT("%s damage so far"),*FString::FormatAsNumber(int32(T.Dealt))),At+FVector2f(Size.X*.5f,340),EFont::Black,26,Cream,EAlign::Center);
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -33,7 +33,7 @@
-		return *FText::AsNumber(V).ToString() + Uni(K.Unit);
+		return FString::FormatAsNumber(V) + Uni(K.Unit);
@@ -1114,7 +1114,7 @@
-	P.Text(FString::Printf(TEXT("Starts with %s XP"), *FText::AsNumber(D.Get(Tide::Dial::Coins) ? D.Get(Tide::Dial::Coins) : Tide::UsualCoins(D)).ToString()), { At.X + 202, Y }, EFont::ExtraBold, 24, Cream, EAlign::Center);
+	P.Text(FString::Printf(TEXT("Starts with %s XP"), *FString::FormatAsNumber(D.Get(Tide::Dial::Coins) ? D.Get(Tide::Dial::Coins) : Tide::UsualCoins(D))), { At.X + 202, Y }, EFont::ExtraBold, 24, Cream, EAlign::Center);
```

---

## 6. Medium — Unconditional `#include "ShaderCompiler.h"` outside `#if WITH_EDITOR`

- **Where:** `Game/Source/WipeoutBuggy/TideRaceWorld.cpp:23` (compared with its own `#if WITH_EDITOR` usage at line 392, and `#if WITH_EDITOR` guards around `#include "ShaderCompiler.h"` in `MenuTide.cpp:4`, `MenuTideMaker.cpp:19`, `MenuTidePace.cpp:15`, `MenuTideShow.cpp:16`, `TideSprites.cpp:28`)
- **How to trigger:** Compile a non-Editor / Shipping build (or any engine configuration where `ShaderCompiler.h` is stripped or pulls editor/cooking-only declarations).
- **How bad:** Medium — inconsistent with all 5 other callers in the repo and pulls unnecessary shader-compiler headers into every non-Editor/Shipping compile of `TideRaceWorld.cpp`, risking a Shipping compile break on UE updates.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TideRaceWorld.cpp
+++ b/Game/Source/WipeoutBuggy/TideRaceWorld.cpp
@@ -20,7 +20,9 @@
 #include "Engine/OverlapResult.h"
 #include "EngineUtils.h"
 #include "UnrealClient.h"
+#if WITH_EDITOR
 #include "ShaderCompiler.h"
+#endif
```

---

## 7. Medium — Missing direct includes (relying on transitive PCH/header leakage with `bUseUnity = false`)

`WipeoutBuggy.Build.cs` sets `bUseUnity = false`, so every `.cpp` compiles standalone against `WipeoutBuggyPCH.h`. The files below use standard C++ library symbols or non-PCH Unreal types without including their defining header directly. They only compile today because another header happens to pull them in transitively (and are fragile across MSVC toolset updates, Clang/iOS vs MSVC STL differences, and UE 5.x header cleanups).

### 7a. Missing standard C++ headers
| File & Line | Symbol used | Missing header |
|---|---|---|
| `Game/Source/WipeoutBuggy/SaveWriter.h:49` | `std::atomic` | `<atomic>` |
| `Game/Source/WipeoutBuggy/CropCircle.h:16` | `std::pair` | `<utility>` |
| `Game/Source/WipeoutBuggy/CornTrick.cpp:260` | `std::vector`, `int16_t` | `<vector>`, `<cstdint>` |
| `Game/Source/WipeoutBuggy/TideCrew.cpp:404` | `std::cos` | `<cmath>` |
| `Game/Source/WipeoutBuggy/TideCard.cpp:311` | `std::swap` | `<utility>` |
| `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1040` | `std::remove_if` | `<algorithm>` |
| `Game/Source/WipeoutBuggy/TideHeroes.cpp:85, 283` | `std::vector`, `uint32_t` | `<vector>`, `<cstdint>` |
| `Game/Source/WipeoutBuggy/TideMaker.cpp:47, 153, 324` | `std::vector`, `std::move`, `std::pair` | `<vector>`, `<utility>` |
| `Game/Source/WipeoutBuggy/TideMakerCode.cpp:32, 131` | `std::vector`, `std::move` | `<vector>`, `<utility>` |
| `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:49, 80` | `std::vector`, `std::move` | `<vector>`, `<utility>` |
| `Game/Source/WipeoutBuggy/TideQuirks.cpp:181` | `std::move` | `<utility>` |
| `Game/Source/WipeoutBuggy/TideRobot.cpp:119` | `std::swap` | `<utility>` |
| `Game/Source/WipeoutBuggy/TideTowers.cpp:289` | `std::swap` | `<utility>` |
| `Game/Source/WipeoutBuggy/TideWeek.cpp:75` | `std::move` | `<utility>` |
| `Game/Source/WipeoutBuggy/TideAttack.cpp:39` | `std::vector` | `<vector>` |
| `Game/Source/WipeoutBuggy/TidePaint.cpp:126` | `std::vector` | `<vector>` |
| `Game/Source/WipeoutBuggy/MenuTideShow.cpp:180` | `std::vector` | `<vector>` |

### 7b. Missing non-PCH Unreal headers & fragile relative include
| File & Line | Symbol used | Missing header |
|---|---|---|
| `Game/Source/WipeoutBuggy/TideKeepsake.cpp:33` | `Algo::FindBy` (only includes `TideCrew.h` & `TideMarks.h`) | `"Algo/Find.h"` |
| `Game/Source/WipeoutBuggy/MenuControlCheck.cpp:22` | `FInputKeyEventArgs` (`PlayerController.h` only forward-declares it) | `"InputKeyEventArgs.h"` |
| `Game/Source/WipeoutBuggy/MenuScreenWalk.cpp:56` | `FInputKeyEventArgs` | `"InputKeyEventArgs.h"` |
| `Game/Source/WipeoutBuggy/MenuTideMaker.cpp:69` | `FInputKeyEventArgs` | `"InputKeyEventArgs.h"` |
| `Game/Source/WipeoutBuggy/HeldKeys.h:21` | `FInputKeyEventArgs` (in header!) | `"InputKeyEventArgs.h"` |
| `Game/Source/WipeoutBuggy/Census.cpp:250` | `FDelayedAutoRegisterHelper` | `"Misc/DelayedAutoRegister.h"` |
| `Game/Source/WipeoutBuggy/CutWithoutPicture.cpp:41` | `FDelayedAutoRegisterHelper` | `"Misc/DelayedAutoRegister.h"` |
| `Game/Source/WipeoutBuggy/ShadowReport.cpp:183` | `FDelayedAutoRegisterHelper` | `"Misc/DelayedAutoRegister.h"` |
| `Game/Source/WipeoutBuggy/CrowdFast.cpp:122` | `UE::Tasks::Launch` | `"Tasks/Task.h"` |
| `Game/Source/WipeoutBuggy/SeatMasks.h:81` | `IFileManager::Get()` (in header!) | `"HAL/FileManager.h"` |
| `Game/Source/WipeoutBuggy/LootField.cpp:423` | `FAutoConsoleVariableRef` | `"HAL/IConsoleManager.h"` |
| `Game/Source/WipeoutBuggy/MergedArt.cpp:28` | `FAutoConsoleVariableRef` | `"HAL/IConsoleManager.h"` |
| `Game/Source/WipeoutBuggy/WorldOff.cpp:301` | `FCoreUObjectDelegates` | `"UObject/UObjectGlobals.h"` |
| `Game/Source/WipeoutBuggy/LongPictures.cpp:85` | `FPlatformProcess::Sleep` | `"HAL/PlatformProcess.h"` |
| `Game/Source/WipeoutBuggy/MoveBoxTool.cpp:212` | `FModuleManager::LoadModuleChecked` | `"Modules/ModuleManager.h"` |
| `Game/Source/WipeoutBuggy/WildMoving.cpp:4` | `#include "../../Plugins/WildPicture/Source/WildPicture/Public/WildMovers.h"` | Fragile relative path instead of adding `"WildPicture"` include path / module dependency |

- **How to trigger:** Compile any of these files after removing a transitive include in an included game header, turning off PCH, upgrading MSVC/UE, or building the `Tide*.cpp` rule files with a stricter standard library (e.g. MSVC `<vector>` vs libstdc++).
- **How bad:** Medium — breaks standalone compilation on Windows/iOS/UE upgrades without warning.
- **Suggested fix:** Add the listed `#include` directly to each file.

---

## 8. Medium — Side effects inside `UE_LOG` and Shipping-compiled work wasted when `NO_LOGGING=1`

### 8a. Side effects inside `UE_LOG(...)` arguments
- **Where:**
  - `Game/Source/WipeoutBuggy/ReachTest.cpp:462`:
    ```cpp
    UE_LOG(LogTemp, Display, TEXT("REACH: %s %s"), *File, G.Save(File + TEXT(".bin.gz")) ? TEXT("written") : TEXT("could NOT be written"));
    ```
  - `Game/Source/WipeoutBuggy/PhoneMaterials.cpp:71`:
    ```cpp
    UE_LOG(LogTemp, Display, TEXT("PhoneMaterials: %s, %s (%d so far)"), *M->GetName(), bSamples ? TEXT("fades by samples") : TEXT("fades without dots"), ++Count);
    ```
- **How to trigger:** Compile with `NO_LOGGING=1` or `UE_LOG` verbosity compiled below `Display`. `ReachTest.cpp` is guarded by `#if !UE_BUILD_SHIPPING` (and `PhoneMaterials.cpp` by `#if WITH_EDITOR`), so neither runs in Shipping, but in any Development/Test build with logging disabled, `-ReachTest -ReachOut=...` silently never writes `.bin.gz` files!
- **Suggested fix (`ReachTest.cpp:462`):**
```diff
--- a/Game/Source/WipeoutBuggy/ReachTest.cpp
+++ b/Game/Source/WipeoutBuggy/ReachTest.cpp
@@ -459,7 +459,8 @@
 			if (FString Folder; FParse::Value(FCommandLine::Get(), TEXT("ReachOut="), Folder))
 			{
 				const FString File = Folder / FString::Printf(TEXT("reach-%s"), *Name.ToString().ToLower());
-				UE_LOG(LogTemp, Display, TEXT("REACH: %s %s"), *File, G.Save(File + TEXT(".bin.gz")) ? TEXT("written") : TEXT("could NOT be written"));
+				const bool bSaved = G.Save(File + TEXT(".bin.gz"));
+				UE_LOG(LogTemp, Display, TEXT("REACH: %s %s"), *File, bSaved ? TEXT("written") : TEXT("could NOT be written"));
 				Draw(File + TEXT(".txt"));
 			}
```

### 8b. Non-trivial Shipping-compiled work & unused locals when `NO_LOGGING=1`
In UE5 Shipping, `NO_LOGGING == 1` compiles `UE_LOG(...)` to a no-op, leaving the following Shipping-compiled code doing wasted work (and triggering MSVC C4189 / Clang `-Wunused-variable` if warnings are enabled):
- `Game/Source/WipeoutBuggy/SpeedTest.cpp:2178-2200`: Iterates every `UInstancedStaticMeshComponent` in the process via `TObjectIterator`, calls `GetInstanceTransform(k, InstTf, true)` for every instance of every ISM, and classifies mesh paths solely to feed a single `UE_LOG` at line 2198. Guard the block with `#if !NO_LOGGING`.
- `Game/Source/WipeoutBuggy/MenuSquares.cpp:90-101`: Calls `Round->Crowd()->Ground(...)` 10 times and `Grid.CanWalk(...)` 9 times per site solely to feed `UE_LOG` at line 100. Guard with `#if !NO_LOGGING`.
- `Game/Source/WipeoutBuggy/SoundBoard.cpp:900, 903-904`: Calls `Has(Asked)` an extra time (`bHas`) and defines `Called` solely for `UE_LOG` at line 904 (`bHas` is unused in Shipping).
- `Game/Source/WipeoutBuggy/Crowd.cpp:684-699`: Maintains static `SaidIn`/`SaidInWave` and runs a per-spawn check + `RoadZ` lookup on every wave/road solely for `UE_LOG` at line 696. Guard with `#if !NO_LOGGING`.
- Log-only timing / summary locals left unused in Shipping (`NO_LOGGING=1`): `DrainFlood.cpp:112` (`Began`), `RoundArt.cpp:237` (`From`), `TideLand.cpp:131` (`Start`), `RoundPreload.cpp:282` (`StartSec`), and `PhoneApp.cpp:319` (`RouteSummary` — keep the `RefreshOtherAudioAndRoute()` call because it has side effects, just discard or guard the return string).

---

## 9. Low-Medium — `GEngine->Exec(...)` console-variable calls silently no-op in Shipping

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuTide.cpp:861, 863` (`GEngine->Exec(nullptr, TEXT("r.ScreenPercentage 20"))` / `100`)
  - `Game/Source/WipeoutBuggy/MenuTest.cpp:1250` (`GEngine->Exec(GetWorld(), *FString::Printf(TEXT("%s %d"), Group, Level))`)
  - `Game/Source/WipeoutBuggy/SpeedTest.cpp:1083, 1092, 1847` (`GEngine->Exec(W, TEXT("stat unit"))`, `r.VSync`, etc.)
  - `Game/Source/WipeoutBuggy/TripFilm.cpp:259` (`GEngine->Exec(...)`)
  - `Game/Source/WipeoutBuggy/ShadowReport.cpp:193` (`GEngine->Exec(...)`)
- **How to trigger:** Run any of these built-in test/capture modes (`-SpeedTest=...`, `lookone`, `tideisles`, `TripFilm`, `ShadowReport`) in a Windows **Shipping** build.
- **How bad:** Low-Medium (only affects diagnostic/capture paths, not normal play) — in UE5 Shipping, `ALLOW_CONSOLE == 0` disables console-command CVar parsing inside `UEngine::Exec`, so `r.ScreenPercentage`, `sg.ShadowQuality`, `sg.PostProcessQuality`, and `stat unit` silently fail without error. Compare `WipeoutBuggy.cpp:64-112`, which specifically notes this Shipping behavior and sets CVars via `IConsoleManager::Get().FindConsoleVariable(...)->Set(...)`.
- **Suggested fix:** Replace `GEngine->Exec` CVar strings in `MenuTide.cpp:861,863` and `MenuTest.cpp:1250` with `IConsoleManager::Get().FindConsoleVariable(...)` (or `FSharedSettings`).

---

## 10. Low — Windows header `<rpcndr.h>` macro leakage (`small`/`interface`) & minor date double-space

- **Where:**
  - `Game/Source/WipeoutBuggy/ProblemZip.cpp:33` (`#include <ShlObj.h>`)
  - `Game/Source/WipeoutBuggy/LegacyPad.cpp:16-18` (`#include <dinput.h>`, `<hidsdi.h>`, `<hidpi.h>`)
- **How to trigger:** Both files properly wrap their includes in `Windows/AllowWindowsPlatformTypes.h` / `Windows/HideWindowsPlatformTypes.h`. However, `<ShlObj.h>` and `<dinput.h>` pull in `<rpcndr.h>`, which `#define`s `small char`, `interface __STRUCT__`, and `hyper __int64`. UE's `HideWindowsPlatformTypes.h` does **not** `#undef small`. Safe today only because `bUseUnity = false` and neither file uses an identifier named `small` after those lines; if unity builds are ever turned on or a variable named `small` is added later in either file, Windows MSVC will fail with cryptic syntax errors.
- **Suggested fix:** Add `#undef small` (and `#undef interface` if needed) immediately after `#include "Windows/HideWindowsPlatformTypes.h"` in `ProblemZip.cpp` and `LegacyPad.cpp`.
- **Minor formatting quirk (not locale-breaking):** `Game/Source/WipeoutBuggy/MenuScreens.cpp:870` calls `Date.ToFormattedString(TEXT("%e %B %Y"))`. UE's `FDateTime::ToFormattedString` uses a fixed English month table (so `%B` is safe across Windows locales), but `%e` pads single-digit days with a leading space, producing a double space on days 1–9 (`"Version 13.9 ·  2 January 2027"`). Calling `.TrimStart()` on the formatted date string removes the extra space.

---

## 11. Guesses (Need a real Windows Shipping build to settle)

1. **`GNumDrawCallsRHI[0]` / `GNumPrimitivesDrawnRHI[0]` in Shipping (`SpeedSwitches.cpp:624`, `FrameBlackBox.cpp:400-401`, `SpeedTest.cpp:1102-1103`, `PaceTest.cpp:129`):** **[Guess]** In UE5 Shipping (`STATS == 0`), `RHIGetGPUFrameCycles()` remains active, but whether `GNumDrawCallsRHI[0]` is incremented or permanently reads `0` depends on UE 5.9's `RHI_ENABLE_DRAW_CALL_STATS` / `WITH_RHI_BREADCRUMBS` definition for Win64 Shipping. If it reads `0` in Shipping, `SpeedSwitches.cpp:624` (`TickSmartOcc` when `SmartOccMode > 0`) would under-count draw calls and `FrameBlackBox`/`SpeedTest` would record `0` draw calls. Check one Shipping run's `SpeedTest` or `FrameBlackBox` output to confirm.
2. **Font glyph coverage for `FText::AsNumber()` on `fr-FR` / Arabic / Thai Windows (see #5):** **[Guess]** Without inspecting `Game/Content/UI/Fonts/{BowlbyOne-Regular,BarlowSemiCondensed-*}.ttf`, it is unverified whether U+202F (French thousands separator) renders as a narrow space or a missing-glyph box. Fixing #5 removes the risk either way.

---

## Checked and Found Clean

- **MSVC shadowing (`C4458`/`C4459`):** `python3 harness/names.py` reports 0 issues across all 1,142 files.
- **MSVC `C4099` (`struct` vs `class`) & GCC extensions:** 0 real mismatches (`CornCritics.cpp:261` matches `struct FMapSaucer::FHidden`), no `M_PI`, no GCC statement expressions or `and`/`or`/`not` tokens in C++ code.
- **Win32 macro collisions:** Checked 250+ Win32 macros (`min`, `max`, `near`, `far`, `GetObject`, `CreateWindow`, `DrawText`, `LoadImage`, `PlaySound`, `SendMessage`, `DeleteFile`, `MoveFile`, `CopyFile`, `Yield`, `ERROR`, `GetCurrentTime`, `UpdateResource`, etc.); all 8 Windows-header files pair `AllowWindowsPlatformTypes.h` / `HideWindowsPlatformTypes.h` 1:1, UE defines `NOMINMAX`, and no active collision exists.
- **`BuildFromMeshDescriptions` in Shipping:** All 5 callers (`LightShapes.cpp:154`, `SceneryCasters.cpp`, `WaveFoot.cpp:115`, `TideLand.cpp:266,561`, `TideStones.cpp:237`) initialize `UVChannelData.bInitialized` so meshes don't turn black/invisible in Shipping.
- **Save paths & Shipping Store/Friends isolation:** `WipeoutBuggy.cpp:40-55` (`ChooseSaved` `-UserDir` / `-NotInstalled`) and `SafeFile.cpp:18-31` (`WipeoutBuggyStore` / `WipeoutBuggyFriends` / `WipeoutBuggy`) isolate saves cleanly; `TripBook.cpp:151` iterates `FJsonObject::Values` with `FName(*Key)` (case-insensitive on load, immune to #3).
- **Non-ASCII UTF-8 string literals:** All 59 lines using `×`, `·`, `°`, `–`, `®` compile cleanly under UE5's `/utf-8` MSVC flag.
- **Float serialization / locale `Atof`:** No `setlocale` calls; `FString::Printf("%f")` and `FCString::Atof` / `Atod` and Unreal's JSON writer/reader are all C-locale invariant on Windows.
