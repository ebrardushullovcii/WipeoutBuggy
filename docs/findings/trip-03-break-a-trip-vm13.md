# Road Trip Job 3: Break a trip on purpose (`trip-jobs/03-break-a-trip-vm13`)

- **Branch:** `trip-jobs/03-break-a-trip-vm13`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Status:** Running 1,000-trip ASan+UBSan fuzz campaign across all 9 routes (400/1,000 completed: 0 failed)

## What was wrong
1. **Pause/menus during land transition (`FTripJourney::IsBetween()`) unpaused mid-transition or behind open pages** (`22ff6fed`):
   - `ARoadTrip::Press()` (`Game/Source/WipeoutBuggy/TripChoices.cpp:84`), `ARoadTrip::PauseTrip()` (`TripChoices.cpp:129`), and `ATripController`'s window-focus-loss handler (`TripController.cpp:32`) did not guard against `Journey.IsBetween()`.
   - Pressing `Esc` twice during a land transition opened Pause and called `FTripPages::GoOn()` (`TripStop.cpp:46`), unpausing the world while `Journey.IsBetween()` was still true (reproduced by `tripfuzz --seed=1`).
   - Opening Garage (`Esc`, `G`) during a land transition let `FTripJourney::Between()` (`TripRoute.cpp:187`) unpause the world when the fade finished while `bPauseTrip` and `Pages` were still open (reproduced by `tripfuzz --seed=6`).
2. **Car death outside `TravelStep()` skipped `SaveTrip()` and left the world unpaused behind `Wrecked`** (`67daf28a`):
   - `ARoadTrip::Tick()` (`Game/Source/WipeoutBuggy/RoadTrip.cpp:248`) returned early on `if (GetWorld()->IsPaused() || IsOver())` before reaching `SaveTrip()`, `SetGamePaused(this, true)`, and `LastWords` (reproduced by `tripfuzz --seed=4` and `--seed=10`).
   - `ARoadTrip::SaveTrip()` (`RoadTrip.cpp:199`) returned early in test/film modes without setting `bSaved = true`, and dying while `bPauseTrip`, `Chests->IsPicking()`, or `bAtFinish` was set left stale modal flags or selected `EDriverLine::Win` instead of `Lose`.
3. **Out-of-bounds `SelectedCard` on mouse hover and card-deck actions** (`b2d24093`):
   - `FTripPages::MouseMoved()` (`TripStop.cpp:67`) wrote `Trip.SelectedCard` directly from hovered `CardN` hotspots without bounds-checking against `Meta.Cards(Trip)`.
   - `ARoadTrip::Press()` (`TripChoices.cpp:95-110`) indexed `Meta.Cards(*this)[SelectedCard]` on `P` without clamping, and `Throw` (`X`) could leave `SelectedCard == -1` if the deck emptied.
4. **Closing a directly opened mid-trip Garage with `Esc` left the trip permanently paused** (`6e04503c`):
   - `FTripPages::Press()` (`TripScreens.cpp:124`) set `bOpen = false` on `Esc` and returned early when `RoundSeconds > 0` without unpausing, stranding the player paused with no UI open if Garage was opened mid-trip (e.g. from F1 `TripMetaPage.cpp:115`).
5. **Saving during an open Chest screen duplicated the chest, and saving during an open Rule screen lost the owed rule** (`5493db50`):
   - `FTripSave::Picture()` (`TripSave.cpp:157`) added `+1` to `chests` when `M.About() == ETripPick::Chest`, even though `FTripMeta::OpenChest()` (`TripMeta.cpp:406, 487`) had already applied every chest reward when the lid opened. Meanwhile queued unopened chests (`Chests->Incoming`) were not saved.
   - `TripSave.cpp:177` saved `M.RulesOwed` directly even though `FTripMeta::Deal(Rule)` (`TripMeta.cpp:436`) had already decremented `RulesOwed` before the player chose a rule.
   - `TripSave.cpp:314` restored `R.Xp` via `Num()` without clamping non-negative.
6. **Harness Slate stubs triggered UBSan null-this / null-reference UB** (`2b309656`):
   - `FSlateApplication::GetRenderer()` and `ISlateStyle::GetBrush()` in `harness/engine/Slate.h` returned `nullptr`, causing UBSan aborts in `SignKit.cpp:274` and `SignKit.cpp:565` under `-fsanitize=undefined`.

## What changed
- `e1dcbc8a`: Added `harness/TripFuzz.cpp` (`play tripfuzz <repo> [trips] [first_seed] | --seed=N | --regress`), wired into `harness/Main.cpp` and `harness/Makefile` (`SAN=1` enables `-O2 -fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=undefined`).
- `22ff6fed`: Guarded `ARoadTrip::Press()`, `ARoadTrip::PauseTrip()`, `ATripController` focus loss, `FTripJourney::Between()`, and `FTripPages::GoOn()` against land-transition/modal pause races; added regression test `bug1`.
- `67daf28a`: Added end-of-trip handoff before early return in `ARoadTrip::Tick()`, set `bSaved = true` on early return in `SaveTrip()` with re-entry guard, and preferred `Lose` over `Win` in `Quiet()` when `IsOver()`; added regression test `bug2`.
- `b2d24093`: Bounds-checked `SelectedCard` in `FTripPages::MouseMoved()` and clamped `SelectedCard` in `ARoadTrip::Press()`; added regression test `bug3`.
- `6e04503c`: Unpaused in `FTripPages::Press()` on `Esc` mid-trip when no other modal/transition remains; added regression test `bug4`.
- `2b309656`: Returned valid static `FSlateRenderer` and `FSlateBrush` dummies in `harness/engine/Slate.h`.
- `5493db50`: Saved `Chests->Incoming` instead of duplicating open chests, preserved unchosen open Rule picks in `rulesOwed`, and clamped restored `Xp >= 0` in `TripSave.cpp`; added regression test `bug5`.

## How it was proven
- `./build-san/play tripfuzz .. --regress` (ASan+UBSan): `0 failed` (`bug1`–`bug5`).
- `./build-san/play tripkeys ..` (ASan+UBSan): `0 failed`.
- `python3 names.py`: empty output.
- 1,000-trip ASan+UBSan campaign across all 9 routes: in progress (seeds 1–400 completed: 400 trips, 0 failed). Final full counts, normal-build `tripkeys`/`foes`, and `trip_count.py player 24 Medium route=WorldTour` pending completion of 1,000 trips.

## What stays unproven
- Real Unreal Editor / packaged Windows client rendering, audio, and GPU-specific paths (harness runs the game's C++ on its headless stand-in engine).
