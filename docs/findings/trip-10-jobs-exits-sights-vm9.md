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
- **`Stars` jobs underpay — they only top off the current bar (`TripJobs.cpp:142`):**
  - `PrizeTitle("Stars", bBig)` promises `"A whole level"` (or `"Two levels"` on every 3rd big job, `TripJobs.cpp:41`).
  - The actual payout is `Trip.TakeStars(float(FMath::Max(Trip.Need() - Trip.Xp, 1)) * (bBig ? 2.1f : 1.f) * Pay, 0)`. Because it uses `Need() - Xp` instead of `Need()` (and `ARoundGame::TakeStars` adds directly to `Xp` without `Journey.XpNow()`), a player finishing a normal `Stars` job at 80% XP receives only **20% of a level** (down to `1 XP` at `Need() - 1`), and a big `"Two levels"` job at 90% XP pays `2.1 * 10% = 21%` of a level (not even one full level past the boundary, let alone two).
- **Payout asymmetry — `Money` jobs are severely underpaid (`TripJobs.cpp:144`, `TripMoney.cpp:9,30,47`):**
  - A `Money` job spawns `18` coins (`40` on every 3rd big job) alternating at `R = 7 m` and `4.2 m` (`11 m` and `6.6 m` big) `22 m` ahead of the car (`TripMoney.cpp:30`). With base pickup reach `3.2 m` (`TripMoney.cpp:47`), a car driving straight through the exact center of the burst misses **all 18 coins** (`4.2 m > 3.2 m`) unless it loops back or has pickup-radius upgrades!
  - Even collecting every coin pays only `18 * (0.5 + minutes * 0.06)` = `~10–30` gas money (`~25–60` big), while free passive road trails (`FTripMoney::Trail`, `TripMoney.cpp:11-24,40`) drop `8–12` coins every `14–20 s` (`~35 coins/min`) and shop upgrades cost `60–900` (`data/trip_shop.csv`).
- **Offer frequency skew (`data/trip_jobs.csv`, `TripJobs.cpp:68-74`):**
  - `Offer()` picks uniformly from allowed jobs for the current land (excluding `Last`). Because 5 jobs have `Lands = All` (`BowlingNight`, `DrivingTest`, `FreshPaint`, `SkidMarks`, `Spotlight`), those 5 account for **53.3%** of all offers across equal land time, while the two 1-land jobs (`SkiSchool` 1.25%, `MoonRocks` 1.39%) appear **8.5x less often**.
  - On the default `CoastRoad` route (`Coast|Dam|Redwater|Corn|Ship|Airport`), **4 of 20 jobs** (`CheeseSample`, `MoonRocks`, `SkiSchool`, and `LowOrbit` — the entire `Air` kind) can never appear during a normal 20-minute trip.
- **Prize and kind coverage gaps:** Only 2 of 20 jobs pay `Repair` (`LostTourists`, `SkiSchool`), leaving `Dam`, `Corn`, and `Moon` with **zero `Repair`-prize jobs**. `Drift` (`SkidMarks`), `Follow` (`Spotlight`), and `Air` (`LowOrbit`) have only 1 job each; `Ram` and `Clean` have only 2.
- **`Deliver` ignores CSV `Seconds` (`TripJobs.cpp:96-98`):** All 5 `Deliver` rows specify `Seconds = 0` and compute `Full = Far / 11 + 8` (`28.9–37.1 s` for `230–320 m`), which a buggy at `12–15 m/s` clears comfortably.
- **`Rings` time refund snowballs (`TripJobs.cpp:109, 187`):** Rings are spaced `48 m` apart (`3.2–4.0 s` at cruise speed) and each ring adds `+5.5 s` (capped at `1.4 * Full`), so once the player clears ring 1 the timer grows after every ring.
- **Open exits suppress road jobs (`TripJobs.cpp:160, 169`):** While exit gates are open (`Trip.Journey.IsOpen()`), any pending offer is cancelled and no new jobs are offered until the player takes an exit (or the next boss closes the gates, `TripRoute.cpp:127`).

