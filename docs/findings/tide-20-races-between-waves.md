# Tower Defense — Job 20: Races Between the Waves

- **Branch:** `tide-jobs/20-races-between-waves-vm10`
- **Start commit:** `befa6b4a191a19e3554555e643a7f99d4d38531d` (newest `origin/claude/project-thread-u5ix0m` when work began; includes wave health `.62 / .75 / .83`, per-game seed in `play.cpp`, and `harness/tide/check.sh`)
- **Hands-off files touched:** None (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand` are all untouched).

## 1. What was built

### Between-wave buggy courses (`TideRaces.h`, `TideRaces.cpp`)
- **Procedural course finder for all 13 islands (`Course::Prepare` / `Match::LayCourse`):**
  - Builds a cached `96x54` passability grid from `Match::Rolls()` (respecting shore, pools, landmarks, tank, bridges/piers, and every currently placed tower with a +14 px clearance buffer), flood-fills from the car's position so every gate is reachable, and samples candidates across both the island's roads (including bridges) and open sand/meadows.
  - Chains 4 to 6 smooth gates (`TargetGates = 6`, minimum 4 on tight crowded boards) with no overlapping gates (`>= 165 px` apart), no hairpin reversals (`cos >= -0.15`), forward-flowing launch from the car through Gate 0, and verified drivable corridors (`LineRolls` with `+/-18 px` off-bridge lateral margin, falling back to `Match::Route()` where needed).
  - If a player builds a tower on a planned gate before starting the run, `Course::OnTowerBuilt` cleanly lays a fresh unobstructed course; if a tower is built onto a remaining gate mid-run, `Course::Cancel` ends the run cleanly at zero penalty.
  - Skipped under `No mercy` (`Rule().Pure`) and `No breaks` (`Rule().Nonstop`).
- **Start, timer, three medals, and zero-penalty miss:**
  - Driving through Gate 0 while moving (`bWheel` or `bDrives`) starts the clock and tops up Boost (`Fuel = 1.f`) so every run starts fairly.
  - Swept segment checks prevent tunnelling past gates even at full boost (`WheelBoost = 540 px/s`).
  - Three physics-calibrated medals per course (`Medal::Bronze`, `Medal::Silver`, `Medal::Gold`) computed from total verified drivable length and turning radians (including entry turn out of Gate 0):
    - `ParGold   = Length / 315 + TurnRad * 0.34 + 0.65`
    - `ParSilver = Length / 240 + TurnRad * 0.45 + 1.15`
    - `ParBronze = Length / 170 + TurnRad * 0.58 + 2.30`
  - Exceeding `ParBronze` or pressing `Send()` before finishing clears the course cleanly at **zero cost** (no XP, lives, or Backwash lost).
- **Three rotating rewards (scaled by Bronze / Silver / Gold):**
  1. **Charge the Backwash (`RacePrize::Sea`):** `+4 / +7 / +10` Backwash charge (capped at `SeaAt()`).
  2. **Bonus XP (`RacePrize::Xp`):** `round((10 + Wave) * Pay() * Mult)` with `Mult = 1.0 / 1.45 / 2.0`. Automatically rotates to `Power` when `Pay() <= 0` (e.g., `Piggy bank`).
  3. **Wake a power for the next wave (`RacePrize::Power`):** Arms one of three timed powers for `6 / 9 / 12 s` starting when `Match::Send()` launches the next wave, then cleanly reverts via `Match::Support()` on expiry:
     - `Wake::Overdrive` (**Hot engine**): Towers work 15% faster as the next wave lands.
     - `Wake::HighTide` (**Storm surge**): Early surfers arrive soaked and 20% slower.
     - `Wake::HeavyWater` (**Loaded tanks**): Towers hit 15% harder as the next wave lands.

### Other reasons to drive during a wave (manual wheel incentives)
Existing in-wave driving hooks already cover ramming surfers (`DriveHurts = 90`, strips swim rings, reveals boxes, `+3%` boost/hit), breaking boss stunts at `5x` Grit, opening Excess Baggage suitcases, collecting sky crates, parking for `Pit crew` / hero auras, and shaking off hitchhikers.

`TideRaces` adds **three active manual-wheel (`Car.bWheel`) incentives** during `Phase::Running` so taking the wheel with `Match::Steer()` offers distinct tactical payoff over point-and-click `Match::Go()` (while keeping baseline non-wheel games bit-for-bit unchanged):
1. **Bowling Streak (`WheelStreak`):** Chaining surfer rams within `1.8 s` while steering ramps ram damage by `+10%` per hit from the 3rd ram onward (up to `+40%`). Every 5th ram in one streak (capped at 4 bonuses per wave) refills `+12%` boost and adds `+1` Backwash (outside `No mercy`).
2. **Pit-Stop Lap (`PitLaps`, `WakesHelped`):** Brushing past a friendly tower at `>= 140 px/s` while at the wheel shaves `1.5 s` off `Asleep` if the tower is dazed (6 s per-tower cooldown), or grants a `2.5 s` `Hurry` spark if awake (12 s per-tower cooldown).
3. **Mid-Wave Drift Gate (`FlashGate`):** On wave `>= 2` (outside `No mercy`), up to 2 timed glowing gates (`11 s` window) light up on clear road/sand while driving at the wheel. Threading one refills Boost to `100%` and grants `+3` Backwash (or `+12 * Pay()` XP if Backwash is already full); missing it costs nothing.

### Shared-file footprint (minimal call-sites only)
All shared-file hooks live in one dedicated commit (`7247f5ae`):
- `TideDefense.h`: `#include "TideRaces.h"`, `Cue::Gate` and `Cue::Medal` appended to `enum class Cue`, `Course Track;` and `LayCourse()` on `Match`.
- `TideDefense.cpp`: 5 single-line calls (`Track.OnWaveStart`, `Track.Clear`, `Track.OnTowerBuilt`, `Track.Tick`, `Track.OnWaveEnd`).
- `TideAttack.cpp`: 1 single-line call (`Track.ApplySupport(*this)`) at the end of `Match::Support()`.
- `TideHeroes.cpp`: 2 lines in `Match::Drive` multiplying ram hit by `Track.OnWheelRam(*this, T)` (returns `1.0f` unless `T.bWheel` has a 3+ streak).
- Every plain C++20 build command in `docs/tower-defense.md` and `harness/tide/` updated to include `TideRaces.cpp`.

## 2. All 13 islands proven drivable with `Match::Steer`

Verified by `harness/tide/races.cpp` (`SteerCourse` driving `Match::Steer(Gas, Turn, bBoost)` at 60 Hz) on both **open islands (0 towers)** and **crowded islands (8 placed towers)** across three driver profiles (`Fast` = boosted 100% throttle, `Smooth` = unboosted 90% throttle, `Slow` = unboosted 62% throttle):

### Open islands (0 towers)
| Island | Gates (Road/Sand) | Length (px) | Gold / Silver / Bronze | Fast | Smooth | Slow |
|---|---:|---:|---|---:|---:|---:|
| Sunscreen Bay | 6 (2/4) | 1476 | 6.87s / 9.33s / 13.60s | 5.12s (G) | 5.55s (G) | 7.45s (S) |
| Rubber Ring | 6 (3/3) | 1544 | 7.28s / 9.87s / 14.33s | 5.35s (G) | 5.90s (G) | 7.77s (S) |
| Lazy River | 6 (2/4) | 1415 | 6.49s / 8.83s / 12.92s | 5.10s (G) | 5.42s (G) | 7.05s (S) |
| Cactus Crossing | 6 (3/3) | 1551 | 7.09s / 9.61s / 14.00s | 4.78s (G) | 5.48s (G) | 7.77s (S) |
| Flip-Flop | 6 (2/4) | 1546 | 7.23s / 9.81s / 14.25s | 5.30s (G) | 5.92s (G) | 8.02s (S) |
| Twin Piers | 4 (2/2) | 924 | 4.52s / 6.24s / 9.33s | 3.38s (G) | 3.58s (G) | 4.68s (S) |
| Low Tide | 6 (2/4) | 1442 | 6.80s / 9.24s / 13.47s | 5.62s (G) | 5.90s (G) | 7.60s (S) |
| Slippery Slope | 6 (2/4) | 1458 | 6.66s / 9.05s / 13.23s | 4.70s (G) | 5.23s (G) | 7.38s (S) |
| Sandcastle | 6 (3/3) | 1600 | 7.24s / 9.82s / 14.30s | 5.00s (G) | 5.68s (G) | 8.02s (S) |
| Rush Hour | 6 (2/4) | 1558 | 7.19s / 9.75s / 14.19s | 5.07s (G) | 5.57s (G) | 7.82s (S) |
| Short Cut | 6 (1/5) | 1294 | 6.22s / 8.47s / 12.40s | 4.32s (G) | 4.67s (G) | 6.60s (S) |
| Four Winds | 6 (1/5) | 1451 | 6.87s / 9.34s / 13.60s | 5.23s (G) | 5.48s (G) | 7.50s (S) |
| The King's Stage | 6 (2/4) | 1603 | 7.28s / 9.87s / 14.37s | 5.55s (G) | 5.92s (G) | 8.07s (S) |

### Crowded islands (8 towers placed)
| Island | Gates (Road/Sand) | Length (px) | Gold / Silver / Bronze | Fast | Smooth | Slow |
|---|---:|---:|---|---:|---:|---:|
| Sunscreen Bay | 6 (3/3) | 1311 | 6.19s / 8.43s / 12.36s | 4.57s (G) | 5.00s (G) | 7.12s (S) |
| Rubber Ring | 6 (3/3) | 1547 | 7.26s / 9.84s / 14.30s | 5.18s (G) | 5.87s (G) | 8.10s (S) |
| Lazy River | 6 (3/3) | 1521 | 6.74s / 9.16s / 13.40s | 5.90s (G) | 6.20s (G) | 7.97s (S) |
| Cactus Crossing | 6 (3/3) | 1434 | 6.94s / 9.43s / 13.70s | 4.90s (G) | 5.38s (G) | 7.53s (S) |
| Flip-Flop | 6 (3/3) | 1504 | 6.96s / 9.44s / 13.76s | 5.07s (G) | 5.57s (G) | 7.80s (S) |
| Twin Piers | 5 (3/2) | 1037 | 4.81s / 6.61s / 9.87s | 3.73s (G) | 4.10s (G) | 5.50s (S) |
| Low Tide | 6 (2/4) | 1370 | 6.54s / 8.90s / 12.99s | 5.32s (G) | 5.57s (G) | 7.12s (S) |
| Slippery Slope | 6 (3/3) | 1640 | 7.11s / 9.64s / 14.08s | 4.97s (G) | 5.67s (G) | 8.30s (S) |
| Sandcastle | 6 (3/3) | 1415 | 6.55s / 8.90s / 13.02s | 4.90s (G) | 5.23s (G) | 7.30s (S) |
| Rush Hour | 6 (3/3) | 1504 | 6.62s / 8.99s / 13.18s | 4.95s (G) | 5.53s (G) | 7.75s (S) |
| Short Cut | 6 (2/4) | 1419 | 6.54s / 8.90s / 13.02s | 5.23s (G) | 5.80s (G) | 7.92s (S) |
| Four Winds | 6 (2/4) | 1389 | 6.45s / 8.77s / 12.84s | 6.08s (G) | 6.48s (S) | 8.72s (S) |
| The King's Stage | 6 (2/4) | 1580 | 7.27s / 9.85s / 14.32s | 5.40s (G) | 6.00s (G) | 8.28s (S) |

Every single one of the 26 courses stayed strictly on land/bridges and clear of every tower (`all race checks passed`).

## 3. How it was proven

### Zero-drift proof (200 games without races)
A standalone 200-game FNV-1a state checksum across all 13 islands, levels 0–3, and bots 0, 1, and 2 (including `Match::Go()` auto-driving in bot 2, without racing or manual `Steer()`) produced the **exact same 64-bit checksum before and after**:
- Before (`befa6b4a`): `200-game checksum: 34dd95559b7758dc  won: 128/200`
- After (`59d77c53`): `200-game checksum: 34dd95559b7758dc  won: 128/200`

### Rule checks, fuzzer, and `check.sh`
- `bash harness/tide/check.sh` (compiled with `-Wshadow`, 0 warnings):
  - `good  towers` (`all checks passed`, including all 13 islands' race checks)
  - `good  merges` (`all merge checks passed`)
  - `good  races` (`all race checks passed`)
  - `good  fuzz` (`40/40 games passed`, 10 determinism replays, 0 failures)
  - `good  level 1: the average robot wins 82% (should be 68 to 92)`
  - `good  level 2: the average robot wins 67% (should be 48 to 76)`
  - `good  level 3: the average robot wins 26% (should be 4 to 30)`
- `c++ -std=c++20 -O2 -I Game/Source/WipeoutBuggy harness/tide/shape.cpp Game/Source/WipeoutBuggy/Tide{Defense,Islands,Events,Shape,Towers,Riders,Attack,Rules,Heroes,Career,Waves,Races}.cpp -o /tmp/shape && /tmp/shape /tmp` -> clean exit 0.
- ASan + UBSan fuzzer (`40` games with between-wave racing, mid-race `Build`/`Sell`/`Park`/`Send` interruptions, and hostile `NaN`/`Inf` probes):
  ```bash
  S=Game/Source/WipeoutBuggy
  g++ -std=c++20 -O2 -g -fsanitize=address,undefined -fno-omit-frame-pointer -pthread -Werror=shadow -I$S harness/tide/fuzz.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Races}.cpp -o /tmp/fuzz_asan && /tmp/fuzz_asan 40 1
  # Output: Fuzz summary: 40/40 games passed (10 determinism replays checked, 0 failures)
  ```

### Balance before vs after (robots driving between-wave courses, 480 / 520 games per cell)
Exact commands (40 games per island = **480 games** across the 12 main islands `0..11` used by `check.sh`, **520 games** across all 13 islands including The King's Stage; same per-game seeds `8119..8158` before and after):
```bash
# Build BEFORE (start commit befa6b4a):
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/play.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/play_base
# Build AFTER (commit 59d77c53, bots 1/2/4 driving between-wave courses with Match::Steer):
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/play.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Races}.cpp -o /tmp/play_after

# Commands run for both /tmp/play_base and /tmp/play_after:
/tmp/play_* 40 1 1 1 -1 1 1   # Average robot (bot 1) Medium
/tmp/play_* 40 1 1 1 -1 1 2   # Average robot (bot 1) Hard
/tmp/play_* 40 1 1 1 -1 1 3   # Average robot (bot 1) Storm
/tmp/play_* 40 1 1 1 -1 2 2   # Careful robot (bot 2) Hard
```

| Robot / Level | Games (12 / 13 islands) | Before (`befa6b4a`) 12-isl median (mean) | After (`59d77c53`) 12-isl median (mean) | 13-isl mean (before -> after) | Delta (12-isl mean) |
|---|---:|---|---|---|---:|
| Average (`bot 1`) Medium | 480 / 520 | **86.0%** (84.7%, range 62–100%) | **86.0%** (85.8%, range 72–100%) | 85.1% -> 86.1% | +1.1 pp |
| Average (`bot 1`) Hard | 480 / 520 | **65.0%** (61.2%, range 47–72%) | **67.5%** (65.9%, range 42–77%) | 62.0% -> 67.0% | +4.8 pp |
| Average (`bot 1`) Storm | 480 / 520 | **20.0%** (20.3%, range 2–37%) | **17.0%** (22.2%, range 5–47%) | 22.6% -> 23.6% | +1.9 pp |
| Careful (`bot 2`) Hard | 480 / 520 | **100.0%** (98.8%, range 95–100%) | **100.0%** (99.1%, range 92–100%) | 98.9% -> 99.2% | +0.2 pp |

Per-island 40-game win rates (islands `0..12`: Sunscreen Bay .. The King's Stage):
- `bot 1` Med: before `[92, 100, 82, 85, 92, 82, 92, 92, 87, 62, 75, 75, 90]` -> after `[82, 100, 90, 82, 95, 72, 85, 92, 87, 80, 87, 77, 90]`
- `bot 1` Hard: before `[72, 57, 67, 57, 70, 67, 65, 65, 50, 50, 67, 47, 72]` -> after `[75, 65, 75, 70, 75, 77, 62, 65, 60, 55, 70, 42, 80]`
- `bot 1` Storm: before `[20, 2, 27, 20, 20, 35, 32, 7, 27, 5, 37, 12, 50]` -> after `[25, 17, 15, 17, 17, 35, 40, 5, 15, 17, 47, 17, 40]`
- `bot 2` Hard: before `[100, 100, 100, 97, 100, 100, 100, 100, 100, 97, 97, 95, 100]` -> after `[100, 100, 100, 100, 100, 100, 100, 100, 100, 97, 100, 92, 100]`

*(An additional 200-games-per-island = 2,600-game baseline on `befa6b4a` matched these numbers closely: `bot 1` 12-isl means Med 87.4%, Hard 64.8%, Storm 22.3%.)*

## 4. What stays unproven

- **Unreal / MSVC / UBT build and 3D rendering:** Only the plain C++20 rules and harness tools were compiled and tested on Linux (`g++ -std=c++20 -Werror=shadow` plus ASan/UBSan). None of the hands-off Unreal screen/world files were edited.
- **Human driving feel on keyboard/gamepad:** All 13 islands (open and 8-tower crowded) were proven drivable through `Match::Steer()` by a physics-based pure-pursuit robot (`SteerCourse`), not playtested interactively in Unreal.

## 5. What the screen needs

Because `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, and `TideLand` are hands-off, here is everything the screen and 3D world need to show between-wave courses, medals, next-wave powers, and in-wave wheel incentives. Every mesh, icon, and sound below is already named in the repo.

### Functions and fields to read on `Tide::Match::Track`
- **Course active between waves:** `Game.Track.Open()` (true while gates are lit), `Game.Track.Running()` (true once Gate 0 is crossed), `Game.Track.Gates` (each has `Pos`, `Angle`, `Wide`, `bRoad`, `bHit`), `Game.Track.Guide` (drivable polyline for ground chevrons/minimap), `Game.Track.Next` (current target gate index), `Game.Track.Remaining()`.
- **Timer & medal thresholds:** `Game.Track.Elapsed`, `Game.Track.TimeLeft()`, `Game.Track.ParGold`, `Game.Track.ParSilver`, `Game.Track.ParBronze`.
- **Prize & next-wave power:** `Game.Track.Prize` (`RacePrize::Sea`, `Xp`, `Power`), `Game.Track.PowerKind`, `Tide::PrizeLine(Track.Prize, Track.PowerKind)`, `Game.Track.Armed` / `Game.Track.ArmedTime` (ready for next wave), `Game.Track.ActivePower` / `Game.Track.PowerLeft` (ticking during the wave), `Tide::Wakes[int(Wake)]` (`.Name`, `.Art`, `.Line`).
- **Outcome banner:** `Game.Track.LastMedal`, `Game.Track.LastBonus`, `Tide::MedalName(LastMedal)`, `Tide::MedalLine(LastMedal)`.
- **In-wave wheel HUD:** `Game.Track.Flash` (`Active()`, `Pos`, `Angle`, `Wide`, `Left`), `Game.Track.WheelStreak`, `Game.Track.StreakLeft`, `Game.Track.PitLaps`, `Game.Track.WakesHelped`.
- **Effect cues:** `Tide::Cue::Gate` (`To` = gate/tower pos; `Type == 0` start gate or pit spark, `Type == 9` mid-wave Flash Gate, `1..5` intermediate gate) and `Tide::Cue::Medal` (`Type` = `int(Medal)`, `Size` = numeric payout).

### Where to hook them (hands-off files & lines)
1. **`TideBoard.cpp:379-403` (audio & toast banners for `Cue::Gate` and `Cue::Medal`):**
   - On `Cue::Gate`: play `TEXT("ui_click")` (or `TEXT("strike_pin")` when `E.Type == 9` for Flash Gate).
   - On `Cue::Medal`: play `TEXT("unlock_new")` and call `Tell(...)` with `MedalName` + `MedalLine` + reward payout (e.g., `Gold! +10 to the Backwash`, `Silver! +42 XP`, `Gold! Hot engine ready for the next wave`).
   - Optionally when `Game.Track.Open()` becomes true after a wave: show a brief prompt (`"Course lit! Drive through the gates before the next wave"`).
2. **`TideWheel.cpp:56-98` (driving HUD & minimap):**
   - During `Phase::Ready` when `Game.Track.Open()`: draw a compact top-centre plate showing prize icon + `PrizeLine`, gates left (`%d of %d`), live stopwatch (`Elapsed`), and Gold/Silver/Bronze tick marks on a progress bar; on the minimap (`TideWheel.cpp:78-92`), draw `Track.Guide` as a dashed teal/mustard line and unhit `Track.Gates` as small circles (next gate pulsing mustard).
   - During `Phase::Running` when `Game.Track.Flash.Active()`: draw a pulsing mustard ring on the minimap at `Spot(Game.Track.Flash.Pos)`.
   - When `Game.Track.ActivePower != Wake::None`: show a small pill with `Wakes[int(ActivePower)].Art`, `.Name`, and remaining seconds `PowerLeft`.
3. **`TidePaint.cpp:315-359` (overhead 2D board & browser view):**
   - Draw `Track.Guide` chevrons on the ground while `Track.Open()`, draw each unhit `Gate` as two posts perpendicular to `Gate.Angle` (`+/- Gate.Wide * 0.65`) with a glowing ribbon between them (green/mustard for the active `Next` gate, pale cream for later gates), and draw `Track.Flash` during waves when `bWheel` is active.
   - Note on player flow: after finishing a between-wave race, consider offering a quick `"Back to post"` prompt or letting one tap on the road/build mode return the car so players don't leave their hero parked in a sand corner when they press Send.
4. **`TideCrew.cpp:820-868` (3D island props & FX):**
   - On `Cue::Gate`: spawn `AFxStrips::Play(this, FStrip("Spark_Burst", At(E.To) + TideUp * 250., 1.4f, "Gold"))` and a ground ring (`Fx.Ring(...)`).
   - On `Cue::Medal`: spawn `Fx.Confetti(At(E.To) + TideUp * 700., 36)` and `AFxStrips::Play(this, FStrip("Shock_Ring", At(E.To) + TideUp * 300., 1.8f, "Gold"))`.

### Texts (British spelling, plain & short)
| Thing | Text |
|---|---|
| Wake 1 (`Overdrive`) | **Hot engine** — `Towers work 15% faster as the next wave lands.` |
| Wake 2 (`HighTide`) | **Storm surge** — `Early surfers arrive soaked and 20% slower.` |
| Wake 3 (`HeavyWater`) | **Loaded tanks** — `Towers hit 15% harder as the next wave lands.` |
| Medal — Bronze | **Bronze** — `Made it! Barely kept the paint on.` |
| Medal — Silver | **Silver** — `Tidy lap! The tyres are warm now.` |
| Medal — Gold | **Gold** — `Blistering! Not a cone left standing.` |
| Medal — Missed | **None** — `Time up. No harm done, try next wave.` |
| Prize labels | `Charges the Backwash` / `Brings bonus XP` / `<Wake name>` |
| Mid-wave Drift Gate toast | `Boost full! +%d for the Backwash` (or `Boost full! +%d XP`) |
| Pit-Stop Lap toast (first time) | `Pit stop! Driving past towers wakes or hurries them.` |

### Existing repo models, icons, and sounds to reuse (no new art)
| Feature element | Existing asset already in repo | Where named |
|---|---|---|
| Start gate arch (Gate 0) | `Maps/Ski/Meshes/Race_start_gate` + `Maps/Ski/Meshes/Race_start_lamps` | `TideLooks.cpp:157` |
| Intermediate gate posts | `Maps/Ski/Meshes/Slope_flag_001` (or `Maps/Redwater/Meshes/Harbour_flag`) | `TideLooks.cpp:158`, `:151` |
| Finish gate markers / cones | `Maps/Airport/Meshes/Cone_float` + `Maps/Airport/Meshes/Runway_lamp_float` | `TideLooks.cpp:144`, `:145` |
| Mid-wave Drift Gate beacon | `Props/Flame_Orange` (pair) or `Maps/Airport/Meshes/Runway_lamp_float` | `TideLooks.cpp:219`, `:145` |
| Gold medal / trophy flare | `Props/GoldCrown` (3D) / `show-off` (UI icon) | `TideLooks.cpp:214`, `TideRules.cpp:34` |
| Prize icons (UI) | `tsunami` (Backwash), `xp-star` (XP), `faster-firing` (Hot engine), `critical-hits` (Loaded tanks) | `TideRules.cpp:45,46,48,51` |
| Pit-stop / wheel icons (UI) | `repair` (Pit-stop lap), `air-time` (Course / Drift Gate) | `TideRules.cpp:37,64` |
| Sounds | `ui_click` (gate chime), `strike_pin` (Flash Gate / bowling streak), `unlock_new` (medal won), `loot_drop` (Flash Gate lit) | `TideBoard.cpp:52,388,389,499` |
