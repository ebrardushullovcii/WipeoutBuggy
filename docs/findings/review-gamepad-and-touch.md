# Gamepad-only and touch-only review across all four modes

**Commit reviewed:** `f417623b9` (`origin/claude/project-thread-4cjhg6`)
**What was read (all four modes covered; no mode or screen skipped):**
- **Part 1 (Main game, shared menus, HUD, tower building, chests, Endless Swap, Dam Finale, F1 menu) — READ:** `SignKit.h/.cpp`, `Fingers.cpp`, `MenuScreens.h/.cpp`, `MenuPhone.cpp`, `MenuPrep.cpp`, `MenuResults.cpp`, `MenuContinue.cpp`, `MenuBook.cpp`, `MenuDrivers.cpp`, `MenuSettings.cpp`, `MenuTrophies.cpp`, `MenuWay.cpp`, `MenuWayModes.cpp`, `ControlsPage.h`, `FingerSettings.cpp`, `GameSettings.cpp`, `ButtonBindings.inl`, `RoundController.cpp`, `RoundScreens.cpp` (input/touch/gamepad), `RoundPhone.cpp`, `BuildPhone.cpp`, `LootScreen.cpp`, `TouchControls.cpp`, `EndlessScreen.cpp`, `DamFinale.cpp`, `FinaleEnd.cpp`, `FinaleScreen.cpp`, `TunePanel.cpp`, `TuneFinger.cpp`, `TuneView.cpp`.
- **Part 2 (Races & Race Club) — READ:** `MenuRaceClub.cpp`, `MenuRaceClubPhone.cpp`, `MenuRaces.cpp`, `RaceClubScreens.cpp`, `RaceController.cpp`, `RaceScreens.cpp`, `RaceSettings.cpp`, `RaceFlight.cpp`.
- **Part 3 (Tower Defense) — READ:** `MenuTide.cpp`, `TideBoard.cpp`, `TidePaint.cpp`, `TideCard.cpp`, `TideWheel.cpp`, `TideClub.cpp`, `TideIslesPage.cpp`, `TidePages.cpp`, `TideShelf.cpp`, `TideBook.cpp`, `TideCurseShow.cpp`, `TideWeekShow.cpp`, `TideRaceShow.cpp`, `TideRaceWorld.cpp`, `TideMakerShow.cpp`, `TideMaker.cpp`, `MenuTideMaker.cpp`, `TideQuirkShow.cpp`, `TideLegendShow.cpp`, `TideMergeShow.cpp`, `TideTalentShow.cpp`, `TideRankShow.cpp`, `TideAside.cpp`, `TideKeepsake.cpp`, `TideBag.cpp`, `TideCourses.cpp`.
- **Part 4 (Road Trip / Survival) — READ:** `RoadTrip.h`, `TripController.cpp`, `TripScreens.h/.cpp`, `TripStop.cpp`, `TripGarageLook.cpp`, `TripTiles.cpp`, `TripRoutePage.cpp`, `TripDeck.cpp`, `TripReveal.cpp`, `TripHud.cpp`, `TripChoices.cpp`, `TripExtras.cpp`, `TripShop.cpp`, `TripAlbum.cpp`, `TripDares.cpp`, `TripDetours.cpp`, `TripDaily.cpp`, `TripVacation.cpp`, `TripDeals.cpp`, `TripScrapbook.cpp`, `TripSecrets.cpp`, `TripLadders.cpp`, `TripDriverRanks.cpp`, `TripLaps.cpp`, `TripSettings.h`, `CalmScreen.cpp`, `FingerPlay.cpp`, `FingersPage.cpp`.
- **Not read:** 3D visual/mesh/material/audio/AI gameplay code unrelated to menus or player input.
- **Excluded (already reported in earlier reviews on `origin/vm/review-*`, `origin/vm/check-*`, `origin/trip-jobs/4-10-windows-by-reading`):** TD `bCourses` Back/Escape (`review-tide-menus` #4), TD `bBag` hotkey leak (#5), TD Workshop `"Build for N shells"` dead plate (#6), TD prize hover tooltip overlapping minimap (#15), TD hardcoded `"Click"`/`"mouse"` text (`review-all-texts` #2), TD long `ISLE` code clipping (`review-tide-islands` #21), Trip 11th route card overflow (`review-trip-garage-and-saves` #10), Trip mouse wheel scroll to partial last row (#11), Trip Escape on waiting screen / `X` filter `FirstRow` / `Won` screen key group (#18), `PhoneTrophies` cloud text width (`review-886` #19).

---

## Page-by-page table (all four modes)

| Page / Screen | Mode | Gamepad only | Touch only | Why |
| --- | --- | --- | --- | --- |
| Title (`EMenu::Title`) | Shared / Main | OK | OK | D-pad/stick + A/B/Y (Honk) reach all mode signs, Continue/Maps, Garage, Book, Tutorial, Settings, Quit, Credits, Achievements; `PhoneTitle` puts big tap tiles + F1/Achievements/Credits inside `Fingers::Safe()`. (Note: tapping the Road Trip sign leads into an untouchable mode — Finding #1.) |
| Confirm / Ask modal (`Question`) | Shared | OK | OK | Focuses `No`, D-pad steps to `Yes`/`Retry`, B cancels (`bEscCloses` or `No`); touch taps big buttons on `PhoneSheet`. |
| Credits (`Credits`) | Shared | OK | OK | Focuses `CloseCredits`; A or B closes; touch taps `Back`. |
| Map select (`EMenu::Map`) | Main | OK | OK | D-pad/stick walks maps and difficulty rows; Start/Menu goes straight to difficulty; `PhoneMap` has big map tiles, difficulty rows, Compare, Towers, Garage, Back. |
| Compare difficulties (`EMenu::Hard`) | Main | OK (minor) | OK | Left/Right walks Easy/Medium/Hard (`MenuScreens.cpp:339`); Up cannot step to `Back` button, but B goes back. Touch taps any card or `Back`. |
| Pick towers (`EMenu::Towers`) | Main | OK | OK | D-pad/stick toggles towers and focuses `Go`; Start/Menu starts; `PhoneTowers` has big tiles + `Start` + `Back`. |
| Garage — Upgrades (`EMenu::Garage`) | Main / Races | OK | OK | D-pad/stick reaches all 4 parts, tank hat sign, `Change car & driver`, `Done`; LB/RB swaps to Ride; `PhoneGarage` uses whole cards as tap targets. |
| Garage — Car & Driver (`EMenu::Ride`) | Main / Races | OK | OK | D-pad/stick walks drivers, cars, `BuyCar`, `Go`, `Upgrades`; LB/RB swaps to Upgrades; `PhoneRide` shows tapped driver/car info and asks confirmation before buying a car (`BuyCar`). |
| Meet new driver (`EMenu::Meet`) | Main | OK | OK | Focuses `Take`; B activates `Later`; touch taps `Take` or `Later`. |
| All upgrades / Book (`EMenu::Book`) | Shared / Main | OK | OK | D-pad/stick walks tiles and car parts, LB/RB turns tabs, B exits; `PhoneFrame` splits list/detail and supports finger drag scroll + `MoreDown` + `Back`. |
| Achievements & Leaderboards (`EMenu::Trophies`) | Shared | OK | OK | LB/RB turns tabs & pages, D-pad walks leaderboards and `Friends/World`; `PhoneTrophies` uses side tabs + finger drag scroll + `MoreDown`. |
| Settings (`EMenu::Settings` & `SRaceScreens::Settings`) | Shared / Races | **Not OK** | OK | **Gamepad:** cannot clear optional gamepad bindings (`Gate`, `SwapKit`) back to `Auto` because `Heard()` only accepts `EKeys::Delete` (Finding #12). **Touch:** `FFingerSettings` handles sliders, drags, lists, presets, and `Move the buttons` layout editor. |
| Pause (`EMenu::Pause`) | Main | OK | OK | D-pad/stick walks all planks, B/Start resumes; touch uses 2-column `Grid` + `F1 menu` button. |
| Round results (`EMenu::Result`) | Main | OK | OK | Focuses `First`; X/Y/B shortcuts + D-pad/stick work; `PhoneResult` has large right-column action buttons. |
| Driving HUD & controls | Main | OK | OK | Full gamepad driving, camera, trick, items, build, wave, reset; `STouchControls` provides safe-area thumbstick, boost/drift slide-across, items (drag to aim/cancel), trick, build, wave, swap, pause, look-behind, auto-unstuck (`BuggyPawn.cpp:964-987`). |
| Tower building (`SRoundScreens`) | Main | OK | OK | Left stick/D-pad steps towers/pads/cards, right stick pans, LT/RT zooms, LB/RB cycles cards/upgrades, View+X/Y/RB undo/alert/merge, RS sell, LS wallet; touch has tap/drag/pinch-zoom, `BuildPhone` tower sheet & `PhoneAll` bulk auto-upgrade. |
| Chest / Loot picker (`FLootScreen`) | Main | OK | OK | D-pad/stick + A picks cards/merges/full-chest prizes, X rerolls / toggles Always, Y enters Banish, B cancels Banish; `PickFinger` handles taps cleanly inside `Fingers::Safe()` (`PickAt`). |
| Endless Swap (`SEndlessScreen`) | Main | OK | **Not OK** | **Gamepad:** D-pad/stick + A/B/LB/RB/X work across Weapons & Towers tabs. **Touch:** tapping a replacement weapon/effect swaps it immediately on touch-down with no way to preview its description or reactions first, and crowded empty tower squares shrink to 10×10 design px (Finding #10). |
| Dam Finale (`ADamFinale` / `SFinaleScreen`) | Main | OK | **Not OK** | **Gamepad:** stick steers/flips the surfboard ride, A/B skips, D-pad/stick + A picks the 3 postcard buttons. **Touch:** ride cannot be steered or flipped (tapping simulates `Escape`/skip instead), and the Win postcard buttons read `GetMousePosition()` + ignore safe area, leaving touch-only players unable to select buttons or stuck on the postcard (Finding #2). |
| F1 test menu (`UTunePanel`) | Shared (dev) | OK (once open) | OK | Opened via Pause→`F1 menu` or 3-finger hold on touch; `TuneFinger.cpp` provides touch tiles, sliders, flick-scroll, reset, close; gamepad navigates with D-pad/LB/RB/A/B once open (no gamepad open shortcut by design). |
| Race Club — Welcome / Cups / Time Trials / Duels / Daily / Card / Cup Podium (`FMenuRaceClub`) | Races | OK | OK | LB/RB switches tabs, D-pad/stick steps all cards/tracks/buttons, Start/Menu triggers `Go`, B returns to Welcome or Title; `MenuRaceClubPhone` lays out large touch tiles on `PhoneSheet(820, 1480)` with tap-to-select + `Go` and touch-friendly scroll/podium. |
| Race Club — Free Race (`PaintFree`) | Races | OK | **Not OK** (minor) | **Gamepad:** Up/Down steps rows & `Go`, Left/Right changes track/laps/pack/rivals, Start starts race. **Touch:** `bBack` is captured at paint time from the previous frame's `MouseAt.X`, so a fast tap on the left `<` arrow steps forward (+1) instead of backward (-1) (Finding #15). |
| Race driving, flyover, pause, confirm, results & cup standings (`ARaceController` / `SRaceScreens` / `RaceClubScreens`) | Races | OK | OK | Gamepad drives, uses race item/alternate/boost/drift/reset/restart/pause, skips flyover, navigates pause/confirm/results; touch uses `STouchControls` (`EMode::Race`), tap-to-skip flyover (`RaceFlight.cpp`), and full touch support on pause/results/settings (`SRaceScreens::Finger`). |
| Tower Defense — Islands setup (`ShowIslands`) | Tower Defense | OK | OK (small on phone) | D-pad/stick reaches island cards, `ShelfBack`/`ShelfNext`, difficulties, Rules, Events, Workshop, Book, Souvenirs, Maker, Free Play, Start/Continue; touch taps all controls, though TD uses `PhoneSheet(1080, 1920)` (`MenuPhone.cpp:55`) instead of a phone-scaled sheet (Finding #14). |
| Tower Defense — Rules / Twists (`Rules`) | Tower Defense | OK | OK | D-pad/stick + A/B reaches all twist cards and `StartTide`/`Back`; touch taps work. |
| Tower Defense — Events / Today (`ShowEvents`) | Tower Defense | OK | OK | D-pad/stick + A walks the 3 postcards (`EventDay`, `EventBoss`, `EventTrial`) and Start / Extra Large buttons; touch taps postcards to preview then Start. |
| Tower Defense — Workshop (`ShowShop`) | Tower Defense | OK | **Not OK** | **Gamepad:** D-pad/stick highlights a bench card (updating the right-hand tier preview) and A buys; `ShopReset` reachable. **Touch:** tapping any bench card buys the next tier immediately on first tap without letting a touch player preview its 3 tiers first (Finding #13). |
| Tower Defense — Souvenirs (`ShowShelf`) & Almanac (`ShowBook`) | Tower Defense | OK | OK | D-pad/stick + A/B walks souvenirs, book tabs (`Surfers`, `Bosses`, `Towers`, `Merged`, `Heroes`), cards, and `BookBack`/`BookNext`; touch taps all tabs, cards, and paging buttons. |
| Tower Defense — In-game board, tray & tower card (`FTideBoard`, `TidePaint`, `TideCard`, `TideClub`) | Tower Defense | **Not OK** | **Not OK** | **Gamepad:** `MenuScreens.cpp:338` blocks `Spots.Step` during gameplay, so there is no way to trigger **Ascend to Legend**, switch **Hero/Driver** before wave 1, place **Gnorman**, start a **Mini-Race**, use **Free Play** sandbox controls, toggle **Jobs**, zoom, or pick a specific ability (`Unleash`) — AND `Gamepad_DPad_Up` for **Beach Bag** is swallowed before `Defense->Press` (Findings #3, #7, #8). **Touch:** cannot drag-place/preview range rings before building (tap places immediately), future upgrade steps (`Step1..6`, 38×33 px) immediately set auto-buy goals on first tap instead of previewing, and Won Prizes / Active Curses / Special Square bonuses are hover-only (Findings #9, #14). |
| Tower Defense — Prizes, Hero Talents, Bargains/Curses, Beach Bag, Mini-Race Courses overlays | Tower Defense | **Not OK** | OK | **Gamepad:** `MenuScreens.cpp:338` intercepts every D-pad/stick step during `!bSetup && !Game.Finished()`, so focus is **permanently stuck** on the initial card (`Prize1`, `Helper0`, `Course0`): gamepad players can never pick left/right Prizes or Bargains, can **never pick the left Hero Talent** (`Prize0`), can never choose `Helper1..5` in Beach Bag, and cannot pick `Course1..2` (Finding #3). **Touch:** tapping any card works. |
| Tower Defense — Driving "At the wheel" & Island Mini-Races (`TideWheel`, `TideRaceShow`, `TideRaceWorld`) | Tower Defense | **Not OK** | **Not OK** | **Gamepad:** cannot open Mini-Races at all (no binding / no focus on `Race`); during a real-car Mini-Race, `SMenuScreens::AtWheel()` (`TideWheel.cpp:9`) omits `Game.Race.Driving()`, so `Menus->Hold()` is never called (Boost and Drift never work!) and D-pad Up ("Last gate" reset) is swallowed by `MenuScreens.cpp:259` (Finding #4). **Touch:** `STouchControls` is forced `Off` while `Menus->IsOpen()` and `FTideBoard::Drive()` has zero touch input, making both "At the wheel" and Mini-Races 100% unplayable on touch (Finding #5). |
| Tower Defense — Island Maker (`ShowShelf`, `ShowBench`, `ShowShare`, `ShowFriend`) | Tower Defense | **Not OK** | **Not OK** | **Gamepad:** drawing/bending/water/squares/rubber work via `bPen` (`X` / A on Canvas + stick + LB/RB), **except** `NamePlate` (`MakerName` / `MakerBy`) has zero gamepad text input (cannot type a custom island name or `"Made by"` name; Finding #8). **Touch:** `SMenuScreens::Finger` never calls `Press(LeftMouseButton)`, `Moved()` during drags, or `LetGo()`, so **all 5 canvas drawing tools do nothing on touch**; tapping `NamePlate` opens no virtual keyboard and leaves `Typing` stuck open (Finding #6). |
| Tower Defense — End screen (`ShowEnd`, `FTideMaker::Ending`) | Tower Defense | OK | OK | `Game.Finished()` releases `MenuScreens.cpp:338` and focuses `Retry`/`Onward`/`Again`/`ShareWin`; D-pad/stick + A/B and touch taps all work. (During pre-page `Ended < 0` camera pan, `M.Add("Island", ...)` lets touch tap to skip; gamepad can wait ~3.3 s.) |
| Road Trip — Waiting / Continue saved trip (`PaintWaiting`) | Road Trip | OK | **Not OK** | **Gamepad:** focuses `GoOn`, Left/Right steps to `New`, A acts, B returns to Title. **Touch:** `ATripController` has zero `InputTouch` support and `STripHud` is `HitTestInvisible`, soft-locking touch-only players on this screen (Finding #1). |
| Road Trip — Garage: Drive tabs (`Route`, `Car`, `Driver`, `Weapon`, `Badge`, `Dares`, `Today`, `Vacation`) | Road Trip | OK | **Not OK** | **Gamepad:** LB/RB turns across all 16 tabs, D-pad/stick walks every tile/stop and scrolls rows, A picks/buys/starts, X cycles filters (Dares/Luggage/Trophies/Detours, Today/Surprises, Vacation Map/Trips), Y/Start drives off, B leaves. (11th route overflow and `X` filter `FirstRow` already in `review-trip-garage-and-saves` #10, #18.) **Touch:** completely unresponsive — zero touch input, no touch scroll, no safe-area margins, and tile clicks immediately buy/start on first tap (Finding #1). |
| Road Trip — Garage: Grow tabs (`Shop`, `Ranks`, `Leave at home`) | Road Trip | OK | **Not OK** | **Gamepad:** LB/RB, D-pad/stick, X (filter Cars/Drivers/Borrowed/Back seat on `Ranks`; Weapons/Stunts/Souvenirs on `Home`), A (`Take` / double-A confirm on `Give it all back`), Y/Start, B all work. **Touch:** completely unresponsive; no touch input or scroll (Finding #1). |
| Road Trip — Garage: Collect tabs (`Challenges`, `Album`, `Secrets`, `Scrapbook`, `Records`, `Locked` screen) | Road Trip | OK | **Not OK** | **Gamepad:** LB/RB, D-pad/stick (auto-scrolls `Challenges`, `Album`, `Scrapbook`), X (cycles filters), Y/Start, B all work. **Touch:** completely unresponsive; no touch input or scroll (Finding #1). |
| Road Trip — Driving HUD & controls (`ATripController`, `STripHud`, Roadside Deals, Exits, Sights, Jobs) | Road Trip | OK | **Not OK** | **Gamepad:** full driving, boost, drift, car trick, driver special (`EAct::Item1`), camera, watch surfers, look behind, reset (`ABuggyPawn`), calm-screen peek (`Gamepad_DPad_Left`), pause (`B`/`Start`). **Touch:** ZERO touch controls (`ATripController` never creates `STouchControls` and does not override `InputTouch`); driving, tricks, specials, and pausing are 100% impossible (Finding #1). |
| Road Trip — Level-up / Chest / Merge / Boss Rule / Lap Prize cards (`FTripDeck`) | Road Trip | OK (minor) | **Not OK** | **Gamepad:** D-pad/stick Left/Right picks card, A takes, X rerolls, Y banishes, LB holds card — **except** `"Hold it"` (`LB`) is hardcoded outside `ButtonBindings`, so rebinding `Reroll`/`Banish` onto `LB` makes `"Hold it"` unreachable (Finding #11). **Touch:** zero touch tap handler; soft-locks touch players whenever a level-up or chest opens (Finding #1). |
| Road Trip — Pause, Confirm modal, Unlock Reveal, Win (`Won`) & Wrecked (`Wrecked`) | Road Trip | OK | **Not OK** | **Gamepad:** focuses `First` (or `No` on confirm), D-pad/stick steps all buttons, A/B/X/Y shortcuts work, Start resumes from Pause. (`Won` screen key group already in `review-trip-garage-and-saves` #18.) **Touch:** zero touch tap handler — cannot tap any button or dismiss Reveal/Pause/End screens (Finding #1). |
| Road Trip — Settings (`FRaceSettings` opened from Road Trip Pause) | Road Trip | **Not OK** | **Not OK** | **Gamepad:** hides `EAct::Item1` (driver Special) on the Buttons page (`RaceSettings.cpp:70`, Finding #11) and cannot clear optional gamepad bindings (`EKeys::Delete` only, Finding #12). **Touch:** `ATripController` never forwards touch to `Settings.Finger`, `TripHud` only calls desktop `Settings.Paint`, and `Phone.Host.Thumbs` is `nullptr` (Finding #1). |

---

## Detailed findings (worst first)

### 1. [Critical — Touch] Road Trip / Survival has ZERO touch support across every screen and driving — and is exposed on `PhoneTitle`, soft-locking touch-only players

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuPhone.cpp:128` & `Game/Source/WipeoutBuggy/MenuWayModes.cpp:40-43` (places the `"RoadTrip"` door on `PhoneTitle` where touch players can tap straight into it)
  - `Game/Source/WipeoutBuggy/RoadTrip.h:38-59` & `Game/Source/WipeoutBuggy/TripController.cpp:1-137` (`ATripController` does not override `InputTouch`, never spawns/ticks `STouchControls`, and never forwards touch events to `FTripPages` or `FRaceSettings`)
  - `Game/Source/WipeoutBuggy/TripHud.cpp:42-55, 93, 614` (`STripHud` and its `SBox` holder are `EVisibility::HitTestInvisible`, have zero Slate touch/pointer overrides, and use raw `W × H` with no `Fingers::Safe()` safe-area margins)
  - `Game/Source/WipeoutBuggy/TripGarageLook.cpp:245`, `TripTiles.cpp:26`, `TripRoutePage.cpp:98` (tile clicks immediately call `Press(*T, EKeys::Enter)` without a preview tap; long shelves only scroll via wheel or D-pad/stick)
  - `Game/Source/WipeoutBuggy/RaceSettings.cpp:79, 444-451` (`Phone.Host.Thumbs` casts `Owner` only to `ARaceController` -> `nullptr` on `ATripController`, and `TripHud.cpp:94` never calls `Settings.PaintPhone` or `Settings.Finger`)
- **How to trigger:**
  1. Launch the game on touch-only (`Fingers::Used()`).
  2. On the Phone Title screen (`MenuPhone.cpp:128`), tap the **Road Trip / Survival** postcard.
  3. Try to tap **Drive off**, **Back**, any garage tab/tile, or (if a trip starts) try to drive, steer, trigger the car trick / driver special, pause, or pick a level-up card.
- **What goes wrong:**
  1. **Immediate soft-lock on entry:** `ATripController` inherits `APlayerController::InputTouch` unchanged (which does nothing for `STripHud` / `FTripPages`). `ATripController::PlayerTick()` (`TripController.cpp:120-126`) only reads `GetMousePosition`, and `ATripController::InputKey()` (`TripController.cpp:56-77`) only responds to `LeftMouseButton`, keyboard, and gamepad. On touch-only iOS/Android, tapping `"RoadTrip"` on the Title screen drops the player into the Road Trip Garage / Waiting screen where **nothing responds to touch — not even the `Back` button to return to the Title screen**.
  2. **Zero touch driving controls:** Even if a trip were started, `ATripController` never creates or reads `STouchControls` — there is no steering thumbstick, no throttle/brake/boost/drift buttons, no car trick button, no driver special (`EAct::Item1`) button, and no pause button.
  3. **Level-up cards, Pause, Settings, Reveal, and End screens are untouchable:** `FTripDeck`, `FTripPages::Stop`, and `FRaceSettings` inside Road Trip have no touch handler wired from `ATripController`, and none of the Road Trip UI respects `Fingers::Safe()` notch/home-bar insets.
  4. **Touch-hostile garage interactions:** Even once taps are forwarded, garage tile spots (`TripGarageLook.cpp:245`, `TripTiles.cpp:26`) run `Press(*T, EKeys::Enter)` on the first click — immediately buying Shop upgrades or locked cars, starting Dares/Daily trips, leaving cards at home, or ending a Vacation without letting a touch player inspect the right-hand `PaintSide` plate first — and multi-row shelves (`Shop`, `Album`, `Leave at home`, `Challenges`, `Scrapbook`, `Dares`, `Ranks`) have no touch drag-scroll.
- **How bad:** **Critical** — an entire mode advertised right on `PhoneTitle` soft-locks touch-only players on entry and is 100% unplayable without a keyboard/mouse or gamepad.
- **Small fix (sketch):**
  - Short-term safeguard if touch support for Road Trip isn't ready yet: hide `"RoadTrip"` from `MenuWayModes.cpp:40` when `Fingers::Has()` (or show a `"Needs gamepad or keyboard"` note instead of launching into a soft-lock):
    ```diff
    --- a/Game/Source/WipeoutBuggy/MenuWayModes.cpp
    +++ b/Game/Source/WipeoutBuggy/MenuWayModes.cpp
    @@ -37,7 +37,7 @@ namespace MenuWayModes
     		return FTripBook::Get().Total("Trips") > 0.f && FTripBook::Get().IsOpen("Feature", "Daily") && !TripDaily::BestMedal(Day) && TripDaily::Make(Day, D) ? D.Title : FString();
     	}
     
    -	static FMenuWay::FMake Trip({ "RoadTrip", 10, TEXT("way-trip"), [] { return There("RoadTrip"); }, [] { return Driven(); }, [] { return TripWaits(); },
    +	static FMenuWay::FMake Trip({ "RoadTrip", 10, TEXT("way-trip"), [] { return There("RoadTrip") && !Fingers::Has(); }, [] { return Driven(); }, [] { return TripWaits(); },
     		[](SMenuScreens& M) { return FGameModes::Start(M.World(), "RoadTrip"); },
    ```
  - Full fix: override `ATripController::InputTouch` (mirroring `ARoundController` / `ARaceController`), spawn `STouchControls` for driving (with Trick, Special `Item1`, and Pause buttons), add `FTripPages::Finger` with vertical shelf drag-scroll + tap-to-preview / tap-`Take`-to-confirm inside `Fingers::Safe()`, and wire `Settings.Finger` + `Settings.PaintPhone`.

---

### 2. [Critical — Touch] Dam Finale: surfboard ride is unsteerable on touch, and Win postcard buttons can soft-lock touch-only players

- **Where:**
  - `Game/Source/WipeoutBuggy/RoundController.cpp:245-247` and `538`
  - `Game/Source/WipeoutBuggy/FinaleEnd.cpp:163-199` and `398-402`
  - `Game/Source/WipeoutBuggy/FinaleScreen.cpp:24-25, 35-45`
- **How to trigger:**
  1. Beat the Surfer King on **The giant dam** (`Dam`) using touch controls (`Fingers::Used()`).
  2. When the golden-board ride starts (`Now == EFinaleAct::Win`), try to steer left/right or flip in the air with touch.
  3. Reach the final Win postcard (`ResultSeconds() >= .5f`) and try to tap **Endless tide**, **Garage**, or **Main menu**.
- **What goes wrong:**
  1. **Ride unsteerable & taps trigger Skip:** `RoundController.cpp:538` turns `STouchControls` off as soon as `Round->IsOver()` is true. `ADamFinale::RideOn()` (`FinaleEnd.cpp:398-402`) only reads keyboard bindings (`EAct::Left/Right/Go/Brake`, arrow keys) and gamepad sticks (`GetInputAnalogKeyState`). Meanwhile `ARoundController::InputTouch()` (`RoundController.cpp:245-247`) routes every touch during `Round->IsOver()` into simulated `EKeys::LeftMouseButton` + `EKeys::Escape` key presses — so touching the screen to steer instead holds/triggers `CanSkip()` (`FinaleEnd.cpp:163-179`).
  2. **Win postcard buttons unreachable / soft-lock on touch-only:** Once `ResultSeconds() >= .5f`, `ADamFinale::Keys()` (`FinaleEnd.cpp:187-199`) ignores `EKeys::Escape` and only activates buttons if `PC->GetMousePosition(X, Y)` returns true and falls inside `SFinaleScreen::ButtonAt(...)` while `EKeys::LeftMouseButton` is pressed (or `Accept`/`SpaceBar` is pressed). On touch-only iOS, `ARoundController::InputTouch()` consumes the touch (`return true`) without moving the Slate mouse cursor, so `PC->GetMousePosition(X, Y)` either returns `false` or reports a stale cursor position outside the three buttons — leaving the player **unable to tap any of the three buttons** and stuck on the postcard.
  3. **Bottom safe area / home bar overlap:** Even where a simulated mouse position works, `SFinaleScreen` places the three buttons at `ButtonY = 958..1042` out of `1080` (`FinaleScreen.cpp:24-25`) without `Fingers::Safe()`, right over the iPhone home indicator bar.
- **How bad:** **Critical** for touch-only players — breaks the climax ride of the main campaign and can soft-lock the end screen after beating the final boss.
- **Small fix (sketch):**
  - Pass touch events explicitly from `ARoundController::InputTouch` to `ADamFinale::Finger(Type, Pixels)` instead of simulating `LeftMouseButton` + `Escape`:
    - During `ResultSeconds() >= .5f`, hit-test `Pixels` directly against `SFinaleScreen::ButtonAt(Pixels, ViewportSize)` (with `ButtonY` raised above `Fingers::Safe().Bottom`) and call `Press(Over)` on `ETouchType::Ended`.
    - During the ride (`EndT > ClearAt && !ShowsCard()`), drag left/right to set `TouchSlide` and up/down in air to set `TouchSpin`, with a dedicated touch `Skip` tap target in the bottom-right corner inside the safe area.

---

### 3. [Critical — Gamepad] Tower Defense: `MenuScreens.cpp:338` permanently traps gamepad focus on EVERY in-game popup (Prizes, Hero Talents, Bargains/Curses, Beach Bag, Mini-Race Courses)

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuScreens.cpp:259-262, 334-338`
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:558, 855-876`
  - `Game/Source/WipeoutBuggy/TideShelf.cpp:202-212`
  - `Game/Source/WipeoutBuggy/TideCurseShow.cpp:39`
  - `Game/Source/WipeoutBuggy/TideClub.cpp:141`
  - `Game/Source/WipeoutBuggy/TideRaceShow.cpp:115, 156`
- **How to trigger:**
  1. Play any Tower Defense island with only a gamepad.
  2. Trigger any wave prize (`Asks() == EAsk::Prize`), hero level 3/6/9 talent (`Asks() == EAsk::Talent`), endless bargain/curse (`Asks() == EAsk::Bargain`), Beach Bag (`bBag`), or Mini-Race course picker (`bCourses`).
  3. Press D-pad Left/Right/Up/Down or move the Left Stick to select a different card.
- **What goes wrong:**
  - `SMenuScreens::Press()` (`MenuScreens.cpp:259-262`) handles directional keys via `Step(Way)` *before* calling `Defense->Press()`.
  - `SMenuScreens::Step()` (`MenuScreens.cpp:338`) checks:
    ```cpp
    if (Page == EMenu::Defense && Defense && !Defense->bSetup && !Defense->Game.Finished() && !bAsking) { Defense->Step(D); return; }
    ```
  - It **unconditionally returns** without checking whether a modal overlay (`Asks() != EAsk::Nothing`, `bBag`, `bCourses`) is open! `Spots.Step(D)` at line 353 is never reached.
  - Because `TideBoard.cpp:558` focuses `"Prize1"`, a gamepad-only player is **permanently locked onto the middle card** for Prizes and Bargains, and for **Hero Talents** (which only have 2 cards: `Prize0` and `Prize1`, `TideShelf.cpp:202-212`), the player can **NEVER pick the left talent (`Prize0`)**! Likewise, Beach Bag is stuck on `Helper0` (`TideClub.cpp:141`) and Mini-Race courses are stuck on `Course0` (`TideRaceShow.cpp:115`).
  - Pressing A returns `false` from `FTideBoard::Press` (`TideBoard.cpp:859, 866, 875`), which falls through to `MenuScreens.cpp:330` (`Spots.Act()`) and activates the stuck card.
- **How bad:** **Critical** — breaks core Tower Defense progression on gamepad (every Prize, every Endless Bargain, and half of all 54 Hero Talents are unselectable).
- **Small fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/MenuScreens.cpp
  +++ b/Game/Source/WipeoutBuggy/MenuScreens.cpp
  @@ -335,7 +335,7 @@ void SMenuScreens::Step(FVector2f D)
   {
   	if (bListening || bGoing) return;
   	if (Page == EMenu::Defense && Defense && !bAsking && Defense->Makes(*this, D)) return;
  -	if (Page == EMenu::Defense && Defense && !Defense->bSetup && !Defense->Game.Finished() && !bAsking) { Defense->Step(D); return; }
  +	if (Page == EMenu::Defense && Defense && !Defense->bSetup && !Defense->Game.Finished() && !bAsking && Defense->Asks() == FTideBoard::EAsk::Nothing && !Defense->bBag && !Defense->bCourses) { Defense->Step(D); return; }
   	if (Page == EMenu::Hard && !bAsking) { if (D.X != 0.f) StepHard(D.X > 0.f ? 1 : -1); return; }
  ```
  (Also guard `TideBoard.cpp:555` with `&& Asks() == EAsk::Nothing && !bBag && !bCourses && !Game.Race.Driving()` so the left stick doesn't silently drift `Cursor` while navigating overlays or racing.)

---

### 4. [Critical — Gamepad] Tower Defense Island Mini-Races: unreachable by gamepad, and `AtWheel()` omits `Game.Race.Driving()`, breaking Boost, Drift, and Last-Gate Reset in real-car races

- **Where:**
  - `Game/Source/WipeoutBuggy/TideWheel.cpp:9, 27-37, 45-55`
  - `Game/Source/WipeoutBuggy/TideRaceShow.cpp:59-67, 114-115`
  - `Game/Source/WipeoutBuggy/RoundController.cpp:361`
  - `Game/Source/WipeoutBuggy/MenuScreens.cpp:257-262`
  - `Game/Source/WipeoutBuggy/TideRaceWorld.cpp:85, 238-240`
- **How to trigger:**
  1. In Tower Defense with a gamepad, finish enough waves for a Mini-Race banner (`RaceDoor`) to appear between waves. Try to open the race with the gamepad.
  2. Even if entered (e.g., via mouse or F1), drive the real-car Mini-Race (`ATideRace::bRealCar == true`, default) with a gamepad and try to **Boost (A)**, **Drift (B)**, or **Reset to last gate (D-pad Up)**.
- **What goes wrong:**
  1. **Cannot start a Mini-Race on gamepad:** `RaceDoor()` (`TideRaceShow.cpp:114-115`) declares an unused `FKeyName Key{ TEXT("X"), TEXT("LS") };` and registers a `"Race"` button, but `FTideBoard::Press()` has **no gamepad key** that opens `bCourses` or calls `StartRace()`, and `MenuScreens.cpp:338` prevents `Spots.Step` from reaching `"Race"`.
  2. **Boost, Drift, and Last-Gate Reset are completely dead during real-car Mini-Races:** `StartRace()` (`TideRaceShow.cpp:67`) sets `if (!bReal) bWheel = true;`, leaving `bWheel == false` in the real Unreal game (`ATideRace::BeginPlay` sets `RealCar`). Because `SMenuScreens::AtWheel()` (`TideWheel.cpp:9`) checks only `Defense->bWheel`:
     - `ARoundController::InputKey()` (`RoundController.cpp:361`) never calls `Menus->Hold(Args.Key, bDown)`, so `FTideBoard::Pressed` stays empty! `FTideBoard::Drive()` (`TideWheel.cpp:48-55`) reads `Boost` and `Drift` (and keyboard `W/A/S/D`) exclusively from `Pressed`, so **Boost and Drift never work** (and keyboard driving is dead unless `bAutoGas` is on).
     - `SMenuScreens::Press()` (`MenuScreens.cpp:257`) skips `Defense->WheelKey(*this, Raw)`, so `Gamepad_DPad_Up` (default `EAct::Reset`, "Last gate") is caught at `MenuScreens.cpp:259-262` as directional navigation and **never reaches `WheelKey`** (`TideWheel.cpp:34`), making **Reset to last gate impossible on gamepad**.
- **How bad:** **Critical** — Mini-Races cannot be started on gamepad-only, and once started their Boost, Drift, and Reset controls are broken in the real Unreal build.
- **Small fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/TideWheel.cpp
  +++ b/Game/Source/WipeoutBuggy/TideWheel.cpp
  @@ -6,7 +6,7 @@
   #include "SignKit.h"
   #include "TideIslands.h"
   
  -bool SMenuScreens::AtWheel() const { return Page == EMenu::Defense && Defense && Defense->bWheel; }
  +bool SMenuScreens::AtWheel() const { return Page == EMenu::Defense && Defense && (Defense->bWheel || Defense->Game.Race.Driving()); }
   void SMenuScreens::Hold(FKey Key, bool bDown) { if (Defense) Defense->Hold(Key,bDown); }
  ```
  (Plus bind a gamepad button when `Game.Race.Waits()` in `FTideBoard::Press()` — or let the gamepad step onto HUD buttons — and show the matching key hint on `RaceDoor`.)

---

### 5. [Critical — Touch] Tower Defense "At the wheel" (hero driving) and Island Mini-Races are 100% unplayable on touch-only

- **Where:**
  - `Game/Source/WipeoutBuggy/RoundController.cpp:516, 538`
  - `Game/Source/WipeoutBuggy/TideWheel.cpp:45-72`
  - `Game/Source/WipeoutBuggy/TideRaceShow.cpp:272`
- **How to trigger:**
  1. Start any Tower Defense island on touch (`Fingers::Used()`).
  2. Tap the **Drive** button (`WheelButton`, `TideWheel.cpp:71`) OR tap a **Race** banner (`RaceDoor`) and pick a course (`RaceCards`).
  3. Try to steer, accelerate, brake, boost, drift, reset, or fire hero tricks with touch.
- **What goes wrong:**
  - Tower Defense runs inside `EMenu::Defense`, where `Menus->IsOpen()` is `true`. `ARoundController::PlayerTick()` (`RoundController.cpp:538`) forces `STouchControls` to `EMode::Off` whenever `Menus->IsOpen()`.
  - `FTideBoard::Drive()` (`TideWheel.cpp:45-66`) reads only `Pressed` (keyboard/gamepad) and `GetInputAnalogKeyState` (gamepad sticks/triggers). There is **zero touch driving input**.
  - On touch, the `"Drive"` button and `"Race"` door are still shown and tappable, dropping the player into an undrivable car (only able to tap `"Build"` or `"Stop"` to exit).
- **How bad:** **Critical** for touch-only players — two headline features of Tower Defense (hero driving and between-wave Mini-Races, which award Backwash/XP/zap gates/hurry/boost) are unusable.
- **Small fix (sketch):**
  - Enable `STouchControls` (`EMode::Race` or a dedicated `EMode::TideDrive` with thumbstick, boost, drift, and hero tricks/backwash) while `Menus->AtWheel()` is true (including `Game.Race.Driving()`), and feed `Touch->Throttle()` / `Touch->Steer()` / `Touch->Boost()` / `Touch->Drift()` into `FTideBoard::Drive()`.

---

### 6. [Critical — Touch] Tower Defense Island Maker: all five canvas drawing tools do nothing on touch, and `NamePlate` opens no keyboard and stays stuck in `Typing` mode

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuPhone.cpp:69-109`
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:293-305, 309-339, 363-369, 627-639, 751`
- **How to trigger:**
  1. On touch-only, open **Tower Defense → Your islands → New island** (or edit an existing island).
  2. Try to drag a finger across the island canvas to draw a road, bend a corner, paint water, place a special square, or rub something out.
  3. Tap the island name (`MakerName`) or `"Made by"` (`MakerBy` on the Share page).
- **What goes wrong:**
  1. **Canvas completely unresponsive to touch:** `FTideMaker` only starts drawing in `FTideMaker::Press()` on `Key == EKeys::LeftMouseButton` (`TideMakerShow.cpp:363`), drags in `Moved()` (`TideMakerShow.cpp:293-298`), and finishes in `LetGo()` (`TideMakerShow.cpp:300-305`, wired only to `SMenuScreens::MouseUp()`). Meanwhile, `SMenuScreens::Finger()` (`MenuPhone.cpp:83-109`) never sends `Press(LeftMouseButton)`, suppresses movement once the finger moves `> 26 px` (`bFingerMoved = true`, without calling `MouseMoved`), never calls `MouseUp()`/`LetGo()`, and on a tap only calls `Click()` -> `"Canvas"`'s empty lambda `[] {}` (`TideMakerShow.cpp:751`). None of **Draw a road**, **Bend it**, **Water**, **Special squares**, or **Rubber** work on touch.
  2. **Text entry broken and stuck on touch:** Tapping `"MakerName"` or `"MakerBy"` calls `Write(M, What)` (`Typing = 1/2`), which opens **no virtual keyboard** (iOS/Android) and only accepts physical keyboard keys via `LetterOf()` (`TideMakerShow.cpp:40-52`). Because `SMenuScreens::Finger()` calls `Click()` rather than `Press(LeftMouseButton)`, tapping outside the box never triggers `Written(M, true)` (`TideMakerShow.cpp:334`), leaving `Typing` stuck non-zero with a blinking cursor until leaving the page.
- **How bad:** **Critical** for touch-only players — the core Island Maker editor cannot draw or edit any terrain/roads/water/squares on touch.
- **Small fix (sketch):**
  - In `SMenuScreens::Finger()` (`MenuPhone.cpp:83-109`), when `Page == EMenu::Defense && Defense && Defense->bSetup && Defense->View == FTideBoard::EView::Maker && Defense->Maker && Defense->Maker->Page == FTideMaker::EPage::Bench`: if `ETouchType::Began` lands inside `OnIsland(*this)`, forward `Began` -> `Maker->Press(*this, EKeys::LeftMouseButton, false)`, `Moved` -> `MouseMoved(Pixels)` (skipping the `26 px` tap-cancel), and `Ended` -> `MouseUp()`.
  - For `NamePlate` on touch (and gamepad), invoke platform virtual text input (e.g. `FSlateApplication::Get().ShowVirtualKeyboard` / editable text dialog) or provide a simple character picker / rely on the Dice button when no keyboard is present, and commit `Written(M, true)` on any touch tap outside the nameplate.

---

### 7. [High — Gamepad] Tower Defense: `Gamepad_DPad_Up` for Beach Bag is unreachable dead code — gamepad players can never open the Beach Bag

- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:868`
  - `Game/Source/WipeoutBuggy/TideClub.cpp:152-153`
  - `Game/Source/WipeoutBuggy/MenuScreens.cpp:259-262, 338`
- **How to trigger:**
  1. Start a Tower Defense game (on an island with helpers in the Beach Bag) using only a gamepad.
  2. Look at the `"Bag N"` HUD button (which displays the gamepad hint `"D-pad"` from `TideClub.cpp:152`) and press **D-pad Up**.
- **What goes wrong:**
  - `SMenuScreens::Press()` (`MenuScreens.cpp:259-262`) intercepts `Gamepad_DPad_Up` as `Way = (0, -1)` and calls `Step(Way); return true;` **before** reaching `switch (Page)` -> `Defense->Press(*this, K)` (line 279).
  - Thus `Key == EKeys::Gamepad_DPad_Up` at `TideBoard.cpp:868` is **100% unreachable dead code**.
  - Combined with `MenuScreens.cpp:338` preventing `Spots.Step` from ever focusing the `"Bag"` button, a gamepad-only player can **never open the Beach Bag**.
- **How bad:** **High** — entire Beach Bag consumable system is completely inaccessible on gamepad despite displaying a gamepad prompt.
- **Small fix:**
  - Either check `if (Key == EKeys::Gamepad_DPad_Up)` inside `SMenuScreens::Press()` before line 259 when in Tower Defense, OR (cleaner, since D-pad moves the TD cursor in `Step`) bind Beach Bag to an unused gamepad button (or allow `Spots.Step` / a HUD-focus toggle) and update `BagKey` at `TideClub.cpp:152` to match.

---

### 8. [High — Gamepad] Tower Defense: multiple in-game actions and Island Maker text entry have no gamepad access at all

- **Where:**
  - `Game/Source/WipeoutBuggy/TideCard.cpp:507` (**Ascend to Legend**)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:895-907` (**Switch Hero/Driver before Wave 1** is `H` only; `LB`/`RB` skips heroes `>= Tide::Kinds` and skips **Gnorman**)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:329-340, 906` (`Gamepad_RightStick_Up` always calls `Unleash(M, -1, 0)` — fires the first ready tower ability and cannot target a chosen tower or specifically fire the hero's 2nd trick while any other tower ability is ready)
  - `Game/Source/WipeoutBuggy/TideClub.cpp:94, 188-208` (**Jobs** HUD toggle and all **Free Play** sandbox controls `FreeStop`, `FreeWave0..3`, `FreeLess`, `FreeMore`, `FreeSend`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:882` (**Board Zoom** is `MouseScrollUp`/`MouseScrollDown` only)
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:332-339, 755, 1320` (Island Maker **`MakerName`** and **`MakerBy`** text entry accept only physical keyboard keys; no gamepad character input or backspace — `"Made by"` has no Dice fallback)
- **How to trigger:**
  1. Play Tower Defense with a gamepad only: upgrade a tower to step 6 with 2 helpers ready (`bMay == true`), try to **Ascend** it to a Legend; before wave 1, try to switch your **Hero/Driver**; unlock **Gnorman** and try to place him; enter **Free Play** and try to spawn test waves; or try to open the **Jobs** card or **zoom** the camera.
  2. Open **Island Maker → Share** with a gamepad only and press A on `"Made by"` (`MakerBy`).
- **What goes wrong:**
  - During Tower Defense play, `MenuScreens.cpp:338` blocks `Spots.Step` from reaching any HUD button or tower-card button, so every action without an explicit gamepad binding in `FTideBoard::Press()` is **completely unreachable** on gamepad:
    - **Ascend to Legend** has no gamepad binding anywhere (even though the `"Ascend"` button is drawn on the tower card).
    - **Switching Heroes** before wave 1 is bound only to keyboard `EKeys::H` (`TideBoard.cpp:907`), and `LB`/`RB` (`TideBoard.cpp:895-904`) cycles only `0..Tide::Kinds-1`. There is no Hero picker on the Islands setup screen either, so a gamepad-only player is stuck with the default driver forever!
    - **Gnorman** cannot be picked up via `LB`/`RB` or `Spots.Step`.
    - **Free Play** (`FreeHud`, `TideClub.cpp:188-208`) has zero gamepad bindings, making the entire sandbox wave spawner unusable on gamepad.
    - **Jobs** toggle (`TideClub.cpp:94`) and **Camera Zoom** (`TideBoard.cpp:882`) have no gamepad bindings.
  - In **Island Maker**, `FTideMaker::Press()` (`TideMakerShow.cpp:332-339`) when `Typing != 0` only reads `LetterOf(Key, ...)` and `EKeys::BackSpace`. Gamepad A confirms unchanged, B cancels, and D-pad/sticks do nothing (`Step` returns `true` at line 398).
- **How bad:** **High** — Legends, Hero selection, Free Play, and Gnorman are completely inaccessible to gamepad-only Tower Defense players, and Island Maker's `"Made by"` field cannot be filled.
- **Small fix (sketch):**
  - Bind **Ascend** when `bMay && Game.CanLegend(Selected)` (e.g., to `Gamepad_FaceButton_Top` / `Y`, or a dedicated chord when a tower is selected); let `Unleash(M, Selected)` prefer the selected tower/hero when `Game.Valid(Selected)` has a ready ability; allow switching to the Heroes page before wave 1 (e.g. `Gamepad_FaceButton_Top` when nothing is selected, or add a Hero picker row on the Islands setup page); and add a gamepad mode toggle (e.g. D-pad or a button) to step focus across Tower Card / HUD buttons (`Ascend`, `Hero0..8`, `TideGnorman`, `FreeHud`, `Race`, `Bag`, `JobToggle`).

---

### 9. [High — Touch] Tower Defense in-game board & upgrade card: no range preview / drag placement on touch, hover-only Prize/Curse/Square info, and first tap on upgrade steps sets auto-buy goal instead of previewing

- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:366-374, 709-716` (tap builds immediately; drag-from-tray ignored by `SMenuScreens::Finger`)
  - `Game/Source/WipeoutBuggy/TideCard.cpp:244-264` (Special Squares `Gives(Kind)` tooltip only on cursor hover)
  - `Game/Source/WipeoutBuggy/TideCard.cpp:465-475` (`Step1..6` boxes are `38×33` design px and immediately call `Game.Plan()` on tap without previewing)
  - `Game/Source/WipeoutBuggy/TidePaint.cpp:757-768` & `TideCurseShow.cpp:72-91` (Won Prizes & Active Curses icons are hover-only `M.MouseAt` checks with no `M.Add` tap target)
- **How to trigger:**
  1. Play Tower Defense on touch (`Fingers::Used()`).
  2. Tap a tower in the tray and tap the island to check its range ring before committing — or try to drag a tower from the tray onto the island.
  3. Tap a tower, then tap step `4` (`Step4`) under a path to inspect what tier 4 does.
  4. Tap a Won Prize circle (top-left), an Active Curse circle, or a Special Square on the ground to read what it gives.
- **What goes wrong:**
  1. **Blind instant placement:** Unlike the main game's `BuildFinger` (`RoundController.cpp:276-303`) which lets touch players drag/preview a ghost tower and confirm with a tick, TD's `"Island"` spot (`TidePaint.cpp:623`) calls `PointAt(M); Place(M);` on the very first tap — building immediately with no range-ring preview or road-coverage indicator (`Traffic(P)`). Dragging from the tray fails because `SMenuScreens::Finger` cancels any drag `> 26 px` and never calls `LetGo()`.
  2. **Future upgrade steps (`Step1..6`) mutate state on first tap & are tiny:** Tapping a `38×33` step tile calls `Game.Plan(Selected, Path, N)` immediately on the first tap (`TideCard.cpp:474`), queueing an auto-buy goal before the player can even read what that tier does.
  3. **Hover-only Won Prizes, Active Curses, and Special Squares:** `TidePaint.cpp:762` and `TideCurseShow.cpp:85` test raw `M.MouseAt` inside `52×52` icons with no `M.Add()` spot — tapping them falls through to `"Island"` (placing a tower / moving the hero / deselecting) instead of toggling the tooltip. Likewise, `Squares()` (`TideCard.cpp:253`) only shows `Gives(Kind)` when `Cursor` hovers within `42 px` of the square.
- **How bad:** **High** for touch-only Tower Defense play — error-prone blind placement, accidental auto-buy goals, and unreadable Prize/Curse/Square descriptions.
- **Small fix (sketch):**
  - On touch (`bTouch`), give TD tower placement a two-step preview (tap/drag to position ghost + range ring, tap a confirm button or tap the ghost again to build), make the first tap on `Step1..6` preview `Step` (second tap sets `Game.Plan`), and register `M.Add` toggle spots on Won Prizes and Active Curses so tapping pins/dismisses their description box.

---

### 10. [High — Touch] Endless Swap (`SEndlessScreen`): tapping a replacement weapon/effect swaps it immediately without letting touch players read its description or reactions, and empty tower squares shrink to 10×10 px

- **Where:**
  - `Game/Source/WipeoutBuggy/EndlessScreen.cpp:33-34, 161-178, 439-458`
  - `Game/Source/WipeoutBuggy/EndlessScreen.cpp:550-558, 578-585`
- **How to trigger:**
  1. Reach Endless mode on touch and tap the `SWAP` button between waves (`TouchControls.cpp:259`).
  2. On the **Car** tab, tap any replacement weapon or effect tile in the right-hand grid to see what it does and what elemental reactions it triggers.
  3. Switch to the **Towers** tab on a dense map, tap **Move it, for free**, and try to tap a nearby empty tower square.
- **What goes wrong:**
  1. **Hover-only info + destructive first tap:** `PaintChoices()` (`EndlessScreen.cpp:439-458`) passes `Shown` to `PaintAbout(...)` only when `Spots.Is(Id)` is true (focused/hovered). On touch, `FEndlessKeys::HandleMouseButtonDownEvent` (`EndlessScreen.cpp:33`) calls `Click()` on touch-down, which runs `Spots.Hover(...)` and immediately `Spots.Act()` (`EndlessScreen.cpp:169`) -> `M->Replace(Picked, N)` (`EndlessScreen.cpp:452`). A touch player cannot read any candidate's description or reaction synergies without spending a swap (and potentially breaking a weapon evolution, line 429).
  2. **Tiny touch targets on crowded tower maps:** `RoomOf(s)` (`EndlessScreen.cpp:550-558`) clamps `Half` only to `FMath::Max(Half, 5.f)` and registers the `"Free"` spot with size `FVector2f(Half, Half) * 2.f` (`EndlessScreen.cpp:585`) — down to **10×10 design pixels** on crowded maps, relying solely on `FSpots::Hover`'s 26 px nearest-edge snap where adjacent tiny sites collide.
- **How bad:** **High** for touch-only Endless players (blind swapping of weapons/effects; error-prone tower moves).
- **Small fix (sketch):**
  ```diff
  --- a/Game/Source/WipeoutBuggy/EndlessScreen.cpp
  +++ b/Game/Source/WipeoutBuggy/EndlessScreen.cpp
  @@ -449,6 +449,11 @@ void SEndlessScreen::PaintChoices(FPainter& P, FVector2f At, FVector2f Size)
    		Spots.Add({ Id, A, S, [this, N]
    		{
   +			if (Fingers::Used() && PreviewChoice != N)
   +			{
   +				PreviewChoice = N;
   +				Round->Noise2D("DuckHop", .5f);
   +				return;
   +			}
    			AEndless* M = Mine();
    			if (!M || !M->Replace(Picked, N)) { Round->Noise2D("Denied"); return; }
   +			PreviewChoice = NAME_None;
    			Picked = N;
    			Spots.Focus(Spot(TEXT("Slot"), N));
    		} });
  ```
  (On touch, first tap selects `PreviewChoice` and shows `PaintAbout` + a clear `"Swap in"` button or second-tap confirm.)

---

### 11. [Medium — Gamepad] Road Trip: Settings → Buttons hides `EAct::Item1` (driver Special), and `"Hold it"` (`LB`) on level-up cards is hardcoded outside `ButtonBindings`

- **Where:**
  - `Game/Source/WipeoutBuggy/RaceSettings.cpp:70` (`FRaceSettings::Shows(EAct A)`)
  - `Game/Source/WipeoutBuggy/TripChoices.cpp:87, 101` (`EAct::Item1` driver special; hardcoded `EKeys::Gamepad_LeftShoulder` for `Pocket` / `"Hold it"`)
  - `Game/Source/WipeoutBuggy/TripHud.cpp:504`, `TripStop.cpp:183` (HUD & Pause controls card display `EAct::Item1` as the driver's Special)
  - `Game/Source/WipeoutBuggy/TripController.cpp:71` (`PageKey` translates `K` through `EButtonGroup::Chests`)
  - `Game/Source/WipeoutBuggy/TripDeck.cpp:278, 286` (draws hardcoded `LB` badge for `"Hold it"`)
- **How to trigger:**
  1. Start a Road Trip with a gamepad, pause (`Start`/`Menu`), and open **Settings → Buttons** to rebind the driver's Special (`Item1`) — the row is missing.
  2. In **Settings → Buttons** (Chests group), rebind `Reroll` or `Banish` onto `LB`, then open a Road Trip level-up screen and press `LB` to `"Hold it"` (`TripDeck.cpp:286`).
- **What goes wrong:**
  1. `FRaceSettings::Shows(EAct A)` (`RaceSettings.cpp:70`) checks `A != EAct::Item1` when `!bRace`, hiding `EAct::Item1` in Road Trip even though Road Trip actively uses `EAct::Item1` for the driver's Special (`TripChoices.cpp:87`, `TripHud.cpp:504`, `TripStop.cpp:183`).
  2. `"Hold it"` (`TripChoices.cpp:101`) is hardcoded to `EKeys::Gamepad_LeftShoulder` instead of an `EAct` in `EButtonGroup::Chests`. Because `TripController.cpp:71` passes every button through `Set.PageKey(K, EButtonGroup::Chests)` before calling `Trip->Press(Page)`, rebinding any Chest action (e.g. `Reroll`, `Banish`, `Accept`, `Back`) to `LB` translates `LB` away before line 101 — making `"Hold it"` completely unreachable on gamepad (since D-pad only cycles `SelectedCard` and cannot step down to the `"Hold"` button spot).
- **How bad:** **Medium** — gamepad players cannot rebind their driver Special from Road Trip's Settings page, and rebinding a Chest action to `LB` permanently breaks `"Hold it"` on gamepad.
- **Small fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/RaceSettings.cpp
  +++ b/Game/Source/WipeoutBuggy/RaceSettings.cpp
  @@ -67,7 +67,7 @@ void FRaceSettings::Say(const TCHAR* Name, int32 Versions) const
   
   bool FRaceSettings::Shows(FName Key) const { return bRace ? InRace(Key) : Key != "count" && Key != "nonstop" && Key != "goalwallet"; }
   
  -bool FRaceSettings::Shows(EAct A) const { return bRace ? FGameSettings::InRace(A) : A != EAct::Build && A != EAct::Wave && A != EAct::Item1 && A != EAct::Item2 && A != EAct::Count; }
  +bool FRaceSettings::Shows(EAct A) const { return bRace ? FGameSettings::InRace(A) : A != EAct::Build && A != EAct::Wave && A != EAct::Item2 && A != EAct::Count; }
   
   void FRaceSettings::Open(APlayerController* InOwner, int32 To)
  ```
  (And either add a rebindable `EAct` for `"Hold it"` in `EButtonGroup::Chests` or let D-pad Down step onto `"Roll"`/`"Throw"`/`"Hold"` spots on `FTripDeck`.)

---

### 12. [Medium — Gamepad] Settings → Controls (Main, Races, and Road Trip): gamepad-only player cannot clear an optional gamepad binding (or reset `Gate` / `SwapKit` to `Auto`)

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuSettings.cpp:176-177`
  - `Game/Source/WipeoutBuggy/RaceSettings.cpp:314-315`
  - `Game/Source/WipeoutBuggy/ControlsPage.h:67, 96`
- **How to trigger:**
  1. Using only a gamepad, open **Settings → Controls** (from Main Menu/Pause, inside a Race, or inside Road Trip).
  2. Bind a gamepad button to an optional action (such as `Gate` or `SwapKit`, or any action where `FGameSettings::Optional(A, FGameSettings::Pad)` is true).
  3. Select that cell again to clear it back to `Auto` / unbound.
- **What goes wrong:**
  - `ControlsPage::Prompt()` (`ControlsPage.h:96`) and `ControlsPage::Note()` (`ControlsPage.h:67`) tell the player to press `Delete` to clear / return to `Auto`.
  - Both `SMenuScreens::Heard()` (`MenuSettings.cpp:176`) and `FRaceSettings::Heard()` (`RaceSettings.cpp:314`) check only `Raw == EKeys::Delete`:
    ```cpp
    const bool bClear = S.Optional(ListenFor, ListenDevice) && Raw == EKeys::Delete;
    ```
  - There is **no gamepad button** accepted for `bClear`. The only way for a gamepad-only player to clear a single optional gamepad binding is to wipe all controls with **Reset all buttons**.
- **How bad:** **Medium** — gamepad-only players cannot unbind optional bindings or return `Gate`/`SwapKit` to `Auto` without resetting every binding.
- **Small fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/MenuSettings.cpp
  +++ b/Game/Source/WipeoutBuggy/MenuSettings.cpp
  @@ -173,7 +173,7 @@ void SMenuScreens::Heard(const FKey& Raw)
   		Sound(TEXT("ui_back"), 2);
   		return;
   	}
  -	const bool bClear = S.Optional(ListenFor, ListenDevice) && Raw == EKeys::Delete;
  +	const bool bClear = S.Optional(ListenFor, ListenDevice) && (Raw == EKeys::Delete || (ListenDevice == FGameSettings::Pad && Raw == EKeys::Gamepad_Special_Left));
   	const FKey K = bClear ? FKey() : ControlsPage::Capture(ListenFor, Raw);
  ```
  (Apply the same change at `RaceSettings.cpp:314` and update `ControlsPage::Prompt`/`Note` for `Device == FGameSettings::Pad`.)

---

### 13. [Medium — Touch] Tower Defense Workshop (`ShowShop`): tapping a bench card immediately buys the upgrade without letting touch players inspect its 3 tiers first

- **Where:**
  - `Game/Source/WipeoutBuggy/TidePages.cpp:69, 94-102`
- **How to trigger:**
  1. On touch-only, open **Tower Defense → Workshop** while holding at least 1 shell.
  2. Tap any tower or rule card (`Bench0..N`) to read its three upgrade tiers in the right-hand panel.
- **What goes wrong:**
  - `TidePages.cpp:69` updates `Bench = B` on hover/focus, and `TidePages.cpp:94-102` immediately purchases the next tier (`Shop = Tide::With(Shop, B, Had + 1)`) inside the card's click callback.
  - On touch, there is no hover before tap, so tapping a card to read what its upgrades do immediately spends shells on it (mitigated slightly by `"Take it all back"`, which refunds all shells).
- **How bad:** **Medium** — touch players cannot browse Workshop upgrade descriptions without buying them first. *(Note: the separate non-clickable `"Build for N shells"` plate at lines 131–135 was already reported in `review-tide-menus` #6; making that plate the real buy button and letting a card tap select `Bench = B` fixes both.)*
- **Small fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/TidePages.cpp
  +++ b/Game/Source/WipeoutBuggy/TidePages.cpp
  @@ -94,6 +94,7 @@ void FTideBoard::ShowShop(SMenuScreens& M, Sign::FPainter& P, float X)
   		M.Add(Id,At,Size,[this,&M,B,Id]
   		{
  +			if (bTouch && Bench != B) { Bench = B; M.Sound(TEXT("ui_click"),3); return; }
   			const int Had = Tide::Bought(Shop,B);
   			if (Had >= Tide::BenchSteps || ShellsLeft() < Tide::BenchCost[Had]) { M.Shake(Id); return; }
   			Shop = Tide::With(Shop,B,Had+1);
  ```

---

### 14. [Medium — Touch] Tower Defense uses the full `1920×1080` desktop sheet on phones, making small controls (`Step1..6`, `Clear`, `ShelfBack/Next`, Maker `Gone`/`StartBack`) well below touch target size

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuPhone.cpp:44-56` (`EMenu::Defense` falls into `default: PhoneSheet(1080, 1920)`)
  - `Game/Source/WipeoutBuggy/TideCard.cpp:372` (`Clear` `X`: `46×44`), `470` (`Step1..6`: `38×33`)
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:897, 928` (`44×42`), `976` (`54×58`), `1055` (`92×34`)
- **How to trigger:**
  1. Open any Tower Defense page or game on a phone screen (`Fingers::Used()`).
  2. Try to tap `Step1..6` upgrade tiles (`38×33`), the tower card close `X` (`46×44`), or Island Maker's `Out` (`92×34`) / `<` `>` (`44×42`) buttons.
- **What goes wrong:**
  - Every other menu page (`Title`, `Map`, `Garage`, `Races`, `Pause`, `Settings`, `Book`, `Trophies`, `Result`) switches to a larger phone sheet (`780..900` tall) in `SMenuScreens::PhoneSheetFor()` (`MenuPhone.cpp:44-54`).
  - `EMenu::Defense` has no case and falls into `default: PhoneSheet(1080, 1920)`. On a ~390–430 pt tall phone screen in landscape, `1080` design pixels scale down to ~0.36×, turning a `38×33` step tile into **~14×12 pt** and a `46×44` close button into **~17×16 pt** (far below the 44 pt touch guideline; `FSpots::Hover`'s 26 px snap helps isolated targets, but adjacent `Step1..6` tiles are spaced 42 px apart so fat-finger misses hit the neighbor).
- **How bad:** **Medium** — Tower Defense UI is noticeably cramped and error-prone on phones compared to the rest of the game (safe area margins *are* respected via `PhoneSheet`'s `Around`).
- **Small fix (sketch):**
  - Give Tower Defense setup pages a phone sheet / responsive layout like `MenuRaceClubPhone`, and enlarge `Step1..6`, `Clear`, and Maker chip hitboxes when `bTouch` is true.

---

### 15. [Low — Touch] Race Club → Free Race (`PaintFree`): `bBack` is captured at paint time from the previous frame's `MouseAt.X`, causing fast touch taps on the left `<` arrow to step forward (+1)

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuRaceClubPhone.cpp:342-343`
  - `Game/Source/WipeoutBuggy/MenuRaceClub.cpp:492`
- **How to trigger:**
  1. Open **Race Club → Free Race** on touch (or with a mouse jump + click in the same frame).
  2. Tap the right side of a row (or the `Go` button) so `Menu.MouseAt.X` sits on the right.
  3. Tap the left `<` arrow on a Free Race row (`Track`, `Laps`, `Pack`, or `Rivals`) quickly so `ETouchType::Began` and `ETouchType::Ended` finish before a repaint occurs.
- **What goes wrong:**
  - Both `MenuRaceClubPhone.cpp:342-343` and `MenuRaceClub.cpp:492` compute `bBack` **during `Paint`**:
    ```cpp
    const bool bBack = Menu.MouseAt.X < A.X + Wide * .33f;
    Menu.Add(Is, A, Box, [this, i, bBack] { Change(i, bBack ? -1 : 1); }, false, .9f);
    ```
  - On a fast tap, `SMenuScreens::Finger()` updates `MouseAt` and invokes `Spots.Act()` using the spot list from the *previous* frame's `Paint`, whose captured `bBack` still reflects the previous tap's `MouseAt.X` — stepping **+1 instead of -1** (or vice versa).
  - (Contrast `FTideMaker::RowOf` at `TideMakerShow.cpp:583`, which correctly evaluates `M.MouseAt.X` *inside* the lambda.)
- **How bad:** **Low** — intermittent wrong-direction taps on Free Race selectors on touch.
- **Small fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/MenuRaceClubPhone.cpp
  +++ b/Game/Source/WipeoutBuggy/MenuRaceClubPhone.cpp
  @@ -339,8 +339,8 @@ void FMenuRaceClub::PaintFreePhone(FPainter& P, FVector2f Box)
   		P.Text(TEXT("<"), A + FVector2f(22, 18), EFont::Black, 30, Cream);
   		P.Text(TEXT(">"), A + FVector2f(Wide - 22, 18), EFont::Black, 30, Cream, EAlign::Right);
   		MenuKit::Fitted(P, Values[i], A + FVector2f(Wide * .5f, 18), Wide - 96, EFont::Sign, 30, Mustard, EAlign::Center);
  -		const bool bBack = Menu.MouseAt.X < A.X + Wide * .33f;
  -		Menu.Add(Is, A, Box, [this, i, bBack] { Change(i, bBack ? -1 : 1); }, false, .9f);
  +		const float Cut = A.X + Wide * .33f;
  +		Menu.Add(Is, A, Box, [this, i, Cut] { Change(i, Menu.MouseAt.X < Cut ? -1 : 1); }, false, .9f);
   	}
  ```
  (Same fix at `MenuRaceClub.cpp:492`.)
