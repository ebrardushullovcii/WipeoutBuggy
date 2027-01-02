# Review of PR 886: Achievements, Leaderboards, and Cloud Saves

**Reviewed:** `git diff origin/join/ios-into-next...origin/claude/project-thread-nar4m4` at commit `e8b686673` (base `origin/join/ios-into-next`).
**What was read:** All 55 non-binary changed files in full (plus surrounding callers in `RoundSave.cpp`, `MenuResults.cpp`, `Newcomers.cpp`, `Finds.cpp`, `SpecialEnemies.cpp`, `Phone.cpp`, `data/cars.csv`, `data/secret_cars.csv`, `data/drivers.csv`, `data/maps.csv`, `data/enemy_tips.csv`, `data/tank_hats.csv`, `data/super_weapons.csv`, `data/merged_towers.csv`, `data/waves.csv`, `data/endless_waves.csv`): `CloudSaves.{h,cpp}`, `SaveSteps.{h,cpp}`, `SafeFile.{h,cpp}`, `Profile.{h,cpp}`, `Stores.{h,cpp}`, `StoreSteam.cpp`, `StoreApple.cpp`, `Trophies.{h,cpp}`, `TrophyDesk.{h,cpp}`, `MenuTrophies.cpp`, `TrophyPage.cpp`, `MenuTrophyTest.cpp`, `MenuScreens.{h,cpp}`, `MenuPhone.cpp`, `MenuTest.{h,cpp}`, `TunePanel.{h,cpp}`, `GameData.cpp`, `RaceDirector.cpp`, `WipeoutBuggy.Build.cs`, `Game/Config/DefaultGame.ini`, `data/trophies.csv`, `data/boards.csv`, `data/README.md`, `stores/make.py`, `stores/README.md`, `stores/steam/{achievements,leaderboards,localization,stats}.csv`, `stores/apple/{achievements,leaderboards}.csv`, `sim/check-data.mjs`, `.github/workflows/build-check.yml`, `harness/{TrophyTests.cpp,Saves.cpp,SteamTry.cpp,Main.cpp,Makefile,harness.py}`, `harness/engine/{Later.h,steam/steam_api.h}`, and `docs/{store-features,decisions,how-to-run,README}.md`. Also ran `python3 stores/make.py --check` and `node sim/check-data.mjs` (both passed).
**What was not read / not tested:** The 168 generated binary icon files (`stores/steam/icons/*.png` and `stores/apple/icons/*.jpg`, verified only by file count via `make.py --check`), Unreal/Xcode compilation (especially `StoreApple.cpp`), and live Steam/Game Center/iCloud runtime behavior. No C++ build or harness binary was run.

Findings are ordered **worst first**. Unverified suspicions are explicitly labeled **Guess**.

---

## Critical: Save Mixing, Save Loss, and Crash

### 1. iCloud account switch on iOS mixes two different players' saves
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:46-51, 129`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:286`
- **How bad:** Critical — permanently merges two different players' saves together and uploads Player A's local save into Player B's iCloud account.
- **How to trigger:**
  1. Player A plays on an iPad/iPhone with iCloud enabled (`Profile.json` holds Player A's save; `Trophies.json` has `owner = A`'s Game Center ID).
  2. Player B signs into their Apple ID / iCloud on the same device (either while the game is running or between launches).
  3. On iOS, `FAppleStore::IsPlayersCloud()` returns `false` (`StoreApple.cpp:129`), so `FCloudSaves::IsOn()` (`CloudSaves.cpp:286`) skips the `FTrophies::Get().BelongsTo(Store.Player())` ownership check.
  4. If the switch happens while running, `NSUbiquitousKeyValueStoreDidChangeExternallyNotification` fires with `NSUbiquitousKeyValueStoreChangeReasonKey == NSUbiquitousKeyValueStoreAccountChange`. `StoreApple.cpp:48-50` only filters out `NSUbiquitousKeyValueStoreQuotaViolationChange`, so it increments `Came` (`HasNews() == true`).
  5. `TakeInCloud()` (or `UProfile::Initialize()` on relaunch) calls `Cloud.Join(Raw)` and merges Player B's iCloud letters straight into Player A's local `Profile.json`, then `Save()` calls `Cloud.Post(Root)` and writes Player A's local save into Player B's iCloud key-value store.
- **Suggested fix:** Check `NSUbiquitousKeyValueStoreAccountChange` in `StoreApple.cpp` (stop syncing and do not increment `Came` on account change), and bind iCloud sync to an owner token (either via `[[NSFileManager defaultManager] ubiquityIdentityToken]` archived/hashed as the cloud owner or by returning `true` from `IsPlayersCloud()` once `Store.Player()` is ready, noting that iCloud and Game Center can use separate Apple IDs so `ubiquityIdentityToken` is the accurate identifier for iCloud):
```diff
--- a/Game/Source/WipeoutBuggy/StoreApple.cpp
+++ b/Game/Source/WipeoutBuggy/StoreApple.cpp
@@ -47,8 +47,12 @@ public:
 		{
 			const NSInteger Why = [[[Note userInfo] objectForKey:NSUbiquitousKeyValueStoreChangeReasonKey] integerValue];
 			const bool bFull = Why == NSUbiquitousKeyValueStoreQuotaViolationChange;
-			AsyncTask(ENamedThreads::GameThread, [L, bFull] { if (L->Store) { if (bFull) UE_LOG(LogTemp, Warning, TEXT("iCloud has no more room for this game")); else ++L->Store->Came; } });
+			const bool bAccount = Why == NSUbiquitousKeyValueStoreAccountChange;
+			AsyncTask(ENamedThreads::GameThread, [L, bFull, bAccount] {
+				if (!L->Store) return;
+				if (bAccount) { L->Store->bCloud = false; UE_LOG(LogTemp, Warning, TEXT("iCloud account changed; cloud saves paused to avoid mixing saves")); }
+				else if (bFull) UE_LOG(LogTemp, Warning, TEXT("iCloud has no more room for this game"));
+				else ++L->Store->Came;
+			});
 		}] retain];
```
*(In addition, persist a hash of `[NSFileManager defaultManager].ubiquityIdentityToken` in `ThisDevice.json` or `Profile.json` — or return it from a dedicated `CloudOwner()` checked in `FCloudSaves::IsOn()` — so an Apple ID switch while the app is closed is also caught on next launch.)*

---

