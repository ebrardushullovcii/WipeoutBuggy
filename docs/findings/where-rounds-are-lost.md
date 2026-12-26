# Where rounds are lost

**Findings by an agent, 26 December 2026.** Not decided by the owner; no game code or `data/` values were changed. **Incomplete wrap-up snapshot: 564 of 576 planned rounds were played** before machine wrap-up; **12 `Moon Hard` rounds (seeds 5–8 for `beginner`, `average` and `expert`) are missing** and were not run.

- **Measured commit:** `d84fe0afc90c46349cfdd216f48cedc671c99a3a` (`d84fe0af`)
- **Frame rate:** `120` FPS (`fps: 120`)
- **One-command rerun:** `python3 harness/harness.py run harness/scenarios/where-rounds-are-lost.txt -w`
- **Saved result files:**
  - `harness/counts/vm14-where-rounds-are-lost-summary.json` (72-variant aggregated summary from the 564 played rounds)
  - `harness/counts/vm14-where-rounds-are-lost-rounds.jsonl.gz` (all 564 raw per-round JSON logs)
- **Setup:** All 8 maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`) × 3 difficulties (`Easy`, `Medium`, `Hard`) × 3 players from `harness/scenarios/players.txt` / `harness/scenario.py` (`beginner`, `average`, `expert`), `waves: all` (30 waves), `garage: 1`, `seed: 1`, `rounds: 8` (except `Moon Hard`, which has seeds 1–4 only).
- **Overall outcome (564 played):** `269` won, `243` tank burst, `51` car wrecked, `1` real-time timeout (`Dam Hard average seed 6`), `0` crashes, `0` stuck rounds.

---

## Findings, worst first

### 1. Wave 16 (halfway boss) and Wave 30 (final boss) are the sharpest walls, while `SurferKitchen` dominates all non-boss tank losses

- **Code & data:**
  - `data/enemies.csv:4` (`SurferKitchen`: `Health = 1620`, `Speed = 6`, `TankDamage = 5`, `RamHurtsCar = 1.1`, `HealthGrows = False`).
  - `data/rules.csv:73-74` (`ArmorLeast = 0.2`, `ArmorTier = 5` — towers below tier 5 deal down to 20% damage to kitchen armor).
  - `data/maps.csv:2-9` (`MidBoss` on Wave 16, `EndBoss` on Wave 30; `BoardGiant` mid-boss on `Dam`/`Airport`, `SurferKing` mid-boss on `Moon`, `PlanetGouda` end-boss on `Moon`).
  - `data/wave_scaling.csv` (Wave 16–30 `HealthMultiplier` climbs from `4.16–7.81` at Wave 16 to `37.56–108.00` at Wave 30, while `XpMultiplier` falls to `0.12–0.20`).
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:878-890` (`ARoundGame::HurtTank`: `TankLastsAtLeast = 60` caps crowd tank DPS, while bosses bypass the cap with `bCrowd = false`).
- **Measured walls (conditional loss rate = lost in wave / rounds reaching wave):**
  - **Wave 30 (Final Boss):** `35/304` global hazard (**11.5%**), peaking at `Coast Hard` **5/8 (62.5%)** (`BoardGiant` 97% of fatal tank damage), `Redwater Hard` **3/5 (60.0%)** (`RubberSurfer` 40%, `SharkRider` 34%), `Moon Medium` **6/11 (54.5%)** (`PlanetGouda` 89%), and `Redwater Medium` **5/11 (45.5%)** (`SharkRider` 70%).
  - **Wave 16 (Halfway Boss):** `41/514` global hazard (**8.0%**, all 41 tank bursts), peaking at `Moon Hard` **5/10 (50.0%)** (`SurferKing` 64% of fatal tank damage) and `Airport Hard` **9/19 (47.4%)** (`BoardGiant` 75% of fatal tank damage).
  - **Non-boss tank killers (all 243 tank bursts):** `SurferKitchen` caused **33.5%** of all fatal-wave tank damage (`26,320`) and was the primary killer in **109/243 (44.9%)** tank losses, followed by `RubberSurfer` (`39`), `CrowdCarrier` (`20`), `SurferNoodles` (`19`), `BoardGiant` (`16`), `SurferKing` (`9`), `SurfVan` (`6`), `PlanetGouda` (`6`).
