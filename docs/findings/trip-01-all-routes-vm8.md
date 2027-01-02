# Road Trip Job 01 — All Routes on All Levels (Partial — Stopped)

- **Branch & commit:** `trip-jobs/01-all-routes-vm8` from `bb7ded2ace68c9b8822137da56039981180dfbfd`
- **Status:** **Stopped on coordinator's order** (new content on `claude/project-thread-9mcjwf` made counts on `bb7ded2a` out of date). Pushing the partial results collected so far and ending the count as instructed.
- **No game code or `data/trip_routes.csv` was modified.**

## Partial Table (CoastRoad, RedDust, Sluice)

| Route | Level | Driver | Shop | Trips | Wins | Win % | Median loss (min) | Top causes of loss (`last` / `by`) | Raw file |
|---|---|---|---|---:|---:|---:|---:|---|---|
| CoastRoad | Medium | `player` | no | 47/200 | 24 | 51.1% | 13.0 | Surfer (265), CarHunter (173), Trip SharkRider (82), Trip LordThermidor (74), SurferNoodles (69), Trip MelonDad (59) | `harness/counts/trip/CoastRoad-Medium.txt.gz` |
| CoastRoad | Easy | `new` | no | 0/200 | — | — | — | stopped before start | — |
| CoastRoad | Hard | `good` | no | 0/200 | — | — | — | stopped before start | — |
| CoastRoad | Wipeout | `good` | yes | 0/200 | — | — | — | stopped before start | — |
| RedDust | Medium / Easy / Hard / Wipeout | — | — | 0/200 | — | — | — | stopped before start | — |
| Sluice | Medium / Easy / Hard / Wipeout | — | — | 0/200 | — | — | — | stopped before start | — |

## Notes

- First 24 trips on `CoastRoad` Medium (`player`, seeds 1–24): **13/24 wins (54.2%)**.
- All 47 completed rows (`seeds 1..47`) are preserved in `harness/counts/trip/CoastRoad-Medium.txt.gz`.
- **What was proven:** Baseline harness build at `bb7ded2a` passed `./build/play tripkeys ..` (`0 failed`), `./build/play foes ..` (`0 failed`), and `python3 names.py` (clean); 47 trips of `CoastRoad Medium` completed cleanly.
- **What stays unproven:** The remaining 153 trips of `CoastRoad Medium` and all remaining 11 cells (stopped per coordinator instructions). No `data/trip_routes.csv` number changes are proposed from a partial 47-trip sample.
