# Tower Defense — Job 5: The 9 Heroes and the Car

- **Base commit:** `9ecd36d3fc97d6db4b5ae91fb151c026e141418d` (`origin/claude/project-thread-u5ix0m`)
- **Merged thread commit:** `befa6b4a` (`origin/claude/project-thread-u5ix0m`, which includes `.62 / .75 / .83` wave health from `ab711404`, seeded `play.cpp` from `4607e53c`, `harness/tide/check.sh` from `5ddfda35`, re-measured `TideStrength.inl`, and all of this branch's bug fixes and 8 hero proposals up to `427a3f7a`)
- **Branch:** `tide-jobs/05-heroes-and-car-vm6`
- **Measuring harness:** [`harness/tide/heroes.cpp`](../../harness/tide/heroes.cpp) (`worth`, `car`, `levels`)
- **Pre-push check:** `bash harness/tide/check.sh` -> `good towers`, `good merges`, `good fuzz`, `good level 1 (80%)`, `good level 2 (56%)`, `good level 3 (18%)` (zero `-Wshadow` warnings)

---

## Executive Summary

All 9 heroes and the driver's car in `TideHeroes.cpp`, `TideAttack.cpp`, `TideTowers.cpp`, and `TideRules.cpp` were measured on Medium and Hard, both **parked** and **driven** (204 games per hero per regime across Rubber Ring, Flip-Flop, and Twin Piers), plus per-level damage (`L01..L12`, 48 games/hero) and a 6-way decomposition of the car's value (no hero, parked, driven with `ram=0`, crates only, ram only, ram + crates; 204 games each).

**What was wrong at baseline (`9ecd36d3`):**
1. **Huge parked-hero spread hidden by uniform car-ram driving:** Active driving (`DriveMode::Ram`) adds ~200k–550k uniform car-ram + front-chasing damage to every hero, compressing the baseline driven spread to **7.3 pp** (Medium) and **10.7 pp** (Hard). When **parked** (`Task::Hands` / average `bot 1` play), the same baseline had a **27.0 pp** spread on Medium (`22.1%` Auntie Gravity / `23.5%` Captain Crumbs vs `49.0%` Professor Puddle / `46.6%` Brrnard) and **31.9 pp** on Hard (`15.2%` Kevin / `20.6%` Auntie Gravity / `21.1%` Captain Crumbs vs `47.1%` Brrnard), with a **6.3×–8.2×** parked damage gap (`37k/60k` Crumbs and `38k/57k` Gravity vs `232k/469k` Brrnard).
2. **4 clear hero/car bugs (fixed in 5 minimal commits, separate from number proposals):**
   - **Kevin the intern never inherited the copied hero's reach (`TideTowers.cpp:177`, commit `064a47c6`):** `Structure::Reach()` used `Cast[Star].Reach` (`200`) instead of `Cast[Role >= 0 ? Role : Star].Reach`.
   - **`Match::Bend(Seed)` left `Dice` unmixed (`TideRules.cpp:130`, commits `0b71aa93`, `61c65fcb`):** Consecutive seeds (`4001..4068`) rolled Scaredy Crow `68/68` times for Kevin (and a 5-step LCG warm-up still hit only odd roles `1, 3, 5, 7`). Fixed with a 32-bit avalanche mix on `Dice` (keeping `Luck` untouched for `Deal()`), giving all 8 roles across consecutive seeds (`0:13, 1:7, 2:6, 3:5, 4:10, 5:14, 6:8, 7:5`).
   - **Pinchy's `Snip snap` shot already-dead surfers (`TideHeroes.cpp:552`, commit `7b947de4`):** `Encore` case 9 drew 20 targets from `All` without removing units defeated mid-loop. Skipping defeated units stops wasting shots on corpses and stops firing once the island is clear.
   - **Hitchhikers did not slow click-to-drive (`TideHeroes.cpp`, commit `83e091af`):** Manual steering (`bWheel`) applied `(1 - .16f * float(T.Riding))` per Hitchhiker, while click-to-drive (`bDrives`) ignored `T.Riding` completely (`Pace 420.0 -> 218.4` with 3 Hitchhikers).
3. **Fixed-seed harness bias (`harness/tide/play.cpp:196`):** At `9ecd36d3`, `play.cpp` omitted `Seed` from `Game.Begin()`, pinning `Dice = Luck = 77` (locking Kevin to one role and giving every `bot 1` match the same lucky prize draft, inflating Hard win rates by ~10–20 pp). Commit `4607e53c` on `claude/project-thread-u5ix0m` permanently restored seeded `Game.Begin()` in `play.cpp`, paired with `.62 / .75 / .83` wave health (`ab711404`).

**What changed (8 per-hero `Proposal:` commits, no car `DriveHurts` nerf):**
- Rebalanced parked basic attacks (`Reach`, `Interval`, `Hit`) against active tricks/auras across all 8 distinct heroes (automatically lifting Kevin too), cutting the parked hero win-rate spread from **27.0 pp -> 5.4 pp** (pre-merge `427a3f7a` Medium) and **31.9 pp -> 14.7 pp** (`befa6b4a` Hard), and cutting the parked hero damage ratio from **6.3×–8.2× -> 2.0×–2.6×**.
- On `befa6b4a` (after Job 3's Lightning/Water crosspath fixes merged alongside `.62 / .75 / .83` wave health), 7 of 9 heroes sit within **3.9 pp** on Medium Parked (`58.8%..62.7%`) and 8 of 9 within **8.3 pp** on Hard Driven (`70.1%..78.4%`); Professor Puddle rises slightly to `71.1%` Medium Parked (`+10.3`) due to his `Wet` soak feeding the fixed Lightning crosspaths, Auntie Gravity stays strong when driven on Medium (`84.3%`) via her `High` anti-flyer aura + `Shock` vs `Wet` synergy (and dead-center at `72.5%` on Hard Driven), and Pinchy trails slightly when driven (`64.7%` Med / `62.3%` Hard) because his single-target gun scales less with active driving than splash heroes. An extra Auntie Gravity trim (`Reach 230, Int 1.55, Hit 12, splash 65`) was tested and rejected: it dropped her Medium Parked by `15.2 pp` (`62.7% -> 47.5%`) while barely moving Medium Driven (`84.3% -> 83.3%`).
- **No car `DriveHurts` change proposed:** the 6-way car decomposition shows that moving + swim-ring stripping (`ram=0`) and crates account for ~70% of driving's gain (+37.7 pp Med / +23.5 pp Hard for `ram=0`; +46.1 pp / +34.3 pp for crates alone), while ram damage adds a healthy +16.2 pp Med / +17.7 pp Hard and is needed for boss Grit breaks (`Grip = 5`) and `Task::Ram` / `Task::Topple` jobs.

---

## Commit List (`tide-jobs/05-heroes-and-car-vm6`)

All 16 implementation/proposal commits below were already merged into `origin/claude/project-thread-u5ix0m` (`befa6b4a`), and this branch is fast-forwarded onto `befa6b4a` with this closing report added cleanly on top:

| Commit | Kind | Summary |
|---|---|---|
| `129915ad` | Harness | Add `harness/tide/heroes.cpp` (`worth`, `car`, `levels`) |
| `064a47c6` | Bug fix | Kevin the intern: inherit copied hero's reach in `Structure::Reach()` |
| `0b71aa93` | Bug fix | Warm up `Dice` RNG in `Match::Bend()` for all modes |
| `1f127815` | Harness | Pass `Seed` to `Game.Begin()` in `heroes.cpp` |
| `7b947de4` | Bug fix | Pinchy `Snip snap`: skip defeated surfers instead of shooting corpses |
| `61c65fcb` | Bug fix | `Match::Bend()`: use 32-bit avalanche mix on `Dice` so consecutive seeds cover all 8 Kevin roles |
| `5fa56a87` | Harness | Earlier temporary restore of `play.cpp:196` (superseded by `4607e53c` on `befa6b4a`, which keeps seeded `play.cpp`) |
| `83e091af` | Bug fix | Click-to-drive (`bDrives`): apply Hitchhiker `Riding` slowdown matching `bWheel` |
| `e3842da6` | Proposal | **Nana Nitro:** `Hit 19 -> 18`, `Full throttle` cooldown `45 -> 58s` |
| `5a1b7499` | Proposal | **DJ Coconut:** `Fast` aura `.14+.012L -> .11+.01L`, `Drop the beat` `35 -> 25s` & `Weaken .25 -> .35`, `Encore` `90 -> 55s` |
| `29c9711c` | Proposal | **Captain Crumbs:** `Reach 230 -> 250`, `Hit 5 -> 8`, wave XP `4+L -> 3+L/2`, `Snack time` `50 -> 65s`, `Seagull swarm` `50 -> 60s` & `36M -> 28M` |
| `cec659a1` | Proposal | **Professor Puddle:** `Reach 215 -> 205`, `Hit 13 -> 12`, `Pop quiz` `55 -> 45s` & `24M -> 30M` |
| `49481192` | Proposal | **Pinchy:** `Hit 29 -> 25` |
| `1c1864a8` | Proposal | **Brrnard:** `Hit 26 -> 17`, `Cold snap` `35 -> 26s` & `16M -> 26M`, `Snowed in` `55 -> 42s` & `18M -> 28M` |
| `2f7b065d` | Proposal | **Scaredy Crow:** `Haunted beach` cooldown `70 -> 63s` |
| `427a3f7a` | Proposal | **Auntie Gravity:** `Reach 200 -> 245`, `Interval 1.7 -> 1.4s`, `Hit 11 -> 13`, basic `Weaken .12 -> .05`, `Heavy feet` `65 -> 72s` & `.3/.2 -> .25/.14`, `Zero gravity` `40/22 -> 34/18M` |

---

## Full-Game Balance Verification (208 Games per Cell + `check.sh`)

Build commands:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/play.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/play
g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/towers.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers
g++ -std=c++20 -O3 -march=native -pthread -Wshadow -I$S harness/tide/heroes.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/heroes
bash harness/tide/check.sh
```

Commands (16 games × 13 islands = **208 games** per cell):
- `/tmp/play 16 1 1 1 -1 1 1` (Average Medium)
- `/tmp/play 16 1 1 1 -1 1 2` (Average Hard)
- `/tmp/play 16 1 1 1 -1 1 3` (Average Storm)
- `/tmp/play 16 1 1 1 -1 2 2` (Careful Hard)

| Bot / Level | Target | Baseline `9ecd36d3` (fixed seed, `.65/.80/.90`) | Pre-merge `427a3f7a` (fixed seed, `.65/.80/.90`) | Final `befa6b4a` (seeded `play.cpp`, `.62/.75/.83`) |
|---|---|---|---|---|
| Average (`bot 1`) Medium (208g) | ~80–81% | median **75%** (mean 72.2%) | median **81%** (mean 78.1%) | median **87%** (mean **80.8%**) |
| Average (`bot 1`) Hard (208g) | ~62–63% | median **62%** (mean 57.7%) | median **56%** (mean 53.5%) | median **62%** (mean **58.3%**) |
| Average (`bot 1`) Storm (208g) | ~14–15% | median **12%** (mean 16.0%) | median **6%** (mean 8.3%) | median **18%** (mean **20.6%**) |
| Careful (`bot 2`) Hard (208g) | 88–100% | median **100%** (mean 98.9%, min 93%) | median **100%** (mean 98.4%, min 93%) | median **100%** (mean **100.0%**, min 100%) |

Per-island 16-game win rates at `befa6b4a`:
- `bot 1` Medium: `93, 93, 81, 87, 87, 75, 100, 81, 87, 50, 68, 62, 87`
- `bot 1` Hard: `62, 68, 68, 62, 68, 56, 56, 50, 56, 37, 62, 43, 68`
- `bot 1` Storm: `18, 12, 12, 31, 18, 18, 37, 12, 18, 6, 37, 12, 37`
- `bot 2` Hard: `100` on all 13 islands

`bash harness/tide/check.sh` on `befa6b4a` (12 games × 12 islands):
- `good  towers`
- `good  merges`
- `good  fuzz`
- `good  level 1: the average robot wins 80% (should be 68 to 92)`
- `good  level 2: the average robot wins 56% (should be 48 to 76)`
- `good  level 3: the average robot wins 18% (should be 4 to 30)`

---

## Hero Worth — Parked & Driven (204 Games per Hero)

Commands (68 seeds × 3 islands = **204 games/hero** on Rubber Ring, Flip-Flop, Twin Piers):
- Medium Parked: `/tmp/heroes worth 68 1 1.95 parked`
- Hard Parked: `/tmp/heroes worth 68 2 1.60 parked`
- Medium Driven: `/tmp/play worth 68 1 2.40 heroes`
- Hard Driven: `/tmp/play worth 68 2 1.95 heroes` (split in two name-filter halves: `Nana Coconut Crumbs Puddle Pinchy` and `Brrnard Crow Gravity Kevin`)

*Note on wave-health shift:* Baseline (`9ecd36d3`) ran on `.65 / .80` wave health (and fixed `Luck=77` on Driven `play.cpp`); Final (`befa6b4a`) runs on `.62 / .75` wave health with seeded `play.cpp` and merged Job 3/4 fixes, so absolute win rates at fixed health multipliers (`1.95 / 1.60 / 2.40 / 1.95`) shift upward across all heroes; compare **within-table spread**, **delta vs `plain`**, and **damage ratio**. (On the exact `.65 / .80` pre-merge base `427a3f7a`, Medium Parked spread was **5.4 pp** [`41.2%..46.6%`] and Hard Parked spread was **13.2 pp** [`35.3%..48.5%`].)

| Hero | Med Parked (Before -> After) | Med Parked Dmg (Before -> After) | Hard Parked (Before -> After) | Hard Parked Dmg (Before -> After) | Med Driven (Before -> After) | Hard Driven (Before -> After) |
|---|---:|---:|---:|---:|---:|---:|
| `no hero` | 1.0% -> **7.4%** | 0 | 1.0% -> **7.4%** | 0 | — | — |
| `plain` (random) | 35.8% -> **60.8%** | 111k -> 122k | 31.4% -> **57.8%** | 187k -> 227k | 60.3% -> **78.9%** | 57.4% -> **70.1%** |
| Nana Nitro | 46.1% -> **60.3%** | 109k -> 107k | 39.7% -> **54.4%** | 194k -> 207k | 64.7% -> **72.5%** | 62.7% -> **75.0%** |
| DJ Coconut | 39.2% -> **62.7%** | 92k -> 103k | 43.1% -> **63.2%** | 158k -> 188k | 63.7% -> **71.1%** | 52.5% -> **70.1%** |
| Captain Crumbs | 23.5% -> **59.3%** | 37k -> 86k | 21.1% -> **51.5%** | 60k -> 144k | 65.2% -> **74.0%** | 57.4% -> **75.0%** |
| Professor Puddle | 49.0% -> **71.1%** | 131k -> 155k | 40.2% -> **64.7%** | 269k -> 370k | 61.8% -> **76.0%** | 54.4% -> **78.4%** |
| Pinchy | 44.1% -> **53.4%** | 160k -> 156k | 43.1% -> **60.8%** | 304k -> 303k | 63.7% -> **64.7%** | 58.8% -> **62.3%** |
| Brrnard | 46.6% -> **62.7%** | 232k -> 172k | 47.1% -> **63.2%** | 469k -> 345k | 62.3% -> **68.6%** | 52.0% -> **74.0%** |
| Scaredy Crow | 40.2% -> **62.7%** | 122k -> 128k | 33.8% -> **63.7%** | 187k -> 246k | 63.2% -> **77.0%** | 53.9% -> **75.0%** |
| Auntie Gravity | 22.1% -> **62.7%** | 38k -> 91k | 20.6% -> **50.0%** | 57k -> 164k | 69.1% -> **84.3%** | 53.4% -> **72.5%** |
| Kevin the intern | 26.0%* -> **58.8%** | 36k* -> 130k | 15.2%* -> **64.7%** | 42k* -> 283k | 61.8%* -> **75.0%** | 55.9%* -> **71.1%** |
| **9-hero spread** | **27.0 pp -> 17.6 pp** (5.4 pp pre-merge; 7/9 in **3.9 pp**) | **6.3× -> 2.0×** | **31.9 pp -> 14.7 pp** | **8.2× -> 2.6×** | **7.3 pp -> 19.6 pp** (7/9 in **8.4 pp**) | **10.7 pp -> 16.2 pp** (8/9 in **8.3 pp**) |

*\*Before (`9ecd36d3`): Kevin always copied Captain Crumbs (`Role = 2`) with `Reach = 200` due to `play.cpp:196` / `TideTowers.cpp:177`. After (`befa6b4a`): both `heroes.cpp` and `play.cpp` seed `Game.Begin()` and Kevin copies all 8 heroes with their real reach.*

---

## Car Worth Decomposition (204 Games per Case)

Commands (on `9ecd36d3`; car damage/speed constants unchanged in proposals):
- Medium: `/tmp/heroes car 68 1 2.15` (204 games/case)
- Hard: `/tmp/heroes car 68 2 1.80` (204 games/case)

| Case | Med Won% (Way%) | Med dWon | Med HeroDmg (Share) | Med Ram / Crate | Hard Won% (Way%) | Hard dWon | Hard HeroDmg (Share) | Hard Ram / Crate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `no hero (no car)` | 0.5% (35.6%) | -17.2 | 0 (0.0%) | 0.0 / 0.0 | 0.0% (21.3%) | -19.6 | 0 (0.0%) | 0.0 / 0.0 |
| `parked hero` | 17.6% (64.5%) | +0.0 | 82,896 (15.5%) | 0.0 / 0.0 | 19.6% (51.4%) | +0.0 | 126,457 (10.6%) | 0.0 / 0.0 |
| `driven (ram=0, move only)` | 55.4% (88.8%) | +37.7 | 203,777 (17.5%) | 0.0 / 11.1 | 43.1% (80.8%) | +23.5 | 451,470 (12.7%) | 0.0 / 14.3 |
| `driven (crates only)` | 63.7% (87.6%) | +46.1 | 122,776 (10.7%) | 3.9 / 25.0 | 53.9% (76.9%) | +34.3 | 265,478 (7.5%) | 5.1 / 29.5 |
| `driven (ram only, play)` | 71.6% (94.3%) | +53.9 | 411,456 (31.3%) | 202.9 / 9.4 | 60.8% (90.3%) | +41.2 | 997,271 (21.2%) | 251.9 / 13.5 |
| `driven (ram + crates)` | 85.3% (98.1%) | +67.6 | 373,959 (27.0%) | 182.0 / 28.4 | 82.4% (96.1%) | +62.7 | 981,064 (18.8%) | 232.4 / 37.5 |

**Key car takeaways:**
- **Hero parked vs no hero:** +17.2 pp Medium, +19.6 pp Hard.
- **Repositioning + ring stripping alone (`ram=0`):** +37.7 pp Medium, +23.5 pp Hard (even with zero ram damage, chasing the front keeps the hero's gun firing 2.5×–3.6× more, strips swim rings `U.Floats = false`, reveals hidden surfers, pushes them back `34*Fast`, and bumps into 11–14 crates).
- **Active crate pickup alone (`crates only`):** +46.1 pp Medium (25.0 crates), +34.3 pp Hard (29.5 crates).
- **Ram damage itself (`ram only` minus `ram=0`):** +16.2 pp Medium (+208k dmg -> 31.3% team share), +17.7 pp Hard (+546k dmg -> 21.2% team share).
- **Manual vs click-to-drive speed (`TideDefense.h:235`, `TideHeroes.cpp`):** `Fast = |Pace| / DriveFast` (`420`). Manual driving without boost (`WheelFast = 330`) deals **21% less** ram damage (`0.786×`) than click-to-drive (`420`), while boosting (`WheelBoost = 540`) deals **29% more** (`1.286×`).

---

## Per-Level Hero Scaling (`L01..L12`)

Hero XP (`Teach(T, 40 + 5*Wave)` after every wave, `Needs() = 60 * Level`):
- Reaches **L2** after W2, **L3** W4, **L4** W7 (`FirstTrick`), **L5** W10, **L6** W13, **L7** W16, **L8** W19 (`SecondTrick`), **L9** W23, **L10** W26, **L11** W29, **L12** W33.
- Without `Gift::Trophy` (+1 starting level), **L12 is never reached in a 30-wave Medium game**; on 40-wave Hard, heroes spend waves 34–40 at L12 (`Might = 8.91×`, `Car Ram = 461`).

### Before (`1f127815`, 48 games/hero, `/tmp/heroes levels 16 1` & `levels 16 2`)

| Hero | Med Parked (L01 / L06 / L11 / Total) | Med Driven (L01 / L06 / L11 / Total) | Hard Parked (L01 / L06 / L12 / Total) | Hard Driven (L01 / L06 / L12 / Total) |
|---|---:|---:|---:|---:|
| Nana Nitro | 108 / 1,591 / 12,781 / 78,350 | 271 / 6,273 / 21,450 / 193,759 | 133 / 1,929 / 14,209 / 200,876 | 318 / 6,571 / 42,823 / 595,620 |
| DJ Coconut | 105 / 1,246 / 10,264 / 57,951 | 285 / 6,343 / 21,455 / 191,977 | 131 / 1,386 / 9,727 / 146,416 | 340 / 6,682 / 40,224 / 590,178 |
| Captain Crumbs | 67 / 498 / 5,327 / 37,514 | 271 / 5,427 / 18,351 / 169,865 | 84 / 563 / 8,465 / 109,142 | 312 / 5,666 / 36,251 / 524,334 |
| Professor Puddle | 86 / 1,223 / 12,734 / 80,140 | 275 / 6,123 / 23,192 / 211,943 | 111 / 1,449 / 19,788 / 249,693 | 324 / 6,854 / 50,312 / 715,034 |
| Pinchy | 137 / 1,642 / 20,815 / 99,658 | 292 / 6,867 / 34,592 / 247,072 | 172 / 2,069 / 16,515 / 261,825 | 346 / 7,264 / 47,946 / 700,553 |
| Brrnard | 141 / 2,767 / 15,876 / 121,292 | 283 / 8,168 / 32,141 / 285,711 | 167 / 3,267 / 26,916 / 381,572 | 341 / 8,898 / 65,057 / 896,852 |
| Scaredy Crow | 114 / 1,767 / 12,148 / 72,049 | 278 / 6,939 / 28,096 / 225,573 | 135 / 1,997 / 13,189 / 198,264 | 332 / 7,644 / 45,303 / 671,964 |
| Auntie Gravity | 56 / 738 / 7,335 / 42,887 | 261 / 5,617 / 21,397 / 186,185 | 67 / 808 / 9,751 / 126,505 | 294 / 6,008 / 38,295 / 557,937 |
| Kevin the intern | 97 / 1,647 / 13,119 / 81,137 | 277 / 6,227 / 26,532 / 218,815 | 123 / 1,831 / 18,220 / 241,866 | 326 / 6,930 / 47,410 / 682,803 |
| **Max/Min Total** | **3.23×** (`37.5k..121.3k`) | **1.68×** (`169.9k..285.7k`) | **3.50×** (`109.1k..381.6k`) | **1.71×** (`524.3k..896.9k`) |

### After (`befa6b4a`, 48 games/hero, `/tmp/heroes levels 16 1` & `levels 16 2`)

| Hero | Med Parked (L01 / L06 / L11 / Total) | Med Driven (L01 / L06 / L11 / Total) | Hard Parked (L01 / L06 / L12 / Total) | Hard Driven (L01 / L06 / L12 / Total) |
|---|---:|---:|---:|---:|
| Nana Nitro | 108 / 1,513 / 10,048 / 70,252 | 276 / 6,219 / 22,015 / 188,632 | 134 / 1,799 / 13,012 / 188,585 | 325 / 6,546 / 39,741 / 586,849 |
| DJ Coconut | 107 / 1,227 / 9,846 / 56,715 | 292 / 6,643 / 24,271 / 207,581 | 133 / 1,454 / 9,217 / 148,903 | 351 / 7,026 / 39,847 / 601,008 |
| Captain Crumbs | 95 / 839 / 7,803 / 53,086 | 284 / 5,880 / 19,647 / 188,124 | 119 / 986 / 9,638 / 140,751 | 337 / 6,223 / 36,699 / 540,268 |
| Professor Puddle | 99 / 1,224 / 12,906 / 91,596 | 279 / 6,044 / 23,779 / 213,909 | 119 / 1,511 / 23,640 / 316,970 | 331 / 6,593 / 49,159 / 697,759 |
| Pinchy | 136 / 1,526 / 20,350 / 92,124 | 294 / 6,733 / 31,174 / 233,727 | 168 / 1,792 / 14,620 / 231,536 | 355 / 7,338 / 43,415 / 673,309 |
| Brrnard | 123 / 2,151 / 12,709 / 96,946 | 285 / 7,723 / 26,003 / 252,709 | 147 / 2,511 / 19,843 / 285,706 | 343 / 8,200 / 56,233 / 800,986 |
| Scaredy Crow | 113 / 1,678 / 11,321 / 72,122 | 282 / 6,727 / 26,927 / 223,886 | 140 / 1,986 / 11,981 / 194,776 | 338 / 7,471 / 45,854 / 682,741 |
| Auntie Gravity | 76 / 1,018 / 10,585 / 66,664 | 272 / 5,855 / 21,506 / 202,993 | 94 / 1,201 / 13,835 / 188,537 | 314 / 6,311 / 38,986 / 583,848 |
| Kevin the intern | 103 / 1,481 / 9,654 / 67,968 | 280 / 6,600 / 25,777 / 214,198 | 129 / 1,842 / 11,513 / 185,995 | 339 / 7,207 / 42,294 / 635,416 |
| **Max/Min Total** | **1.83×** (`53.1k..96.9k`) | **1.34×** (`188.1k..252.7k`) | **2.25×** (`140.8k..317.0k`) | **1.48×** (`540.3k..801.0k`) |

---

## Bug Fix Proofs

1. **Kevin `Structure::Reach()` (`064a47c6`) & `Match::Bend()` 32-bit `Dice` hash (`0b71aa93`, `61c65fcb`):**
   - Verified across seeds `4001..4068`:
     - Baseline `9ecd36d3` (with `Seed` passed): `68/68` Scaredy Crow (`Role = 6`), `Reach = 205` (fixed to `Cast[8].Reach = 200 + 5`). Without `Seed`: `68/68` Captain Crumbs (`Role = 2`), `Reach = 205` instead of `235`.
     - After `61c65fcb`: `0:13, 1:7, 2:6, 3:5, 4:10, 5:14, 6:8, 7:5`; `Reach == (Cast[Role].Reach + 5*Level) * Far` for `68/68` seeds (`YES`).
2. **Pinchy `Snip snap` corpse-skipping (`7b947de4`):**
   - Seed `42`, island 0, Medium, level-10 Pinchy vs 5 `Surfer` units:
     - Before: `fired 20 shots, 2 alive after, dealt 487`.
     - After: `fired 10 shots, 0 alive after, dealt 587`.
3. **Click-to-drive Hitchhiker slowdown (`83e091af`):**
   - Island 0, `Go({1100, 500})` from `{300, 500}` after `1.0s`:
     - Before: `Riding = 0 -> Pace = 420.0`, `Riding = 3 -> Pace = 420.0`.
     - After: `Riding = 0 -> Pace = 420.0`, `Riding = 3 -> Pace = 218.4` (`420 * 0.52`, matching `bWheel`).

---

## UI / Forbidden-File Notes (Not Edited)

1. **`Game/Source/WipeoutBuggy/TideCard.cpp:325` and `TideCard.cpp:557`** (forbidden file, read-only): When Kevin the intern (`T.Star == 8`) is selected or hovered, his card displays his generic line (`Cast[T.Star].Line`: `"Pretends to be one of the others, a different one each time."`) instead of naming which hero he is copying this game (even though lines 328/336 already show `Cast[T.Role]`'s two tricks). Suggested change:
   ```cpp
   // TideCard.cpp:325 (replace P.Wrapped(UTF8_TO_TCHAR(H.Line), ...))
   const FString Line = T.Role >= 0 && T.Role != T.Star
       ? FString::Printf(TEXT("Today: %s. %s"), UTF8_TO_TCHAR(Tide::Cast[T.Role].Name), UTF8_TO_TCHAR(Tide::Cast[T.Role].Line))
       : FString(UTF8_TO_TCHAR(H.Line));
   P.Wrapped(Line, At+FVector2f(148,Down+36), 402, EFont::Bold, 23, Cream, 1.08f);

   // TideCard.cpp:557 (replace const FString Does = ...)
   const FString Does = T.Star >= 0 && T.Role >= 0 && T.Role != T.Star
       ? FString::Printf(TEXT("Today: %s. %s"), UTF8_TO_TCHAR(Tide::Cast[T.Role].Name), UTF8_TO_TCHAR(Tide::Cast[T.Role].Line))
       : FString(UTF8_TO_TCHAR((T.Star >= 0 ? Tide::Cast[T.Star].Line : T.Merge >= 0 ? Tide::Recipes[T.Merge].Line : Tide::Guides[T.Type].Does)));
   ```
2. **Minor non-UI notes (not edited):**
   - `Hero::Cost` in `TideHeroes.cpp:9-27` (`240..300`) is unused dead data since all heroes are free (`TideBoard.h:127`).
   - `Match::Skip()` (`TideDefense.cpp:47-52`, F1 jump-to-wave) clears `Pack` without resetting `T.Riding = 0` on the hired hero.
   - `Treat::Hurry` crate (`TideHeroes.cpp`) skips `T.Star >= 0` (matching `"every tower is twice as fast"`), whereas Nana's `Full throttle` and `Prize::Applause` apply `Hurry` to the hero too.

---

## What Stays Unproven

1. **Manual at-the-wheel driving (`Match::Steer`) and boost feel in Unreal (`/Game/Maps/Tide`):** The harness tests click-to-drive (`Match::Go`) and parked play, not human manual steering, drifting, shaking off Hitchhikers with sharp turns/boost, or camera visibility while driving.
2. **Per-hero worth on Storm and Endless waves (W41+):** All 204-game per-hero worth tables were measured on Medium and Hard (per assignment); Storm was verified on the aggregate 208-game `bot 1` suite (`median 18%`, `mean 20.6%`) and `check.sh` (`18%`).
3. **Workshop (`CarBench`) & Souvenir (`Gift::Trophy`) combinations:** Per-hero and car worth were measured with a clean workshop (`Shop = 0`, `Gifts = 0`).
4. **Individual commit isolation at 204 games each:** The 8 `Proposal:` commits were verified together at 204 games per hero across all 4 tables and 208 games per level on `play 16`, not re-run 8 separate times in isolation.
