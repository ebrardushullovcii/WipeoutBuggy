# Road Trip Job 3: Break a trip on purpose (`trip-jobs/03-break-a-trip-vm13`)

- **Branch:** `trip-jobs/03-break-a-trip-vm13`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Status:** Complete — **1,000 / 1,000 ASan+UBSan trips passed (0 failed)** across all 9 routes, every bug fixed in its own commit and kept as a deterministic regression test.

## What was wrong
1. **Pause/menus during land transition (`FTripJourney::IsBetween()`) unpaused mid-transition or behind open pages** (`22ff6fed`):
   - `ARoadTrip::Press()` (`Game/Source/WipeoutBuggy/TripChoices.cpp:84`), `ARoadTrip::PauseTrip()` (`TripChoices.cpp:129`), and `ATripController`'s window-focus-loss handler (`TripController.cpp:32`) did not guard against `Journey.IsBetween()`.
   - Pressing `Esc` twice during a land transition opened Pause and then called `FTripPages::GoOn()` (`TripStop.cpp:46`), unpausing the world while `Journey.IsBetween()` was still true (reproduced by `tripfuzz --seed=1`).
   - Opening Garage (`Esc`, `G`) during a land transition let `FTripJourney::Between()` (`TripRoute.cpp:187`) unpause the world when the transition fade finished while `bPauseTrip` and `Pages` were still open (reproduced by `tripfuzz --seed=6`).
2. **Car death outside `TravelStep()` skipped `SaveTrip()` and left the world unpaused behind `Wrecked`** (`67daf28a`):
   - `ARoadTrip::Tick()` (`Game/Source/WipeoutBuggy/RoadTrip.cpp:248`) returned early on `if (GetWorld()->IsPaused() || IsOver())` before reaching `SaveTrip()`, `SetGamePaused(this, true)`, and `LastWords` (reproduced by `tripfuzz --seed=4` and `--seed=10`).
   - `ARoadTrip::SaveTrip()` (`RoadTrip.cpp:199`) returned early in test/film modes without setting `bSaved = true`, and dying while `bPauseTrip`, `Chests->IsPicking()`, or `bAtFinish` was set left stale modal flags or selected `EDriverLine::Win` instead of `Lose`.
3. **Out-of-bounds `SelectedCard` on mouse hover and card-deck actions** (`b2d24093`):
   - `FTripPages::MouseMoved()` (`Game/Source/WipeoutBuggy/TripStop.cpp:67`) wrote `Trip.SelectedCard` directly from hovered `CardN` hotspots without checking `Meta.Cards(Trip).IsValidIndex()`.
   - `ARoadTrip::Press()` (`Game/Source/WipeoutBuggy/TripChoices.cpp:95-110`) indexed `Meta.Cards(*this)[SelectedCard]` on `P` without clamping, and `Throw` (`X`) could leave `SelectedCard == -1` if the deck emptied.
4. **Closing a directly opened mid-trip Garage with `Esc` left the trip permanently paused** (`6e04503c`):
   - `FTripPages::Press()` (`Game/Source/WipeoutBuggy/TripScreens.cpp:124`) set `bOpen = false` on `Esc` and returned early when `RoundSeconds > 0` without unpausing, leaving the trip permanently paused with no UI open if Garage was opened mid-trip (e.g. via F1 `TripMetaPage.cpp:115`).
5. **Saving during an open Chest screen duplicated the chest, and saving during an open Rule screen lost the owed rule** (`5493db50`):
   - `FTripSave::Picture()` (`Game/Source/WipeoutBuggy/TripSave.cpp:157`) added `+1` to saved `chests` when `M.About() == ETripPick::Chest`, even though `FTripMeta::OpenChest()` (`TripMeta.cpp:406, 487`) had already applied every chest prize when the lid opened. Meanwhile queued unopened chests (`Chests->Incoming`) were not saved.
   - `TripSave.cpp:177` saved `M.RulesOwed` directly even though `FTripMeta::Deal(Rule)` (`TripMeta.cpp:436`) had already decremented `RulesOwed` before the player chose a rule.
   - `TripSave.cpp:314` restored `R.Xp` via `Num()` without clamping non-negative.
6. **Harness Slate stubs triggered UBSan null-this / null-reference UB** (`2b309656`):
   - `FSlateApplication::GetRenderer()` and `ISlateStyle::GetBrush()` in `harness/engine/Slate.h` returned `nullptr`, causing UBSan aborts in `SignKit.cpp:274` and `SignKit.cpp:565` under `-fsanitize=undefined`.

