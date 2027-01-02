# Verification of `docs/findings/review-890-passport.md` (PR 890)

**Checked against:** `origin/vm/review-890-passport` (`79712729e`), comparing PR 890 diff `origin/claude/project-thread-t1dmgl...origin/claude/project-thread-lvbk1u` (`ab8788092...49e10a8a8`).  
**Method:** Read-only code inspection of every cited file, its callers, and surrounding files. No build or runtime test was executed.  
**Totals (24 finds):** **20 fully CONFIRMED**, **3 PARTIAL** (real find paired with a wrong sub-claim: #3, #6, #16), **1 fully WRONG** (#7), **0 CAN'T TELL BY READING** — i.e., **23 confirmed / 1 wrong / 0 can't-tell** at the find level (or 4 wrong claims counting #3b, #6c, #7, #16a). Five suggested fixes in the review are broken (#1, #2, #13 do not compile or corrupt state; #3b rejects valid >64 KB saves; #17 breaks pause continuity). Plus **11 missed bugs** in PR 890 listed below.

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
| 9 | Survival Barefoot switch, Ladder double-counting, Daily medals, F1 price multiplier | **CONFIRMED** | High |
| 10 | `Footprints` total under-counted after cloud sync across devices | **CONFIRMED** | High |
| 11 | Selecting an owned horn plays both old and new horn at once | **CONFIRMED** | Medium |
| 12 | `HornBoo` uses `Ghost_Boo` (wrong case) and `FName` case-aliasing | **CONFIRMED** | Medium |
| 13 | `UTrophyDesk` leaks `STrophySign` viewport widget on every toast | **CONFIRMED** | Medium |
| 14 | Cloud sync overwrites in-progress Barefoot Race Cup `shoes` flag and lowers `count.trophies` | **CONFIRMED** | Medium |
| 15 | Victory Show particles freeze mid-air when show ends without worn Roof gift | **CONFIRMED** | Medium |
| 16 | `RoundOfWeek::Ended` records `WeekWave` when spoiled & loses credit across midnight | **WRONG** (Part 1) / **CONFIRMED** (Part 2) | Low |
| 17 | `Passport::Watch` banks previous idle `Waiting` time & `ModesPlayed` backfill | **CONFIRMED** | Low (Part 1) / Design (Part 2) |
| 18 | `FTrophies::ProfileSaved` can overwrite better cloud leaderboard score when `bFirst` | **CONFIRMED** | Medium |
| 19 | Apple Game Center `Ask()` omits own rank > 10 & never refreshes `bCloud` on account change | **CONFIRMED** | Medium (iOS) |
| 20 | `FTrophies::TakeIn` on higher `Era` leaves `Given` unset | **CONFIRMED** | Low (F1-only path) |
| 21 | `ARaceDirector::DressPlayer` leaves `FRaceClub::bShoes = false` on F1 full-car stage | **CONFIRMED** | Low (F1-only path) |
| 22 | Tower Defense horn hardcoded to `EKeys::N` instead of `EAct::Horn` | **CONFIRMED** | Low (mostly by design) |
| 23 | Phone Achievements page does not fit cloud status text | **CONFIRMED** | Low |
| 24 | Cosmetic Passport VFX and horns use global `FMath::RandRange` / `FRandRange` | **CONFIRMED** | Very Low (nitpick) |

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

---

## Detailed Verdicts (Finds 9–16)

### 9. Survival Barefoot requires the switch AND Survival cloud sync double-counts Ladder totals / drops Daily medals / uses F1 price multiplier
- **Verdict:** **CONFIRMED (all 3 sub-claims)** — **Real severity: High.**
- **Why:**
  1. **Barefoot without switch (`Game/Source/WipeoutBuggy/TripDares.cpp:328`):** `Barefoot::Win("Survival", Trip.Journey.Route.Name)` is only called inside `else if (Mine == Bare)` and nowhere else in `Trip*.cpp`. A fresh Survival player with nothing bought/earned who wins Medium or Hard without toggling Barefoot gets no footprint — contradicting `Barefoot.h:10` and Wipeout (`Trophies.cpp:551`), Tower Defense (`TideBoard.cpp:86`), and Races (`RaceClub.cpp:273`).
  2. **Ladder double-counting & dropped Daily/Weekly medals (`ModeTrophies.cpp:313`, `TripLadders.cpp:224-229, 241, 324`, `TripBook.cpp:422-425`, `TripDaily.cpp:276`):** `MergeBook()` only merges `Notes` keys matching `N.StartsWith(TEXT("Ladder.")) || bEmpty`. The baseline keys written by `TripLadders::End()` (`LadderSteps`, `LadderFullCars`, `LadderFullDrivers`, `LadderRules` — note `LadderRule.*` named by the review does not exist) lack the dot prefix, so on a non-empty Device B they stay at `0` after `Ladder.<Car>`/`Ladder.<Driver>` sync from Device A. On Device B's next trip, `TripLadders::Count()` computes `Delta = S - Base` and records it via `Meta.Best(...)`, which `FTripBook::Finish()` (`TripBook.cpp:425`) adds into `Totals["Ranks"]` (`FullCars`, `FullDrivers`, `CarRules`) — and `MergeBook()` (`ModeTrophies.cpp:130, 268, 336`) sums `Totals.*` across `Cloud.Shares`, double-counting Device A's ladder steps. Meanwhile `TripDaily.cpp:276` stores medals in `Notes` keys `Day@*`, `Week@*`, and `Mix@*`, which are also dropped on non-empty sync.
  3. **F1 price multiplier in cloud money math (`ModeTrophies.cpp:124`):** `Spent(B)` multiplies `R.Num("Price") * TripSettings::Prices` using the live F1 setting instead of base prices, corrupting `Earned = Money + Spent(B)` whenever `TripSettings::Prices != 1.f`.
- **Shortest trigger:** (1) Fresh Survival save -> win CoastRoad on Medium with Barefoot off -> no footprint. (2) Earn ladder steps on Device A, sync to non-empty Device B, finish 1 trip on B -> `Totals["Ranks"]` double-counts A's steps. (3) Win a Daily/Weekly medal on A, sync to non-empty B -> `Day@*`/`Week@*` missing on B.
- **Suggested fix audit:** No diff was provided. Note that for Sub-claim 2, merging `LadderSteps`/`LadderFullCars`/`LadderFullDrivers`/`LadderRules` (or recomputing them from `Ladder.*` after `MergeBook` so Device B never counts synced steps as newly earned) AND merging `Day@*`, `Week@*`, `Mix@*` via `Most` is needed.

### 10. `Footprints` total is under-counted after cloud sync across devices
- **Verdict:** **CONFIRMED** — **Real severity: High.**
- **Why:** `Barefoot::Win()` (`Game/Source/WipeoutBuggy/Barefoot.cpp:22-23`) stores each footprint under `Bests["Foot_<Mode>_<Place>"] = 1.` and caches the sum in `Bests["Footprints"] = Count()`. `FTrophies::TakeIn()` (`Game/Source/WipeoutBuggy/Trophies.cpp:284`) merges `Bests` with `max(Mine, Theirs)`. If Device A earns 5 footprints and Device B earns 5 different footprints, both end up with 10 `Foot_*` keys (`Barefoot::Count() == 10`) while `Bests["Footprints"]` stays `5`.
- **Shortest trigger:** Earn barefoot footprints on disjoint places on Device A and Device B, then sync via `FTrophies::TakeIn()`.
- **Suggested fix audit:** **Works cleanly.** `FTrophies::BestsLike(TEXT("Foot_"))` exists at `Trophies.cpp:321`, compiles as written, and brings `Bests["Footprints"]` up to the true union count on every merge. (Computing `Footprints` dynamically from `BestsLike(TEXT("Foot_"))` in `Now()` / `Ask()` would be even more resilient.)

### 11. Selecting any owned horn in Passport plays BOTH the old horn and the new horn at the same time
- **Verdict:** **CONFIRMED** — **Real severity: Medium.**
- **Why:** In `SMenuScreens::GiftShelf()` (`Game/Source/WipeoutBuggy/MenuPassport.cpp:255-260`), clicking an owned horn (`bHas == true`) calls `PassportGifts::Honk(World(), nullptr)` on line 256 (playing the **previously worn** horn and incrementing `Honks` at `PassportGifts.cpp:126`), equips the new horn on line 258, and calls `PassportGifts::Honk(World())` again on line 259 (playing the **newly equipped** horn simultaneously and incrementing `Honks` a second time).
- **Shortest trigger:** Open Passport -> Horns, click any owned horn or "The usual horn". Two horn sounds overlap and `Honks` increases by 2.
- **Suggested fix audit:** **Works cleanly.** Matches lines 253–260, compiles, previews unowned horns once without counting `Honks`, and plays owned horns once after equipping.

### 12. `HornBoo` uses `Ghost_Boo` (wrong case) and `FName` case-aliasing breaks case-sensitive sound loading
- **Verdict:** **CONFIRMED** — **Real severity: Medium.**
- **Why:** Every sound file (`art/sound/effects/ghost_boo_01.wav`..`ghost_boo_07.wav`) and all other code sound references (`WeaponGhostCars.cpp:326, 347`, `TideSound.cpp:39-40`) use lowercase `ghost_boo`, and every other horn row in `data/passport_gifts.csv` (`lines 22-33`) is all-lowercase. Only `HornBoo` (`data/passport_gifts.csv:27`) has `Piece = Ghost_Boo` (the animation clip name from `WeaponGhostCars.cpp:394`). Because `FPassportGift::Piece` is an `FName`, Unreal's case-preserving global `FName` table returns `"Ghost_Boo"` even if the CSV alone is fixed whenever `"Ghost_Boo"` is interned first; `PassportGifts.cpp:129, 135` then requests `/Game/Art/Sound/Ghost_Boo_01.Ghost_Boo_01`, failing on case-sensitive filesystems/paks (Linux/iOS).
- **Shortest trigger:** Preview or honk `HornBoo` in a case-sensitive cooked build (Linux/iOS).
- **Suggested fix audit:** **Works cleanly.** Lowercasing `Base` in `PassportGifts.cpp:129` plus lowercasing `ghost_boo` in `data/passport_gifts.csv:27` breaks no other horn (all other horn `Piece` values are already lowercase).

### 13. `UTrophyDesk` leaks an `STrophySign` viewport widget on every toast and stacks duplicates
- **Verdict:** **CONFIRMED** — **Real severity: Medium.**
- **Why:** `UTrophyDesk::Hang()` (`Game/Source/WipeoutBuggy/TrophyDesk.cpp:85`) attaches `Board` to `View` at Z-order `12` (not `950` as stated in the review). When the toast expires at `TrophyDesk.cpp:97`, `Sign = FSign(); Board.Reset(); HungIn.Reset();` releases `UTrophyDesk`'s pointer without calling `View->RemoveViewportWidgetContent(Board.ToSharedRef())`. Because the viewport holds its own `TSharedRef`, old `STrophySign` widgets remain attached until level travel, and subsequent toasts on the same level stack new widgets because `Board` is null when `Hang()` checks `if (Board)` at line 83.
- **Shortest trigger:** Trigger two or more achievement/gift toasts on the same level (e.g., F1 `Show` twice) and wait `SignStays` (5 s) between them.
- **Suggested fix audit:** **Will NOT compile (fabricated context and type error).**
  1. Invents nonexistent member `ShownFor` (real code uses `Sign.Age` at `TrophyDesk.cpp:97`).
  2. Writes `if (UGameViewportClient* View = HungIn.Get())` — **compile error**, because `HungIn` (`Game/Source/WipeoutBuggy/TrophyDesk.h:51`) is `TWeakObjectPtr<UWorld>`, not `TWeakObjectPtr<UGameViewportClient>`. It must do `if (UWorld* World = HungIn.Get()) if (UGameViewportClient* View = World->GetGameViewport()) if (Board) View->RemoveViewportWidgetContent(Board.ToSharedRef());` (and `Deinitialize()` at lines 65–73 should also remove `Board` if still mounted).

### 14. Cloud sync overwrites an in-progress Barefoot Race Cup's `shoes` flag and can lower `count.trophies`
- **Verdict:** **CONFIRMED (both parts)** — **Real severity: Medium.**
- **Why:**
  1. `FRaceClub::BeginCup()` (`Game/Source/WipeoutBuggy/RaceClub.cpp:210`) resets `marks.shoes = 0`, `Settle()` (`RaceClub.cpp:349`) sets `marks.shoes = 1` if `bShoes`, and `TakePrize()` (`RaceClub.cpp:273`) awards a Races Barefoot footprint only when `!Mark(P, TEXT("shoes"))` (and never clears `shoes` after finishing a cup). `MergeClub()` (`Game/Source/WipeoutBuggy/CloudSaves.cpp:137`) merges every key in `raceClub.marks` except `count.*`, `daily.place`, and `daily.time` via `Most()`. Thus any Device A with `marks.shoes = 1` (even from an already-finished upgraded cup) overwrites Device B's in-progress Barefoot cup `shoes = 0` to `1` on sync, silently denying the footprint.
  2. `FRaceClub::TakePrize()` (`RaceClub.cpp:271`) increments `count.trophies` whenever `Out.Trophy > Had` (so Bronze -> Silver -> Gold increments it 3 times for one cup/class), whereas `FCloudSaves::Merge()` (`CloudSaves.cpp:270-272`) overwrites `count.trophies` with the count of unique `cup.* > 0` keys, reducing `count.trophies` on sync after any tier upgrade.
- **Shortest trigger:** (1) Drive an upgraded cup on Device A (`marks.shoes = 1`), start a Barefoot cup on Device B (`marks.shoes = 0`), sync before finishing the cup on B. (2) Upgrade a cup from Bronze to Silver (`count.trophies == 2`), then merge any cloud letter -> `count.trophies` drops to `1`.
- **Suggested fix audit:** Excluding `"shoes"` from `MergeClub` (or storing `shoes` inside `raceClub.cup`, which is already device-local) fixes Part 1 cleanly. No fix is suggested for Part 2; Part 2 needs `TakePrize()` and `CloudSaves::Merge()` to agree on whether `count.trophies` counts unique cups (`Had == 0`) or tier upgrades.

### 15. Victory Show particles freeze mid-air when the show ends without a worn Roof gift
- **Verdict:** **CONFIRMED** — **Real severity: Medium.**
- **Why:** `ShowSeconds` is `9.f` (`Game/Source/WipeoutBuggy/GiftShow.h:39`, not `8 s` as the review writes). When `Age > ShowSeconds`, `DrawShow()` (`Game/Source/WipeoutBuggy/GiftShow.cpp:158`) sets `Age = -1.f`. On the next frame, `Tick()` (`GiftShow.cpp:96`) executes `if (!Up && Age < 0.f && Worn.IsNone()) return;` before `if (Fx) { Fx->Advance(Dt); Fx->Draw(); }` at line 103. Without a worn Roof gift, `Fx` stops advancing while particles from the last beat are still alive, leaving them frozen mid-air. *(Also missed by the review on line 92: clicking "Play again" during a 3D-model Victory Show without a Roof gift sets `Age = -1.f` before line 96 returns, skipping `Plays.Begin(); Plays.End();` at lines 98–102 and leaving the 3D celebration models frozen in the world for the entire next round! See Missed #5 below.)*
- **Shortest trigger:** Unequip any Roof gift, equip `ShowConfetti`/`ShowFireworks`/`ShowFountains`, win a round or race, and wait 9 seconds.
- **Suggested fix audit:** Advancing `Fx` until its particles expire (or resetting `Fx` on `Play again`) fixes the particle freeze, and running one final `Plays.Begin(); Plays.End();` flush when `Age` drops below `0` is also needed to clear 3D show props on `Play again`.

### 16. `RoundOfWeek::Ended` records `WeekWave` even when F1-spoiled, and loses credit across Sunday→Monday midnight
- **Verdict:** **WRONG (Part 1) / CONFIRMED (Part 2)** — **Real severity: Low.**
- **Part 1 — WRONG (`Game/Source/WipeoutBuggy/RoundOfWeek.cpp:52-53`, `Game/Source/WipeoutBuggy/Trophies.cpp:307-312`):** The review claims line 52 (`Mine.Best("WeekWave", ...)`) records `WeekWave` when F1-spoiled because `if (... || Mine.IsSpoiled()) return;` is on line 53. **The review missed `FTrophies::Best()` (`Trophies.cpp:309`):** `if (bSpoiled || !(Value > Bests.FindRef(Stat))) return;` — `Mine.Best()` already rejects all writes when `bSpoiled` is true. Spoiled rounds do **not** record `WeekWave`.
- **Part 2 — CONFIRMED (`RoundOfWeek.cpp:35-42, 50`):** `RoundOfWeek::Is(Round)` compares `Round.GetSetup()` against `Pick()` for the *current* week at round end. Starting Sunday 23:50 and finishing Monday 00:05 makes `Is(Round)` compare against Monday's new week and return `false`, losing `WeekWave`, `WeekWon`, `WeeksWon`, and `Passport::DayDone("Wipeout")`.
- **Shortest trigger (Part 2):** Start Round of the Week before Monday 00:00 UTC and finish after 00:00 UTC.
- **Suggested fix audit:** Moving `if (Mine.IsSpoiled()) return;` above line 52 is unnecessary (already guarded by `FTrophies::Best()`). Tagging `FRoundSetup` with the starting week fixes Part 2, **provided** `Ended()` also writes `WeekWave` and `WeekWon` using that saved starting week — otherwise finishing Sunday's round on Monday would mark Monday's new week as already won.

---

## Detailed Verdicts (Finds 17–24)

### 17. `Passport::Watch` banks previous game's idle `Waiting` time at the start of the next game, and `ModesPlayed` doesn't backfill pre-passport saves
- **Verdict:** **CONFIRMED (both parts)** — **Real severity: Low (Part 1) / Design question (Part 2).**
- **Why:**
  1. `Passport.cpp:17, 71, 91-93`: `Waiting` (`float`, not `double`) is never cleared when `Mode_` becomes `NAME_None`. After a game ends and the player returns to the menus, starting another game in the **same mode** enters `Play()` with `Mode == Before` and a different initial `Progress` (e.g., wave 1 / 0 kills vs the previous game's wave 10 / 200 kills), immediately banking up to `MostPause` (180 s) of leftover `Waiting` time from the previous game on the very first watch tick.
  2. `Passport.cpp:79-80`: `ModesPlayed` counts only `PlaySeconds_<Mode> > 0`, so players with pre-PR-890 saves start at `0 of 4` until they play each mode once. (Design choice, not a defect.)
- **Shortest trigger (Part 1):** Play Wipeout, idle for 60 s without killing or advancing a wave, quit to title, start a new Wipeout round -> 60 s of leftover `Waiting` time is banked on tick 1.
- **Suggested fix audit:** **BROKEN — breaks pause continuity.** The review proposes resetting `Waiting = 0; Last = -1; Before = NAME_None;` whenever `Mode_.IsNone()`. However, `Now()` (`Passport.cpp:24, 37`) returns `NAME_None` whenever the player **pauses** a round (`It->IsPaused()`) or Tower Defense (`B->bPaused`), and line 92 explicitly states: `// A pause keeps what is waiting: the wave goes on afterwards.` Resetting on `Mode_.IsNone()` would discard up to 3 minutes of active play time every time a player pauses. A proper fix must distinguish pausing the same run from returning to menus/starting a new run (e.g., track a run/level serial, or drop `Waiting` when `Progress < Last`).

### 18. `FTrophies::ProfileSaved` can overwrite a better cloud leaderboard score when local `Trophies.json` was missing
- **Verdict:** **CONFIRMED** — **Real severity: Medium.**
- **Why:** During `UProfile::Initialize()` (`Game/Source/WipeoutBuggy/Profile.cpp:158-167`), `Cloud.Join()` runs first and calls `FTrophies::Get().TakeIn(*T)` (`CloudSaves.cpp:389`), importing better cloud leaderboard scores into `FTrophies::Scores` while `bFirst` is still `true` (because local `Trophies.json` did not exist). Next, `Save()` or line 167 calls `FTrophies::Get().ProfileSaved(*this)` (`Game/Source/WipeoutBuggy/Trophies.cpp:359-365`), where `!bAsked && bFirst` is true and line 364 unconditionally runs `Scores.Add(B.Name, Old);`, overwriting the better cloud score with a worse legacy score from `Profile`.
- **Shortest trigger:** Launch on a fresh device (no local `Trophies.json`) with a cloud letter whose `trophies.scores` holds a better score than `Profile`'s legacy `BestExtra` / `RaceTime`.
- **Suggested fix audit:** **Works cleanly.** Guarding line 364 with `if (!Scores.Contains(B.Name) || B.IsBetter(Old, Scores[B.Name]))` preserves the better cloud score without side effects.

### 19. Apple Game Center `Ask()` omits the player's own rank row when outside the top 10, and never refreshes `bCloud` on iCloud account change
- **Verdict:** **CONFIRMED (both parts)** — **Real severity: Medium on iOS.**
- **Why:**
  1. `Game/Source/WipeoutBuggy/StoreApple.cpp:110-121`: `loadEntriesForPlayerScope:... range:NSMakeRange(1, 10)` delivers the local player's entry separately in `Own` when ranked > 10. Lines 114–120 only iterate `Entries` and never append `Own`, so `MenuTrophies.cpp:325-329` (which pins the player's row to the bottom when `Own >= Lines`) never shows the player's rank outside the top 10 on iOS.
  2. `StoreApple.cpp:46-52`: `bCloud` is initialized once in the constructor and never updated when `NSUbiquitousKeyValueStoreDidChangeExternallyNotification` fires with `NSUbiquitousKeyValueStoreAccountChange`.
- **Shortest trigger:** (1) On iOS, open a Game Center leaderboard where the player ranks > 10 -> own rank row is missing. (2) Launch signed out of iCloud, sign into iCloud in iOS Settings, resume app -> `bCloud` stays `false`.
- **Suggested fix audit:** Appending `Own` when `Own != nil` and no row has `R.bMe == true` works cleanly — also check `Own.rank > 0` so an unranked player with no submitted score is not shown as rank 0. (No fix suggested for Part 2; re-evaluating `[Cloud synchronize]` on `NSUbiquitousKeyValueStoreAccountChange` handles it.)

### 20. `FTrophies::TakeIn` on higher `Era` leaves `Given` unset, causing Device B to immediately re-earn forgotten achievements
- **Verdict:** **CONFIRMED** — **Real severity: Low (F1 testing path).**
- **Why:** `FTrophies::ForgetAll()` (`Game/Source/WipeoutBuggy/Trophies.cpp:435-436`) bumps `Era` and sets `Given = Numbers.Has`. `FCloudSaves::Post()` (`CloudSaves.cpp:423`) strips `"given"` from the cloud letter, and `FTrophies::TakeIn()` (`Trophies.cpp:264-269`) resets `Earned`, `Counts`, `Bests`, `Scores`, and `Sent` on a higher `Era` without setting `Given = Numbers.Has`. On the next `Look()`, Device B re-earns every save-derived achievement from its local saves and syncs them back to Device A.
- **Shortest trigger:** Run F1 `Forget all achievements` on Device A and cloud-sync with Device B (which still has completed saves).
- **Suggested fix audit:** None provided. Setting `Given = Numbers.Has` after `Ask()` / `ProfileSaved()` populates `Numbers` prevents immediate re-earning.

### 21. `ARaceDirector::DressPlayer` leaves `FRaceClub::bShoes = false` on F1 full-car stage
- **Verdict:** **CONFIRMED** — **Real severity: Low (F1 testing path).**
- **Why:** In `ARaceDirector::DressPlayer()` (`Game/Source/WipeoutBuggy/RaceDirector.cpp:309-314`), when F1 `Panel->PickedCar() == 2` ("full car") is active during a Race Cup, `Stage == 2`, `bGarage` is `false`, `Bought` is empty, and `FRaceClub::bShoes` remains `false` while `RaceLevels = FCarModel::Levels(2)` gives a fully upgraded car. Worse, because `FRaceClub::TakePrize()` (`RaceClub.cpp:273`) runs later in the menu where `SMenuScreens::Watch` resets `FTrophies::Spoil(false)` (`Trophies.cpp:482`), a player using F1 full car in a Cup actually earns a Races Barefoot footprint.
- **Shortest trigger:** Start a non-Beach Race Cup, set F1 Car stage to Full (`PickedCar == 2`), win all legs -> `marks.shoes` stays `0` and `TakePrize()` awards a Barefoot footprint.
- **Suggested fix audit:** Setting `FRaceClub::bShoes = Stage == 2;` before the `Bought` loop works cleanly (on Trial/Daily where `Setup.bFullCar == true`, `bShoes` is ignored because `FRaceClub::Settle` only reads `bShoes` inside `case ERaceFor::Cup:` at `RaceClub.cpp:349`).

### 22. Tower Defense horn is hardcoded to `EKeys::N` instead of `EAct::Horn`
- **Verdict:** **CONFIRMED** — **Real severity: Low (mostly by design).**
- **Why:** `Game/Source/WipeoutBuggy/TideBoard.cpp:841` hardcodes `else if (Key == EKeys::N) AGiftShow::Honk(M.World());`, ignoring custom `EAct::Horn` bindings and providing no gamepad horn binding in Tower Defense. Note that the review missed `docs/four-modes.md:87`, which explicitly documents `N` as intentional (*"The horn is T, right on the D-pad, or the button HONK on a phone. In Tower Defense it's N, and on the title H."*), because `T` is `Aim()` (`TideBoard.cpp:840`) and `Gamepad_DPad_Right` navigates the board.
- **Shortest trigger:** Rebind `EAct::Horn` in Settings or use a gamepad in Tower Defense -> custom key / D-pad right does not honk.
- **Suggested fix audit:** Checking `FGameSettings::Get().Uses(EAct::Horn, Key)` when it does not conflict with Tower Defense's existing keys (while keeping `N` as fallback) is safe.

### 23. Phone Achievements page does not fit cloud status text to available width
- **Verdict:** **CONFIRMED** — **Real severity: Low.**
- **Why:** `SMenuScreens::PhoneTrophies()` (`Game/Source/WipeoutBuggy/MenuTrophies.cpp:170`) draws `FCloudSaves::Get().Says()` with plain `P.Text(...)` instead of `Fitted(...)` (unlike desktop `Trophies()` at line 224).
- **Correction to the review's example:** The review cites `"Your other computer has a newer version of the game. Update this one, and both come together again."`, which is `FCloudSaves::Notice` (`CloudSaves.cpp:352`), **not** `FCloudSaves::Says()`. However, `Says()` (`CloudSaves.cpp:452-460`) does return 68–83 character messages (e.g., `"This save belongs to another player on this computer, so it isn't in your cloud."`) that still clip off the right edge on narrow phone screens.
- **Shortest trigger:** Open Achievements on a phone/touch layout with cloud saves active (or another player's save).
- **Suggested fix audit:** Using `Fitted(P, FCloudSaves::Get().Says(), { X0 + Many + 40.f, Y0 - 46 }, Wide - Many - 44.f, EFont::Bold, 25, Cream)` cleanly fixes it.

### 24. Cosmetic Passport VFX and horns draw from the global `FMath::RandRange` / `FRandRange` stream during live rounds
- **Verdict:** **CONFIRMED** — **Real severity: Very Low (nitpick).**
- **Why:** `GiftShow.cpp:21, 182, 188, 212` and `PassportGifts.cpp:128` call global `FMath::RandRange` / `FRandRange`. However, seeded gameplay simulation in Wipeout (`ARoundGame`), Survival (`ARoadTrip`), and Races (`ARaceDirector`) uses dedicated `FRandomStream Dice` instances, while existing VFX (`RoundGame.cpp:1495, 1657-1658`, `RaceDirector.cpp:1018, 1401, 1668-1740`) already call global `FMath::FRand`/`FRandRange` every frame. So this does not perturb seeded gameplay RNG in practice.
- **Shortest trigger:** Honk or trigger a Victory Show during a round -> advances global `FMath::Rand` state (no effect on `Dice`-driven simulation).
- **Suggested fix audit:** Switching to a local `FRandomStream` is harmless and clean, though low priority.

---

## What `review-890-passport.md` Missed (in PR 890)

Every item below was verified in PR 890 (`origin/claude/project-thread-t1dmgl...origin/claude/project-thread-lvbk1u`), ordered **worst first**.

### M1. `UProfile::PlayedElsewhere` is never assigned, so cloud-synced rounds from another device discard local mid-round Wipeout saves
- **Where:** `Game/Source/WipeoutBuggy/Profile.h:147, 284`, `Game/Source/WipeoutBuggy/Profile.cpp:160, 204-280`, `Game/Source/WipeoutBuggy/CloudSaves.cpp:156-162`, `Game/Source/WipeoutBuggy/RoundSave.cpp:262, 279, 290, 292`.
- **Severity:** High — breaks Wipeout mid-round continue whenever a second device completes a round.
- **What is wrong:** `FCloudSaves::PlayedElsewhere(const FJsonObject&)` was added specifically so `UProfile::Payouts()` (`Played + EndlessPaid - PlayedElsewhere`) stays invariant when rounds arrive from another device via cloud sync. However, `FCloudSaves::PlayedElsewhere()` has **zero callers** in the codebase, and `UProfile::PlayedElsewhere` is never assigned in `UProfile::ReadAll()`, so it stays `0` forever.
- **How to trigger:** Pause and save a Wipeout round mid-game on Device A (`Round.json` stores `finishPayout = N`), finish 1 Wipeout round on Device B, then reopen Device A and sync (`Played` rises to `N + 1`). `Me.Payouts()` becomes `N + 1 != finishPayout`, so `RoundSave.cpp:279, 290, 292` silently discards Device A's saved mid-round game.
- **Small fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/Profile.cpp
  +++ b/Game/Source/WipeoutBuggy/Profile.cpp
  @@ -273,6 +273,7 @@ void UProfile::ReadAll()
   	if (const TSharedPtr<FJsonObject> Sum = Look(Raw, TEXT("totals")))
   	{
   		Played = Whole(Sum, TEXT("rounds")); EndlessPaid = Whole(Sum, TEXT("endlessPaid"));
  +		PlayedElsewhere = FCloudSaves::PlayedElsewhere(*Raw);
   		...
  ```

### M2. `FTideBoard::Resume()` restores `bBare` AFTER `Begin()` already configured `Game.Tune`, breaking Barefoot on resumed Tower Defense games
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:176, 219, 272, 436-437`.
- **Severity:** High — lets players earn Barefoot footprints with full workshop/prizes (or strips upgrades on a normal resumed game).
- **What is wrong:** `FTideBoard::Resume()` calls `Begin(...)` at line 219 before calling `ResumeMore()` at line 272. Inside `Begin()`, line 436 sets `bBare = Barefoot::bOn && Day < 0` from the *current* menu switch rather than the saved `#bare=1` tag, and line 437 immediately applies `Game.Tune.Gifts = Taken(); Game.Tune.Shop = Improved();`. `ResumeMore()` later restores `bBare` at line 272 without updating `Game.Tune`.
- **How to trigger:** Start a Barefoot Tower Defense run on Hard, quit the game (resetting `Barefoot::bOn = false`), relaunch and resume. `Begin()` activates all workshop upgrades and star prizes in `Game.Tune`, while `ResumeMore()` sets `bBare = true` so `Save()` (`TideBoard.cpp:86`) still awards a Barefoot footprint on win. (Conversely, resuming a normal run while `Barefoot::bOn == true` strips all upgrades for that run.)
- **Small fix:** Parse `Also(TEXT("bare")).Len() > 0` before calling `Begin()` (or update `Game.Tune.Gifts = Taken(); Game.Tune.Shop = Improved();` right after `ResumeMore()` and before `Game.Support()`).

### M3. `FSteamStore` never flushes `StoreStats()` on shutdown, deadlocks `bBusy` forever on `k_uAPICallInvalid`, and omits own rank > 10 on Steam leaderboards
- **Where:** `Game/Source/WipeoutBuggy/StoreSteam.cpp:34, 47, 70-93, 109-124, 137`, `Game/Source/WipeoutBuggy/TrophyDesk.cpp:69-71`.
- **Severity:** High on Steam.
- **What is wrong:**
  1. **Shutdown drop (line 34):** `UTrophyDesk::Deinitialize()` (`TrophyDesk.cpp:70`) calls `HandOver(Store)` -> `Store.Give()` (sets `bUnstored = bUrgent = true`) -> `Store.Flush()` (no-op on `FSteamStore`). `Tick()` never runs again before `~FSteamStore()` calls `SteamAPI_Shutdown()`, so neither achievements handed over at shutdown nor progress stats batched in the 120 s window are flushed via `StoreStats()`.
  2. **Permanent `bBusy` deadlock (lines 70–93, 109–124):** `Post()` and `Ask()` set `bBusy = true` and pass the result of `FindOrCreateLeaderboard`, `UploadLeaderboardScore`, or `DownloadLeaderboardEntries` directly to `CCallResult::Set(...)` without checking for `k_uAPICallInvalid` (`0`). If Steam returns `k_uAPICallInvalid`, the callback never fires and `bBusy` remains `true` for the rest of the session, permanently blocking all Steam leaderboard uploads and reads.
  3. **Own rank omitted outside top 10 (lines 90, 137):** Same gap as Find #19 on Apple — `DownloadLeaderboardEntries(..., k_ELeaderboardDataRequestGlobal, 1, 10)` never falls back to `k_ELeaderboardDataRequestGlobalAroundUser` when the local player is not in the top 10, so `MenuTrophies.cpp:325-329` never shows the player's own rank outside the top 10 on Steam.
- **Small fix:** Override `Flush()` in `FSteamStore` (and call it in `~FSteamStore()` before `SteamAPI_Shutdown()`) to run `StoreStats()` when `bUnstored`; guard every `SteamAPICall_t Call = ...; if (Call == k_uAPICallInvalid) { bBusy = false; ...; return; }` before `.Set(...)`.

### M4. `FTrophies::Spoil` is never called in Tower Defense or Road Trip, so F1 rule cheats earn achievements, Barefoot footprints, and Passport days there
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:482, 496, 586`, `Game/Source/WipeoutBuggy/TideBoard.cpp`, `Game/Source/WipeoutBuggy/RoadTrip.cpp`.
- **Severity:** Medium — defeats F1 anti-cheat in two of the four modes.
- **What is wrong:** `FTrophies::Spoil()` is only called from Wipeout (`FTrophyWatch::Watch`) and Races (`FTrophyWatch::RaceEnds`). In Tower Defense (`EMenu::Defense`, `CoversWorld() == true`) `Trophies.cpp:482` actively resets `All.Spoil(false)`, and Road Trip (`ATripGameMode`) has no `FTrophyWatch` at all. Changing F1 rules in either mode never sets `bSpoiled = true`, so F1-cheated Tower Defense and Survival wins earn achievements, Barefoot footprints, and `Passport::DayDone`.
- **How to trigger:** Enter Tower Defense or Survival, toggle F1 rule cheats (e.g. win/free money/damage), win the game -> achievements, Barefoot footprints, and Passport days are awarded.

### M5. Clicking "Play again" during a 3D-model Victory Show without a worn Roof gift leaves the 3D celebration models frozen for the entire next round
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:92, 96-102`.
- **Severity:** Medium — persistent visual artifact across the whole next round (distinct from Find #15's particle freeze after 9 s).
- **What is wrong:** When starting the next game while a 3D Victory Show (`Bandleader`, `Flamingo`, `Crab`, `UFO`, `DiscoBall`) is still playing (`Age < 9.f`), line 92 sets `Age = -1.f`. With no Roof gift worn, line 96 (`if (!Up && Age < 0.f && Worn.IsNone()) return;`) immediately returns *before* `Plays.Begin(); ... Plays.End();` (lines 98–102), so `Plays` never hides the previous frame's 3D celebration props.
- **How to trigger:** Unequip any Roof gift, equip `ShowBandleader`/`ShowFlamingo`/`ShowCrab`/`ShowUFO`/`ShowDiscoBall`, win a round, and click "Play again" within 9 seconds -> the celebration props stay frozen on the map for the whole next round.
- **Small fix:** Track whether `Plays` drew anything on the previous frame (or flush `Plays.Begin(); Plays.End();` once when `Age` transitions from `>= 0.f` to `< 0.f`) before the early return at line 96.

### M6. `Crossing::Settle` reads nonexistent `"Icon"` column from `cars.csv` and `drivers.csv`, so cross-mode unlock toasts always lack icons
- **Where:** `Game/Source/WipeoutBuggy/Crossing.cpp:41-42`, `data/cars.csv:1`, `data/drivers.csv:1`.
- **Severity:** Medium (visible UI polish bug on every Survival-to-Wipeout unlock toast).
- **What is wrong:** `Crossing.cpp:42` passes `R ? R->Text("Icon") : FString()` to `UTrophyDesk::Tell(...)`. Neither `data/cars.csv` nor `data/drivers.csv` has an `Icon` column, so `R->Text("Icon")` always returns empty string and the toast renders with no icon.
- **How to trigger:** Complete any car or driver's Survival ladder and return to menus so `Crossing::Settle()` fires.

### M7. Desktop Race Club `Barefoot` button overlaps `"To the start"` by 178 px during an active cup and overlaps the lock text on locked cups
- **Where:** `Game/Source/WipeoutBuggy/MenuRaceClub.cpp:20, 198, 257, 261, 315`.
- **Severity:** Medium — overlapping clickable buttons on desktop 16:9.
- **What is wrong:** With `Left = 366`, `ListWide = 560`, `At.X = 950`, `In.X = 984`:
  1. When `bWaits && !Run.IsOver()`, `Barefoot::Button` (`line 261`) is placed at `X = 984 + 290 = 1274`, width `300` -> `[1274, 1574]`, while `Go` (`line 198`, `"To the start"`) at `W = 1920` is at `X = 1920 - 30 - 34 - 460 = 1396`, width `460` -> `[1396, 1856]` — overlapping by **178 px** on the same bottom row.
  2. When `!bOpen` (`line 315`), `Barefoot::Button` is still drawn at `[984, 1284]` on the exact same row (`H - 144`) right behind `Menu.Lock` (`X = 1014`) and `"Win a duck in the ... first."` (`X = 1060`).
- **How to trigger:** Open Race Club -> Cups on desktop (1920×1080) with an active cup in progress, or highlight a locked cup.
- **Small fix:** Only show `Barefoot::Button` when `bOpen && (!bWaits || Run.Done == 0)` (or place it above `"Give up"` / `"To the start"` with non-overlapping coordinates; mid-cup toggling after leg 1 is also misleading because `marks.shoes` is already locked in from earlier legs).

### M8. Pressing Enter on read-only status rows or cosmetic actions in the four new F1 pages spoils achievements
- **Where:** `Game/Source/WipeoutBuggy/TunePanel.cpp:311-322`, `Game/Source/WipeoutBuggy/TunePanel.h:136`, `Passport.cpp:113-131`, `PassportGifts.cpp:139-160`, `Barefoot.cpp:87-100`, `RoundOfWeek.cpp:60-73`.
- **Severity:** Medium — silently disables achievements for the current round on harmless F1 inspection.
- **What is wrong:** `UTunePanel::ChangesRules()` (`TunePanel.cpp:311-322`) treats every page not in `Harmless` as rule-changing for any line with `L.Press` unless `.Looks()` was called. None of `"Passport"`, `"Passport gifts"`, `"Barefoot"`, or `"Round of the week"` is in `Harmless`, and their read-only status `P.Action(...)` lines (`"Stamps"`, `"Full pages"`, `"Counting right now"`, `"Played so far"`, `"Gifts you have"`, `"Footprints"`, `"Its towers"`, `"This week so far"`) and cosmetic `"Honk"` / `"Start the show"` actions lack `.Looks()`. Pressing Enter on any of them increments `UTunePanel::RulesTouched` (`TunePanel.h:136`), immediately spoiling `FTrophyWatch` (`Trophies.cpp:495-496`).
- **How to trigger:** During a Wipeout round, open F1 -> Passport, press Enter on `"Stamps"` -> `"Counting right now"` immediately switches to `"nothing, F1 has changed this game's rules"`.
- **Small fix:** Mark read-only status rows and cosmetic `"Honk"` / `"Start the show"` actions with `.Looks()` (or add `"Passport gifts"` to `Harmless` and mark only `"Another gift to pick"` as `.Rules()`).

### M9. `FModeTrophies::MergeTide` merges `DayWins` with `Most` instead of summing across devices
- **Where:** `Game/Source/WipeoutBuggy/ModeTrophies.cpp:54, 224`.
- **Severity:** Medium — loses Tower Defense Daily wins and shells on multi-device play.
- **What is wrong:** `Tide.json` stores `DayWins` as a single counter, and `MergeTide()` merges it with `Most(Mine, Theirs, "DayWins")`. Winning Monday's Game of the Day on Device A (`DayWins = 1`) and Tuesday's on Device B (`DayWins = 1`, before syncing) merges to `max(1, 1) = 1` instead of `2`, losing both a Day Win (toward `TideDays` achievements) and `Tide::ShellsDay` shells in `Shells()` (`ModeTrophies.cpp:54`).

### M10. `AGiftShow::Tick` honks the horn on `Gamepad_DPad_Right` while navigating the Results screen or F1 menu
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:84-88`, `Game/Source/WipeoutBuggy/ButtonBindings.inl:66`, `Game/Source/WipeoutBuggy/MenuScreens.cpp:169`.
- **Severity:** Medium — unwanted horn blasts and inflated `Honks` counter on gamepad menu navigation.
- **What is wrong:** `GiftShow.cpp:86` checks `if (Car && !GetWorld()->IsPaused())` and polls `PC->WasInputKeyJustPressed(K)` directly, bypassing Slate input handling. Because `EMenu::Result` sets `Mood = 0` (`MenuScreens.cpp:169`, keeping the world unpaused) and the F1 menu can be open while unpaused, pressing `Gamepad_DPad_Right` (the default gamepad `EAct::Horn` key) to navigate Results or adjust an F1 slider also honks the horn.
- **Small fix:** Skip polling `EAct::Horn` when any menu (`Menu->IsOpen()`) or F1 (`UTunePanel::IsOpen()`) is open.

### M11. Opening Race of the Day from `Today` steals focus from the Race Club welcome modal and `EMenu::Meet`
- **Where:** `Game/Source/WipeoutBuggy/MenuToday.cpp:118`, `Game/Source/WipeoutBuggy/MenuScreens.cpp:213, 223`, `Game/Source/WipeoutBuggy/MenuRaceClub.cpp:35-43, 639-640`.
- **Severity:** Low — breaks keyboard/gamepad focus on first Race Club visit or pending driver unlock.
- **What is wrong:** `MenuToday.cpp:118` runs `M.Open(EMenu::Races); if (M.ClubPage) M.ClubPage->Show(FRaceClubPage::Daily);`.
  1. On a first Race Club visit, `Open(EMenu::Races)` sets `ClubPage->bWelcome = true` and focuses `"Thanks"` (`MenuRaceClub.cpp:639-640`); `ClubPage->Show(Daily)` immediately calls `Spots.ForgetButtons(); Spots.Focus("Go");` behind the welcome modal.
  2. If a new driver is waiting (`Me().NewDrivers().Num() > 0`), `Open(EMenu::Races)` redirects to `EMenu::Meet` (`MenuScreens.cpp:213`) and focuses `"Take"` (line 223); if `ClubPage` already exists, `ClubPage->Show(Daily)` immediately clears buttons and steals focus to `"Go"` on the `Meet` screen.
- **Small fix:** Guard line 118 with `if (M.Current() == EMenu::Races && M.ClubPage && !M.ClubPage->bWelcome) M.ClubPage->Show(FRaceClubPage::Daily);` (or set `Tab = Daily` without touching focus when `bWelcome` is active).
