# Uneven-Frame Audit (Jitter, Loading Spikes, and Multi-Second Pauses)

Findings from an uneven-frame audit on `next` (`b0ebfdd3`–`73228711`), 25 December 2026. Not an owner decision — measurements, fixes delivered so far, and remaining findings ordered worst first.

## Summary and linked pull requests

Real players do not get steady frame times: frames jitter (`8–25 ms`), spike during asset loads or shader compiles (`50–250 ms`), and freeze for seconds on alt-tab, window drags, or debugger breaks. This audit added seeded uneven frame timing to the headless harness, inventoried every `Dt` clamp in the game, fixed the round-loop / `FightBeat` / `Crowd` / `LootField` breakages, and documented the remaining race and driving issues (held so they do not conflict with open PR #388).

| Pull request | Status | Scope |
|---|---|---|
| **PR #402** (`harness-uneven-frames`) | Merged (`caa3cd5a`) | Seeded `FFrameClock` (`harness/FrameClock.h`) for rounds and races (`steady`, `jitter`, `spike`, `pause`, `unclamped`), plus matching `UWorld::Physics_` to `MaxPhysicsDeltaTime=0.05` (`harness/engine/Engine.cpp:312`). |
| **PR #411** (`fix-uneven-step`) | Merged (`a2ae4eb4`) | 3 atomic commits: lockstep `0.05 s` clamp + 60 Hz hitch substepping + paused `FApp::GetDeltaTime()` clamp (`RoundGame.cpp`, `FightBeat.cpp`), bounded attraction ring gain + per-step rider/bring-back caps (`Crowd.cpp`), and chest pickup-before-prune ordering (`LootField.cpp`). |
| **PR #388** (`fix-fps-races`) | Merged (`e0504774`) | Fixed-60 Hz race step with full-rate drawing (`BuggyPawn.*`, `RaceBelts.cpp`, `RaceDirector.*`, `RaceRival.*`). The race and driving findings below touch these files. They waited for #388 and are fixed now, see section 3. |

---

## 1. What the game clamps today (and whether the clamp itself changes results)

### Engine and physics clamps

- **Unreal world tick (`AWorldSettings::MaxUndilatedFrameTime`):** `0.4 s` default (`400 ms`). Every actor's `Tick(float Dt)` receives at most `0.4 s` in Unreal, even after a 3–10 s OS pause.
- **`FApp::GetDeltaTime()`:** **Unclamped.** Any code reading `FApp::GetDeltaTime()` sees the full multi-second OS pause.
- **Chaos async physics (`Game/Config/DefaultEngine.ini:8-11`):**
  - `bTickPhysicsAsync=True`
  - `AsyncFixedTimeStepSize=0.008333` (120 Hz)
  - **`MaxPhysicsDeltaTime=0.05`** (`50 ms`, i.e. at most 6 physics substeps per rendered frame)

### Complete actor/system `Dt`-clamp inventory

| System / File | Clamp on `next` (before PR #411) | Ratio vs Chaos physics (`0.05 s`) | Effect on a `250 ms` spike or `3 s` pause |
|---|---|---:|---|
| `ARoundGame::Tick` (`RoundGame.cpp:438-439`) | **Unclamped** (`Steps = Clamp(Ceil(Dt/0.034), 1, 4)`) | **8×** (at UE `0.4 s`) / **60×** (unclamped `3 s`) | World runs `4 × 100 ms = 0.4 s` while the car only gets `0.05 s` of physics; **fixed in PR #411** (`SafeDt = Min(Dt, 0.05f)` + 60 Hz substeps). |
| `ARoundGame::Tick` paused anim/clock/sound (`RoundGame.cpp:445,448,495`) | **Unclamped `FApp::GetDeltaTime()`** | Unbounded | Multi-second alt-tab jumps paused tower animations, `TowerClock`, and sound follow; **fixed in PR #411** (`Min(..., 0.05f)`). |
| `FFightBeat::Take` (`FightBeat.cpp:33-68`) | **Unclamped** (`Usual` EMA & `Left`) | Unbounded | Single spike poisons `Usual` for ~20 smooth frames and emits one giant `Floor(Left/Step)*Step` tick; **fixed in PR #411**. |
| `ARaceDirector::Tick` (`RaceDirector.cpp:301`) | `FMath::Min(Dt, 0.1f)` | **2×** | Every `>= 100 ms` spike advances the race clock, rivals, items, and bridges by `100 ms` while the car's Chaos physics only advances `50 ms` (`+50 ms` ghost time per spike). |
| `ARacePlane::Tick` (`RacePlane.cpp:152, 287`) | `FMath::Min(Dt, 0.1f)` | **2×** | Cargo plane departure timer advances 2× faster than car physics on every spike. |
| `ARaceLean::Tick` (`RaceLean.cpp:72-78`) | **Unclamped** (`Clock += Dt`) | **8×** / **60×** | `AbandonShip` deck-roll phase jumps ahead of both `ARaceDirector` (`0.1 s`) and physics (`0.05 s`). |
| `ARaceBelts::Tick` (`RaceBelts.cpp:135-169`) | **Unclamped** | **8×** / **60×** | Reverse conveyor `Fmod(Phase + Moves * Dt + ArrowEvery, ArrowEvery)` goes negative when `|Moves * Dt| > ArrowEvery` (`6 m`). |
| `ABuggyPawn::Tick` (`BuggyPawn.cpp:318, 648-673, 885-886`) | **Unclamped** | **8×** / **60×** | Explicit-Euler jaw spring diverges for `Dt > 0.222 s`; `LyingTime`/`StuckTime`/`HardTime` trigger false hops or `Recover()` teleports; `DustDebt`/`FlameDebt`/`SmokeDebt` emit bursts. |
| `ARaceRival::Tick` (`RaceRival.cpp:143, 160-163`) | **Unclamped** | **8×** / **60×** | `LyingTime += Dt` triggers immediate flip-hop on a long frame. |
| `AMapTricks::Tick` (`MapTrick.cpp:250`) | `FMath::Min(Time - Seen, 0.25f)` | **5×** | Mitigated in rounds once PR #411 caps `Crowd()->Clock()` to `0.05 s/frame`; without it, `SkiTrick` snowball steps `250 ms` at once. |
| `ADamFinale::Tick` (`DamFinale.cpp:215`) | `Step = Dt` (**unclamped**); `Real = Min(FApp::GetDeltaTime(), 0.1)` | **8×** / **60×** | Finale physics/timers desync from car physics on spikes/pauses. |
| `RoundScreens.cpp:477` | **Unclamped `FApp::GetDeltaTime()`** | Unbounded | Boss health bar interpolation snaps on OS pause. |
| `ASea::Tick` (`Sea.cpp:496,506,565`), `AGeyser::Tick` (`MapActors.cpp:133,143`), `AMovingWater`, `AWaterSkin` | **Unclamped** | Unbounded | Particle debt loops (`MistDebt`, `DropDebt`, `SprayDebt`, `Debt`) emit spike bursts. |
| Already well-clamped (`<= 0.05 s`) | `0.05 f` (`CarEffects.cpp:413` uses `0.033 f`) | **1×** | `RaceFlight.cpp:67`, `Wildlife.cpp:761`, `Birds.cpp:243`, `RoundController.cpp:184`, `RaceController.cpp:136`, `DriveCamera.cpp:204`, `NewCarLooks.cpp:273`, `TruckLooks.cpp:55,115`, `RunawayChest.cpp:376`, `RoundGame.cpp:431`. |

### Does Unreal's `0.4 s` clamp itself change results?

**Yes — in two opposite ways**, proven directly by comparing `pause 3` (Unreal's `0.4 s` cap) against `pause 3, unclamped` (`3.0 s` raw frame) on `next` before PR #411:

1. **Unreal's `0.4 s` cap prevents catastrophic `3.0 s` single-frame losses** on unclamped round/race actors:
   - `GiantFan 6/0` (`RubberSurfer`): `steady 2,123` → `pause 3`: `2,152 (+1.3%)` vs `pause 3, unclamped`: **`1,913 (-9.9%)`**.
   - `WaterCannon 3/0` (`SurferNoodles`): `steady 1,804` → `pause 3`: `1,804 (0.0%)` vs `pause 3, unclamped`: **`1,622 (-10.1%)`**.
   - `PopcornCannon 5` + `FasterFiring 5`: `steady 20,139` → `pause 3`: `20,096 (-0.2%)` vs `pause 3, unclamped`: **`18,480 (-8.2%)`**.
   - `WaterCannon 6/0` (`SurferNoodles`): `steady 6,288` → `pause 3`: `6,305 (+0.3%)` vs `pause 3, unclamped`: **`5,894 (-6.3%)`**.
   - `AbandonShip` race (60 FPS): `pause 3 at 25`: `136.09 s` (50% win) vs `pause 3 at 25, unclamped`: **`142.86 s` (0% win)**, driven by `ARaceLean::Tick`'s unclamped `Clock += Dt`.
2. **Unreal's `0.4 s` cap still leaves a severe 8× round-vs-car desync and 2× race-vs-car desync** because `MaxPhysicsDeltaTime=0.05` caps the car's Chaos simulation at `50 ms` while `ARoundGame` ran up to `400 ms` (8×) and `ARaceDirector`/`ARacePlane` run up to `100 ms` (2×). Under `pause 3 at 8` (UE-clamped!), `car_rammer` jumped from `tank_lost 7.8 / car_lost 13.5` to **`tank_lost 194.4 / car_lost 64.5`**. Once PR #411 aligns `ARoundGame` to `0.05 s` with `<= 1/60 s` substeps, `pause 3` and `pause 3, unclamped` produce **identical (`0.0%` diff) results**.

---

## 2. Findings fixed in PR #411 (`fix-uneven-step`, merged as `a2ae4eb4`)

### F1 — Round step/physics 8× desync, coarse 100–750 ms substeps, `FFightBeat` EMA poisoning, and unclamped paused `FApp::GetDeltaTime()`

- **Files:** `Game/Source/WipeoutBuggy/RoundGame.cpp:438-495`, `Game/Source/WipeoutBuggy/FightBeat.cpp:33-68`
- **Root cause:** `ARoundGame::Tick` passed unclamped `Dt` into `Steps = Clamp(Ceil(Dt/0.034), 1, 4)`, advancing surfers, towers, tornadoes, and car weapons in giant `100 ms` substeps (up to `400 ms` per frame under Unreal's cap, or `3 s` unclamped) while Chaos car physics capped at `50 ms`. Meanwhile `FFightBeat::Take` fed raw `Dt` into `Usual` EMA (`Usual += (Dt - Usual) * 0.1f`) and emitted single giant beats, and paused branches read unclamped `FApp::GetDeltaTime()`.
- **Fix (commit `4abc3ac6`):** Clamp `SafeDt = FMath::Min(Dt, 0.05f)` (1:1 lockstep with `MaxPhysicsDeltaTime=0.05`), substep frames `> 34 ms` into `<= 1/60 s` slices (`Steps = 3` on a `50 ms` clamped spike; `Steps = 1` unchanged for all steady 30–500 FPS and `8–25 ms` jitter), clamp paused `FApp::GetDeltaTime()` to `0.05f`, and clamp `FFightBeat::Take`'s `Usual` input (`0.034f`) and `Left` (`0.05f`).

### F2 — `ACrowd` attraction spring overshoot/divergence and rider/bring-back multi-fire bursts

- **File:** `Game/Source/WipeoutBuggy/Crowd.cpp:785-792, 1201`
- **Root cause:** Attraction ring radial pull used unbounded explicit Euler gain `6.f * Dt` (`Crowd.cpp:1201`), which overshoots for `Dt > 0.167 s` and diverges (`|1 - 6*Dt| > 1`) for `Dt > 0.333 s`, flinging surfers outward. `RiderWait` and `BringBackWait` used `while` loops that could fire multiple spawns or multi-increment `OutOfReach` on a direct large-`Dt` step.
- **Fix (commit `efec8afb`):** Clamp gain to `FMath::Min(6.f, 1.f / FMath::Max(Dt, 1e-4f))` (identical for all `Dt <= 0.167 s`) and cap `RiderWait`/`BringBackWait` to at most one fire per `Advance` step.

### F3 — `ALootField` chest pickup index invalidation on same-frame expiration

- **File:** `Game/Source/WipeoutBuggy/LootField.cpp:232-234`
- **Root cause:** `ALootField::Advance` saved `Reached = i`, then called `Boxes.RemoveAll(...)`, then called `Touch(Reached)`. If an earlier chest `j < Reached` expired during the same step (amplified by long frames), `Reached` shifted to the wrong chest or went out of bounds and dropped the pickup.
- **Fix (commit `20cf9f23`):** Call `Touch(Reached)` before `Boxes.RemoveAll(...)`.

### Seeded before/after verification (Coast, Medium, seed 1, 120 FPS base)

| Scenario | Variant (`frames:`) | Before (on `next`) | After (PR #411) |
|---|---|---:|---:|
| `GiantFan 6/0` vs 60 `RubberSurfer` | `steady` | 2,123 (0.0%) | **2,123 (0.0%)** |
| `GiantFan 6/0` vs 60 `RubberSurfer` | `spike 100-250 every 1` | 2,376 (+11.9%) | **2,123 (0.0%)** |
| `GiantFan 6/0` vs 60 `RubberSurfer` | `spike 250 every 0.5` | 2,689 (+26.6%) | **2,123 (0.0%)** |
| `GiantFan 6/0` vs 60 `RubberSurfer` | `pause 3 at 15` | 2,152 (+1.3%) | **2,123 (0.0%)** |
| `GiantFan 6/0` vs 60 `RubberSurfer` | `pause 3 at 15, unclamped` | 1,913 (-9.9%) | **2,123 (0.0%)** |
| `SawWheels 5` + `Snacks 1` (`CarDamage=0`) | `steady` | 190,265 (0.0%) | **190,265 (0.0%)** |
| `SawWheels 5` + `Snacks 1` (`CarDamage=0`) | `spike 250 every 0.5` | 165,309 (-13.1%) | **190,265 (0.0%)** |
| `SawWheels 5` + `Snacks 1` (`CarDamage=0`) | `pause 3 at 10, unclamped` | 190,280 (+0.0%) | **190,265 (0.0%)** |
| `WaterCannon 3/0` vs 80 `SurferNoodles` | `steady` | 1,804 (0.0%) | **1,804 (0.0%)** |
| `WaterCannon 3/0` vs 80 `SurferNoodles` | `spike 100-250 every 1` | 1,727 (-4.2%) | **1,804 (0.0%)** |
| `WaterCannon 3/0` vs 80 `SurferNoodles` | `pause 3 at 10, unclamped` | 1,622 (-10.1%) | **1,804 (0.0%)** |
| `PopcornCannon 5` + `FasterFiring 5` (`CarDamage=0`) | `steady` | 20,139 (0.0%) | **20,139 (0.0%)** |
| `PopcornCannon 5` + `FasterFiring 5` (`CarDamage=0`) | `pause 3 at 10, unclamped` | 18,480 (-8.2%) | **20,139 (0.0%)** |
| `WaterCannon 6/0` vs 80 `SurferNoodles` | `steady` | 6,288 (0.0%) | **6,288 (0.0%)** |
| `WaterCannon 6/0` vs 80 `SurferNoodles` | `spike 250 every 0.5` | 6,108 (-2.9%) | **6,305 (+0.3%)** |
| `WaterCannon 6/0` vs 80 `SurferNoodles` | `pause 3 at 15, unclamped` | 5,894 (-6.3%) | **6,288 (0.0%)** |
| `Freezer 0/6` vs 80 `RubberSurfer` | `steady` | 1,587 (0.0%) | **1,587 (0.0%)** |
| `Freezer 0/6` vs 80 `RubberSurfer` | `spike 250 every 0.5` | 1,529 (-3.6%) | **1,587 (0.0%)** |
| `Freezer 0/6` vs 80 `RubberSurfer` | `pause 3 at 15, unclamped` | 1,588 (+0.1%) | **1,587 (0.0%)** |
| `car_rammer` (`waves 1-3`, 2 rounds) | `pause 3 at 8` vs `pause 3 at 15` | `pause 3 at 8`: tank lost 194.4, car lost 64.5 | Clamped & unclamped `pause 3 at 15` identical: tank lost 17.3, car lost 13.2 |

---

## 3. Remaining findings (ordered worst first)

> **R1 to R4 are fixed** (25 December, evening). Everything that runs beside a car now moves by at most `0.05 s` in one picture, as far as the cars' own physics comes: the race with its clock and rivals, the plane, the leaning ship, the belts, the car and the rivals. The belts' arrows can't fall below 0 any more. Of R5, the dam's finale, the boss's bar, the sea's drops and the geysers got the same limit. The descriptions below are how it was before.
>
> **Measured without Unreal,** 24 races each at 60 FPS with 7 rivals. Without long pictures every race is the same as before, to the hundredth of a second. With one of 100 to 250 ms every half second, the mean time was:
>
> | Track | No long pictures | With them, before | With them, now |
> |---|---:|---:|---:|
> | `SaltRush` | 122.7 s | 137.2 s | 123.7 s |
> | `PipeDream` | 138.1 s | 155.6 s | 140.1 s |
> | `FinalBoardingCall` | 140.0 s | 161.1 s | 141.6 s |
>
> **To feel it:** F1 > Speed test, "Try long pictures". The ground of `PipeDream` and `FinalBoardingCall` was today's. **Not measured:** `AbandonShip`, whose ground isn't in the shared folder, and all of it on a real PC.

### R1 — Races: `ARaceDirector` / `ARacePlane` `0.1 s` clamp runs 2× faster than Chaos physics (`0.05 s`) on spikes, shifting finish times by `+7` to `+19 s`

- **Files:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:301`, `Game/Source/WipeoutBuggy/RacePlane.cpp:152, 287`
- **Mechanism:** Both `ARaceDirector::Tick` and `ARacePlane::Tick` clamp `Dt` to `0.1 f`, double `DefaultEngine.ini:11`'s `MaxPhysicsDeltaTime=0.05`. Every loading spike `>= 100 ms` adds `50 ms` of ghost race clock, rival movement, item timers, and plane takeoff countdown during which the car's Chaos physics only moved `50 ms`. In addition, `ARaceDirector::Look()` (`:349-368`), `Finish()` (`:521, 588`), and item/hazard/bridge trigger checks (`:1045, 1107, 1129, 1198, 1248`) test point positions rather than swept segments, though PR #388's 60 Hz `StepRace` substepping reduces per-step travel once `Dt` is clamped to `0.05 s`.
- **Measured on `next` (`harness/scenarios/uneven-frames-races.txt`, 60 FPS, 2 rounds, seed 1, `steady` player, 7 rivals):**

| Track | `steady` | `jitter 8-25` | `spike 100-250 every 3` | `pause 3 at 25` | `pause 3 at 25, unclamped` |
|---|---:|---:|---:|---:|---:|
| `SaltRush` | 126.86 s (0% win) | 118.29 s (100% win) | 123.97 s (50% win) | 123.99 s (100% win) | 127.11 s (50% win) |
| `AbandonShip` | 134.52 s (50% win) | 135.47 s (50% win) | **141.75 s (+7.2 s)** (100% win) | 136.09 s (50% win) | **142.86 s (+8.3 s)** (0% win) |
| `FinalBoardingCall` | 134.56 s (50% win) | **153.89 s (+19.3 s)** (0% win) | **148.97 s (+14.4 s)** (0% win) | **151.45 s (+16.9 s)** (0% win) | 139.29 s (+4.7 s) (50% win) |

*(Note: none of the 30 race runs crashed or stuck (`broken=0`); all finished, but jitter and spikes shifted race outcomes and times by 7–19 s, especially on `FinalBoardingCall` where missing the cargo plane window cascades.)*
- **Recommended fix:** Clamp `ARaceDirector::Tick` and `ARacePlane::Tick` to `0.05 f` (1:1 lockstep with `MaxPhysicsDeltaTime=0.05`).

### R2 — `ARaceLean::Tick` unclamped `Clock += Dt` desyncs ship roll on pauses

- **File:** `Game/Source/WipeoutBuggy/RaceLean.cpp:72-78`
- **Mechanism:** `Clock = Race->GetPhase() == ERacePhase::Count ? 0.f : Clock + Dt;` has no clamp at all. On a `3 s` pause it jumps `0.4 s` (UE-clamped) or `3.0 s` (unclamped) while `ARaceDirector` advances `0.1 s` and physics advances `0.05 s`, shifting the deck roll phase and side-slip forces across the whole remaining race.
- **Measured:** On `AbandonShip`, `pause 3 at 25` finishes in `136.09 s` (50% win) vs `pause 3 at 25, unclamped` in `142.86 s` (0% win).
- **Recommended fix (bundle with R1):** Clamp `Dt` to `0.05 f` (matching `ARaceDirector` and `MaxPhysicsDeltaTime=0.05`), or drive `Clock` directly from `ARaceDirector`'s race clock.

### R3 — `ABuggyPawn::Tick` and `ARaceRival::Tick`: unclamped `Dt` causes jaw-spring Euler blowup (`Dt > 0.222 s`) and false flip/stuck recovery

- **Files:** `Game/Source/WipeoutBuggy/BuggyPawn.cpp:318, 648-673, 885-886`, `Game/Source/WipeoutBuggy/RaceRival.cpp:143, 160-163`
- **Mechanism:**
  1. **Explicit-Euler instability (`BuggyPawn.cpp:885-886`):** `JawSpeed += (-JawOpen * 190.f - JawSpeed * 9.f) * Dt;` has damping factor `1 - 9 * Dt`. For any `Dt > 2 / 9 ≈ 0.222 s`, `|1 - 9 * Dt| > 1` (`-2.6×` per frame at Unreal's `0.4 s` cap, `-26×` at `3.0 s`), flipping sign and amplifying exponentially until `JawOpen` slams into `[0, 16]` or `JawSpeed` overflows.
  2. **False recovery (`BuggyPawn.cpp:648-673`, `RaceRival.cpp:160-163`):** `LyingTime`, `HardTime`, and `StuckTime` accumulate unclamped `Dt`. A single `0.4 s` spike while momentarily airborne or tilted pushes `LyingTime` most of the way to `0.55 s` (and an unclamped pause triggers an instant flip-hop or `Recover()` teleport).
- **Status:** Verified by code inspection; open. It was held while both files were in PR #388, which is merged.
- **Recommended fix (bundle with R1):** Clamp `ABuggyPawn::Tick` and `ARaceRival::Tick` gameplay/timer/spring `Dt` to `0.05 f` (matching `MaxPhysicsDeltaTime=0.05`).

### R4 — `ARaceBelts::Tick`: reverse conveyor belt arrow phase goes negative on large `Dt`

- **File:** `Game/Source/WipeoutBuggy/RaceBelts.cpp:19, 168-171`
- **Mechanism:** `B.Phase = FMath::Fmod(B.Phase + Moves * Dt + ArrowEvery, ArrowEvery);` assumes `Moves * Dt >= -ArrowEvery` (`-6 m`). On a fast reverse belt (e.g. `-20 m/s`) during a `0.4 s` frame, `Moves * Dt = -8 m`, so `B.Phase` becomes negative and arrows jump outside `[B.From, B.Until)` on the loop at line 171.
- **Status:** Verified by code inspection; open. It was held while `RaceBelts.cpp` was in PR #388, which is merged.
- **Recommended fix (bundle with R1):** Clamp `Dt` to `0.05 f` and wrap `B.Phase` with positive modulo (`FMath::Fmod(FMath::Fmod(P, ArrowEvery) + ArrowEvery, ArrowEvery)`).

### R5 — Secondary code-audited items (not reproduced in harness, or mitigated by PR #411)

- **`FTowerAct::Play` (`Game/Source/WipeoutBuggy/TowerAct.cpp:63-69`):** Calls `StopMove(Name)` when starting a new animation move, which can drop pending animation events from an in-flight move if a coarse step causes the next shot to start before the previous clip finishes. Mitigated by PR #411's `<= 16.7 ms` hitch substepping; not reproduced as a measurable damage drop in the harness.
- **`ADamFinale::Tick` (`Game/Source/WipeoutBuggy/DamFinale.cpp:204, 215`):** `Step = GetWorld()->IsPaused() ? 0.f : Dt` is unclamped (while `Real` is clamped to `0.1 s`). Code-audited only; Dam Finale was not tested under uneven frames in the harness.
- **`AMapTricks::Tick` (`Game/Source/WipeoutBuggy/MapTrick.cpp:250`) and `SkiTrick.cpp:162-199`:** `Passed` is clamped to `0.25 f`, allowing the snowball (`SkiTrick.cpp:162, 173`) to jump `250 ms` in one unswept point check if `Crowd()->Clock()` ever jumps `> 50 ms`. Mitigated in rounds by PR #411 capping `RoundGame` to `0.05 s` per frame (at most `50 ms` advance per `AMapTricks::Tick`).
- **`RoundScreens.cpp:477`:** Boss health bar smoothing passes unclamped `FApp::GetDeltaTime()` into `FMath::FInterpTo`, causing the bar to snap after an alt-tab pause (visual only).
- **Unclamped particle debt loops:** `BuggyPawn.cpp:969, 993, 1009` (`DustDebt`, `FlameDebt`, `SmokeDebt`), `Sea.cpp:496, 506, 565` (`MistDebt`, `DropDebt`, `SprayDebt`), `MapActors.cpp:133, 143` (`AGeyser` `Debt`), and `KickerAct.cpp:275` (`TrailDebt`) accumulate `Dt` in a `for (; Debt >= 1.f; Debt -= 1.f)` loop without a clamp or per-frame spawn cap, creating a burst of particles (and secondary frame spike) on recovery from a hitch. Visual/performance only; not tested in Unreal.
- **Single-fire-per-step cooldown truncation & 15 m sweep-disable:** `AArsenal::Advance` (`WeaponPopcorn`), `UTowerActor`, and `DiscoBall` fire at most once per step, and `MoveBoards`/`MoveBirds`/`DizzyBoard` disable sweep checks above 15 m/step. Under PR #411's `<= 16.7 ms` substepping, measured drift stayed within `<= 2%` (`PopcornCannon 5`: `-0.5%` to `+1.3%`; `SawWheels 5`: `0.0%` on spikes, `-1.6%` on jitter; `WaterCannon 6/0`: `+0.3%` on spikes, `-2.0%` on jitter; `WaterCannon 3/0`: `0.0%` on `spike 100-250` and `pause 3`, `-4.6%` on `jitter 8-25` and `spike 250 every 0.5` from a single knockback-boundary shot).

---

## 4. How to reproduce

All scenarios use PR #402's `frames:` option (already on `next`):

```bash
# Defense rounds (towers, car weapons, driving car)
python3 harness/harness.py run harness/scenarios/uneven-frames.txt

# Races (SaltRush, AbandonShip, FinalBoardingCall)
python3 harness/harness.py run harness/scenarios/uneven-frames-races.txt
```

Individual runs can also override frame timing from the command line, for example:

```bash
python3 harness/harness.py run harness/scenarios/first-look.txt --frames "jitter 8-25, spike 100-250 every 2, pause 3 at 20"
```

---

## 5. What was tested and what was not tested

### Tested
- Harness C++ build and `node sim/check-data.mjs` passing on PR #402 (merged) and PR #411 (merged since).
- Deterministic repeatability of `FFrameClock`: fresh `HARNESS_RUNS` runs with identical seeds produced byte-identical results for both rounds (`Coast`, Medium) and races (`SaltRush`).
- Defense round scenarios across `steady`, `jitter 8-25`, `spike 100-250 every 1`, `spike 250 every 0.5`, `pause 3`, and `pause 3, unclamped` before and after PR #411 (`GiantFan 6/0`, `WaterCannon 6/0`, `WaterCannon 3/0`, `Freezer 0/6`, `PopcornCannon 5` + `FasterFiring 5`, `SawWheels 5` + `Snacks 1`, `car_rammer` waves 1–3, plus initial probes on `DiscoBall`, `Boomerang`, `mixed_waves_1_4`, and `tank_cap_burst`).
- Race scenarios on `SaltRush`, `AbandonShip`, and `FinalBoardingCall` at 60 FPS across `steady`, `jitter 8-25`, `spike 100-250 every 3`, `pause 3 at 25`, and `pause 3 at 25, unclamped` (before PR #388 and before race uneven-frame fixes).

### Not tested
- Unreal Editor compilation, real Chaos async physics substeps, or live OS alt-tab / window-drag freezes (the harness steps `UWorld::Physics_` synchronously with `FMath::Min(Dt, 0.05)` to mirror `MaxPhysicsDeltaTime=0.05`).
- `ALootField.cpp` same-frame chest-expiration + pickup race in an isolated scenario (verified by code inspection).
- `ADamFinale`, `AMapTricks` (`SkiTrick` snowball), `ARaceBelts` reverse-belt visual arrows, `ABuggyPawn` jaw-spring animation, `RoundScreens` boss bar, and Unreal Niagara/particle debt bursts (`Sea`, `AGeyser`, `BuggyPawn`, `KickerAct`) — code-audited only.
- Races on the other four tracks (`PipeDream`, `DesertDash`, `CornRun`, `SkiRun`) or combined on top of PR #388.