### C. Exit Perks (`TripRoute.cpp`, `TripExits.cpp`)
- **5 perks:** `Chest` (1 golden chest, `TripRoute.cpp:241`), `Repair` (full heal, guaranteed on one gate whenever `Health < 50%`, `TripRoute.cpp:152-153, 242`), `Stars` (tops off to next level, `TripRoute.cpp:243`), `Money` (24 coins in a `9 m / 5.4 m` ring `35 m` ahead, `TripRoute.cpp:244`), `Crowded` (`1.3x` crowd density + `1.4x` XP for the next stretch, `TripRoute.h:84,86`, `TripRoute.cpp:226`).
- **`Stars` exit perk has the same `Need() - Xp` underpay bug (`TripRoute.cpp:215-217, 243`):** `Arrive()` sweeps all dropped XP stars on the ground right before `Reward()` runs, leaving `Trip.Xp` at an arbitrary fraction of the bar. `ETripPerk::Stars` then pays `Max(Need() - Xp, 1)` instead of `Need()`, averaging roughly **half a level** (down to `1 XP` if `Arrive()` pushed XP to `Need() - 1`).
- **`Money` exit perk is worthless relative to the other 4 (`TripRoute.cpp:190-191, 244`, `TripMoney.cpp:30,47`):** Spawns `24` coins at `R = 9 m` / `5.4 m` `35 m` ahead right as the car launches out of the gate at `17 m/s` with full boost. At base `3.2 m` reach, driving straight through collects **0 coins** (`5.4 m > 3.2 m`); even full pickup yields only `~15–40` gas money vs a Golden Chest (3–5 upgrades), Full Repair, Level, or `+40% XP` for an entire ~3-minute stretch.

### D. Sights & Prizes (`TripStops.cpp`, `TripGround.cpp:858-867`, `data/trip_scenery.csv`)
- **Completed sight suppresses pointer to next undone sight (`TripGround.cpp:858-867` + `TripStops.cpp:18-20`):** `NearestSight()` returns the closest sight in `Sights` **including patches already in `DoneStops`** (whereas `VisitSight()` at `TripStops.cpp:134` correctly skips `DoneStops`). `TripStops.cpp:20` then returns early with `StopName` empty, hiding the HUD/edge-arrow to the next undone sight until the player drives past the midpoint toward another zone.
- **Uneven sight prize coverage (`data/trip_scenery.csv:2-25`):**
  - `Chest`: all 8 lands (8 sights).
  - `Repair` (`+35%` HP on completion, `TripStops.cpp:54`): missing from `Redwater`, `Ship`, and `Corn` (5 sights total). Note that any sight — regardless of prize — also provides up to `+50%` gradual repair while `bNeedsFix` is active (`Health < 50%` hysteresis to `90%`, `TripStops.cpp:14, 38`).
  - `Stars` (`14 * 6% = 84%` of a level dropped in a `9 m` ring, `TripStops.cpp:60-65`): missing from `Coast` and `Airport` (6 sights total).
  - `Boost` (full boost + `FireNow()` + `26 m` blast of `60 + 20 * WaveNow`, `TripStops.cpp:55`): missing from `Coast`, `Dam`, and `Ski` (5 sights total).
- **Risk/reward imbalance:** Holding `4.0 s` (`TripSettings::Hold`) inside a `27–37 m` yard while swarmed is strong for `Chest` (Golden Chest) or emergency `bNeedsFix` healing, weaker for `Stars` (`0.84` level requiring a second lap around a `9 m` ring), and weak for `Boost` (short burst + flat blast).

