# Road Trip Job 7 — Bosses Audit & Findings

- **Branch:** `trip-jobs/07-bosses-vm4`
- **Start commit:** `b337c44d` (`origin/claude/project-thread-9mcjwf`)
- **Status:** **WIP — Baseline 4-level and move-by-move audit complete; code fixes queued next (one commit per finding, bug fixes kept separate from any number changes).**
- **Scope:** All 10 bosses in `data/trip_bosses.csv` across all 4 difficulty levels (`Easy`, `Medium`, `Hard`, `Wipeout`) and all 18 boss moves: fight duration, move dodgeability against each boss's ground sign and line, moves that never hit or always hit, and whether `SurferKing` feels like the end.
- **Baseline checks on `b337c44d`:**
  - `cd harness && make -j$(nproc) GAME=../Game/Source/WipeoutBuggy OUT=build` — clean build.
  - `./build/play tripkeys ..` — `0 failed`.
  - `./build/play foes ..` — `0 failed`.
  - `python3 names.py` — clean (empty output, exit 0).

---

## 1. Confirmed Bugs & Findings (Worst First)

### Finding 1 (CRITICAL — Move Never Hits): `Charge` deals 0% Charge damage on `LordThermidor`, `BigBrenda`, and `ExcessBaggage`
- **Where:** `Game/Source/WipeoutBuggy/Bosses.cpp:263` (`ACrowd::BossMeetsCar`), `Game/Source/WipeoutBuggy/FreshFights.cpp:107-167` (`FFreshBosses::MeetsCar`), `Game/Source/WipeoutBuggy/TripBosses.cpp:205-222`.
- **Root cause:** `TripBosses.cpp:208` sets `S.Boss.Act = EBossAct::Charge;` relying on `ACrowd::BossMeetsCar` to deal Charge damage and launch the car. However, `Bosses.cpp:263` immediately diverts every boss known to `FreshBosses` (`LordThermidor`, `BigBrenda`, `ExcessBaggage`, `CuckooKlaus`, `PlanetGouda`) into `Fresh.MeetsCar(S)` — even though `TripFoes.cpp:310` set `Trip.Surfers->Fresh.bOnlyLooks = true`. `FFreshBosses::MeetsCar` never checks `bOnlyLooks` and has **zero `EBossAct::Charge` handling**.
- **Measured proof (`./build/play bosses .. moves` & `./build/play bosses .. player 3`):**
  - `SurfVan`, `SharkRider`, `BoardGiant`, `SurferKing` `Charge`: **1 hit, 18% car** on parked (`Still`) and driving (`Straight`) cars; `SurfVan` dealt `26–46%` Charge damage in live fights.
  - `LordThermidor`, `BigBrenda`, `ExcessBaggage` `Charge`: **0 hits, 0% car** on a parked car directly in their lane (`Still`), and only ordinary `3–5%` car-ram contact on `Straight` (`0%` Charge damage across all 5 live fights each).
- **Two more `FreshFights.cpp:MeetsCar` leaks in Road Trip from the same missing `bOnlyLooks` guard:**
  - **`PlanetGouda` `Dive` (`Still: 0 h 0%`, `Straight: 2 h 30%`, live fights: `PlanetGouda rammed 16–51%`):** `FreshFights.cpp:107` does not check `S.bUnder` (`Bosses.cpp:265` does). While `PlanetGouda` travels underground (`S.bUnder = true`), `MeetsCar` collides with the car underground and tosses it into the air right before `Dive` surfaces, making `Dive` miss a parked car (`0%`) while hitting moving cars twice (underground bump + landing).
  - **`CuckooKlaus` (`FreshFights.cpp:116-120`):** Runs normal-round `HitPendulum(S, M)` when the car drives within `|Y| < 185 cm`, even during Road Trip (`bOnlyLooks = true`).

