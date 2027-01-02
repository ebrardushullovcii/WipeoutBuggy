# Verification of `docs/findings/review-890-passport.md` (PR 890)

**Checked against:** `origin/vm/review-890-passport` (`79712729e`), comparing PR 890 diff `origin/claude/project-thread-t1dmgl...origin/claude/project-thread-lvbk1u` (`ab8788092...49e10a8a8`).  
**Method:** Read-only code inspection of every cited file, its callers, and surrounding files. No build or runtime test was executed.

## Summary Table

| # | Find (from `review-890-passport.md`) | Verdict | Real Severity |
|---|---|---|---|
| 1 | Road Trip cloud sync drops `Done` and `Tricks` (wrong JSON type) | **CONFIRMED** | Critical |
| 2 | Missing/reset mode save permanently locks `bAll` achievements via unclamped `Given` | **CONFIRMED** | Medium (F1-only path) |
| 3 | `StoreApple.cpp` Game Center UI off main thread & 64 KB iCloud KVS per-key limit | **CONFIRMED** (Part 1) / **WRONG** (Part 2) | High (iOS UIKit thread) |
| 4 | Cross-mode Survival car unlocks create phantom free Wipeout garage points on cloud sync | **CONFIRMED** | High |
| 5 | Cloud sync leaks old-era `RoadTrip` and `TowerDefense` saves across Start Fresh | **CONFIRMED** | High |
| 6 | Cloud sync ignores mode/trophy updates for `bAny` and drops TD sync when `FTideBoard::Live` is open | **CONFIRMED** (Parts 1–2) / **WRONG** (Part 3) | Medium |
| 7 | `FTrophyWatch::Watch` runs during Road Trip, cross-contaminating Wipeout achievements | **WRONG** | None |
| 8 | Passport Victory Shows (`AGiftShow`) never play when winning Survival (`ARoadTrip`) | **CONFIRMED** | High |
| 9 | Survival Barefoot switch, Ladder double-counting, Daily medals, F1 price multiplier | *Pending* | — |
| 10 | `Footprints` total under-counted after cloud sync across devices | *Pending* | — |
| 11 | Selecting an owned horn plays both old and new horn at once | *Pending* | — |
| 12 | `HornBoo` uses `Ghost_Boo` (wrong case) and `FName` case-aliasing | *Pending* | — |
| 13 | `UTrophyDesk` leaks `STrophySign` viewport widget on every toast | *Pending* | — |
| 14 | Cloud sync overwrites in-progress Barefoot Race Cup `shoes` flag and lowers `count.trophies` | *Pending* | — |
| 15 | Victory Show particles freeze mid-air when show ends without worn Roof gift | *Pending* | — |
| 16 | `RoundOfWeek::Ended` records `WeekWave` when spoiled & loses credit across midnight | *Pending* | — |
| 17 | `Passport::Watch` banks previous idle `Waiting` time & `ModesPlayed` backfill | *Pending* | — |
| 18 | `FTrophies::ProfileSaved` can overwrite better cloud leaderboard score when `bFirst` | *Pending* | — |
| 19 | Apple Game Center `Ask()` omits own rank > 10 & never refreshes `bCloud` on account change | *Pending* | — |
| 20 | `FTrophies::TakeIn` on higher `Era` leaves `Given` unset | *Pending* | — |
| 21 | `ARaceDirector::DressPlayer` leaves `FRaceClub::bShoes = false` on F1 full-car stage | *Pending* | — |
| 22 | Tower Defense horn hardcoded to `EKeys::N` instead of `EAct::Horn` | *Pending* | — |
| 23 | Phone Achievements page does not fit cloud status text | *Pending* | — |
| 24 | Cosmetic Passport VFX and horns use global `FMath::RandRange` / `FRandRange` | *Pending* | — |

---

## Detailed Verdicts (Finds 1–8)