### 2. `UProfile::PlayedElsewhere` is never assigned, so syncing any round from another device silently discards waiting local rounds and pending Dam finales
- **Where:** `Game/Source/WipeoutBuggy/Profile.h:152, 286`; `Game/Source/WipeoutBuggy/Profile.cpp:276`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:129-135`; `Game/Source/WipeoutBuggy/RoundSave.cpp:279, 290-292`
- **How bad:** Critical — silent loss of an in-progress mid-round save (`Round.json`) or a pending Dam finale bonus (`pendingFinish`) whenever any round or endless run was played on another device.
- **How to trigger:**
  1. On PC B (`Played = 5`), play Coast up to wave 14 and quit to menu (creating `Round.json` with `Rounds = Me.Payouts() = 5`), or win Dam and quit before finishing the finale (`pendingFinish.finishPayout = 5`).
  2. On PC A, play 1 round (so PC A's cloud letter has `totals.rounds = 1`).
  3. Reopen PC B. `UProfile::Initialize()` runs `Cloud.Join(Raw)` -> `totals.rounds` becomes `6`, with `cloud.shares[A]["totals.rounds"] = 1`.
  4. `UProfile::ReadAll()` (`Profile.cpp:276`) reads `Played = 6` and `EndlessPaid = 0`, **but never calls `FCloudSaves::PlayedElsewhere(*Raw)`**. `PlayedElsewhere` stays `0` everywhere in the codebase.
  5. `Me.Payouts()` returns `6` instead of `5`. `FRoundSave::Has()` (`RoundSave.cpp:290, 292`) sees `Rounds (5) != Me.Payouts() (6)` (and `finishPayout (5) != 6`) and silently treats the waiting round / Dam finale as already paid and drops it.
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
```
*(Also verify the case where a player starts fresh on PC B with `Played = 0`, syncs `N` rounds from PC A so `Played = N` and `PlayedElsewhere = N`, giving `Payouts() = 0`: regular `Round.json` passes `Rounds == Me.Payouts()` (`0 == 0`), and winning Dam increments `Played` to `N+1` so `Payouts() = 1` passes `!Me.Payouts()` on `RoundSave.cpp:292`.)*

---

### 3. `FCloudSaves::Post()` stamps `cloud.me` and `cloud.shares` *after* `UProfile::Save()` already serialized `Profile.json` to disk (doubled sums on folder copy; offline `StartFresh` resurrected)
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:166-167, 404-414`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:147-164, 364, 399`
- **How bad:** Critical — `Profile.json` on disk is always one save behind on `cloud.shares` (and lacks `cloud` entirely after the first save or after `StartFresh`), causing two distinct bugs:
  1. **Offline `StartFresh()` resurrection:** Play one session on PC A online (`Profile.json` on disk has no `"cloud"` object; `cloud/<A>.json` has Era 1). Launch PC A offline and click Start Fresh. `FCloudSaves::StartOver()` (`CloudSaves.cpp:399`) checks `if (!IsOn() && !At(Old, TEXT("cloud"))) return;` — both are false/null, so `New` gets **no** `cloud.era = 2`. Next time PC A goes online, `Join()` sees empty Era 1 and resurrects the wiped save from `cloud/<A>.json`.
  2. **Doubled progress on save-folder copy:** Play 1 round on PC A (or `StartFresh` + 1 round) and close the game. `Profile.json` on disk has `points`, `totals`, etc., **without `cloud.me`**. Copy the save folder to PC B and launch online: `Stamp(Mine, B)` sees `Was` empty, attributes all existing points/rounds/wins/surfers/flips/seconds/sum-challenges to Device B, and then `Merge` adds PC A's cloud letter -> **every sum is doubled**. (Even on subsequent saves, `Profile.json` on disk has stale `shares[A]` from the *previous* save.)
- **How to trigger:**
  - In `UProfile::Save()` (`Profile.cpp:404-413`), `ForFile = FSafeFile::MakeText(Root)` runs at line 404, writes disk at line 408, and only calls `FCloudSaves::Get().Post(Root)` at line 413, which mutates `Root` via `Stamp(*Profile, Me)` (`CloudSaves.cpp:364`) *after* serialization.
  - Similarly in `UProfile::Initialize()` (`Profile.cpp:166-167`), when `!bCame`, `Cloud.Post(Raw)` stamps `Raw` in memory without writing `Raw` back to disk.
- **Suggested fix:** Stamp `Root` before `MakeText(Root)` in `UProfile::Save()` when `FCloudSaves::Get().IsOn()` (e.g. add `void FCloudSaves::Prepare(FJsonObject& Profile)` that calls `Stamp(Profile, Device())` when `IsOn()`):
```diff
--- a/Game/Source/WipeoutBuggy/Profile.cpp
+++ b/Game/Source/WipeoutBuggy/Profile.cpp
@@ -164,7 +164,7 @@ void UProfile::Initialize(FSubsystemCollectionBase& Collection)
 	else if (Found == FSafeFile::EFound::Partial) Notice = TEXT("Your saved game was damaged. We kept the parts we could read. The original is in the save folder.");
 	else if (Found == FSafeFile::EFound::Lost) Notice = TEXT("Your saved game was damaged and has no good copy. The damaged files are still in the save folder.");
 	if (bCame && Found != FSafeFile::EFound::Backup) Save(); // Backup has saved already
-	else { FTrophies::Get().ProfileSaved(*this); Cloud.Post(Raw.ToSharedRef()); }
+	else if (Cloud.IsOn() && !Raw->HasField(TEXT("cloud"))) Save(); // persist cloud.me/shares to disk too
+	else { FTrophies::Get().ProfileSaved(*this); Cloud.Post(Raw.ToSharedRef()); }
 }
@@ -401,6 +401,7 @@ void UProfile::Save(bool bWritesBeside)
 	else Root->RemoveField(TEXT("firstHour"));
 	if (BuildLessons) Root->SetNumberField(TEXT("buildLessons"), BuildLessons); else Root->RemoveField(TEXT("buildLessons"));
 	if (bFinishSeen) Root->SetBoolField(TEXT("finishTipSeen"), true); else Root->RemoveField(TEXT("finishTipSeen"));
+	if (FCloudSaves::Get().IsOn()) FCloudSaves::Stamp(*Root, FCloudSaves::Get().Device());
 	FString ForFile = FSafeFile::MakeText(Root);
```

---