### E. Eleven Land Events (`TripShows.cpp`, `data/trip_shows.csv`)
- **Second event in 2-event lands is starved (`TripShows.cpp:39-44, 241-249`):** `NewLand()` resets `Turn = 0`, so on `Moon` (`CheeseRain`/`WhyLever`), `Redwater` (`FlashFlood`/`Geysers`), and `Ski` (`Avalanche`/`SnowHead`), the first event always fires first (`~22 s`). Whenever `Next` hits `0` while a boss is alive (`Trip.BossId`) or an enemy land-pattern is running (`Trip.Enemies().HasShow()`, `TripFoes.h:225`), `Next` still resets to a full `55 * [0.85..1.15] s` instead of retrying shortly after.
- **`WhyLever` warning circle is 4x too small in radius (`TripShows.cpp:127` vs `214`):** Line 127 draws the warning circle at `S.Half * 0.25 = 15 m`, while line 214 triggers on `S.Half = 60 m` (16x the warned area). Because `HurtsCar = 0`, it is harmless to the car (free launch + `0.15` boost), though surfers far outside the drawn circle fly up.
- **Flat unscaled jump-over bonuses (`TripShows.cpp:193, 200`, `TripChoices.cpp:14`):** Jumping over a wave pays flat `5 XP` (`+0.3` boost) and hitting the `IceCube` ramp pays flat `10 XP` (`+0.5` boost). Since `Need()` scales to `120–9,540 XP` by levels 5–29, `5–10 XP` is negligible (`< 0.1%` of a level) past minute 3.
- **`Solid` events cannot be jumped over cleanly (`TripShows.cpp:198`):** `bOver` requires `Up > S.Tall * 100.f` (`9–13 m` for `Combine`, `Flight9`, `SnowHead`, `IceCube`), unreachable by normal jumps; only `IceCube` has a dedicated front ramp (`TripShows.cpp:188-195`, requires head-on approach within `±4.3 m` at `> 5 m/s`).

---

## 2. Real-Physics Doability Proofs (`play jobprove`)

Every job below was tested by driving a real buggy with `TripJobAudit.cpp` (`DriveForJob`, no teleporting or cheats, 60 Hz physics, 12 s warmup, rotating across all allowed lands):
- Existing 20 jobs: `./build/play jobprove .. 8` (8 seeds each) -> `0 jobs with 0 wins`.
- Proposed 10 jobs: `python3 trip_job_audit.py propose 8` (plus updated `DuneHopper` with 9 seeds = 3 per land) -> `0 jobs with 0 wins`, **every proposed job wins on every listed land**.

### Existing 20 Jobs (`data/trip_jobs.csv`)

| Name | Kind | Need | Sec | Prize | Won | AvgDur | AvgProg | Per-Land Proof | Assessment |
|---|---|---:|---:|---|---:|---:|---:|---|---|
| `HotPizza` | Deliver | 1 | 0 (29–37) | Chest | 8/8 | 16.7 s | 100% | Airport 2/2, Coast 3/3, Corn 3/3 | Very easy (~50% of budget) |
| `IceForTheBar` | Deliver | 1 | 0 (29–37) | Money | 8/8 | 15.3 s | 100% | Coast 2/2, Redwater 3/3, Ship 3/3 | Easy + **worthless prize** |
| `LostSuitcase` | Deliver | 1 | 0 (29–37) | Chest | 8/8 | 15.7 s | 100% | Airport 4/4, Ship 4/4 | Very easy (~50% of budget) |
| `SnowTires` | Deliver | 1 | 0 (29–37) | Chest | 8/8 | 17.9 s | 100% | Dam 4/4, Ski 4/4 | Very easy (~55% of budget) |
| `CheeseSample` | Deliver | 1 | 0 (29–37) | Stars | 8/8 | 17.3 s | 100% | Moon 4/4, Ski 4/4 | Easy; `Stars` underpays |
| `LostTourists` | Collect | 4 | 56 | Repair | 8/8 | 18.1 s | 100% | Airport 2/2, Coast 2/2, Redwater 2/2, Ship 2/2 | **Trivial timer** (32% of 56 s) |
| `EscapedDucks` | Collect | 5 | 62 | Chest | 7/8 | 28.0 s | 98% | Coast 3/3, Dam 2/3, Ship 2/2 | Generous timer (45% of 62 s) |
| `RunawayPumpkins` | Collect | 5 | 62 | Money | 8/8 | 21.4 s | 100% | Corn 4/4, Redwater 4/4 | Generous timer + **worthless prize** |
| `MoonRocks` | Collect | 4 | 58 | Stars | 8/8 | 20.6 s | 100% | Moon 8/8 | Generous timer (36% of 58 s); rare (1.4%) |
| `SkiSchool` | Collect | 4 | 58 | Repair | 8/8 | 20.5 s | 100% | Ski 8/8 | Generous timer (35% of 58 s); rarest (1.25%) |
| `Slalom` | Rings | 8 | 11 (+5.5/r) | Chest | 8/8 | 23.6 s | 100% | Coast 3/3, Redwater 2/2, Ski 3/3 | Fun pacing; refund snowballs |
| `QualifyingLap` | Rings | 8 | 11 (+5.5/r) | Stars | 7/8 | 20.1 s | 88% | Airport 2/2, Corn 1/2, Dam 2/2, Redwater 2/2 | Good pacing; Corn obstacle can snag ring 1 |
| `OrbitRun` | Rings | 7 | 12 (+5.5/r) | Chest | 8/8 | 21.4 s | 100% | Moon 4/4, Ship 4/4 | Easy (7 rings, 12 s start) |
| `BowlingNight` | Ram | 24 | 30 | Chest | 5/8 | 22.3 s | 90% | Coast/Corn/Moon/Ship/Ski 1/1; Airport/Dam/Redwater 0/1 | Fairly demanding early; easier in late crowds |
| `ClearTheRunway` | Ram | 30 | 32 | Money | 2/8 | 28.2 s | 59% | Ship 2/4, Airport 0/4 | **Hardest job + worst prize (`Money`)** |
| `DrivingTest` | Clean | 1 | 12 | Stars | 8/8 | 12.0 s | 100% | All 8 lands 1/1 | Easy in minute 0; much harder in late crowds |
| `FreshPaint` | Clean | 1 | 16 | Chest | 6/8 | 15.2 s | 75% | 6/8 lands 1/1 (Dam 0/1, Ship 0/1) | Good challenge |
| `SkidMarks` | Drift | 6 | 34 | Chest | 8/8 | 6.0 s | 100% | All 8 lands 1/1 | **Trivial** (done in 6.0 s flat out of 34 s!) |
| `Spotlight` | Follow | 8 | 34 | Money | 8/8 | 12.0 s | 100% | All 8 lands 1/1 | Easy (35% of 34 s) + **worthless prize** |
| `LowOrbit` | Air | 6 | 50 | Stars | 8/8 | 22.0 s | 100% | Moon 4/4, Ski 4/4 | Doable if actively hunting humps; never on CoastRoad |