### 1. Road Trip cloud sync silently drops all `Done` unlocks/dares/challenges and `Tricks`
- **Verdict:** **CONFIRMED** — **Real severity: Critical.**
- **Why:** `FTripBook::Write()` (`Game/Source/WipeoutBuggy/TripBook.cpp:154-158, 197`) serializes `Done` and `Tricks` (`TSet<FName>`) via `Put()` into JSON objects (`{"Name": 1}` via `SetObjectField`), and `FTripBook::Read()` (`TripBook.cpp:159-163, 212`) reads them back with `TryGetObjectField`. In `FModeTrophies::MergeBook()` (`Game/Source/WipeoutBuggy/ModeTrophies.cpp:314-327`), both fields are read via `Theirs.TryGetArrayField(Part, List)`, which always returns `false` on real `RoadTripBook.json`. `BookOfTwo()` (`harness/TrophyTests.cpp:643-644`) masked this by hand-writing `"Done":["First","Mine"]` as a JSON array instead of using `FTripBook::Write()`.
- **Shortest trigger:** Complete any Road Trip unlock/challenge/dare/trick on Device A, let `FTripBook::Save()` write `RoadTripBook.json`, and run `FCloudSaves::Join()` on Device B. `Done` and `Tricks` are completely ignored.
- **Suggested fix audit:** **Will NOT compile.** The review's diff fabricates identifiers that do not exist in `ModeTrophies.cpp`:
  1. Uses `Theirs_` (real parameter is `const FJsonObject& Theirs`, line 279) and `bChanged` (real local is `Did(...)` / `bAny`, lines 281–282).
  2. Passes `const FObj Src` (`TSharedPtr<FJsonObject>`) into `Most(*Dst, Src, One.Key)`, whereas `ModeTrophiesLocal::Most` (`ModeTrophies.cpp:34`) takes `(FJsonObject&, const FJsonObject&, const FString&)`, so it requires `*Src`.
  3. The underlying idea (merge `Done` and `Tricks` as JSON objects with `Most(*Dst, *Src, Key)` and update `BookOfTwo()` to use object format) is right once written against the real names and types.

### 2. Missing, reset, or rolled-back mode save permanently locks `bAll` achievements via unclamped `Given`
- **Verdict:** **CONFIRMED** — **Real severity: Medium** (overstated as Critical: `Given` is only ever populated via F1 `Forget all achievements` at `Trophies.cpp:435` or F1-spoiled unlocks at `Trophies.cpp:353`, never during normal non-F1 play).
- **Why:** `FTrophies::Now()` (`Game/Source/WipeoutBuggy/Trophies.cpp:376`) computes `Numbers.Has.FindRef(T.Stat) - Given.FindRef(T.Stat)`.
  1. `FTrophies::ProfileSaved()` (`Trophies.cpp:348-356`) only shrinks `Given` when `bAsked == true` (never on startup if `Profile.json` was deleted or reset before launch).
  2. `ProfileSaved()` only inspects Wipeout `UProfile` stats (`Put`), never `TowerDefense` (`Tide.json`) or `RoadTrip` (`RoadTripBook.json`) stats. If `Given` has a non-zero offset for a Survival or Tower Defense stat (e.g., after F1 `ForgetAll()`), deleting or resetting `RoadTripBook.json` (`FTripBook::Forget()`) or `Tide.json` leaves `Given[Stat]` intact, permanently capping `Now(T)` below `Need(T)` for `bAll` achievements.
- **Shortest trigger:** Unlock any Road Trip route/dare, run F1 `Forget all achievements` (populates `Given`), then delete or reset `RoadTripBook.json` and re-earn all routes/dares. `Now(T)` stops short of `Totals` by `Given[Stat]`.
- **Suggested fix audit:** **Broken — would corrupt Wipeout profile stats and break F1 anti-cheat.**
  1. The review's diff fabricates context line `Numbers = FTrophyNumbers();` at `Trophies.cpp:338`. The actual `FTrophies::Ask()` (`Trophies.cpp:337`) starts with `FTrophyNumbers New = Numbers;` specifically because Wipeout `UProfile` stats are **not** registered in `Providers()` — they are populated by `ProfileSaved()`. Resetting `Numbers` in `Ask()` would wipe all Wipeout profile stats on every `Look()`.
  2. Even against the real `Ask()`, clamping `Given` inside `Ask()` would erase all Wipeout `Given` entries whenever `Ask()` runs before `UProfile::Initialize()` calls `ProfileSaved()` (when Wipeout `Numbers.Has` keys are still 0). A safe fix must only clamp each stat against the provider that owns it (clamping `TowerDefense` / `RoadTrip` stats inside `Ask()` after their providers run, and clamping Wipeout stats unconditionally inside `ProfileSaved()`, removing the `bAsked` gate on shrinking).