- **Seeds to repeat:** `Airport Hard average seed 1` (Wave 16 `BoardGiant` wall), `Moon Hard average seed 1` (Wave 16 `SurferKing` wall), `Coast Hard expert seed 5` (Wave 30 `BoardGiant` wall), `Moon Medium expert seed 1` (Wave 30 `PlanetGouda` wall).

### 2. Ramming damage ignores `EnemyDamage` difficulty scaling and `CarHitLimit` — `SurferKitchen rammed` causes 78% of all car wrecks, including an `Easy` loss

- **Code & data:**
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:997-1009` (`ARoundGame::DriveIntoSurfers`): `HurtCar(S->Info->RamHurtsCar * CarInfo.RamDamageTaken * (S->bRodeToCar ? FNonstop::Num("SurfHitShare") : 1.f), S->Info->Name.ToString() + TEXT(" rammed"));`
  - `data/enemies.csv:4` (`SurferKitchen`: `RamHurtsCar = 1.1` vs `0.25` for `Surfer`, `0.5` for `SurferNoodles`; `Health = 1620`, so ramming does not kill them).
  - `data/difficulties.csv:2` (`Easy`: `EnemyDamage = 0.15`, not applied to `RamHurtsCar`).
  - `data/rules.csv:9` (`CarHitLimit = 8` applies only to melee hits, not per-frame ramming collisions).
- **Measured impact:**
  - Across **51 car-wrecked losses**, `SurferKitchen rammed` caused **50.6%** of all fatal-wave car damage (`3,622`, plus `15.0%` from `SurferKitchen` melee = **65.6%** combined) and was the primary killer in **40 of 51 (78.4%)** car wrecks.
  - Because `RamHurtsCar` does not scale with `DifficultyInfo().EnemyDamage`, a car driving into late-wave `SurferKitchen` packs takes full Medium ram damage even on `Easy`: **`Coast Easy beginner seed 7`** died on Wave 28 (`car wrecked`, `SurferKitchen rammed: 96`).
- **Seeds to repeat:** `Coast Easy beginner seed 7` (Wave 28 `car wrecked` on Easy), `Coast Medium beginner seed 5` (late-wave `SurferKitchen rammed`).

### 3. Huge Easy-to-Medium cliff (97.4% -> 31.2%), with Medium-vs-Hard flat or nearly flat on `Corn`, `Moon` (`expert`), and `beginner` across 6 maps

- **Code & data:**
  - `data/difficulties.csv:2-4`:
    - `Easy -> Medium`: `EnemyHealth` `0.12 -> 1.05` (**8.75×**), `BossHealth` `0.20 -> 1.00` (**5.0×**), `EnemyDamage` `0.15 -> 1.00` (**6.67×**), `EnemyCount` `0.50 -> 1.00` (**2.0×**) — combined `EnemyHealth × EnemyCount` jumps **17.5×**.
    - `Medium -> Hard`: `EnemyHealth` `1.05 -> 1.50` (**1.43×**), `BossHealth` `1.00 -> 1.50` (**1.50×**), `EnemyDamage` `1.00 -> 1.60` (**1.60×**), `EnemyCount` `1.00 -> 1.20` (**1.20×**) — combined `EnemyHealth × EnemyCount` rises only **1.71×**.
  - `data/rules.csv:72` & `Game/Source/WipeoutBuggy/RoundGame.cpp:878-890`: `TankLastsAtLeast = 60` caps crowd tank DPS identically on Medium and Hard, nullifying Hard's `1.6×` `EnemyDamage` for non-boss crowds at the tank; meanwhile Hard's `1.2×` `EnemyCount` increases XP earned early/mid-round (e.g. `Corn` avg `xp_earned` `16,728` on Hard vs `14,110` on Medium).
- **Measured compression / non-monotonicity:**
  - **Global win rate:** `Easy` **187/192 (97.4%)** -> `Medium` **60/192 (31.2%, −66.2 pp)** -> `Hard` **22/179 (12.3%, −18.9 pp)**.
  - **`Corn`:** `Medium` **6/24 (25.0%)** vs `Hard` **5/24 (20.8%)** (−4.2 pp); `Corn expert` is tied **4/8 (50%)** on Medium and **4/8 (50%)** on Hard, and actually survived *later* on Hard (`avgW = 27.9` vs `27.1`).
  - **`Moon expert`:** tied **25%** (`2/8` Medium vs `1/4` Hard; seeds 5–8 of `Moon Hard` missing).
  - **`beginner` floor:** `0/8 (0%)` on both Medium and Hard on 6 of 8 maps (`Redwater`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`); on `Ski beginner`, Hard survived slightly *later* on average than Medium (`avgW = 17.0` vs `15.9`).
