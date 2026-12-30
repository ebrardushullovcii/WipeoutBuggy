# Races audit (all 7 tracks, all 16 cars)

**Findings by an agent, 25 December 2026.** Not decided by the owner; no balance numbers, art, or design rules were changed. Measured on `next` (`0faa6262` + PR 358 harness staging for multi-lap routes and `FinalBoardingCall`'s rolling cargo plane) using the C++ harness (`harness/build/play`) across **769 completed races** (`98`–`128` races per track) covering all 7 race tracks, all 16 cars (`15` in `data/cars.csv` + `ShoppingCart` in `data/secret_cars.csv`), both `:new` and `:full` upgrade stages, and `good`, `average`, `careful`, and `none` player modes.

Two code bugs found during this audit (the `FinalBoardingCall` missed-rival finish-place bug and the harness multi-lap/plane staging omission) are fixed in **PR 358**. All remaining findings below are reported only.

---

## Findings, worst first

### 1. Wrong finish places on `FinalBoardingCall` when rivals miss the plane *(fixed in PR 358)*

- **Code:**
  - `Game/Source/WipeoutBuggy/RacePlane.cpp:100-101` (`ARacePlane::LineFor`)
  - `Game/Source/WipeoutBuggy/RacePlane.cpp:273` (`ARacePlane::SeatNewcomers`)
  - `Game/Source/WipeoutBuggy/RaceDirector.cpp:402` (`ARaceDirector::GetOrder`) and `RaceDirector.cpp:520` (`ARaceDirector::Watch`)
- **What goes wrong:** After the cargo plane door closes (`Now.IsShut()`), `LineFor()` returns `1e9f` for the player but `Track` (`2468.85 m`) for rivals. During the 3 s `OverAfter` window before `EndMissed()`, any rival who also missed the plane and rolls across `2468.85 m` triggers `Finish(X)` → `bFinished = true` with a finish time, even though `SeatNewcomers()` rejects them because `Now.IsShut()` is true. `GetOrder()` then sorts `bFinished` strictly ahead of `!bFinished`, ranking missed rivals ahead of the player even when the player was further down the runway.
- **Frequency:** Triggered in **28 of 120** `FinalBoardingCall` races (`19/90` in Sweep 1, `9/30` in Sweep 2), including **2 direct rank inversions** ahead of the player.
- **Repro #1:** Track `FinalBoardingCall`, car `Buggy:new`, seed `103` (race 3 of `-RaceSeed=100`), spot `2468.85–2491.52 m`:
  - Before PR 358: `#5 Soda` missed the plane (`reached = 2487.84 m`) yet got `time = 210.45 s` (`bFinished = true`), placing ahead of `#6 You` (`reached = 2491.52 m`, `time = 0.00`, `3.68 m` ahead of `Soda`).
  ```bash
  HARNESS_SAVED=/tmp/fbc_repro1 HARNESS_SECONDS=2400 ./harness/build/play . harness/maps FinalBoardingCall \
    -RaceTest=3 -RacePlayer=good -RaceGarage=Buggy:new -RaceSeed=100 -RaceTag=repro1
  ```
- **Repro #2:** Track `FinalBoardingCall`, car `BumperCar:full`, seed `203` (race 3 of `-RaceSeed=200`), spot `2468.85–2484.00 m`:
  - Before PR 358: missed rival `#7 Lime` (`reached = 2479.12 m`, `time = 169.22 s`) placed ahead of `#8 You` (`reached = 2483.56 m`, `time = 0.00`, `4.44 m` ahead of `Lime`).
  ```bash
  HARNESS_SAVED=/tmp/fbc_repro2 HARNESS_SECONDS=2400 ./harness/build/play . harness/maps FinalBoardingCall \
    -RaceTest=3 -RacePlayer=good -RaceGarage=BumperCar:full -RaceSeed=200 -RaceTag=repro2
  ```

---

### 2. Elevated shortcut boardwalks overhang the main road at car-roof height (0.15 m–2.98 m) on 4 tracks

> **Checked in Unreal on 25 December: the stuck counts of this finding are not reliable.** They come from the harness, which stops a car from both sides of a face. Unreal stops it only from the side the face looks to. In the game, cars on the road drive up through these floors and don't get stuck there: in 24 Unreal races on `FinalBoardingCall`, `DownTheDrain` and `BlackRun`, none of the 14 stuck cars was at a fork. The harness does the same since 25 December: the ground of a map stops a car, a ray or a shot only from the side a face looks to. The counts below were made before that, so read them as "a floor is in the way here", not as "cars get stuck here". On the ground of `PipeDream` as it was then, "stuck near 300 m" went from 26, 23 and 28 cars in 12 races to 0, 1 and 0 with the change.
>
> The floors were over the road as measured. Since then `FinalBoardingCall`, `DownTheDrain`, `BlackRun` and `PipeDream` have been rebuilt so that no shortcut floor is over the road (see "The forks" in each race's README). A stuck car is no longer put back on top of a boardwalk when it fits under it (`PutBack.cpp`).

- **Code:**
  - `art/race-airport/source/build.py:97-104` (`FinalBoardingCall` — `Duty Free • boardwalk`, `Jet Bridge • boardwalk`)
  - `art/race-drain/source/build.py:93-103` (`DownTheDrain` — `Carpool Lane • boardwalk`, `Express Shipping • boardwalk`)
  - `art/race-black-run/source/build.py:114-123` (`BlackRun` — `Chalet Roofs • boardwalk`, `Bob Run • boardwalk`)
  - `art/race-canyon/source/build.py:116-121` (`PipeDream` — `Pool Roofs • boardwalk`, `Open Pipe • boardwalk`)
  - Why clearance scripts missed them: `art/race-drain/source/clearance.py:21` and `art/race-airport/source/clearance.py:21` exclude all `Track_solid` meshes (which include the boardwalks), and `art/race-canyon/source/clearance.py:28` explicitly excludes `[cut_names[i] + ' • boardwalk']`.
  - Secondary respawn interaction: when a car gets stuck underneath an overhanging boardwalk (`+1.2 m`), `ARaceRival::PlaceAt` (`Game/Source/WipeoutBuggy/RaceRival.cpp:192`) and `ABuggyPawn::PlaceAt` (`Game/Source/WipeoutBuggy/BuggyPawn.cpp:507`) trace downward from `Where + 250 cm` (`+2.5 m`), which can hit the boardwalk above and respawn the car on top of the shortcut instead of the main road.
- **What goes wrong:** Where elevated shortcut boardwalks merge back into (or fork from) the main road, the boardwalk slab overhangs the main road inside `Track_solid`, descending from ~`2–3 m` down to `0.15 m` right across the centreline (`U = 0`). Main-road cars wedge underneath until `StuckSeconds` respawns them. Verified both by race telemetry (`536` stuck hits across these zones in Sweep 1 + Sweep 2) and by direct `1 m × 1 m` raycasts against the exported `Track_solid` collision meshes in the race code's own `S` / `U` coordinates (`RaceTrack.cpp:44-50`, `U < 0` left, `U > 0` right, main road half-width `11.6 m` at all eight spots).
- **Car collision roof heights above the road** (`(HullHeight + Roof.Z + RoofSize.X) / 100` from `CarModels.h`, `CarModels.cpp`, `CarsNew.cpp`, `CarsHome.cpp`, `Trucks.cpp`, `CarCart.cpp`, and `BuggyPawn.cpp:117-118`; rivals `(HullHeight + 60 + 55) / 100` from `RaceRival.cpp:21-26, 46-47`):
  - **Player cars (`1.62 m`–`2.82 m` collision; `MonsterTruck` visual `3.04 m`):** `Motorcycle` `1.62 m`, `BumperCar` `1.78 m`, `Dragster` `1.82 m`, `Lawnmower` `1.84 m`, `SwanBoat` `1.88 m`, `LostLuggage` / `StretchLimo` / `FlyingSaucer` `1.90 m`, `Buggy` `1.92 m`, `SnowCat` / `PopcornHarvester` / `RunawayPiano` `2.00 m`, `ShoppingCart` `2.02 m`, `IceCreamTruck` `2.29 m`, `TowTruck` `2.38 m`, `MonsterTruck` `2.82 m` (`3.04 m` visual).
  - **Rivals (`1.87 m`–`1.95 m`):** `Board` `1.87 m`, `Kart` `1.91 m`, `Boat` `1.95 m`.
  - Because all eight boardwalks drop below `1.62 m` right across the main road (`0.15–1.56 m` at `U = 0` on seven of the eight, and `0.16–2.39 m` on `Pool Roofs`), **every single car and rival collides with all eight boardwalks**.

| Track | Boardwalk | Where (`S` along road, `≤ 3.04 m` clearance) | Clearance above road (overall / at `U = 0`) | Lateral span `U` & side | Stuck hits (Sweep 1 + 2) | Example (car, seed, racer, spot) |
|---|---|---|---|---|---:|---|
| `FinalBoardingCall` | `Jet Bridge • boardwalk` (exit) | `1551–1587 m` | `0.15–1.93 m` (`U = 0`: `0.16–1.29 m`) | `U = -11.5..+11.5 m` (**right**, full width) | `120 + 31 = 151` | `Buggy:full`, seed `201`, `Ria` at `1567 m, -7.6 m` |
| `DownTheDrain` | `Express Shipping • boardwalk` (exit) | `1791–1817 m` | `0.15–2.90 m` (`U = 0`: `0.17–1.56 m`) | `U = -7.6..+11.4 m` (**right**, past centre) | `81 + 46 = 127` | `Buggy:new`, seed `101`, `Soda` at `1801 m, -4.3 m`; `Buggy:full`, seed `201`, `You` at `1795 m, -0.3 m` |
| `BlackRun` | `Bob Run • boardwalk` (exit) | `1302–1341 m` | `0.15–1.09 m` (`U = 0`: `0.15–0.84 m`) | `U = -11.6..+10.4 m` (**left**, nearly full width) | `80 + 29 = 109` | `Buggy:full`, seed `201`, `Jett` at `1312 m, +3.5 m` |
| `FinalBoardingCall` | `Duty Free • boardwalk` (exit) | `310–354 m` | `0.15–1.67 m` (`U = 0`: `0.18–1.16 m`) | `U = -11.6..+7.4 m` (**left**, past centre) | `43 + 13 = 56` | `Buggy:new`, seed `101`, `Lime` at `321 m, +3.2 m` |
| `DownTheDrain` | `Carpool Lane • boardwalk` (exit) | `594–623 m` | `0.15–2.77 m` (`U = 0`: `0.15–1.42 m`) | `U = -11.6..+7.4 m` (**left**, past centre) | `37 + 18 = 55` | `BumperCar:new`, seed `101`, `Lime` at `604 m, +4.0 m` |
| `BlackRun` | `Chalet Roofs • boardwalk` (exit) | `278–316 m` | `0.15–2.07 m` (`U = 0`: `0.15–0.97 m`) | `U = -5.6..+11.4 m` (**right**, past centre) | `22 + 9 = 31` | `Buggy:full`, seed `201`, `Squall` at `283 m, -0.3 m` |
| `PipeDream` | `Open Pipe • boardwalk` (entry) | `1439–1476 m` | `0.15–2.04 m` (`U = 0`: `0.17–1.45 m`) | `U = -11.6..+11.5 m` (**left**, full width) | `7` | `Buggy:new`, seed `102`, `Jett` at `1488 m, +12.8 m` |
| `PipeDream` | `Pool Roofs • boardwalk` (entry) | `94–130 m` (`≤ 4 m`: `94–133 m`) | `0.15–2.98 m` (`U = 0`: `0.16–2.39 m`) | `U = -11.6..+11.4 m` (**right**, full width) | `0` *(entry ramp)* | Visible directly from start grid on `PipeDream` |

```bash
# FinalBoardingCall (Jet Bridge 1567 m)
HARNESS_SAVED=/tmp/stuck_fbc HARNESS_SECONDS=600 ./harness/build/play . harness/maps FinalBoardingCall \
  -RaceTest=1 -RacePlayer=good -RaceGarage=Buggy:full -RaceSeed=200 -RaceTag=stuck

# DownTheDrain (Express Shipping 1795 m)
HARNESS_SAVED=/tmp/stuck_dtd HARNESS_SECONDS=600 ./harness/build/play . harness/maps DownTheDrain \
  -RaceTest=1 -RacePlayer=good -RaceGarage=Buggy:full -RaceSeed=200 -RaceTag=stuck

# BlackRun (Chalet Roofs 283 m & Bob Run 1312 m)
HARNESS_SAVED=/tmp/stuck_br HARNESS_SECONDS=600 ./harness/build/play . harness/maps BlackRun \
  -RaceTest=1 -RacePlayer=good -RaceGarage=Buggy:full -RaceSeed=200 -RaceTag=stuck

# PipeDream (Open Pipe 1488 m)
HARNESS_SAVED=/tmp/stuck_pd HARNESS_SECONDS=1200 ./harness/build/play . harness/maps PipeDream \
  -RaceTest=2 -RacePlayer=good -RaceGarage=Buggy:new -RaceSeed=100 -RaceTag=stuck
```

---

### 3. `Dragster` (`0/53` wins) and `BumperCar` (`10%–25%` wins) — car handicap vs. harness driver braking

- **Code & Data:**
  - `Game/Source/WipeoutBuggy/RaceBrain.cpp:304-306` & `RaceBrain.cpp:317-333`: the bend-braking check explicitly skips the player (`if (!Me.bPlayer && ... && Speed > 22.f)`), and drifting unconditionally forces `In.Throttle = 1.f`. The harness player driver therefore **never brakes for bends** — even for cars with tight high-speed steering limits.
  - `Game/Source/WipeoutBuggy/RaceRival.cpp:124` (`BaseTop = What.TopSpeed * Car.TopSpeed;`) and `RaceDirector.cpp:271` (`Hunt.Reset(PlayerTuning().TopSpeed);`): rivals scale their top speed proportionally to the player's `Car.TopSpeed`.
  - `Game/Source/WipeoutBuggy/CarsNew.cpp:152-161` (`MakeDragster`: `SteerAngleFast <= 11°`, `SteerResponse *= 0.8`, `TurnIn *= 0.75`) and `data/cars.csv:10` (`TopSpeed = 17.5`, `Health = 59`, `CornerGrip = 0.40`, `SoftGroundSlowdown = 3.2`, `RamDamageTaken = 1.88`).
  - `Game/Source/WipeoutBuggy/CarsNew.cpp:88-96` (`MakeBumperCar`: `SteerAngleFast <= 9°`, `SteerAngleSlow = 24°`, `Mass = 600 kg`) and `data/cars.csv:8`.
- **Where they fail with today's harness driver (14 races each across all 7 tracks × 2 seeds, `-RacePlayer=good`):**
  - **`Dragster:new` (`89` troubles: `62` stuck, `6` off-course, `17` missed jump; only `4` flipped `Up.Z < 0.35`, all on missed jumps):** `42/89` troubles occur upright (`Up.Z = +0.96..+1.00`) in `R = 48–67 m` bends (`SaltRush` `S = 726 m, 1256 m, 1753 m, 1822 m`; `PipeDream` `S = 202 m`) where it enters too fast for its `11°` fast-steer limit, runs wide off the outside into walls/banks, and stalls (`0.3–6.7 m/s`).
  - **`Dragster:full` (`41` troubles: `20` stuck, `6` off-course, `8` missed jump; `1` flip on a jump):** `22/41` in `R = 55–71 m` bends (`SaltRush` `161 m` at `25.2 m/s`, `595 m`, `904 m`; `PipeDream` `272–275 m`).
  - **`BumperCar:new` (`48` troubles: `42` stuck, `3` off-course, `3` missed jump; `1` flip on a jump):** `27/48` upright in `R = 50–60 m` bends (`SaltRush` `1300 m, 1822 m`; `PipeDream` `110 m, 1484 m` at `12.3 m/s`, `1607 m, 1971 m`).
  - **`BumperCar:full` (`31` troubles: `20` stuck, `10` off-course, `1` missed jump; `1` flip on a jump):** `18/31` upright in `R = 48–71 m` bends, sailing off the outside at `18–19 m/s` (`SaltRush` `1155 m` at `11.6 m/s`, `1497 m` at `19.2 m/s`, `1765 m` at `18.5 m/s`; `PipeDream` `560 m` at `10.4 m/s`).
- **Early-braking driver experiment (local test only — reverted, nothing committed):** Tested enabling car-aware bend braking for `Me.bPlayer` in `RaceBrain.cpp:304` (scaling lateral grip by `SideGrip * min(SteerAngleFast / 15, 1)`, removing the `Speed > 22` gate, looking `88–104 m` ahead, and suppressing drift full-throttle override while braking) across the exact same 7 tracks × 2 seeds = 14 races per stage:

| Car & Stage | Test Driver | Races | Win% | Podium% | DNF% | Avg Place | Stucks | Falls | Wipeouts |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Dragster:new` | `0: current` (`RaceBrain.cpp` as-is) | 14 | 0.0% | 0.0% | 57% | 7.86 | 62 | 89 | 10 |
| `Dragster:new` | `1: early-brake` (`K=0.35`, `88 m` ahead) | 14 | 0.0% | 0.0% | 50% | 7.71 | 46 | 68 | 14 |
| `Dragster:new` | `2: cautious` (`K=0.22`, `104 m` ahead) | 14 | 7.1% | 21.4% | 14% | 6.21 | 33 | 51 | 27 |
| `Dragster:full` | `0: current` | 14 | 0.0% | 0.0% | 14% | 7.64 | 20 | 41 | 4 |
| `Dragster:full` | `1: early-brake` | 14 | 0.0% | 7.1% | 7% | 7.14 | 11 | 24 | 9 |
| `Dragster:full` | `2: cautious` | 14 | 0.0% | 14.3% | 14% | 6.86 | 8 | 19 | 3 |
| `BumperCar:new` | `0: current` | 14 | 7.1% | 14.3% | 14% | 5.36 | 42 | 48 | 23 |
| `BumperCar:new` | `1: early-brake` | 14 | **35.7%** | **50.0%** | 14% | **4.07** | 39 | 48 | 22 |
| `BumperCar:new` | `2: cautious` | 14 | 28.6% | 35.7% | 14% | 4.64 | 42 | 48 | 19 |
| `BumperCar:full` | `0: current` | 14 | 14.3% | 35.7% | 7% | 5.14 | 20 | 31 | 4 |
| `BumperCar:full` | `1: early-brake` | 14 | **35.7%** | **57.1%** | 7% | **3.79** | 14 | 23 | 5 |
| `BumperCar:full` | `2: cautious` | 14 | 28.6% | 50.0% | 7% | 4.07 | 20 | 24 | 10 |

- **Verdict:**
  - **No, the harness driver does NOT brake early enough for either car's turning circle (`SteerAngleFast` `9°` / `11°`).**
  - **`BumperCar` is mostly a harness-driver problem:** simply adding car-aware bend braking (`1: early-brake`) raises its win rate from `7.1%` → `35.7%` (`:new`) and `14.3%` → `35.7%` (`:full`), podiums to `50%–57%`, making it genuinely competitive.
  - **`Dragster` is BOTH a harness-driver problem AND a real race-scaling handicap:** cautious early braking cuts its stucks by `47%–60%` and drops `:new` DNFs from `57%` → `14%`, **yet `Dragster:full` still wins `0/14` (`0.0%`, avg place `6.86`)**. Because `RaceRival.cpp:124` scales all 7 rivals up to `Dragster`'s `17.5 m/s` top speed while rivals keep normal nimble steering and higher durability, braking early enough to make `R = 50–65 m` bends with `11°` steering leaves `Dragster` unable to match the rivals on pace (and `:new` takes `27` wipeouts with `59 HP` and `1.88x` ram damage taken). Conversely, slow tough cars (`Lawnmower`, `SnowCat`, `MonsterTruck`) slow all 7 rivals down to `11.0–12.3 m/s`, giving them `81.2%` `:full` win rates.
- **Commands to see it (baseline harness):**
  ```bash
  # Dragster:new (DNF 8th across all 3 seeds on AbandonShip)
  HARNESS_SAVED=/tmp/dragster_as HARNESS_SECONDS=2400 ./harness/build/play . harness/maps AbandonShip \
    -RaceTest=3 -RacePlayer=good -RaceGarage=Dragster:new -RaceSeed=100 -RaceTag=dragster

  # Dragster:full with average player (8th on both seeds on SaltRush)
  HARNESS_SAVED=/tmp/dragster_sr HARNESS_SECONDS=2400 ./harness/build/play . harness/maps SaltRush \
    -RaceTest=2 -RacePlayer=average -RaceGarage=Dragster:full -RaceSeed=400 -RaceTag=dragster

  # BumperCar:full off-course bends on SaltRush (1155 m, 1497 m, 1765 m)
  HARNESS_SAVED=/tmp/bumper_sr HARNESS_SECONDS=1200 ./harness/build/play . harness/maps SaltRush \
    -RaceTest=2 -RacePlayer=good -RaceGarage=BumperCar:full -RaceSeed=200 -RaceTag=bumper
  ```

---

### 4. Secondary track obstacles & jump failure hotspots

- **`DownTheDrain` — `Floating roof` at `S = 1134 m` (`art/race-drain/source/build.py:122-126`):** **43 stucks** (`30` Sweep 1 + `13` Sweep 2).
  - Repro: `DownTheDrain`, `Buggy:new`, seed `101` (`-RaceSeed=100` race 1), `Jett` stuck at `1136 m, -15.5 m` and `You` stuck at `1141 m, -12.0 m`.
  - **Repaired since:** the six roofs were tilted around the world's axes instead of their own (`rotation_mode='ZXY'`), so this one stood with a corner 1.24 m above the road. With `'YXZ'` all six lie in the water as planned. In 40 harness races on the same seeds, cars stuck here went from 11 to 0.
  ```bash
  HARNESS_SAVED=/tmp/dtd_roof HARNESS_SECONDS=600 ./harness/build/play . harness/maps DownTheDrain \
    -RaceTest=1 -RacePlayer=good -RaceGarage=Buggy:new -RaceSeed=100 -RaceTag=roof
  ```
- **`BlackRun` — Steepest Moon Hop (`0.38` ramp on `+14%` climb) at `S = 2000–2025 m` (`art/race-black-run/source/route.py:42`):** **17 stucks** on stock (`:new`) cars (`IceCreamTruck`, `Lawnmower`, `MonsterTruck`, `RunawayPiano`, `LostLuggage`) stalling on the ~52% combined slope / low-gravity hop.
  - Repro: `BlackRun`, `IceCreamTruck:new`, seed `102` (`-RaceSeed=100` race 2), `Tug` stuck at `2014 m, -3.6 m`.
  ```bash
  HARNESS_SAVED=/tmp/br_hop HARNESS_SECONDS=1200 ./harness/build/play . harness/maps BlackRun \
    -RaceTest=2 -RacePlayer=good -RaceGarage=IceCreamTruck:new -RaceSeed=100 -RaceTag=hop
  ```
- **`BlackRun` — Jump #2 (`lip = 551 m, gap = 24 m`) & Jump #1 (`lip = 365 m, gap = 18 m`):** **43 missed jumps** at `550–575 m` (`35` Sweep 1 + `8` Sweep 2, e.g. `BlackRun`, `Buggy:full`, seed `202`, `Squall` at `562 m, -7.2 m`) and **19 missed jumps** at `375–400 m` (e.g. `BlackRun`, `Buggy:new`, seed `101`, `Tug` at `376 m, -7.3 m`).
  ```bash
  HARNESS_SAVED=/tmp/br_jump HARNESS_SECONDS=1200 ./harness/build/play . harness/maps BlackRun \
    -RaceTest=2 -RacePlayer=good -RaceGarage=Buggy:full -RaceSeed=200 -RaceTag=jump
  ```

---

### 5. Harness multi-lap and rolling plane staging omissions *(fixed in PR 358)*

- **Code:** `harness/Stage.cpp:33-40` (`PlaceTrack`).
- **What went wrong:** `PlaceTrack()` did not load `lap`/`lap_from` from `route` JSON (causing `ShortCut` to run as 1 lap instead of 2, breaking `LapAt()`, `SameSpot()`, and `IsFirstCut()`) and omitted the `Plane • parked` moving span (causing `FinalBoardingCall` to log `Race: Flight 10 isn't in the list of things that move` and disable `ARacePlane`).

---

### 6. Harness physics artifact: on-road pair floor-falls (`127` events across all 7 tracks)

> **Partly repaired on 30 December.** A ball whose middle is inside another car's box is now pushed out by the side with the shortest way for the whole car, and never down into the road unless that car really is below. How many floor-falls are left hasn't been counted again.

- **Code:** `harness/engine/Engine.cpp:277` (`Contacts`) and `harness/engine/Physics.cpp:143` (`FRigid::Solve`).
- **What goes wrong:** `100` events in Sweep 1 + `27` in Sweep 2 logged `off the course` on flat road (`|u| < 6 m`), always as **colliding pairs of cars** at `~0 m/s` (e.g. `DownTheDrain`, `FlyingSaucer:full`, seed `201`, `Tug` at `355 m, +0.3 m` and `Jett` at `356 m, +0.4 m`; `ShortCut`, `FlyingSaucer:new`, seed `102`, `Squall` at `189 m, +0.2 m` and `Lime` at `188 m, -0.1 m`; `FinalBoardingCall`, `IceCreamTruck:new`, seed `101`, `You` at `1035 m, +5.4 m` and `Soda` at `1036 m, +4.3 m`).
- **Root cause (confirmed via frame-by-frame trace):** Ground meshes at those spots are intact with `+1.0` upward normals. When two cars overlap horizontally, a sphere of Car A sits below the top face of Car B's collision box; `Engine.cpp:277` computes contact normal `D / d` (`X - Q`), which points downward (`Z = -0.55..-0.84`) and drives balls below the 0-thickness `Track_solid` ground triangle. Once a ball is below the triangle plane, `Engine.cpp:277` also returns `-Z` for the ground triangle, and `Physics.cpp:143` marches both cars straight down through the floor at `1000 * Dt` (`~16.7 cm/frame`) despite near-zero `Vz` until `Above < -7 m`. This is a harness solver artifact, not a real Unreal/Chaos floor hole.
- **Command to see it:**
  ```bash
  HARNESS_SAVED=/tmp/floor_fall HARNESS_SECONDS=600 ./harness/build/play . harness/maps DownTheDrain \
    -RaceTest=1 -RacePlayer=good -RaceGarage=FlyingSaucer:full -RaceSeed=200 -RaceTag=fall
  # Inspect /tmp/floor_fall/RaceTests/fall.json -> Tug (355 m, 0.3 m) & Jett (356 m, 0.4 m)
  ```

---

### 7. Rival water-state defects *(code audit only; no failing seed observed)*

- `Game/Source/WipeoutBuggy/RaceRival.cpp:116`: hardcodes `Sim.WaterLevel = 2.f;` instead of reading `ADriveMap::WaterAt(GetWorld())` (unlike `BuggyPawn.cpp:157` and `RaceDirector.cpp:76`). On dry tracks (`PipeDream`, `ShortCut`, `FinalBoardingCall`, `BlackRun`, where `WaterLevel = -5000 cm`), a rival falling below `Z = 0` would see bogus water depth/drag.
- `Game/Source/WipeoutBuggy/RaceRival.cpp:198-200`: `ARaceRival::PlaceAt()` does not clear `Sim.State.WaterDepth = State.WaterDepth = 0.f;` (unlike `BuggyPawn.cpp:519`, which explicitly clears it so the next frame does not think a respawned car is still underwater).
- Zero `"in the water"` fall events occurred across all 769 races (`Above < -7 m` caught falls before water checks triggered).

---

### 7. Cars that were driving again got put back as "stuck" *(fixed with the rule below)*

- **Code:** `ARaceDirector::Watch` in `Game/Source/WipeoutBuggy/RaceDirector.cpp`, the part "Going nowhere".
- **What went wrong:** The rule asked for 3 m beyond the furthest point a car had reached, within 3 s, or 6 m/s along the road. A car that was hit loses a few metres, turns round and drives on. After 3 s it was often driving again at 4 to 5 m/s and was put back anyway. The same happened on a belt that runs against the race, where a car drives and the belt takes most of the way back.
- **Where it showed:** before the baggage sorter of `FinalBoardingCall` (570 to 715 m, a 21 to 26 % climb right after the hits of the first half), on its belts (985 to 1288 m), and at the first pipe drop of `PipeDream` (572 m). Nothing solid stands at any of these places and no face there is steep.
- **The rule now:** a car is stuck when it wants to drive and gets nowhere. It gets somewhere when it is 3 m on, by itself, from the spot in any direction, or when it is under way at more than 3 m/s. A belt's share is taken out, so driving against one is making way. Without way along the road for 6 s it is put back whatever it does, as before.
- **Not seen, but possible:** a rival that drives against a belt slower than the belt runs is never stuck by either part of the rule, because the belt's share counts as its own way. It slides back off the belt and tries again. If it never gets past, only the race's clock ends that. None of the 52 races below showed it.
- **Checked in Unreal, 52 races with `Buggy:new`, the same seeds before and after:**

| Track | Races | Put back before | Put back after | Time of everybody, after against before |
| --- | --- | --- | --- | --- |
| `FinalBoardingCall` | 24 | 40 | 11 | +0.2 % (give or take 1.0 %) |
| `PipeDream` | 12 | 14 | 7 | +0.3 % (give or take 1.4 %) |
| `BlackRun` | 8 | 8 | 4 | +2.6 % (give or take 2.1 %) |
| `DownTheDrain` | 8 | 6 | 1 | -0.6 % (give or take 2.4 %) |

- **A car that really hangs** is put back as fast as before: a rival held in place on `BlackRun` at 400 m was put back after 3.00 s with the old rule and after 2.90 s with the new one.
- **The cars still put back** had moved less than 3 m in 3 s: most went back and forth in the same place.

## Laps, shortcuts & finish-order checks

- **0 lap-count or shortcut-skip anomalies** across all 769 races (every racer's 100 m `splits` array stayed strictly monotonic with no teleport jumps).
- Only `ShortCut` is multi-lap (`lap = 1193.79 m`, `lap_from = 128.0 m`, `length = 2464.30 m` → 2 laps). `ARaceTrack::Follow()` (`Game/Source/WipeoutBuggy/RaceTrack.cpp:103-120`) restricts searches to `Around(Spot.S - 45, Spot.S + 45)` and `[C.Start - 12, C.End + 12]`, preventing lap skips on `ShortCut` and cross-track jumps at the figure-8 level crossings (`PipeDream`, `DownTheDrain`, `AbandonShip`, `BlackRun`).
- **0 finish-order invariant violations** on the other 6 tracks (`FinalBoardingCall` missed-rival ranking was the sole finish-place bug).

---

## Win rates per car and track

Are any cars hopeless or unbeatable?

- **Hopeless:** `Dragster` (`0/53` wins across `:new`, `:full`, `good`, `average`, `careful`; `47%` DNF; 8th place in `46/53` races).
- **Very weak:** `BumperCar` (`10.0%` `:new`, `25.0%` `:full`, `0/6` on `FinalBoardingCall` and `BlackRun`).
- **Unbeatable:** None. The strongest `:full` cars (`Lawnmower`, `SnowCat`, `MonsterTruck` at `81.2%`) and strongest `:new` car (`ShoppingCart` at `71.4%`, `MonsterTruck` at `66.7%`) still lose ~20%–30% of races.

### Stock cars (`:new`, `-RacePlayer=good`, 287 races)

| Car | Races | Win% | Podium% | DNF% | Avg Place | SaltR | PipeD | DownT | Aband | Short | Final | Black |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ShoppingCart | 14 | 71.4% | 92.9% | 0% | 1.43 | 2/2 | 0/2 | 2/2 | 2/2 | 2/2 | 1/2 | 1/2 |
| MonsterTruck | 18 | 66.7% | 77.8% | 6% | 2.17 | 2/2 | 0/2 | 2/2 | 1/3 | 3/3 | 2/3 | 2/3 |
| PopcornHarvester | 17 | 64.7% | 94.1% | 6% | 1.41 | 2/3 | 0/2 | 2/2 | 2/2 | 2/2 | 1/3 | 2/3 |
| RunawayPiano | 17 | 64.7% | 94.1% | 0% | 1.71 | 2/2 | 0/2 | 2/2 | 1/2 | 3/3 | 1/3 | 2/3 |
| StretchLimo | 18 | 55.6% | 100.0% | 0% | 1.67 | 2/3 | 1/2 | 1/2 | 1/2 | 1/3 | 2/3 | 2/3 |
| SnowCat | 21 | 52.4% | 81.0% | 10% | 1.90 | 3/3 | 1/3 | 1/3 | 1/3 | 3/3 | 1/3 | 1/3 |
| TowTruck | 18 | 50.0% | 77.8% | 6% | 2.39 | 2/2 | 1/2 | 1/2 | 0/3 | 3/3 | 2/3 | 0/3 |
| SwanBoat | 19 | 47.4% | 78.9% | 5% | 2.26 | 0/2 | 1/3 | 2/2 | 0/3 | 3/3 | 2/3 | 1/3 |
| FlyingSaucer | 17 | 47.1% | 76.5% | 6% | 2.18 | 2/2 | 1/2 | 0/2 | 0/2 | 2/3 | 1/3 | 2/3 |
| Lawnmower | 20 | 45.0% | 75.0% | 15% | 2.60 | 2/2 | 1/3 | 2/3 | 1/3 | 2/3 | 0/3 | 1/3 |
| Buggy | 17 | 41.2% | 82.4% | 6% | 2.12 | 0/2 | 1/2 | 0/2 | 0/2 | 2/3 | 2/3 | 2/3 |
| LostLuggage | 17 | 41.2% | 76.5% | 6% | 2.47 | 1/2 | 1/2 | 0/2 | 1/2 | 1/3 | 1/3 | 2/3 |
| IceCreamTruck | 17 | 35.3% | 70.6% | 6% | 2.41 | 1/2 | 1/2 | 0/2 | 0/2 | 2/3 | 2/3 | 0/3 |
| Motorcycle | 16 | 31.2% | 62.5% | 6% | 2.75 | 0/2 | 1/2 | 1/2 | 0/2 | 1/2 | 1/3 | 1/3 |
| BumperCar | 20 | 10.0% | 20.0% | 15% | 5.25 | 1/2 | 0/3 | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 |
| Dragster | 21 | 0.0% | 0.0% | 57% | 7.90 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

### Fully upgraded cars (`:full`, `-RacePlayer=good`, 256 races)

| Car | Races | Win% | Podium% | DNF% | Avg Place | SaltR | PipeD | DownT | Aband | Short | Final | Black |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lawnmower | 16 | 81.2% | 100.0% | 0% | 1.25 | 2/2 | 2/2 | 1/2 | 2/2 | 2/2 | 1/3 | 3/3 |
| SnowCat | 16 | 81.2% | 100.0% | 0% | 1.25 | 1/2 | 2/2 | 1/2 | 2/2 | 2/2 | 2/3 | 3/3 |
| MonsterTruck | 16 | 81.2% | 93.8% | 0% | 1.44 | 2/2 | 0/2 | 2/2 | 2/2 | 2/2 | 2/3 | 3/3 |
| PopcornHarvester | 16 | 75.0% | 93.8% | 0% | 1.38 | 2/2 | 0/2 | 2/2 | 2/2 | 2/2 | 2/3 | 2/3 |
| IceCreamTruck | 16 | 75.0% | 93.8% | 0% | 1.56 | 2/2 | 1/2 | 2/2 | 2/2 | 1/2 | 2/3 | 2/3 |
| RunawayPiano | 16 | 68.8% | 100.0% | 0% | 1.38 | 1/2 | 2/2 | 2/2 | 1/2 | 2/2 | 0/3 | 3/3 |
| TowTruck | 16 | 68.8% | 93.8% | 0% | 1.75 | 1/2 | 2/2 | 2/2 | 1/2 | 2/2 | 3/3 | 0/3 |
| LostLuggage | 17 | 64.7% | 88.2% | 0% | 2.00 | 2/2 | 2/2 | 1/2 | 2/2 | 2/3 | 1/3 | 1/3 |
| Buggy | 16 | 62.5% | 87.5% | 0% | 1.69 | 2/2 | 2/2 | 0/2 | 1/2 | 2/2 | 1/3 | 2/3 |
| FlyingSaucer | 17 | 52.9% | 94.1% | 0% | 1.71 | 1/2 | 0/2 | 0/2 | 2/2 | 3/3 | 2/3 | 1/3 |
| StretchLimo | 16 | 50.0% | 81.2% | 0% | 2.50 | 1/2 | 1/2 | 2/2 | 1/2 | 0/2 | 1/3 | 2/3 |
| ShoppingCart | 14 | 50.0% | 85.7% | 0% | 2.36 | 2/2 | 0/2 | 0/2 | 1/2 | 2/2 | 2/2 | 0/2 |
| SwanBoat | 16 | 43.8% | 81.2% | 0% | 2.12 | 1/2 | 2/2 | 2/2 | 1/2 | 0/2 | 0/3 | 1/3 |
| Motorcycle | 16 | 43.8% | 75.0% | 0% | 2.62 | 0/2 | 1/2 | 1/2 | 0/2 | 2/2 | 1/3 | 1/3 |
| BumperCar | 16 | 25.0% | 37.5% | 12% | 4.88 | 2/2 | 1/2 | 0/2 | 0/2 | 1/2 | 0/3 | 0/3 |
| Dragster | 16 | 0.0% | 6.2% | 12% | 7.38 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/3 | 0/3 |

### Track summary (15 `cars.csv` cars combined, `-RacePlayer=good`)

| Track | Stage | Races | Win% | DNF% | Avg Place |
|---|---|---:|---:|---:|---:|
| `SaltRush` | `new` / `full` | 34 / 30 | 58.8% / 66.7% | 0.0% / 0.0% | 2.41 / 1.93 |
| `PipeDream` | `new` / `full` | 35 / 30 | 28.6% / 60.0% | 5.7% / 0.0% | 3.23 / 2.20 |
| `DownTheDrain` | `new` / `full` | 34 / 30 | 41.2% / 60.0% | 2.9% / 0.0% | 2.91 / 2.07 |
| `AbandonShip` | `new` / `full` | 37 / 30 | 21.6% / 63.3% | 8.1% / 0.0% | 3.08 / 2.67 |
| `ShortCut` | `new` / `full` | 43 / 32 | 67.4% / 71.9% | 4.7% / 0.0% | 2.19 / 1.84 |
| `FinalBoardingCall` | `new` / `full` | 45 / 45 | 40.0% / 40.0% | 44.4% / 8.9% | 3.11 / 2.56 |
| `BlackRun` | `new` / `full` | 45 / 45 | 40.0% / 55.6% | 2.2% / 0.0% | 2.87 / 2.71 |

---

## What was tested and what wasn't

- **Tested:** 769 C++ harness races across all 7 exported tracks (`SaltRush` 102, `PipeDream` 103, `DownTheDrain` 98, `AbandonShip` 101, `ShortCut` 113, `FinalBoardingCall` 128, `BlackRun` 124), all 16 cars (`:new` and `:full`), `good`/`average`/`careful`/`none` player modes, direct `Track_solid` raycast inspection on all 7 tracks, and frame-by-frame diagnostic tracing of pair floor-falls.
- **Not tested:** Not compiled or played in Unreal Engine (Chaos physics, visual rendering, audio, `SRaceScreens::Result` HUD layout, F1 menu UI, and human keyboard/gamepad driving were not tested). `RaceRival.cpp` water defects were found by code audit only.
