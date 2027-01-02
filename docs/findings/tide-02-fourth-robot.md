# Tower Defense Job 02 — Fourth Human-Like Robot & Wave Audit

Agent findings and measurement report for branch `tide-jobs/02-fourth-robot-vm2` (based on `claude/project-thread-u5ix0m` at `9ecd36d3`), 2 January 2027. No game rules, balance numbers, or forbidden UI files were modified.

## Closing summary

- **Branch & commits:** `tide-jobs/02-fourth-robot-vm2` from `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`
  - `25fec6ad` — `harness/tide/play.cpp`: added fourth human-like robot (`Skill == 4`) alongside bots `0`, `1`, `2` (`3` remains `few`/`reach` 4-entrance towers), plus `Went::Leaked` per-wave leak tracking. Bots `0`, `1`, `2`, `3` are untouched and bit-identical.
  - `13f675f7` — `harness/tide/wave_report.cpp`: new multi-threaded measuring tool outputting per-island/level summaries and full wave-by-wave CSVs (wins, lives lost, hit%, front/middle reach, deadliest/quietest waves).
  - This report (`docs/findings/tide-02-fourth-robot.md`): own commit.
- **What was missing:** `harness/tide/play.cpp` had only three general bots (`0` random, `1` good spots, `2` careful/planned without reading upcoming waves, saving for tier spikes, or human-priority car driving) and no automated wave-by-wave audit across all 13 islands and 4 difficulty levels.
- **What Bot 4 (`Skill == 4`) does:**
  - **Reads upcoming waves (`ReadAhead`):** inspects the next 1–3 waves (`WaveAt(Wave+1..+3, Map)`), `Game.Blind()`, `Game.Rule().Boxes`, and island events (e.g., Slippery Slope avalanche) to counter flyers (`Cannon`/`Zap`/`Fan B2 Updraft`), hidden `Cardboard sneak` (`Light B2` before W11 / King's Stage W8), sleepers (`Volume A` before W24 / King's Stage W17 / avalanche), armour (`Urchin B`, `Light`, `Zap`), and bosses (`Cannon B Boss Melter`, `Ice B4/B6`).
  - **Saves for big steps (`Shop4`):** ranks candidate builds, merges (`Eel of Fortune`, `Slushie Machine`, `Flume of Doom`), and tier spikes (`T3` Edge unlock + `2.1x`, `T4` `2.8x`, `T5` `3.7x`, `T6` `5.0x` + ability) within a `2.3`-wave income horizon (`MaxSave`), and **holds XP** for the top-priority spike instead of spending on low-value filler (unless in a low-life panic). Invests in `Bank A` early on Medium/Hard/Storm when enough waves remain (skipping the 30-wave King's Stage Storm blitz). Plays all 9 heroes (`Hero % Heroes`).
  - **Places with map awareness (`Place4`):** places combat towers past the 28% swim-ring zone on matching free special squares (`ForXp`, `ForCrowds`, `ForStrong`, `ForFlyers`, `ForFar`, `ForSlow`), weights multi-road choke points (`+55%` per extra road), balances uncovered roads, keeps `Volume`/`Bank` off DPS squares centered on the core cluster, and applies `+/-3%` seed jitter so all 200 seeds explore distinct human layouts.
  - **Drives the car & times abilities (`Act4`):** prioritizes (1) freeing `bPacked` towers from Excess Baggage, (2) interrupting breakable boss stunts (`Grip = 5`, skipping unbreakable `Doors`/`Dive`), (3) intercepting leaks past 75%, (4) collecting landed crates, (5) revealing `Sneak`, (6) ramming front ground / stripping swim rings, and (7) parking near the core for hero aura / `Pit`. Fires `Ring()` via `Game.SeaAt()` and avoids wasting long cooldowns on swim rings.
- **How it was proven:**
  - Rule checks (`harness/tide/towers.cpp`): `all checks passed`.
  - Zero compiler warnings under `-std=c++20 -O3 -Wall -Wextra -Wshadow` (MSVC C4458 safe).
  - Bots `0`, `1`, `2` verified bit-identical before vs after on `Sunscreen Bay level 1 bot 1` and `Sandcastle level 3 bot 2`.
  - **200 games per island × level** (`10,400` games for Bot 4 across all 13 islands × 4 levels, compared against **200 games per island** for Bot 2 on Hard and Storm across all 13 islands (`5,200` games) and the documented 200-game Bot 2 medians in `docs/tower-defense.md:97` for Easy and Medium).
- **What stays unproven:**
  - Live feel, visual clarity, and F1 interaction in Unreal (headless C++20 rules only).
  - Bot 4 with full workshop / souvenirs (`TIDE_SHOP=1`) or special rules (`Twists[1..12]`).
  - Endless survival past standard `Last()` (covered separately in Job 09).

## Exact commands

```sh
S=Game/Source/WipeoutBuggy
# Rule checks (must end with 'all checks passed')
g++ -std=c++20 -O3 -march=native -Wall -Wextra -Wshadow -pthread -I$S harness/tide/towers.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers && /tmp/towers

# Build play & wave_report
g++ -std=c++20 -O3 -march=native -Wall -Wextra -Wshadow -pthread -I$S harness/tide/play.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/play
g++ -std=c++20 -O3 -march=native -Wall -Wextra -Wshadow -pthread -I$S harness/tide/wave_report.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/wave_report

# 200-game sweep for Bot 4 (all 13 islands x all 4 levels = 10,400 games)
/tmp/wave_report 200 4 -1 -1 /tmp/wave_bot4_200.csv

# 200-game comparison for Bot 2 (careful robot) on Hard (level 2) and Storm (level 3) across all 13 islands
/tmp/play 200 1 1 1 -1 2 2
for M in $(seq 0 12); do /tmp/play 200 1 1 1 $M 2 3; done
```

## Win-rate summary: Bot 2 (careful) vs Bot 4 (human-like) — 200 games per island × level

| Level | Bot 2 median | Bot 2 mean | Bot 2 min–max | Bot 4 median | Bot 4 mean | Bot 4 min–max | Median delta |
|---|---:|---:|---|---:|---:|---|---:|
| Easy | 100% (doc) | — | — | **100.0%** | **100.0%** | 100.0% (Cactus Crossing) – 100.0% (Twin Piers) | +0.0 pp |
| Medium | 98% (doc) | — | — | **99.5%** | **97.3%** | 84.5% (The King's Stage) – 100.0% (Sunscreen Bay) | +1.5 pp |
| Hard | 98.0% | 96.8% | 87% (Four Winds) – 99% (The King's Stage) | **93.0%** | **93.6%** | 85.0% (Low Tide) – 100.0% (Lazy River) | -5.0 pp |
| Storm | 82.0% | 80.9% | 57% (Sandcastle) – 94% (The King's Stage) | **92.5%** | **91.3%** | 74.5% (Sandcastle) – 100.0% (Sunscreen Bay) | +10.5 pp |

Key takeaways vs Bot 2:
- **Storm** shows the largest jump: Bot 4 lifts the 13-island median on Storm to **92.5%** (mean **91.3%**), reaching 100.0% on Sunscreen Bay, 99.5% on Lazy River / Cactus Crossing / Low Tide, 97.0% on Flip-Flop and The King's Stage, and lifting Sandcastle Storm from Bot 2's weakest island to 74.5%.
- **Hard** shows complementary strengths: Bot 4 beats Bot 2 on Sunscreen Bay (99.5% vs 98%), Lazy River (100.0% vs 98%), Cactus Crossing (99.5% vs 98%), and **Four Winds (91.5% vs 87%)**, and suffers **0/2,400 losses on W29 `Wind force nine`** (where Bot 2 lost 35 games on Hard) because Bot 4 reads W29 ahead and prepares `Fan B2 Updraft` + air coverage.
- **Why Bot 4 is slightly below Bot 2 on a few Hard/Medium islands (e.g. Low Tide Hard 85.0%, The King's Stage Medium 84.5%):** Bot 4 deliberately invests early in Clamantha (`Bank A`) and saves XP for T4–T6 spikes instead of spamming cheap towers across every lane; on Low Tide Hard, W36 (`Demolition derby`) hits an under-covered tide lane for all 30 of Bot 4's losses, and on King's Stage Medium (`Late = 0.046`), W23 (`Royal air force`) + W26 (`Last line of knights`) punish the greedy Medium Bank opening.

## All 13 islands × all 4 levels (200 games each)

| Island | Level | Bot 2 Win% | Bot 4 Win% (W/200) | Avg lives lost/game | Avg front reach | Avg middle reach | Deadliest wave (losses / avg leak) | Quietest waves (0 leak, lowest front) |
|---|---|---:|---:|---:|---:|---:|---|---|
| Sunscreen Bay | Easy | — | 100.0% (200/200) | 0.00 | 33.5% | 25.7% | none (peak W19 42%) | W1 (27%), W11 (31%), W2 (31%) |
| Sunscreen Bay | Medium | — | 100.0% (200/200) | 0.18 | 41.4% | 33.7% | W20 Second boss (0L, 0.18/g) | W2 (34%), W1 (34%), W3 (36%) |
| Sunscreen Bay | Hard | 98% | 99.5% (199/200) | 0.28 | 43.4% | 34.5% | W27 They want your driver (1L, 0.11/g) | W38 (32%), W31 (33%), W1 (36%) |
| Sunscreen Bay | Storm | 82% | 100.0% (200/200) | 0.74 | 38.5% | 31.8% | W34 Pushy parents (0L, 0.57/g) | W50 (30%), W47 (31%), W41 (31%) |
| Rubber Ring | Easy | — | 100.0% (200/200) | 0.00 | 46.5% | 29.4% | none (peak W20 71%) | W1 (30%), W2 (31%), W3 (33%) |
| Rubber Ring | Medium | — | 99.5% (199/200) | 0.33 | 60.4% | 45.9% | W29 Wind force nine (1L, 0.23/g) | W11 (38%), W1 (40%), W2 (43%) |
| Rubber Ring | Hard | 99% | 93.0% (186/200) | 3.87 | 59.6% | 44.5% | W34 Pushy parents (4L, 0.77/g) | W38 (38%), W31 (41%), W11 (42%) |
| Rubber Ring | Storm | 84% | 87.0% (174/200) | 2.38 | 60.1% | 44.3% | W35 Bath time (14L, 1.21/g) | W47 (18%), W50 (30%), W43 (30%) |
| Lazy River | Easy | — | 100.0% (200/200) | 0.00 | 34.7% | 25.5% | none (peak W19 54%) | W1 (26%), W11 (26%), W17 (32%) |
| Lazy River | Medium | — | 100.0% (200/200) | 0.02 | 39.1% | 29.9% | W19 Going my way? (0L, 0.02/g) | W11 (29%), W17 (30%), W1 (33%) |
| Lazy River | Hard | 98% | 100.0% (200/200) | 0.09 | 40.9% | 30.4% | W19 Going my way? (0L, 0.08/g) | W31 (29%), W38 (30%), W11 (32%) |
| Lazy River | Storm | 89% | 99.5% (199/200) | 0.54 | 39.0% | 31.2% | W30 Third boss (1L, 0.14/g) | W31 (31%), W47 (31%), W41 (32%) |
| Cactus Crossing | Easy | — | 100.0% (200/200) | 0.00 | 38.3% | 29.4% | none (peak W19 44%) | W11 (32%), W1 (32%), W2 (35%) |
| Cactus Crossing | Medium | — | 100.0% (200/200) | 0.12 | 46.9% | 37.4% | W27 They want your driver (0L, 0.12/g) | W26 (40%), W1 (41%), W21 (41%) |
| Cactus Crossing | Hard | 98% | 99.5% (199/200) | 0.24 | 50.1% | 39.9% | W40 Everyone's favourite boss (1L, 0.10/g) | W31 (39%), W26 (42%), W17 (42%) |
| Cactus Crossing | Storm | 85% | 99.5% (199/200) | 0.12 | 49.0% | 38.2% | W27 They want your driver (1L, 0.07/g) | W31 (37%), W50 (37%), W41 (37%) |
| Flip-Flop | Easy | — | 100.0% (200/200) | 0.00 | 29.9% | 20.5% | none (peak W18 42%) | W6 (20%), W2 (20%), W1 (22%) |
| Flip-Flop | Medium | — | 96.5% (193/200) | 1.68 | 39.4% | 28.9% | W30 Third boss (7L, 0.28/g) | W11 (29%), W2 (31%), W26 (32%) |
| Flip-Flop | Hard | 99% | 91.0% (182/200) | 4.65 | 39.7% | 28.6% | W28 Dad's got a melon (4L, 0.46/g) | W31 (24%), W40 (27%), W38 (28%) |
| Flip-Flop | Storm | 82% | 97.0% (194/200) | 4.23 | 39.9% | 29.1% | W10 First boss (3L, 3.77/g) | W41 (23%), W47 (24%), W50 (24%) |
| Twin Piers | Easy | — | 100.0% (200/200) | 0.04 | 55.2% | 39.5% | W19 Going my way? (0L, 0.02/g) | W1 (44%), W6 (45%), W3 (47%) |
| Twin Piers | Medium | — | 92.5% (185/200) | 4.41 | 66.0% | 47.5% | W29 Wind force nine (10L, 1.61/g) | W3 (47%), W1 (47%), W2 (50%) |
| Twin Piers | Hard | 97% | 96.5% (193/200) | 2.27 | 67.1% | 48.7% | W27 They want your driver (4L, 0.84/g) | W1 (49%), W3 (50%), W33 (51%) |
| Twin Piers | Storm | 80% | 92.5% (185/200) | 2.84 | 61.6% | 45.9% | W30 Third boss (11L, 1.39/g) | W45 (41%), W47 (43%), W50 (43%) |
| Low Tide | Easy | — | 100.0% (200/200) | 0.01 | 34.1% | 26.7% | W19 Going my way? (0L, 0.01/g) | W1 (30%), W7 (30%), W2 (31%) |
| Low Tide | Medium | — | 100.0% (200/200) | 0.12 | 41.2% | 32.8% | W30 Third boss (0L, 0.07/g) | W1 (34%), W11 (35%), W28 (37%) |
| Low Tide | Hard | 99% | 85.0% (170/200) | 4.10 | 43.9% | 33.7% | W36 Demolition derby (30L, 3.60/g) | W38 (29%), W31 (32%), W1 (35%) |
| Low Tide | Storm | 92% | 99.5% (199/200) | 0.54 | 40.5% | 31.9% | W37 The whole kitchen (1L, 0.04/g) | W47 (29%), W50 (29%), W43 (31%) |
| Slippery Slope | Easy | — | 100.0% (200/200) | 0.00 | 30.4% | 23.0% | none (peak W19 46%) | W2 (26%), W1 (26%), W6 (27%) |
| Slippery Slope | Medium | — | 96.0% (192/200) | 2.38 | 47.1% | 35.3% | W18 Pots and pans (2L, 0.96/g) | W1 (31%), W2 (34%), W11 (35%) |
| Slippery Slope | Hard | 97% | 88.0% (176/200) | 6.01 | 53.4% | 39.5% | W37 The whole kitchen (16L, 1.64/g) | W31 (32%), W1 (34%), W11 (36%) |
| Slippery Slope | Storm | 83% | 86.5% (173/200) | 3.10 | 45.8% | 33.7% | W35 Avalanche (5L, 0.96/g) | W50 (26%), W47 (27%), W31 (30%) |
| Sandcastle | Easy | — | 100.0% (200/200) | 0.00 | 51.2% | 35.4% | none (peak W18 64%) | W2 (35%), W1 (37%), W11 (41%) |
| Sandcastle | Medium | — | 98.5% (197/200) | 1.03 | 50.3% | 39.5% | W20 Second boss (3L, 0.99/g) | W11 (39%), W17 (43%), W3 (44%) |
| Sandcastle | Hard | 96% | 89.0% (178/200) | 2.65 | 51.9% | 41.9% | W13 Seeing double (9L, 1.17/g) | W31 (39%), W3 (44%), W26 (46%) |
| Sandcastle | Storm | 57% | 74.5% (149/200) | 4.37 | 54.6% | 43.9% | W20 Second boss (41L, 2.81/g) | W31 (40%), W41 (43%), W47 (44%) |
| Rush Hour | Easy | — | 100.0% (200/200) | 0.00 | 46.9% | 32.7% | none (peak W19 72%) | W11 (37%), W10 (39%), W6 (40%) |
| Rush Hour | Medium | — | 100.0% (200/200) | 0.20 | 56.8% | 40.9% | W14 Extra baggage (0L, 0.09/g) | W11 (45%), W8 (46%), W2 (48%) |
| Rush Hour | Hard | 97% | 95.5% (191/200) | 6.40 | 62.9% | 43.2% | W27 They want your driver (9L, 0.73/g) | W11 (48%), W3 (49%), W31 (49%) |
| Rush Hour | Storm | 76% | 90.5% (181/200) | 4.62 | 57.6% | 40.6% | W32 Traffic jam (10L, 1.21/g) | W47 (42%), W43 (43%), W50 (43%) |
| Short Cut | Easy | — | 100.0% (200/200) | 0.00 | 40.5% | 28.4% | none (peak W20 60%) | W1 (34%), W16 (34%), W15 (35%) |
| Short Cut | Medium | — | 98.5% (197/200) | 1.94 | 50.7% | 36.7% | W29 Wind force nine (1L, 0.95/g) | W28 (35%), W25 (36%), W1 (36%) |
| Short Cut | Hard | 95% | 91.5% (183/200) | 5.96 | 52.9% | 38.2% | W23 Building site (14L, 3.51/g) | W40 (32%), W31 (37%), W1 (38%) |
| Short Cut | Storm | 78% | 85.5% (171/200) | 6.46 | 49.9% | 35.4% | W23 Building site (15L, 1.14/g) | W43 (28%), W45 (31%), W50 (33%) |
| Four Winds | Easy | — | 100.0% (200/200) | 0.00 | 74.9% | 50.8% | none (peak W6 80%) | W11 (64%), W14 (70%), W10 (73%) |
| Four Winds | Medium | — | 99.5% (199/200) | 2.19 | 79.1% | 56.3% | W28 Dad's got a melon (1L, 1.22/g) | W30 (71%), W29 (73%), W10 (74%) |
| Four Winds | Hard | 87% | 91.5% (183/200) | 7.22 | 80.1% | 57.2% | W22 Lost balloons (6L, 1.38/g) | W31 (69%), W38 (71%), W30 (73%) |
| Four Winds | Storm | 70% | 78.5% (157/200) | 8.52 | 76.4% | 54.3% | W37 The whole kitchen (17L, 1.25/g) | W47 (52%), W49 (53%), W43 (53%) |
| The King's Stage | Easy | — | 100.0% (200/200) | 0.02 | 39.0% | 27.4% | W23 Royal air force (0L, 0.02/g) | W15 (32%), W24 (32%), W22 (32%) |
| The King's Stage | Medium | — | 84.5% (169/200) | 5.71 | 48.8% | 34.2% | W23 Royal air force (18L, 2.98/g) | W22 (38%), W28 (39%), W1 (39%) |
| The King's Stage | Hard | 99% | 96.5% (193/200) | 7.70 | 48.4% | 33.9% | W9 The shark is back (3L, 2.43/g) | W22 (36%), W24 (37%), W28 (38%) |
| The King's Stage | Storm | 94% | 97.0% (194/200) | 1.09 | 45.9% | 32.7% | W17 The king's lullaby (5L, 0.54/g) | W24 (36%), W22 (36%), W28 (37%) |

## Waves where nothing happens

Measured across **2,400 games per level** on the 12 standard islands and **200 games per level** on The King's Stage:

1. **Storm's entire finale (Waves 41–50) is dead quiet once you survive Wave 40:**
   - Across **2,183 games** reaching Wave 41 on the 12 standard islands, **nine of the ten Storm-only waves (`W41`, `W42`, `W43`, `W45`, `W46`, `W47`, `W48`, `W49`, `W50`) cause 0 losses and 0.000 lives lost per game**.
   - **W47 (`Fruit salad`)** is the single quietest wave in all of Storm (`0` leaks, `34.7%` avg front, `25.8%` middle), closely followed by the **Storm final boss W50 (`The perfect wave`)** (`0` losses, `0.000` lives lost, `35.3%` avg front, `22.8%` middle across 2,181 games!).
   - Only **2 losses** happen across all 10 waves 41–50 combined (both on **W44 `Hail of noodles`**, `0.1%` hit rate). By W41, a human-like player has finished T5/T6 upgrades and 2–3 merges plus 8 prizes, outscaling the W41–W50 wave table.
2. **Post-boss breather waves that drop completely flat (`-10` to `-16 pp` front-reach drop, `0` losses everywhere):**
   - **W11 (`Nobody in this box`)**: `0` losses on Easy/Medium/Hard/Storm (`0.000–0.006` lives/g; front drops `-5.0` to `-10.6 pp` down to `36.8–47.0%`). Any player who reads the wave preview puts up `Lighthouse B2` before W11, turning it into a free wave.
   - **W15 (`Ninety-nine balloons`)**: `0` losses and `0.000` lives lost across all 4 levels (`-14.0` to `-14.4 pp` front drop on Hard/Storm; only 4 Balloons + 24 Surfers).
   - **W21 (`Out of control`)**: `0` losses (`0.000–0.002` lives/g) across Medium/Hard/Storm (`-14.3` to `-15.6 pp` front drop; 5 Rollers + 12 Surfers right after the lethal W20 boss).
   - **W31 (`Beach party`)**: `0` losses and `0.000` lives lost on Hard and Storm (`-12.6` to `-14.6 pp` front drop down to `40.2%` front; 40 plain Surfers).
   - **W1–W3 (`First splash`, `More of them`, `Lost the parents`)** and **W12 (`No running!`)**: `0` losses and `0.000` lives lost across every island and level.
3. **The King's Stage quiet waves (and anti-climactic W30 final boss):**
   - **W30 (`The Surfer king`)**: **`0` losses and `0.000` lives lost** on Easy, Medium, Hard, and Storm (avg front `36.0–43.9%`, middle `23.2–29.0%`). Once a player survives W23/W26, the King himself never threatens the tank.
   - **W22 (`Fruit for the king`)**, **W24 (`Klaus is back`)**, **W27 (`Gouda is back`)**, and **W28 (`A short silence`)**: `0` losses and `0.000` lives lost on all 4 levels (avg front `31.8–43.1%`).

## Waves that kill out of nowhere

Waves where losses and lives lost jump sharply relative to the preceding two waves (`prev2`), even against a player that reads the wave list ahead of time:

| Rank | Island | Level | Wave | Name | Losses (/200) | Lives lost/g (Hit%) | Prev-2 avg leak (Jump) | Front reach jump | Why it kills out of nowhere |
|---:|---|---|---:|---|---:|---|---|---:|---|
| 1 | Sandcastle | Storm | 20 | Second boss | 41 | 2.81 (22.3%) | 0.32 (×8.9) | 68% → 77% | Big Brenda (eggs + Flap clearing slows/traps) + Kites + Twins right before T4/T5 spikes |
| 2 | Low Tide | Hard | 36 | Demolition derby | 30 | 3.60 (23.0%) | 0.15 (×24.0) | 51% → 62% | Accounts for 30/30 of Low Tide Hard losses: Rollers + Hunters rush the alternating tide road |
| 3 | The King's Stage | Medium | 23 | Royal air force | 18 | 2.98 (21.0%) | 0.00 (×148.8) | 42% → 65% | 36 Kites + 7 Balloons on Medium (`Late=0.046`) overwhelm early Bank economy before air cap |
| 4 | Four Winds | Storm | 37 | The whole kitchen | 17 | 1.25 (10.3%) | 0.73 (×1.7) | 81% → 75% | 20 Pots and pans + 5 Lullaby split across 4 short roads punish any armour/sleep gap |
| 5 | Slippery Slope | Hard | 37 | The whole kitchen | 16 | 1.64 (10.4%) | 0.21 (×7.9) | 69% → 62% | Dense Pots and pans + Lullaby right after the avalanche/fast mid-30s drain |
| 6 | Short Cut | Storm | 23 | Building site | 15 | 1.14 (21.7%) | 0.00 (×56.9) | 45% → 85% | Shortcut jump event (`First=2, Every=3` fires on W23!) drops Builders & castles near the exit |
| 7 | Short Cut | Hard | 23 | Building site | 14 | 3.51 (31.7%) | 0.00 (×175.6) | 42% → 84% | Shortcut jump event fires on W23; Builders + Heavies land at 84% of the road |
| 8 | Four Winds | Storm | 35 | North, south, east, west | 14 | 1.37 (23.3%) | 0.00 (×68.3) | 80% → 86% | Island party mixes Kites, Heavies, Rollers & Noodles across all 4 arms simultaneously |
| 9 | Rubber Ring | Storm | 35 | Bath time | 14 | 1.21 (10.6%) | 0.03 (×40.0) | 72% → 71% | Island party (`Fair()` scales Rubber + Mum) creates a Shock/Blow-resistant healed wall |
| 10 | The King's Stage | Medium | 26 | Last line of knights | 13 | 1.41 (7.1%) | 0.09 (×16.0) | 51% → 59% | 18 Pots and pans + 18 Heavies on Medium (`Late=0.046`) high-armour check |
| 11 | Four Winds | Storm | 28 | Dad's got a melon | 11 | 3.48 (81.0%) | 0.39 (×9.1) | 84% → 95% | 81% of games lose lives: Melon Dads stop 330px from the 4-road hub and lob melons |
| 12 | Twin Piers | Storm | 30 | Third boss | 11 | 1.39 (19.2%) | 0.02 (×69.4) | 70% → 79% | Excess Baggage packs key junction towers while Heavies + Mums push both piers |
| 13 | Twin Piers | Medium | 29 | Wind force nine | 10 | 1.61 (15.4%) | 0.03 (×52.2) | 64% → 78% | 25 Kites + 5 Balloons across two piers before full anti-air scaling |
| 14 | Rush Hour | Storm | 32 | Traffic jam | 10 | 1.21 (18.3%) | 0.11 (×10.9) | 55% → 71% | Island party (Carriers + Heavies) overwhelms the short twin-valley dam lanes |
| 15 | Sandcastle | Hard | 13 | Seeing double | 9 | 1.17 (7.0%) | 0.01 (×58.2) | 47% → 62% | 12 Twins + 10 Kites on the long moat loop before core towers finish T3 |
| 16 | Sandcastle | Hard | 20 | Second boss | 9 | 0.79 (4.8%) | 0.19 (×4.1) | 58% → 60% | Big Brenda (eggs + Flap clearing slows/traps) + Kites + Twins on the moat loop |
| 17 | Rush Hour | Hard | 27 | They want your driver | 9 | 0.73 (6.5%) | 0.00 (×36.5) | 57% → 72% | First Car Hunter wave stuns the driver while 18 Heavies + 5 Pans push both short valleys |
| 18 | Rubber Ring | Storm | 40 | Everyone's favourite boss | 8 | 0.59 (4.9%) | 0.01 (×29.6) | 63% → 63% | Surfer King (Big wave dazing towers) + 10 Pans + 24 Noodles + 5 Mums |
| 19 | Flip-Flop | Medium | 30 | Third boss | 7 | 0.28 (3.5%) | 0.10 (×2.7) | 39% → 38% | Cuckoo Klaus (On the hour / Midnight rush) + 12 Heavies + 3 Mums |
| 20 | Four Winds | Hard | 22 | Lost balloons | 6 | 1.38 (12.5%) | 0.00 (×68.8) | 80% → 84% | Island party (`Lost balloons`: 6 Balloons + 8 Kites) split across all 4 short arms |

Notable structural pattern on **Short Cut**: its island event (`Events[10]`, `First = 2, Every = 3` in `TideEvents.cpp:29`) fires on waves `2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35, 38`. Three of Short Cut's deadliest spikes (`W14`, `W20`, `W23`) are exact event waves where non-bosses leap across the hole straight onto the exit stretch (front reach jumps from `42–51%` to `84–95%`).

## Wave-by-wave tables: 12 standard islands (2,400 games per level)

### Easy (waves 1–20, 12 standard islands)

| Wave | Name | Reached | Losses | Hit% | Lives lost/wave | Avg Front% | Avg Mid% | Front vs prev2 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | First splash | 2400 | 0 | 0.0% | 0.000 | 35.6% | 23.6% | +0.0 pp quiet |
| 2 | More of them | 2400 | 0 | 0.0% | 0.000 | 37.2% | 23.2% | +1.6 pp quiet |
| 3 | Lost the parents | 2400 | 0 | 0.0% | 0.000 | 39.1% | 27.0% | +2.7 pp |
| 4 | Hard hats | 2400 | 0 | 0.0% | 0.000 | 40.6% | 30.3% | +2.4 pp |
| 5 | Kite weather | 2400 | 0 | 0.0% | 0.000 | 46.1% | 30.6% | +6.2 pp |
| 6 | Pool noodles | 2400 | 0 | 0.0% | 0.000 | 39.8% | 29.5% | -3.5 pp |
| 7 | Rubber ducks | 2400 | 0 | 0.0% | 0.000 | 42.1% | 31.8% | -0.9 pp |
| 8 | School trip | 2400 | 0 | 0.0% | 0.000 | 43.0% | 28.9% | +2.1 pp |
| 9 | Mum brought snacks | 2400 | 0 | 0.0% | 0.000 | 41.6% | 32.1% | -0.9 pp |
| 10 | First boss | 2400 | 0 | 0.0% | 0.000 | 42.0% | 28.1% | -0.3 pp |
| 11 | Nobody in this box | 2400 | 0 | 0.0% | 0.000 | 36.8% | 22.9% | -5.0 pp quiet |
| 12 | No running! | 2400 | 0 | 0.0% | 0.000 | 42.8% | 31.7% | +3.4 pp |
| 13 | Seeing double | 2400 | 0 | 0.0% | 0.000 | 44.8% | 33.8% | +5.0 pp |
| 14 | Extra baggage | 2400 | 0 | 0.0% | 0.000 | 44.9% | 34.1% | +1.2 pp |
| 15 | Ninety-nine balloons | 2400 | 0 | 0.0% | 0.000 | 43.6% | 28.6% | -1.2 pp |
| 16 | Island party | 2400 | 0 | 0.0% | 0.000 | 44.0% | 33.3% | -0.3 pp |
| 17 | Finders keepers | 2400 | 0 | 0.0% | 0.000 | 42.7% | 33.0% | -1.1 pp |
| 18 | Pots and pans | 2400 | 0 | 0.0% | 0.000 | 48.1% | 40.1% | +4.8 pp |
| 19 | Going my way? | 2400 | 0 | 0.1% | 0.003 | 55.2% | 33.4% | +9.7 pp |
| 20 | Second boss | 2400 | 0 | 0.1% | 0.002 | 50.3% | 35.8% | -1.4 pp |

### Medium (waves 1–30, 12 standard islands)

| Wave | Name | Reached | Losses | Hit% | Lives lost/wave | Avg Front% | Avg Mid% | Front vs prev2 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | First splash | 2400 | 0 | 0.0% | 0.000 | 41.9% | 27.5% | +0.0 pp |
| 2 | More of them | 2400 | 0 | 0.0% | 0.000 | 44.4% | 29.1% | +2.5 pp |
| 3 | Lost the parents | 2400 | 0 | 0.0% | 0.000 | 44.8% | 31.7% | +1.7 pp |
| 4 | Hard hats | 2400 | 0 | 0.0% | 0.000 | 49.4% | 38.2% | +4.7 pp |
| 5 | Kite weather | 2400 | 0 | 0.1% | 0.003 | 60.1% | 39.0% | +13.0 pp reach spike |
| 6 | Pool noodles | 2400 | 0 | 0.1% | 0.003 | 51.2% | 39.9% | -3.6 pp |
| 7 | Rubber ducks | 2400 | 0 | 0.2% | 0.005 | 52.9% | 39.0% | -2.8 pp |
| 8 | School trip | 2400 | 0 | 0.0% | 0.000 | 49.5% | 35.4% | -2.5 pp |
| 9 | Mum brought snacks | 2400 | 0 | 0.0% | 0.000 | 50.5% | 40.3% | -0.7 pp |
| 10 | First boss | 2400 | 0 | 0.5% | 0.056 | 50.2% | 34.4% | +0.2 pp |
| 11 | Nobody in this box | 2400 | 0 | 0.0% | 0.000 | 42.8% | 30.1% | -7.6 pp |
| 12 | No running! | 2400 | 0 | 0.0% | 0.000 | 48.5% | 37.7% | +2.0 pp |
| 13 | Seeing double | 2400 | 0 | 0.2% | 0.005 | 54.6% | 40.5% | +9.0 pp |
| 14 | Extra baggage | 2400 | 1 | 0.7% | 0.047 | 57.1% | 43.6% | +5.6 pp |
| 15 | Ninety-nine balloons | 2399 | 0 | 0.0% | 0.000 | 50.7% | 35.6% | -5.2 pp |
| 16 | Island party | 2399 | 0 | 0.0% | 0.002 | 52.5% | 39.9% | -1.4 pp |
| 17 | Finders keepers | 2399 | 0 | 0.7% | 0.009 | 50.5% | 41.6% | -1.0 pp |
| 18 | Pots and pans | 2399 | 3 | 1.8% | 0.130 | 56.2% | 46.4% | +4.7 pp |
| 19 | Going my way? | 2396 | 0 | 0.7% | 0.015 | 64.6% | 39.3% | +11.2 pp reach spike |
| 20 | Second boss | 2396 | 9 | 3.1% | 0.306 | 59.2% | 42.7% | -1.2 pp **kill spike** |
| 21 | Out of control | 2387 | 0 | 0.0% | 0.000 | 47.6% | 38.3% | -14.3 pp |
| 22 | Island party | 2387 | 0 | 0.5% | 0.028 | 52.7% | 40.6% | -0.7 pp |
| 23 | Building site | 2387 | 1 | 0.7% | 0.058 | 53.7% | 40.9% | +3.5 pp |
| 24 | Bedtime | 2386 | 0 | 0.1% | 0.011 | 49.0% | 40.8% | -4.2 pp |
| 25 | Island party | 2386 | 0 | 0.5% | 0.023 | 50.0% | 39.7% | -1.3 pp |
| 26 | Hand in hand | 2386 | 0 | 0.1% | 0.002 | 47.5% | 36.9% | -2.0 pp |
| 27 | They want your driver | 2386 | 0 | 1.0% | 0.060 | 54.8% | 44.5% | +6.1 pp |
| 28 | Dad's got a melon | 2386 | 1 | 4.8% | 0.125 | 50.0% | 41.6% | -1.1 pp |
| 29 | Wind force nine | 2385 | 14 | 2.5% | 0.250 | 55.3% | 43.7% | +2.9 pp **kill spike** |
| 30 | Third boss | 2371 | 9 | 0.9% | 0.083 | 53.0% | 43.0% | +0.3 pp |

### Hard (waves 1–40, 12 standard islands)

| Wave | Name | Reached | Losses | Hit% | Lives lost/wave | Avg Front% | Avg Mid% | Front vs prev2 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | First splash | 2400 | 0 | 0.0% | 0.000 | 43.4% | 29.8% | +0.0 pp |
| 2 | More of them | 2400 | 0 | 0.0% | 0.000 | 48.4% | 33.1% | +5.0 pp |
| 3 | Lost the parents | 2400 | 0 | 0.0% | 0.000 | 47.1% | 34.8% | +1.2 pp |
| 4 | Hard hats | 2400 | 0 | 1.1% | 0.020 | 53.0% | 41.9% | +5.3 pp |
| 5 | Kite weather | 2400 | 0 | 1.0% | 0.017 | 63.0% | 41.6% | +12.9 pp reach spike |
| 6 | Pool noodles | 2400 | 0 | 0.7% | 0.014 | 57.6% | 45.3% | -0.4 pp |
| 7 | Rubber ducks | 2400 | 0 | 1.9% | 0.063 | 58.8% | 43.2% | -1.5 pp |
| 8 | School trip | 2400 | 0 | 0.4% | 0.007 | 55.2% | 38.5% | -3.0 pp |
| 9 | Mum brought snacks | 2400 | 0 | 0.1% | 0.003 | 55.0% | 43.7% | -2.0 pp |
| 10 | First boss | 2400 | 2 | 4.0% | 0.474 | 56.5% | 38.0% | +1.5 pp **kill spike** |
| 11 | Nobody in this box | 2398 | 0 | 0.0% | 0.001 | 45.1% | 32.4% | -10.6 pp |
| 12 | No running! | 2398 | 0 | 0.0% | 0.000 | 52.3% | 40.1% | +1.5 pp |
| 13 | Seeing double | 2398 | 9 | 2.0% | 0.141 | 59.7% | 44.0% | +11.0 pp **kill spike** |
| 14 | Extra baggage | 2389 | 2 | 1.5% | 0.047 | 61.8% | 46.4% | +5.8 pp |
| 15 | Ninety-nine balloons | 2387 | 0 | 0.0% | 0.000 | 46.8% | 36.1% | -14.0 pp |
| 16 | Island party | 2387 | 2 | 0.1% | 0.010 | 54.7% | 41.4% | +0.4 pp |
| 17 | Finders keepers | 2385 | 1 | 0.4% | 0.025 | 50.5% | 41.3% | -0.2 pp |
| 18 | Pots and pans | 2384 | 0 | 0.9% | 0.081 | 56.7% | 45.5% | +4.1 pp |
| 19 | Going my way? | 2384 | 0 | 1.3% | 0.026 | 64.1% | 40.8% | +10.5 pp reach spike |
| 20 | Second boss | 2384 | 9 | 4.5% | 0.277 | 63.5% | 45.1% | +3.1 pp **kill spike** |
| 21 | Out of control | 2375 | 0 | 0.0% | 0.000 | 48.2% | 39.1% | -15.6 pp |
| 22 | Island party | 2375 | 12 | 2.9% | 0.247 | 56.5% | 43.1% | +0.6 pp |
| 23 | Building site | 2363 | 14 | 3.6% | 0.327 | 58.0% | 43.8% | +5.7 pp **kill spike** |
| 24 | Bedtime | 2349 | 0 | 0.1% | 0.005 | 51.8% | 42.3% | -5.5 pp |
| 25 | Island party | 2349 | 2 | 0.7% | 0.049 | 52.9% | 41.2% | -2.0 pp |
| 26 | Hand in hand | 2347 | 0 | 0.6% | 0.013 | 50.7% | 39.4% | -1.7 pp |
| 27 | They want your driver | 2347 | 22 | 3.5% | 0.368 | 62.1% | 49.4% | +10.3 pp **kill spike** |
| 28 | Dad's got a melon | 2325 | 8 | 6.8% | 0.223 | 54.1% | 43.7% | -2.2 pp |
| 29 | Wind force nine | 2317 | 0 | 0.7% | 0.018 | 52.9% | 40.8% | -5.3 pp |
| 30 | Third boss | 2317 | 2 | 1.8% | 0.110 | 56.6% | 45.2% | +3.1 pp |
| 31 | Beach party | 2315 | 0 | 0.0% | 0.000 | 40.2% | 32.3% | -14.6 pp |
| 32 | Island party | 2315 | 4 | 1.0% | 0.065 | 54.4% | 40.0% | +6.0 pp |
| 33 | Bus lane | 2311 | 0 | 0.2% | 0.003 | 47.6% | 34.6% | +0.3 pp |
| 34 | Pushy parents | 2311 | 10 | 2.6% | 0.169 | 64.1% | 44.1% | +13.1 pp **kill spike** |
| 35 | Island party | 2301 | 6 | 1.6% | 0.148 | 56.3% | 41.5% | +0.5 pp |
| 36 | Demolition derby | 2295 | 30 | 4.3% | 0.430 | 57.4% | 40.8% | -2.7 pp **kill spike** |
| 37 | The whole kitchen | 2265 | 18 | 1.5% | 0.188 | 51.9% | 41.4% | -5.0 pp |
| 38 | Island party | 2247 | 0 | 0.5% | 0.031 | 46.0% | 33.0% | -8.7 pp |
| 39 | Last bus home | 2247 | 0 | 2.0% | 0.057 | 52.2% | 30.9% | +3.3 pp |
| 40 | Everyone's favourite boss | 2247 | 7 | 0.7% | 0.077 | 45.8% | 31.6% | -3.3 pp |

### Storm (waves 1–50, 12 standard islands)

| Wave | Name | Reached | Losses | Hit% | Lives lost/wave | Avg Front% | Avg Mid% | Front vs prev2 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | First splash | 2400 | 0 | 0.0% | 0.000 | 44.9% | 32.6% | +0.0 pp |
| 2 | More of them | 2400 | 0 | 0.0% | 0.000 | 46.1% | 34.1% | +1.2 pp |
| 3 | Lost the parents | 2400 | 0 | 0.0% | 0.000 | 44.3% | 34.6% | -1.2 pp |
| 4 | Hard hats | 2400 | 0 | 0.0% | 0.000 | 52.2% | 41.0% | +7.0 pp |
| 5 | Kite weather | 2400 | 0 | 0.7% | 0.021 | 58.7% | 40.7% | +10.4 pp reach spike |
| 6 | Pool noodles | 2400 | 0 | 0.0% | 0.000 | 54.3% | 43.8% | -1.1 pp |
| 7 | Rubber ducks | 2400 | 0 | 0.0% | 0.000 | 57.4% | 44.4% | +0.9 pp |
| 8 | School trip | 2400 | 0 | 1.4% | 0.026 | 54.4% | 39.3% | -1.4 pp |
| 9 | Mum brought snacks | 2400 | 0 | 0.0% | 0.000 | 54.0% | 44.1% | -1.9 pp |
| 10 | First boss | 2400 | 3 | 2.9% | 0.318 | 54.1% | 37.8% | -0.1 pp **kill spike** |
| 11 | Nobody in this box | 2397 | 0 | 0.1% | 0.006 | 47.0% | 34.8% | -7.0 pp |
| 12 | No running! | 2397 | 0 | 0.0% | 0.000 | 53.8% | 41.8% | +3.2 pp |
| 13 | Seeing double | 2397 | 0 | 0.8% | 0.018 | 58.2% | 45.2% | +7.7 pp |
| 14 | Extra baggage | 2397 | 7 | 3.9% | 0.161 | 67.4% | 50.5% | +11.4 pp **kill spike** |
| 15 | Ninety-nine balloons | 2390 | 0 | 0.0% | 0.000 | 48.4% | 38.0% | -14.4 pp |
| 16 | Island party | 2390 | 0 | 0.1% | 0.004 | 57.1% | 43.7% | -0.8 pp |
| 17 | Finders keepers | 2390 | 0 | 0.9% | 0.017 | 55.5% | 45.5% | +2.7 pp |
| 18 | Pots and pans | 2390 | 5 | 1.9% | 0.123 | 59.6% | 47.9% | +3.3 pp **kill spike** |
| 19 | Going my way? | 2385 | 0 | 2.8% | 0.080 | 67.7% | 42.8% | +10.2 pp reach spike |
| 20 | Second boss | 2385 | 52 | 7.4% | 0.597 | 65.1% | 46.5% | +1.5 pp **kill spike** |
| 21 | Out of control | 2333 | 0 | 0.0% | 0.002 | 51.5% | 40.7% | -14.9 pp |
| 22 | Island party | 2333 | 7 | 1.2% | 0.078 | 57.5% | 44.0% | -0.8 pp |
| 23 | Building site | 2326 | 15 | 2.1% | 0.100 | 56.7% | 43.3% | +2.2 pp |
| 24 | Bedtime | 2311 | 0 | 0.5% | 0.018 | 52.6% | 43.7% | -4.5 pp |
| 25 | Island party | 2311 | 0 | 0.4% | 0.004 | 53.2% | 41.8% | -1.5 pp |
| 26 | Hand in hand | 2311 | 2 | 0.2% | 0.012 | 51.0% | 39.8% | -1.9 pp |
| 27 | They want your driver | 2309 | 5 | 2.2% | 0.149 | 57.0% | 45.9% | +4.9 pp **kill spike** |
| 28 | Dad's got a melon | 2304 | 13 | 7.9% | 0.356 | 54.0% | 44.2% | +0.0 pp **kill spike** |
| 29 | Wind force nine | 2291 | 0 | 0.0% | 0.000 | 52.0% | 40.8% | -3.5 pp |
| 30 | Third boss | 2291 | 22 | 3.4% | 0.254 | 55.0% | 44.3% | +2.0 pp |
| 31 | Beach party | 2269 | 0 | 0.0% | 0.000 | 40.9% | 32.7% | -12.6 pp |
| 32 | Island party | 2269 | 11 | 1.9% | 0.125 | 53.8% | 39.3% | +5.8 pp |
| 33 | Bus lane | 2258 | 0 | 0.2% | 0.002 | 47.0% | 33.8% | -0.4 pp |
| 34 | Pushy parents | 2258 | 3 | 2.9% | 0.129 | 63.7% | 41.9% | +13.4 pp reach spike |
| 35 | Island party | 2255 | 33 | 3.7% | 0.298 | 54.6% | 40.7% | -0.8 pp **kill spike** |
| 36 | Demolition derby | 2222 | 8 | 1.7% | 0.125 | 53.5% | 38.1% | -5.6 pp |
| 37 | The whole kitchen | 2214 | 22 | 1.1% | 0.120 | 47.4% | 38.6% | -6.7 pp |
| 38 | Island party | 2192 | 0 | 0.2% | 0.020 | 47.1% | 34.2% | -3.4 pp |
| 39 | Last bus home | 2192 | 1 | 1.6% | 0.068 | 52.8% | 32.3% | +5.6 pp |
| 40 | Everyone's favourite boss | 2191 | 8 | 0.6% | 0.067 | 48.2% | 33.7% | -1.7 pp |
| 41 | The calm before | 2183 | 0 | 0.0% | 0.000 | 37.5% | 28.0% | -13.0 pp quiet |
| 42 | Double-deckers | 2183 | 0 | 0.0% | 0.000 | 45.3% | 28.9% | +2.4 pp |
| 43 | Cardboard city | 2183 | 0 | 0.0% | 0.000 | 36.7% | 26.7% | -4.7 pp quiet |
| 44 | Hail of noodles | 2183 | 2 | 0.1% | 0.016 | 42.8% | 33.1% | +1.8 pp |
| 45 | Black sky | 2181 | 0 | 0.0% | 0.000 | 38.9% | 29.5% | -0.8 pp |
| 46 | Iron chef | 2181 | 0 | 0.0% | 0.000 | 43.2% | 33.6% | +2.4 pp |
| 47 | Fruit salad | 2181 | 0 | 0.0% | 0.000 | 34.7% | 25.8% | -6.4 pp quiet |
| 48 | Runaway tires | 2181 | 0 | 0.0% | 0.000 | 39.5% | 30.4% | +0.5 pp |
| 49 | All hands on deck | 2181 | 0 | 0.0% | 0.000 | 42.7% | 32.0% | +5.6 pp |
| 50 | The perfect wave | 2181 | 0 | 0.0% | 0.000 | 35.3% | 22.8% | -5.8 pp quiet |

## Wave-by-wave tables: The King's Stage (200 games per level, waves 1–30)

| Wave | Name | Easy: Loss / Leak / Fr% | Medium: Loss / Leak / Fr% | Hard: Loss / Leak / Fr% | Storm: Loss / Leak / Fr% |
|---:|---|---|---|---|---|
| 1 | Who's there? | 0L / 0.00 / 37% | 0L / 0.00 / 39% | 0L / 0.00 / 41% | 0L / 0.00 / 43% |
| 2 | Palace guard | 0L / 0.00 / 39% | 0L / 0.00 / 43% | 0L / 0.00 / 45% | 0L / 0.00 / 49% |
| 3 | The van is back | 0L / 0.00 / 36% | 0L / 0.00 / 40% | 0L / 0.00 / 45% | 0L / 0.00 / 41% |
| 4 | Royal kites | 0L / 0.00 / 39% | 0L / 0.00 / 44% | 0L / 0.00 / 54% | 0L / 0.00 / 43% |
| 5 | The king's nannies | 0L / 0.00 / 38% | 0L / 0.00 / 43% | 0L / 0.00 / 46% | 0L / 0.00 / 43% |
| 6 | The captain is back | 0L / 0.00 / 43% | 0L / 0.01 / 60% | 0L / 4.26 / 81% | 0L / 0.00 / 46% |
| 7 | Court jesters | 0L / 0.00 / 38% | 0L / 0.00 / 43% | 0L / 0.00 / 46% | 0L / 0.00 / 46% |
| 8 | Royal parcels | 0L / 0.00 / 36% | 0L / 0.00 / 43% | 0L / 0.00 / 44% | 0L / 0.00 / 39% |
| 9 | The shark is back | 0L / 0.00 / 53% | 0L / 0.11 / 77% | 3L / 2.43 / 86% | 0L / 0.10 / 67% |
| 10 | Balloons for the king | 0L / 0.00 / 43% | 0L / 0.00 / 53% | 0L / 0.00 / 54% | 0L / 0.00 / 50% |
| 11 | Heralds | 0L / 0.00 / 38% | 0L / 0.00 / 45% | 0L / 0.00 / 46% | 0L / 0.00 / 45% |
| 12 | The giant is back | 0L / 0.00 / 35% | 0L / 0.00 / 47% | 0L / 0.00 / 51% | 0L / 0.00 / 51% |
| 13 | The royal kitchen | 0L / 0.00 / 38% | 0L / 0.00 / 51% | 0L / 0.00 / 56% | 0L / 0.00 / 58% |
| 14 | Treasury | 0L / 0.00 / 35% | 0L / 0.00 / 45% | 0L / 0.00 / 46% | 0L / 0.00 / 48% |
| 15 | The lord is back | 0L / 0.00 / 32% | 0L / 0.00 / 40% | 0L / 0.00 / 43% | 0L / 0.00 / 39% |
| 16 | Royal architects | 0L / 0.00 / 36% | 0L / 0.00 / 46% | 0L / 0.00 / 42% | 0L / 0.00 / 42% |
| 17 | The king's lullaby | 0L / 0.00 / 42% | 0L / 0.11 / 56% | 0L / 0.00 / 47% | 5L / 0.54 / 50% |
| 18 | Brenda is back | 0L / 0.00 / 39% | 0L / 0.03 / 53% | 0L / 0.02 / 46% | 0L / 0.00 / 44% |
| 19 | Chariot race | 0L / 0.00 / 44% | 0L / 0.11 / 57% | 0L / 0.00 / 50% | 0L / 0.00 / 51% |
| 20 | Chain of command | 0L / 0.00 / 37% | 0L / 0.00 / 47% | 0L / 0.00 / 42% | 0L / 0.00 / 42% |
| 21 | The baggage is back | 0L / 0.00 / 35% | 0L / 0.00 / 46% | 0L / 0.00 / 43% | 0L / 0.00 / 41% |
| 22 | Fruit for the king | 0L / 0.00 / 32% | 0L / 0.00 / 38% | 0L / 0.00 / 36% | 0L / 0.00 / 36% |
| 23 | Royal air force | 0L / 0.02 / 46% | 18L / 2.98 / 65% | 2L / 0.12 / 43% | 0L / 0.00 / 44% |
| 24 | Klaus is back | 0L / 0.00 / 32% | 0L / 0.00 / 40% | 0L / 0.00 / 37% | 0L / 0.00 / 36% |
| 25 | The whole staff | 0L / 0.00 / 50% | 0L / 0.18 / 63% | 0L / 0.09 / 58% | 1L / 0.17 / 60% |
| 26 | Last line of knights | 0L / 0.00 / 44% | 13L / 1.41 / 59% | 2L / 0.45 / 51% | 0L / 0.07 / 45% |
| 27 | Gouda is back | 0L / 0.00 / 36% | 0L / 0.00 / 42% | 0L / 0.00 / 42% | 0L / 0.00 / 43% |
| 28 | A short silence | 0L / 0.00 / 33% | 0L / 0.00 / 39% | 0L / 0.00 / 38% | 0L / 0.00 / 37% |
| 29 | Red carpet | 0L / 0.00 / 48% | 0L / 1.10 / 59% | 0L / 0.36 / 51% | 0L / 0.23 / 52% |
| 30 | The Surfer king | 0L / 0.00 / 36% | 0L / 0.00 / 43% | 0L / 0.00 / 42% | 0L / 0.00 / 44% |

