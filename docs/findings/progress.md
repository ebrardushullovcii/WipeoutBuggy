# Progression audit: first hour, weak vs. good players, grinds and bursts

**Findings by an agent, 25 December 2026.** Not decided by the owner; no code or `data/` balance numbers were changed. Built from the live progression code (`Profile.cpp`, `Challenges.cpp`, `Loadout.cpp`, `RaceDirector.cpp`, `Finds.cpp`), every progression table in `data/`, **40 full 30-wave rounds** played in the headless C++ harness ([`harness/scenarios/progress.txt`](../../harness/scenarios/progress.txt)) on `next` (`b0ebfdd3`), and the existing 769-race audit ([`races.md`](races.md)) + race target measurements ([`../balance.md`](../balance.md)).

---

## 1. The first hour of a new player (empty save, starting Buggy, average player)

An empty save (`Game/Source/WipeoutBuggy/Profile.cpp:118-129, 259`) starts with:
- **Map:** `Coast` (30 waves — the 5-wave short first round in [`../first-round.md`](../first-round.md) is **not built** in C++).
- **Default difficulty:** **`Medium`** (`Profile.cpp:121`: `Choice.Difficulty = "Medium"`). *Correction, 25 December: that line is only the fallback for a file with an unknown difficulty. An empty save has `Easy` picked since 24 December (`FMenuPick` in `Profile.h`), so the timelines on `Medium` below are for somebody who switches to it. See [first-hour.md](../first-hour.md).*
- **Car & Driver:** Stock `Buggy` (`0/40` garage upgrades) and `NanaNitro`.
- **Towers:** 4 starting spots (`WaterCannon`, `Freezer`, `GiantFan`, `LightningTower`).
- **Weapons:** **All 30 base weapons** (`data/weapons.csv`) are immediately in the chest pool from Round 1, Wave 3 (`Loadout.cpp:217-223`; the 3-group rollout in [`../progression.md`](../progression.md) is not built).

### One-minute summary (default `Medium`)

| Question | Answer (empty save, `average` player on default `Medium`) |
|---|---|
| **Points per round** | **`~288–336 pts`** on a typical loss (Waves 19–23, ~18 min); **`915 pts`** on first Medium win (`+100` for first super-weapon sticker = `1,015 pts`, ~31–43 min); **`690 pts`** on repeat Medium wins; **`~360 pts`** across a first race win (`2` losses + `1` win, ~9 min). |
| **First new tower** | **Round 3 (`~1h15m`)** — `average` wins only **1/4 (`25%`)** on Coast Medium in a stock Buggy. Rounds 1–2 end in losses with `0` stars; the Round 3 win grants **2 stars at once** (Easy + Medium) and dumps **4 unlocks at once** (`SaltRush` race, `Decoy`, `RampTower`, `HermitCrab`). *(If the player drops to `Easy` on Round 1: **Round 1, 24 min**, `610 pts`, `1★` → `Decoy` + `SaltRush`.)* |
| **First new car** | **Round 6 (`~2h45m`)** if upgrading the Buggy to 50% (`20/40`, `2,190 pts`) first, or **Round 8 (`~3h45m`)** if upgrading to 65% (`26/40`, `3,800 pts`) first. Cheapest buyable car is **`MonsterTruck` (`1,800 pts`)** because the two cheaper cars in `data/cars.csv` (`Motorcycle` `1,200`, `Lawnmower` `1,500`) have `Ready = False` in `data/car_extras.csv:3,7` and are blocked by `Profile.cpp:233`. Even hoarding every point in a `0/40` Buggy takes **3 rounds + `SaltRush` (`~1h24m`)**. |
| **First new driver** | **Round 5 (`~2h15m`)** organically (`Pinchy` at `600 s` total drift, or `LuckyLou` once `Redwater` opens). All three `Coast` drivers require either deliberate stunts (`ProfessorPuddle` 10 sea dives, `Kevin` hands-off for a full wave 6+) or 10 full minutes of drifting (`Pinchy`; a stock Buggy drifts `~72–173 s`/round in the harness). |
| **Where nothing new happens** | **1. The entire first hour (Rounds 1–2 on default Medium):** two ~18 min losses bring `0` towers, `0` maps, `0` cars, `0` drivers — only cheap Buggy levels.<br>**2. After Map 5 (`Corn`, Round 11, 10★–14★):** all 15 towers are done by **9★** and all 8 tower spots by **14★**. **Stars 15–32 (`56%` of all stars) unlock nothing.**<br>**3. Car & garage endgame:** each new car costs `1,800–4,000 pts` (`4–8` rounds), arrives at **`0/40` upgrades**, and needs `3,800 pts` (`~7` rounds) to feel good (`65%`) or `10,440 pts` (`~20` rounds) to max. |

### Round-by-round timeline: average player (empty save, default `Medium`, upgrading Buggy to 50% first)

*Grounded in measured harness runs (`Coast Medium new` 1/4 win, `18.4 min` loss / `43.0 min` win; `Coast/Redwater/Dam Medium upgraded` 2/4 win each, `16.6–20.4 min` loss / `31.3–34.6 min` win; `SaltRush` / races ~2 losses + 1 win = ~9 min, `+360 pts` at 5 style hits).*