### 3. `StoreApple.cpp` presents Game Center sign-in UI off the main thread and exceeds iCloud KVS's 64 KB per-key limit
- **Verdict:** **CONFIRMED (Part 1) / WRONG (Part 2)** — **Real severity: High on iOS** (for Part 1 only).
- **Part 1 — CONFIRMED (`Game/Source/WipeoutBuggy/StoreApple.cpp:33-40`):** `GKLocalPlayer.authenticateHandler` can execute off the UIKit main thread, and line 38 calls `[[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet animated:YES completion:nil];` directly without dispatching to `dispatch_get_main_queue()`.
  - **Shortest trigger:** Launch on iOS with `GameCenter=1` while signed out of Game Center so `authenticateHandler` supplies a non-nil `Sheet`.
- **Part 2 — WRONG (`Game/Source/WipeoutBuggy/StoreApple.cpp:145`):** The review claims `NSUbiquitousKeyValueStore` enforces a hard 64 KB (`65536` UTF-8 bytes) per-key value limit. Apple's official `NSUbiquitousKeyValueStore` documentation specifies: *"The total amount of available storage space for all values is 1 megabyte. **The maximum size for a single value is 1 megabyte.**"* (The 64 KB figure in older iCloud docs was the combined limit for key *names*, 1024 × 64 bytes, not the per-key value cap.) Thus `Text.Len() > 200000` does **not** exceed a 64 KB per-key limit. (Counting UTF-16 `Text.Len()` instead of UTF-8 bytes is only a minor inaccuracy for mostly-ASCII JSON.)
- **Suggested fix audit:**
  - Part 1 (`dispatch_async(dispatch_get_main_queue(), ...)`) is good and safe (consider also guarding against `IOSController.presentedViewController != nil`).
  - Part 2 (`> 65536`) is **harmful**: it would reject valid 64–200 KB cloud save letters for a nonexistent Apple limit.

### 4. Cross-mode Survival car unlocks create phantom free Wipeout garage points on cloud sync
- **Verdict:** **CONFIRMED** — **Real severity: High.**
- **Why:** `UProfile::CostOf()` (`Game/Source/WipeoutBuggy/Profile.cpp:187-200`) sums `PriceOf(Car)` for every non-secret car in `unlocked.cars`, assuming each was bought with Wipeout points. `Crossing::Settle()` (`Game/Source/WipeoutBuggy/Crossing.cpp:36-47`, called every 3 s between games by `UTrophyDesk::Tick` at `TrophyDesk.cpp:131`) calls `Me.Unlock("Car", C)` for 0 points. `FCloudSaves::Stamp()` (`Game/Source/WipeoutBuggy/CloudSaves.cpp:112, 186`) computes `Gross = points + CostOf` and credits the entire `PriceOf(C)` increase into `shares[me].points` as if the player had earned those points in Wipeout.
- **Correction to the review's trigger:** The review's trigger (*"sync to Device B, trigger `Crossing::Settle()` on Device B and save, then sync back"*) does **not** actually create phantom points when both devices share an era, because Device A's letter already puts `C` into `B`'s `unlocked.cars` and `shares.A.points = PriceOf(C)`, so `B` already owns `C`, `Crossing::Settle()` is a no-op on `B`, and `Stamp(B)` writes `shares.B.points = 0`.
- **Shortest real trigger:** Complete a non-secret buyable car's Survival ladder on Device A and Device B independently before syncing (offline, or across eras via Find #5) — or buy car `C` in Wipeout on Device A while completing `C`'s Survival ladder offline on Device B. Both devices stamp `PriceOf(C)` into their own `shares[dev].points`; on sync (`CloudSaves.cpp:274`), `ShareOf("points") - CostOf` turns the duplicate `PriceOf(C)` into spendable Wipeout garage points.
- **Suggested fix audit:** Recording crossed cars separately (e.g., `unlocked.crossedCars`, excluded from `CostOf()` unless explicitly paid for) works cleanly. Note the review's second option — excluding cars where `Crossing::CarWon()` is true — both names a **nonexistent function** (`Crossing::CarWon()` does not exist) and would be **buggy**: if a player bought car `C` with Wipeout points *before* finishing its Survival ladder, later excluding `C` from `CostOf()` would artificially drop `CostOf` and inflate `points` on sync.

