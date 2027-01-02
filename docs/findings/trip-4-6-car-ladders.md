# Road Trip List 4, Job 6: Cars on Their Ladders

- **Branch:** `trip-jobs/4-6-car-ladders`
- **Start commit:** `18c58f3a47e722a68b59737e2c6fde0ecd2ed057` (`origin/claude/project-thread-9mcjwf`)
- **Status:** In progress — bug fix committed and verified; 30-rule person-driver audit (`regular` + `fan`) complete across all 15 cars; 15-car × 3-step (`0, 5, 10`) × 60-trip Medium balance matrix underway in resumable batches (`harness/counts/trip-4-6-car-ladders.jsonl`).

---

## 1. Real Bug Fixed

### `MonsterTruck` step-10 growth (`Growth spurt`) and `WideLoad` were overwritten and shrunk by `GiantMode`
- **Commit:** `532c730ca` (`Road Trip: keep MonsterTruck step-10 growth and WideLoad when GiantMode is picked`)
- **Files changed:** `Game/Source/WipeoutBuggy/TripCarRules.cpp` (1 line), `Game/Source/WipeoutBuggy/TripMeta.cpp` (2 lines), `harness/TripLadderAuditTests.cpp` (regression test). Normal rounds and races are untouched (`TripCarRules.cpp` and `TripMeta.cpp` run only in Road Trip).
- **What was wrong:** `FTripCarRules::Stats` (`TripCarRules.cpp:550`) emitted `"CarSize"` into `Sums`, which `TripMeta::AddUp` passed through `AFinds::Blessings` before `FLoadout::Recount()` (`Loadout.cpp:118-126`) processed `Effects`. Because `Loadout.cpp:111` replaces `Power.CarSize = V`, picking `GiantMode` lv 1 (`1.25x`) **shrank** a grown step-10 `MonsterTruck` (`N = 5`, `1.45x`) down to `1.25x` (and also shrank `WideLoad` + `MonsterTruck` from `1.75x` down to `1.25x`), leaving `Growth spurt` completely invisible whenever `GiantMode` was owned.
- **What changed:** `TripCarRules.cpp:550` now emits additive `"CarSizeMore"` (`0.09f * R.N`). After `Load.Recount()`, `TripMeta::AddUp` preserves `max(Load.Power.CarSize, Sums["CarSize"])` and adds `CarSizeMore` (scaled by `2/3` when already oversized, preserving the exact `1.45x` solo and `1.75x` `WideLoad` values while stacking cleanly onto `GiantMode` -> `1.55x` at lv 1).
- **Proof (`./harness/build/play tripmore . ladderaudit`):**
  - Before fix: `MonsterTruck N=5` alone = `1.45x`; `+ GiantMode lv1` = **`1.25x`** (shrank by `-0.20x`, failed assertion).
  - After fix: `MonsterTruck N=5` alone = `1.45x`; `+ GiantMode lv1` = **`1.55x`**; `+ GiantMode lv1 + WideLoad` = **`1.75x`** (`0 failed`).
  - Also verified `0 failed` on `./harness/build/play tripmore . ladders`, `./harness/build/play tripkeys .`, `./harness/build/play foes .`, and clean `python3 harness/names.py`.

---

## 2. Do All 30 Step-5 and Step-10 Rules Go Off, and Does a Person Notice?

Measured on `CoastRoad`, `Medium`, no shop (`DriverStep=0`, `CarStep=10` so both step-5 and step-10 rules are active) using the human-like person drivers (`regular` for all 15 cars; `fan` for the drift/doughnut-gated cars `Buggy`, `SnowCat`, `TowTruck` because `TripPerson.cpp:94` sets `bUsesDrift = false` on `regular` and `evening`).

### Summary Findings on Person Drivers
1. **All 30 rules fire in live person trips**, once you include a person who drifts (`fan`). On `regular` (a player who never presses Space to drift), **26 of 30 rules fire in 100% of trips**, `LostLuggage5` fires in **75%** (median 7.5/trip), `TowTruck5` fires in **25%** (median 0.0), and the **3 drift-gated rules (`Buggy5`, `Buggy10`, `SnowCat5`) fire 0%**.
2. **Rules a casual/regular person will NOT notice unless they drift or spin:**
   - **`Buggy` step 5 (*Bow wave*) & step 10 (*Full house*)**: **0 fires** on `regular` (12 trips) because `regular` never drifts; **353 / 16 fires/trip** on `fan` (4 trips). A player who doesn't drift gets zero effect from either of the starter car's two signature rules!
   - **`SnowCat` step 5 (*Snow spray*)**: **0 fires** on `regular` (4 trips); **404 fires/trip** on `fan` (4 trips). Note that `SnowCat` step 10 (*Ice breaker*) still fires **100% (median 33.5/trip)** on `regular` because `SnowCat`'s per-level `HitSlow` chills surfers on weapon hits before ramming.
   - **`TowTruck` step 5 (*Roadside help*, full circle heals 7%)**: only **1 fire across 4 `regular` trips** (25%, median 0.0); **5.5 fires/trip** on `fan` (100%). Players who don't deliberately spin doughnuts rarely see it.
