# Frame-rate independence (30, 60, 144 and 500 FPS)

**Findings by an agent, 25 December 2026.** Not decided by the owner; nothing in the game's code was changed. Measured on `next` (`d351405e` + harness `fps` setting from PR 317) using the C++ harness (`harness/build/play`) with fixed steps of `1/30`, `1/60`, `1/144` and `1/500` s.

## Architecture context

- Chaos vehicle physics runs async at fixed 120 Hz (`Game/Config/DefaultEngine.ini:8-9`: `bTickPhysicsAsync=True`, `AsyncFixedTimeStepSize=0.008333`).
- `FFightBeat::Take` (`Game/Source/WipeoutBuggy/FightBeat.cpp:33-68`) caps `Surfers->Advance(Think)` and `Towers->Think(Think)` to 60 Hz above ~65 FPS (`bGlides = true` at 144 and 500 FPS; off at 30 and 60 FPS), while `Surfers->PassTime(Dt)`, `Queue` spawning, `DriveIntoSurfers`, `Weapons->Advance`, `MoveTornadoes`, `MoveWaters`, `Finds`, `Chests`, `BuggyPawn::Tick` and `RaceDirector::Tick` run every render frame.

---

## Findings, worst first

### 1. Per-tick tower DoT x `RubberSurfer` flat `ShrugsOff` scales DPS and kills by up to 3.5x-4.7x

- **Code:**
  - `Game/Source/WipeoutBuggy/NewerEnemies.cpp:112-113` (`FNewerEnemies::Takes`): subtracts fixed `E->ShrugsOff * S.MaxHealth` (`0.4 * MaxHealth`) on every non-`Burn` tower `Hurt()` call, floored at `Damage * LeastDamage` (`0.15x`).
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:1183` (`ARoundGame::MoveTornadoes`): `Surfers->Hurt(*S, T.Dps * Dt, { T.Tower, NAME_None });` — runs **every render frame** (outside `FFightBeat`).
  - `Game/Source/WipeoutBuggy/TowerActor.cpp:1010-1019` (`ThinkCannon` Pressure 6 beam), `TowerActor.cpp:1143-1147` (`ThinkFreezer` Blizzard storm), `TowerActor.cpp:1170` (`ThinkFreezer` IceBeam) — run inside `FFightBeat` (30 Hz at 30 FPS vs 60 Hz at 60/144/500 FPS).
- **Why it depends on step length:** Halving `Dt` halves per-hit `Dps * Dt` while subtracting the full flat `0.4 * MaxHealth` twice as often per second, collapsing continuous tower DPS down to the `0.15x` floor at higher rates (up to 4.36x drop on buffed per-frame `MoveTornadoes` and 2x-3.5x on `Freezer` / `WaterCannon` beams).
- **Measured differences (`harness/scenarios/frame-rate-towers.txt`, seed `1`):**
  - **GiantFan 6/0 Tornado vs RubberSurfer (`Medium`, `square 6`, 40 `RubberSurfer`, 60 s):**
    - 30 FPS: **14 beaten**, `2,493.1` dmg, `47.6` XP
    - 60 FPS: **4 beaten**, `2,505.5` dmg, `13.6` XP (**-71% kills**)
    - 144 FPS: **3 beaten**, `2,246.6` dmg, `10.2` XP (**-79% kills**)
    - 500 FPS: **4 beaten**, `2,393.5` dmg, `13.6` XP (**-71% kills**)
  - **Freezer 0/6 Beam vs RubberSurfer (`Easy`, `square 6`, 120 `RubberSurfer`, 40 s):**
    - 30 FPS: **32 beaten**, `335` dmg (**+10.3%**)
    - 60 / 144 / 500 FPS: **30 beaten**, `304` dmg (identical across 60/144/500 because `FFightBeat` holds all three at 60 Hz)

---

### 2. `FFightBeat` (60 Hz) vs per-frame `Weapons->Advance` / `DriveIntoSurfers` leaves stale spatial hash `Cells` and 10%-43% weapon DPS swings

- **Code:**
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:520-559` (`ARoundGame::Fight`)
  - `Game/Source/WipeoutBuggy/FightBeat.cpp:41-67` (`FFightBeat::Take`)
  - `Game/Source/WipeoutBuggy/Crowd.cpp:548-582` (`ACrowd::Spawn`) and `Crowd.cpp:764-852` (`ACrowd::Advance` / `FillCells`)