### 4. Other modes' cloud saves (`modes`) ignore `bSameEra` in `FCloudSaves::Join()`, resurrecting wiped mode saves across eras
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:337-353`
- **How bad:** Critical / High — once another mode registers via `FCloudSaves::Provide()`, starting fresh (`Era` 2) or refusing a fresh start (`Era` 1 vs `Era` 2) still merges the wrong era's mode data into the current save on every `Join()`.
- **How to trigger:**
  1. Register a mode via `FCloudSaves::Provide("ModeX", ...)`. Play on Device A and Device B in Era 1.
  2. Start fresh on Device A (now Era 2). Device B's Era-1 letter is still in the cloud folder / iCloud.
  3. On Device A, `FCloudSaves::Join()` loops over all letters (`CloudSaves.cpp:337-353`). Lines 340–343 guard `Merge`, `hats`, and `met` with `if (bSameEra)`, but line 351 runs **outside** `if (bSameEra)`:
     `if (const FObj All_ = At(*L.Root, TEXT("modes"))) for (const auto& M : Modes()) if (const FObj Theirs = At(*All_, M.Key.ToString())) M.Value.Read(*Theirs);`
  4. Device B's Era-1 mode save is merged back into Device A's Era-2 save (and vice versa if Device B declines Era 2).
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/CloudSaves.cpp
+++ b/Game/Source/WipeoutBuggy/CloudSaves.cpp
@@ -348,7 +348,7 @@ bool FCloudSaves::Join(const TSharedRef<FJsonObject>& Profile)
 				const float Theirs = float(Num(Times, Key)), Best = ARaceDirector::BestOn(FName(*Key));
 				if (Theirs > 0.f && Theirs <= 86400.f && (Best <= 0.f || Theirs < Best)) ARaceDirector::WriteBest(FName(*Key), Theirs);
 			}
-		if (const FObj All_ = At(*L.Root, TEXT("modes"))) for (const auto& M : Modes()) if (const FObj Theirs = At(*All_, M.Key.ToString())) M.Value.Read(*Theirs);
+		if (bSameEra) if (const FObj All_ = At(*L.Root, TEXT("modes"))) for (const auto& M : Modes()) if (const FObj Theirs = At(*All_, M.Key.ToString())) M.Value.Read(*Theirs);
 		if (const FObj T = At(*L.Root, TEXT("trophies"))) FTrophies::Get().TakeIn(*T);
 	}
```

---

### 5. `StoreApple.cpp:38` calls UIKit `presentViewController:` off the main thread in `authenticateHandler`
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:33-40`
- **How bad:** Critical on iOS — UIKit crash / Main Thread Checker abort / corrupted view hierarchy when signing into Game Center.
- **How to trigger:** Launch on an iOS device where the user is not signed into Game Center so `GKLocalPlayer.authenticateHandler` delivers a non-nil `UIViewController* Sheet`. Apple does not guarantee `authenticateHandler` executes on the main thread; line 38 calls `[[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet animated:YES completion:nil]` directly on the callback thread.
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
+					UIViewController* Root = [IOSAppDelegate GetDelegate].IOSController;
+					if (Root && !Root.presentedViewController) [Root presentViewController:Sheet animated:YES completion:nil];
+				});
 				return;
 			}
```

---

## High: Silent Cloud Loss, Unreachable Achievement, iOS Background Data Loss, Migration & Setup Bugs

### 6. `StoreApple::PutLetter()` allows up to 200,000 UTF-16 chars, exceeding Apple's 64 KB UTF-8 per-key limit
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:142-148`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:391`
- **How bad:** High — once a letter grows past 64 KB UTF-8 (for example when other game modes attach via `FCloudSaves::Provide()`), iCloud silently drops writes while the game believes the upload succeeded (`bFailed = false`, `LastPosted = Text`), showing `"Cloud saves are on"` with no warning.
- **How to trigger:** `StoreApple.cpp:145` checks `if (!bCloud || Text.Len() > 200000) return false;`. Apple's `NSUbiquitousKeyValueStore` enforces a strict **64 KB (65,536 bytes UTF-8) per-key limit** (1 MB is the total across all keys). Any key whose UTF-8 byte length exceeds 64 KB fails with `NSUbiquitousKeyValueStoreQuotaViolationChange`, while `PutLetter` already returned `true`.
- **Suggested fix:** Check UTF-8 byte size against 64,000 bytes (leaving margin for key/plist overhead) and set a failure flag on `NSUbiquitousKeyValueStoreQuotaViolationChange`:
```diff
--- a/Game/Source/WipeoutBuggy/StoreApple.cpp
+++ b/Game/Source/WipeoutBuggy/StoreApple.cpp
@@ -142,8 +142,9 @@ public:
 	virtual bool PutLetter(const FString& From, const FString& Text) override
 	{
-		// All devices together get 1 MB. A letter of a full save is about 5 kB, see harness/TrophyTests.cpp.
-		if (!bCloud || Text.Len() > 200000) return false;
+		// NSUbiquitousKeyValueStore allows 1 MB total and 64 KB UTF-8 per key.
+		const FTCHARToUTF8 Bytes(*Text);
+		if (!bCloud || Bytes.Length() > 64000) return false;
 		[Cloud setString:IdOf(Text) forKey:IdOf(LetterKey + From)];
 		return true; // Apple sends it when it likes. Until then it's safe on the phone
 	}
```

---

### 7. Achievement `GuestList` ("Meet every special kind of surfer") is impossible to earn
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:107-109`; `data/trophies.csv:44`; `data/enemy_tips.csv:5`; `Game/Source/WipeoutBuggy/Newcomers.cpp:136-146`
- **How bad:** High — 1 of the 56 achievements (10 Game Center points) is permanently stuck at 19 of 20 and cannot be unlocked in normal play.
- **How to trigger:**
  1. `Trophies.cpp:108` counts every row of `data/enemy_tips.csv` except `"Surfer"` (`Kinds = 20`), which includes `"SmallSurfer"`.
  2. The only gameplay call to `FNewcomers::Meet()` is `FNewcomers::Now()` (`Newcomers.cpp:136-146`), which iterates only `Round.Crowd()->Special.InWave(Wave.Groups)`.
  3. `"SmallSurfer"` does not appear anywhere in `data/waves.csv` or `data/endless_waves.csv`; it is only spawned dynamically in `FreshFights.cpp:534` when a `CrowdCarrier` bursts or a `Builder` spawns them.
  4. Therefore `FNewcomers::Met("SmallSurfer")` is never set to `true` during gameplay.
- **Suggested fix:** Either exclude `"SmallSurfer"` in `Trophies.cpp:108` (if `Newcomers` intentionally never shows a wave banner for burst-spawned small surfers) or call `FNewcomers::Meet("SmallSurfer")` when small surfers spawn. The minimal fix in `Trophies.cpp`:
```diff
--- a/Game/Source/WipeoutBuggy/Trophies.cpp
+++ b/Game/Source/WipeoutBuggy/Trophies.cpp
@@ -105,7 +105,7 @@ namespace
 		N.Put("Hats", FTankHats::Owned(), Hats);
 		// The plain surfer needs no introduction, so nobody notes that one.
 		int32 Met = 0, Kinds = 0;
-		for (const FDataRow& R : D.Table("enemy_tips").Rows) if (const FName E(*R.Cells[0]); E != "Surfer") { ++Kinds; Met += FNewcomers::Met(E); }
+		for (const FDataRow& R : D.Table("enemy_tips").Rows) if (const FName E(*R.Cells[0]); E != "Surfer" && E != "SmallSurfer") { ++Kinds; Met += FNewcomers::Met(E); }
 		N.Put("EnemiesMet", Met, Kinds);
 	}
 }
