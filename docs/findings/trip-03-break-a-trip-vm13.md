# Road Trip Job 3: Break a trip on purpose (`trip-jobs/03-break-a-trip-vm13`)

- **Branch:** `trip-jobs/03-break-a-trip-vm13`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Status:** In progress (fixing bugs found by `TripFuzz.cpp` before the 1,000-trip ASan+UBSan run across all 9 routes)

## What was wrong
1. **Pause/menus during land transition (`FTripJourney::IsBetween()`) unpaused mid-transition or behind open pages** (`22ff6fed`):
   - `ARoadTrip::Press()` (`Game/Source/WipeoutBuggy/TripChoices.cpp:84`), `ARoadTrip::PauseTrip()` (`TripChoices.cpp:129`), and `ATripController`'s window-focus-loss handler (`TripController.cpp:32`) did not guard against `Journey.IsBetween()`.
   - Pressing `Esc` twice during a land transition opened Pause and then called `FTripPages::GoOn()` (`TripStop.cpp:46`), unpausing the world while `Journey.IsBetween()` was still true (reproduced by `tripfuzz --seed=1`).
   - Opening Garage (`Esc`, `G`) during a land transition let `FTripJourney::Between()` (`TripRoute.cpp:187`) unpause the world when the fade finished while `bPauseTrip` and `Pages` were still open (reproduced by `tripfuzz --seed=6`).

*(More findings added as each bug is reproduced, fixed, and turned into a regression test.)*

## What changed
- `e1dcbc8a`: Added `harness/TripFuzz.cpp` (`play tripfuzz <repo> [trips] [first_seed] | --seed=N | --regress`), wired into `harness/Main.cpp` and `harness/Makefile` (including `SAN=1` support for `-fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=undefined`).
- `22ff6fed`: Guarded `ARoadTrip::Press()`, `ARoadTrip::PauseTrip()`, and `ATripController` focus loss against `Journey.IsBetween()`, and guarded `SetGamePaused(false)` in `FTripJourney::Between()` and `FTripPages::GoOn()`. Added deterministic regression test `bug1` in `harness/TripFuzz.cpp`.

## How it was proven
- `./build/play tripfuzz .. --regress`: `0 failed` (includes `bug1`).
- `HARNESS_LOG=0 ./build/play tripfuzz .. --seed=1` and `--seed=6`: both pass cleanly after `22ff6fed` (failed before).
- `python3 names.py`: empty output.
- Full 1,000-trip ASan+UBSan run, `tripkeys`, `foes`, and `trip_count.py` sanity check pending remaining fixes.

## What stays unproven
- Real Unreal Editor / packaged Windows client rendering, audio, and GPU-specific paths (harness runs the game's C++ on its headless stand-in engine).
