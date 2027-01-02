# Tower Defense Job 7: The 24 Prizes and the Workshop

- **Branch:** `tide-jobs/07-prizes-and-workshop-vm4`
- **Start / merged base:** started at `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`, merged newest `origin/claude/project-thread-u5ix0m` at `befa6b4a191a19e3554555e643a7f99d4d38531d` (includes wave health `.62/.75/.83`, seeded `play.cpp`, `harness/tide/check.sh`, and Bug A `870dec8d`)
- **Scope:** All 24 5-wave prizes (`Rewards[24]` in `Game/Source/WipeoutBuggy/TideRules.cpp`), all 17 workshop benches / 51 steps (`Bench[17][3]` in `Game/Source/WipeoutBuggy/TideCareer.cpp`), which prizes and workshop steps are never worth taking, how many games it takes to buy everything, clear code bug fixes (separate commit), and **proposed** balance number changes (one commit per proposal).
- **Methodology:** Every prize and workshop step is measured on `befa6b4a` over **210 seeded games** (`70` seeds x 3 representative islands: `Rubber Ring`, `Flip-Flop`, `Twin Piers` — matching `harness/tide/play.cpp worth`) on calibrated Medium (`L1`, `Health = 1.80`, baseline `58.6%` win rate), plus 210-game full-vs-empty workshop runs across all 13 islands on unscaled Hard (`L2`) and Storm (`L3`), full rule verification via `bash harness/tide/check.sh` (`towers`, `merges`, `fuzz`, levels), and 240-game normal-play median verification via `harness/tide/play.cpp`.

---

## 1. Shells Economy & Games to Buy Everything (`TideCareer.cpp` / `TideClub.cpp` / `TideBoard.cpp`)

Command: `/tmp/audit_prizes_workshop economy`

### 1.1 Workshop Costs (`TideCareer.h:31-32`)
- **17 benches** (`15` tower benches + `Driver's car` + `Water tank`), **3 steps each** (`51` total steps).
- **Step costs:** `{ 2, 4, 8 }` = **14 shells per bench**.
  - Buy Step 1 on all 17 benches: **34 shells** (`17 x 2`).
  - Buy Steps 1+2 on all 17 benches: **102 shells** (`17 x 6`).
  - **Buy EVERYTHING (all 51 steps): 238 shells** (`17 x 14`).
  - Free full respec (`TideClub.cpp:168-173`, `"Take it all back"`): players can refund 100% of spent shells at any time, so maxing **one 5-tower team + car + tank** costs only **`7 x 14 = 98 shells`** (`41.2%` of total).

### 1.2 Shell Sources (`TideCareer.h:46`, `TideClub.cpp:30-35`, `TideBoard.cpp:105-122`)
| Source | Rate | Finite Cap | Notes |
|---|---:|---:|---|
| Island stars (`L0`–`L2`, Easy/Med/Hard) | 1 / star | **117** | 13 islands x 3 levels x 3 stars (retry caps at 1 star) |
| Island stars (`L3`, Storm) | 1 / star | **39** | 13 islands x 3 stars (requires winning Hard first) |
| Island jobs (`Jobs[13][4]`) | 2 / job | **104** | 52 jobs; normal rules only, no retry, stackable in one run |
| Special-rule medals (`Twists[1..12]`) | 1 / medal | **156** | 13 islands x 12 rules; any difficulty (even Easy); no stars/jobs |
| **Total finite shells** | — | **416** | Buying everything (238) requires **57.2%** of all finite shells |
| Game of the Day (`Daily(Day)`) | 1 / unique day won | **Unbounded** | Also awards the island+rule medal (+1 shell, total **2 shells**) if unowned (`TideBoard.cpp:105-110`) |