| Round | Cum. time | What happens | Pts (+stickers) | Bank (Buggy lv) | Stars | Unlocked this round |
|---|---:|---|---:|---|---:|---|
| **R1** | `0:18` | Coast Med — loss W23 (stock) | `+336` | `11` (`7/40`) | `0★` | *Nothing* (7 cheap Buggy levels only) |
| **R2** | `0:37` | Coast Med — loss W23 | `+336` | `92` (`10/40`) | `0★` | *Nothing* (3 Buggy levels; **first hour ends here if R3 is in progress**) |
| **R3** | `1:15` | Coast Med — **1st WIN** | `+915 (+100)` | `112` (`17/40`) | `2★` | **BURST (4):** `SaltRush` race, `Decoy`, `RampTower`, `HermitCrab` + 1st super sticker |
| *Race 1* | `1:24` | `SaltRush` (2L + 1st W) | `+360` | `77` (`19/40`) | `2★` | **Map: `Redwater`** |
| **R4** | `1:43` | Redwater Med — loss W22 | `+324` | `181` (`20/40`) | `2★` | *Nothing* (Buggy hits 50% / 20 lv; now saving for first car) |
| **R5** | `2:16` | Redwater Med — **1st WIN** | `+915 (+100)` | `1,196` (`20/40`) | `4★` | **BURST (7):** `PipeDream` race, `UrchinNursery`, `TowerSpot 5`, `Whirlpool`, `MaxVolume`; **Drivers:** `Pinchy` (`600 s` drift) & `LuckyLou` (8 loot spots) |
| *Race 2* | `2:25` | `PipeDream` (2L + 1st W) | `+360` | `1,556` (`20/40`) | `4★` | **Map: `Dam`** |
| **R6** | `2:44` | Dam Med — loss W22 | `+324` | `80` (`20/40`) | `4★` | **1st new car: `MonsterTruck` (`1,800 pts`)** — arrives at **`0/40` upgrades** |
| **R7** | `3:17` | Dam Med — **1st WIN** | `+915 (+100)` | `1,095` (`20/40`) | `6★` | **BURST (6):** `DownTheDrain` race, `ShirtCannon`, `LifeguardPost`, `TowerSpot 6`; **Drivers:** `CaptainCrumbs` (500 drops) & `TinaTorque` (<=1 repair) |
| *Race 3* | `3:26` | `DownTheDrain` (2L + 1st W) | `+360` | `1,455` (`20/40`) | `6★` | **Map: `Ship`** |
| **R8** | `3:45` | Ship Med — loss W22 | `+324` | `1,779` (`20/40`) | `6★` | **Driver:** `BellaForte` (`120 s` drift on Ship) |
| **R9** | `4:18` | Ship Med — **1st WIN** | `+915 (+100)` | `594` (`20/40`) | `8★` | `AbandonShip` race, `Signpost`, `Lighthouse`; **2nd car: `SnowCat` (`2,200`)** |
| *Race 4* | `4:27` | `AbandonShip` (2L + 1st W) | `+360` | `954` (`20/40`) | `8★` | **Map: `Corn`** |
| **R10** | `4:46` | Corn Med — loss W22 | `+324` | `1,278` (`20/40`) | `8★` | *Nothing* |
| **R11** | `5:19` | Corn Med — **1st WIN** | `+915 (+100)` | `2,293` (`20/40`) | `10★` | `ShortCut` race, **`Bank` (LAST tower!)**, `TowerSpot 7` |

> **If the new player drops to `Easy` on Round 1:** `Coast Easy` wins **4/4 (`100%`)** in `23.8 min`, paying `610 pts` (`+100` super sticker = `710 pts`, `11/40` Buggy levels) and `1★` → unlocks `Decoy` + `SaltRush` at `0:24`, then `Redwater` at `~0:33` — a much healthier first hour, at the cost of earning 33% fewer points/round and hitting the Easy star cap later.

---

## 2. Measured harness rounds (`harness/scenarios/progress.txt`)

All 40 rounds ran on `next` (`b0ebfdd3`), 30 waves (`waves: all`, except `endless 20` = 30 + 5 endless waves), `Buggy`, `NanaNitro`, 4 starting towers, seeds `1–4`:

| Variant (`harness/scenarios/progress.txt`) | Base wins | Mean wave cleared | Mean time (win / loss) | Mean pts (1st win / repeat) | Super weapons / round | Mean drift / round |
|---|---:|---:|---:|---:|---:|---:|
| `Coast Easy, average, new buggy` (`garage: 0`) | **4/4** (`100%`) | `30.0` | `23.8 m` (`23.8` / —) | `610` / `460` | `1.25` | `119 s` |
| `Coast Easy, beginner, new buggy` (`garage: 0`) | **4/4** (`100%`) | `30.0` | `25.0 m` (`25.0` / —) | `610` / `460` | `0.25` | `147 s` |
| `Coast Medium, average, new buggy` (`garage: 0`) | **1/4** (`25%`) | `23.8` | `24.5 m` (`43.0` / `18.4`) | `469` / `412` | `0.25` | `98 s` |
| `Coast Medium, average, upgraded buggy` (`garage: 1`) | **2/4** (`50%`) | `25.2` | `25.6 m` (`34.5` / `16.6`) | `610` / `498` | `0.75` | `216 s` |
| `Coast Medium, beginner, new buggy` (`garage: 0`) | **1/4** (`25%`) | `20.5` | `24.9 m` (`53.7` / `15.3`) | `415` / `358` | `0.00` | `95 s` |
| `Coast Medium, beginner, upgraded buggy` (`garage: 1`) | **1/4** (`25%`) | `25.0` | `25.3 m` (`32.9` / `22.7`) | `484` / `428` | `0.25` | `253 s` |
| `Coast Hard, expert, new buggy` (`garage: 0`) | **0/4** (`0%`) | `20.8` | `22.0 m` (— / `22.0`) | `441` / `441` | `0.75` | `102 s` |
| `Coast Hard+Endless5, expert, upgraded buggy` (`garage: 1`) | **2/4** (`50%`) | `28.5` (+`5` on wins) | `40.5 m` (`53.1` / `28.0`) | `1,154` / `986` | `1.75` | `301 s` |
| `Redwater Medium, average, upgraded buggy` (`garage: 1`) | **2/4** (`50%`) | `26.5` | `25.8 m` (`31.3` / `20.4`) | `626` / `513` | `1.25` | `224 s` |
| `Dam Medium, average, upgraded buggy` (`garage: 1`) | **2/4** (`50%`) | `25.0` | `26.3 m` (`34.6` / `18.1`) | `608` / `495` | `0.50` | `329 s` |

