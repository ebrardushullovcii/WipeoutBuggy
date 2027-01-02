# Road Trip — Job 01: All Routes on All Levels (Harvest, Cruise, LastCall)

- **Branch:** `trip-jobs/01-all-routes-vm9`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Scope:** 3 routes (`Harvest`, `Cruise`, `LastCall`) x 4 levels (`Medium` with `player`, `Easy` with `new`, `Hard` with `good`, `Wipeout` with `good` + `shop`), 200 trips per cell (`1340` s cap, default Buggy).
- **Reference targets:** Coast road without shop — beginner ~78% on Easy, average ~63% on Medium, good ~22% on Hard; other routes near ~50% on Medium; Wipeout for full-shop cars.
- **Note:** `data/trip_routes.csv` is being edited by the mode owner and is not modified on this branch; proposed old/new values are added below once all 12 cells are measured.

## Results Table

| Route | Level | Driver | Shop | Won | Win % | Wrecked | Mean s | Mean lvl | Mean bosses | When lost | Primary killer (last 20 s, losses) | Top damage share (last 20 s) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| Harvest | Medium | `player` | - | 31/58 *(running)* | 53.4% | 30 | 1071 | 40.1 | 4.9 | med 12.2m (<6m:0, 6-14m:20, 14-20m:4, 20m+:3) | CuckooKlaus (3), Trip Sneak (3), SurferKing (3), RubberSurfer (2) | CuckooKlaus 18%, SurferKing 16%, Surfer 8% |
| Harvest | Easy | `new` | - | *(pending)* | - | - | - | - | - | - | - | - |
| Harvest | Hard | `good` | - | *(pending)* | - | - | - | - | - | - | - | - |
| Harvest | Wipeout | `good` | shop | *(pending)* | - | - | - | - | - | - | - | - |
| Cruise | Medium | `player` | - | *(pending)* | - | - | - | - | - | - | - | - |
| Cruise | Easy | `new` | - | *(pending)* | - | - | - | - | - | - | - | - |
| Cruise | Hard | `good` | - | *(pending)* | - | - | - | - | - | - | - | - |
| Cruise | Wipeout | `good` | shop | *(pending)* | - | - | - | - | - | - | - | - |
| LastCall | Medium | `player` | - | *(pending)* | - | - | - | - | - | - | - | - |
| LastCall | Easy | `new` | - | *(pending)* | - | - | - | - | - | - | - | - |
| LastCall | Hard | `good` | - | *(pending)* | - | - | - | - | - | - | - | - |
| LastCall | Wipeout | `good` | shop | *(pending)* | - | - | - | - | - | - | - | - |

Progress: **0 / 12 cells** complete (200 trips each).

## Raw Row Archives

Each cell's `/tmp/trip-count.txt` rows are stored at `harness/counts/trip/<Route>-<Level>.txt.gz`.

## Verification

- Fresh harness build from `bb7ded2ace68c9b8822137da56039981180dfbfd` (`make -j$(nproc) GAME=../Game/Source/WipeoutBuggy OUT=build`).
- `./build/play tripkeys ..`: 0 failed.
- `./build/play foes ..`: 0 failed.
- `python3 names.py`: no output (all names clean for Windows).
- Unproven: Unreal Editor / Windows MSVC build, visual rendering, and human player feel.

## Status

Stopped per coordinator instruction (new Road Trip content superseded these numbers). Final captured snapshot: `Harvest` `Medium` (`player`, 200-trip run stopped at checkpoint above; raw rows in `harness/counts/trip/Harvest-Medium.txt.gz`). All count processes terminated.
