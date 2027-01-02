# Road Trip — Job 10: Jobs, Exits, Sights, and Land Events

- **Branch:** `trip-jobs/10-jobs-exits-sights-vm9`
- **Start commit:** `bb7ded2ace68c9b8822137da56039981180dfbfd` (`origin/claude/project-thread-9mcjwf`)
- **Scope:** All 20 jobs (`data/trip_jobs.csv`), all 5 exit perks (`TripRoute.cpp`), all 4 sight prizes across 24 sights (`data/trip_scenery.csv`, `TripStops.cpp`), all 11 land events (`data/trip_shows.csv`, `TripShows.cpp`), plus 10 proposed new jobs as rows for `data/trip_jobs.csv` proven doable with real driving.
- **Hands-off files untouched:** `WeaponShow.h`, `Arsenal.cpp`, `SeeCar.*`, `DriveCamera.cpp`, `TripFeel.cpp`, `TripHud.cpp`, `data/trip_routes.csv`, `data/trip_cars.csv`.

---

## 1. Code-Level Findings (Verified Against `bb7ded2ac`)

### A. F1 Setting Key Collision (`TripRouteTune.cpp:49` vs `TripFoesPage.cpp:136`)
- Both **"Jobs on the road"** (`FTripJobs::bOn`, `TripRouteTune.cpp:49`) and **"Enemies do their own tricks"** (`TripSettings::bJobs`, `TripFoesPage.cpp:136`) save under the exact same key `"TripJobs"`. Toggling road jobs off in F1 silently disables enemy tricks on next load, and vice versa.

### B. Jobs (`TripJobs.cpp`, `data/trip_jobs.csv`)
- **Payout asymmetry — `Money` jobs are severely underpaid (`TripJobs.cpp:144`, `TripMoney.cpp:9,47`):**
  - A `Money` job spawns `18` coins (`40` on every 3rd big job) in a `7 m` (`11 m` big) ring `22 m` ahead of the car. Each coin is worth `0.5 + minutes * 0.06` (`0.5–1.7` gas money), so the entire ring totals `~10–30` gas money (`~25–60` big), AND with a base pickup reach of `3.2 m` (`TripMoney.cpp:47`), a car driving straight through collects less than half unless it loops back.
  - Meanwhile, passive road coin trails (`FTripMoney::Trail`, `TripMoney.cpp:11-24,40`) drop `8–12` coins every `14–20 s` (`~35 coins/min`) for free, and shop upgrades cost `60–900` (`data/trip_shop.csv`). Compared to `Chest` (1–5 upgrades), `Stars` (a full level + 10% heal), or `Repair` (full 100% heal), `Money` jobs (`IceForTheBar`, `RunawayPumpkins`, `ClearTheRunway`, `Spotlight`) pay roughly 15 seconds of passive road trails.
- **Prize gaps across lands:** Only 2 of 20 jobs pay `Repair` (`LostTourists`, `SkiSchool`), leaving `Dam`, `Corn`, and `Moon` with **zero `Repair`-prize jobs**.
- **Kind coverage gaps:** `Drift` (`SkidMarks`), `Follow` (`Spotlight`), and `Air` (`LowOrbit`) have only 1 job each; `Ram` and `Clean` have only 2.
- **`Deliver` ignores CSV `Seconds` (`TripJobs.cpp:96-98`):** All 5 `Deliver` rows specify `Seconds = 0` and compute `Full = Far / 11 + 8` (`28.9–37.1 s` for `230–320 m`), which a buggy at `12–15 m/s` clears comfortably.

### C. Exit Perks (`TripRoute.cpp`, `TripExits.cpp`)
- **5 perks:** `Chest` (1 golden chest), `Repair` (full heal, guaranteed on one gate whenever `Health < 50%`), `Stars` (1 whole level), `Money` (24 coins in a `9 m` ring `35 m` ahead), `Crowded` (`1.3x` crowd density + `1.4x` XP for the next stretch).
- **`Money` exit perk is worthless relative to the other 4 (`TripRoute.cpp:244`):** `24` coins (`~15–40` gas money, scattered across an `18 m`-wide ring right as the car launches out of the gate at `17 m/s` with full boost) vs a Golden Chest (3–5 permanent upgrades), Full Repair, Whole Level, or `+40% XP` for an entire ~3-minute stretch.

### D. Sights & Prizes (`TripStops.cpp`, `TripGround.cpp:858-867`, `data/trip_scenery.csv`)
- **Completed sight suppresses pointer to next undone sight (`TripGround.cpp:858-867` + `TripStops.cpp:18-20`):** `NearestSight()` returns the closest sight in `Sights` **including patches already in `DoneStops`**. `TripStops.cpp:20` then returns early with `StopName` empty, hiding the HUD/edge-arrow to the next undone sight until the player drives past the midpoint toward another zone.
- **Uneven sight prize coverage (`data/trip_scenery.csv:2-25`):**
  - `Chest`: all 8 lands (8 sights).
  - `Repair` (`+35%` HP on completion, on top of gradual `bNeedsFix` healing up to `+50%` while holding): missing from `Redwater`, `Ship`, and `Corn`.
  - `Stars` (`14 * 6% = 84%` of a level dropped in a `9 m` ring): missing from `Coast` and `Airport`.
  - `Boost` (full boost + `FireNow()` + `26 m` blast of `60 + 20 * WaveNow`): missing from `Coast`, `Dam`, and `Ski`.
- **Risk/reward imbalance:** Holding `4.0 s` (`TripSettings::Hold`) inside a `27–37 m` yard while swarmed is worthwhile for a Golden `Chest` or emergency `bNeedsFix` healing, marginal for `Stars` (`< 1` level requiring a second lap around a `9 m` ring), and weak for `Boost` (short temporary burst).

### E. Eleven Land Events (`TripShows.cpp`, `data/trip_shows.csv`)
- **Second event in 2-event lands is starved (`TripShows.cpp:39-44, 241-249`):** `NewLand()` resets `Turn = 0`, so on `Moon` (`CheeseRain`/`WhyLever`), `Redwater` (`FlashFlood`/`Geysers`), and `Ski` (`Avalanche`/`SnowHead`), the first event always fires first (`~22 s`). Whenever `Next` hits `0` during a boss fight (`Trip.BossId`) or a `TripLands` minute-theme event (`HasShow()`, active ~25% of land-theme minutes), `Next` still resets to a full `55 * [0.85..1.15] s` instead of retrying shortly after.
- **`WhyLever` warning circle is 4x too small in radius (`TripShows.cpp:127` vs `214`):** Line 127 draws the warning circle at `S.Half * 0.25 = 15 m`, while line 214 triggers on `S.Half = 60 m` (16x the warned area). Because `HurtsCar = 0`, it is harmless to the car (free launch + `0.15` boost), though surfers far outside the drawn circle fly up.
- **Flat unscaled jump-over bonuses (`TripShows.cpp:193, 200`):** Jumping over a wave pays flat `5 XP` (`+0.3` boost) and hitting the `IceCube` ramp pays flat `10 XP` (`+0.5` boost) — negligible past minute 3 when levels cost hundreds of XP.

---

## 2. Empirical Measurements (Pending Harness Run)

*(Measurements from `play jobaudit` across all 9 routes and `play jobprove` across all 20 existing + 10 proposed jobs will be filled in as soon as the fresh harness build completes.)*