Exact per-round payouts from `Profile.cpp:362-423` + `data/garage_points.csv` + `data/difficulties.csv` (30 waves, `MidBoss` at Wave 16, `EndBoss` at Wave 30):

| Outcome (30-wave map) | Easy (`×1.0`) | Medium (`×1.5`) | Hard (`×2.25`) |
|---|---:|---:|---:|
| Loss Wave 15 (before MidBoss) | `120` | `180` | `270` |
| Loss Wave 23 (typical average loss, past MidBoss) | `224` | `336` | `504` |
| Loss Wave 29 (final boss failure) | `272` | `408` | `612` |
| Repeat win (all 30 waves) | `460` | `690` | `1,035` |
| First win on `(Map, Difficulty)` | `610` | `915` | `1,372` |
| First win + 5 Endless waves (`+160 × mult`) | `770` | `1,155` | `1,732` |
| Repeat win + 5 Endless waves | `620` | `930` | `1,395` |
| Race loss / repeat win / 1st win (`5` style hits avg) | `30` / `50` / `300` | `30` / `50` / `300` | `30` / `50` / `300` |

*Note: `FirstWinOnMap` (`+150 × mult`) is stored per `(Map, Difficulty)` in `Records[Map][Difficulty].bWon` (`Profile.cpp:378-380`), NOT once per map. Winning Coast Easy, Medium, and Hard separately pays the first-win bonus all three times (`+150`, `+225`, `+338`). Missing the plane in `FinalBoardingCall` pays `0` (`RaceDirector.cpp:615`).*

---

## 3. Weak player vs. Good player timelines

### Weak player (`beginner`)

Two very different experiences depending on difficulty choice:
1. **Easy-only path (most realistic after losing on default Medium):**
   - Wins **100%** of rounds (`4/4` on Coast Easy in `25.0 min`, `610 pts` first win / `460 pts` repeat), so they reach **all 8 maps in 8 rounds** — **except every map is gated by a race!**
   - Race win rate for a careful/weak driver in a stock Buggy is ~`7.5%–20%` (`docs/balance.md:115, 146`: target 1-in-5, measured `3/40` on `BlackRun`), with **zero rival slowdown after losses** (`docs/progression.md` Idea 3 is unbuilt). At 20% win rate, each of the 7 races takes **~5 tries (~15 min)**, and `21%` of weak players lose **7+ times in a row** on a single race (`0.8^7 = 21%`).
   - **Hard star ceiling on Easy without Endless:** Easy wins give only **1 star per map** = **`8★` maximum** across all 8 maps. Without playing Endless 5 waves (which adds `+1★`/map, up to `16★`), an Easy-only player **NEVER unlocks `Bank` (`9★`), `TowerSpot 7` (`10★`), or `TowerSpot 8` (`14★`)**.
   - **Car pace (50% Buggy first):** `MonsterTruck` (`1,800`) arrives at **Round 4 + 4 races (`~2h40m`)**, all 6 paid `Ready` cars at **Round 30 (`14.2 h`)**, all 14 paid table cars at **Round 74 (`32.6 h`)**.
2. **Staying on default Medium (`beginner`):**
   - Wins only **1/4 (`25%`)** even after upgrading the Buggy to `garage: 1` (seed 3 stock win took **`53.7 min`**!). Reaching all 8 maps takes **~32 rounds (`~13.5 h`)** plus ~35 race attempts (`~1.8 h`).

### Good player (`expert`)

- **Cannot skip straight to Hard on Round 1 in a stock Buggy:** `expert` went **0/4 (`0%`)** on `Coast Hard` at `garage: 0` (reached Waves 16–30, earning `441 pts`/loss).
- **Fastest realistic path:** Wins `Coast Medium` (`R1`, `~32 min`, `1,015 pts`, `2★`) → `SaltRush` → `Redwater Medium` (`R2`, `~31 min`, `1,015 pts`, `4★`) → `PipeDream` → Buggy is now `20/40` (`50%`). From `R3` onward, switches to **Hard + 5 Endless waves** (`50%` win rate in harness `expert`, up to `100%` for a strong human; `40–53 min` per win, **`1,732 pts`** first win + `100–200` sticker pts, **`4★` in ONE round!**).
- **Massive unlock avalanche, then empty skies:**
  - If starting directly on Hard+Endless5 once upgraded (`R3` `Dam` = `4★` → total `8★`), **6–8 unlocks fire on a single results screen**.
  - **All 15 towers** unlock by **Round 4 (`~2h30m`, 10★–12★)** — halfway through the 8 maps!
  - **All 8 tower spots** unlock by **Round 5 (`~3h30m`, 14★–16★)**. Maps 5–8 (`Corn`, `Airport`, `Ski`, `Moon`) unlock **zero towers and zero tower spots**.
  - **All 6 paid `Ready` cars** (`16,200 pts`) unlock by **Round 10 (`7.4 h`, optimal)** to **Round 14 (`9.2 h`, harness 50% Hard)**. All 14 paid table cars (`36,600 pts`) take **Round 24 (`17.9 h`)** to **Round 32 (`21.3 h`)**.

