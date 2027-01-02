# Gamepad-only and touch-only review across all four modes

**Commit reviewed:** `f417623b9` (`origin/claude/project-thread-4cjhg6`)
**What has been read:**
- **Part 1 (Main game, shared menus, HUD, tower building, chests, Endless Swap, Dam Finale, F1 menu) — READ:** `SignKit.h/.cpp`, `Fingers.cpp`, `MenuScreens.h/.cpp`, `MenuPhone.cpp`, `MenuPrep.cpp`, `MenuResults.cpp`, `MenuContinue.cpp`, `MenuBook.cpp`, `MenuDrivers.cpp`, `MenuSettings.cpp`, `MenuTrophies.cpp`, `MenuWay.cpp`, `ControlsPage.h`, `FingerSettings.cpp`, `RoundController.cpp`, `RoundScreens.cpp` (input/touch/gamepad), `RoundPhone.cpp`, `BuildPhone.cpp`, `LootScreen.cpp`, `TouchControls.cpp`, `EndlessScreen.cpp`, `DamFinale.cpp`, `FinaleEnd.cpp`, `FinaleScreen.cpp`, `TunePanel.cpp`, `TuneFinger.cpp`, `TuneView.cpp`.
- **Part 2 (Races & Race Club) — PENDING**
- **Part 3 (Tower Defense) — PENDING**
- **Part 4 (Road Trip / Survival) — PENDING**
- **Excluded (already in earlier reviews on `origin/vm/review-*`, `origin/vm/check-*`, `origin/trip-jobs/4-10-windows-by-reading`):** TD `bCourses` Back/Escape (`review-tide-menus` #4), TD `bBag` hotkey leak (#5), TD Workshop `"Build for N shells"` dead plate (#6), TD prize hover tooltip overlapping minimap (#15), TD hardcoded `"Click"`/`"mouse"` text (`review-all-texts` #2), TD long `ISLE` code clipping (`review-tide-islands` #21), Trip 11th route card overflow (`review-trip-garage-and-saves` #10), Trip mouse wheel scroll to partial last row (#11), Trip Escape/X/Won key translation (#18), `PhoneTrophies` cloud text width (`review-886` #19).

---

## Page-by-page table (all four modes)

| Page / Screen | Mode | Gamepad only | Touch only | Why |
| --- | --- | --- | --- | --- |
| Title (`EMenu::Title`) | Shared / Main | OK | OK | D-pad/stick + A/B/Y (Honk) reach all mode signs, Continue/Maps, Garage, Book, Tutorial, Settings, Quit, Credits, Achievements; `PhoneTitle` puts big tap tiles + F1/Achievements/Credits inside `Fingers::Safe()`. |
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
| Settings (`EMenu::Settings`) | Shared | **Not OK** | OK | **Gamepad:** cannot clear optional gamepad bindings (`Gate`, `SwapKit`) back to `Auto` because `Heard()` only accepts `EKeys::Delete` (Finding #3). **Touch:** `FFingerSettings` handles sliders, drags, lists, presets, and `Move the buttons` layout editor. |
| Pause (`EMenu::Pause`) | Main | OK | OK | D-pad/stick walks all planks, B/Start resumes; touch uses 2-column `Grid` + `F1 menu` button. |
| Round results (`EMenu::Result`) | Main | OK | OK | Focuses `First`; X/Y/B shortcuts + D-pad/stick work; `PhoneResult` has large right-column action buttons. |
| Driving HUD & controls | Main | OK | OK | Full gamepad driving, camera, trick, items, build, wave, reset; `STouchControls` provides safe-area thumbstick, boost/drift slide-across, items (drag to aim/cancel), trick, build, wave, swap, pause, look-behind, auto-unstuck (`BuggyPawn.cpp:964-987`). |
| Tower building (`SRoundScreens`) | Main | OK | OK | Left stick/D-pad steps towers/pads/cards, right stick pans, LT/RT zooms, LB/RB cycles cards/upgrades, View+X/Y/RB undo/alert/merge, RS sell, LS wallet; touch has tap/drag/pinch-zoom, `BuildPhone` tower sheet & `PhoneAll` bulk auto-upgrade. |
| Chest / Loot picker (`FLootScreen`) | Main | OK | OK | D-pad/stick + A picks cards/merges/full-chest prizes, X rerolls / toggles Always, Y enters Banish, B cancels Banish; `PickFinger` handles taps cleanly inside `Fingers::Safe()` (`PickAt`). |
| Endless Swap (`SEndlessScreen`) | Main | OK | **Not OK** | **Gamepad:** D-pad/stick + A/B/LB/RB/X work across Weapons & Towers tabs. **Touch:** tapping a replacement weapon/effect swaps it immediately on touch-down with no way to preview its description or reactions first, and crowded empty tower squares shrink to 10×10 design px (Finding #2). |
| Dam Finale (`ADamFinale` / `SFinaleScreen`) | Main | OK | **Not OK** | **Gamepad:** stick steers/flips the surfboard ride, A/B skips, D-pad/stick + A picks the 3 postcard buttons. **Touch:** ride cannot be steered or flipped (tapping simulates `Escape`/skip instead), and the Win postcard buttons read `GetMousePosition()` + ignore safe area, leaving touch-only players unable to select buttons or stuck on the postcard (Finding #1). |
| F1 test menu (`UTunePanel`) | Shared (dev) | OK (once open) | OK | Opened via Pause→`F1 menu` or 3-finger hold on touch; `TuneFinger.cpp` provides touch tiles, sliders, flick-scroll, reset, close; gamepad navigates with D-pad/LB/RB/A/B once open (no gamepad open shortcut by design). |

*(Parts 2–4 rows will be appended as Races, Tower Defense, and Road Trip are read.)*

---

## Detailed findings (worst first)

### 1. [Critical — Touch] Dam Finale: surfboard ride is unsteerable on touch, and Win postcard buttons can soft-lock touch-only players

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

### 2. [High — Touch] Endless Swap (`SEndlessScreen`): tapping a replacement weapon/effect swaps it immediately without letting touch players read its description or reactions, and empty tower squares can shrink to 10×10 px

- **Where:**
  - `Game/Source/WipeoutBuggy/EndlessScreen.cpp:33-34, 161-178, 439-458`
  - `Game/Source/WipeoutBuggy/EndlessScreen.cpp:550-558, 578-585`
- **How to trigger:**
  1. Reach Endless mode on touch and tap the `SWAP` button between waves (`TouchControls.cpp:259`).
  2. On the **Car** tab, tap any replacement weapon or effect tile in the right-hand grid to see what it does and what elemental reactions it triggers.
  3. Switch to the **Towers** tab on a dense map, tap **Move it, for free**, and try to tap a nearby empty tower square.
- **What goes wrong:**
  1. **Hover-only info + destructive first tap:** `PaintChoices()` (`EndlessScreen.cpp:439-458`) passes `Shown` to `PaintAbout(...)` only when `Spots.Is(Id)` is true (focused/hovered). On mouse/gamepad, moving the cursor or D-pad previews each candidate in `PaintAbout` before clicking/pressing A. On touch, `FEndlessKeys::HandleMouseButtonDownEvent` (`EndlessScreen.cpp:33`) calls `Click()` on touch-down, which runs `Spots.Hover(...)` and immediately `Spots.Act()` (`EndlessScreen.cpp:169`) -> `M->Replace(Picked, N)` (`EndlessScreen.cpp:452`). A touch player cannot read any candidate's description or reaction synergies without spending a swap (and potentially breaking a weapon evolution, line 429).
  2. **Tiny touch targets on crowded tower maps:** `RoomOf(s)` (`EndlessScreen.cpp:550-558`) computes `Half` from half the screen distance to the nearest empty site, clamped only to `FMath::Max(Half, 5.f)`, and registers the `"Free"` spot with size `FVector2f(Half, Half) * 2.f` (`EndlessScreen.cpp:585`) — down to **10×10 design pixels** on crowded maps, relying solely on `FSpots::Hover`'s 26 px nearest-edge snap where adjacent tiny sites collide.
- **How bad:** **High** for touch-only Endless players (blind blind-swapping of weapons/effects; error-prone tower moves).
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

### 3. [Medium — Gamepad] Settings → Controls: gamepad-only player cannot clear an optional gamepad binding (or reset `Gate` / `SwapKit` to `Auto`)

- **Where:**
  - `Game/Source/WipeoutBuggy/MenuSettings.cpp:176-177`
  - `Game/Source/WipeoutBuggy/ControlsPage.h:67, 96`
- **How to trigger:**
  1. Using only a gamepad, open **Settings → Controls**.
  2. Bind a gamepad button to an optional action (such as `Gate` or `SwapKit`, or any action where `FGameSettings::Optional(A, FGameSettings::Pad)` is true).
  3. Select that cell again to clear it back to `Auto` / unbound.
- **What goes wrong:**
  - `ControlsPage::Prompt()` (`ControlsPage.h:96`) and `ControlsPage::Note()` (`ControlsPage.h:67`) instruct the player to `"Press Delete while assigning to return to Auto"` / `"Delete clears the shortcut"`.
  - `SMenuScreens::Heard()` (`MenuSettings.cpp:176`) checks:
    ```cpp
    const bool bClear = S.Optional(ListenFor, ListenDevice) && Raw == EKeys::Delete;
    ```
  - There is **no gamepad button** (such as `Gamepad_Special_Left` / Back / View) accepted for `bClear`. The only way for a gamepad-only player to clear a single optional gamepad binding is to wipe every control with **Reset all buttons**.
- **How bad:** **Medium** — gamepad-only players cannot unbind optional bindings or return `Gate`/`SwapKit` to `Auto` without resetting all bindings.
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
  (And update `ControlsPage::Prompt`/`Note` when `Device == FGameSettings::Pad` to mention the View/Back button.)