```

---

### 8. iOS backgrounding (`PhoneSaves`) and async `UProfile::Save(true)` never flush `Trophies.json` or cloud letters, and `SaveUnfinished` / `PhoneSaves` skip `TrophyEyes.Watch()`
- **Where:** `Game/Source/WipeoutBuggy/MenuPhone.cpp:160-186`; `Game/Source/WipeoutBuggy/MenuResults.cpp:63-70`; `Game/Source/WipeoutBuggy/Profile.cpp:344-352, 410-413`
- **How bad:** High on iOS (Medium on PC) — when iOS Jetsam-kills a backgrounded app (`Deinitialize()` does not run), unsaved achievement progress (`DriftSeconds`, `Kilometres`, `SeaDives`, `Honks`, `IdleWaves`, `BestEndless` scores, and earned trophies from the last 30–90 s) and cloud letters are lost. On PC and iOS, async `Save(true)` (`Unlock`, `WelcomeDriver`, `GiveSticker`, `PayChests`, `LearnedBuild`, retry in `TryAgain`) never triggers `Cloud.Post()` once the background write finishes. Also, quitting/backgrounding right after a round ends before the next `Watch()` tick misses end-of-round achievements and `Spoil(bCheated)`.
- **How to trigger:**
  1. On iOS, play a round, earn `SeaDives`/`Honks`/`DriftSeconds`/chest points/stickers, switch apps (`PhoneLeaves` -> `PhoneSaves()`), and let iOS kill the backgrounded process. `PhoneSaves()` (`MenuPhone.cpp:160-171`) saves `Profile`, `RoundSave`, and `TankHats`, but never calls `FTrophies::Get().Keep(false)` or `FCloudSaves::Get().Post(Me().Raw.ToSharedRef())`.
  2. During a round, open chests (`PayChests` -> `Save(true)`), earn a sticker (`GiveSticker` -> `Save(true)`), or unlock a car/driver (`Save(true)`). `UProfile::Save(true)` returns at line 410 before `Cloud.Post(Root)`, and `UProfile::Hear()` (`Profile.cpp:344-352`) never posts to the cloud when `FSaveWriter` completes.
  3. Close or background the app on the exact frame `Round->IsOver()` turns true before `SMenuScreens::Watch()` runs. Both `SaveUnfinished()` (`MenuResults.cpp:68`) and `PhoneSaves()` (`MenuPhone.cpp:165`) call `Goals.Watch(*Round, Me(), 0.f)` before `PayResult()`, but neither calls `TrophyEyes.Watch(*Round, 0.f, false)`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/MenuPhone.cpp
+++ b/Game/Source/WipeoutBuggy/MenuPhone.cpp
@@ -162,12 +162,15 @@ void SMenuScreens::PhoneSaves()
 	if (!Owner.IsValid() || !Round) return;
 	if (Round->IsOver() && Round->HasSetup() && !Round->bQuiet && !Round->FromMoment() && !bPaidOut)
 	{
 		Goals.Watch(*Round, Me(), 0.f);
+		TrophyEyes.Watch(*Round, 0.f, false);
 		PayResult();
 	}
 	Me().Keep();
 	if (!Round->IsOver() && !Round->FromMoment()) KeepForLater();
 	FTankHats::RetrySave();
+	FTrophies::Get().Keep(false);
+	if (!Me().HasUnwrittenProgress()) FCloudSaves::Get().Post(Me().Raw.ToSharedRef());
 }
```
*(Add the same `TrophyEyes.Watch(*Round, 0.f, false);` in `MenuResults.cpp:68` before `PayResult()`, and call `FCloudSaves::Get().Post(Raw.ToSharedRef())` in `UProfile::Hear()` when `Done.bGood` and `!bUnsaved`.)*

---

### 9. New save files hardcode `"version": 1` instead of `FSaveSteps::Now(...)`, breaking future schema migrations
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:360`; `Game/Source/WipeoutBuggy/Trophies.cpp:199`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:270`; `Game/Source/WipeoutBuggy/SafeFile.cpp:76-80`
- **How bad:** High (latent trap) — harmless today while every file is at version 1, but the moment `FSaveSteps::List()` adds a v2 step for `Profile`, `Trophies`, or `ThisDevice`, every brand-new player save will be written as `"version": 1` and then falsely migrated (and backed up as `.before-v2-*`) on the very next launch, potentially corrupting v2 data.
- **How to trigger:** Add `{ TEXT("Profile"), 2, ... }` to `FSaveSteps::List()`, start with an empty save folder (`Found == Nothing`, so `SafeFile::Load` returns at line 76 with no `"version"` field), save once (`Profile.cpp:360` writes `Max(0, 1) = 1`), and restart: `SafeFile::Load` (`SafeFile.cpp:80`) sees `Has (1) < Now (2)` and runs the v1->v2 migration on an already-v2 file.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/Profile.cpp
+++ b/Game/Source/WipeoutBuggy/Profile.cpp
@@ -357,7 +357,7 @@ void UProfile::Save(bool bWritesBeside)
 	const double From = FPlatformTime::Seconds();
 	++Changes;
 	const TSharedRef<FJsonObject> Root = Raw.ToSharedRef();