---

## 4. Master unlock tables (every map, tower, car, weapon, driver)

### A. Maps (all 8 — gated solely by winning the preceding race, `StarsForRace = 1`)

*Rule: `Profile.cpp:321-324, 420` + `data/rules.csv:55` + `data/unlocks.csv:2-8`. Race attempts use `docs/findings/races.md` (`Buggy:new` 41.2% / `Buggy:full` 62.5% for `good`, ~1.6–2.4 tries/race) and `docs/balance.md:115, 146` (~20% / ~5 tries for `careful`, ~33% / ~3 tries for `average`).*

| Map | Preceding race | Weak (Easy-only) | Weak (Medium) | Average (Medium) | Good (`expert` 50% Hard / 100% human) |
|---|---|---:|---:|---:|---:|
| `Coast` | — (starter) | R0 (`0h`) | R0 (`0h`) | R0 (`0h`) | R0 (`0h`) |
| `Redwater` | `SaltRush` | R1 + ~5 races (`0.7 h`) | R4 + ~5 races (`1.9 h`) | R3 + ~3 races (`1.4 h`) | R1 + 1–2 races (`0.6 h`) |
| `Dam` | `PipeDream` | R2 + ~10 races (`1.3 h`) | R8 + ~10 races (`3.9 h`) | R5 + ~6 races (`2.4 h`) | R2 + 2–4 races (`1.2 h`) |
| `Ship` | `DownTheDrain` | R3 + ~15 races (`2.0 h`) | R12 + ~15 races (`5.8 h`) | R7 + ~9 races (`3.4 h`) | R4 / R3 (`2.0–2.5 h`) |
| `Corn` | `AbandonShip` | R4 + ~20 races (`2.7 h`) | R16 + ~20 races (`7.7 h`) | R9 + ~12 races (`4.5 h`) | R6 / R4 (`2.8–3.8 h`) |
| `Airport` | `ShortCut` | R5 + ~25 races (`3.3 h`) | R20 + ~25 races (`9.7 h`) | R11 + ~15 races (`5.5 h`) | R8 / R5 (`3.6–5.1 h`) |
| `Ski` | `FinalBoardingCall` | R6 + ~30+ races (`4.2 h`)* | R24 + ~30+ races (`11.8 h`)* | R13 + ~18+ races (`6.6 h`)* | R10 / R6 (`4.4–6.5 h`)* |
| `Moon` | `BlackRun` | R7 + ~35+ races (`4.9 h`) | R28 + ~35+ races (`13.8 h`) | R15 + ~21+ races (`7.7 h`) | R12 / R7 (`5.2–7.9 h`) |

*\*`FinalBoardingCall` had a **44.4% DNF rate** on `:new` cars even for `good` (`docs/findings/races.md:248`), and missed planes pay `0` pts (`RaceDirector.cpp:615`).*

### B. Towers (all 15 + secret `Gnorman`) and Tower Spots (5–8)

*Rule: `Profile.cpp:261, 295-317` + `data/unlocks.csv:9-13, 23-32` + `data/towers.csv` (all 15 `Ready = True`). Max stars = `8 × 4 = 32★`.*

| Stars | Unlocked (`data/unlocks.csv`) | Weak (Easy, no Endless) | Weak (Easy + Endless 5) | Average (Medium, 2★/map) | Good (Med R1–2, then Hard+End5 4★/map) |
|---:|---|---:|---:|---:|---:|
| `0★` | `WaterCannon`, `Freezer`, `GiantFan`, `LightningTower`, Spots 1–4 | R0 | R0 | R0 | R0 |
| `1★` | `Decoy` | R1 (`0.4 h`) | R1 (`0.5 h`) | R3 (`1.3 h`) | R1 (`0.5 h`) |
| `2★` | `RampTower`, `HermitCrab` *(2 at once)* | R2 (`1.1 h`) | R1 (`0.5 h`) | R3 (`1.3 h`) | R1 (`0.5 h`) |
| `3★` | `UrchinNursery`, `TowerSpot 5` *(2 at once)* | R3 (`1.8 h`) | R2 (`1.2 h`) | R5 (`2.3 h`) | R2 (`1.1 h`) |
| `4★` | `Whirlpool`, `MaxVolume` *(2 at once)* | R4 (`2.4 h`) | R2 (`1.2 h`) | R5 (`2.3 h`) | R2 (`1.1 h`) |
| `5★` | `ShirtCannon` | R5 (`3.1 h`) | R3 (`1.9 h`) | R7 (`3.3 h`) | R3–4 (`1.9–2.5 h`) |
| `6★` | `LifeguardPost`, `TowerSpot 6` *(2 at once)* | R6 (`3.8 h`) | R3 (`1.9 h`) | R7 (`3.3 h`) | R3–4 (`1.9–2.5 h`) |
| `7★` | `Signpost` | R7 (`4.4 h`) | R4 (`2.6 h`) | R9 (`4.3 h`) | R3–4 (`1.9–2.5 h`) |
| `8★` | `Lighthouse` | R8 (`5.1 h`) | R4 (`2.6 h`) | R9 (`4.3 h`) | R3–4 (`1.9–2.5 h`) |
| `9★` | **`Bank` (last tower)** | **LOCKED forever** | R5 (`3.4 h`) | R11 (`5.3 h`) | R4–6 (`2.7–3.8 h`) |
| `10★` | `TowerSpot 7` | **LOCKED forever** | R5 (`3.4 h`) | R11 (`5.3 h`) | R4–6 (`2.7–3.8 h`) |
| `14★` | **`TowerSpot 8` (last star unlock)** | **LOCKED forever** | R7 (`4.9 h`) | R15 (`7.4 h`) | R5–8 (`3.5–5.1 h`) |
| `15★–32★` | **NOTHING (`18` stars = `56%` of all stars)** | — | Dead zone | Dead zone | Dead zone (Maps 5–8) |
| Secret | `Gnorman` (`data/secret_towers.csv`) | Any round (1 of 3 garden spots/map, `Finds.cpp:885-895`) | Same | Same | Same |