### Ten Proposed New Jobs (Rows for `data/trip_jobs.csv`)

Designed to close the exact gaps found in the audit:
- Gives `Dam`, `Corn`, and `Moon` their first `Repair`-prize jobs (`FlatTire`, `StrayLuggage`, `FragileCargo`).
- Adds a second `Air` job (`DuneHopper`) that includes `Coast`, so `CoastRoad` finally has an `Air` job.
- Expands the underrepresented `Drift` (1 -> 3), `Follow` (1 -> 2), `Ram` (2 -> 4), `Clean` (2 -> 3), and `Air` (1 -> 2) kinds.
- Balances land-specific jobs against the 5 `All`-land jobs (reducing `All`-land offer share from 53.3% down toward ~35%).
- Uses zero `Money` prizes (until `Money` burst payout/geometry is reworked) and only verified icons already in `art/trip-icons/`.
- Note: `DuneHopper` was first tested with `Redwater` included (`3.5 s`), where `Redwater` went `0/2` due to flatter terrain; trimming `Redwater` and setting `Need = 3` brought it to `8/9` (`Coast 2/3, Moon 3/3, Ski 3/3`).

```csv
FlatTire,Deliver,Emergency spare,A flat tire waits at the marker. Hurry!,Dam|Corn|Moon,1,0,Repair,spare-tire
StrayLuggage,Collect,Fallen luggage,Pick every bag off the road before the crowd does,Airport|Dam|Corn,4,56,Repair,roof-rack
CanyonSprint,Rings,Canyon sprint,Through every ring. Each one gives you time,Redwater|Dam|Corn,6,12,Chest,trophy
DeckSweep,Ram,Deck sweep,Clear a lane through the crowd with the bumper,Coast|Ship|Redwater,20,30,Chest,battering-ram
SnowPlow,Ram,Snow plow,Push right through them with the car,Ski|Dam|Corn,22,32,Stars,battering-ram
FragileCargo,Clean,Fragile cargo,Ten seconds without a scratch,Coast|Moon|Airport,1,10,Repair,cracked-windshield
IceRink,Drift,Ice rink,Hold a long slide on the slick stuff,Ski|Dam,5,32,Stars,slippery-road
DustDevils,Drift,Dust clouds,Kick up dust by drifting as long as it says,Redwater|Corn|Coast,5.5,34,Chest,doughnut
Searchlight,Follow,Stay on the beam,Keep the car inside the moving light,Airport|Ship|Moon,6,32,Chest,scenic-route
DuneHopper,Air,Big air,Catch air off the humps for as long as it says,Coast|Ski|Moon,3,45,Chest,bunny-hop
```