-	Root->SetNumberField(TEXT("version"), FMath::Max(Whole(Raw, TEXT("version")), 1));
+	Root->SetNumberField(TEXT("version"), FMath::Max(Whole(Raw, TEXT("version")), FSaveSteps::Now(TEXT("Profile"))));
```
*(And write `FSaveSteps::Now(TEXT("Trophies"))` at `Trophies.cpp:199` and `FSaveSteps::Now(TEXT("ThisDevice"))` at `CloudSaves.cpp:270`.)*

---

### 10. Steam Auto-Cloud subdirectory in `stores/README.md` does not match where `StoreSteam.cpp` writes files
- **Where:** `stores/README.md:26`; `Game/Source/WipeoutBuggy/SafeFile.cpp:25`; `Game/Source/WipeoutBuggy/StoreSteam.cpp:102-103`; `harness/TrophyTests.cpp:526`
- **How bad:** High — if Steamworks Auto-Cloud is configured using `stores/README.md:26` as written, Steam syncs an empty folder and Steam Cloud saves never work.
- **How to trigger:** `StoreSteam.cpp:103` writes letters to `FSafeFile::Folder() / TEXT("Cloud") / Id`. `FSafeFile::Folder()` (`SafeFile.cpp:25`) returns `<UserSettingsDir>/WipeoutBuggy/Saved` (or `WipeoutBuggyFriends/Saved`). `stores/README.md:26` instructs setting Steam Auto-Cloud to `WipeoutBuggyStore/Saved/Cloud/{64BitSteamID}`. Also, both `StoreSteam.cpp:102` and `harness/TrophyTests.cpp:526` cite a non-existent `stores/steam/cloud.md` (the instructions live in `stores/README.md`).
- **Suggested fix:** Make `stores/README.md:26` match the actual folder name returned by `FSafeFile::Folder()` (or update `SafeFile.cpp:25` for store builds when that folder name is decided), and update the comment in `StoreSteam.cpp:102` / `TrophyTests.cpp:526` to `stores/README.md`.

---

## Medium: Leaks, Steam Deadlock, Leaderboard & Sync Edge Cases, UI/F1 Bugs

### 11. `STrophySign` Slate widget is leaked onto `UGameViewportClient` after every achievement toast
- **Where:** `Game/Source/WipeoutBuggy/TrophyDesk.cpp:73-83, 91`
- **How bad:** Medium — every achievement toast permanently leaks a Slate overlay widget inside the viewport for the lifetime of the world, and a level transition during an active toast drops the toast early.
- **How to trigger:** Earn any achievement; wait 5 seconds (`SignStays`). Line 91 executes `{ Sign = FSign(); Board.Reset(); HungIn.Reset(); }` **without** calling `View->RemoveViewportWidgetContent(Board.ToSharedRef())`. The viewport keeps a strong `TSharedRef<SWidget>` to the old `STrophySign`, and when the next toast arrives, `Board` is null so line 79 never removes the old widget either.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TrophyDesk.cpp
+++ b/Game/Source/WipeoutBuggy/TrophyDesk.cpp
@@ -88,7 +88,12 @@ bool UTrophyDesk::Tick(float Dt)
 	Store.Tick(Dt);
 	FTrophies& All = FTrophies::Get();
 	Dt = FMath::Min(Dt, .1f);
-	if (Sign.Age >= 0.f && (Sign.Age += Dt) > SignStays) { Sign = FSign(); Board.Reset(); HungIn.Reset(); }
+	if (Sign.Age >= 0.f && (Sign.Age += Dt) > SignStays)
+	{
+		if (Board) if (UWorld* W = HungIn.Get()) if (UGameViewportClient* V = W->GetGameViewport()) V->RemoveViewportWidgetContent(Board.ToSharedRef());
+		Sign = FSign(); Board.Reset(); HungIn.Reset();
+	}
+	else if (Sign.Age >= 0.f) Hang();
```

---

### 12. `FSteamStore` can permanently deadlock leaderboards (`bBusy = true`), drops pending stats on shutdown, and misses a `SteamFriends()` null-check
- **Where:** `Game/Source/WipeoutBuggy/StoreSteam.cpp:34, 78, 90, 114, 143` (and `49, 107`)
- **How bad:** Medium — a single failed Steam API call returning `k_uAPICallInvalid` (`0`) permanently wedges `FSteamStore::bBusy` (and `UTrophyDesk::bOnItsWay`) to `true` for the rest of the session, blocking all further leaderboard uploads and downloads. Clean exit drops up to 120 s of stat updates.
- **How to trigger:**
  1. In `Find()` (`:114`), `Post()` (`:78`), or `Ask()` (`:90`), if Steam returns `k_uAPICallInvalid` (`0`), `CCallResult::Set(0, ...)` never fires its callback -> `bBusy` stays `true` forever (`Post` and `Ask` return `false` for the rest of the run, and `UTrophyDesk::bOnItsWay` stays `true` forever).
  2. `~FSteamStore()` (`:34`) calls `SteamAPI_Shutdown()` without checking `if (bUnstored && SteamUserStats()) SteamUserStats()->StoreStats();`, losing up to 120 s of `Progress()` stat updates on exit.
  3. `OnRows()` (`:143`) calls `SteamFriends()->GetFriendPersonaName(...)` without checking `SteamFriends() != nullptr`.
  4. **Guess (verify against real Steamworks SDK):** `IsListed()` (`:107`) uses `SteamUserStats()->GetNumAchievements() > 0` for `IsReady()` without tracking `UserStatsReceived_t`. Depending on the bundled Steamworks SDK version, `GetNumAchievements()` can report `> 0` before stats are loaded or stay `0` until the callback arrives.
- **Suggested fix:** Check `if (!Call)` before `CallResult.Set(Call, ...)` and invoke the failure path (`bBusy = false; Done(false ...)`), flush `bUnstored` in `~FSteamStore()`, and guard `SteamFriends()`:
```diff
--- a/Game/Source/WipeoutBuggy/StoreSteam.cpp
+++ b/Game/Source/WipeoutBuggy/StoreSteam.cpp
@@ -31,7 +31,7 @@ namespace
 class FSteamStore final : public FFolderStore
 {
 public:
-	virtual ~FSteamStore() override { SteamAPI_Shutdown(); }
+	virtual ~FSteamStore() override { if (bUnstored && SteamUserStats()) SteamUserStats()->StoreStats(); SteamAPI_Shutdown(); }
@@ -75,7 +75,9 @@ public:
 		{
 			if (!Handle) { bBusy = false; Done(false); return; }
 			Posted = Done;
-			PostCall.Set(SteamUserStats()->UploadLeaderboardScore(Handle, k_ELeaderboardUploadScoreMethodKeepBest, Score, nullptr, 0), this, &FSteamStore::OnPosted);
+			const SteamAPICall_t Call = SteamUserStats()->UploadLeaderboardScore(Handle, k_ELeaderboardUploadScoreMethodKeepBest, Score, nullptr, 0);
+			if (!Call) { bBusy = false; Posted = nullptr; Done(false); return; }
+			PostCall.Set(Call, this, &FSteamStore::OnPosted);
 		});
 		return true;
 	}
@@ -87,7 +89,9 @@ public:
 		{
 			if (!Handle) { bBusy = false; Done(false, {}); return; }
 			Asked = Done;
-			RowsCall.Set(SteamUserStats()->DownloadLeaderboardEntries(Handle, bFriends ? k_ELeaderboardDataRequestFriends : k_ELeaderboardDataRequestGlobal, 1, 10), this, &FSteamStore::OnRows);
+			const SteamAPICall_t Call = SteamUserStats()->DownloadLeaderboardEntries(Handle, bFriends ? k_ELeaderboardDataRequestFriends : k_ELeaderboardDataRequestGlobal, 1, 10);
+			if (!Call) { bBusy = false; Asked = nullptr; Done(false, {}); return; }
+			RowsCall.Set(Call, this, &FSteamStore::OnRows);
 		});
 		return true;
 	}
@@ -111,8 +115,10 @@ private:
 		if (const SteamLeaderboard_t* Known = Handles.Find(Board)) { Then(*Known); return; }
 		Looking = Board; Found = MoveTemp(Then);
 		// Made on the spot if nobody has made it in Steamworks, so a new race needs no work there. What people see needs a name there, see stores/steam/leaderboards.csv.
-		FindCall.Set(SteamUserStats()->FindOrCreateLeaderboard(TCHAR_TO_UTF8(*Board.ToString()), bLowIsBest ? k_ELeaderboardSortMethodAscending : k_ELeaderboardSortMethodDescending,
-			bLowIsBest ? k_ELeaderboardDisplayTypeTimeMilliSeconds : k_ELeaderboardDisplayTypeNumeric), this, &FSteamStore::OnFound);
+		const SteamAPICall_t Call = SteamUserStats()->FindOrCreateLeaderboard(TCHAR_TO_UTF8(*Board.ToString()), bLowIsBest ? k_ELeaderboardSortMethodAscending : k_ELeaderboardSortMethodDescending,
+			bLowIsBest ? k_ELeaderboardDisplayTypeTimeMilliSeconds : k_ELeaderboardDisplayTypeNumeric);
+		if (!Call) { const auto Cb = MoveTemp(Found); Found = nullptr; if (Cb) Cb(0); return; }
+		FindCall.Set(Call, this, &FSteamStore::OnFound);
 	}
@@ -140,7 +146,7 @@ private:
 				if (!SteamUserStats()->GetDownloadedLeaderboardEntry(R->m_hSteamLeaderboardEntries, i, &E, nullptr, 0)) continue;
 				FStoreRow Row;
 				Row.Rank = E.m_nGlobalRank; Row.Score = E.m_nScore; Row.bMe = E.m_steamIDUser == SteamUser()->GetSteamID();
-				Row.Who = UTF8_TO_TCHAR(SteamFriends()->GetFriendPersonaName(E.m_steamIDUser));
+				Row.Who = SteamFriends() ? UTF8_TO_TCHAR(SteamFriends()->GetFriendPersonaName(E.m_steamIDUser)) : FString();
 				Rows.Add(MoveTemp(Row));
 			}
```