- **Why it depends on step length:** Above ~65 FPS (144 and 500 FPS), `Think == 0` on 58%-88% of frames, so `FillCells()` does not run while `Queue` spawns surfers and per-frame weapons or car shoves move them. Newly spawned surfers are invisible to `Gather()` / `Near()` / `Along()` for up to `16.7 ms`, weapon-moved surfers stay in stale spatial cells, and projectiles tick around frozen surfers between 60 Hz beats. In addition, `FightBeat.cpp:42-53` uses a per-frame EWMA (`Usual += (Dt - Usual) * 0.1f`) that runs 1 un-glided `6.94 ms` step at 144 FPS startup vs 0 at 500 FPS, shifting beat phase between 144 and 500 FPS.
- **Measured differences (`harness/scenarios/frame-rate-weapons.txt`, `Coast`, `Medium`, `waves: 9-9`, `player: idle`, `place: 32 60 90`, `seconds: 25`, `enemies: 25 SurferNoodles near 40 60 health 400`, seed `1`):**
  - `BeachBall 5`: 30 FPS `9,601` | 60 FPS `8,339` | 144 FPS `8,198` | 500 FPS `11,748` (**42.6% spread**)
  - `RubberDuckArmy 5`: 30 FPS `12,216` | 60 FPS `9,367` | 144 FPS `11,136` | 500 FPS `9,502` (**30.4% spread**)
  - `RoofTower 5`: 30 FPS `6,800` | 60 FPS `6,814` | 144 FPS `5,485` | 500 FPS `6,224` (**19.5% spread**)
  - `UFO 5`: 30 FPS `5,122` | 60 FPS `5,122` | 144 FPS `6,058` | 500 FPS `5,122` (**18.3% spread**)
  - `PersonalWave 5`: 30 FPS `3,619` | 60 FPS `3,149` | 144 FPS `3,102` | 500 FPS `3,102` (**+16.7% at 30 FPS**)
  - `PopcornCannon 5`: 30 FPS `5,664` | 60 FPS `5,707` | 144 FPS `5,106` | 500 FPS `5,135` (**-10.5% once `FFightBeat` turns on**)
  - *(Control in the same scenario: `SeagullSwarm 5` dealt `5,793` at all four rates — 0.0% spread.)*

---

### 3. Weapon cooldown resets drop fractional overshoot — up to -20% DPS at 30 FPS

- **Code:**
  - `Game/Source/WipeoutBuggy/Arsenal.cpp:933-938` (`AArsenal::Advance`): `G->Next = T + (bFired ? G->Every : 0.25f);`
  - `Game/Source/WipeoutBuggy/Arsenal.cpp:895` (`AArsenal::FireElsewhere`): same `T + Every` reset.
- **Why it depends on step length:** Setting `Next = T + Every` instead of `Next += Every` discards overshoot `T - OldNext` on every shot, rounding each cooldown up to `ceil(Every / Dt) * Dt`. At the `0.08 s` floor (fast weapons with `FasterFiring`), each shot takes `0.1000 s` at 30 FPS (10/s, -20%), `0.0833 s` at 60 & 144 FPS (12/s, -4%) and `0.0800 s` at 500 FPS (12.5/s).
- **Measured differences (`harness/scenarios/frame-rate-weapons.txt`, `SquirtGun_FastCooldown`, `seconds: 35`, `enemies: 15 SurferNoodles near 38 60 health 10000`, `weapon: SquirtGun 5`, `effect: FasterFiring 5`, seed `1`):**
  - `SquirtGun` damage:
    - 30 FPS: `9,350.0` (**-18.2% vs 500 FPS**)
    - 60 FPS: `9,802.0` (**-14.2% vs 500 FPS**)
    - 144 FPS: `10,904.0` (**-4.6% vs 500 FPS**)
    - 500 FPS: `11,426.0` (monotonic **21.2% spread**)
  - Same setup with `PopcornCannon 5` + `FasterFiring 5`: 30 FPS `45,361` | 60 FPS `46,405` | 144 FPS `38,311` (**-17.4%**) | 500 FPS `45,089`.