| Proposed Job | Kind | Need | Sec | Prize | Icon | Won | AvgDur | Per-Land Proof |
|---|---|---:|---:|---|---|---:|---:|---|
| `FlatTire` | Deliver | 1 | 0 | Repair | `spare-tire` | 8/8 | 16.8 s | Corn 3/3, Dam 3/3, Moon 2/2 |
| `StrayLuggage` | Collect | 4 | 56 | Repair | `roof-rack` | 8/8 | 21.2 s | Airport 3/3, Corn 2/2, Dam 3/3 |
| `CanyonSprint` | Rings | 6 | 12 | Chest | `trophy` | 8/8 | 16.8 s | Corn 2/2, Dam 3/3, Redwater 3/3 |
| `DeckSweep` | Ram | 20 | 30 | Chest | `battering-ram` | 6/8 | 18.8 s | Coast 3/3, Redwater 1/2, Ship 2/3 |
| `SnowPlow` | Ram | 22 | 32 | Stars | `battering-ram` | 7/8 | 16.4 s | Corn 2/2, Dam 2/3, Ski 3/3 |
| `FragileCargo` | Clean | 1 | 10 | Repair | `cracked-windshield` | 8/8 | 10.0 s | Airport 2/2, Coast 3/3, Moon 3/3 |
| `IceRink` | Drift | 5 | 32 | Stars | `slippery-road` | 8/8 | 5.1 s | Dam 4/4, Ski 4/4 |
| `DustDevils` | Drift | 5.5 | 34 | Chest | `doughnut` | 8/8 | 7.3 s | Coast 2/2, Corn 3/3, Redwater 3/3 |
| `Searchlight` | Follow | 6 | 32 | Chest | `scenic-route` | 8/8 | 8.8 s | Airport 3/3, Moon 2/2, Ship 3/3 |
| `DuneHopper` | Air | 3 | 45 | Chest | `bunny-hop` | 8/9 | 18.7 s | Coast 2/3, Moon 3/3, Ski 3/3 |

---

## 3. Whole-Trip Telemetry Across All 9 Routes

Data collected with `harness/TripJobAudit.cpp` (`play jobaudit`) and `harness/trip_job_audit.py` on Medium difficulty (`1260 s` = 21 min cap per trip), across all 9 routes (`CoastRoad`, `RedDust`, `Sluice`, `Harvest`, `Cruise`, `LastCall`, `SnowChains`, `MoonShot`, `WorldTour`), saved in `harness/counts/trip/job10-player.jsonl.gz` (and `job10-worker.jsonl.gz` once `worker` finishes).

### 3A. `player` Driver (20 Trips, 333.5 Minutes, All 8 Lands Covered)

Land time: `Coast 57.8m`, `Corn 49.9m`, `Dam 46.1m`, `Airport 41.9m`, `Ship 36.9m`, `Redwater 36.1m`, `Moon 33.6m`, `Ski 32.1m`. Average trip money: `616.5`.

#### Jobs (`player` — 152 offers, 55 started, 8 done, 45 failed, 2 ended on land exit)