### C. Cars (7 `Ready = True`, 8 `Ready = False`, + secret `ShoppingCart`) and Garage Upgrades

*Rule: `Profile.cpp:218-238, 245` + `data/cars.csv` + `data/car_extras.csv` + `data/garage_upgrades.csv`. Every car costs **`10,440 pts`** for all 40 garage levels (`2,190` for 50% / 20 lv, `3,800` for 65% / 26 lv). Table shows cumulative rounds & hours **after upgrading the starting Buggy to 50% (`20/40`, `2,190 pts`)**, buying cars cheapest-first.*

#### Ready cars only (`Ready = True` in `data/car_extras.csv` — 7 cars, `16,200 pts` total to buy)

| Car | Cost | Weak (Easy-only) | Average (Medium) | Good (`expert` 50% / 100% Hard+End5) |
|---|---:|---:|---:|---:|
| `Buggy` | `0` | R0 (`0 h`) | R0 (`0 h`) | R0 (`0 h`) |
| `MonsterTruck` | `1,800` | R4 (`2.7 h`) *(R2 / `1.3 h` hoarding)* | R6 (`2.7 h`) *(R3+rc / `1.4 h` hoarding)* | R4 / R3 (`2.5 h` / `1.9 h`) |
| `SnowCat` | `2,200` | R6 (`4.0 h`) | R9 (`4.3 h`) | R6 / R4 (`3.8 h` / `2.7 h`) |
| `PopcornHarvester` | `2,600` | R10 (`5.9 h`) | R11+rc (`5.5 h`) | R8 / R5 (`5.1 h` / `3.5 h`) |
| `LostLuggage` | `2,800` | R16 (`8.4 h`) | R15 (`7.4 h`) | R10 / R6+rc (`6.4 h` / `4.4 h`) |
| `RunawayPiano` | `3,200` | R23 (`11.3 h`) | R19 (`9.2 h`) | R12 / R8 (`7.8 h` / `5.9 h`) |
| `FlyingSaucer` | `3,600` | **R30 (`14.2 h`)** | **R25 (`11.8 h`)** | **R14 / R10 (`9.2 h` / `7.4 h`)** |

#### All 15 table cars (`data/cars.csv` — `36,600 pts` total to buy; 8 currently `Ready = False`)

