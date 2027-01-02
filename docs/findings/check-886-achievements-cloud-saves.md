# Second-Pair-of-Eyes Check of PR 886 Review (`review-886-achievements-cloud-saves.md`)

**Checked review:** `docs/findings/review-886-achievements-cloud-saves.md` on `origin/vm/review-886-achievements-cloud-saves`.
**Code checked:** `git diff origin/join/ios-into-next...origin/claude/project-thread-nar4m4` plus surrounding callers (`Profile.{h,cpp}`, `CloudSaves.{h,cpp}`, `SaveSteps.{h,cpp}`, `SafeFile.{h,cpp}`, `Stores.{h,cpp}`, `StoreApple.cpp`, `StoreSteam.cpp`, `Trophies.{h,cpp}`, `TrophyDesk.{h,cpp}`, `TrophyPage.cpp`, `MenuTrophies.cpp`, `MenuPhone.cpp`, `MenuResults.cpp`, `MenuScreens.{h,cpp}`, `RaceDirector.cpp`, `RaceController.cpp`, `RoundGame.{h,cpp}`, `RoundSave.cpp`, `Newcomers.cpp`, `SpecialEnemies.cpp`, `TunePanel.{h,cpp}`, `WipeoutBuggy.Build.cs`, `data/*.csv`, `stores/*`, `harness/TrophyTests.cpp`, `harness/engine/steam/steam_api.h`, `docs/store-features.md`).
**Totals across the 22 findings:** **22 CONFIRMED**, **0 WRONG**, **0 CAN'T TELL BY READING** (one sub-item, **#12.4**, is **CAN'T TELL BY READING**, matching the review's own **Guess** label).
**Fix audit summary:** **3 suggested fixes are broken** (#8 and #15 prose access `private` `UProfile::Raw` and will not compile; #17 compares `bool Cloud.Asks()` to `int32 AskedEraSeen` so Era 3 is still skipped; #21's `KeepCopy()` has its `bNextIsF1` flag consumed by `TakeInCloud()`'s first `Save()` before `Join()` runs), and **5 more have gaps or side effects** (#1, #3, #9, #13, #14).
**Missed by the review:** **10 additional findings** (5 High, 4 Medium, 1 Low) listed worst first in the second half of this file.

---

## Summary Table (Findings #1–#22)

| # | Review Find | Verdict | True Severity | Suggested Fix Check |
|---|---|---|---|---|
| 1 | iCloud account switch on iOS mixes two players' saves | **CONFIRMED** | Critical (iOS) | Partial — diff only stops live-session switch; leaves relaunch switch open and makes `Says()` silent |
| 2 | `UProfile::PlayedElsewhere` never assigned | **CONFIRMED** | Critical | Works (minor hardening: clamp `Payouts() >= 0`) |
| 3 | `FCloudSaves::Post()` stamps `cloud.me`/`shares` after `Save()` serializes `Profile.json` | **CONFIRMED** | Critical | Mostly works — `Initialize()` diff misses offline `StartFresh()` (`cloud` exists without `me`) |
| 4 | `modes` ignores `bSameEra` in `FCloudSaves::Join()` | **CONFIRMED** | High | Works (note: `Provide` also lacks a `StartFresh` reset hook) |
| 5 | `StoreApple.cpp:38` calls `presentViewController:` off main thread | **CONFIRMED** | Critical (iOS) | Works |
| 6 | `StoreApple::PutLetter()` allows 200,000 chars > 64 KB UTF-8 limit | **CONFIRMED** | High (iOS) | Partial — byte check works, `QuotaViolation` -> `bFailed` omitted from diff |
| 7 | `GuestList` achievement is impossible (`SmallSurfer` never met) | **CONFIRMED** | High | Works |
| 8 | iOS `PhoneSaves`, async `Save(true)`, `SaveUnfinished` miss Trophies/Cloud/`Watch` | **CONFIRMED** | High (iOS) / Medium (PC) | **BROKEN (won't compile)** — `Me().Raw` is `private:` (`Profile.h:281`); also misses `ARaceController::PhoneSaves()` |
| 9 | Hardcoded `"version": 1` breaks future `FSaveSteps` migrations | **CONFIRMED** | High (latent) | Works for `Profile`; `Trophies`/`ThisDevice` should also preserve loaded version if `> Now` |
| 10 | Steam Auto-Cloud path in `stores/README.md` mismatches `StoreSteam.cpp` | **CONFIRMED** | High | Works (note `stores/README.md:31` already flags the pending rename) |
| 11 | `STrophySign` Slate widget leaked onto `UGameViewportClient` | **CONFIRMED** | Medium | Works (also clean up `Board` in `Deinitialize()`) |
| 12 | `FSteamStore` deadlocks `bBusy`, drops stats in `~FSteamStore`, misses `SteamFriends()` check *(sub-item 4: `IsListed()`)* | **CONFIRMED** *(12.4: CAN'T TELL BY READING)* | Medium | Works cleanly |
| 13 | Fresh-install `ProfileSaved` overwrites cloud `Scores` & leaks F1-spoiled endless records | **CONFIRMED** | Medium | **Side effect** — setting `bFirst = false` in `TakeIn()` breaks the `"You already have N"` summary toast when upgrading an old local save alongside a cloud save |
| 14 | `FTrophies::TakeIn()` omits `Given` on `E > Era`, re-earning achievements after `ForgetAll()` | **CONFIRMED** | Medium | Incomplete without Missed #1 — if only `trophies` changed, `TakeInCloud()` skips `ProfileSaved()` so `bFreezeGiven` stays armed into later gameplay |
| 15 | Race achievements/scores miss cloud post in `EndRace()`; `bNewBest` blocks post after `ForgetAll()` | **CONFIRMED** | Medium | `Trophies.cpp` diff works; prose `Mine->Raw` **won't compile** (`private:`) and interacts with Missed #2 |
| 16 | `FCloudSaves::Merge()` omits `Did(true)` on `firstHour`/`lastChoice`/`towersByMap` & shallow-copies `towersByMap` | **CONFIRMED** | Medium | Works |
| 17 | `WatchCloud()` uses `static bool bAskedToday`; `OnYes` doesn't refresh `Pick`/`ShowMap` | **CONFIRMED** | Medium | **BROKEN logic** — `Cloud.Asks()` returns `bool` (`CloudSaves.h:31`), not `int32`, so Era 3 is still skipped; `OnYes` part works |
| 18 | `UProfile::Initialize()` can run before `UTunePanel::Initialize()`, ignoring F1 `"CloudSaves"` | **CONFIRMED** | Medium | Works (no circular dependency with `UTunePanel`) |
| 19 | Phone Achievements doesn't fit `FCloudSaves::Says()` | **CONFIRMED** | Low | Works |
| 20 | `FTrophyWatch` resets `Built` on resume, skips `IdleWaves` on nonstop rollover, `Boards()` cache check | **CONFIRMED** | Low | No diff provided; all 3 sub-items confirmed |
| 21 | F1 `"Pretend another device..."` + `"Look for news now"` mutates real save without `KeepCopy()`/`NextIsF1()` | **CONFIRMED** | Low | **BROKEN fix** — `TakeInCloud()`'s first `Save()` (`Profile.cpp:176`) consumes `bNextIsF1` before `Join()`, so `FirstRace` is still earned, and fake data stays in live `Profile.json` |
| 22 | Minor UX / dead code (`BoardSign()` no retry; unused `ItemHits` stat) | **CONFIRMED** | Low | No diff provided; both confirmed |

---

## Detailed Verification of Findings #1–#22

### 1. iCloud account switch on iOS mixes two different players' saves
- **Verdict:** **CONFIRMED** (Critical on iOS).
- **Why:** `FAppleStore::IsPlayersCloud()` returns `false` (`StoreApple.cpp:129`), so `FCloudSaves::IsOn()` (`CloudSaves.cpp:286`) short-circuits `(!Store.IsPlayersCloud() || FTrophies::Get().BelongsTo(Store.Player()))` to `true` and never checks ownership. In `StoreApple.cpp:46-51`, the external-change observer only treats `NSUbiquitousKeyValueStoreQuotaViolationChange` specially; `NSUbiquitousKeyValueStoreAccountChange` increments `Came`, triggering `WatchCloud()` -> `TakeInCloud()` -> `Cloud.Join()` + `Cloud.Post()`.
- **Shortest trigger:** Sign into Apple ID A on iOS with iCloud enabled and play; switch iCloud to Apple ID B (live or between launches) and open the game -> B's iCloud letters merge into A's local `Profile.json` and A's save uploads into B's iCloud.
- **Suggested fix check:** The diff stops a live-session switch by setting `bCloud = false`, which works for the live notification, **but**:
  1. It does **not** catch an Apple ID switch that happens while the app is closed unless the `ubiquityIdentityToken` hash (mentioned only in prose) is also persisted and checked at startup.
  2. Setting `bCloud = false` causes `FCloudSaves::Says()` (`CloudSaves.cpp:419`: `if (!Store.HasCloud()) return FString();`) to display nothing instead of explaining that cloud saves paused due to an account mismatch.

### 2. `UProfile::PlayedElsewhere` is never assigned
- **Verdict:** **CONFIRMED** (Critical).
- **Why:** `UProfile::PlayedElsewhere` is declared in `Profile.h:286`, subtracted in `UProfile::Payouts()` (`Profile.h:152`), and `FCloudSaves::PlayedElsewhere(const FJsonObject&)` is implemented in `CloudSaves.cpp:129-135`, but `FCloudSaves::PlayedElsewhere` has **zero call sites** anywhere in the repository. `UProfile::ReadAll()` (`Profile.cpp:276`) reads `Played` and `EndlessPaid` and leaves `PlayedElsewhere = 0`.
- **Shortest trigger:** Save mid-round (`Round.json` stores `Rounds = Me.Payouts()`) on PC B; play 1 round on PC A; relaunch PC B -> `Played` increments by 1, `PlayedElsewhere` stays 0, so `FRoundSave::Has()` (`RoundSave.cpp:290, 292`) sees `Rounds != Me.Payouts()` and silently drops `Round.json` (or Dam's `pendingFinish`).
- **Suggested fix check:** Adding `PlayedElsewhere = FCloudSaves::PlayedElsewhere(*Raw);` in `UProfile::ReadAll()` works cleanly. Minor hardening: clamp `UProfile::Payouts()` (`Profile.h:152`) to `FMath::Max(Played + EndlessPaid - PlayedElsewhere, 0)` in case partial recovery ever yields `Played + EndlessPaid < PlayedElsewhere`.

### 3. `FCloudSaves::Post()` stamps `cloud.me` and `cloud.shares` *after* `UProfile::Save()` serialized `Profile.json`
- **Verdict:** **CONFIRMED** (Critical — with one nuance on when `cloud.me` is missing).
- **Why:** In `UProfile::Save()` (`Profile.cpp:404-414`), `MakeText(Root)` runs at line 404 and writes disk at line 408; `FCloudSaves::Get().Post(Root)` runs at line 413 and mutates `Root` via `Stamp(*Profile, Me)` (`CloudSaves.cpp:364`) *after* serialization. In `UProfile::Initialize()` (`Profile.cpp:166-167`), when `!bCame`, `Cloud.Post(Raw)` stamps `Raw` in memory without writing `Raw` back to disk.
  - *Nuance:* On a brand-new **online** install, `Initialize():167` stamps `cloud.me` in memory *before* the first round, so the first round's `Save()` *does* write `cloud.me` (with stale shares from before round 1) — which is why `TrophyTests::CopiedFolder` passed. However, `Profile.json` on disk is **always one save behind** on `cloud.shares[A]`, so copying the folder after round N doubles round N's delta; and if PC A played offline first (no `cloud` in `Profile.json`), launched online once without saving again (uploading `cloud/<A>.json`), and then clicked `StartFresh()` offline, `StartOver()` (`CloudSaves.cpp:399`) sees `!IsOn() && !At(Old, "cloud")` and skips setting `era = 2`, resurrecting the wiped save on next online launch.
- **Shortest trigger:** Play 1 round on PC A online, copy the save folder to PC B, launch PC B online -> PC A's last round's points/totals/challenges are missing from `Profile.json`'s `shares[A]` and get double-counted. Or: play offline, launch online and close without saving, then `StartFresh()` offline -> next online launch resurrects Era 1.
- **Suggested fix check:** Calling `FCloudSaves::Stamp(*Root, FCloudSaves::Get().Device())` before `MakeText(Root)` in `UProfile::Save()` fixes the stale-shares lag. **Gap in the `Initialize()` diff (`Profile.cpp:167`):** checking `!Raw->HasField(TEXT("cloud"))` misses the case where an offline `StartFresh()` wrote `cloud: { "era": 2 }` *without* `"me"` (or `"shares"`). Check `!CloudObj || !CloudObj->HasField(TEXT("me"))` instead.

### 4. Other modes' cloud saves (`modes`) ignore `bSameEra` in `FCloudSaves::Join()`
- **Verdict:** **CONFIRMED** (High).
- **Why:** In `CloudSaves.cpp:337-353`, `Merge` (`:340`), `hats` (`:342`), and `met` (`:343`) are all guarded by `if (bSameEra)`, but line 351 (`modes`) runs unconditionally outside `if (bSameEra)`.
- **Shortest trigger:** Register a mode via `FCloudSaves::Provide()`, play on Device A and Device B in Era 1, `StartFresh()` on Device A (Era 2), then call `Join()` -> Device B's Era-1 mode payload is passed to `M.Value.Read(*Theirs)` into Device A's Era-2 save.
- **Suggested fix check:** Guarding line 351 with `if (bSameEra)` works cleanly. Note that `FCloudSaves::Provide()` also currently has no `StartFresh` reset callback, so any future mode will also need a hook to wipe its own local file when `StartFresh()` runs.

### 5. `StoreApple.cpp:38` calls UIKit `presentViewController:` off the main thread
- **Verdict:** **CONFIRMED** (Critical on iOS).
- **Why:** `StoreApple.cpp:33-40` invokes `[[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet animated:YES completion:nil]` directly inside `GKLocalPlayer.authenticateHandler`, which GameKit does not guarantee to invoke on the main thread.
- **Shortest trigger:** Launch on iOS while signed out of Game Center so `authenticateHandler` receives a non-nil `Sheet` on a background queue -> UIKit Main Thread Checker abort / crash.
- **Suggested fix check:** Wrapping in `dispatch_async(dispatch_get_main_queue(), ...)` with a `!Root.presentedViewController` guard works cleanly (even without ARC, `_Block_copy` retains captured ObjC object pointers such as `Sheet`).

### 6. `StoreApple::PutLetter()` allows up to 200,000 UTF-16 chars, exceeding Apple's 64 KB UTF-8 per-key limit
- **Verdict:** **CONFIRMED** (High on iOS).
- **Why:** `StoreApple.cpp:145` checks `Text.Len() > 200000`, whereas Apple's `NSUbiquitousKeyValueStore` enforces a 64 KB (65,536-byte) per-key UTF-8 limit (1 MB is total across all keys). Oversized writes silently fail via `NSUbiquitousKeyValueStoreQuotaViolationChange` after `PutLetter()` already returned `true` (`bFailed` stays `false`).
- **Shortest trigger:** Write a letter whose UTF-8 byte length exceeds 65,536 bytes (e.g. once future modes register via `FCloudSaves::Provide()`) on iOS -> `PutLetter()` returns `true` and iCloud rejects it.
- **Suggested fix check:** Checking `FTCHARToUTF8 Bytes(*Text); if (!bCloud || Bytes.Length() > 64000) return false;` works cleanly. Note that the diff does not wire `NSUbiquitousKeyValueStoreQuotaViolationChange` to `FCloudSaves::bFailed` (mentioned only in prose).

### 7. Achievement `GuestList` is impossible to earn
- **Verdict:** **CONFIRMED** (High).
- **Why:** `Trophies.cpp:108` counts every row in `data/enemy_tips.csv` except `"Surfer"` (`20` rows, including `"SmallSurfer"` at `data/enemy_tips.csv:5`). The only gameplay caller of `FNewcomers::Meet()` is `FNewcomers::Now()` (`Newcomers.cpp:136-146`), which only inspects `Round.Crowd()->Special.InWave(Wave.Groups)`. Checking all 21 rows of `data/enemy_tips.csv` against `data/waves.csv`, `data/endless_waves.csv`, and `data/enemy_moves.csv` confirms `"SmallSurfer"` is the **only** non-`Surfer` enemy absent from wave tables (it is only dynamically spawned by `CrowdCarrier` / `Builder` in `FreshFights.cpp:534`).
- **Shortest trigger:** Play every wave and endless wave so all 19 wave-scheduled special enemies appear -> `EnemiesMet` caps at `19 of 20` and `GuestList` never unlocks.
- **Suggested fix check:** Adding `&& E != "SmallSurfer"` in `Trophies.cpp:108` works cleanly (alternatively, calling `FNewcomers::Meet("SmallSurfer")` on spawn if small surfers are meant to be counted).

### 8. iOS `PhoneSaves`, async `Save(true)`, and `SaveUnfinished` miss `Trophies`/`Cloud.Post`/`TrophyEyes.Watch()`
- **Verdict:** **CONFIRMED** (High on iOS, Medium on PC).
- **Why:**
  1. `SMenuScreens::PhoneSaves()` (`MenuPhone.cpp:160-171`) saves `Profile`, `RoundSave`, and `TankHats`, but never calls `FTrophies::Get().Keep(false)` or `FCloudSaves::Post()`.
  2. `UProfile::Save(true)` (`Profile.cpp:410-413`) returns before `Cloud.Post(Root)`, and `UProfile::Hear()` (`Profile.cpp:344-352`) never posts to the cloud on async completion.
  3. Both `SaveUnfinished()` (`MenuResults.cpp:65-70`) and `PhoneSaves()` (`MenuPhone.cpp:163-167`) call `Goals.Watch(...)` before `PayResult()`, omitting `TrophyEyes.Watch(*Round, 0.f, false)`.
- **Shortest trigger:** On iOS, earn `DriftSeconds`/`SeaDives`/`Honks`/chests/stickers, switch apps (`PhoneSaves()`), and let iOS kill the backgrounded process -> unsaved `Trophies.json` and cloud letter are lost.
- **Suggested fix check — BROKEN (WILL NOT COMPILE) AND INCOMPLETE:**
  - Line 219 of the review's diff (`FCloudSaves::Get().Post(Me().Raw.ToSharedRef());` inside `MenuPhone.cpp`) **does not compile** because `UProfile::Raw` is `private:` in `Profile.h:281`. `UProfile` needs a public helper (e.g. `Me().PostCloud()`) or should post inside `UProfile::Keep()`/`Hear()`.
  - The review also missed `ARaceController::PhoneSaves()` (`RaceController.cpp:91-99`), which has the exact same missing `FTrophies::Get().Keep(false)` and cloud post during/after a race (see Missed #5).

### 9. New save files hardcode `"version": 1` instead of `FSaveSteps::Now(...)`
- **Verdict:** **CONFIRMED** (High latent).
- **Why:** `Profile.cpp:360` writes `Max(Whole(Raw, "version"), 1)`, and `Trophies.cpp:199` / `CloudSaves.cpp:270` unconditionally write `"version": 1`. In `SafeFile.cpp:76-80`, a new file returns early with no `"version"` field, so any future v2 step in `FSaveSteps::List()` causes brand-new saves to be written as v1 and falsely migrated on next launch. Worse than noted for `Trophies.cpp:199` and `CloudSaves.cpp:270`: they overwrite `"version"` back to `1` even on already-migrated v2 files (so v2 migrations would re-run on *every single launch*!).
- **Shortest trigger:** Add a v2 step for `Profile`, `Trophies`, or `ThisDevice` to `FSaveSteps::List()`, save once, and restart -> `SafeFile::Load` (`SafeFile.cpp:80`) runs v1->v2 migration again and creates `.before-v2-*` backups.
- **Suggested fix check:** Works for `Profile.cpp:360`. For `Trophies.cpp:199` and `CloudSaves.cpp:270`, write `FMath::Max(LoadedVersion, FSaveSteps::Now(...))` (not just `FSaveSteps::Now(...)`) so downgrading from a newer game version also cannot overwrite the higher version tag.

### 10. Steam Auto-Cloud subdirectory in `stores/README.md` mismatches `StoreSteam.cpp`
- **Verdict:** **CONFIRMED** (High).
- **Why:** `stores/README.md:26` specifies `WipeoutBuggyStore/Saved/Cloud/{64BitSteamID}`, whereas `StoreSteam.cpp:103` uses `FSafeFile::Folder() / TEXT("Cloud") / Id` and `SafeFile.cpp:25` returns `<UserSettingsDir>/WipeoutBuggy/Saved` (or `WipeoutBuggyFriends/Saved`). Also, `StoreSteam.cpp:102` and `harness/TrophyTests.cpp:526` reference a non-existent `stores/steam/cloud.md` (and `StoreApple.cpp:2` similarly cites non-existent `stores/apple/README.md`). Note `stores/README.md:31` already remarks that both places must change together if renamed, so this is a pending-rename trap rather than pure oversight, but following line 26 literally today breaks Steam Cloud.
- **Shortest trigger:** Configure Steamworks Auto-Cloud with the path from `stores/README.md:26` while `SafeFile.cpp:25` writes to `WipeoutBuggy/Saved/Cloud/<SteamID>` -> Steam syncs an empty directory.
- **Suggested fix check:** Works cleanly.

### 11. `STrophySign` Slate widget is leaked onto `UGameViewportClient` after every toast
- **Verdict:** **CONFIRMED** (Medium).
- **Why:** `TrophyDesk.cpp:81` calls `View->AddViewportWidgetContent(Board.ToSharedRef(), 12)`. When the toast expires at `TrophyDesk.cpp:91`, `{ Sign = FSign(); Board.Reset(); HungIn.Reset(); }` resets `Board` **without** calling `RemoveViewportWidgetContent`, leaking a strong `TSharedRef<SWidget>` inside the viewport every time a toast finishes.
- **Shortest trigger:** Earn any achievement and wait 5 seconds (`SignStays`) -> the old `STrophySign` stays permanently attached to the viewport.
- **Suggested fix check:** Works cleanly (both removing `Board` on expiry and re-hanging via `else if (Sign.Age >= 0.f) Hang();` across level transitions). Also remove `Board` in `UTrophyDesk::Deinitialize()` (`TrophyDesk.cpp:61-69`).

### 12. `FSteamStore` deadlocks `bBusy`, drops pending stats on shutdown, and misses `SteamFriends()` null-check *(+ `IsListed()` guess)*
- **Verdict:** **CONFIRMED** (Medium) for items 1–3; **CAN'T TELL BY READING** for sub-item 4 (`IsListed()`).
- **Why:**
  1. `StoreSteam.cpp:78, 90, 114`: passing `k_uAPICallInvalid` (`0`) to `CCallResult::Set()` never fires a callback, permanently wedging `bBusy = true` and `UTrophyDesk::bOnItsWay = true`.
  2. `StoreSteam.cpp:34`: `~FSteamStore()` calls `SteamAPI_Shutdown()` without flushing `if (bUnstored && SteamUserStats()) SteamUserStats()->StoreStats();`.
  3. `StoreSteam.cpp:143`: `SteamFriends()->GetFriendPersonaName(...)` dereferences `SteamFriends()` with no null check.
  4. **Sub-item 4 (`StoreSteam.cpp:107`, `IsListed()`): CAN'T TELL BY READING.** Whether `GetNumAchievements() > 0` is safe without waiting for `UserStatsReceived_t` depends on the exact Steamworks SDK version bundled in the project's UE 5.9 build (Steamworks SDK v1.61+ deprecated `RequestCurrentStats()` and populates stats before launch; older SDKs needed `UserStatsReceived_t`). **Test to settle it:** Build against the project's actual Steamworks SDK with a live Steam AppID and log `GetNumAchievements()` on frame 1 before `SteamAPI_RunCallbacks()` delivers `UserStatsReceived_t`.
- **Shortest trigger:** Any Steam leaderboard call returning `0` (`k_uAPICallInvalid`) -> all subsequent `Post()`/`Ask()` return `false` for the rest of the session.
- **Suggested fix check:** Works cleanly (synchronously calling `Cb(0)` on `!Call` inside `Find()` safely resets `bBusy = false` and invokes `Done(false)`, clearing `bOnItsWay`).

### 13. Fresh-install `FTrophies::ProfileSaved` overwrites cloud-synced `Scores` and leaks F1-spoiled `Profile` endless records
- **Verdict:** **CONFIRMED** (Medium).
- **Why:** On a fresh install (`Trophies.json` missing -> `bFirst = true`), `UProfile::Initialize()` (`Profile.cpp:158-167`) runs `Cloud.Join()` (which calls `FTrophies::TakeIn()` with valid cloud `Scores` and merges `Profile`'s `endless` map, including any F1-spoiled wave) *before* `Save()` -> `FTrophies::ProfileSaved()`. Because `!bAsked && bFirst` is still `true` at `Trophies.cpp:334`, line 339 runs unconditional `Scores.Add(B.Name, Old)`, overwriting clean cloud `Scores` with the spoiled `Profile` endless record.
- **Shortest trigger:** On PC A, get a legitimate `Endless_Coast = 20`, then use F1 rules to reach wave 500 (`Profile.endless.Coast = 500`, `Trophies.Scores.Endless_Coast = 20`); install on fresh PC B -> PC B overwrites `Scores["Endless_Coast"]` with `500` and submits it to the leaderboard.
- **Suggested fix check — SUBTLE SIDE EFFECT:** Setting `bFirst = false;` unconditionally in `FTrophies::TakeIn()` (`Trophies.cpp:283`) breaks the single `"You already have N"` summary toast (`Trophies.cpp:388`: `const bool bMany = bFirst && New.Num() > 1;`) when a player with an existing pre-achievements local save meets a cloud save for the first time (`OldSaveMeetsCloud`): `bFirst` turns `false` before `ProfileSaved()` -> `Look()` runs, causing individual toasts (or `"N new ones at once"`) instead of the upgrade banner. Better fix: use a separate `bool bFromCloud = false;` set in `TakeIn()` to gate line 334's `Scores` seeding (or only seed from `Profile` when `!bFromCloud && !Scores.Contains(B.Name)`), leaving `bFirst` intact for line 388.

### 14. `FTrophies::TakeIn()` forgets to populate `Given` on `E > Era`, so F1 `ForgetAll()` immediately re-earns profile achievements on other devices
- **Verdict:** **CONFIRMED** (Medium).
- **Why:** `CloudSaves.cpp:386` strips `given` from cloud letters. When PC A runs `ForgetAll()`, PC A bumps `Era` and sets `Given = Numbers.Has` locally (`Trophies.cpp:410`). When PC B receives the letter, `FTrophies::TakeIn()` (`Trophies.cpp:254-259`) resets `Earned/Counts/Bests/Scores/Sent` and updates `Era`, leaving `Given` empty and `News`/`Found` untouched. The next `ProfileSaved()` -> `Look()` sees `Given` empty and immediately re-earns all profile achievements in the new `Era`.
- **Shortest trigger:** Earn `WinCoast` on PC A + PC B; run F1 `"Forget all achievements"` on PC A; launch PC B -> PC B re-earns `WinCoast` in `Era = 1` and posts it back to PC A.
- **Suggested fix check — INCOMPLETE WITHOUT MISSED #1:** Adding `bFreezeGiven = true` (plus resetting `News`/`Found`) so the next `ProfileSaved()` sets `Given = New.Has` works on startup (`Initialize()` always calls `ProfileSaved()`), **but fails during live `TakeInCloud()`** because of Missed #1 (`CloudSaves.cpp:352` does not set `bAny = true` when only `trophies` changed!). `TakeInCloud()` returns `false` without calling `Save()`/`ProfileSaved()`, leaving `bFreezeGiven = true` armed until a later legitimate round finishes — at which point it freezes and swallows the player's new progress too. Fix Missed #1 alongside this (or call `ProfileSaved(*this)` whenever `FTrophies::Changes` changed during `Join()`).

### 15. Race achievements and scores miss the cloud upload in `EndRace()`, and `bNewBest` skips leaderboard submission when `Scores` is empty
- **Verdict:** **CONFIRMED** (Medium).
- **Why:** `RaceDirector.cpp:852` calls `Mine->FinishRace(...)` (which runs `Save()` -> `Cloud.Post()`) *before* `FTrophyWatch::RaceEnded(...)` at line 854, so race-only achievements (`RaceStyle`, `CartRace`, `LastPlace`) and `Race_*` leaderboard scores are not in that cloud post. And `Trophies.cpp:567` gates `All.Score(...)` on `bNewBest`, even though `RaceDirector.cpp:839, 841` already exclude DNF/missed checkpoints and `All.Score()` already checks `IsBetter()`.
- **Shortest trigger:** Win a race in `ShoppingCart` (`CartRace`) or set a new time and close/kill the app before the next `Profile::Save()` -> `CartRace` and the leaderboard score miss the cloud letter; or run `ForgetAll()` and finish a slower race -> `bNewBest` is false so the leaderboard stays empty.
- **Suggested fix check:**
  - The `Trophies.cpp:567` diff works cleanly.
  - The prose suggestion to call `FCloudSaves::Get().Post(Mine->Raw.ToSharedRef())` in `RaceDirector.cpp` **will not compile** because `UProfile::Raw` is `private:` (`Profile.h:281`); use a public `UProfile::PostCloud()` helper. Also note Missed #2: `FinishRace()` itself posts to cloud *before* `RetryTimes()` writes the race time to disk.

### 16. `FCloudSaves::Merge()` omits `Did(true)` on `firstHour`, `lastChoice`, and `towersByMap`, and shallow-copies `towersByMap`
- **Verdict:** **CONFIRMED** (Medium).
- **Why:** Verified directly at `CloudSaves.cpp:216` (`firstHour` when `bEmpty`), `229` (`lastChoice` when `bEmpty`), and `231` (`towersByMap` omits `Did(true)` and inserts `Teams->TryGetField(Map)` without cloning).
- **Shortest trigger:** Configure a map's tower lineup on PC A (`Choose(L, true)`), then run `TakeInCloud()` on already-synced PC B -> `Merge()` inserts the new `towersByMap` entry, returns `false`, and `TakeInCloud()` never saves `Profile.json`.
- **Suggested fix check:** Works cleanly.

### 17. `SMenuScreens::WatchCloud()` uses `static bool bAskedToday`, and `OnYes` does not refresh `Pick`/`ShowMap`
- **Verdict:** **CONFIRMED** (Medium).
- **Why:** `MenuTrophies.cpp:341-343` uses a function-local `static bool bAskedToday = false;` (never resets for a higher era in the same session, and persists across menu rebuilds). Line 351 (`Q.OnYes`) calls `StartFresh()`, `TakeInCloud()`, `Open(EMenu::Title)` without updating `Pick = Me().Loadout(); ShowMap(Pick.Map);` (unlike line 339).
- **Shortest trigger:** Accept `"Start fresh here too?"` on Device B -> title preview still displays the old wiped car/map; start fresh a second time on Device A (Era 3) while Device B stays open -> Device B never prompts for Era 3.
- **Suggested fix check — BROKEN LOGIC IN DIFF:**
  - `FCloudSaves::Asks()` (`CloudSaves.h:31`) returns **`bool`** (`bool Asks() const { return AskedEra > 0; }`), **NOT `int32`**!
  - In the review's diff (`if (!Cloud.Asks() || Cloud.Asks() == AskedEraSeen) return; AskedEraSeen = Cloud.Asks();`), `AskedEraSeen` is assigned `1` (`int32(true)`) on Era 2. When Era 3 arrives, `Cloud.Asks()` returns `true` (`1 == 1`), so **Era 3 is still skipped!**
  - To work, `FCloudSaves` must return the era number (e.g. `int32 Asks() const { return AskedEra; }`, which stays truthy in `if (!Cloud.Asks())` while distinguishing Era 2 from Era 3). The `OnYes` refresh (`Pick = Me().Loadout(); ShowMap(Pick.Map);`) works cleanly.

### 18. `UProfile::Initialize()` can run before `UTunePanel::Initialize()`, ignoring saved F1 `"CloudSaves"` switch
- **Verdict:** **CONFIRMED** (Medium).
- **Why:** `UProfile::Initialize()` (`Profile.cpp:149-167`) calls `Cloud.Join()` and `Cloud.Post()` without calling `Collection.InitializeDependency<UTunePanel>()`. `UTunePanel::Initialize()` (`TunePanel.cpp:342-381`) loads `Tune.json` (which sets `FCloudSaves::bWanted`) at line 373. Subsystem init order between unrelated `UGameInstanceSubsystem` subclasses is unspecified in UE.
- **Shortest trigger:** Switch `"Cloud saves"` off in F1, quit, and restart when UE initializes `UProfile` before `UTunePanel` -> `FCloudSaves::bWanted` is still `true` during `UProfile::Initialize()`.
- **Suggested fix check:** Verified `UTunePanel::Initialize()` (`TunePanel.cpp:342-381`) has no dependency on `UProfile`, so `Collection.InitializeDependency<UTunePanel>();` at the top of `UProfile::Initialize()` has no cycle and works cleanly.

### 19. Phone Achievements screen does not fit `FCloudSaves::Says()`
- **Verdict:** **CONFIRMED** (Low).
- **Why:** `MenuTrophies.cpp:166` calls unbounded `P.Text(FCloudSaves::Get().Says(), ...)` on phone, whereas desktop (`MenuTrophies.cpp:220`) uses `Fitted(...)`.
- **Shortest trigger:** Open Achievements on a phone screen with cloud saves active (e.g. 68–80 char strings at `CloudSaves.cpp:420, 422`) -> text overflows off the right edge.
- **Suggested fix check:** Works cleanly.

### 20. `FTrophyWatch` resets `Built = Standing` on resume, skips `IdleWaves` on nonstop rollover, and `Boards()` uses an incomplete cache check
- **Verdict:** **CONFIRMED** (Low).
- **Why:** Verified all three at `Trophies.cpp:467` (`Up = Built = Standing;` on resumed `Round.Serial`), `Trophies.cpp:486` (rollover `if (bFighting) Add("WavesCleared");` skips `IdleWaves`), and `Trophies.cpp:142-145` (`Boards()` checks only `Rows == Table.Rows.Num()`, unlike `All()` at `:122` which also checks `Table.Rows.GetData()`).
- **Shortest trigger:** (1) Build 5 towers, sell 3, quit and resume, win -> earns `FewTowers`; (2) complete an idle wave in Nonstop whose next wave begins before the next `Watch()` tick -> misses `IdleWaves`; (3) reload `data/boards.csv` with the same row count -> stale metadata.
- **Suggested fix check:** No diff provided (prose description only).

### 21. F1 `"Pretend another device..."` + `"Look for news now"` mutates the real save without `KeepCopy()` or `NextIsF1()`
- **Verdict:** **CONFIRMED** (Low).
- **Why:** `TrophyPage.cpp:73-87` calls `FStores::PretendOther()` and `F->TakeInCloud()` with neither `F->KeepCopy()` nor `FTrophies::Get().NextIsF1()`, mutating the live `Profile.json` with 500 fake points, a `SaltRush` win, and a `pretend` share, and unlocking `FirstRace`.
- **Shortest trigger:** F1 -> Achievements -> `"Pretend there's a store"` -> Cloud saves -> `"Pretend another device..."` -> `"Look for news now"` -> earns `FirstRace` and pollutes `Profile.json`.
- **Suggested fix check — BROKEN FIX:** Calling `F->KeepCopy()` right before `F->TakeInCloud()` does **not** prevent `FirstRace` from being earned:
  - `KeepCopy()` (`Profile.cpp:906`) sets `bNextIsF1 = true`.
  - `TakeInCloud()` (`Profile.cpp:176`) calls **`Save()` *before* `Cloud.Join()` (`:177`)**! That first `Save()` invokes `FTrophies::ProfileSaved()`, which resets `bNextIsF1 = false` (`Trophies.cpp:331`) *before* the fake letter is merged.
  - Then the second `Save()` (`Profile.cpp:183`) runs after `Cloud.Join()` with `bNextIsF1 == false`, so `FirstRace` is **still earned**.
  - Furthermore, `KeepCopy()` only writes a one-time backup; the fake 500 points / `SaltRush` win still remain in live `Profile.json` and upload to the real cloud once Pretend is turned off. To avoid polluting achievements, `NextIsF1()` must be called *after* the pre-join `Save()` (or `TakeInCloud()` itself must preserve/re-apply F1 tagging when `FStores::IsPretend()` is on).

### 22. Minor UX / dead code notes (`BoardSign()` no retry; unused `ItemHits` stat)
- **Verdict:** **CONFIRMED** (Low).
- **Why:** Verified `MenuTrophies.cpp:303-318` (on `BoardState == 3`, `BoardAsked == B->Name` stays true with no Retry button and no automatic retry) and `Trophies.cpp:481` (`All.Add("ItemHits", ...)` has no matching row in `data/trophies.csv`).
- **Shortest trigger:** Disconnect network, open a leaderboard (`BoardState == 3`), reconnect -> stays stuck on `"No answer"` until switching boards or toggling Friends/World.
- **Suggested fix check:** No diff provided.

---

## What the Review Missed (Worst First)

### M1. `FCloudSaves::Join()` returns `false` when only `trophies`, `hats`, `met`, `times`, or `modes` changed — skipping `FTrophies::Look()`, `Keep()`, and UI refresh
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:342-355`; `Game/Source/WipeoutBuggy/Profile.cpp:177-184`
- **How bad:** High — combined-device achievements (`DriftHour`, `FarDrive`, `Honks`, `SeaDives`, `HatsThree`, `HatsAll`, `GuestList`, `BuildMany`, etc.) fail to unlock when synced via `TakeInCloud()`, `Trophies.json` isn't saved immediately, and a cloud `ForgetAll()` (`E > Era`) doesn't trigger `ProfileSaved()` (also breaking the fix for Finding #14).
- **How to trigger:**
  1. Play on Device A and Device B so `Profile` is already synced.
  2. On Device A, honk/drift/dive to cross a combined threshold (or earn a hat, meet a new enemy, beat a race time, or run `ForgetAll()`), without changing `Profile` fields.
  3. On Device B on the title screen, `WatchCloud()` -> `Me().TakeInCloud()` -> `Cloud.Join(Raw)`.
  4. In `CloudSaves.cpp:340-355`, `bAny` is ONLY updated by `Merge(*Profile, ...)` (`:340`) and empty-era adoption (`:333`). Lines 342 (`hats`), 343 (`met`), 349 (`times`), 351 (`modes`), and 352 (`trophies`) **never set `bAny = true`**, and `FTrophies::TakeIn()` does not call `Look()` or `Keep()`.
  5. `Join()` returns `false`, so `TakeInCloud()` (`Profile.cpp:179`) returns early without calling `Save()` -> `ProfileSaved()` -> `FTrophies::Look()`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/CloudSaves.cpp
+++ b/Game/Source/WipeoutBuggy/CloudSaves.cpp
@@ -337,19 +337,22 @@ bool FCloudSaves::Join(const TSharedRef<FJsonObject>& Profile)
 	for (const FLetter& L : Good)
 	{
 		const bool bSameEra = L.Era == Era;
 		if (bSameEra) bAny |= Merge(*Profile, *L.Profile, Me);
 		// The smaller files have no eras of their own. Achievements and race times stay after a fresh start, hats and who was met don't.
-		if (bSameEra) for (const FString& H : Words(L.Root, TEXT("hats"))) if (FTankHats::Find(FName(*H))) FTankHats::SetOwned(FName(*H), true);
-		if (bSameEra) for (const FString& E : Words(L.Root, TEXT("met"))) FNewcomers::Meet(FName(*E));
+		if (bSameEra) for (const FString& H : Words(L.Root, TEXT("hats"))) if (const FName N(*H); FTankHats::Find(N) && !FTankHats::Owns(N)) { FTankHats::SetOwned(N, true); bAny = true; }
+		if (bSameEra) for (const FString& E : Words(L.Root, TEXT("met"))) if (const FName N(*E); !FNewcomers::Met(N) && FGameData::Get().Table("enemy_tips").Find(N)) { FNewcomers::Meet(N); bAny = true; }
 		if (const FObj Times = At(*L.Root, TEXT("times")))
 			for (const auto& Track : FRaceData::Get().Tracks) for (const TCHAR* Suffix : { TEXT(""), TEXT("Long"), TEXT("Fast") })
 			{
 				const FString Key = Track.Name.ToString() + Suffix;
 				const float Theirs = float(Num(Times, Key)), Best = ARaceDirector::BestOn(FName(*Key));
-				if (Theirs > 0.f && Theirs <= 86400.f && (Best <= 0.f || Theirs < Best)) ARaceDirector::WriteBest(FName(*Key), Theirs);
+				if (Theirs > 0.f && Theirs <= 86400.f && (Best <= 0.f || Theirs < Best)) { ARaceDirector::WriteBest(FName(*Key), Theirs); bAny = true; }
 			}
 		if (bSameEra) if (const FObj All_ = At(*L.Root, TEXT("modes"))) for (const auto& M : Modes()) if (const FObj Theirs = At(*All_, M.Key.ToString())) M.Value.Read(*Theirs);
-		if (const FObj T = At(*L.Root, TEXT("trophies"))) FTrophies::Get().TakeIn(*T);
+		if (const FObj T = At(*L.Root, TEXT("trophies")))
+		{
+			const int32 Was = FTrophies::Get().Changes;
+			FTrophies::Get().TakeIn(*T);
+			if (FTrophies::Get().Changes != Was) bAny = true;
+		}
 	}
```
*(Note: `FTrophies::TakeIn()` currently always increments `Changes` at line 283 even when nothing changed; only increment `Changes` when `bDirty` actually flipped so `TakeInCloud()` does not rewrite `Profile.json` on no-op letters.)*

---

### M2. `UProfile::FinishRace()` posts the cloud letter *before* `RetryTimes()` writes the new race best time to disk
- **Where:** `Game/Source/WipeoutBuggy/Profile.cpp:861-863`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:380-383`
- **How bad:** High — every new personal-best race time is omitted from the cloud letter posted at race end (if the player quits after the race, their new record never syncs to other devices until a later `Save()`).
- **How to trigger:**
  1. Finish a race with a new best time.
  2. `UProfile::FinishRace()` (`Profile.cpp:861-863`) adds the new time to `PendingTimes` (`:861`), calls `Save()` (`:862`), and only calls `RetryTimes()` (`:863`, which calls `ARaceDirector::WriteBest(...)`) **after** `Save()` returns.
  3. Inside `Save()`, `FCloudSaves::Get().Post(Root)` (`Profile.cpp:413`) builds `"times"` by calling `ARaceDirector::BestOn(...)` (`CloudSaves.cpp:382`), which reads the **old** best time from disk (before `RetryTimes()` ran).
- **Suggested fix:** Flush `RetryTimes()` before posting to cloud (or call `FCloudSaves::Get().Post(Raw.ToSharedRef())` again once `RetryTimes()` writes the new time, which also pairs cleanly with Finding #15's post-`RaceEnded()` cloud upload):
```diff
--- a/Game/Source/WipeoutBuggy/Profile.cpp
+++ b/Game/Source/WipeoutBuggy/Profile.cpp
@@ -859,8 +859,9 @@ FPay UProfile::FinishRace(FName Race, FName OpensMap, bool bWon, int32 StyleHits
 	Bank += Pay.Points; Earned += Pay.Points;
 	if (bWon) { RacesWon.Add(Race); if (!OpensMap.IsNone()) Open.FindOrAdd(KMap).Add(OpensMap); }
 	if (!Record.IsNone() && SecondsTaken > 0.f && SecondsTaken <= 86400.f) PendingTimes.Add(Record, SecondsTaken);
 	Save();
-	if (!bUnsaved) RetryTimes();
+	if (!bUnsaved && !PendingTimes.IsEmpty()) { RetryTimes(); FCloudSaves::Get().Post(Raw.ToSharedRef()); }
 	return Pay;
 }
```

---

### M3. `FTrophyWatch::Watch()` counts losing in Endless mode as `RoundsLost`, awarding `FirstLoss` ("Lose a round") after a win
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:514-535`; `Game/Source/WipeoutBuggy/RoundGame.cpp:1000-1003, 1025-1036`
- **How bad:** High — every player who wins a round and continues into Endless mode automatically earns `FirstLoss` ("Lose a round") and increments `RoundsLost` when Endless ends, even though they won the round.
- **How to trigger:**
  1. Win a normal round (`Phase == ERoundPhase::Won`) -> `Trophies.cpp:518` sets `bOver = true` and credits `CleanWins`/`SmallWins`.
  2. Click `"Keep going"` -> `ARoundGame::KeepGoing()` (`RoundGame.cpp:1025-1036`) sets `bEndless = true` and `Phase = ERoundPhase::Ready`. `Round.IsOver()` becomes `false`, so `Trophies.cpp:535` resets `bOver = false`.
  3. Eventually lose in Endless (`ARoundGame::Lose()`, `RoundGame.cpp:1003`) -> `Phase = ERoundPhase::Lost`, `Round.IsOver()` becomes `true` again, `bReal` is still `true`, and `Trophies.cpp:525` (`else if (bReal)`) executes `Add("RoundsLost")` without checking `!Round.IsEndless()`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/Trophies.cpp
+++ b/Game/Source/WipeoutBuggy/Trophies.cpp
@@ -522,7 +522,7 @@ void FTrophyWatch::Watch(ARoundGame& Round, float Dt, bool bCovered)
 				if (N.TankLost <= 0.f) Add("CleanWins");
 				if (Built <= 3) Add("SmallWins");
 			}
-			else if (bReal)
+			else if (bReal && !Round.IsEndless())
 			{
 				Add("RoundsLost");
 				if (Round.Wave() <= 1) Add("FirstWaveLosses");
```

---

### M4. `FAppleStore::SignedIn()` stays permanently unready (`IsReady() == false`) for the whole session if `loadAchievements` fails once offline
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:63, 152-164`
- **How bad:** High on iOS — launching offline (or on a brief network drop) permanently disables Game Center achievement handover, score uploads, and leaderboard viewing for the entire app session even after connectivity returns.
- **How to trigger:** Start the game on iOS while offline (with cached Game Center auth). `authenticateHandler` calls `SignedIn(Who)` -> `bKnown = false` -> `[GKAchievement loadAchievementsWithCompletionHandler:]` fails with an `NSError` -> line 159 returns early (`if (Error) return;`). Reconnect to the internet: `authenticateHandler` does not fire again and `FAppleStore::Tick()` never retries `loadAchievements`, so `bKnown` stays `false` and `IsReady()` (`:63`) stays `false` until app restart.
- **Suggested fix:** Track a retry timer (`RetryLoad`) in `FAppleStore`: set `bNeedLoad = true` in the error branch of `loadAchievementsWithCompletionHandler` (via `AsyncTask` to game thread) and retry loading in `Tick(float Dt)` every ~30 seconds while `!Id.IsEmpty() && !bKnown && bNeedLoad`.

---

### M5. `ARaceController::PhoneSaves()` skips `FTrophies::Get().Keep(false)` and cloud upload on iOS backgrounding
- **Where:** `Game/Source/WipeoutBuggy/RaceController.cpp:91-99`
- **How bad:** High on iOS — the exact same bug Review #8 found in `SMenuScreens::PhoneSaves()` (`MenuPhone.cpp`) also exists in `ARaceController::PhoneSaves()`. If a player finishes a race and backgrounds the app before the next 30 s `UTrophyDesk` flush (or while async `SaveWriter` is still writing `Trophies.json`), Jetsam termination loses race achievements/scores and the cloud letter.
- **How to trigger:** On iOS, finish a race, switch apps (`ARaceController::PhoneLeaves` -> `PhoneSaves()`), and let iOS terminate the backgrounded process.
- **Suggested fix:** Call `FTrophies::Get().Keep(false);` and `Mine->PostCloud();` (via a public `UProfile` helper) in `ARaceController::PhoneSaves()` after `Mine->Keep()`.

---

### M6. `FAppleStore::Ask()` drops the player's own leaderboard row (`Own`) when ranked outside the top 10
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:110-121`; `Game/Source/WipeoutBuggy/MenuTrophies.cpp:321-325`
- **How bad:** Medium on iOS — `MenuTrophies.cpp:321-325` explicitly puts the player's own entry (`R.bMe`) on the last line when they are further down the board, and GameKit hands `Own` (`localPlayerEntry`) directly in the `loadEntriesForPlayerScope` callback, but `StoreApple.cpp:114-120` only iterates `Entries` (ranks 1..10) and discards `Own` whenever the player is #11 or lower. *(Note: `FSteamStore::Ask()` at `StoreSteam.cpp:90` also only downloads ranks `1..10`, so Steam players ranked #11+ are similarly never shown on the last line unless a second `DownloadLeaderboardEntriesForUsers` call is made.)*
- **How to trigger:** On iOS, open a Global leaderboard where the local player has a score ranked #11 or lower -> only ranks 1..10 are returned; the player's own rank/score never appears on the bottom row.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/StoreApple.cpp
+++ b/Game/Source/WipeoutBuggy/StoreApple.cpp
@@ -111,13 +111,22 @@ public:
 				completionHandler:^(GKLeaderboardEntry* Own, NSArray<GKLeaderboardEntry*>* Entries, NSInteger, NSError* Error2)
 			{
 				TArray<FStoreRow> Rows;
+				bool bHasMe = false;
+				const auto Add = [&](GKLeaderboardEntry* E, bool bMe)
+				{
+					FStoreRow R;
+					R.Rank = int32(E.rank); R.Score = int32(FMath::Min<int64>(int64(E.score) * Times, MAX_int32)); R.Who = Said(E.player.displayName);
+					R.bMe = bMe;
+					Rows.Add(MoveTemp(R));
+				};
 				for (GKLeaderboardEntry* E in Entries)
 				{
-					FStoreRow R;
-					R.Rank = int32(E.rank); R.Score = int32(FMath::Min<int64>(int64(E.score) * Times, MAX_int32)); R.Who = Said(E.player.displayName);
-					R.bMe = Own && [E.player.gamePlayerID isEqualToString:Own.player.gamePlayerID];
-					Rows.Add(MoveTemp(R));
+					const bool bMe = Own && [E.player.gamePlayerID isEqualToString:Own.player.gamePlayerID];
+					bHasMe |= bMe;
+					Add(E, bMe);
 				}
+				if (Own && !bHasMe && Own.rank > 0) Add(Own, true);
 				Tell(Say, Error2 == nil, MoveTemp(Rows));
 			}];
```

---

### M7. `FCloudSaves::Join()` skips version-checking/lifting incoming cloud `trophies` and does not validate `met` enemy names
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:313-318, 342-343, 352`
- **How bad:** Medium — if a future update bumps `Trophies` schema version without bumping `LetterVersion` or `Profile`, an older client will ingest the newer `trophies` payload raw with no warning, and a newer client will not run `FSaveSteps::Lift("Trophies", *T)` on an older cloud letter's `trophies` block. Separately, line 343 calls `FNewcomers::Meet(FName(*E))` on any string in `met` (no length or `enemy_tips` table check, unlike `hats` on line 342).
- **How to trigger:** (1) Put a `"version": 2` `trophies` object inside a v1 cloud letter -> `CloudSaves.cpp:313` accepts it without setting `Notice`. (2) Put an unknown or `>= NAME_SIZE` string in `"met"` -> `FNewcomers::Meet()` stores junk/truncated `FName`s.
- **Suggested fix:** Check `if (const FObj T = At(*L.Root, TEXT("trophies")); T && FSaveSteps::Of(*T) > FSaveSteps::Now(TEXT("Trophies")))` at line 313 alongside `Profile`, call `FSaveSteps::Lift(TEXT("Trophies"), *T)` before `TakeIn(*T)`, and guard line 343 with `if (E.Len() < NAME_SIZE && FGameData::Get().Table("enemy_tips").Find(FName(*E)))`.

---

### M8. `UTrophyDesk::Told` static cache is never cleared on `ForgetAll()`, store Pretend toggle, or account change
- **Where:** `Game/Source/WipeoutBuggy/TrophyDesk.cpp:142-145`; `Game/Source/WipeoutBuggy/TrophyDesk.h:47`; `Game/Source/WipeoutBuggy/TrophyPage.cpp:58-61`
- **How bad:** Medium — after F1 `"Forget all achievements"` (which resets the store via `Store.Forget()`) or switching between real and pretend stores, `UTrophyDesk::Told` still holds the previous 5% progress step for every achievement, suppressing `Store.Progress()` whenever the new bucket happens to match the stale cached step (or on first sync after switching stores).
- **How to trigger:** Earn 25% of `KillMany` (`Told["KillMany"] = 5`), toggle `"Pretend there's a store"` on -> `HandOver()` sees `Step == Was (5)` and never sends `Progress()` to the pretend store until progress reaches 30%.
- **Suggested fix:** Clear `UTrophyDesk::Told.Reset()` in `TrophyPage.cpp` when `"Forget all achievements"` or `"Pretend there's a store"` runs, and inside `UTrophyDesk::HandOver()` whenever `Store.Name()` or `Store.Player()` changes from the last call.

---

### M9. `~FAppleStore()` never flushes pending `Waiting` achievements and never clears `GKLocalPlayer.authenticateHandler`
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:33, 54-60`
- **How bad:** Medium on iOS — any achievements queued in `Waiting` since the last `Flush()` are dropped on teardown, and `GKLocalPlayer.authenticateHandler` remains set with a retained block referencing `Life` (which could still call `presentViewController:` on line 38 if triggered during shutdown).
- **How to trigger:** Destroy `FAppleStore` (e.g. toggling Pretend or app exit) while `Waiting` has entries or while Game Center triggers `authenticateHandler`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/StoreApple.cpp
+++ b/Game/Source/WipeoutBuggy/StoreApple.cpp
@@ -53,8 +53,10 @@ public:
 	}
 	virtual ~FAppleStore() override
 	{
+		Flush();
 		Life->Store = nullptr;
+		[GKLocalPlayer localPlayer].authenticateHandler = nil;
 		[[NSNotificationCenter defaultCenter] removeObserver:Watcher];
 		[Watcher release];
 		[Waiting release];
 	}
```

---

### M10. Minor iOS doc/rounding notes (`StoreApple.cpp:2, 88`)
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:2, 88`
- **How bad:** Low.
- **Details:**
  - `StoreApple.cpp:2` references `stores/apple/README.md`, which does not exist (same stale doc link pattern as Finding #10; the Apple setup instructions live in `stores/README.md`).
  - `StoreApple.cpp:88` converts millisecond race times to Game Center hundredths via `FMath::DivideAndRoundUp(Score, 10)`, so `93.411 s` (`93411 ms`) is submitted as `9342` (`93.420 s`) — always rounding up by up to 9 ms instead of rounding to nearest (`(Score + 5) / 10`). Note: rounding up may be intentional so Game Center never displays a slightly *faster* time than earned, so only change if nearest-hundredth is preferred.