| Name | Kind | Prize | Offered | Ignored | Started | Done | Failed | Win% | AvgDur | Actual Payout Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `Spotlight` | Follow | Money | 27 | 15 | 12 | 0 | 12 | 0% | — | Avg fail progress 33% |
| `SkidMarks` | Drift | Chest | 21 | 14 | 7 | 0 | 7 | 0% | — | `player` bot never drifts |
| `DrivingTest` | Clean | Stars | 12 | 7 | 5 | 1 | 4 | 20% | 12.0 s | `xp=14,438` (late-trip) |
| `BowlingNight` | Ram | Chest | 12 | 4 | 8 | 0 | 7 | 0% | — | Avg fail progress 11% |
| `QualifyingLap` | Rings | Stars | 11 | 6 | 5 | 1 | 4 | 20% | 30.8 s | `xp=166` (early-trip) |
| `FreshPaint` | Clean | Chest | 9 | 3 | 6 | 3 | 3 | 50% | 16.0 s | 3 chests |
| `EscapedDucks` | Collect | Chest | 9 | 6 | 3 | 1 | 2 | 33% | 34.5 s | 1 chest |
| `LostTourists` | Collect | Repair | 8 | 7 | 1 | 0 | 0 | 0% | — | Left land |
| `Slalom` | Rings | Chest | 6 | 3 | 3 | 1 | 2 | 33% | 22.0 s | 1 chest |
| `LostSuitcase` | Deliver | Chest | 5 | 4 | 1 | 0 | 1 | 0% | — | — |
| `RunawayPumpkins` | Collect | Money | 4 | 2 | 2 | 0 | 2 | 0% | — | — |
| `SnowTires` | Deliver | Chest | 4 | 3 | 1 | 0 | 1 | 0% | — | — |
| `LowOrbit` | Air | Stars | 3 | 1 | 2 | 1 | 1 | 50% | 23.1 s | **`xp=1`** (`MoonShot` seed 1, `t=54.7s`!) |
| `MoonRocks` | Collect | Stars | 3 | 3 | 0 | 0 | 0 | — | — | — |
| `CheeseSample` | Deliver | Stars | 2 | 1 | 1 | 0 | 1 | 0% | — | — |
| `IceForTheBar` | Deliver | Money | 2 | 1 | 1 | 0 | 1 | 0% | — | — |
| `ClearTheRunway` | Ram | Money | 2 | 2 | 0 | 0 | 0 | — | — | — |
| `OrbitRun` | Rings | Chest | 2 | 1 | 1 | 0 | 1 | 0% | — | Avg fail progress 57% |
| `SkiSchool` | Collect | Repair | 1 | 1 | 0 | 0 | 0 | — | — | Rarest job |
| `HotPizza` | Deliver | Chest | 0 | 0 | 0 | 0 | 0 | — | — | 0 offers in 20 trips |

*Empirical confirmation of offer skew:* The 5 `All`-land jobs (`Spotlight` 27, `SkidMarks` 21, `DrivingTest` 12, `BowlingNight` 12, `FreshPaint` 9) produced **81 / 152 = 53.3%** of all job offers (matching our exact theoretical 53.3% calculation).

#### Exit Perks (`player` — 77 exit pairs opened, 71 taken, 6 skipped)

Note: `TripBot.h:80` prioritizes `Repair` on gate 1 and otherwise steers to gate 0, so `Take%` reflects bot selection rather than human preference; the payout measurements reflect true game rewards.

| Perk | Offered | Taken | Actual Measured Payout |
|---|---:|---:|---|
| `Chest` | 34 | 7 | `+1` Golden Chest (plus carried-over chests) |
| `Repair` | 36 | 25 | Full heal (`avgHp = +20.0` restored on take) |
| `Stars` | 24 | 12 | `avgXp = 4,301`, range **`1 XP` to `13,408 XP`** (`Sluice` seed 1, `t=644.4s` paid **`1.0 XP`**!) |
| `Money` | 26 | 11 | `avgMoney = 42.5` (median `24.9`, min `12.1`) over 8 s window incl. passive trails — **~4–7% of one trip's passive money (`616.5`)** |
| `Crowded` | 34 | 16 | **`10,472 XP/min` vs `7,233 XP/min` normal (`+44.8%` real XP/min across 333.5 min)** |

#### Sight Prizes (`player` — 612 sightings within 350 m, 89 yard entries, 21 completions across 23/24 sights)

| Prize | Sights in CSV | SeenNear | Entered | Done | FixMode (`bNeedsFix`) | Avg HP Healed in Yard |
|---|---:|---:|---:|---:|---:|---:|
| `Chest` | 8 (all lands) | 220 | 36 | 8 | 7 | `23.9` |
| `Repair` | 5 (missing Redwater/Ship/Corn) | 139 | 16 | 6 | 3 | `28.5` |
| `Stars` | 6 (missing Coast/Airport) | 152 | 21 | 4 | 3 | `40.2` |
| `Boost` | 5 (missing Coast/Dam/Ski) | 101 | 16 | 3 | 5 | `25.4` |

#### Eleven Land Events (`player` — 251 events fired across 333.5 min)

