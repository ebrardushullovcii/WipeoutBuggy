# Road Trip Job 2: All 15 Cars (VM 11 — 8 Cars) — Stopped Early

- **Branch:** `trip-jobs/02-all-cars-vm11`
- **Base commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd` (`origin/claude/project-thread-9mcjwf`)
- **Status:** Stopped on coordinator instruction ("the new content makes those numbers out of date") while cell 1 (`Buggy` on `CoastRoad` `Medium`, 200 trips) was still in flight; 0 completed cells were produced before stop. All count worker processes have been stopped cleanly.
- **Baseline checks on `bb7ded2a`:**
  - Fresh harness build (`make -j4 GAME=../Game/Source/WipeoutBuggy OUT=build`) succeeded.
  - `./build/play tripkeys ..` -> `0 failed`.
  - `./build/play foes ..` -> `0 failed`.
  - `python3 names.py` -> clean (no output).

## Shop & Car Cost Breakdown (from `data/trip_shop.csv` and `data/trip_cars.csv` at `bb7ded2a`)

Using `TripShop.cpp:24` (`RoundToInt(Price * Growth^Has / 10) * 10` at `Prices = 1`):

- **Global shop upgrades (16 items):** 15,650 gas money
- **Car tuning (`Tuning`, 5 levels per car):** 2,260 per car (33,900 across all 15 cars)
- **All 15 cars (`data/trip_cars.csv` prices):** 10,100 gas money (`Buggy` free + 14 purchasable cars)
- **Totals:**
  - Global shop + 1 car fully tuned: **17,910**
  - Global shop + all 15 cars (untuned): **25,750**
  - Global shop + all 15 cars + all 15 cars fully tuned: **59,650**
- **Unproven:** Per-car 200-trip win rates (`Medium` and `Hard + shop`) and measured gas money earned per trip were not completed before the stop order.
