# How hard is 13.9 really? (PARTIAL (40/8000 rounds))

Counted on `origin/next` (`455f35fe`), 120 FPS (`steps=1`), fresh seeds `950000..950199`, with what a player owns on each map (`0..8,600` Buggy garage points, `4..15` open towers, paired tower draws between `expert` and `goal builder`). Nothing in `Game/Source` or `data/` was changed.

- **Completed rounds:** 40 of 8000 (broken: 0)
- **Confidence interval:** every win rate shows ±95% normal margin (`1.96 * sqrt(p(1-p)/n)`).
- **`count/balance-audit`:** branch does not exist on `origin` (checked with `git ls-remote origin`), so no numbers from it could be compared.

## 1. Win rates by map and difficulty

| Map | Owned pts / towers | Medium goal | Medium (expert + goal builder) | Medium expert | Medium goal builder | Medium average | Hard (expert + goal builder) | Hard expert | Hard goal builder |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Coast | 0 / 4 | ~67% | 50.0 ± 69.3% (1/2) | 100.0 ± 69.3% (1/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 50.0 ± 69.3% (1/2) | 100.0 ± 69.3% (1/1) | 0.0 ± 69.3% (0/1) |
| Redwater | 1,400 / 7 | ~64% | 50.0 ± 69.3% (1/2) | 100.0 ± 69.3% (1/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) |
| Dam | 2,600 / 10 | ~55-60% | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) |
| Ship | 3,800 / 12 | ~53-60% | 50.0 ± 69.3% (1/2) | 0.0 ± 69.3% (0/1) | 100.0 ± 69.3% (1/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) |
| Corn | 5,000 / 14 | ~60% | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) |
| Airport | 6,200 / 15 | ~60-64% | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) |
| Ski | 7,400 / 15 | ~53% | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) |
| Moon | 8,600 / 15 | ~45-55% | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) | 0.0 ± 40.0% (0/2) | 0.0 ± 69.3% (0/1) | 0.0 ± 69.3% (0/1) |
| **All 8 maps** | | ~53-67% | **18.8 ± 19.1% (3/16)** | **25.0 ± 30.0% (2/8)** | **12.5 ± 22.9% (1/8)** | **0.0 ± 11.5% (0/8)** | **6.2 ± 11.9% (1/16)** | **12.5 ± 22.9% (1/8)** | **0.0 ± 11.5% (0/8)** |

## 2. Towers: win-rate edge and damage for price

Win-rate edge is measured against the same `(robot, map, difficulty)` mean on rounds where the tower was randomly drawn (excluding Coast where all 4 starter towers are fixed, and excluding `WaterCannon`/`Freezer` on `expert`/`goal_builder` where they are always brought; `WaterCannon` and `Freezer` win edges come from `average` on maps 2–8). `For its price` compares damage share to XP-worth share within each round (`1.00` = average).

| Tower | Win edge (±95%) | Drawn n | Early dmg/XP | Mid dmg/XP | Late dmg/XP |
|---|---:|---:|---:|---:|---:|
| Bank | +0.0 ± 0.0 pp | 9 | 0.34 | 0.13 | 0.02 |
| Decoy | +0.0 ± 0.0 pp | 10 | 1.20 | 0.66 | 0.54 |
| Freezer | +0.0 ± 0.0 pp | 2 | 1.10 | 1.16 | 1.25 |
| GiantFan | +0.0 ± 0.0 pp | 13 | 1.28 | 0.95 | 0.73 |
| HermitCrab | +0.0 ± 0.0 pp | 19 | 0.75 | 0.48 | 0.23 |
| LifeguardPost | +0.0 ± 0.0 pp | 7 | 0.85 | 1.07 | 1.26 |
| LightningTower | +0.0 ± 0.0 pp | 5 | 1.52 | 0.90 | 0.55 |
| MaxVolume | +0.0 ± 0.0 pp | 9 | 0.00 | 0.00 | 0.00 |
| RampTower | +0.0 ± 0.0 pp | 7 | 0.66 | 0.65 | - |
| ShirtCannon | +0.0 ± 0.0 pp | 8 | 1.14 | 1.48 | 2.56 |
| Signpost | +0.0 ± 0.0 pp | 6 | 0.70 | 0.81 | - |
| UrchinNursery | +0.0 ± 0.0 pp | 2 | - | - | - |
| WaterCannon | +0.0 ± 0.0 pp | 4 | 1.08 | 1.47 | 1.76 |
| Whirlpool | +0.0 ± 0.0 pp | 7 | 1.77 | 1.57 | 1.04 |