---

### 13. Fresh-install `FTrophies::ProfileSaved` overwrites cloud-synced leaderboard `Scores` and leaks F1-spoiled `Profile` endless records onto leaderboards
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:334-340`; `Game/Source/WipeoutBuggy/Profile.cpp:158-167`
- **How bad:** Medium — an F1-spoiled endless wave (ignored by `FTrophies::Score` on PC A) gets uploaded to public Steam/Game Center leaderboards as soon as the player signs in on a fresh PC B; or a worse value in `Profile` can overwrite a better cloud-synced `Scores` entry.
- **How to trigger:**
  1. On PC A, earn `Endless_Coast = 20` legally, then play Endless with F1 rules changed to wave `500` (`Profile.json` saves `endless.Coast = 500`, while `Trophies.json` keeps `Scores["Endless_Coast"] = 20`).
  2. Install on a fresh PC B (`Trophies.json` does not exist -> `bFirst = true`).
  3. `UProfile::Initialize()` runs `Cloud.Join()` -> `FTrophies::TakeIn()` loads `Scores["Endless_Coast"] = 20` and merges `endless.Coast = 500` into `Profile`.
  4. `Save()` calls `FTrophies::ProfileSaved(*this)`: `!bAsked && bFirst` is still `true`, so line 339 unconditionally runs `Scores.Add("Endless_Coast", 500)`, overwriting `20` with the spoiled `500` and submitting it to the leaderboard.
- **Suggested fix:** Set `bFirst = false` inside `FTrophies::TakeIn()` when a cloud trophy payload has already been received (since a cloud-synced profile is not a pre-achievements upgrade), and use `Score(B.Name, Old)` (which checks `IsBetter`) instead of unconditional `Scores.Add`:
```diff
--- a/Game/Source/WipeoutBuggy/Trophies.cpp
+++ b/Game/Source/WipeoutBuggy/Trophies.cpp
@@ -280,6 +280,7 @@ void FTrophies::TakeIn(const FJsonObject& Theirs)
 		if (!Is || B->IsBetter(int32(V), Is)) { Is = int32(V); bDirty = true; }
 	};
 	Each(Part(Theirs, TEXT("scores")), [&](FName N, double V) { Better(Scores, N, V); });
+	bFirst = false;
 	++Changes;
 }
@@ -336,7 +337,7 @@ void FTrophies::ProfileSaved(const UProfile& Who)
 		{
 			// Records from before there were leaderboards. A race time was never kept with other numbers than the usual ones.
 			const int32 Old = B.bTime ? FMath::RoundToInt32(Who.RaceTime(FRaceFeel::RecordOf(B.Of)) * 1000.f) : Who.BestExtra(B.Of);
-			if (Old > 0) { Scores.Add(B.Name, Old); bDirty = true; }
+			if (Old > 0 && !Scores.Contains(B.Name)) { Scores.Add(B.Name, Old); bDirty = true; }
 		}
```

---

### 14. `FTrophies::TakeIn()` forgets to populate `Given` on `E > Era`, so F1 `ForgetAll()` immediately re-earns profile achievements on other devices
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:254-259, 404-414`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:386`
- **How bad:** Medium — breaks F1's `"Forget all achievements, in the store too"` across devices (comment at `Trophies.h:119` promises `"all of them are gone, on every computer"`).
- **How to trigger:**
  1. Play on PC A and PC B (earning e.g. `WinCoast`, `FirstUpgrade`, `FirstRace`).
  2. On PC A, run F1 `"Forget all achievements"` (`Era` bumps to 1; PC A sets `Given = Numbers.Has` locally, and `CloudSaves::Post` strips `given` at line 386).
  3. Launch PC B. `Cloud.Join()` calls `FTrophies::TakeIn()`, which sees `E > Era`, resets `Earned/Counts/Bests/Scores/Sent` (leaving `Given` empty and `News`/`Found` untouched), and advances `Era = 1`.
  4. Immediately after `Join()`, `ProfileSaved()` -> `Look()` runs on PC B's existing profile, sees `Given` empty, re-earns every profile-based achievement in `Era = 1`, and posts them back to the cloud for PC A.
- **Suggested fix:** When `E > Era` in `TakeIn()`, also reset `News` and `Found`, and flag a `bFreezeGiven = true` so the next `ProfileSaved()` sets `Given = New.Has` before calling `Look()`.

---

### 15. Race achievements and race leaderboard scores miss the cloud upload in `EndRace()`, and `bNewBest` skips leaderboard submission when `Scores` is empty
- **Where:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:851-854`; `Game/Source/WipeoutBuggy/Trophies.cpp:560-571`
- **How bad:** Medium — race-only achievements (`RaceStyle`, `CartRace`, `LastPlace`) and new race leaderboard scores are not included in the cloud letter posted at race end (lost if the app crashes or is killed on iOS before the next `Profile::Save()`). Also, if `Trophies.json` was lost or reset via `ForgetAll()`, a legitimate slower race never posts to the leaderboard.
- **How to trigger:**
  1. `RaceDirector.cpp:852` runs `Mine->FinishRace(...)` (which calls `Save()` -> `Cloud.Post()`) *before* `FTrophyWatch::RaceEnded(...)` at line 854.
  2. In `Trophies.cpp:567`, `All.Score(...)` is gated by `bNewBest` (which checks the local `RaceTimes` file), even though `All.Score()` already compares against `BestScore(Board)` via `IsBetter()`.