3. **Rules that fire very frequently and stand out clearly (highest visibility / damage share):**
   - **`PopcornHarvester` step 5 (*Hot corn*, med 681.5) & step 10 (*Full pot*, med 189.5)**: **8.0% average share of ALL trip damage** (6%–13%, reaching #3 damage source on seed 3) even with `Value = 0.35` in `data/trip_ranks.csv`, because late-game 90-kill thresholds are hit every ~7 s so `Full pot` rains popcorn nearly non-stop.
   - **`Motorcycle` step 5 (*Thread the needle*, med 699 heals/trip) & step 10 (*Live wire*, med 15,414 zaps/trip)**: **4.8% damage share**, constant electric bolts + `-30%` damage taken, and 600–1,992 near-miss heals (`0.6%` max HP each) per full trip.
   - **`MonsterTruck` step 5 (*Belly flop*, med 40) & step 10 (*Growth spurt*, med 16.5)**: **4.2% damage share** + highly visible car growth up to `1.45x` (now also stacking with `GiantMode`).
   - **`SwanBoat` step 5 (*Mind the swan*, med 177.5) & step 10 (*Swan lake*, med 109)**: **4.2% damage share** + visible lakes/slow/boost pools.
   - **`FlyingSaucer` step 5 (*Pick-up line*, med 75.5) & step 10 (*Beam me up*, med 20.5 flips/trip)**: **3.8% damage share** + green tractor beams and up to `+36%` weapon damage.
4. **Rules that fire reliably, with modest direct damage (`Ranks%` <= 1.2%) but noticeable utility or visuals:**
   - **`Dragster` step 5 (*Burnout*, med 6/trip) & step 10 (*Shift up*, med 49.5/trip)**: even without intentional stops, getting bogged in crowds triggers Burnout ~6 times/trip (full boost + blast + `+35%` dmg); Shift up booms every 300 m (`+30%` FireRate at gear 6).
   - **`Lawnmower` step 5 (*Clippings*, med 164.5) & step 10 (*Crop circle*, med 24)**: both fire reliably even on `regular`, though `Ranks` stays below top-9 damage share (`0.0%` reported in top-9 `dealt`).
   - **`LostLuggage` step 5 (*Lost and found*, 75%, med 7.5) & step 10 (*Wrong label*, 100%, med 33 swaps/trip)**: even without AI steering specifically toward suitcases, a regular driver hits ~7.5 suitcases/trip and cycles through ~10 different borrowed step-5 rules per full trip.

### Per-Car Rule Audit Table (`CoastRoad`, `Medium`, `CarStep=10`, no shop)

| Car | Driver (N) | Step 5 Rule | S5 Fire% (Med) | Step 10 Rule | S10 Fire% (Med) | `Ranks` Dmg% | Person Noticeability |
|---|---|---|---:|---|---:|---:|---|
| `Buggy` | `regular` (12) | Bow wave (drift) | 0% (0.0) | Full house (drift+air+boost+5 rams) | 0% (0.0) | 0.0% | **Invisible to non-drifters** |
| `Buggy` | `fan` (4) | Bow wave (drift) | 100% (353.0) | Full house | 100% (16.0) | 1.8% | Very noticeable for drifters |
| `Motorcycle` | `regular` (4) | Thread the needle (shaves) | 100% (699.0) | Live wire (top speed zaps) | 100% (15414.0) | 4.8% | Constant bolts & heals; very strong |
| `MonsterTruck` | `regular` (4) | Belly flop (landing) | 100% (40.0) | Growth spurt (25 rams -> size) | 100% (16.5) | 4.2% | Clear stomps & size growth |
| `TowTruck` | `regular` (4) | Roadside help (doughnut) | 25% (0.0) | On the hook (wrecking ball) | 100% (145.5) | 0.8% | S5 rare unless spinning; S10 constant |
| `TowTruck` | `fan` (4) | Roadside help (doughnut) | 100% (5.5) | On the hook | 100% (160.0) | 0.2% | S5 noticeable for drifters |
| `IceCreamTruck` | `regular` (4) | Free samples (whirlpool) | 100% (74.0) | Three flavors (7s cycle) | 100% (178.0) | 2.8% | Constant cones, chill & heals |
| `Lawnmower` | `regular` (4) | Clippings (4 rams) | 100% (164.5) | Crop circle (closed loop) | 100% (24.0) | 0.0% | Frequent visuals; low share of late dmg |
| `BumperCar` | `regular` (4) | Billiards (3 rams) | 100% (316.5) | Jackpot (40 rams streak) | 100% (61.0) | 2.5% | Constant balls, confetti & money |
| `SwanBoat` | `regular` (4) | Mind the swan (20 stars) | 100% (177.5) | Swan lake (clean landing) | 100% (109.0) | 4.2% | Frequent honks & visible lakes |
| `Dragster` | `regular` (4) | Burnout (stop -> speed) | 100% (6.0) | Shift up (300 m gear) | 100% (49.5) | 0.5% | Occasional burnouts; constant gear booms |
| `StretchLimo` | `regular` (4) | Red carpet (level up) | 100% (34.5) | Guest list (14s unhurt) | 100% (44.5) | 1.2% | Clear level blasts & guest stars |
| `SnowCat` | `regular` (4) | Snow spray (drift freeze) | 0% (0.0) | Ice breaker (ram chilled) | 100% (33.5) | 0.0% | **S5 invisible to non-drifters**; S10 fires via `HitSlow` |
| `SnowCat` | `fan` (4) | Snow spray (drift freeze) | 100% (404.0) | Ice breaker | 100% (28.5) | 0.0% | Constant freeze rings for drifters |
| `PopcornHarvester` | `regular` (4) | Hot corn (boost trail) | 100% (681.5) | Full pot (90 kills rain) | 100% (189.5) | 8.0% | Very strong; nearly nonstop late rain |
| `RunawayPiano` | `regular` (4) | Scales (8 rams chord) | 100% (54.0) | Crescendo (10 rams fire rate) | 100% (64.0) | 2.8% | Audible musical scales & faster firing |
| `LostLuggage` | `regular` (4) | Lost and found (suitcase) | 75% (7.5) | Wrong label (30s borrow) | 100% (33.0) | 1.2% | Fun surprises; cycles ~10 rules/trip |
| `FlyingSaucer` | `regular` (4) | Pick-up line (air beam) | 100% (75.5) | Beam me up (flips) | 100% (20.5) | 3.8% | Clear beams & noticeable flip abductions |

*(Note: `Ranks Dmg%` comes from `dealt` in `TripRuns.cpp:91`, which reports the top 9 damage sources rounded to whole percent; `0.0%` means `Ranks` fell outside the top 9 damage sources in those trips.)*

---

## 3. Win-Rate Balance Matrix (Step 0 vs Step 5 vs Step 10, `Medium`, `CoastRoad`, no shop)

Driver calibration on `Buggy` (`CoastRoad`, `Medium`, no shop, commit `18c58f3a4` + `532c730ca`):
- `regular` (non-drifting person): Step 0 = `18.8% (6/32)`, Step 10 = `33.3% (4/12)` (`Buggy5`/`Buggy10` = `0`).
- `fan` (drifting person): Step 0 = `91.7% (11/12)`, Step 10 = `100.0% (4/4)` (saturated above 80%).
- `player` (no `TRIP_TRICKS`): Step 0 = `33.3% (4/12)`, Step 10 = `33.3% (4/12)` (`Buggy5`/`Buggy10` = `0`).
- `player+tricks` (`TRIP_TRICKS=1`, drifts/circles/stops so all 30 car rules fire): Step 0 = `50.0% (2/4)`, Step 10 = `25.0% (1/4)` (`Buggy5` med 183.5, `Buggy10` med 7.0).

Full 15-car × 3-step (`0, 5, 10`) × 60-trip counts on `player+tricks` are currently running in resumable batches and appended to `harness/counts/trip-4-6-car-ladders.jsonl`. Table and old/new `data/trip_ranks.csv` / `data/trip_cars.csv` proposals will be filled in as waves complete.

---

## 4. What Is Proven vs Unproven So Far
- **Proven:**
  - `MonsterTruck` step-10 + `GiantMode` + `WideLoad` `CarSize` stacking bug fixed and verified (`0 failed` on `ladderaudit`, `ladders`, `tripkeys`, `foes`, `names.py`).
  - All 30 car rules verified in live person trips (`regular` across all 15 cars, `fan` across the 3 drift/doughnut cars `Buggy`, `SnowCat`, `TowTruck`).
- **In progress / unproven:**
  - 60-trip per-cell win-rate matrix across all 15 cars × 3 steps (`0, 5, 10`) — currently building up from Wave 1 (12 trips/cell) toward 60 trips/cell.
  - Visual/audio feel in Unreal (harness tests rules, physics, and numbers without rendering).