### 5. Cloud sync leaks old-era `RoadTrip` and `TowerDefense` saves across a "Start Fresh" era boundary
- **Verdict:** **CONFIRMED** — **Real severity: High.**
- **Why:** In `FCloudSaves::Join()` (`Game/Source/WipeoutBuggy/CloudSaves.cpp:374-390`), `Profile`, `hats`, and `met` are gated on `if (bSameEra)` (lines 377–380), while `modes` (`RoadTrip` and `TowerDefense`) on line 388 is merged unconditionally across eras. Although line 378's comment notes *"The smaller files have no eras of their own"*, two unintended bugs follow directly:
  1. Starting fresh on Device A (Era 2) still merges Device B's Era 1 `RoadTrip` and `TowerDefense` saves; within 3 s, `Crossing::Settle()` (`TrophyDesk.cpp:131`, `Crossing.cpp:33-54`) unlocks those Era 1 Survival/TD cars, drivers, and Gnorman back into Device A's fresh Era 2 Wipeout profile.
  2. `FCloudSaves::IsEmpty()` (`CloudSaves.cpp:164-172, 364`) only inspects Wipeout `Profile` fields. A Device B that only played Survival or Tower Defense passes `IsEmpty(*Profile) == true`, silently jumps to Era 2 without prompting, keeps its Era 1 Survival/TD saves, and republishes them under Era 2.
- **Shortest trigger:** Play Survival/TD on Devices A and B (Era 1) to unlock a crossed car/driver or Gnorman; run Start Fresh on Device A (Era 2) and sync. Device A's fresh Wipeout save immediately receives the Era 1 crossed unlocks.
- **Suggested fix audit:** Simply gating line 388 on `if (bSameEra)` has a side effect: because `UProfile::StartFresh()` does **not** reset `RoadTripBook.json` or `Tide.json`, gating `modes` on Wipeout's `bSameEra` will stop Survival and Tower Defense from syncing between devices whenever one device restarts Wipeout, until the other device also accepts Era 2 (wiping its Wipeout save). Separate eras per mode — or an explicit decision on whether Start Fresh resets all modes — avoids that trap.

### 6. Cloud sync ignores updates from `TowerDefense`, `RoadTrip`, `Trophies`, `hats`, `met`, and `times` for `bAny` — and drops Tower Defense sync when `FTideBoard::Live` is open
- **Verdict:** **CONFIRMED (Parts 1–2) / WRONG (Part 3)** — **Real severity: Medium** (overstated as High).
- **Parts 1 & 2 — CONFIRMED (`CloudSaves.cpp:379-389`, `Profile.cpp:170-185`, `TrophyPage.cpp:79`):**
  - `CloudSaves.cpp:379-389` never sets `bAny = true` when `hats`, `met`, `times`, `modes`, or `trophies` change.
  - Consequently, during mid-session sync `UProfile::TakeInCloud()` (`Profile.cpp:179`) returns `false`, skipping `Save()` -> `FTrophies::ProfileSaved()` -> `Look()`, so newly synced Survival/TD/trophy counts don't award achievements immediately and F1 `"Look for news now"` (`TrophyPage.cpp:79`) prints `"Nothing new"`.
  - **Nuance lowering severity:** `Trophies.json` is **not** lost on exit — `UTrophyDesk::Tick()` (`TrophyDesk.cpp:139`) calls `All.Keep()` every 30 s and `UTrophyDesk::Deinitialize()` (`TrophyDesk.cpp:71`) flushes it on shutdown. Startup sync (`Profile.cpp:166-167`) also calls `FTrophies::Get().ProfileSaved(*this)` in its `else` branch regardless of `bCame`.
- **Part 3 — WRONG (unreachable) (`CloudSaves.cpp:333`, `ModeTrophies.cpp:173`):** Every single caller of `Cloud.Join()` / `TakeInCloud()` is guarded so `FTideBoard::Live` is guaranteed to be `nullptr`:
  1. `UProfile::Initialize()` (`Profile.cpp:158`): startup, before any `FTideBoard` exists.
  2. `SMenuScreens::WatchCloud()` (`MenuTrophies.cpp:341, 343, 355`): early-returns unless `Page == EMenu::Title`.
  3. F1 `"Look for news now"` (`TrophyPage.cpp:77, 79`): early-returns unless `M->Current() == EMenu::Title`.
  Whenever `SMenuScreens::Open()` leaves `EMenu::Defense` for any other page (including `EMenu::Title`), `MenuScreens.cpp:217` runs `if (To != EMenu::Defense && Defense) Defense.Reset();`, calling `FTideBoard::~FTideBoard()` (`MenuTide.cpp:75-77`) which resets `Live = nullptr`. Thus `ReadTide()` can never encounter `FTideBoard::Live != nullptr` via `TakeInCloud()`.