- **Suggested fix:** Call `FCloudSaves::Get().Post(Mine->Raw.ToSharedRef())` after `RaceEnded()` (or post only after both `FinishRace` and `RaceEnded`), and in `Trophies.cpp:567` drop the `bNewBest` gate (keeping `!bOtherNumbers` / `FRaceFeel::Counts()` via `Spoil`, plus `FRaceFeel::RecordNow(Track) == FRaceFeel::RecordOf(Track)`):
```diff
--- a/Game/Source/WipeoutBuggy/Trophies.cpp
+++ b/Game/Source/WipeoutBuggy/Trophies.cpp
@@ -564,7 +564,7 @@ void FTrophyWatch::RaceEnded(FName Track, FName Car, bool bWon, bool bLast, int3
 	if (bLast) All.Add("LastPlaces", 1.);
 	if (bWon && Car == "ShoppingCart") All.Add("CartRaces", 1.);
 	// The same rule as for the record on the sign, and only on the road everybody else drives.
-	if (bNewBest && FRaceFeel::RecordNow(Track) == FRaceFeel::RecordOf(Track)) All.Score(FName(*(TEXT("Race_") + Track.ToString())), FMath::RoundToInt32(Seconds * 1000.f));
+	if (FRaceFeel::RecordNow(Track) == FRaceFeel::RecordOf(Track)) All.Score(FName(*(TEXT("Race_") + Track.ToString())), FMath::RoundToInt32(Seconds * 1000.f));
 	All.Look();
 	All.Keep();
 	All.Spoil(false);
```

---

### 16. `FCloudSaves::Merge()` omits `Did(true)` on `firstHour`, `lastChoice`, and `towersByMap` updates, and shallow-copies `towersByMap` JSON values
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:216, 229, 231`
- **How bad:** Medium — if a cloud letter only adds `towersByMap` (e.g., player configured tower lineups for a map on PC A without playing a round), `Merge()` returns `false`, so `TakeInCloud()` / `Initialize()` never calls `ReadAll()` or `Save()`. In addition, line 231 inserts a `TSharedPtr<FJsonValue>` directly from `Theirs` into `Mine` without copying.
- **How to trigger:** On PC A, pick towers for Redwater (`Choose(L, true)` saves `towersByMap.Redwater` and posts to cloud). On PC B (already synced otherwise), call `TakeInCloud()`. `Merge()` inserts `towersByMap.Redwater` at line 231, does not set `bAny = true`, returns `false`, and `TakeInCloud()` returns `false` without saving `Mine`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/CloudSaves.cpp
+++ b/Game/Source/WipeoutBuggy/CloudSaves.cpp
@@ -213,7 +213,7 @@ bool FCloudSaves::Merge(FJsonObject& Mine, const FJsonObject& Theirs, const FStr
 	const FObj Start = At(Mine, TEXT("firstHour")), StartThere = At(Theirs, TEXT("firstHour"));
 	if (!IsEmpty(Theirs))
 	{
-		if (bEmpty) { if (StartThere) Mine.SetObjectField(TEXT("firstHour"), CopyOf(*StartThere)); else Mine.RemoveField(TEXT("firstHour")); }
+		if (bEmpty) { if (StartThere) { Mine.SetObjectField(TEXT("firstHour"), CopyOf(*StartThere)); Did(true); } else if (Start) { Mine.RemoveField(TEXT("firstHour")); Did(true); } }
 		else if (Start && !StartThere) { Mine.RemoveField(TEXT("firstHour")); Did(true); }
 		else if (Start && StartThere)
 		{
@@ -226,9 +226,10 @@ bool FCloudSaves::Merge(FJsonObject& Mine, const FJsonObject& Theirs, const FStr
 	if (All != Lessons) { Mine.SetNumberField(TEXT("buildLessons"), All); Did(true); }
 
 	// The last choice and the towers for each map are habits of this computer. A new one starts with those of the other.
-	if (const FObj Last = At(Theirs, TEXT("lastChoice")); Last && bEmpty) Mine.SetObjectField(TEXT("lastChoice"), CopyOf(*Last));
+	if (const FObj Last = At(Theirs, TEXT("lastChoice")); Last && bEmpty) { Mine.SetObjectField(TEXT("lastChoice"), CopyOf(*Last)); Did(true); }
 	if (const FObj Teams = At(Theirs, TEXT("towersByMap")))
-		for (const FString& Map : Keys(Teams)) if (const TSharedRef<FJsonObject> Mine_ = Open(Mine, TEXT("towersByMap")); !Mine_->HasField(Map)) Mine_->SetField(Map, Teams->TryGetField(Map));
+		if (const FObj Copy = CopyOf(*Teams))
+			for (const FString& Map : Keys(Copy)) if (const TSharedRef<FJsonObject> Mine_ = Open(Mine, TEXT("towersByMap")); !Mine_->HasField(Map)) { Mine_->SetField(Map, Copy->TryGetField(Map)); Did(true); }
```

---

### 17. `SMenuScreens::WatchCloud()` uses a process-wide `static bool bAskedToday`, and `OnYes` does not refresh `Pick` / `ShowMap`
- **Where:** `Game/Source/WipeoutBuggy/MenuTrophies.cpp:341-352`
- **How bad:** Medium — (1) if a player answers an Era-2 prompt and Era 3 arrives later in the same session (e.g. via iCloud), they are never prompted again until restart; (2) accepting `"Start fresh here too?"` leaves the title screen displaying the old car/map preview (`Pick`) from the wiped save.
- **How to trigger:**
  1. Trigger `"Start fresh here too?"` on Device B and click `"Start fresh"`. `Q.OnYes` runs `FCloudSaves::Get().Accept(true); Me().StartFresh(); Me().TakeInCloud(); Open(EMenu::Title);` without updating `Pick` or calling `ShowMap(Pick.Map)` (unlike line 339).
  2. Start fresh a second time on Device A (Era 3) while Device B is still open: `bAskedToday` is already `true`, so Device B never prompts for Era 3.