- **Seeds to repeat:** Compare `Corn Medium expert` vs `Corn Hard expert` (`seeds 1–8` in `where-rounds-are-lost.txt`).

### 4. Waves 1–9 never lose a round anywhere (0/563); `Easy` never loses in waves 1–27 or 29

- **Data:** `data/wave_scaling.csv` (`RoadsOpen = 1` in early waves, `HealthMultiplier = 0.36–0.83`, `DamageMultiplier = 0.22–0.31`) and `data/rules.csv:146-147` (`LeaveRoadFromWave = 8`, `LeaveRoadOverWaves = 8`).
- **Measured zero-loss waves (across 563 completed rounds):**
  - **All rounds combined (n = 563):** Waves **1–9** (`0` losses; first loss anywhere is Wave 10, `1/563`).
  - **By difficulty:**
    - `Easy` (n = 192): Waves **1–27 and 29** have `0` losses (`4` of `5` Easy losses happen on Wave 30 on `Dam` [3] and `Ski` [1] due to `RubberSurfer` + end boss; the 5th is `Coast Easy beginner seed 7` car wreck on Wave 28).
    - `Medium` (n = 192): Waves **1–9 and 18** have `0` losses.
    - `Hard` (n = 179): Waves **1–10** have `0` losses.
  - **By player:**
    - `beginner` (n = 188): Waves **1–9**.
    - `average` (n = 187): Waves **1–14**.
    - `expert` (n = 188): Waves **1–12, 14, 19, 26**.

### 5. `Dam Hard average seed 6` hit the 300 s real-time harness cap after 58.6 minutes of game time on Wave 30

- **Code & data:** `harness/Rounds.cpp:419` (`Limit = Num(Job, TEXT("real_seconds"), 300)`), `data/rules.csv:45` (`MostEnemiesAlive = 600`), `data/waves.csv` (Dam Wave 30 spawns `4,036` base surfers × `1.2` Hard = `~4,843` surfers).
- **Measured:** `Dam Hard average seed 6` was still fighting Wave 30 at `seconds = 3516.8` (58.6 minutes simulated time) when `took = 300.0` real seconds aborted the run with `result = "took too long to work out"`.

### 6. Unspent XP on lost rounds stays modest in the median (~250 XP) but spikes to 1,300–4,387 XP when players hit tower caps late