## What changed
All game fixes are strictly inside Road Trip's own files (`RoadTrip.cpp`, `TripChoices.cpp`, `TripController.cpp`, `TripRoute.cpp`, `TripSave.cpp`, `TripScreens.cpp`, `TripStop.cpp`); normal rounds and races are untouched.
- `e1dcbc8a`, `023980f5`: Added `harness/TripFuzz.cpp` (`play tripfuzz <repo> [trips] [first_seed] | --seed=N | --regress`), wired into `harness/Main.cpp` and `harness/Makefile` (`SAN=1` enables `-O2 -fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=undefined`). Fuzzes random keyboard/mouse/gamepad keys, menus (Garage, Pause, Shop, Settings, Start-over confirm, Routes, direct mid-trip Garage), cards (early press, Left/Right, P pocket, R roll, X throw, stale mouse hover/click, 1–4, Enter), exits & land transitions, all 8 job kinds, chests (normal, golden, empty fallback), pause, leave-and-continue (`FTripSave`), deaths during a boss (including same-frame boss death), and same-frame event storms across all 9 routes, 3 difficulty levels, all cars, drivers, and badges. Checks after every step: no NaN/Inf, nobody stuck, every card/board closable, money and XP never negative, clock monotonic forward.
- `22ff6fed`: Guarded `ARoadTrip::Press()`, `ARoadTrip::PauseTrip()`, `ATripController` focus loss, `FTripJourney::Between()`, and `FTripPages::GoOn()` against land-transition/modal pause races; kept as regression test `bug1`.
- `67daf28a`: Added end-of-trip handoff before early return in `ARoadTrip::Tick()`, set `bSaved = true` on early return in `SaveTrip()` with re-entry guard, and preferred `Lose` over `Win` in `Quiet()` when `IsOver()`; kept as regression test `bug2`.
- `b2d24093`: Bounds-checked `SelectedCard` in `FTripPages::MouseMoved()` and clamped `SelectedCard` in `ARoadTrip::Press()`; kept as regression test `bug3`.
- `6e04503c`: Unpaused in `FTripPages::Press()` on `Esc` mid-trip when no other modal/transition remains; kept as regression test `bug4`.
- `2b309656`: Returned valid static `FSlateRenderer` and `FSlateBrush` dummies in `harness/engine/Slate.h` for UBSan cleanliness.
- `5493db50`: Saved `Chests->Incoming` instead of duplicating open chests, preserved unchosen open Rule picks in `rulesOwed`, and clamped restored `Xp >= 0` in `TripSave.cpp`; kept as regression test `bug5`.

## How it was proven
- **1,000-trip ASan+UBSan fuzz run across all 9 routes (seeds 1–1,000):**
  - Built with `make -j4 GAME=../Game/Source/WipeoutBuggy OUT=build-san SAN=1` (`-fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=undefined`).
  - Run with `ASAN_OPTIONS=detect_leaks=0:abort_on_error=1 UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 HARNESS_LOG=0 HARNESS_AT_ONCE=4 ./build-san/play tripfuzz .. 100 <start>` for seeds `1..100`, `101..200`, `201..300`, `301..400`, `401..500`, `501..600`, `601..700`, `701..800`, `801..900`, `901..1000`: **1,000 trips, 0 failed**.
- **Deterministic regression suite (`bug1`–`bug5`):**
  - `./build/play tripfuzz .. --regress`: `0 failed`.
  - `./build-san/play tripfuzz .. --regress` (ASan+UBSan): `0 failed`.
- **Standard Road Trip verification suite (normal `OUT=build`):**
  - `./build/play tripkeys ..`: `0 failed` (also `0 failed` under ASan+UBSan).
  - `./build/play foes ..`: `0 failed`.
  - `python3 names.py`: empty output (exit 0).
  - `python3 trip_count.py player 24 Medium route=WorldTour`: `won 14 of 24, wrecked 11, 1038 s, level 38, 4.6 bosses` (58.3% win rate, healthy balance).

## What stays unproven
- Real Unreal Editor / packaged Windows client rendering, audio, input-device edge cases, and GPU-specific paths (the harness runs the game's C++ on its headless Linux stand-in engine).
- LeakSanitizer (`detect_leaks=0` was used because the harness reuses static world/table caches across worlds).