### Finding 2 (CRITICAL — Unfair / Undodgeable Spike): `Wave` (`SharkRider`, `CuckooKlaus`, `SurferKing`) has no ground warning before launch and bypasses `Spare()` / `HitRest`
- **Where:** `Game/Source/WipeoutBuggy/TripBosses.cpp:282-298`, `Game/Source/WipeoutBuggy/BossMoves.cpp:255-266`, `Game/Source/WipeoutBuggy/RoadTrip.cpp:225`.
- **Root cause:**
  1. During the `1.1 s` wind-up (`TripBosses.cpp:287`), `Wave` shows **no ground sign**. Only at the exact instant `C.SendWave(W)` spawns the `19 m/s` wave (`Width = 18 m` -> `9 m` half-width) does line 293 paint a pale `0.3 s` `Lane` (`Damage = 0`). Neither a human reacting to the ground sign nor `TripBot` (`good`) gets warning time to clear 9 m laterally.
  2. `BossMoves.cpp:262` calls `Round->HurtCar(W.CarDamage, W.Boss.ToString())` with `Who = nullptr`. `RoadTrip.cpp:225` only applies `Foes.Spare(*this, Damage)` when `Who && Who->Info->bBoss`. Thus `Wave` completely bypasses both `FTripFoes::Spare()` (the 30% / 20%-in-court leeway cap) and `HitRest` (`0.7 s` hit cooldown), allowing Phase 1/2 multi-wave volleys (`Rolls = 2..3`, `0.7 s` apart) to stack uncapped damage.
  3. Secondary trap (`BossMoves.cpp:253`): `MoveWaves` breaks any wave within `17 m` of `Map->Tank` (`(0,0)` on `Blank`) even in Road Trip where there is no water tank — breaking waves invisibly near the origin.
