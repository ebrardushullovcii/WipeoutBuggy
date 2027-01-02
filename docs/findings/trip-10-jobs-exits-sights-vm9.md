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

## 3. Whole-Trip Telemetry Across All 9 Routes (In Progress)

*(Full `player` and `worker` whole-trip tables across all 9 routes will be appended as soon as the 4-way parallel runs finish.)*
