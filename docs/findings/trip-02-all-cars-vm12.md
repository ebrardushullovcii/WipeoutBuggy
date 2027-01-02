# Road Trip — Job 02: All 15 Cars (VM 12 half)

- **Branch:** `trip-jobs/02-all-cars-vm12`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Pre-flight checks:** Fresh harness build (`make -j4 GAME=../Game/Source/WipeoutBuggy OUT=build`), `./build/play tripkeys ..` (`0 failed`), `./build/play foes ..` (`0 failed`), `python3 names.py` (clean, no output).
- **Scope:** 7 cars (`Dragster`, `StretchLimo`, `SnowCat`, `PopcornHarvester`, `RunawayPiano`, `LostLuggage`, `FlyingSaucer`) on `route=CoastRoad`:
  1. Medium without shop: `python3 trip_count.py player 200 Medium route=CoastRoad car=<Car>`
  2. Hard with everything bought: `python3 trip_count.py good 200 Hard route=CoastRoad car=<Car> shop`
- **Note:** `data/trip_cars.csv` is not modified on this branch; proposed `Health`, `Rank`, and `Price` changes will be added below as old → new once all cells finish.

## Measured Results (`route=CoastRoad`, 200 trips per cell)

| Car | Level | Driver | Shop | Won | Win % | Wrecked | Avg s | Avg lvl | Avg bosses | Elapsed | File |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `Dragster` | Medium | `player` | no | 106 / 200 | 53.0% | 95 | 1041 | 33.5 | 4.73 | 73.7m | `harness/counts/trip/car-Dragster-Medium.txt.gz` |
<!-- CELLS_END -->

## Health by Minute (per completed cell)

- **`Dragster` Medium (player):** `[99, 97, 94, 90, 90, 81, 79, 88, 78, 71, 87, 84, 80, 80, 83, 82, 75, 88, 86, 84, 83, 83]`
<!-- HEALTH_END -->

## Proposal for `Health`, `Rank`, and `Price` (old → new)

*Stopped after Cell 1 (`Dragster` Medium, 106/200 won, 53.0%) on coordinator instruction because newer Road Trip content superseded these baseline numbers. StretchLimo Medium was halted mid-cell and no partial file was committed.*