- **Suggested fix:** Replace `static bool bAskedToday` with a member `int32 AskedEraSeen = 0;` on `SMenuScreens` and refresh `Pick` in `OnYes`:
```diff
--- a/Game/Source/WipeoutBuggy/MenuTrophies.cpp
+++ b/Game/Source/WipeoutBuggy/MenuTrophies.cpp
@@ -338,9 +338,8 @@ void SMenuScreens::WatchCloud()
 	FCloudSaves& Cloud = FCloudSaves::Get();
 	if (Cloud.HasNews() && Me().TakeInCloud()) { Pick = Me().Loadout(); ShowMap(Pick.Map); }
 	// Esc leaves it open until the game starts the next time.
-	static bool bAskedToday = false;
-	if (!Cloud.Asks() || bAskedToday) return;
-	bAskedToday = true;
+	if (!Cloud.Asks() || Cloud.Asks() == AskedEraSeen) return;
+	AskedEraSeen = Cloud.Asks();
 	FAsk Q;
 	Q.Title = TEXT("Start fresh here too?");
@@ -348,7 +347,7 @@ void SMenuScreens::WatchCloud()
 	Q.Keep = TEXT("Your achievements.");
 	Q.Yes = TEXT("Start fresh"); Q.No = TEXT("Keep this one");
 	Q.bEscCloses = true;
-	Q.OnYes = [this] { FCloudSaves::Get().Accept(true); Me().StartFresh(); Me().TakeInCloud(); Open(EMenu::Title); };
+	Q.OnYes = [this] { FCloudSaves::Get().Accept(true); Me().StartFresh(); Me().TakeInCloud(); Pick = Me().Loadout(); ShowMap(Pick.Map); Open(EMenu::Title); };
 	Q.OnNo = [] { FCloudSaves::Get().Accept(false); };
 	Ask(MoveTemp(Q));
```

---

### 18. `UProfile::Initialize()` can run before `UTunePanel::Initialize()`, ignoring the saved F1 `"CloudSaves"` switch on startup
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:149-167`; `Game/Source/WipeoutBuggy/TunePanel.cpp:342`; `Game/Source/WipeoutBuggy/TrophyPage.cpp:69`
- **How bad:** Medium — a player or tester who switches `"Cloud saves"` off in F1 still gets a cloud `Join()` and `Post()` on the next game start whenever Unreal initializes `UProfile` before `UTunePanel`.
- **How to trigger:** Toggle `"Cloud saves"` off in F1 (saved as `CloudSaves = 0` in `Tune.json`), quit, and restart. `UProfile::Initialize()` does not call `Collection.InitializeDependency<UTunePanel>()`, so `FCloudSaves::bWanted` is still its default `true` when `Cloud.Join()` and `Cloud.Post()` run.
- **Suggested fix:** Add `Collection.InitializeDependency<UTunePanel>();` at the top of `UProfile::Initialize()` (right after `Super::Initialize(Collection);`).

---

## Low: UI, Edge Cases, and Minor Hygiene

### 19. Phone Achievements screen does not fit `FCloudSaves::Says()`, overflowing off the right edge
- **Where:** `Game/Source/WipeoutBuggy/MenuTrophies.cpp:166` (compare desktop at `:220`)
- **How bad:** Low — visual clipping on phone screens for longer cloud status messages (e.g. 68–80 characters in `CloudSaves.cpp:420, 422`).
- **How to trigger:** Open Achievements on a phone (or `-faketouches`) with cloud saves active. Line 166 calls unbounded `P.Text(...)` instead of `Fitted(...)`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/MenuTrophies.cpp
+++ b/Game/Source/WipeoutBuggy/MenuTrophies.cpp
@@ -163,7 +163,7 @@ void SMenuScreens::PhoneTrophies(FPainter& P)
 	const float Y0 = Head - RowScroll;
 	Fitted(P, Here.bBoards ? FString(TEXT("How fast you are, and how long you last.")) : Here.Hint, { X0 + 4, Y0 - 90 }, ListWide - 8, EFont::ExtraBold, 29);
 	const float Many = P.Text(FString::Printf(TEXT("%d of %d achievements"), Mine.HowMany(), FTrophies::All().Num()), { X0 + 4, Y0 - 48 }, EFont::ExtraBold, 27, Mustard, EAlign::Left, 4);
-	if (!Here.bBoards) P.Text(FCloudSaves::Get().Says(), { X0 + Many + 40.f, Y0 - 46 }, EFont::Bold, 25, Cream);
+	if (!Here.bBoards) Fitted(P, FCloudSaves::Get().Says(), { X0 + Many + 40.f, Y0 - 46 }, FMath::Max(ListWide - Many - 48.f, 100.f), EFont::Bold, 25, Cream);
```

---

### 20. `FTrophyWatch` resets `Built = Standing` on round resume (allowing `FewTowers` bypass), skips `IdleWaves` on nonstop wave rollover, and `FTrophies::Boards()` uses an incomplete cache check
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:142-145, 467, 486-492`
- **How bad:** Low — minor exploit/edge cases.
- **How to trigger:**
  1. Build 5 towers during a round, sell 3 (leaving 2 standing), quit to menu, and resume from `Round.json`. `Trophies.cpp:467` sets `Built = Standing` (`2`), so winning grants `FewTowers` ("building 3 towers at most").
  2. In Nonstop mode, if wave `N` finishes and wave `N+1` starts before the next `Watch()` tick, line 486 credits `WavesCleared` without checking `if (bIdle)` for `IdleWaves`.
  3. `FTrophies::Boards()` (`:142-145`) only caches `Rows == Table.Rows.Num()`, unlike `FTrophies::All()` (`:119-123`) which also checks `Table.Rows.GetData()`. Reloading `data/boards.csv` with the same row count returns stale board metadata.

---

### 21. F1 `"Pretend another device..."` + `"Look for news now"` permanently mutates the player's real save without `KeepCopy()` or `NextIsF1()`
- **Where:** `Game/Source/WipeoutBuggy/TrophyPage.cpp:73-87`
- **How bad:** Low — F1 testing tool can leak 500 fake points, a fake `SaltRush` win, `FirstRace`, and a fake `pretend` share into the player's real `Profile.json` and real cloud once `"Pretend there's a store"` is turned back off.
- **How to trigger:** Open F1 -> Achievements -> switch on `"Pretend there's a store"` -> Cloud saves -> `"Pretend another device has won a race and 500 points"` -> `"Look for news now"`. Neither action calls `F->KeepCopy()` or `FTrophies::Get().NextIsF1()`.
- **Suggested fix:** Call `F->KeepCopy();` inside `"Look for news now"` when `FStores::IsPretend()` is on (before `F->TakeInCloud()`).

---

### 22. Minor UX / dead code notes
- **Where:** `Game/Source/WipeoutBuggy/MenuTrophies.cpp:303-318`; `Game/Source/WipeoutBuggy/Trophies.cpp:481`
- **Details:**
  - In `BoardSign()` (`MenuTrophies.cpp:303-318`), when a leaderboard download fails (`BoardState == 3`, `"No answer. The internet may be at the beach."`), `BoardAsked` stays equal to `B->Name`, so it never retries automatically and has no Retry button (the player must switch boards or toggle Friends/World).
  - `Trophies.cpp:481` tracks `All.Add("ItemHits", N.ItemHits - Hits);`, which no row in `data/trophies.csv` uses (and writes an unused counter into `Trophies.json` and cloud letters).