*(Note: `player` run used `News.CarBy` before the `Enemies().Hurts` tracking fix; exact `CarHit` and `AvgDmg` are reported from `worker` below.)*

| Event | Land | Fired | Rate (/10 m) | Avg Surfer Hits | Zero-Hit Fires | Zero-Hit % | Jumped Over |
|---|---|---:|---:|---:|---:|---:|---:|
| `TidalWave` | Coast | 42 | 7.3 | **334.3** | 0 | 0% | 1 |
| `Avalanche` | Ski | 15 | 4.7 | **272.9** | 1 | 7% | 0 |
| `DuckFlood` | Dam | 35 | 7.6 | **253.4** | 3 | 9% | 1 |
| `WhyLever` | Moon | 8 | **2.4** | 194.9 | 0 | 0% | 0 |
| `FlashFlood` | Redwater | 15 | 4.2 | 182.3 | 3 | 20% | 1 |
| `CheeseRain` | Moon | 15 | 4.5 | 119.3 | 0 | 0% | 0 |
| `Combine` | Corn | 42 | 8.4 | 105.3 | **10** | **24%** | 0 |
| `IceCube` | Ship | 28 | 7.6 | 79.6 | 3 | 11% | 3 |
| `Flight9` | Airport | 26 | 6.2 | **57.9** | **13** | **50%** | 0 |
| `Geysers` | Redwater | 12 | **3.3** | **56.8** | 0 | 0% | 0 |
| `SnowHead` | Ski | 13 | 4.0 | **30.4** | 2 | 15% | 0 |

### 3B. `worker` Driver (In Progress — Adding Job-Seeking Win Rates, `Stars` `%lvl` Payouts, and `TripShows` Car Hits/Damage)

*(Will be filled in as soon as the parallel `worker` run finishes.)*

---

## 4. Summary of Impossible, Trivial, and Worthless Items (Worst First)

### Impossible / Broken (Bugs in Live Code)
1. **`Stars` `"A whole level"` / `"Two levels"` can pay `1 XP` (`TripJobs.cpp:142`, `TripRoute.cpp:243`):**
   - Both compute `FMath::Max(Trip.Need() - Trip.Xp, 1)` instead of `Trip.Need()`.
   - Proven live: `TRIP_ROUTE=Sluice TRIP_LEVEL=Medium` seed 1 at `t=644.4 s` (`Stars` exit perk paid **`1.0 XP`** after `Arrive()` swept stars); `TRIP_ROUTE=MoonShot TRIP_LEVEL=Medium` seed 1 at `t=54.7 s` (`LowOrbit` `Stars` job paid **`1.0 XP`**).
   - **Recommended fix:** Use `float(Trip.Need()) * (bBig ? 2.f : 1.f) * Pay` in `TripJobs.cpp:142` and `float(Trip.Need())` in `TripRoute.cpp:243`.
2. **F1 Setting Key Collision (`TripRouteTune.cpp:49` vs `TripFoesPage.cpp:136`):**
   - Both `"Jobs on the road"` and `"Enemies do their own tricks"` save under `"TripJobs"`.
   - **Recommended fix:** Rename `TripRouteTune.cpp:49` key to `"TripRoadJobs"`.
3. **Completed Sight Hides Next Undone Sight Arrow (`TripGround.cpp:858-867` + `TripStops.cpp:18-20`):**
   - `NearestSight()` does not skip `DoneStops`, causing `StopStep()` to return early with `StopName` empty while the completed sight remains closest.
   - **Recommended fix:** Pass `const TSet<FIntPoint>& Skip` (or check `DoneStops`) inside `NearestSight()`, matching `VisitSight()` at `TripStops.cpp:134`.
4. **`WhyLever` Warning Circle 4x Too Small (`TripShows.cpp:127` vs `214`):**
   - Warning disc radius is `15 m` (`S.Half * 0.25`), effect radius is `60 m` (`S.Half`, 16x area).
5. **4 of 20 Jobs (Including the Only `Air` Job) Never Appear on `CoastRoad`:**
   - `CheeseSample`, `MoonRocks`, `SkiSchool`, `LowOrbit` only allow `Moon`/`Ski`, which `CoastRoad` never visits before endless.