- **Measured proof (`./build/play bosses .. moves` away from `(0,0)` & 4-level `player 2` sweep):**
  - Isolated `Wave` trial (reacting with full perpendicular boost the moment the `0.3 s` warning lane appears):
    - `SharkRider wave`: `Still 1 h 21%`, `Straight 3 h 52%`, **`SignDodge 3 h 52%`** (undodgeable once the late warning appears!).
    - `CuckooKlaus wave`: `Still 2 h 42%` (exceeds `Spare()`'s `30%` cap!), `Straight 3 h 61%`, **`SignDodge 17 h 50%`**.
    - `SurferKing wave`: `Still 1 h 21%`, `Straight 1 h 21%`, **`SignDodge 1 h 21%`**.
  - Live fights (`player` across all 4 levels):
    - `CuckooKlaus` `Wave` alone dealt **42–84%** (Easy), **120–296%** (Medium, `427%` total), **132–217%** (Hard, `345%` total), and **369–514%** (Wipeout, **`797%` total!!**), making `CuckooKlaus` **2.5x deadlier than the final boss `SurferKing` (`287%`) on Wipeout**.
    - `SurferKing` `Wave` + `Charge` dealt **46–84%** (Easy), **70–167%** (Medium), **96–167%** (Hard), and **92–172%** (Wipeout), dwarfing all his other moves combined (`Trip SurferKing 23–83%`).

### Finding 3 (HIGH — Sign/Hitbox Mismatch): `Charge` hits `3.3 m` off centerline, cleanly outside its `2.8 m` painted warning lane
- **Where:** `Game/Source/WipeoutBuggy/TripBosses.cpp:63, 216` (`Lane(..., 280.f, .85f)`), `Game/Source/WipeoutBuggy/Bosses.cpp:270-271` (`Wide + 110.f = 370 cm` / `440 cm` for `SurfVan`).
- **Measured proof (`./build/play bosses .. moves`):**
  - Parking the car at `3.3 m` off the charge centerline (0.5 m clear of the `2.8 m` painted lane edge): **`SurfVan`, `SharkRider`, `BoardGiant`, and `SurferKing` ALL hit for `18%` car damage (`edge3.3m=18%`, `far6m=0%`)**.

### Finding 4 (HIGH — Move Never Hits Parked Car): `KiteCaptain` `Swoop` tosses the car out of its own landing circle right before impact (`0%` damage)
- **Where:** `Game/Source/WipeoutBuggy/TripBosses.cpp:247-281`, `Game/Source/WipeoutBuggy/Bosses.cpp:271, 315`.
- **Root cause:** Unlike `Dive` (`S.bUnder = true`), `Swoop` descends with `S.bUnder = false`. As `S.Lift` drops below `760 cm` (~0.1 s before `Part = 1.0` / `D.Lands`), `BossMeetsCar` collides with the car and tosses it away (`850 cm/s` + `Z = 300`, making `IsDown(*Car)` false) right before the `Circle` danger detonates.
- **Measured proof (`./build/play bosses .. moves`):**
  - `KiteCaptain Swoop`: **`0 h 0%` on `Still`**, **`0 h 0%` on `Straight`**, **`0 h 0%` on `SignDodge`** (compare `SharkRider Dive`: `1 h 27%` on `Still`).

### Finding 5 (HIGH — Misleading Ground Sign): Damaging `Lane` moves (`Fins`, `Rows`, `Pincers`) stay painted solid red for `1.4 s` after detonating
- **Where:** `Game/Source/WipeoutBuggy/TripFoes.cpp:151` (`D.Ends = D.Lands + 1.4`), `Game/Source/WipeoutBuggy/TripFoes.cpp:270` (`if (D.bDone && D.Kind != FTripDanger::EKind::Lane) continue;`).
- **Root cause:** `Lane()` sets `D.Ends = D.Lands + 1.4` for non-damaging `Charge` preview lanes, and line 270 keeps painting every `Lane` even after `D.bDone = true`. For instant-detonating damaging lanes (`Fins` every `1.3 s`, `Rows` every `1.25 s`, `Pincers` every `1.15 s`), the already-detonated beat stays painted at full red (`Alpha 0.85`) **directly overlapping the next beat**, making `"Drive where the last rows were"` / `"Stay between the fins"` look solid red across the whole road.
- **Measured proof (`./build/play bosses .. moves`):**
  - `SharkRider Fins`, `BigBrenda Rows`, `LordThermidor Pincers`, `SurferKing Pincers`: all flagged **`LINGER_RED=1.4s`**.

### Finding 6 (HIGH — King Finale Bugs): `SurferKing` repeats `Arena` in Act 0, charges up to `34 m` outside his own ropes in 8/8 fights, and skips kneeling in 4/8 fights
- **Where:** `Game/Source/WipeoutBuggy/TripBosses.cpp:209, 315-339`, `Game/Source/WipeoutBuggy/TripPatterns.cpp:119, 147, 149, 188`.
- **Root cause:**
  1. `SurferKing`'s Act 0 list is `Arena|Bombs|Slam|Charge`. When Act 0 wraps back to index 0, `Arena` runs again (`B.Court > 0.f` skips setup, wastes `0.8 s` standing still, and re-announces `"The king wants an audience"`).
  2. `Charge` (`33 m/s × 1.2 s = 39.6 m` per charge, up to 3 charges in Act 2), `Donuts` orbit, and `Rammed` knockback never clamp `S.Pos` inside `B.Court` (`46 m`). While the player is bounced back inside the ropes (`"Nobody leaves the king's court"`), the King charges outside his own arena and opens/kneels outside where the car cannot ram him.
  3. Kneeling only triggers in `Fight()` at `S.Health < S.MaxHealth * .05f`, whereas an open-window ram (`6%` boosted) landing while HP is between `5%` and `6%` hits `S.Health - Piece <= 1.f` and kills him immediately without ever kneeling.
- **Measured proof across all 4 levels (`player 2` × 4 levels = 8 King fights):**
  - `Arena 2` occurred in **8 of 8** King fights.
  - King escaped his own court in **8 of 8** fights: `court+26m`, `court+10m` (Easy); `court+29m`, `court+9m` (Medium); `court+4m`, `court+34m` (Hard); `court+30m`, `court+22m` (Wipeout). On Hard seed 2 he knelt outside the ropes for **`16.3 s`** (`open 8 s` out of view).
  - Isolated `play bosses .. moves`: `SurferKing Charge` (Phase 2) ran **`kingOut=25m`–`26m`** (`71–72 m` from arena center vs `46 m` ropes).
  - `NO-KNEEL` occurred in **4 of 8** fights (Medium seed 1, Hard seed 1, Wipeout seeds 1 & 2).

### Finding 7 (MEDIUM — Move Skipped at Normal Distance): `StartMove("Slam")` rejects at `Far > 27 m` while `Escort()` parks bosses at `28.3 m`
- **Where:** `Game/Source/WipeoutBuggy/TripBosses.cpp:69` (`if (Far > 27.f) return false;`), `TripBosses.cpp:149` (`BossAhead * 100 = 2700 cm`, `Side = 850 cm` -> $\sqrt{27^2 + 8.5^2} = 28.3\text{ m}$), `TripBosses.cpp:178` (`if (Far < 40.f) ++B.Next;`).
- **Measured proof (`./build/play bosses .. moves`):**
  - All 5 bosses with `Slam` (`BoardGiant`, `LordThermidor`, `CuckooKlaus`, `PlanetGouda`, `SurferKing`) returned **`REJECT@28.3m`**. Combined with `++B.Next` on line 178, `Slam` is skipped whenever the boss is sitting at its normal escort spot.

### Finding 8 (MEDIUM — Pattern Quirks & Premature Aborts):
- **`bAlone` (`TripBosses.cpp:201`) aborts standing moves (`Swing`, `Ripples`, `Carousel`, `Clock`) after `1 s` past `18 m` and grants a free `OpenUp()`:** Driving past `BoardGiant` (`"Get behind his board"`) or `PlanetGouda` (`Ripples`) triggers `ABORTED_PAST` and cuts the move short while opening the boss immediately.
- **`Ripples` (`TripPatterns.cpp:100`) duplicates Ring 3 (`0, 1, 2, 3, 3, 2` in Act 1; `0, 1, 2, 3, 3, 2, 1, 0` in Act 2)** instead of cleanly reversing `0, 1, 2, 3, 2, 1, 0`.
- **`Donuts` (`TripPatterns.cpp:40`) keeps stale `B.Aim` on Beat 2 (`Phase >= 1`)** instead of re-aiming on each `i % 2 == 0` pair, leaving Act 1's 3rd beat stranded behind a moving car with no follow-up center circle.
- **`SurfVan` `Drop` never fired (`0` times in 5 fights) and `PlanetGouda` `Rain` never fired (`0` times in 5 fights):** Because they sit at the end of 3–4 move act lists (`Charge|Donuts|Charge|Drop`, `Ripples|Slam|Dive / Ripples|Dive|Rain`) and phase transitions reset `B.Next = 0` before reaching the last slot.

---

## 2. Baseline Measurements Across All 10 Bosses & All 4 Levels (`b337c44d`)

### 2.1 Four-Level Sweep (`TRIP_LEVEL=<L> ./build/play bosses .. player 2`, mean of 2 seeds each)
| Boss | Easy (`s / cost% / rams`) | Medium (`s / cost% / rams`) | Hard (`s / cost% / rams`) | Wipeout (`s / cost% / rams`) |
|---|---:|---:|---:|---:|
| `SurfVan` | 58s / 51% (r=5.0) | 68s / 142% (r=3.5) | 72s / 198% (r=3.0) | 71s / 199% (r=3.0) |
| `SharkRider` | 52s / 42% (r=4.5) | 74s / 126% (r=3.5) | 74s / 166% (r=3.0) | 60s / 176% (r=4.0) |
| `BoardGiant` | 67s / 63% (r=3.5) | 80s / 159% (r=3.0) | 80s / 224% (r=3.0) | 76s / 318% (r=2.5) |
| `KiteCaptain` | 66s / 49% (r=4.5) | 77s / 148% (r=2.5) | 78s / 213% (r=3.5) | 74s / 213% (r=5.5) |
| `LordThermidor` | 57s / 58% (r=5.0) | 68s / 170% (r=4.0) | 57s / 171% (r=4.0) | 70s / 364% (r=2.5) |
| `BigBrenda` | 59s / 46% (r=4.0) | 68s / 138% (r=5.0) | 80s / 244% (r=3.5) | 76s / 281% (r=4.5) |
| `ExcessBaggage` | 58s / 42% (r=4.0) | 64s / 97% (r=3.0) | 72s / 156% (r=2.5) | 79s / 300% (r=1.0) |
| `CuckooKlaus` | 72s / **101%** (r=2.5) | 86s / **342%** (r=0.5) | 81s / **306%** (r=2.5) | 84s / **718%** (r=1.5) |
| `PlanetGouda` | 50s / 48% (r=3.5) | 76s / 198% (r=3.5) | 71s / 178% (r=3.0) | 81s / 388% (r=3.0) |
| `SurferKing` | 104s / 114% (r=8.0) | 105s / 220% (r=8.5) | 118s / 261% (r=9.5) | 116s / 287% (r=8.0) |

- **Fight duration across levels:** Nearly flat (`50–72 s` Easy -> `60–84 s` Wipeout; `SurferKing` `104–118 s` across all 4 levels) because `Fight()` (`TripPatterns.cpp:181-185`) compresses `B.Born` via `Pow(..., 0.3)` and clamps `Long` to `[0.65, 1.15]` (`[0.90, 1.15]` for the King). Difficulty scales primarily via incoming damage (`Level.Hits`: `0.5 / 1.0 / 1.25 / 1.6`) and crowd pressure, which is fine except where `Wave` bypasses `Spare()` (`CuckooKlaus` `718%` on Wipeout!).
- **Does `SurferKing` feel like the end?** Length (`104–118 s`, ~1.6× regular bosses), 3-act move pool (borrows moves from 8 bosses), arena ropes, and 8–9.5 ram cycles give him genuine finale pacing — **once** Findings 2 (`Wave` spike), 6 (`Arena` repeat, `court+34m` escape, `NO-KNEEL`), and 1/3 (`Charge` consistency) are fixed.

### 2.2 Medium Baseline Comparison (`player 3` vs `good 2` on `b337c44d`)
| Boss | `player` Time (3 seeds) | `player` Car Cost | `good` Time (2 seeds) | `good` Car Cost | Key Observation |
|---|---:|---:|---:|---:|---|
| `SurfVan` | 53–68 s (avg 63 s) | 107–152% | 53–59 s | 93–94% | `Drop` fired 0/5; Charge 26–46% |
| `SharkRider` | 64–77 s (avg 71 s) | 114–151% | 50–78 s | 68–137% | `Wave` fired 2/5; `Dive` out of view 6–10 s |
| `BoardGiant` | 53–86 s (avg 71 s) | 87–170% | 58–82 s | 73–172% | Clean visibility (86–90%) |
| `KiteCaptain` | 55–84 s (avg 70 s) | 37–173% | 56–75 s | 75–79% | `Swoop` deals 0% on parked car |
| `LordThermidor` | 57–80 s (avg 69 s) | 139–186% | 52–75 s | 100–137% | `Charge` deals 0% Charge dmg; `Pincers` heavy (80–121%) |
| `BigBrenda` | 55–82 s (avg 71 s) | 123–185% | 59–73 s | 79–142% | `Charge` deals 0% Charge dmg; `Rows` lingering red |
| `ExcessBaggage` | 51–66 s (avg 60 s) | 93–125% | 56–58 s | 49–52% | `Charge` deals 0% Charge dmg; easiest boss for `good` |
| `CuckooKlaus` | 70–86 s (avg 80 s) | **166–427%** | 52–63 s | 87–138% | **Worst spike:** uncapped `Wave` alone hit 120–296% |
| `PlanetGouda` | 52–81 s (avg 68 s) | 80–206% | 54–67 s | 30–78% | `MeetsCar` hits underground (`rammed 16–51%`); `Rain` 0/5 |
| `SurferKing` | 86–124 s (avg 109 s) | **145–295%** | 91–97 s | 98–156% | `Arena 2` in 5/5; leaves court up to 34 m; uncapped `Wave` 55–167% |

---

## 3. Queued Next Steps (When Resumed)
1. Fix each confirmed bug in its own minimal commit with deterministic proof in `harness/FoeTests.cpp` / `harness/BossTests.cpp`, keeping bug fixes strictly separate from any balance/number changes and verifying zero change outside Road Trip (`play tripkeys ..`, `play foes ..`, `python3 names.py`, plus normal-round invariance check if any shared file is touched).
2. Add any new boss tuning knobs to `Game/Source/WipeoutBuggy/TripFoesPage.cpp` (Rule 5).
3. Verify Road Trip balance targets with `python3 trip_count.py` after all fixes.