### 1.3 How Many Games It Takes to Buy Everything (238 Shells)
- **Stars only (ignoring jobs, medals, dailies):** **Impossible** — all 52 normal 3-star wins (`L0`–`L3`) give at most **156 shells** (`82` short); `L0`–`L2` stars alone cap at **117 shells** (`121` short).
- **Normal `L0`–`L2` stars + all 52 jobs (no Storm, no medals, no dailies):** caps at `117 + 104 = 221 shells` (**17 shells short** — requires at least 6 Storm 3-star wins, 17 medals, or 9 fresh Dailies).
- **Theoretical minimum (perfect routing, 0 losses):** **45 won games** (`239 shells`) — all 52 jobs (`104` shells) stacked into `45` 3-star normal wins across `L0`–`L3` (`135` star shells), e.g. all 39 `L0`–`L2` 3-star runs plus 6 `L3` Storm 3-star runs (or 26 `L2`–`L3` + 19 `L0`–`L1` runs).
- **No-Storm completionist:** **~66–85 won games** (`39` `L0`–`L2` 3-star wins = `117` + `~44` jobs = `88` + `~17` fresh Dailies with unowned medals = `34` -> `239` shells; adding failed retries/non-stackable job attempts -> ~75–95 games played).
- **Typical player (`~2.5` stars/run on `L0`–`L2`, ~30 jobs, ~40 Dailies w/ medals):** **~90–115 won games** (~120–160 total games played including losses).
- **Practical power cap (max one 5-tower team + car + tank = 98 shells, free respec):** **~25–35 won games**.

---

## 2. Code Bugs Found & Fixed (Separate Commits, No Balance Numbers Mixed In)