6. **Zero Truly Unwinnable Jobs in `data/trip_jobs.csv`:**
   - All 20 existing jobs passed `play jobprove .. 8` (`0 jobs with 0 wins`) with real driving — though `ClearTheRunway` (`Ram`, 30 in 32 s) was by far the hardest (`2/8`, `0/4` on Airport).

### Trivial
1. **`SkidMarks` (`Drift`, 6 s in 34 s, `Chest`, `All` lands):** Finishes in **6.0 s flat** (`8/8`, 28 s spare) by holding drift + steer, yet pays a full `Chest` and accounts for ~14% of all job offers.
2. **All 5 `Collect` jobs (`56–62 s` timers):** Clear in **18.1–28.0 s** (32–45% of timer). `LostTourists` clears in `18.1 s` of `56 s`.
3. **All 5 `Deliver` jobs (`Seconds=0`, computed `29–37 s`):** Clear in **15.3–17.9 s** (`40/40` wins across all 5 jobs, ~50% of budget).
4. **`Rings` snowball timer (`TripJobs.cpp:187`):** `+5.5 s` per ring on `48 m` spacing (`3.2–4.0 s` drive) makes every ring after ring 1 strictly easier.

### Worthless / Severely Underwhelming
1. **`Money` Jobs (`IceForTheBar`, `RunawayPumpkins`, `ClearTheRunway`, `Spotlight`) and `Money` Exit Perk:**
   - Coin burst rings (`R = 4.2–11 m`) leave a dead-center hole wider than base `3.2 m` pickup reach (`TripMoney.cpp:30,47`).
   - `Money` exit perk median 8 s gain was **`24.9`** (avg `42.5`, including passive trails) vs `616.5` avg trip money (**~4–7%** of one trip), compared to a Golden Chest, Full Repair, or `Crowded` (`+44.8%` XP/min = ~`+9,700` extra XP per 3-min stretch).
   - `ClearTheRunway` combines the **hardest job requirement** (`2/8` in `jobprove`, 30 rams in 32 s) with the **worst prize (`Money`)**.
2. **`Flight9` Land Event (`Airport`):** **50% zero-hit rate (`13/26`)** because it snaps to the runway strip up to `110 m` away from the car and flies airborne for its first `99 m`.
3. **`SnowHead` (`Ski`) and `Geysers` (`Redwater`) Land Events:** Lowest surfer impact of all 11 events (`30.4` and `56.8` avg hits vs `253–334` for `DuckFlood`/`Avalanche`/`TidalWave`), AND both suffer from 2nd-event starvation in 2-event lands (`Turn = 0` reset in `NewLand()`, `TripShows.cpp:44`).
4. **Flat Jump-Over XP (`TripShows.cpp:193, 200`):** `5 XP` (wave) and `10 XP` (`IceCube` ramp) are `< 0.1%` of a level past minute 3.
5. **`Boost` Sight Prize (`TripStops.cpp:55`):** Weakest of the 4 sight prizes (short burst + flat `60 + 20 * WaveNow` blast) vs a Golden Chest (`Chest` sight) or emergency `+50%` + `+35%` healing (`Repair` sight).

---

## 5. Verification & What Stays Unproven

- **Verified on `bb7ded2ac` (with `harness/TripJobAudit.cpp` added, zero gameplay files modified):**
  - `./build/play tripkeys ..` -> `0 failed`
  - `./build/play foes ..` -> `0 failed`
  - `python3 names.py` -> empty output (Windows-safe)
  - `node sim/check-data.mjs` -> 0 mistakes
  - `./build/play jobprove .. 8` -> `0 jobs with 0 wins` across all 20 existing jobs
  - `python3 trip_job_audit.py propose 8` (+ updated `DuneHopper` 9 seeds) -> `0 jobs with 0 wins`, all 10 proposed jobs proven doable on every listed land
  - `python3 trip_job_audit.py player 2` (20 trips across all 9 routes, 333.5 min) -> saved in `harness/counts/trip/job10-player.jsonl.gz`
- **Unproven:**
  - Unreal visual clarity, audio feel, and human player fun/preference for jobs, exit gates, sights, and land events (headless Linux harness loads no meshes/textures/audio).
  - Exact `player` vs human completion rates on `Drift` / `Air` / `Follow` jobs (the `player` bot never deliberately drifts or hunts humps, which is why real-physics `jobprove` and the job-seeking `worker` bot were also run).