| Car (`*` = `Ready = False`) | Cost | Weak (Easy-only) | Average (Medium) | Good (`expert` 50% / 100% Hard+End5) |
|---|---:|---:|---:|---:|
| `Motorcycle`* | `1,200` | R4 (`2.4 h`) | R5+rc (`2.4 h`) | R4 / R3 (`2.5 h` / `1.9 h`) |
| `Lawnmower`* | `1,500` | R5+rc (`3.3 h`) | R7 (`3.3 h`) | R4 / R3+rc (`2.5 h` / `2.0 h`) |
| `MonsterTruck` | `1,800` | R7 (`4.4 h`) | R9 (`4.3 h`) | R6 / R4 (`3.8 h` / `2.7 h`) |
| `BumperCar`* | `2,100` | R10 (`5.9 h`) | R11+rc (`5.5 h`) | R8 / R5 (`5.1 h` / `3.5 h`) |
| `SnowCat` | `2,200` | R15 (`8.0 h`) | R15 (`7.4 h`) | R9 / R6 (`5.6 h` / `4.3 h`) |
| `TowTruck`* | `2,400` | R20 (`10.1 h`) | R17 (`8.4 h`) | R11 / R7 (`7.0 h` / `5.1 h`) |
| `PopcornHarvester` | `2,600` | R25 (`12.2 h`) | R21 (`10.1 h`) | R12+rc / R9 (`7.9 h` / `6.7 h`) |
| `SwanBoat`* | `2,700` | R31 (`14.7 h`) | R26 (`12.2 h`) | R14 / R10 (`9.2 h` / `7.4 h`) |
| `LostLuggage` | `2,800` | R36 (`16.8 h`) | R31 (`14.3 h`) | R16 / R12 (`10.5 h` / `8.9 h`) |
| `IceCreamTruck`* | `3,000` | R43 (`19.7 h`) | R37 (`16.9 h`) | R19 / R14 (`12.6 h` / `10.4 h`) |
| `RunawayPiano` | `3,200` | R50 (`22.6 h`) | R43 (`19.5 h`) | R22 / R16 (`14.6 h` / `11.9 h`) |
| `Dragster`* | `3,500` | R57 (`25.5 h`) | R50 (`22.4 h`) | R25 / R19 (`16.6 h` / `14.2 h`) |
| `FlyingSaucer` | `3,600` | R65 (`28.8 h`) | R57 (`25.4 h`) | R28 / R22 (`18.6 h` / `16.4 h`) |
| `StretchLimo`* | `4,000` | **R74 (`32.6 h`)** | **R65 (`28.8 h`)** | **R32 / R24 (`21.3 h` / `17.9 h`)** |
| `ShoppingCart`* (secret) | `0` (4 wheels) | **UNUNLOCKABLE** | **UNUNLOCKABLE** | **UNUNLOCKABLE** (see Finding #6) |

#### Garage upgrade grind (post-campaign repeat rates, no free hand-me-down levels)

| Milestone | Cost (pts) | Weak (Easy `460`/r) | Weak (Med `424`/r) | Average (Med `513`/r) | Good (Hard+End5 `986`–`1,395`/r) |
|---|---:|---:|---:|---:|---:|
| Upgrade 1 car to 65% (`26/40`) | `3,800` | `8.3` r (`3.4 h`) | `9.0` r (`3.8 h`) | `7.4` r (`3.2 h`) | `2.7–3.9` r (`2.0–2.6 h`) |
| Max 1 car to 100% (`40/40`) | `10,440` | `22.7` r (`9.5 h`) | `24.6` r (`10.4 h`) | `20.4` r (`8.7 h`) | `7.5–10.6` r (`5.6–7.2 h`) |
| Buy + 65% all 7 Ready cars | `42,800` | `93` r (`38.8 h`) | `101` r (`42.5 h`) | `83` r (`35.6 h`) | `31–43` r (`23.0–29.3 h`) |
| Buy + 100% all 7 Ready cars | `89,280` | `194` r (`80.9 h`) | `210` r (`88.7 h`) | `174` r (`74.3 h`) | `64–91` r (`48.0–61.2 h`) |
| Buy + 100% all 15 table cars | `193,200` | `420` r (`175 h`) | `455` r (`192 h`) | `377` r (`161 h`) | `139–196` r (`104–132 h`) |

### D. Weapons (30 base + 16 super weapons)

- **Meta-progression unlock round for ALL 30 base weapons: Round 1 (Wave 3).** `FLoadout::Roll` (`Loadout.cpp:217-223`) checks only `!W.bSuper && !Merged.Contains(N) && (W.bReady || N == First)`. All 30 base weapons in `data/weapons.csv` have `Ready = True`, and none are gated by rounds, stars, maps, or cars. Buying a car only lets you *start* Wave 1 with its `StartingWeapon` (`cars.csv`).
- **In-round slot pacing (`data/rules.csv:25-27`, `Loadout.cpp:186-191`):** 1 weapon in Waves 1–2, 2nd slot at Wave 3 (`SecondWeaponWave = 3`), then `+1` slot every `4` waves (`W7=3`, `W11=4`, `W15=5`, `W19=6`).
- **Super weapons (16, all `Ready = True` in `data/super_weapons.csv`):** Unlocked in-round via chest merges (no meta lock; first time pays `NewSticker = 100 pts`). Measured pace in our 40 harness rounds:
  - **Weak (`beginner`):** `0.00–0.25` super weapons/round (`0` in 3/4 Easy wins and 7/8 Medium rounds) → **~64+ rounds** to collect all 16 super stickers.
  - **Average (`average`):** `0.25` (stock) to `0.75–1.25` (upgraded) super weapons/round → **~18–25 rounds** for most super stickers (longer for the last few due to duplicate merges).
  - **Good (`expert`):** `1.75` super weapons/round on Hard+Endless5 (`0.75` on Hard losses) → **~12–18 rounds** to see most super weapons.

### E. Drivers (all 15 — `data/unlocks.csv:14-22, 33-37` + `Challenges.cpp`)

*Note: `Challenges.cpp:78` (`if (!IsKnown(Driver, Me)) return;`) **ignores all progress** until `Owns("Map", OpensWith)` is true.*

| Driver | Gate map (`OpensWith`) | Challenge (`Challenges.cpp`) | Weak (Easy) | Average (Med) | Good (`expert`) |
|---|---|---|---:|---:|---:|
| `NanaNitro` | `Coast` | Starter | R0 | R0 | R0 |
| `ProfessorPuddle` | `Coast` | 10 sea dives (deliberate) | Only if hunted | Only if hunted | Only if hunted |
| `Kevin` | `Coast` | Do nothing for a full wave from W6+ (deliberate) | Only if hunted | Only if hunted | Only if hunted |
| `Pinchy` | `Coast` | `600 s` (`10 min`) total drift | ~R4 (`147 s`/r) | ~R5 (`98–216 s`/r) | ~R3 (`102–301 s`/r) |
| `LuckyLou` | `Redwater` | Visit 8 of 12 loot spots in 1 round | R2–3 | R5 (1st Redwater win) | R2 (1st Redwater win) |
| `SirFloats` | `Redwater` | Beat 50 `CarHunter`s with car/weapons (`RoundGame.cpp:869`) | R4–6 | R6–8 | R3–5 |
| `DJCoconut` | `Redwater` | 6 real jumps (`>=0.45 s` air) with `<4 s` between (stunt) | Only if hunted | Only if hunted | Only if hunted |
| `CaptainCrumbs` | `Dam` | Pick up 500 XP drops in 1 round | R3 (1st Dam win) | R7 (1st Dam win) | R3–4 (1st Dam win) |
| `TinaTorque` | `Dam` | Win any map with `<=1` garage repair | R3 (1st Dam win) | R7 (1st Dam win) | R3–4 (1st Dam win) |
| `BigTuna` | `Dam` | Land on a boss | Only if hunted | Only if hunted | Only if hunted |
| `BellaForte` | `Ship` | `120 s` drift on Ship | R4 (1st Ship) | R8 (1st Ship) | R4–5 (1st Ship) |
| `ScaredyCrow` | `Corn` | Ram 200 surfers on Corn | R6–8 | R11–13 | R6–8 |
| `CaptainJetlag` | `Airport` | `60 s` air time on Airport (`AirTime > 0.3 s`) | R6–7 | R13–15 | R7–9 |
| `Brrnard` | `Ski` | Drive `5 km` on Ski | R7 (1st Ski) | R14 (1st Ski) | R8–9 (1st Ski) |
| `AuntieGravity` | `Moon` | `4 s` jump on Moon | R8 (1st Moon) | R16 (1st Moon) | R9–10 (1st Moon) |

---

## 5. Findings, worst first

### 1. Empty-save first hour is a 60-minute dry spell on default `Medium`
- **Code & Data:** `Game/Source/WipeoutBuggy/Profile.cpp:121` (empty save defaults `Choice.Difficulty = "Medium"`), `data/waves.csv` (all 8 maps are 30 waves; the 5-wave first round in `docs/first-round.md` is not built in C++).
- **What happens:** On Coast Medium with a stock Buggy (`garage: 0`), `average` won **1/4 (`25%`)** (`harness/scenarios/progress.txt`, seeds `1–4`). Losses take `14.8–20.4 min` (`avg 18.4 min`), pay `288–336 pts`, and award `0` stars; wins take **`30.5–43.0 min`** (`53.7 min` for `beginner` seed 3) — well over the 25-minute target (`docs/decisions.md:90`). In the first 60 minutes, a typical new player loses twice, earns `~672 pts`, buys ~10 small Buggy levels, and unlocks **zero towers, zero maps, zero cars, and zero drivers**.
- **Repeat:** `python3 harness/harness.py run harness/scenarios/progress.txt` (variant `Coast Medium, average, new buggy`, seeds `1–4`).

### 2. Everything dumps at once — all 30 weapons on Round 1, 4–8 star unlocks per win — then stars 15–32 unlock nothing
- **Code & Data:** `Game/Source/WipeoutBuggy/Loadout.cpp:217-223` + `data/weapons.csv:2-31` (all 30 base weapons `Ready = True`, no unlock gate); `Game/Source/WipeoutBuggy/Profile.cpp:295-303` (higher difficulty grants lower stars simultaneously: Hard + 5 Endless = `4★` in one round); `data/unlocks.csv:9-13, 23-32` (all 11 locked towers sit at `1★–9★`; all 4 extra tower spots sit at `3★, 6★, 10★, 14★`).
- **What happens:**
  - **Round 1 weapon dump:** New players face all 30 base weapons + 15+ effects in chests from Wave 3 of Round 1 (`docs/progression.md` Idea 5 "weapons in 3 groups" is unbuilt).
  - **Star bursts:** An average player's first Coast Medium win (`2★`) fires **4 unlocks at once**; their first Redwater Medium win (`4★`) fires **5 star/race unlocks + 2 drivers (`7` at once)**; a good player's first Hard+Endless5 win (`4★`) fires **7–8 unlocks on a single results screen**.
  - **Dead second half:** Total stars = `8 maps × 4 = 32★` (`Profile.cpp:303`). Every tower is unlocked by **`9★`**, and the last star reward (`TowerSpot 8`) is at **`14★`**. **Stars 15–32 (`18` of `32` stars = `56%`) unlock literally nothing**, leaving Maps 5–8 with zero tower or slot progression for a good player.

### 3. Cars and garage upgrades are a severe grind, and new cars arrive at `0/40`
- **Code & Data:** `Game/Source/WipeoutBuggy/Profile.cpp:230-238, 245` (`BuyCar` requires `InGame(KCar, Car)` = `Ready` in `data/car_extras.csv` and gives **0 free garage levels** — `docs/progression.md` Idea 2 "new cars arrive half upgraded" is unbuilt); `data/cars.csv:2-16` (`UnlockCost` `1,200–4,000`, sum `36,600`); `data/car_extras.csv:2-16` (`8` of `15` cars are `Ready = False`, including the two cheapest: `Motorcycle` `1,200` and `Lawnmower` `1,500`); `data/garage_upgrades.csv` (`10,440 pts` for 40 levels per car, identical across all 15 cars).
- **What happens:**
  - The cheapest buyable car is `MonsterTruck` (`1,800 pts`), delayed until **Round 6 (`2.7 h`)–Round 8 (`3.8 h`)** if the player upgrades their Buggy to `50%–65%` first.
  - Buying a new car drops the player back to **`0/40` upgrades**, where Medium win rate in the harness fell from `50%` (`garage: 1`) to `25%` (`garage: 0`) — requiring another **`3,800 pts` (`7–9` rounds / `3.2–3.8 h`)** per car to reach `65%`, or **`10,440 pts` (`20–25` rounds / `8.7–10.4 h`)** to max.
  - Full completion: **7 `Ready` cars bought + maxed = `89,280 pts` (`64–210` rounds / `48–89 h`)**; **all 15 table cars bought + maxed = `193,200 pts` (`139–455` rounds / `104–192 h`)**.
  - *(Related: `docs/findings/tables-against-code.md` #3 showed paid early Tires upgrades on 5 cars remain silently clamped at `0.5` speed on Mud/Water.)*

### 4. Unmitigated race wall for weak players, plus an `8★` Easy-only ceiling locking out `Bank` and Tower Spots 7–8
- **Code & Data:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:615, 626` + `Profile.cpp:413-423` (no rival slowdown after repeated race losses — `docs/progression.md` Idea 3 is unbuilt; `FinalBoardingCall` missed plane pays `0 pts`); `Profile.cpp:295-303` (`Easy` win = `1★` without Endless 5).
- **What happens:** Every map from `Redwater` to `Moon` requires winning its race (`StarsForRace = 1`). Careful/weak players win `~7.5%–20%` of races in a stock Buggy (`docs/balance.md:115, 146`), so ~1 in 5 weak players hit a 7+-loss streak on a single gate, and `FinalBoardingCall` had `44.4%` DNF on `:new` cars even for `good` (`docs/findings/races.md:248`). Separately, a weak player who wins all 8 maps on `Easy` without playing Endless reaches **`8★` max**, permanently missing `Bank` (`9★`), `TowerSpot 7` (`10★`), and `TowerSpot 8` (`14★`).

### 5. Zero organic drivers on `Coast` in the first hour, then burst unlocks on `Dam`
- **Code & Data:** `data/unlocks.csv:14-22, 33-37` + `Game/Source/WipeoutBuggy/Challenges.cpp:78, 110-198`.
- **What happens:** The three `Coast` challenges (`ProfessorPuddle` 10 sea dives, `Kevin` hands-off wave 6+, `Pinchy` `600 s` drift) never trigger organically in the first hour, while `LuckyLou` (8 loot spots) and `SirFloats` (50 `CarHunter` kills) ignore all Coast progress because `IsKnown()` gates them on owning `Redwater` (`Challenges.cpp:78`). Conversely, once `Dam` opens, `CaptainCrumbs` (500 XP drops) and `TinaTorque` (`<=1` garage repair) both unlock automatically on the very first Dam win, firing alongside 4 star/race unlocks.

### 6. Secret car `ShoppingCart` cannot be unlocked in normal play
- **Code & Data:** `Game/Source/WipeoutBuggy/Finds.cpp:856` (requires all 4 `CartWheel` spots), `data/find_spots.csv:7,16,63` (only wheels `#1` Coast, `#2` Redwater, and `#4` `SaltRush` exist — wheel `#3` is absent, and `SaltRush` is a race track where `AFinds` never runs; cross-ref `docs/findings/tables-against-code.md` #6), `data/secret_cars.csv:2` (`Ready = False`), and `MenuPrep.cpp:58-67` (`ShoppingCart` is not listed in the car picker).

### 7. Minor tooling drift found during measurement
- `harness/scenario.py:313` hardcodes `last = 15 + int(m[1] or 10)` for `waves: endless N` (left over from 15-wave rounds), so `waves: endless 5` stops at Wave 20 on 30-wave maps unless written `waves: endless 20`.
- `sim/career.mjs:5` still uses `last = 15` instead of `30`, underestimating 30-wave round payouts by `120 × mult` pts/round.

---

## 6. How to repeat

```bash
python3 harness/harness.py run harness/scenarios/progress.txt -j 4
node sim/check-data.mjs
```

---

## 7. What was tested and what wasn't

- **Tested:**
  - **40 full 30-wave C++ harness rounds** (`harness/scenarios/progress.txt`, 10 variants × seeds `1–4` on `next` `b0ebfdd3`) covering `average`, `beginner`, and `expert` across `Coast`, `Redwater`, and `Dam`, `Easy`/`Medium`/`Hard`/`Hard+Endless5`, and `garage: 0` vs `garage: 1`.
  - Exact verification of all progression formulas, star bitmasks, unlock thresholds, car/garage/weapon/driver/secret tables against `Profile.cpp`, `Challenges.cpp`, `Loadout.cpp`, `RaceDirector.cpp`, `Finds.cpp`, `MenuPrep.cpp`, and `data/*.csv`.
  - `node sim/check-data.mjs` passing.
- **Not tested:**
  - Maps 4–8 (`Ship`, `Corn`, `Airport`, `Ski`, `Moon`) were not run as full 30-wave harness rounds here; their round win rates and durations in the multi-map tables extrapolate from the measured `Coast`/`Redwater`/`Dam` Medium (`50%` win, `25–26 min` mean) and Easy (`100%` win, `24–25 min`) rates.
  - Races were not re-run on this machine (the 7 race `.bin` track files are not exported in `harness/maps/` here); race win rates are cited from [`races.md`](races.md) (769 C++ harness races) and [`../balance.md`](../balance.md).
  - Not run in Unreal Engine (`MenuPrep` / `MenuResults` UI screens, save-file round-trips in Unreal, or human playtesting).