- **Suggested fix audit:** Returning `bool` from `Mode.Read()` and `FTrophies::TakeIn()` and triggering `FTrophies::Get().Look()` + `Keep()` (without needlessly re-calling `UProfile::Save()` / `Cloud.Post()` when `Profile` itself didn't change) is clean and fixes Parts 1–2. Adding a deferred-merge flag for `FTideBoard::Live` is unnecessary dead code unless `TakeInCloud()` is later permitted off the Title screen.

### 7. `FTrophyWatch::Watch` runs during Road Trip (`ARoadTrip`), cross-contaminating Wipeout achievements and double-counting `Kilometres`
- **Verdict:** **WRONG** — **Real severity: None.**
- **What the review missed:**
  1. `FTrophyWatch::Watch()` (`Game/Source/WipeoutBuggy/Trophies.cpp:477`) has only **one** call site in the entire codebase: `SMenuScreens::Watch()` (`Game/Source/WipeoutBuggy/MenuScreens.cpp:159`), which passes `Round = Owner->GetRound()` (`MenuScreens.cpp:84`).
  2. `SMenuScreens` is only created in `ARoundController::BeginPlay()` (`Game/Source/WipeoutBuggy/RoundController.cpp:84`), where `Round` is explicitly spawned as `ARoundGame::StaticClass()` (`RoundController.cpp:59`) — never `ARoadTrip`.
  3. Road Trip runs in its own level using `ATripGameMode` (`Game/Source/WipeoutBuggy/RoadTrip.cpp:58, 62-74`), which sets `PlayerControllerClass = ATripController::StaticClass()` and `HUDClass = ATripHud::StaticClass()`, and spawns `ARoadTrip` with no `ARoundController`, no `SMenuScreens`, and no `FTrophyWatch`.
  4. The `!Round.IsA<ARoadTrip>()` check at `Trophies.cpp:551` that misled the reviewer is merely defensive dead code. Neither Wipeout achievements nor `Kilometres` are touched during Road Trip.
- **Suggested fix audit:** Unnecessary (the early return would never execute).

### 8. Passport Victory Shows (`AGiftShow`) never play when winning Survival (`ARoadTrip`)
- **Verdict:** **CONFIRMED** — **Real severity: High.**
- **Why:** `ARoadTrip` sets `bWonTrip = bAtFinish = true;` when winning a Survival trip (`Game/Source/WipeoutBuggy/TripHunt.cpp:362`; lap wins also set `Trip.bWonTrip = true;` at `TripLaps.cpp:806`) and never sets `Phase = ERoundPhase::Won`. `AGiftShow::HasWon()` (`Game/Source/WipeoutBuggy/GiftShow.cpp:74`) only checks `It->GetPhase() == ERoundPhase::Won`, so it always returns `false` in Survival. (`RoadTrip.cpp:114` does set `bSetup = true`, so `HasSetup()` is fine.)
- **Shortest trigger:** Equip any Victory Show gift in Passport and win a Survival trip. No Victory Show plays.
- **Suggested fix audit:** **Two flaws:**
  1. The diff includes fabricated context line `#include "CarEffects.h"` (`GiftShow.cpp:1-15` has `#include "CarModels.h"`, not `CarEffects.h`).
  2. Checking `Trip->bWonTrip` causes a **regression on Survival Endless resume**: `TripSave.cpp:279` restores `R.bWonTrip = true` when loading a saved Endless trip, so `HasWon()` will be `true` on frame 1 of a resumed Endless session and replay the Victory Show on every resume. Checking `Trip->bAtFinish` (which is `true` only on the finish celebration, cleared when continuing into Endless) avoids replaying on Endless resume (and lap wins in `TripLaps.cpp:806` can either also set `bAtFinish` or use a transient flag).