---

### 4. `SendRiders()` skips or double-fires integer seconds when `FFightBeat` glides (144 & 500 FPS)

- **Code:**
  - `Game/Source/WipeoutBuggy/Crowd.cpp:778` (`ACrowd::Advance`): `if (bRides && bThink && FMath::FloorToInt(Now) != FMath::FloorToInt(Now - Dt)) SendRiders();`
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:533-535` and `Game/Source/WipeoutBuggy/FightBeat.cpp:54-67`.
- **Why it depends on step length:** `Now` advances every render frame (`Now_k = Beat.At_k + Beat.Left_k`), whereas `Advance(Think)` checks `(Now_k - Think, Now_k]`. Because `Left_k` oscillates across `[0, 1/60)`, consecutive windows leave gaps up to `4.17 ms` (skipping integer seconds -> 0 riders) or overlaps up to `2.78 ms` (double-firing integer seconds -> 2x riders). At constant 144 FPS, `1/12 s` divides `1.0 s`, so a bad phase locks onto every second of the wave (~8.5% of phases skip every second; ~11.5% double-fire every second; at 500 FPS ~2% skip / ~4% double-fire).
- **Measured differences (`harness/scenarios/frame-rate-riders.txt`, `Coast`, `waves: 17-17`, `player: idle`, `place: 32 60 90`, `seconds: 35`, `wave 17: 200 Surfer in groups of 20 on road 1 from 0 over 20`, seed `1`):**
  - Default `NonstopFirstSeconds = 20`:
    - 30 FPS: `14` riders beaten, `88.2` dmg, `6.2` car health lost
    - 60 FPS: `10` riders beaten, `63.0` dmg, `4.0` car health lost (**-29% riders / -35% car damage**)
    - 144 FPS: `14` riders beaten, `88.2` dmg, `6.8` car health lost
    - 500 FPS: `14` riders beaten, `88.2` dmg, `6.8` car health lost
  - Shifting wave start by 25 ms (`set: rules.NonstopFirstSeconds = 20.025`): flips 30, 144 and 500 FPS from `14` down to `10` beaten, with car health lost `4.0` (30 & 60 FPS) vs `3.4` (144 & 500 FPS).

---

### 5. 1-frame `TG_PrePhysics -> TG_PostPhysics` car and rival input/state lag makes races 10-22 s faster at 500 FPS than 30 FPS and shifts drift/jump trajectories

- **Code:**
  - `Game/Source/WipeoutBuggy/BuggyPawn.cpp:61, 309-310, 326` (`ABuggyPawn` constructor, `ReadInput`, `Tick`).
  - `Game/Source/WipeoutBuggy/RaceDirector.cpp:52, 452-459` (`ARaceDirector::Drive`) and `Game/Source/WipeoutBuggy/RaceRival.cpp:32, 153-155` (`ARaceRival::Tick`).
  - Compounded in races by per-frame RNG consumption in `Game/Source/WipeoutBuggy/RaceHunt.cpp:89-91` and `Game/Source/WipeoutBuggy/RaceBrain.cpp:105`.
- **Why it depends on step length:** `RaceDirector::Drive` (and `DriveTest` / `RoundTest` / player input) write inputs in `TG_PrePhysics`, while `BuggyPawn::Tick` and `RaceRival::Tick` copy `Input -> Shared` and read `Sim.State` in `TG_PostPhysics`. At 30 FPS, steering, throttle, boost and rubberband-speed commands suffer a `33.3 ms` delay and stay frozen across 4 physics substeps (`66.7 ms` total staleness, ~1.5 m at race speed) vs `2.0 ms` (updated every 120 Hz substep) at 500 FPS. At 30 FPS cars weave wider in drifts, hit walls, fall off courses and finish slower.
- **Measured differences:**
  - **`PipeDream` race (`harness/scenarios/frame-rate-races.txt`, `player: steady`, `rivals: 7`, `rounds: 3`, seed `1`):**
    - 30 FPS: player avg `145.3 s` (winner `144.5 s`, 1.0 falls, 0.7 stuck, 8 trouble spots) — seed 2: `152.7 s`
    - 60 FPS: player avg `139.9 s` (winner `136.8 s`, 0.7 falls, 0.0 stuck) — seed 2: `142.0 s`
    - 144 FPS: player avg `140.6 s` (winner `137.5 s`, 0.3 falls, 0.0 stuck) — seed 2: `145.5 s`
    - 500 FPS: player avg **`133.4 s`** (winner **`129.6 s`**, 0.0 falls, 0.0 stuck, 1 trouble spot) — seed 2: **`130.3 s`** (**-11.8 s avg player time, statistically significant / "not chance"; -22.4 s on seed 2**)
  - **`SaltRush` race (`race: SaltRush`, `player: steady`, `rivals: 7`, `rounds: 3`, seed `1`):**
    - 30 FPS: `121.6 s` (winner `121.5 s`) | 60 FPS: `127.6 s` (`127.4 s`) | 144 FPS: `120.0 s` (`118.9 s`) | 500 FPS: **`113.0 s`** (**`112.8 s`**; seed 3: `107.7 s` vs `135.2 s` at 60 FPS).
  - **`-DriveTest=all` on `Coast` (`HARNESS_FPS=30/60/144/500`, `harness/build/play . harness/maps Coast -DriveTest=all -Seed=1`):**
    - `drift_road_3`: time `19.00 / 17.95 / 17.17 / 16.80 s`; drift time `17.13 / 16.02 / 14.34 / 13.40 s`; `boost_left` **`0.67 / 0.33 / 0.18 / 0.13`** (5.2x difference from wider counter-steer swing keeping `bSwinging` active in `Game/Source/WipeoutBuggy/BuggySim.cpp:332`).
    - `air_pull_low` (jump): travelled `120.55 / 137.03 / 155.92 / 167.06 m` (+38.6% from 30 to 500 FPS).
    - `gorge_boost` (jump): time `7.40 / 7.07 / 6.25 / 6.20 s`, travelled `154.00 / 147.05 / 130.64 / 129.71 m`.
    - `tip_bump_left_95_0`: travelled `92.78 / 85.25 / 85.02 / 84.82 m`, `max_speed` `30.05 / 27.31 / 27.30 / 27.28 m/s`, `boost_left` `0.25 / 0 / 0 / 0`.
    - **Stale velocity after `PlaceAt` at 500 FPS:** `BuggyPawn::PlaceAt` does not clear `Sim.State.Velocity` before the next 120 Hz physics substep; at 500 FPS (`Dt = 2 ms < 8.33 ms`), `GetState().Velocity` still reports the prior run's speed on frame 1 (e.g. `road_2_in` `max_speed`: `16.97 / 17.02 / 17.02 / 21.79 m/s`; `tip_bank_right_60_0`: `17.30 / 17.40 / 17.46 / 27.68 m/s`).

---

### 6. Non-swept projectile, orbit and carpet hit checks skip surfers at 30 FPS

- **Code:**
  - `InflatableFlamingo` orbit (`Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:1136-1161`, `AArsenal::MoveBirds`): orbits at `160 deg/s` (`~3900 cm/s` at Lv5 reach), jumping ~`130 cm`/frame at 30 FPS with only a point-in-time circle check `Near(P, Wide, W)` and `Rest = T + 1.2`.
  - `BoomerangSurfboard` (`Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:549-560`, `AArsenal::MoveBoards`) and `DizzyBoard` (`Game/Source/WipeoutBuggy/WeaponDizzyBoard.cpp:179`): return speed `~6920-10220 cm/s` (`231-341 cm`/frame at 30 FPS) vs `210 cm` circle radius — outer ~16.5% of hit corridor falls between frames at 30 FPS.
  - `StretchLimo` Red Carpet (`Game/Source/WipeoutBuggy/NewCarTricks.cpp:559-583`, `FRedCarpet::Advance`, *static analysis — not run in harness*): rolling edge advances at `dTail/dt = 55.56 * u m/s` (`1.85 * u m/frame` at 30 FPS) while checking a non-swept `1.30 m` window `[Tail - 0.5, Tail + 0.8]`. For `Tail > 12.3 m` (51% of the 25 m carpet), 30 FPS leaves untouched gaps up to `0.55 m` wide (0 gaps at 60/144/500 FPS).
- **Measured differences (`harness/scenarios/frame-rate-weapons.txt`, seed `1`):**
  - `InflatableFlamingo 5` (`seconds: 25`, `health 400`): 30 FPS `13,794` (**-16.2% vs 500 FPS**) | 60 FPS `15,937` | 144 FPS `15,937` | 500 FPS `16,462`. (In `Flamingo_Orbit` with `seconds: 35`, `health 5000`: `16,275 / 17,325 / 16,800 / 17,850`, **-8.8%** at 30 vs 500 FPS.)
  - `BoomerangSurfboard 5`: 30 FPS `6,438` | 60 FPS `6,508` | 144 FPS `6,907` | 500 FPS `5,744` (**17.9% spread**).

---

### 7. Multi-bounce / multi-hop projectiles reset `T = 0.f` on every bounce (+11%-19% slower at 30 FPS)

- **Code:**
  - `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:236-278` (`AArsenal::MoveBalls`, `BeachBall` & `Pinball`): `B.T = 0.f` on each bounce; `Flight` floor `0.24 s` -> `0.2667 s` at 30 FPS (+11.1%), `0.2500 s` at 60 FPS (+4.2%), `0.2431 s` at 144 FPS (+1.3%), `0.2400 s` at 500 FPS.
  - `Game/Source/WipeoutBuggy/WeaponFlipFlopLauncher.cpp:180-186` and `Game/Source/WipeoutBuggy/WeaponDriveIn.cpp:150-152`: `F.T = 0.f`; `Flight` floor `0.14 s` -> `0.1667 s` at 30 FPS (+19.0%) vs `0.1400 s` at 500 FPS.
- **Measured differences (`harness/scenarios/frame-rate-weapons.txt`, seed `1`):**
  - `FlipFlopLauncher 5` + `FasterFiring 5` (`seconds: 35`, `health 10000`): 30 FPS `17,922` | 60 FPS `19,807` | 144 FPS `16,936` | 500 FPS `19,256` (**14.5% spread**).
  - `Pinball 1` (`seconds: 35`, `health 10000`): 30 FPS `81,546` | 60 FPS `97,298` | 144 FPS `91,216` | 500 FPS `81,313` (**16.4% spread**).

---

### 8. Fixed vertical-step floors let projectiles climb 80-89 deg cliffs at 144/500 FPS *(static analysis)*

- **Code:**
  - `Game/Source/WipeoutBuggy/WeaponSawWheels.cpp:281-282` (`FSawAct::Step`): `Abs(Height - B.At.Z) > Max(1.5f * Pace * Dt, 60.f)` -> max climbable slope **56.3 deg** (30 FPS) / **67.4 deg** (60) / **80.1 deg** (144) / **87.1 deg** (500).
  - `Game/Source/WipeoutBuggy/WeaponGhostCars.cpp:401` (`FGhostAct::Run`): `Max(2.5f * Speed * Dt, 40.f)` -> max slope **69.4 / 79.4 / 85.5 / 88.7 deg**.
  - `Game/Source/WipeoutBuggy/WeaponStrike.h:91` (`FStrikeAct::Move`): `Ground > S->Pos.Z + 90.f` -> max slope **59.3 / 73.5 / 83.0 / 88.0 deg**.
- **Steps to repeat:** Place the car 5 m before a 70-80 deg embankment on `Coast` or `Dam` with evolved `SawWheels` (`Loose Screws`) and compare turnaround distance `B.Gone` across 30, 60, 144 and 500 FPS.

---

### 9. Per-frame division by `Dt` against 120 Hz async physics (`WeaponGiftWrap`, `WeaponFireTornado`) *(static analysis)*

- **Code:**
  - `Game/Source/WipeoutBuggy/WeaponGiftWrap.cpp:341-342, 357` (`FGiftWrapAct::MoveTied`): `Fast = Dist2D(P.At, P.Was) / Max(Dt, 0.001f)`. Because car position updates at 120 Hz (`8.33 ms`), on the physics-step frame at 500 FPS (`2 ms`) `Fast` is inflated **4.17x** (1.2x at 144 FPS). A car crawling at `100 cm/s` (below the `300 cm/s` drag-damage threshold) computes `Fast = 416.7 cm/s` at 500 FPS, triggering drag hits and inflated knockback where 30 and 60 FPS deal `0`.
  - `Game/Source/WipeoutBuggy/WeaponFireTornado.cpp:102, 112` (`FFireTornadoAct::Fly`): `SetPhysicsLinearVelocity(((Want - At) / Clamp(Dt, 0.002f, 0.05f)).GetClampedToMaxSize(6500.))` is **16.7x stiffer** at 500 FPS than 30 FPS; a `13 cm` lag during non-physics frames saturates `6500 cm/s` and overshoots by >4x on the next `8.33 ms` physics step.

---

### 10. `SquareWheels` curse resets `Bumps = 0` instead of subtracting `Every` — up to -29% fewer bumps at 30 FPS *(static analysis)*

- **Code:** `Game/Source/WipeoutBuggy/FindsWheel.cpp:195-199` (`Bumps += Speed * Dt / 100.f; if (Bumps > 3.2f) { Bumps = 0; ... }`, runs every frame).
- **Magnitude:** At 30 m/s: `450` (-20.0%) / `514` (-8.6%) / `540` (-4.0%) / `555` (-1.3%) bumps/min at 30 / 60 / 144 / 500 FPS. At 45 m/s boost: `600` (-28.9%) / `720` (-14.7%) / `785` (-7.0%) / `833` (-1.3%) bumps/min.

---

### 11. Tower shot cooldowns & `ATowerActor::Every()` drop overshoot; `FireTrail` / `SunscreenSlick` / `SlipAndSlide` / `JugglingAct` DoT timers drop overshoot

- **Code:**
  - `Game/Source/WipeoutBuggy/TowerActor.cpp:827-834, 915, 1027, 1187`, `StormTowers.cpp:70, 189`, `KickerAct.cpp:160`, `GurgleAct.cpp:59`, `PhonyAct.cpp:352`, `MergedTowers.cpp:433`.
  - `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:778, 786` (`FireTrail`: `0.25 s` check rounds to `0.2667 s` at 30 FPS -> surfer `0.5 s` rest pushes hits to `0.5333 s`, -6.25% DPS at 30 FPS), `WeaponSunscreen.cpp:55, 62`, `WeaponSlipAndSlide.cpp:76, 244` (-4.0% at 144 FPS, -6.25% at 30 FPS), `WeaponJugglingAct.cpp:82` (+11.1% slower grab cadence at 30/60 FPS vs 500 FPS).
- **Measured differences (`harness/scenarios/frame-rate-towers.txt`, seed `1`):**
  - `WaterCannon 3/0` on `square 6`, `wave 9: 80 SurferNoodles`, 60 s: 30 FPS `2,657.9` (`7` beaten) | 60 FPS `2,769.7` (`8` beaten) | 144 FPS `2,685.7` (`7` beaten) | 500 FPS `2,707.2` (`8` beaten) (**4.2% spread**).
  - `LightningTower 0/6` on `square 6`, `wave 9: 40 SurferKitchen`, 45 s: 30 FPS `42,982` vs 60/144/500 FPS `42,442` (**1.3%**).

---

### 12. Symplectic Euler knockback & knock-up shortfall (`Push` / `Slide` / `MoveFlying`)

- **Code:** `Game/Source/WipeoutBuggy/Crowd.cpp:855-862, 983-990, 1498` (inside `FFightBeat`).
- **Why it depends on step length:** Velocity is decremented before `Pos += Vel * Dt`, causing a `-V_0 * Dt / 2` shortfall: a `0.5 m` push travels `0.437 m` (-12.6%) at 30 FPS vs `0.468 m` (-6.4%) at 60/144/500 FPS; a `380 cm/s` ram knock-up peaks at `42.0 cm` (-12.7%) at 30 FPS vs `45.0 cm` (-6.5%) at 60/144/500 FPS.
- **Measured difference (`harness/scenarios/frame-rate-towers.txt`, `Push_CrowdCarrier`, `WaterCannon 0/0` on `square 6`, `15 CrowdCarrier`, 55 s, seed `1`):** 30 FPS `90` dmg vs 60/144/500 FPS `87` dmg (**+2.6%**; 60/144/500 identical).

---

### 13. Linear Euler smoothing (`Min(Dt * k, 1.f)` instead of `1 - Exp(-k * Dt)`)

- `Game/Source/WipeoutBuggy/WeaponLaserHeadlights.cpp:263` (`Dt * 14.f`): effective turn rate `18.86 / 15.93 / 14.72 / 14.20 /s` at 30 / 60 / 144 / 500 FPS (+33% faster at 30 FPS). Measured (`frame-rate-weapons.txt`, `LaserHeadlights 5`, seed `1`): 30 FPS `9,765` (-5.4%) | 60 FPS `10,323` | 144 FPS `10,289` | 500 FPS `10,241`.
- `Game/Source/WipeoutBuggy/RoundGame.cpp:1009-1012` (`DriveIntoSurfers`, `Dt * 14.f`, every frame): low-speed shove clears `84.8% / 79.7% / 76.1% / 75.8%` in `0.10 s` (+32% faster at 30 FPS).
- `Game/Source/WipeoutBuggy/RaceBelts.cpp:149` (`Dt * 9.f`, every frame, *static analysis*): conveyor belt carry accelerates 18% faster at 30 FPS (`10.70/s`) than 500 FPS (`9.08/s`).
- `Game/Source/WipeoutBuggy/Crowd.cpp:1287`, `CrowdFast.cpp:371`, `BossMoves.cpp:153`, `FreshFights.cpp:670` (`12.f * Dt`, inside `FFightBeat`): surfers lag `30 cm` behind `Along` at 30 FPS vs `40 cm` at 60/144/500 FPS.

---

### 14. Smaller timer & probability discrepancies, and full-round drift

- **Burn strict `< BurnUntil` & unclamped final tick** (`Game/Source/WipeoutBuggy/Crowd.cpp:809, 823`): drops 1 tick (-1.11% at 30 FPS vs -0.56% at 60 FPS for exact `3.0 s` burns; +/-1 tick with `Beat.Left` phase at 144/500 FPS). Measured on `WaterCannon 0/3` vs `40 SurferNoodles` (seed `1`): 30 FPS `1,253.9` (`3` beaten) vs 60/144/500 FPS `1,203.3` (`2` beaten).
- **Dropping race bridges reset `B.Time = 0.f`** (`Game/Source/WipeoutBuggy/RaceDirector.cpp:1192-1203`, *static analysis*): total creak + fall takes `0.800 s` at 30 FPS vs `0.767 / 0.757 / 0.752 s` at 60 / 144 / 500 FPS (+50 ms / ~1.2 m travel at 30 FPS).
- **Tornado launch roll `Dice.FRand() < Dt * 3.f`** (`Game/Source/WipeoutBuggy/RoundGame.cpp:1176`): +0.74% launch probability per second at 30 vs 500 FPS and consumes `Dice` 16.7x faster at 500 FPS.
- **Combined drift in realistic full fights (`Coast`, `Medium`, `waves: 1-8`, `player: mixed`, `rounds: 3`, seed `1`):**
  - 30 FPS: car damage share `54%`, car lost `29` (lowest `78%`), XP earned `2,597`, unspent XP `405`
  - 60 FPS: car damage share `66%`, car lost `17` (lowest `87%`), XP earned `2,525`, unspent XP `163`
  - 144 FPS: car damage share `62%`, car lost `14` (lowest `89%`), XP earned `2,536`, unspent XP `205`
  - 500 FPS: car damage share `61%`, car lost `22` (lowest `83%`), XP earned `2,441`, unspent XP `175`

---

## Test-runner / robot FPS dependencies (not game bugs)

- `Game/Source/WipeoutBuggy/DriveTest.cpp:471`: `Moved = Dist(Cam, LastCam) / Max(Dt * 60.f, 0.5f)` clamps denominator at `0.5f` above 120 FPS, scaling camera-jump measurements down to `0.24x` at 500 FPS.
- `Game/Source/WipeoutBuggy/RaceTest.cpp:92, 100-102`: `T = float(Frames++) / Rate` assumes `Rate` matches actual FPS, and `Frames % 3 == 1` fires per frame.
- `Game/Source/WipeoutBuggy/WeaponTest.cpp:183, 196, 264`: `Car->AddBoost(0.02f)` per frame (16.7x more boost/s at 500 vs 30 FPS) and `Quiet = 15` frames.
- `Game/Source/WipeoutBuggy/RoundTest.cpp:204, 226, 264, 578, 599, 651`: overshoot-dropping robot decision timers and per-frame `Drive(Dt)` steering.

---

## What was tested and what wasn't

### Tested
- **Seeded fights at 30, 60, 144 and 500 FPS (harness):**
  - 18 isolated car weapons (`PersonalWave`, `SharkPack`, `BeachBall`, `RubberDuckArmy`, `BoomerangSurfboard`, `LaserHeadlights`, `PopcornCannon`, `SquirtGun`, `FlipFlopLauncher`, `SeagullSwarm`, `BlackHoleDrain`, `UFO`, `CrabCrew`, `InflatableFlamingo`, `SunscreenSlick`, `SawWheels`, `WhaleDrop`, `RoofTower`), plus high-HP fast-cooldown `SquirtGun` / `PopcornCannon` / `FlipFlopLauncher` / `Pinball` sweeps (`harness/scenarios/frame-rate-weapons.txt`).
  - Isolated tower DoT, burn, push and cooldown duels (`WaterCannon`, `Freezer`, `GiantFan`, `LightningTower`, `MaxVolume` against `RubberSurfer`, `SurferNoodles`, `SurferKitchen`, `CrowdCarrier`; `harness/scenarios/frame-rate-towers.txt`).
  - Wave 17 `SendRiders` sweeps, baseline and +25 ms start shift (`harness/scenarios/frame-rate-riders.txt`).
  - Multi-seed full `Coast` fights (`waves: 1-8`, `player: mixed`, 3 seeds x 4 rates).
- **Seeded drives and races at 30, 60, 144 and 500 FPS (harness):**
  - Full `-DriveTest=all` on `Coast` (all 271 scripted runs across 30, 60, 144 and 500 FPS).
  - Seeded `PipeDream` (`harness/scenarios/frame-rate-races.txt`) and `SaltRush` races (`player: steady`, 7 rivals, 3 seeds x 4 rates each).
- **Static code audit** of gameplay C++ in `Game/Source/WipeoutBuggy/`.

### Not tested
- **Real Unreal Engine runtime** (all runs used the C++ harness with its 120 Hz async physics model, not `UnrealEditor-Cmd` or packaged Windows builds).
- **Direct harness execution** for findings marked *static analysis*: `StretchLimo` Red Carpet (`NewCarTricks.cpp`), `SawWheels` / `GhostCars` / `Strike` cliff-climb slope checks, `WeaponGiftWrap` crawl speed inflation, `WeaponFireTornado` Ole! velocity clamp, `SquareWheels` wheel curse, `RaceBelts` conveyor acceleration, and dropping bridge timing (`RaceDirector.cpp:1192-1203`).
- `Redwater`, `Dam`, and new-map defense rounds (`Corn`, `Ship`, `Airport`, `Ski`, `Moon`), merged towers, and endless mode across 30/60/144/500 FPS.
