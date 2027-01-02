# Second-Pair-of-Eyes Check of `docs/findings/review-887-race-club.md` (PR 887)

**Checked against:** `origin/claude/project-thread-4cjhg6...origin/claude/project-thread-r9ai8x` (review head `acc2555f6`, PR head `596a4e67d`) and surrounding files in the working tree.
**Method:** Read-only code verification (no build or runtime execution).
**Totals across the 24 findings in `review-887-race-club.md`:** **23 CONFIRMED** (4 with fix bugs/caveats: #1, #3, #17, and #20 where the `Flush()` half of the claim and fix is wrong and breaks CI), **1 WRONG** (#21), **0 CAN'T TELL BY READING** — plus **13 issues missed by the review** (3 Critical, 4 High, 4 Medium, 2 Low).

## Summary Table

| # | Finding (from `review-887-race-club.md`) | Verdict | Real Severity | Suggested Fix Assessment |
|---|---|---|---|---|
| 1 | Race Club races never call `FTrophyWatch::RaceEnds` / `RaceEnded` | **CONFIRMED** | High | Partly flawed: `Spoil(false)` runs *before* `Mine->Keep()` on early return (line 100), and losing a 1v1 Duel (`Rivals == 1`) counts as `LastPlace`. |
| 2 | `UProfile::PlayedElsewhere` never populated; cloud sync drops waiting round | **CONFIRMED** | High | Works cleanly. |
| 3 | `FModeTrophies::MergeBook` drops Road Trip `Notes` keys | **CONFIRMED** | High | Incomplete: merging `LadderSteps`/`LadderFull*`/`LadderRules` via `Most()` still double-counts ladder steps into `Totals` across two devices. |
| 4 | `UTrophyDesk` leaks `STrophySign` widgets and stacks duplicates | **CONFIRMED** | High | Works cleanly. |
| 5 | Tower Defense `FTideBoard::Resume()` restores `bBare` after `Begin()` | **CONFIRMED** | High | Works cleanly (`TGuardValue` exists in harness and `tideweb`). |
| 6 | Desktop Race Club Cups: `Barefoot` overlaps `Go` by 178 px at 1920×1080 | **CONFIRMED** | High | Works cleanly. |
| 7 | `AGiftShow::Tick` freezes 3D celebration models and particles when no roof gift is worn | **CONFIRMED** | Medium-High | Works cleanly (minor visual pop because `Fx->Clear()` removes in-flight particles immediately). |
| 8 | `Crossing::Settle` reads nonexistent `"Icon"` column in `cars.csv` / `drivers.csv` | **CONFIRMED** | Medium | Sound direction. |
| 9 | F1 rule changes during Tower Defense or Road Trip never spoil `FTrophies` | **CONFIRMED** | Medium | Sound direction. |
| 10 | `CloudSaves::MergeClub` syncs per-device `"shoes"` mark | **CONFIRMED** | Medium | Works cleanly. |
| 11 | `FModeTrophies::MergeTide` merges `DayWins` with `max` | **CONFIRMED** | Medium | Sound direction. |
| 12 | `FSteamStore` deadlocks `bBusy` on `k_uAPICallInvalid` | **CONFIRMED** | Medium | Works cleanly (verified callers set their in-flight flags before `Post`/`Ask`). |
| 13 | `UProfile::CostOf` counts free `Crossing`-unlocked cars as paid points | **CONFIRMED** | High *(review: Medium)* | Sound direction (note: review cited wrong line numbers `Profile.cpp:315-327`; actual `CostOf` is `Profile.cpp:187-200`). |
| 14 | `MenuPassport.cpp`: clicking owned Horn plays both old & new horns and double-counts `Honks` | **CONFIRMED** | Medium | Works cleanly. |
| 15 | `RaceDirector::DressPlayer`: F1 `Stage == 2` leaves `FRaceClub::bShoes == false` | **CONFIRMED** | Medium | Works cleanly. |
| 16 | Phone title: `Passport` and `Today` overlap mode signs on 16:9 and 4:3 touch screens | **CONFIRMED** | Medium | Sound direction. |
| 17 | `Today` -> Race of the Day steals focus from Race Club welcome modal and `EMenu::Meet` | **CONFIRMED** | Medium | Works and compiles (`bWelcome` is public at `MenuRaceClub.h:54`), though closing welcome still lands on `Cups` instead of `Daily`. |
| 18 | Cosmetic/read-only F1 lines on Passport/Barefoot/RoundOfWeek pages spoil `RulesTouched` | **CONFIRMED** | Medium | Sound direction. |
| 19 | Survival Barefoot requires the switch (contradicts spec and other 3 modes) | **CONFIRMED** | Medium | Sound direction. |
| 20 | `FSteamStore` never overrides `Flush()` and shuts down without `StoreStats()` | **CONFIRMED** *(shutdown only)* | Low | **Suggested `Flush()` fix is WRONG and breaks CI** (`harness/TrophyTests.cpp:768, 779` assert `HandOver`/`Flush()` does *not* call `StoreStats()`). Only `~FSteamStore()` should flush. |
| 21 | `AGiftShow::Tick` honks on `Gamepad_DPad_Right` / `T` on unpaused Results or inside F1 | **WRONG** | None | Unneeded; all three controllers and `FTuneKeys` consume those keys before `Super::InputKey`. |
| 22 | `PhoneTrophies` draws cloud status text unfitted | **CONFIRMED** | Low | Works cleanly. |
| 23 | `UTrophyDesk::Told` not cleared on F1 `"Forget all achievements"` | **CONFIRMED** | Low | Works cleanly. |
| 24 | Stale doc entry and broken doc paths | **CONFIRMED** | Low | Works cleanly. |

---

## Detailed Verdicts on Each Finding

### 1. Race Club races never call `FTrophyWatch::RaceEnds` / `RaceEnded` — **CONFIRMED** (High)
- **Why:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:852` executes `if (bSetup) { EndSetup(); return; }`, returning before lines 865 (`FTrophyWatch::RaceEnds`) and 868 (`FTrophyWatch::RaceEnded`). `Game/Source/WipeoutBuggy/RaceClubDirector.cpp:70-109` (`EndSetup`) never calls either function. Consequently `StyleInRace`, `LastPlaces`, `CartRaces`, all `Race_<Track>` leaderboard scores (`Trophies.cpp:588-595`), and the F1 `Spoil(...)` guard (`Trophies.cpp:586`) never run for Race Club races.
- **Shortest trigger:** Finish any Race Club race (e.g. a Cup race in the Shopping Cart, or finish last, or get 10 style hits). None of `CartRace`, `LastPlace`, `RaceStyle`, or `Race_<Track>` updates.
- **Suggested fix review:** Mostly works, with two bugs to fix before applying:
  1. On line 100 (`if (!bHome && !Me.bGone)`), the diff puts `FTrophies::Get().Spoil(false);` **before** `Mine->Keep();`. Because `Mine->Keep()` triggers `ProfileSaved()` -> `FTrophies::Look()`, clearing `Spoil(false)` first lets F1-spoiled club milestones saved by `FRaceClub::Settle` (e.g. finishing a cup on a DNF) still unlock achievements. Call `Mine->Keep(); FTrophies::Get().Look(); FTrophies::Get().Keep(); FTrophies::Get().Spoil(false);` in that order instead.
  2. `Place == Racers.Num()` is `true` for losing a 1-on-1 Duel (`Setup.Rivals == 1`, `Racers.Num() == 2`), which would grant `LastPlace` ("Finish a race in last place") for losing a 2-car duel. Guard `LastPlace` with `Setup.Rivals > 1` (or `Racers.Num() > 2`) if 1v1 duels should not count.

### 2. `UProfile::PlayedElsewhere` is never populated — **CONFIRMED** (High)
- **Why:** `Profile.h:147` defines `Payouts() const { return Played + EndlessPaid - PlayedElsewhere; }`, `Profile.h:284` initializes `int32 PlayedElsewhere = 0;`, and `CloudSaves.cpp:156-162` defines `FCloudSaves::PlayedElsewhere(const FJsonObject&)`, which sums other devices' `totals.rounds` and `totals.endlessPaid` shares. Zero callers in the repository call `FCloudSaves::PlayedElsewhere`, and `Profile.cpp:275-276` (`UProfile::ReadAll`) never assigns `PlayedElsewhere`. When another device's round merges in, `Played` rises while `PlayedElsewhere` stays `0`, so `Me.Payouts()` no longer matches `finishPayout` in `RoundSave.cpp:279, 290, 292`, discarding the waiting round.
- **Shortest trigger:** Save a mid-round Wipeout checkpoint on Device A, finish 1 round on Device B with cloud saves enabled, return to Device A and sync -> Device A's waiting round is discarded.
- **Suggested fix review:** Adding `PlayedElsewhere = FCloudSaves::PlayedElsewhere(*Raw);` in `Profile.cpp:276` (`ReadAll()`) works cleanly and keeps `Payouts()` invariant across cloud merges without breaking `PayoutPending()`.

### 3. `FModeTrophies::MergeBook` drops Road Trip `Notes` keys — **CONFIRMED** (High)
- **Why:** `ModeTrophies.cpp:313` only merges `Notes` keys matching `N.StartsWith(TEXT("Ladder.")) || bEmpty`. Verified across `Trip*.cpp` that `Notes` also stores:
  - Daily/weekly medals and bests (`TripDaily.cpp:114, 174, 178`),
  - Detour steps (`TripDetours.cpp:44, 131`),
  - Lap records (`TripLaps.cpp:115-117, 194-198, 214-216`),
  - Ladder perk picks (`TripLadders.cpp:80-81`, `Ladder<What>.<Who>`),
  - Ladder baseline counters (`TripLadders.cpp:241, 324`: `LadderSteps`, `LadderFullCars`, `LadderFullDrivers`, `LadderRules`),
  - Packed luggage (`TripDares.cpp:113, 440`: `Luggage.*`) and `Mix.Hand` (`TripDaily.cpp:93, 239`).
- **Shortest trigger:** Have non-empty `RoadTripBook.json` on two devices, earn a Daily/Weekly medal or Detour step or Lap record on Device A, cloud-sync -> missing on Device B.
- **Suggested fix review:** **Partially flawed — leaves a ladder double-counting bug.** Simply merging `LadderSteps`, `LadderFullCars`, `LadderFullDrivers`, and `LadderRules` via `Most()` breaks when Device A advances `Ladder.Buggy` by 2 (`LadderSteps = 2`, `Totals.Ranks = 2`) and Device B advances `Ladder.Van` by 2 (`LadderSteps = 2`, `Totals.Ranks = 2`). After merging, `Totals.Ranks = 4` (via `Shares`), `Ladder.Buggy = 2` and `Ladder.Van = 2` (sum = 4), while `Notes["LadderSteps"] = max(2, 2) = 2`. On the next trip, `TripLadders::End()` (`TripLadders.cpp:241, 324`) computes `Delta = 4 - 2 = 2` and adds +2 *again* to `Totals.Ranks` (inflating it to 6). Those four summary baseline keys must be recomputed from the merged `Ladder.*` entries after merging, not merged with `Most()`. *(Also note: the review missed the even worse Critical bug on lines 314–327 right below line 313 — see Missed #1.)*

### 4. `UTrophyDesk` leaks `STrophySign` viewport widgets and stacks duplicate signs — **CONFIRMED** (High)
- **Why:** `TrophyDesk.cpp:85` calls `View->AddViewportWidgetContent(Board.ToSharedRef(), 12)`. On expiry (`TrophyDesk.cpp:97`), it executes `Sign = FSign(); Board.Reset(); HungIn.Reset();` without calling `View->RemoveViewportWidgetContent(...)`. On the next toast, `Hang()` (`TrophyDesk.cpp:77-87`) sees `Board == nullptr` and `HungIn == nullptr`, so it mounts another `STrophySign` on top of the leaked one. `Deinitialize()` (`TrophyDesk.cpp:65-73`) also never removes `Board`.
- **Shortest trigger:** Trigger two achievement or gift signs on the same map (e.g. F1 `"Show its sign"` twice). Two `STrophySign` widgets remain attached and paint over each other.
- **Suggested fix review:** Works cleanly. Verified `STrophySign::OnPaint` (`TrophyDesk.cpp:31`) immediately returns `Layer` when `!Desk.IsValid() || Desk->Sign.Age < 0.f`, so keeping one `Board` per world and removing it in `Deinitialize()` (and on world change in `Hang()`, which already does `if (Board) View->RemoveViewportWidgetContent(...)` on line 83) eliminates both the leak and stacked painting.

### 5. Tower Defense `FTideBoard::Resume()` restores `bBare` after `Begin()` — **CONFIRMED** (High)
- **Why:** `TideBoard.cpp:219` calls `Begin(...)`, which sets `bBare = Barefoot::bOn && Day < 0;` (`TideBoard.cpp:436`) and populates `Game.Tune.Gifts = Taken(); Game.Tune.Shop = Improved();` (`TideBoard.cpp:437`, which read `bBare` via `TideShelf.cpp:32` and `TideClub.cpp:39`). `ResumeMore()` (`TideBoard.cpp:176`) only runs at line 272 to restore `bBare = Also(TEXT("bare")).Len() > 0;` without re-applying `Game.Tune` or `Game.Full`.
- **Shortest trigger:** Start a Barefoot Tower Defense island, quit to save (`bare=1`), relaunch (`Barefoot::bOn == false`), and click Continue -> game runs with workshop/souvenir bonuses active, yet `Save()` (`TideBoard.cpp:86`) checks `!Taken() && !Improved()` (both `0` because `bBare == true`) and awards an unearned Barefoot footprint.
- **Suggested fix review:** Works cleanly. Verified `TGuardValue` is defined in `harness/engine/Core.h:369` and already used in `harness/tideweb/TideScene.h:245`, so wrapping `Begin(...)` in `TGuardValue<bool> WasBare(Barefoot::bOn, Also(TEXT("bare")).Len() > 0)` compiles in Unreal, harness, and `tideweb`.

### 6. Race Club desktop Cups page: `Barefoot` overlaps `Go` by 178 px at 1920×1080 — **CONFIRMED** (High)
- **Why:** Verified exact coordinates in `MenuRaceClub.cpp:19, 186, 253, 257, 279`:
  - `Left = 366`, `ListWide = 560` -> `At.X = 950`, `In.X = 984`.
  - When `bWaits && !Run.IsOver()`: `Drop` (`line 279`) is at `X = [984, 1254], Y = [H - 144, H - 72]`; `Barefoot` (`line 257`) is at `X = [1274, 1574], Y = [H - 144, H - 72]`; `Go` (`line 186`) is at `X = [1396, 1856], Y = [H - 156, H - 60]`.
  - `Barefoot` and `Go` overlap across `X = [1396, 1574]` (178 px) and `Y = [H - 144, H - 72]` (72 px).
- **Shortest trigger:** On desktop 1920×1080, start any Race Club cup, leave or finish Race 1, and view the Race Club Cups tab.
- **Suggested fix review:** Works cleanly. Placing `Barefoot` at `{ In.X + Room - 300.f, In.Y - 2.f }` with `bNoteUp = false` clears the subtitle at `In.Y + 76` (`In.Y - 2 + 72 = In.Y + 70`, 6 px gap) and matches `MenuRaceClubPhone.cpp:117-119`.

### 7. `AGiftShow::Tick` freezes 3D celebration models and particles when no roof gift is equipped — **CONFIRMED** (Medium-High)
- **Why:** `GiftShow.cpp:92` resets `Age = -1.f` when a new game starts (`Car && !bNow && bWon`), and `DrawShow()` (`GiftShow.cpp:157`) resets `Age = -1.f` after `ShowSeconds`. When no Roof gift is equipped (`!Up && Worn.IsNone()`), line 96 (`if (!Up && Age < 0.f && Worn.IsNone()) return;`) returns before `Plays.Begin()/End()` (leaving spawned celebration meshes visible on "Play again") and before `Fx->Advance(Dt); Fx->Draw();` (freezing in-flight particles permanently in mid-air after expiry or restart).
- **Shortest trigger:** Equip any Victory Show with Roof set to `Nothing`, win a Wipeout round or race, then either click "Play again" immediately or wait past 9 s.
- **Suggested fix review:** Works cleanly (`FName Show` exists in `GiftShow.h:51`, is set in `Celebrate()` line 149, and is not cleared in `DrawShow()` line 157). Minor visual note: calling `Fx->Clear()` on the frame after `ShowSeconds` abruptly pops remaining particles out of existence rather than letting them finish falling; acceptable and eliminates the freeze.

### 8. `Crossing::Settle` reads nonexistent `"Icon"` column from `cars.csv` and `drivers.csv` — **CONFIRMED** (Medium)
- **Why:** `Crossing.cpp:41-42` passes `R ? R->Text("Icon") : FString()` to `UTrophyDesk::Tell(...)`. Verified `data/cars.csv:1` and `data/drivers.csv:1` have no `Icon` column, so `R->Text("Icon")` always returns `""`.
- **Shortest trigger:** Max out any unowned car's or driver's Survival ladder, then return to the menu so `Crossing::Settle` fires -> blank circle in the notification banner.
- **Suggested fix review:** Sound direction (reuse/expose the car/driver picture helper from `MenuPrep.cpp:72-90`).

### 9. F1 rule changes during Tower Defense or Road Trip never spoil `FTrophies` — **CONFIRMED** (Medium)
- **Why:** Verified every `Spoil(` caller in the repository: only `FTrophyWatch::Watch` (`Trophies.cpp:482, 496`) and `FTrophyWatch::RaceEnds` (`Trophies.cpp:586`) call `FTrophies::Spoil`. In Tower Defense, `Round.bQuiet` is `true`, so `Trophies.cpp:482` actively clears `All.Spoil(false)` every frame. Road Trip runs in its own level with `ATripGameMode` / `ATripController` (`RoadTrip.cpp:62-67`) without `SMenuScreens`, so `FTrophyWatch` never runs there at all.
- **Shortest trigger:** Change a rule-affecting F1 setting (e.g. enemy health or tower damage) during Tower Defense or Road Trip and play/win -> play time, daily stamps, barefoot footprints, and mode achievements still count.
- **Suggested fix review:** Sound direction.

### 10. Cloud save `MergeClub` syncs per-device `"shoes"` mark — **CONFIRMED** (Medium)
- **Why:** `RaceClub.cpp:212` initializes `marks["shoes"] = 0` on `BeginCup`, `RaceClub.cpp:363` sets `marks["shoes"] = 1` if any cup leg had `bShoes`, and `RaceClub.cpp:275` requires `!Mark(P, "shoes")` to award `Barefoot::Win("Races", C->Name)`. `CloudSaves.cpp:137` merges every key in `raceClub.marks` (except `count.*`, `daily.place`, `daily.time`) with `Most()`, overwriting Device B's `0` with Device A's `1`.
- **Shortest trigger:** Drive a cup race with garage upgrades on Device A (`shoes = 1`), start a Barefoot cup on Device B (`shoes = 0`), cloud-sync before finishing on Device B, then win the cup -> no Barefoot footprint.
- **Suggested fix review:** Works cleanly (`&& N != TEXT("shoes")` on `CloudSaves.cpp:137`).

### 11. `FModeTrophies::MergeTide` merges `DayWins` with `max` — **CONFIRMED** (Medium)
- **Why:** `ModeTrophies.cpp:224` merges `DayWins` via `Most(Mine, Theirs, "DayWins")`. `ModeTrophies.cpp:54` computes workshop shells from `DayWins * Tide::ShellsDay`, and `ModeTrophies.cpp:85` feeds `DayWins` into `TideDays` (`DayWeek` achievement).
- **Shortest trigger:** Win Tower Defense's Game of the Day on Monday on Device A (`DayWins = 1`) and on Tuesday on Device B (`DayWins = 1`) offline, then sync -> merged `DayWins` stays `1` instead of `2`.
- **Suggested fix review:** Sound direction (per-device shares or stored set of won day indices).

### 12. `FSteamStore` permanently deadlocks `bBusy` if a Steam leaderboard call returns `k_uAPICallInvalid` — **CONFIRMED** (Medium)
- **Why:** `StoreSteam.cpp:73, 85` sets `bBusy = true`, then `Find` (`line 114`), `Post` (`line 78`), and `Ask` (`line 90`) pass the returned `SteamAPICall_t` straight into `CCallResult::Set(...)` without checking for `k_uAPICallInvalid` (`0`). When Steam returns `0`, `CCallResult` never invokes the callback, leaving `bBusy == true` (and `UTrophyDesk::bOnItsWay == true`) for the rest of the session.
- **Shortest trigger:** Call `Post` or `Ask` in a Steam build when Steam is disconnected / returns `k_uAPICallInvalid`.
- **Suggested fix review:** Works cleanly. Verified both callers (`TrophyDesk.cpp:178-180` sets `bOnItsWay = true` before `Store.Post`, and `MenuTrophies.cpp:312-319` sets `BoardState = 1` before `Store.Ask`), so invoking `Done(false)` / `Done(false, {})` synchronously on `k_uAPICallInvalid` properly clears caller state.

### 13. `UProfile::CostOf` counts free `Crossing`-unlocked cars as paid garage points — **CONFIRMED** (High; review rated Medium)
- **Why:** `UProfile::CostOf` is at `Profile.cpp:187-200` *(note: the review cited `Profile.cpp:315-327`, which is `FilterTowers`/`TowersFor`)*. It sums `PriceOf(Car)` for every non-secret car in `unlocked.cars`. `Crossing::Settle` (`Crossing.cpp:39`) unlocks Survival top-ladder cars into `UProfile` for 0 garage points. Each device that settles the car adds `PriceOf(Car)` to its own `shares[Device].points` gross total (`CloudSaves.cpp:112`), so after sync `ShareOf(Gross) - CostOf` creates phantom spendable Wipeout points equal to the full price of every crossed car (up to ~37,100 free points across buyable cars).
- **Shortest trigger:** Max a buyable car's Survival ladder on Device A, sync Survival to Device B so both devices run `Crossing::Settle` and save, then sync Profiles -> Wipeout `points` increases by `PriceOf(Car)`.
- **Suggested fix review:** Sound direction.

### 14. `MenuPassport.cpp`: clicking an owned Horn plays both old and new horns and double-counts `Honks` — **CONFIRMED** (Medium)
- **Why:** In `MenuPassport.cpp:256-259`, when `GiftTab == EGift::Horn` and `bHas == true`, line 256 calls `PassportGifts::Honk(World(), nullptr)` (playing the *previous* horn and adding +1 to `Honks`), line 258 switches to the clicked horn, and line 259 immediately calls `PassportGifts::Honk(World())` (playing the *new* horn simultaneously and adding a second +1 to `Honks`).
- **Shortest trigger:** Open `Title -> Passport -> Horns` and click any owned horn or `"The usual horn"`.
- **Suggested fix review:** Works cleanly.

### 15. `RaceDirector::DressPlayer`: F1 "Finished car" (`Stage == 2`) leaves `FRaceClub::bShoes == false` — **CONFIRMED** (Medium)
- **Why:** `RaceDirector.cpp:309-314`: when `Stage == 2` (`Panel->PickedCar() == 2`), `bGarage` is `false`, so `Bought` is empty and `FRaceClub::bShoes` stays `false` even though `RaceLevels = FCarModel::Levels(2)` gives a maxed-out car. `RaceClub.cpp:363` never sets `marks["shoes"] = 1`, and `TakePrize` (`RaceClub.cpp:275`, invoked later in menus where `IsSpoiled()` is `false`) awards `Barefoot::Win("Races", C->Name)`.
- **Shortest trigger:** Select F1 `"Finished car"`, win any non-Beach Race Club Cup -> earns Races Barefoot footprint.
- **Suggested fix review:** `FRaceClub::bShoes = !bGarage && Stage > 0;` works cleanly (`Stage == 0` stays `false`, `Stage == 2` sets `true`, and `bShoes` is only consumed inside `ERaceFor::Cup`).

### 16. Phone title screen: `Passport` and `Today` overlap mode signs on 16:9 and 4:3 touch screens — **CONFIRMED** (Medium)
- **Why:** Verified `PhoneSheet(800, 1300)` (`MenuPhone.cpp:25-34, 45`) and `FMenuWay::Signs(*this, P, 644, 292, 440, 132)` (`MenuPhone.cpp:151`, `MenuWay.cpp:144-174`):
  - The 3 mode signs occupy `X = [644, 1084]`, `Y = [292, 674]`.
  - On 16:9 (`W = 1422.2, H = 800`): `Passport` (`MenuPhone.cpp:164`) sits at `X = [994.2, 1194.2], Y = [450, 534]` and `Today` (`line 165`) sits at `X = [994.2, 1194.2], Y = [550, 634]` — both overlapping the mode signs by **89.8 px**.
  - On 4:3 (`W = 1300, H = 975`): `Passport` sits at `X = [872, 1072], Y = [625, 709]`, overlapping card #3 (`Y = [556, 674]`) by **200 px** in X and **49 px** in Y.
- **Shortest trigger:** Launch with `-faketouches` at 16:9 or 4:3 and view the Title screen.
- **Suggested fix review:** Sound direction.

### 17. Opening Race of the Day from `Today` steals focus from the Race Club welcome modal (and `EMenu::Meet`) — **CONFIRMED** (Medium)
- **Why:**
  - Case 1 (`!Mark("met")`): `MenuToday.cpp:118` calls `M.Open(EMenu::Races)`, which calls `OpenRaceClub()` (`MenuScreens.cpp:231` -> `MenuRaceClub.cpp:639-640`), setting `bWelcome = true` and focusing `"Thanks"`. Immediately afterward, `MenuToday.cpp:118` calls `M.ClubPage->Show(FRaceClubPage::Daily)` (`MenuRaceClub.cpp:25, 30`), which wipes `"Thanks"` and focuses `"Go"`. Worse than the review noted: because `Paint()` (`MenuRaceClub.cpp:174, 178`) paints `PaintDaily` (registering `"Go"`) before `PaintWelcome`, pressing Enter/A while the welcome overlay is open **activates `"Go"` behind the modal and starts the Race of the Day without dismissing the welcome modal**.
  - Case 2 (`Me().NewDrivers().Num() > 0` with existing `ClubPage`): `M.Open(EMenu::Races)` redirects to `EMenu::Meet` (`MenuScreens.cpp:213, 223`, focusing `"Take"`), then `MenuToday.cpp:118` still calls `M.ClubPage->Show(Daily)`, wiping `"Take"` focus.
- **Shortest trigger:** On a fresh profile, open `Title -> Today` and select Race of the Day.
- **Suggested fix review:** Compiles (`bWelcome` is public at `MenuRaceClub.h:54`) and prevents focus theft/click-through in both cases. Minor UX leftover: after closing the welcome modal, `Welcomed()` (`MenuRaceClub.cpp:596`) always calls `Show(Cups)`, so a first-time visitor arriving from `Today` still lands on `Cups` rather than `Daily` unless the desired tab is remembered.

### 18. Cosmetic and read-only F1 lines on Passport / Barefoot / Round of the Week pages spoil `RulesTouched` — **CONFIRMED** (Medium)
- **Why:** `TunePanel.cpp:318-321` omits `"Passport"`, `"Passport gifts"`, `"Barefoot"`, and `"Round of the week"` from `Harmless`. `TunePanel.cpp:313` returns `true` for every `P.Action(...)` (even no-op read-only status rows using `[] {}` because `bool(L.Press)` is `true`), and `TunePanel.cpp:543, 763` calls `Tell(L)` on press, incrementing `UTunePanel::RulesTouched` (`TunePanel.h:136`). Verified all cited lines in `Passport.cpp:117-128`, `PassportGifts.cpp:144, 157-158`, `Barefoot.cpp:93`, and `RoundOfWeek.cpp:66-72`.
- **Shortest trigger:** During a Wipeout round, open F1 -> `Passport gifts` -> press Enter on `"Honk"` or `"Gifts you have"` -> `RulesTouched` increments and achievements/passport/barefoot are spoiled for the round.
- **Suggested fix review:** Sound direction (mark read-only status rows and pure cosmetic actions `.Looks()`).

### 19. Survival does not award a Barefoot footprint unless the Barefoot switch was flipped — **CONFIRMED** (Medium)
- **Why:** `TripDares.cpp:325-330` returns early on line 326 (`if (!D || bPaid) return;`) whenever `Mine` is `NAME_None` (an ordinary trip without the Barefoot switch), only calling `Barefoot::Win("Survival", ...)` inside `else if (Mine == Bare)` on line 328. This contradicts `Barefoot.h:10` and `docs/four-modes.md:88` as well as Wipeout (`Trophies.cpp:551`), Tower Defense (`TideBoard.cpp:86`), and Races (`RaceClub.cpp:275`).
- **Shortest trigger:** On a fresh Survival save (nothing bought), win CoastRoad on Medium with the Barefoot switch OFF -> no footprint awarded.
- **Suggested fix review:** Sound direction (also verify no luggage/detour/daily dare is active when checking an un-switched ordinary win).

### 20. `FSteamStore` never overrides `Flush()` and shuts down without calling `StoreStats()` — **CONFIRMED (shutdown only; `Flush()` claim and suggested fix are WRONG)** (Low)
- **Why:**
  - **Shutdown part (CONFIRMED):** `StoreSteam.cpp:34` defines `~FSteamStore() { SteamAPI_Shutdown(); }` without calling `StoreStats()` when `bUnstored` is `true`. Because `UTrophyDesk::Deinitialize()` (`TrophyDesk.cpp:70`) calls `HandOver(Store)` right before exit with no subsequent `Store.Tick()`, pending achievements/stats from shutdown are not flushed until the next launch.
  - **`Flush()` part (WRONG):** `StoreSteam.cpp:46-47` deliberately throttles `StoreStats()` to every 120 seconds for progress stats (while sending earned achievements on the next `Tick` via `bUrgent`). `UTrophyDesk::HandOver()` (`TrophyDesk.cpp:165`) calls `Store.Flush()` every 0.5 s whenever any stat crosses a 5% step.
- **Suggested fix review:** **DO NOT apply the suggested `Flush()` override — it breaks CI!** `harness/TrophyTests.cpp:767-768` explicitly asserts `UTrophyDesk::HandOver(*Store); Expect(Valve.Earned.count("WinCoast") && !Valve.Stores, "handed over, and nothing is sent yet");` and lines 777–779 assert `"how far it is waits two minutes"` (`Valve.Stores == 1` after `HandOver` + 60 ticks). Overriding `Flush()` to call `StoreStats()` breaks both assertions and violates Steam's rate-limiting guidance. **Only** add `if (bUnstored && SteamUserStats()) SteamUserStats()->StoreStats();` in `~FSteamStore()` before `SteamAPI_Shutdown()`.

### 21. `AGiftShow::Tick` honks on `Gamepad_DPad_Right` / `T` while on the unpaused Results screen or inside F1 — **WRONG** (None)
- **What the review missed:** Although `EMenu::Result` does leave the world unpaused (`MenuScreens.cpp:169, 174`: `Mood == 0`), **`PC->WasInputKeyJustPressed(K)` (`GiftShow.cpp:88`) only sees keys that reach `APlayerController::InputKey` -> `UPlayerInput`**:
  1. **Wipeout Results screen (`RoundController.cpp:356-362`):** When `Menus->IsOpen()` (including `EMenu::Result`), `ARoundController::InputKey` passes the key to `Menus->Press(...)` and executes `return Args.Key.IsAxis1D() || Args.Key.IsAxis2D() ? Super::InputKey(Args) : true;`. For all non-axis keys (`Gamepad_DPad_Right`, `T`, etc.), `Super::InputKey` is **never called**, so `PC->WasInputKeyJustPressed(K)` is always `false`.
  2. **Race Results (`RaceController.cpp:289-301`) and Road Trip pages (`TripController.cpp:64-76`):** Both likewise return `true` without calling `Super::InputKey(Args)` for all non-axis keys whenever a modal/page is open.
  3. **F1 menu (`TunePanel.cpp:39-71`):** `FTuneKeys : public IInputProcessor` intercepts `Gamepad_DPad_Right` in `HandleKeyDownEvent` (`TunePanel.cpp:60, 64` -> `return true;`) and search typing (`line 69` -> `return true;`) before Slate forwards input to the viewport/PlayerController, so `PC->WasInputKeyJustPressed(Gamepad_DPad_Right)` is `false` while navigating F1. *(Plain keyboard `T` outside F1 search passes through by design, just like `W A S D` per `TunePanel.cpp:38` so the player can drive and test live F1 tweaks.)*
- **Suggested fix review:** Unneeded (and suppressing `T` while F1 is open would actually prevent testing live horn loudness/animation tweaks from F1).

### 22. `PhoneTrophies` draws cloud status text unfitted — **CONFIRMED** (Low)
- **Why:** `MenuTrophies.cpp:170` calls plain `P.Text(FCloudSaves::Get().Says(), { X0 + Many + 40.f, Y0 - 46 }, EFont::Bold, 25, Cream);` whereas desktop (`MenuTrophies.cpp:224`) uses `Fitted(...)`. Long notices (such as the newer-version notice) overflow past the right edge on phone sheets.
- **Shortest trigger:** Open `Title -> Achievements` on a phone when `FCloudSaves::Get().Says()` holds a long notice.
- **Suggested fix review:** Works cleanly (`Many` is the width returned by `P.Text` on line 169, so `Wide - Many - 44.f` leaves a 4 px right margin).

### 23. `UTrophyDesk::Told` is not cleared on F1 `"Forget all achievements"` — **CONFIRMED** (Low)
- **Why:** `TrophyPage.cpp:59-60` calls `FStores::Get().Forget(); FTrophies::Get().ForgetAll();` without clearing `UTrophyDesk::Told`. `TrophyDesk.cpp:160-161` compares `Step != Was`, skipping `Store.Progress(...)` for any stat that returns to the same 5% step before restart.
- **Shortest trigger:** Advance a counted achievement while connected to a store, trigger F1 `"Forget all achievements, in the store too"`, and re-earn the same step without restarting.
- **Suggested fix review:** Works cleanly.

### 24. Stale doc merge entry and broken doc paths — **CONFIRMED** (Low)
- **Why:** Verified verbatim:
  - `docs/decisions.md:540-541` still lists `Progress across the modes` under `## Still open` despite `docs/decisions.md:13-17` recording the decision.
  - `StoreSteam.cpp:102` and `harness/TrophyTests.cpp:802` reference nonexistent `stores/steam/cloud.md`, and `StoreApple.cpp:2` references nonexistent `stores/apple/README.md` (both live in `stores/README.md`).
  - `Barefoot.h:10` says `"On Easy and on Beach Day there are none"` without mentioning Tower Defense requires Hard or Storm (`Level >= 2`, `TideBoard.cpp:86`).
- **Suggested fix review:** Trivial doc cleanups.

---

## What the Review Missed (Worst First)

### M1. [Critical] `FModeTrophies::MergeBook` reads Road Trip `Done` and `Tricks` as JSON arrays instead of JSON objects — loses all Road Trip unlocks/dares/challenges on every cloud sync
- **Where:** `Game/Source/WipeoutBuggy/ModeTrophies.cpp:314-327` (compared with `TripBook.cpp:154-163, 197, 212` and `harness/TrophyTests.cpp:643-644`).
- **How bad:** Critical — guaranteed data loss on every real Road Trip cloud sync (the review inspected line 313 for Finding #3 and missed lines 314–327 right below it).
- **Trigger:** Complete any Road Trip dare, route unlock, card unlock, challenge, or evolved trick on Device A, then cloud-sync to Device B. `FTripBook::Text()` (`TripBook.cpp:154-163, 197`) writes `Done` and `Tricks` as **JSON objects** (`{"Name": 1, ...}`), and `FTripBook::Read()` reads them as objects. `MergeBook()` (`ModeTrophies.cpp:317`) calls `Theirs.TryGetArrayField(Part, List)`, which always returns `false` on real saves, dropping all `Done` and `Tricks` entries. (`BookOfTwo()` in `harness/TrophyTests.cpp:643-644` masked the bug by hand-writing `"Done":["First","Mine"]` as an array.)
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/ModeTrophies.cpp
+++ b/Game/Source/WipeoutBuggy/ModeTrophies.cpp
@@ -314,16 +314,11 @@ bool FModeTrophies::MergeBook(FJsonObject& Mine, const FJsonObject& Theirs, cons
 	for (const TCHAR* Part : { TEXT("Done"), TEXT("Tricks") })
 	{
-		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
-		if (!Theirs.TryGetArrayField(Part, List)) continue;
-		const TArray<TSharedPtr<FJsonValue>> From = *List;
-		TArray<TSharedPtr<FJsonValue>> All;
-		if (Mine.TryGetArrayField(Part, List)) All = *List;
-		TSet<FString> Has;
-		FString S;
-		for (const TSharedPtr<FJsonValue>& V : All) if (V && V->TryGetString(S)) Has.Add(S);
-		const int32 Before = All.Num();
-		for (const TSharedPtr<FJsonValue>& V : From) if (V && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE && !Has.Contains(S)) { Has.Add(S); All.Add(MakeShared<FJsonValueString>(S)); }
-		if (All.Num() != Before) { Mine.SetArrayField(Part, All); Did(true); }
+		if (const FObj From = At(Theirs, Part))
+		{
+			const TSharedRef<FJsonObject> Into = Open(Mine, Part);
+			for (const FString& N : Keys(*From)) Did(Most(*Into, *From, N));
+		}
 	}
```

### M2. [Critical] Missing, reset, or rolled-back mode save permanently locks `bAll` achievements via unclamped `Given`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:348-356` (`ProfileSaved`), `376` (`Now`), `435` (`ForgetAll`).
- **How bad:** Critical — permanently makes every `bAll` achievement (`CarsAll`, `DriversAll`, `StarsAll`, `TideAll`, `RoutesAll`, `DaresAll`, etc.) unobtainable when a mode save is lost, reset, or rolled back while `Given` is non-zero.
- **Trigger:** Have non-zero `Given` in `Trophies.json` (e.g., via F1 `Forget all achievements`, which sets `Given = Numbers.Has` for all 4 modes on line 435), then delete/reset `RoadTripBook.json` or `Tide.json` (or `Profile.json` before launch). `ProfileSaved()` only shrinks `Given` for Wipeout stats and only when `bAsked == true`; `Given` is never clamped on startup or for Tower Defense / Road Trip, so `Numbers.Has - Given` can never reach `Totals`.
- **Suggested fix:** Clamp `Given` down to `Numbers.Has` inside `FTrophies::Ask()` after all providers run:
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

### M3. [Critical] `StoreApple.cpp` calls `presentViewController:` off the main thread (iOS crash) and exceeds iCloud KVS's 64 KB per-key limit
- **Where:** `Game/Source/WipeoutBuggy/StoreApple.cpp:33-40, 145`.
- **How bad:** Critical on iOS — UIKit main-thread crash/assertion on Game Center sign-in, and silent iCloud save drop above 64 KB.
- **Trigger:**
  1. Launch on iOS with `GameCenter=1` when not signed in: GameKit calls `authenticateHandler` on a background thread, and line 38 calls `[[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet ...]` directly without `dispatch_async(dispatch_get_main_queue(), ...)`.
  2. Sync a mature multi-mode save whose JSON letter exceeds 65,536 UTF-8 bytes: line 145 checks `Text.Len() > 200000`, but Apple's `NSUbiquitousKeyValueStore` enforces a hard **64 KB (`65536` UTF-8 bytes) per-key limit** (silently dropping larger values while `PutLetter` returns `true`).
- **Suggested fix:** Dispatch `presentViewController:` to `dispatch_get_main_queue()`, and check `[Value lengthOfBytesUsingEncoding:NSUTF8StringEncoding] > 65536` in `PutLetter`.

### M4. [High] `CloudSaves::Join` leaks old-era `RoadTrip` and `TowerDefense` saves across a "Start Fresh" era boundary
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:364, 388` (`Join`).
- **How bad:** High — breaks "Start Fresh" across devices and resurrects old crossed cars, drivers, and Gnorman into a fresh Wipeout save.
- **Trigger:** Play Survival/Tower Defense on Devices A and B (Era 1). On Device A, choose Start Fresh (Era 2) and sync. Line 388 merges `modes` without checking `if (bSameEra)` (unlike `Profile`, `hats`, and `met` on lines 377–380), pulling Device B's Era 1 Survival/TD progress into Device A, where `Crossing::Settle()` unlocks those old rewards right back into Wipeout. Additionally, `IsEmpty(*Profile)` (`CloudSaves.cpp:164, 364`) ignores Survival/TD saves, silently jumping a TD/Survival-only device to Era 2 without prompting.
- **Suggested fix:** Gate `CloudSaves.cpp:388` on `if (bSameEra)` (or track per-mode eras) and check mode emptiness alongside `IsEmpty(*Profile)`.

### M5. [High] Cloud sync ignores `modes`, `trophies`, `hats`, `met`, and `times` for `bAny` (skipping `FTrophies::Look`/`Keep`), and drops Tower Defense sync when `FTideBoard::Live` is open
- **Where:** `Game/Source/WipeoutBuggy/CloudSaves.cpp:333, 379-389`, `Profile.cpp:170-185`, `ModeTrophies.cpp:173`.
- **How bad:** High — syncing a device that only played Tower Defense, Road Trip, or earned achievements skips `FTrophies::Look()`/`Keep()` and reports "Nothing new"; if Tower Defense is open when `Join` runs, `ReadTide` silently skips merging while `SeenNews` has already advanced (`CloudSaves.cpp:333`), missing that update until restart or another cloud event.
- **Trigger:** Play only Tower Defense or Road Trip on Device B and sync to Device A (whose Wipeout `Profile` is unchanged) -> `TakeInCloud()` returns `false` early without calling `FTrophies::Look()` or `Keep()`.
- **Suggested fix:** Have `Mode.Read()` and `FTrophies::TakeIn()` return `bool`, trigger `FTrophies::Look()` and `Keep()` whenever any of them changed, and keep a pending flag whenever `ReadTide` defers due to `FTideBoard::Live != nullptr`.

### M6. [High] Passport Victory Shows (`AGiftShow`) never play when winning Survival (`ARoadTrip`)
- **Where:** `Game/Source/WipeoutBuggy/GiftShow.cpp:74` (compared with `TripHunt.cpp:362`).
- **How bad:** High — an entire category of Passport gifts ("After a win") is completely dead in Survival.
- **Trigger:** Equip any Victory Show gift and win a Survival trip (20 min + 6 bosses). `AGiftShow::HasWon()` checks `It->GetPhase() == ERoundPhase::Won`, but `ARoadTrip` sets `bWonTrip = bAtFinish = true` (`TripHunt.cpp:362`) while leaving `Phase == ERoundPhase::Fighting`.
- **Suggested fix:** Check `if (const ARoadTrip* Trip = Cast<ARoadTrip>(*It)) return Trip->HasSetup() && !Trip->bQuiet && Trip->bWonTrip;` in `GiftShow.cpp:74`.

### M7. [High] `Footprints` total is under-counted after cloud sync across devices
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:284` (`TakeIn`), `Barefoot.cpp:17, 23`.
- **How bad:** High — `Bests["Footprints"]` lags behind the true count of distinct `Foot_*` entries merged from multiple devices.
- **Trigger:** Earn 5 Barefoot footprints on Device A and 5 *different* footprints on Device B, then sync -> both devices hold 10 `Foot_*` entries (`Barefoot::Count() == 10`), but `Bests["Footprints"]` stays `max(5, 5) = 5`.
- **Suggested fix:** After merging `Bests` in `Trophies.cpp:284`, recompute `const int32 Feet = BestsLike(TEXT("Foot_")); if (Feet > Bests.FindRef("Footprints")) { Bests.Add("Footprints", Feet); bDirty = true; }`.

### M8. [Medium] `HornBoo` uses `Ghost_Boo` (wrong case) and `FName` case-aliasing breaks case-sensitive sound loading
- **Where:** `data/passport_gifts.csv:27` (`HornBoo`), `Game/Source/WipeoutBuggy/PassportGifts.cpp:129, 135`, `WeaponGhostCars.cpp:394`.
- **How bad:** Medium — `HornBoo` plays silently on case-sensitive filesystems / cooked paks (iOS/Linux).
- **Trigger:** Honk or preview `HornBoo` in a cooked iOS/Linux build. The audio assets are lowercase `ghost_boo_01`..`ghost_boo_07` (used as lowercase in `WeaponGhostCars.cpp:326, 347` and `TideSound.cpp:39-40`), but `passport_gifts.csv:27` specifies `Ghost_Boo`. Because `FPassportGift::Piece` is an `FName` and `WeaponGhostCars.cpp:394` registers `"Ghost_Boo"` in the global `FName` table, `G->Piece.ToString()` returns `"Ghost_Boo"` even if the CSV is lowercased.
- **Suggested fix:** Use `G->Piece.ToString().ToLower()` in `PassportGifts.cpp:129` and change `Ghost_Boo` to `ghost_boo` in `data/passport_gifts.csv:27`.

### M9. [Medium] `FModeTrophies` cloud money math uses live F1 `TripSettings::Prices`, and `CloudSaves::Merge` can decrease Race Club `count.trophies`
- **Where:** `Game/Source/WipeoutBuggy/ModeTrophies.cpp:124`; `Game/Source/WipeoutBuggy/CloudSaves.cpp:272` vs `RaceClub.cpp:273`.
- **How bad:** Medium — F1 price multiplier corrupts synced Road Trip `Money`, and cloud sync disagrees with `RaceClub::TakePrize` on `count.trophies`.
- **Trigger:**
  1. Cloud-sync Road Trip while F1 `TripSettings::Prices != 1.f`: `Spent(B)` (`ModeTrophies.cpp:124`) multiplies owned car prices by live `TripSettings::Prices` instead of base CSV prices.
  2. Upgrade a Race Club cup trophy from Bronze to Gold (`RaceClub.cpp:273` increments `count.trophies` on every tier upgrade), then cloud-sync: `CloudSaves.cpp:272` overwrites `count.trophies` with the count of unique `cup.* > 0` keys, lowering `count.trophies`.
- **Suggested fix:** Remove `TripSettings::Prices` from `ModeTrophies.cpp:124` (or use `Paid` consistently), and align `count.trophies` definition between `RaceClub.cpp:273` and `CloudSaves.cpp:272`.

### M10. [Medium] `RoundOfWeek::Is` loses credit across Sunday→Monday midnight, and `Passport::Watch` banks stale idle `Waiting` time into the next session
- **Where:** `Game/Source/WipeoutBuggy/RoundOfWeek.cpp:40`; `Game/Source/WipeoutBuggy/Passport.cpp:71-81, 91-93`.
- **How bad:** Medium — Sunday-night Round of the Week wins after midnight lose credit, and returning from menus to the same mode banks leftover idle time from the previous game.
- **Trigger:**
  1. Start Round of the Week Sunday 23:50 and finish Monday 00:05: `RoundOfWeek::Is()` (`line 40`) compares against current `Pick()`, returning `false` and losing both `WeekWave` and `Passport::DayDone("Wipeout")`.
  2. Leave a mode idle (building `Waiting` up to 180 s), quit to Title (`Mode_ == NAME_None`, which does not reset `Waiting`/`Before`/`Last`), then start another game in the same mode -> `Progress != Last` immediately banks the old `Waiting` seconds into `PlaySeconds`.
  *(Note: `Passport::ModesPlayed()` at `Passport.cpp:79-80` also starts at `0 of 4` on existing pre-passport saves until each mode is replayed — flag for design intent.)*
- **Suggested fix:** Tag `FRoundSetup` with the week index when Round of the Week starts, and reset `Waiting = 0.f; Last = -1.; Before = NAME_None;` in `Passport::Watch` whenever `Mode_.IsNone()`.

### M11. [Medium] `FTrophies::ProfileSaved` overwrites a better cloud score on missing local `Trophies.json`, and Apple Game Center `Ask()` omits the player's own rank row outside the top 10
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:364`; `Game/Source/WipeoutBuggy/StoreApple.cpp:47-52, 113-120`.
- **How bad:** Medium — loses a better cloud leaderboard score on fresh install, and hides the player's own leaderboard row on iOS when ranked > 10.
- **Trigger:**
  1. On a fresh device (`bFirst == true`), `Cloud.Join()` imports a better leaderboard score before `ProfileSaved()` runs: `Trophies.cpp:364` calls `Scores.Add(B.Name, Old)` unconditionally instead of checking `B.IsBetter(Old, Existing)`.
  2. On iOS Game Center, when ranked > 10, `loadEntriesForPlayerScope:range:NSMakeRange(1, 10)` returns the player's entry in `Own` (not in `Entries`). `StoreApple.cpp:114-120` never appends `Own` to `Rows`, so `MenuTrophies.cpp:325-329` never displays the player's rank on the bottom row. Also `bCloud` (`StoreApple.cpp:52`) is never refreshed on `NSUbiquitousKeyValueStoreAccountChange`.
- **Suggested fix:** Guard `Trophies.cpp:364` with `if (!Scores.Contains(B.Name) || B.IsBetter(Old, Scores[B.Name]))`; in `StoreApple.cpp:120`, append `Own` to `Rows` with `R.bMe = true` if `Own != nil` and not already present.

### M12. [Low] `FTrophies::TakeIn` on higher `Era` leaves `Given` unset, and Race Club mid-cup UI shows `Barefoot` even after `shoes == 1`
- **Where:** `Game/Source/WipeoutBuggy/Trophies.cpp:264-269`; `Game/Source/WipeoutBuggy/MenuRaceClub.cpp:257` & `MenuRaceClubPhone.cpp:119`.
- **How bad:** Low — F1 `ForgetAll()` bounce-back across devices, and misleading UI on an already-upgraded cup in progress.
- **Trigger:**
  1. Device A runs F1 `ForgetAll()` (bumping `Era` and setting `Given = Numbers.Has`). Device B's `TakeIn()` resets `Earned`/`Counts`/`Bests`/`Scores`/`Sent` without setting `Given = Numbers.Has`, so Device B immediately re-earns every save-derived achievement on the next `Look()` and syncs them back to Device A.
  2. Start a Race Club cup with upgrades (`shoes = 1` after Race 1): the Cups screen still displays the interactive `Barefoot` toggle (`"Win like that and you leave a footprint here"`) even though `shoes` is already `1` for this cup run and winning barefoot on remaining legs cannot earn a footprint.

### M13. [Low] Tower Defense horn is hardcoded to `EKeys::N`, and cosmetic Passport VFX/horns draw from global `FMath::RandRange` / `FRandRange`
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:841`; `Game/Source/WipeoutBuggy/GiftShow.cpp:21, 182, 188, 212`; `Game/Source/WipeoutBuggy/PassportGifts.cpp:128`.
- **How bad:** Low — ignores custom `EAct::Horn` bindings and gamepad in Tower Defense, and perturbs global RNG during live rounds when honking or celebrating.
- **Trigger:** Rebind `EAct::Horn` and press it in Tower Defense (ignored; only `N` works); honk or celebrate during a seeded round (advances global RNG stream).