## 3. Weapons & weapon merges (rounds reaching wave 12+)

| Weapon | Win edge (±95%) | Rounds | Mean share of car dmg |
|---|---:|---:|---:|
| GiantMode 3 | +0.0 ± 0.0 pp | 34 | 0.0% |
| Grudge 3 | +0.0 ± 0.0 pp | 35 | 0.0% |
| CriticalHits 3 | +0.0 ± 0.0 pp | 24 | 0.0% |
| InflatableFlamingo 5 | +0.0 ± 0.0 pp | 24 | 0.0% |
| SquirtGun 5 | +0.0 ± 0.0 pp | 34 | 0.0% |

### Merged (super) weapons

| Super weapon | Win edge (±95%) | Rounds | Mean share of car dmg |
|---|---:|---:|---:|

## 4. Where rounds are lost and to whom

| Map | Diff | Lost / Total | Tank / Car | Ended W1-16 / 17-22 / 23-29 / 30 | Top tank killers (lost rounds) |
|---|---|---:|---:|---:|---|
| Coast | Medium | 2/3 | 2/0 | 0 / 0 / 1 / 1 | RubberSurfer 53%, SurferKitchen 35%, SurferNoodles 6%, MelonDad 2% |
| Redwater | Medium | 2/3 | 2/0 | 0 / 0 / 0 / 2 | RubberSurfer 52%, SurferKitchen 24%, CrowdCarrier 15%, MelonDad 3% |
| Dam | Medium | 3/3 | 1/0 | 0 / 0 / 3 / 0 | SurferKitchen 44%, RubberSurfer 25%, SurferNoodles 13%, KiteSurfer 10% |
| Ship | Medium | 2/3 | 1/0 | 0 / 0 / 1 / 1 | SurferKitchen 51%, KiteSurfer 44%, SurferNoodles 4%, Surfer 1% |
| Corn | Medium | 3/3 | 3/0 | 0 / 1 / 2 / 0 | KiteSurfer 27%, SurferKitchen 27%, CrowdCarrier 14%, SurferLeader 11% |
| Airport | Medium | 3/3 | 0/0 | 0 / 0 / 1 / 2 | KiteSurfer 50%, RubberSurfer 23%, SurferKitchen 10%, SmallSurfer 10% |
| Ski | Medium | 3/3 | 3/0 | 0 / 1 / 1 / 1 | RubberSurfer 39%, SurferKitchen 29%, KiteSurfer 11%, CrowdCarrier 9% |
| Moon | Medium | 3/3 | 0/0 | 0 / 0 / 3 / 0 | RubberSurfer 51%, CrowdCarrier 29%, SurferKitchen 15%, SurferNoodles 3% |
| Coast | Hard | 1/2 | 1/0 | 0 / 0 / 1 / 0 | SurferKitchen 65%, RubberSurfer 29%, CrowdCarrier 5%, SurferLeader 1% |
| Redwater | Hard | 2/2 | 2/0 | 0 / 0 / 2 / 0 | SurferKitchen 30%, RubberSurfer 26%, SurferLeader 14%, CrowdCarrier 10% |
| Dam | Hard | 2/2 | 0/0 | 0 / 0 / 2 / 0 | SurferKitchen 73%, RubberSurfer 19%, SurferLeader 4%, SurferNoodles 4% |
| Ship | Hard | 2/2 | 1/0 | 0 / 0 / 2 / 0 | SurferKitchen 72%, SurferNoodles 12%, CrowdCarrier 6%, KiteSurfer 6% |
| Corn | Hard | 2/2 | 2/0 | 2 / 0 / 0 / 0 | SurferNoodles 53%, SurferLeader 21%, SurferKitchen 11%, KiteSurfer 6% |
| Airport | Hard | 2/2 | 1/0 | 0 / 0 / 2 / 0 | SurferKitchen 40%, SurferNoodles 21%, RubberSurfer 12%, CrowdCarrier 12% |
| Ski | Hard | 2/2 | 2/0 | 0 / 0 / 2 / 0 | SurferKitchen 43%, RubberSurfer 18%, TireRoller 15%, CrowdCarrier 9% |
| Moon | Hard | 2/2 | 1/0 | 0 / 1 / 1 / 0 | RubberSurfer 39%, SurferKitchen 25%, CrowdCarrier 20%, SurferNoodles 11% |
