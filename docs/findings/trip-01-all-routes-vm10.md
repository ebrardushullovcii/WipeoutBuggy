# Road Trip Job 1: All routes on all levels (`WorldTour`, `MoonShot`, `SnowChains`)

- **Branch:** `trip-jobs/01-all-routes-vm10`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Baseline checks:** fresh harness build (`make -j4 GAME=../Game/Source/WipeoutBuggy OUT=build`), `./build/play tripkeys ..` -> `0 failed`, `./build/play foes ..` -> `0 failed`, `python3 names.py` -> clean (empty).
- **Drivers & levels:** `Easy` (`new`, no shop), `Medium` (`player`, no shop), `Hard` (`good`, no shop), `Wipeout` (`good`, `shop`), 200 trips per cell, Buggy, `1340` s horizon (`harness/trip_count.py` settings).
- **Target balance (for reference):** CoastRoad without shop — beginner 78% Easy, average 63% Medium, good 22% Hard; other routes near ~50% on Medium; Wipeout tuned for full-shop `good` driver.
- **Note:** `data/trip_routes.csv` is currently being edited by the mode owner, so it is untouched on this branch; proposed old -> new values will be added below once all 12 cells are complete.

## Results (12 cells, 200 trips each)

| Route | Level | Driver | Shop | Won | Win % | Wrecked | Mean s | Mean lvl | Mean bosses | Lost when (median / IQR min, boss stage) | Lost to (top final-20s killers, % of wrecks) | Raw rows |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
