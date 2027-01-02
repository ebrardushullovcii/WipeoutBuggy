# One player from the first minute to the last unlock

**Findings and suggestions by an agent, 2 January 2027 (WIP — live 50-save count in progress).** Not decided by the owner; no game code (`Game/Source`) or balance numbers (`data/`) were changed.

This study plays empty saves from zero through the full `harness/journey.py` route across three skill levels (**20 beginner**, **20 average**, and **10 good** saves; **50 disjoint seeds**) on the current `next` branch (`66e7260bd`) with all 8 defense maps and all 7 shipped longer race tracks.

---

## 1. Setup and how to repeat

| Item | Value |
|---|---|
| **Base commit** | `66e7260bd` (`origin/next`, branch `vm/journey`) |
| **Game rules** | `data/rules.csv` untouched (`FirstHour = 1`, `FirstHourMostPerRound = 2`, `FirstHourGiftRounds = 2`, `FirstHourPoints = 200`, `StarsForRace = 1`, `TowerKinds = 8`) |
| **Maps** | All 8 defense maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`) + all 7 shipped **longer** race tracks (`SaltRush` 4,140 m, `PipeDream` 4,199 m, `DownTheDrain` 4,300 m, `AbandonShip` 4,200 m, `ShortCut` 4,169 m, `FinalBoardingCall` 4,350 m, `BlackRun` 4,199 m; `'longer'` route flag active, matching `FRaceFeel::bFast = true` and [`docs/progression.md`](../progression.md)) |
| **Frame rates** | Defense rounds: **30 FPS** (`"fast": True` → `Steps = 4`, `BaseDt = 4 × 0.008333 s`, [`harness/Rounds.cpp:913-916`](../../harness/Rounds.cpp#L913-L916)). Races: **60 FPS** (`BaseDt = 2 × 0.008333 s`, [`harness/Main.cpp:94`](../../harness/Main.cpp#L94)). |
| **Route per save** | Empty save → 5-wave Tutorial (`Coast` Easy) → all 8 maps on Easy interleaved with the 7 unlocking races (with a mid-round save-and-continue at wave 4 on `Redwater`) → 5 Endless waves on `Coast` Easy (waves 31–35) → all 8 maps on Medium (`--medium 1`, 1 attempt each). Shop strategy: `--shop upgrades` (buys cheapest `Buggy` garage upgrades before each round). Retry limits: `--tries 6` per Easy map (5 full attempts on `Coast` after the tutorial), `--race-tries 12` per race. |
| **Seeds** | Disjoint 1,000-spaced starting seeds (since `journey.py` increments seed by 1 per step): Beginner `1000..20000` (20 saves), Average `21000..40000` (20 saves), Good `41000..50000` (10 saves). |
| **Robots** | **Beginner:** `scenario.py:121` `"beginner"` in rounds (`skill=0.15, careless=0.5, chests=0.4, towers=18, per_wave=1.2, weapons=0`) + `RaceTest.cpp:94` `"careful"` in races (`Fight=0.1, Brave=0.1, Slips=2.4, Tricks=0.1, ItemWait=3.0, Human=1.5`), keeping its true race skill (`keep_skill=True`, no silent promotion to `good`).<br>**Average:** `scenario.py:126` `"average"` in rounds (`skill=0.6, chests=0.65, fight=0.7`) + `RaceTest.cpp:93` `"average"` in races (`Fight=0.35, Brave=0.45, Slips=1.4, Tricks=0.45, ItemWait=1.6, Human=1.0`), `keep_skill=True`.<br>**Good:** `scenario.py:127` `"planner"` + `mixes.mix("good")` 4-tower selection in rounds + `RaceTest.cpp:95` `"good"` in races (`Fight=0.55, Brave=0.95, Slips=0.4, Tricks=0.95, ItemWait=0.7, Human=0.5`). |

### One command to repeat the whole count

```bash
# Run in 7-minute checkpointed waves (or --max-wall 0 for a single uninterrupted run):
HARNESS_MAPS=/path/to/maps-with-long-races \
  python3 harness/journey_study.py run --all --tries 6 --race-tries 12 --medium 1 --shop upgrades --max-wall 420 --workers 4