- **Code:** `harness/Rounds.cpp:282-314` (`FRound::Shop`: caps tower count at `PlanTowers` = `18` for `beginner`, `30` for `average`, `35` for `expert`, and buys at most every `14 - 6 * Skill` seconds).
- **Measured on lost rounds (n = 294 losses):**
  - `beginner` (126 losses): median `254` XP unspent (mean `297`, p90 `534`, max `1,946`, median `3.0%` of `xp_earned`, median `14` towers).
  - `average` (94 losses): median `256` XP unspent (mean `392`, p90 `600`, max **`4,387`**, median `2.0%` of `xp_earned`, median `25` towers).
  - `expert` (74 losses): median `248` XP unspent (mean `298`, p90 `558`, max `1,309`, median `2.0%` of `xp_earned`, median `28` towers).
  - Largest unspent-XP losses occur on Wave 30 once `average`/`beginner` hit their 30/18 tower cap: `Corn Hard average seed 8` (`4,387 / 30,788` XP = `14.2%`, 30 towers) and `Coast Hard average seed 5` (`3,864 / 27,790` XP = `13.9%`, 30 towers). Won `Hard` rounds similarly finish with a median of `2,473` XP unspent.

---

## Summary table (563 completed + 1 timeout; 12 `Moon Hard` rounds missing)

| Map | Easy (beg / avg / exp) | Medium (beg / avg / exp) | Hard (beg / avg / exp) | All played |
|---|---|---|---|---|
| **Coast** | 7/8 · 8/8 · 8/8 (96%) | 1/8 · 4/8 · 7/8 (50%) | 0/8 · 1/8 · 2/8 (12%) | 38/72 (53%) |
| **Redwater** | 8/8 · 8/8 · 8/8 (100%) | 0/8 · 2/8 · 4/8 (25%) | 0/8 · 1/8 · 1/8 (8%) | 32/72 (44%) |
| **Dam** | 6/8 · 7/8 · 8/8 (88%) | 1/8 · 2/8 · 4/8 (29%) | 0/8 · 1/7* · 1/8 (9%) | 30/71* (42%) |
| **Ship** | 8/8 · 8/8 · 8/8 (100%) | 0/8 · 3/8 · 3/8 (25%) | 0/8 · 0/8 · 2/8 (8%) | 32/72 (44%) |
| **Corn** | 8/8 · 8/8 · 8/8 (100%) | 0/8 · 2/8 · 4/8 (25%) | 0/8 · 1/8 · 4/8 (21%) | 35/72 (49%) |
| **Airport** | 8/8 · 8/8 · 8/8 (100%) | 0/8 · 3/8 · 2/8 (21%) | 0/8 · 0/8 · 1/8 (4%) | 30/72 (42%) |
| **Ski** | 7/8 · 8/8 · 8/8 (96%) | 0/8 · 6/8 · 7/8 (54%) | 0/8 · 1/8 · 5/8 (25%) | 42/72 (58%) |
| **Moon** | 8/8 · 8/8 · 8/8 (100%) | 0/8 · 3/8 · 2/8 (21%) | 0/4† · 0/4† · 1/4† (8%) | 30/60† (50%) |

*\* `Dam Hard average seed 6` hit the 300 s real-time limit on Wave 30 (`58.6 min` simulated time) and is excluded from the denominator.*
*† `Moon Hard` seeds 5–8 (`12` rounds: 4 each for `beginner`, `average`, `expert`) were not played before wrap-up.*

---

## What was tested and what is missing

- **Tested:** 564 full 30-wave rounds in the C++ harness at `120` FPS on commit `d84fe0af` across all 8 exported maps, all 3 difficulties, and all 3 player tiers (`beginner`, `average`, `expert`), with `garage: 1` and starter 4 towers (`WaterCannon`, `Freezer`, `GiantFan`, `LightningTower`).
- **Missing / not tested:**
  - The final **12 `Moon Hard` rounds** (seeds 5–8 for `beginner`, `average`, `expert`) were not run.
  - Small standalone seeded reproducer scenario files were not written or verified before wrap-up (all seeds are reproducible directly via `harness/scenarios/where-rounds-are-lost.txt`).
  - Not re-run after commits newer than `d84fe0af` on `next`, not tested in Unreal Engine, and not tested with non-default tower loadouts, `garage: 0/2`, or merged towers.