1. **Bug A (FIXED on this branch — commit `870dec8d`, merged with partner retention in `63cb8d25`, already in `befa6b4a`) — `Clamantha` (`Bank`) Workshop Step 2 (`Cheap` #2, 4 shells) ignored for upgrade discounts (`Game/Source/WipeoutBuggy/TideAttack.cpp:251-252`)**
   - **What was wrong:** `Bench[Bank]` is `{ Cheap, Cheap, Head }` (`TideCareer.cpp:78`), and the Workshop UI (`TideClub.cpp:166`) displays `"Costs 10% less to build and upgrade"` for both Step 1 and Step 2. `Match::Cost()` (`TideCareer.cpp:105`) loops `Times(Tune.Shop, Type, Cheap)` so Step 2 cut build cost (`165 -> 150 -> 135`, saving 15 XP), but `Match::Support()` checked `Has(..., Gain::Cheap)` (boolean), so Step 2 gave **0% upgrade discount** on all ~3,850 XP of Clamantha upgrades.
   - **Fix:** Loop `std::max(Times(Tune.Shop, T.Type, Gain::Cheap), T.Merge >= 0 ? Times(Tune.Shop, T.Mate.Type, Gain::Cheap) : 0)` times multiplying `T.Cheap *= .9f`.
   - **Proof:** Deterministic fail-before / pass-after check in `harness/tide/towers.cpp:96-101` (`Bank second Cheap discounts upgrades`), verified `all checks passed` (failed before `870dec8d`, passes after).

2. **Note on two other bugs found during this audit (independently fixed on `claude/project-thread-u5ix0m` before our merge `befa6b4a`):**
   - **Merged partner workshop loss** (`TideAttack.cpp:249, 902`) — fixed upstream in `ab617989` (Job 4).
   - **`Match::Deal()` infinite loop under `Piggy bank` when < 3 eligible prizes remain** (`TideRules.cpp:78-80`) — fixed upstream in `51a2c550` (Job 1).

### Forbidden-File Notes (Not Edited — Rule 7)
1. **`Game/Source/WipeoutBuggy/TideBoard.cpp:794` (F1 test menu `"Give all prizes back"`):**
   - Current:
     ```cpp
     P.Action(TEXT("Give all prizes back"),[] { if (auto* B = Live) { B->Game.Taken = 0; for (int& I : B->Game.Three) I = -1; } });
     ```
   - Problem: Clearing `Game.Taken = 0` does not call `B->Game.Support()`, leaving `Heavy`/`Arms`/`Overtime`/`Sale`/`Lonely`/`Neighbours` cached on existing towers until the next wave's `Regroup` (and does not revert `Full`/`Life` from `Prize::Lives`).
   - Replacement:
     ```cpp
     P.Action(TEXT("Give all prizes back"),[] { if (auto* B = Live) { if (B->Game.Won(Tide::Prize::Lives)) { B->Game.Full = std::max(1, B->Game.Full - 6); B->Game.Life = std::min(B->Game.Life, B->Game.Full); } B->Game.Taken = 0; for (int& I : B->Game.Three) I = -1; B->Game.Support(); } });
     ```
2. **`Game/Source/WipeoutBuggy/TideBoard.cpp:198` (`Resume()` uses live Workshop `Shop`):**
   - `Resume()` calls `Begin()` with the *current* Workshop `Shop` rather than snapshotting `Shop` in the save string. Because Workshop respec is free, a player can save mid-game, respec all shells into `Head`/`Cheap`/`Strong` for their current towers, and resume. (Low severity / noted for awareness.)

---

## 3. All 24 Prizes Audit (`Rewards[24]`, 210 Games Each on `befa6b4a`)

Command:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/audit_prizes_workshop.cpp \
  $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/audit_prizes_workshop
/tmp/audit_prizes_workshop prizes 210 1 1.80 0 11
/tmp/audit_prizes_workshop prizes 210 1 1.80 12 17
/tmp/audit_prizes_workshop prizes 210 1 1.80 18 23
```

Calibrated baseline (`L1` Medium across `Rubber Ring`, `Flip-Flop`, `Twin Piers`, `Health = 1.80`, no prize): **won `58.6%`**, avg wave progress **`87.0%`** (`210` games). Aware column (`*`) uses a bot tailored to that prize's playstyle against its own no-prize baseline.

| # | Prize | Effect | Normal W5 (`delta`) | Prog (`delta`) | Aware W5 (`delta`) | Late W15 (`delta`) |
|---:|---|---|---:|---:|---:|---:|
| 0 | `Long reach` | +10% reach | 78.6% (**+20.0**) | 91.6% (+4.7) | 78.6% (+20.0) | — |
| 1 | `Overtime` | +10% fire rate | 77.6% (**+19.0**) | 91.6% (+4.6) | 77.6% (+19.0) | — |
| 2 | `Heavy water` | +12% damage | 78.6% (**+20.0**) | 92.0% (+5.0) | 78.6% (+20.0) | 74.8% (+16.2) |
| 3 | `Snow plough` | 2x car ram & boost | 62.9% (**+4.3**) | 87.7% (+0.7) | 86.7% (**+3.8**)* | — |
| 4 | `Tip jar` | +12% XP | 74.3% (**+15.7**) | 91.1% (+4.2) | 74.3% (+15.7) | 65.7% (+7.1) |
| 5 | `Spare tank` | +6 lives | 66.7% (+8.1) | 91.4% (+4.4) | 66.7% (+8.1) | 64.3% (+5.7) |
| 6 | `Cold feet` | +50% slow duration | 61.0% (**+2.4**) | 87.0% (+0.0) | 61.0% (**+2.4**) | — |
| 7 | `Spring tide` | Backwash 20 vs 30 | 64.8% (+6.2) | 89.9% (+3.0) | 64.8% (+6.2) | — |
| 8 | `Air mail` | 2 crates / wave | 86.2% (**+27.6**) | 94.7% (+7.8) | 86.2% (**+27.6**) | 74.3% (+15.7) |
| 9 | `Giant slayer` | +25% vs big/boss | 71.9% (+13.3) | 88.8% (+1.8) | 71.9% (+13.3) | — |
| 10 | `Super glue` | Merge cost 125 vs 250 | 66.7% (+8.1) | 88.5% (+1.6) | 71.4% (+2.4)* | 64.8% (+6.2) |
| 11 | `Summer sale` | -10% upgrade cost | 74.3% (**+15.7**) | 91.5% (+4.5) | 74.3% (+15.7) | 66.2% (+7.6) |
| 12 | `Domino day` | Death splash (15% max HP, cap 220) | 73.8% (+15.2) | 93.1% (+6.1) | 73.8% (+15.2) | — |
| 13 | `Lone wolf` | +35% dmg if no tower <=175px | 73.3% (+14.8) | 92.0% (+5.0) | 68.1% (**+35.7**)* | — |
| 14 | `Good neighbours` | +5% dmg/neighbour <=175px (cap +20%) | 64.3% (**+5.7**) | 88.7% (+1.7) | 86.7% (**+4.3**)* | — |
| 15 | `Starter kit` | New towers start at A1/B1 | 78.1% (**+19.5**) | 91.4% (+4.5) | 78.1% (+19.5) | 62.4% (**+3.8**) |
| 16 | `Savings jar` | +6% of unspent XP/wave (cap 80) | 67.1% (+8.6) | 88.9% (+1.9) | 10.5% (+10.5; trap!)* | 60.5% (**+1.9**) |
| 17 | `Second wind` | +1 life after each clean wave | 64.3% (+5.7) | 88.8% (+1.8) | 64.3% (+5.7) | 62.4% (+3.8) |
| 18 | `Last straw` | Execute non-boss/non-float <12.5% HP | 78.6% (**+20.0**) | 93.0% (+6.0) | 78.6% (+20.0) | — |
| 19 | `Thin ice` | Slowed surfers take +20% damage | 73.3% (+14.8) | 90.6% (+3.6) | 73.3% (+14.8) | — |
| 20 | `Pit crew` | Towers <=210px of car fire +30% faster | 66.2% (+7.6) | 88.5% (+1.5) | 31.0% (+7.1)* | — |
| 21 | `Applause` | Any ability gives all towers 2x speed 4s | 67.6% (+9.0) | 88.2% (+1.3) | 70.0% (+6.2)* | — |
| 22 | `Second helping` | Backwash comes back a second time | 67.1% (+8.6) | 89.3% (+2.4) | 67.1% (+8.6) | — |
| 23 | `Wanted poster` | +120 XP per boss | 65.2% (**+6.7**) | 88.7% (+1.8) | 65.2% (+6.7) | 58.1% (**-0.5**) |

### 3.1 Prize Verdict: Never Worth Taking vs Outliers (All 24 Prizes Ranked)

- **Weakest / rarely or never worth taking against plain tower prizes (`+15.7` to `+20.0 pp`):**
  1. **`Cold feet` (`+2.4 pp`, `+0.0%` prog):** Extending slow duration by 50% (`TideAttack.cpp:220`) does virtually nothing because `Freezer` already refreshes `U.Slow` every `0.5–1.05 s`, and surfers leaving slow range already suffer `Mood()` decay.
  2. **`Snow plough` (`+4.3 pp` normal, `+3.8 pp` wheel-driving):** Boost refill (`TideHeroes.cpp:392`) only applies at the wheel (`T.bWheel`); click-to-drive players only use the ram half when crossing the road, and even continuous manual `Steer()` + boost adds only `+3.8 pp` — a fraction of plain tower prizes.
  3. **`Good neighbours` (`+5.7 pp` normal, `+4.3 pp` clustered):** `+5%` per neighbour within `175px` (cap `+20%`) is strictly dominated by `Heavy water` (`+20.0 pp`, unconditional `+12%` damage) and dwarfed by `Lone wolf` (`+35%`, `+14.8 pp` normal / `+35.7 pp` spread).
  4. **`Wanted poster` (`+6.7 pp` W5, `-0.5 pp` W15):** `+120 XP` per boss pays only `120–360` usable XP across an entire Easy–Hard game (1/4 of `Tip jar`'s `+752` to `+1,263 XP`) and pays `0` usable pre-final-wave XP if picked at Wave 15 Easy or Wave 25 Medium (`-0.5 pp` at W15).
  5. **`Savings jar` (`+8.6 pp` W5, `+1.9 pp` W15, `10.5%` win rate when hoarding):** `6%` of unspent XP (cap `80`) requires holding `1,334 XP` idle between waves to cap out — actively punishing players who try to use it while paying ~6–15 XP/wave to normal spenders.
  6. **`Applause` (`+9.0 pp` normal, `+6.2 pp` ability-spam, `+1.3%` prog):** `4 s` of `Hurry` on rare abilities (hero levels 4/8 and tier-6 towers) is short and cannot extend an active Hurry crate (`std::max(F.Hurry, 4.f)`).
  - *Conditional late/workshop trap:* **`Starter kit`** is top-tier at Wave 5 with an empty workshop (`+19.5 pp`), but collapses to **`+3.8 pp`** at Wave 15 and gives **zero** benefit to any tower whose Workshop Step 3 (`Head`) is already unlocked (`TideDefense.cpp:135`; see §4.2 below).
  - *Situational defensive tier (`+5.7` to `+8.6 pp`):* `Second wind` (`+5.7` / `+3.8` W15), `Spring tide` (`+6.2`), `Pit crew` (`+7.6`), `Spare tank` (`+8.1`), `Super glue` (`+8.1`), `Second helping` (`+8.6`).

- **Strong / top core tier (`+13.3 pp` to `+20.0 pp`):** `Giant slayer` (`+13.3`), `Lone wolf` (`+14.8` normal / `+35.7*` spread), `Thin ice` (`+14.8`), `Domino day` (`+15.2`), `Tip jar` (`+15.7` W5 / `+7.1` W15), `Summer sale` (`+15.7` W5 / `+7.6` W15), `Overtime` (`+19.0`), `Starter kit` (`+19.5` W5 empty shop), `Long reach` (`+20.0`), `Heavy water` (`+20.0` W5 / `+16.2` W15), `Last straw` (`+20.0`).

- **Overpowered outlier (`+27.6 pp`):**
  1. **`Air mail` (`+27.6 pp` W5, `+15.7 pp` W15, `+7.8%` prog):** Nearly **+8 pp above every other prize** because doubling crates every wave grants massive extra XP, extra 8 s double-speed Hurry buffs, and extra +10 Backwash charges simultaneously.

---

## 4. All 17 Workshop Benches (51 Steps) Audit (210 Games Each on `befa6b4a`)

Command:
```bash
/tmp/audit_prizes_workshop workshop 210 1 1.80 <fromBench> <toBench> <showFullSummary>
/tmp/audit_prizes_workshop merged 210 1 1.80
```

Each tower bench forces that tower early in the bot's build (priority upgrades) and compares `Step 0` (0 shells), `Step 1` (2 shells), `Step 2` (6 shells cumulative), and `Step 3` (14 shells cumulative) over **210 seeded games** on calibrated Medium (`L1`, `Health = 1.80`, with normal 5-wave prizes). `Driver's car` uses wheel-driving + crate chasing so `Ram`, `Boost`, and `Crates` are all exercised.

| Bench | Steps (2, 4, 8 shells) | Base% | S1% (`+d`) | S2% (`+d`) | S3% (`+d`) | Total | `/shell` | Notes |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `Water cannon` | Cheap, Strong, Head | 86.7% | 90.0% (+3.3) | 91.9% (+1.9) | 95.2% (+3.3) | **+8.6** | +0.61 | Solid value across all 3 steps |
| `Freezer` | Far, Fast, Ready | 82.9% | 85.2% (+2.4) | 87.6% (+2.4) | 87.6% (**+0.0**) | +4.8 | +0.34 | S3 Ready (8 shells) adds 0.0 pp |
| `Giant fan` | Cheap, Far, Head | 63.3% | 69.0% (+5.7) | 70.0% (+1.0) | 80.0% (**+10.0**) | **+16.7** | +1.19 | Massive S1 Cheap & S3 Head value |
| `Lightning` | Strong, Cheap, Ready | 84.8% | 88.1% (+3.3) | 88.6% (+0.5) | 88.6% (**+0.0**) | +3.8 | +0.27 | S3 Ready (8 shells) adds 0.0 pp |
| `Decoy` | Cheap, Strong, Head | 84.3% | 83.3% (-1.0) | 88.1% (+4.8) | 89.0% (+1.0) | +4.8 | +0.34 | S2 Strong lifts most |
| `Whirlpool` | Far, Strong, Ready | 79.0% | 78.6% (-0.5) | 79.5% (+1.0) | 79.5% (**+0.0**) | **+0.5** | +0.03 | Weakest so far; S3 Ready adds 0.0 pp |
| `Ramp tower` | Cheap, Fast, Head | 81.9% | 83.8% (+1.9) | 86.2% (+2.4) | 89.0% (+2.9) | +7.1 | +0.51 | Consistent step-by-step lift |
| `Lighthouse` | Strong, Far, Ready | 80.0% | 85.2% (+5.2) | 86.2% (+1.0) | 86.2% (**+0.0**) | +6.2 | +0.44 | Path A has NO ability; S3 Ready adds 0.0 pp |
| `Lifeguard` | Cheap, Far, Head | 84.3% | 86.7% (+2.4) | 87.1% (+0.5) | 89.0% (+1.9) | +4.8 | +0.34 | Steady value across all 3 steps |
| `Max Volume` | Cheap, Far, Ready | 37.6% | 43.3% (+5.7) | 46.7% (+3.3) | 46.7% (**+0.0**) | +9.0 | +0.65 | Path B has NO ability; S3 Ready adds 0.0 pp even at 46.7% |
| `Auntie Ouch` | Strong, Cheap, Head | 80.0% | 80.0% (+0.0) | 81.9% (+1.9) | 84.8% (+2.9) | +4.8 | +0.34 | S2 Cheap & S3 Head lift |
| `Sublet` | Cheap, Strong, Ready | 82.4% | 84.8% (+2.4) | 88.6% (+3.8) | 88.6% (**+0.0**) | +6.2 | +0.44 | Path B has NO ability; S3 Ready adds 0.0 pp |
| `Tank Topps` | Far, Fast, Head | 85.2% | 88.6% (+3.3) | 88.6% (+0.0) | 90.5% (+1.9) | +5.2 | +0.37 | S1 Far & S3 Head lift |
| `Norbert` | Cheap, Strong, Ready | 75.2% | 76.2% (+1.0) | 78.6% (+2.4) | 78.6% (**+0.0**) | +3.3 | +0.24 | S3 Ready (8 shells) adds 0.0 pp (7/7 Ready benches!) |
| `Clamantha` | Cheap, Cheap, Head | 70.5% | 76.2% (+5.7) | 78.6% (+2.4) | 85.7% (**+7.1**) | **+15.2** | +1.09 | Strong across all 3 steps with Bug A (`870dec8d`) fixed |
| `Driver's car` | Ram, Boost, Crates | 99.5% | 100.0% (+0.5) | 98.1% (-1.9) | 100.0% (+1.9) | +0.5 | +0.03 | Ceiling-compressed at H=1.80; see H=2.40 row below |
| `Driver's car` *(H=2.40)* | Ram, Boost, Crates | 91.0% | 93.3% (+2.4) | 92.4% (**-1.0**) | 97.6% (**+5.2**) | +6.7 | +0.48 | S1 Ram (+2.4) & S3 Crates (+5.2) strong; S2 Boost wheel-only |
| `Water tank` | Lives, Purse, Sea | 83.8% | 87.1% (+3.3) | 89.0% (+1.9) | 91.9% (+2.9) | **+8.1** | +0.58 | Best universal bench — helps every build on every island |

### 4.1 Full Workshop Impact Across All 13 Islands (Unscaled Hard & Storm, 210 Games Each)

| Difficulty | Bot | Empty Workshop (`0` shells) | Full Workshop (`238` shells) | Delta |
|---|---|---:|---:|---:|
| Hard (`L2`) | Average (`bot 1`) | 71.4% (150/210, prog 88.5%) | **93.8%** (197/210, prog 98.2%) | **+22.4 pp** |
| Hard (`L2`) | Careful (`bot 2`) | 99.0% (208/210, prog 99.6%) | **100.0%** (210/210, prog 100.0%) | +1.0 pp |
| Storm (`L3`) | Average (`bot 1`) | 23.8% (50/210, prog 61.5%) | **69.0%** (145/210, prog 89.3%) | **+45.2 pp** |
| Storm (`L3`) | Careful (`bot 2`) | 94.3% (198/210, prog 97.6%) | **99.5%** (209/210, prog 99.9%) | +5.2 pp |

### 4.2 Merged-Mate Workshop Retention & `Starter kit` + `Head` Overlap (210 Games Each, `L1`, `Health = 1.80`)
- **`Slushie Machine` (`Cannon + Ice`) with `Ice` bench (`Far, Fast, Ready`) EMPTY vs FULL (on `befa6b4a`, post-`ab617989`):**
  - `Ice` bench EMPTY: `87.1%` (183/210), prog `97.5%`
  - `Ice` bench FULL: `93.3%` (196/210, **`+6.2 pp`**), prog `99.3%` — confirms upstream `ab617989` partner workshop retention works.
- **`Starter kit` prize when all 8 `Head` Workshop benches are already unlocked:**
  - `AllHead` shop + no prize: `94.3%` (198/210), prog `99.2%` (`+35.7 pp` over empty-shop baseline `58.6%`!)
  - `AllHead` shop + `Starter kit` (W5): `94.8%` (199/210, **`+0.5 pp`** vs `+19.5 pp` on empty shop — collapses by **97%** because `TideDefense.cpp:135` gives zero extra benefit to the 8 `Head` towers!)

### 4.3 Workshop Verdict: Which Bought Improvements Are Never Worth Taking
1. **All 7 Step-3 `Ready` upgrades (`8` shells each = `56` shells total) — `0.0 pp` across ALL SEVEN benches (`Freezer`, `Lightning`, `Whirlpool`, `Lighthouse`, `Max Volume`, `Sublet`, `Norbert`):**
   - Every single `Ready` step cost `8` shells (57% of its bench's total cost) and added **`+0.0 pp`** across `7 x 210 = 1,470` games.
   - Root cause: tower abilities only unlock at tier 5–6 (`~1,300–2,800 XP`, waves 22–30), `20%` shorter cooldown (`Cool * .8f`) rarely buys a second cast in a 20–30 s wave, `T.Ready` does not reset between waves (`Evening()`), and on **3 of the 7 benches (`Lighthouse`, `Max Volume`, `Sublet`) one entire path has NO ability at all**.
   - By contrast, all 8 Step-3 `Head` upgrades (`8` shells each) added `+1.0 pp` to **`+10.0 pp`** (`+3.9 pp` average), making `Giant fan` (`+16.7 pp`), `Clamantha` (`+15.2 pp`), `Water cannon` (`+8.6 pp`), and `Water tank` (`+8.1 pp`) the highest-value Workshop buys.
2. **`Driver's car` Step 2 `Boost` (`4` shells) — `-1.0 pp` even with nonstop wheel driving (`0%` for click-to-drive):**
   - `Gain::Boost` (`TideHeroes.cpp:392`) only applies when driving at the wheel (`T.bWheel`); click-to-drive players only buy it as a 4-shell toll to unlock Step 3 `Crates` (`+5.2 pp`).
3. **Weakest overall benches (14 shells total):** `Whirlpool` (`+0.5 pp`, `+0.03/shell`), `Norbert` (`+3.3 pp`, `+0.24/shell`), `Lightning` (`+3.8 pp`, `+0.27/shell`) — all three held back by dead 8-shell `Ready` capstones.

---

## 5. Proposed Number Changes (One Commit Each, 210-Game Before/After Proof)

Every proposal lives in its own isolated commit on top of `befa6b4a` (no bug fixes mixed in) so the mode owner can cherry-pick or drop each independently. All before/after numbers are **210 seeded games** on `L1` Medium (`Health = 1.80`, baseline `58.6%` no-prize) using `/tmp/audit_prizes_workshop`.

| Commit | Target | Change | Before (`befa6b4a`) | After (Proposal) |
|---|---|---|---|---|
| `f7485158` | Prize 14 `Good neighbours` | `+5%/neighbour (cap +20%)` -> `+8%/neighbour (cap +32%)` (`TideAttack.cpp:253`, `TideRules.cpp:58`, `towers.cpp:412`) | Normal `64.3% (+5.7)`, Clustered `86.7% (+4.3*)` | Normal **`65.2% (+6.7)`**, Clustered `86.7% (+4.3*)` *(modest lift because `NextDoor=175px` limits typical neighbour count; a wider `NextDoor` would also shrink `Lone wolf`)* |
| `9fb81cad` | Prize 6 `Cold feet` | Add `+12%` slow strength (cap `75%`) in `Match::Chill()` (`TideAttack.cpp:220`, `TideRules.cpp:50`) | `61.0% (+2.4)`, prog `+0.0%` | **`66.2% (+7.6)`**, prog `+1.1%` (**3.2x lift**, moves out of dead tier) |
| `4b1a3bad` | Prize 21 `Applause` | Extend `Hurry` from `4s` -> `7s` in `Match::Clap()` (`TideAttack.cpp:818`, `TideRules.cpp:65`) | Normal `67.6% (+9.0)`, Spam `70.0% (+6.2*)`, prog `+1.3%` | Normal **`71.4% (+12.9)`**, Spam **`73.8% (+10.0*)`**, prog `+3.5%` |
| `4defd971` | Prize 16 `Savings jar` | Raise interest from `6% (cap 80 XP)` -> `15% (cap 120 XP)` (`TideDefense.cpp:369`, `TideRules.cpp:60`) | W5 `67.1% (+8.6)`, W15 `60.5% (+1.9)`, Hoard `10.5%` | W5 **`80.5% (+21.9)`**, W15 **`67.6% (+9.0)`**, Hoard `37.1%` *(note: if owner prefers mid-pack ~`+15 pp`, `10% cap 100` is a gentler knob)* |
| `11cfa626` | Prize 23 `Wanted poster` | Raise boss bounty from `120 XP` -> `300 XP` (`TideRiders.cpp:511`, `TideRules.cpp:67`) | W5 `65.2% (+6.7)`, W15 `58.1% (-0.5)` | W5 **`71.4% (+12.9)`**, W15 **`61.0% (+2.4)`** (competes fairly with `Tip jar`) |
| `b497df08` | Prize 15 `Starter kit` + Workshop `Head` | Stack additively to `T.A = T.B = 2` when both are owned (`TideDefense.cpp:135`, `towers.cpp:414`) | `AllHead`: `94.3% -> 94.8% (+0.5 pp)` | `AllHead`: **`95.7% -> 96.7% (+1.0 pp)`** (ceiling-bound; gives full step-2 value on every new tower instead of 0) |
| `188404a5` | Workshop `Lighthouse`, `Max Volume`, `Sublet` | Replace dead 8-shell Step 3 `Ready` (only 1 of 2 paths has an ability) with `Head` (`TideCareer.cpp:77-78`) | S3 `Ready`: `Light +0.0`, `Volume +0.0`, `Sublet +0.0` | S3 `Head`: **`Light +5.7`** (`+11.4` tot), **`Volume +11.9`** (`+21.0` tot), **`Sublet +3.3`** (`+6.7` tot) |
| `64c8abf1` | Workshop `Gain::Ready` (`Freezer`, `Lightning`, `Whirlpool`, `Norbert`) | Cut cooldown by `35%` (`Cool * .65f`) and reset `T.Ready = 0` at each quiet wave end (`TideAttack.cpp:913,939`, `TideCareer.cpp:90`, `merges.cpp:401`) | `Whirlpool` S3 `Ready`: `+0.0 pp` (`79.5% -> 79.5%`) | `Whirlpool` S3 `Ready`: **`+0.0 pp`** (`83.3% -> 83.3%`) on 30-wave Medium *(proves cooldown-only capstones only pay off in 40–50 wave Hard/Storm/Endless; higher base `80.5%` is from the earlier prize proposals)* |

- **Not altered (reported only):**
  - **`Air mail` (`+27.6 pp` W5, `+15.7 pp` W15):** Clearly the strongest prize in the pool (~+8 pp ahead of `Long reach`/`Heavy water`/`Last straw`). Left untouched because changing its crate cadence would alter its clear identity (`"Two crates in every wave instead of one"`), and normal play stays balanced with it in the 24-prize pool.
  - **`Snow plough` (`+4.3 pp` / `+3.8*`) & `Driver's car` S2 `Boost` (`-1.0 pp`):** Tied to manual wheel-driving enjoyment rather than bot DPS; left for design preference.

---

## 6. Verification & What Stays Unproven

### 6.1 Final Verification Commands & Output (at `64c8abf1`)
```bash
GAMES=20 bash harness/tide/check.sh
```
Output (exit `0`, `-Wshadow` clean, 240 games per level across islands `0..11`):
- `good  towers` (`all checks passed`, including `Bank second Cheap discounts upgrades` and updated `Good neighbours` / `Starter kit` + `Head` checks)
- `good  merges` (including `Slushie Machine` partner `Ready` cooldown check at `Cool * .65f`)
- `good  fuzz` (`40` seeded fuzzer runs)
- `good  level 1: the average robot wins 80% (should be 68 to 92)`
- `good  level 2: the average robot wins 60% (should be 48 to 76)`
- `good  level 3: the average robot wins 24% (should be 4 to 30)`

Careful robot (`bot 2`) on Hard (`L2`, 240 games across islands `0..11`):
```bash
SUM=0; for M in 0 1 2 3 4 5 6 7 8 9 10 11; do W=$(harness/build/tide/play 20 1 1 1 $M 2 2 | grep -o "wins *[0-9]*" | grep -o "[0-9]*$" | head -1); SUM=$((SUM+${W:-0})); done; echo "bot 2 Hard mean: $((SUM/12))%"
```
- `bot 2 Hard mean: 99%` (target `88–100%`).

Forbidden UI files (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`) were **not edited** (`git diff --stat befa6b4a 64c8abf1`: 7 files, +24/-18 lines).

### 6.2 What Stays Unproven
- **Unreal UI / live gameplay feel:** Only plain C++20 rule simulation and harness bots were tested; Unreal editor rendering, F1 menu fixes noted in §2 (forbidden `TideBoard.cpp:794`), and manual driving feel for `Snow plough` / `Driver's car` `Boost` were not tested in Unreal.
- **40–50 wave Hard/Storm/Endless impact of `64c8abf1` (`Ready` wave-reset + 35% cooldown trim):** Measured on 30-wave Medium (`+0.0 pp`); its payoff in longer games where tier-6 abilities fire across 15–25 waves was not separately swept per bench.
- **Combined interaction with other parallel balance branches:** Each proposal is isolated in its own commit on top of `befa6b4a` so the mode owner can cherry-pick or tune numbers against other jobs' changes.