# Print all summary tables from harness/counts/journey/*.json:
python3 harness/journey_study.py report
```

Raw per-seed results are stored in `harness/counts/journey/<player>_<seed>.json`.

---

## 2. Headline findings (to be populated from 50-save count)

*Pending completion of all 50 saves (`20 beginner`, `20 average`, `10 good`).*

---

## 3. Complete unlock inventory on `66e7260bd` (code and table audit)

Before looking at the 50 simulated timelines, the live tables and C++ unlock logic define the exact universe of unlocks:

- **Maps (8):** `Coast` (starter) + 7 maps gated solely by winning the preceding race (`SaltRush → Redwater`, `PipeDream → Dam`, `DownTheDrain → Ship`, `AbandonShip → Corn`, `ShortCut → Airport`, `FinalBoardingCall → Ski`, `BlackRun → Moon`). Each race opens on the first win of its map (`StarsForRace = 1` in `data/rules.csv:93`, `Profile.cpp:548-550`). **There is no rival slowdown after lost races** (`docs/progression.md` Idea 3 is not built in `Profile.cpp` or `RaceDirector.cpp`).
- **Towers (15 regular + 1 secret `Gnorman`) and Tower Spots (4 starter + 4 unlockable):**
  - Starters: `WaterCannon`, `Freezer`, `GiantFan`, `LightningTower` (all 15 regular towers have `Ready = True` in `data/towers.csv`).
  - Star unlocks (`data/unlocks.csv:9-13, 23-32`): 11 towers at `1★..9★` (`Decoy` 1★, `RampTower` & `HermitCrab` 2★, `UrchinNursery` 3★, `Whirlpool` & `MaxVolume` 4★, `ShirtCannon` 5★, `LifeguardPost` 6★, `Signpost` 7★, `Lighthouse` 8★, `Bank` 9★) and 4 extra tower spots (`TowerSpot 5` at 3★, `6` at 6★, `7` at 10★, `8` at 14★).
  - With `FirstHour = 1` (`Profile.cpp:658-785`), the tutorial gifts `200 pts` + `Decoy` (`0★`), the first full round gifts `RampTower` early (`FirstHourGiftRounds = 2`), and at most `2` towers/spots arrive per round (`FirstHourMostPerRound = 2`; races never wait).
  - **Dead star range:** Maximum stars = `8 maps × 4 = 32★` (`Profile.cpp:522-530`). Every tower is unlocked by `9★`, and the final star reward (`TowerSpot 8`) is at `14★`. **Stars `15★–32★` (18 of 32 = 56%) unlock nothing.**
- **Cars (15 regular + 1 secret `ShoppingCart`):**
  - All 15 regular cars now have `Ready = True` (`data/car_extras.csv:2-16`). `Buggy` is free; the 14 paid cars range from `1,200 pts` (`Motorcycle`) to `4,000 pts` (`StretchLimo`), totaling **`36,600 pts`** (`data/cars.csv:2-16`).
  - Every car has 40 garage upgrade levels costing **`10,440 pts`** (`2,190 pts` for 50% / 20 levels; `3,800 pts` for 65% / 26 levels). All 16 cars bought + maxed = **`203,640 pts`**.
  - **`UProfile::BuyCar()` (`Profile.cpp:454-462`) grants `0/40` garage levels** (`docs/progression.md` Idea 2 "new cars arrive half upgraded" is not built).
- **Weapons (30 base + 16 super weapons):** All 30 base weapons are immediately in the chest pool from Round 1, Wave 3 (`docs/progression.md` Idea 5 "weapons in 3 groups" is not built). First super weapon or tower merge earns a sticker + `100 pts` (`Profile.cpp:821-829`).
- **Drivers (15):** `NanaNitro` (starter) + 14 challenge-unlocked drivers (`data/unlocks.csv:14-22, 33-37`, `Challenges.cpp:77-214`). Every driver challenge is gated by `FChallenges::IsKnown` (`Challenges.cpp:45, 79`: progress is ignored until the player owns the driver's `OpensWith` map). **Zero driver challenges check `bAutoDrive`**, so all 14 are active during `journey.py`. However, four require deliberate non-combat stunts that a driving robot will not intentionally perform (`ProfessorPuddle`: 10 deep-water dips with 1.5 s dry land between; `Kevin`: idle an entire wave 6+; `DJCoconut`: 6 jumps >= 0.45 s air with < 4 s ground time between; `BigTuna`: land on a boss after > 0.4 s air).
- **Tank Hats (24, all `Ready = True` in `data/tank_hats.csv`):**
  - **14 hats** are live during `journey.py` (`Coast` 3, `Redwater` 3, `Dam` 3, `Corn` 3, `Airport` 2: `CaptainCap` and `Windsock`).
  - **10 hats are explicitly blocked when `Buggy()->bAutoDrive` is true** (unless `FTankHats::bAlways` is set), so they read `0/50` in `journey.py` due to the test harness rather than broken game code:
    - `Ship` (3): `CocktailGlass`, `Cloche`, `SleepyPenguin` — `ShipAnimals.h:33, 37, 110`, `ShipTrick.cpp:519`
    - `Airport` (1): `ControlTower` (`SentBack`) — `AirportTrick.cpp:213`
    - `Ski` (3): `FonduePot`, `SnowmanHead`, `SnowyPeak` — `SkiTrick.cpp:220, 483, 518, 958`
    - `Moon` (3): `MoonBoot`, `TinfoilHat`, `FishBowl` — `MoonTrick.cpp:284, 295, 303-305` (with `Surprises.cpp:88` explicitly skipping `FishBowl` so it goes through `MoonTrick.cpp:304`)
- **Secret Unlocks (`Gnorman` and `ShoppingCart`):**
  - `Gnorman` (`data/secret_towers.csv`, `Finds.cpp:968-979`): spawns at 1 of 3 garden spots per map (`data/find_spots.csv`), saves to `Profile.json` whenever `Round->HasSetup()` is true (so live in `journey.py`, though robots do not search off-road gardens).
  - `ShoppingCart` (`data/secret_cars.csv`, `Ready = True`): requires 4 wheels (`Coast_Cart` #1, `Redwater_Cart` #2, `Dam` level marker `CartWheel_03` #3 via `Finds.cpp:149`, and `SaltRush_Cart` #4 via `RaceCartWheel.cpp:40`). **Harness caveat:** `ARaceCartWheel::PickUp()` (`RaceCartWheel.cpp:91`) passes `bKeep = !Race->IsTest()`. Because `journey.py` runs races with `-RaceTest=1 -RacePays`, `CartWheel_04` is never written to `Profile.json` in `journey.py`, making `ShoppingCart` structurally unreachable in `journey.py` even if a robot drove through Flume Nine. (In normal human play where `IsTest()` is false, it saves normally.)

---

## 4. Timelines per player type (minutes to each unlock)

*Pending 50-save completion.*

---

## 5. Three longest dry stretches

*Pending 50-save completion.*

---

## 6. Where beginners get stuck and how often they repeat

*Pending 50-save completion.*

---

## 7. Unlocks hardly anybody reaches

*Pending 50-save completion.*

---

## 8. Duplicate unlocks and never-unlocking items

### Empirical check (50 saves)
*Pending 50-save completion.*

### Static code audit
1. **Steady `FirstHour = 1` (shipped default):** `UProfile::HandOut()` (`Profile.cpp:769-785`) checks `!Has(*R)` for every tower/spot and `(int32)FMath::CountBits(Pay.StarsBefore) < StarsForRace() && !Owns(KMap, ...)` for races; `UProfile::GiveSticker()` (`Profile.cpp:823`) checks `Album.Contains(What)`; `UProfile::WelcomeDriver()` (`Profile.cpp:502`) checks `Owns(KDriver, Driver)`; `FTankHats::Advance()` (`TankHats.cpp:165`) checks `!Owns(H.Name)`. No item unlocks twice under steady settings.
2. **Minor edge case if `FirstHour` is toggled OFF mid-save (`Profile.cpp:579`):** `UProfile::Compare()` checks `R.Int("Amount") > Before && R.Int("Amount") <= Now` **without** checking `!Owns(...)` / `!Has(*R)`. If a new save receives `Decoy` (`1★`) and `RampTower` (`2★`) early via `FirstHourGiftRounds = 2` and the player then turns `FirstHour` off in F1 before earning 2 stars, crossing `1★` or `2★` adds `Tower_Decoy` / `Tower_RampTower` into `Pay.Opened` a second time (benign in `Profile.json`, since `Owns` is a set, but reported again on the results screen).

---

## 9. Suggestions (no code or table changes made)

*To be finalized and prioritized once all 50 saves are measured.*
