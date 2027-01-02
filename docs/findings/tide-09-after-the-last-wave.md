# Tower Defense Job 09 — After the Last Wave (Endless Play)

Agent findings, bug/performance fixes, and 200-game endless survival measurements for branch `tide-jobs/09-after-the-last-wave-vm2` (started from `9ecd36d3`, merged with latest `claude/project-thread-u5ix0m` at `befa6b4a`), 2 January 2027. No balance numbers and no forbidden UI files (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`) were edited.

## Closing summary

- **Branch & commits:** `tide-jobs/09-after-the-last-wave-vm2` (started from `9ecd36d3`, merged `claude/project-thread-u5ix0m` at `befa6b4a`; the first 9 commits below were already merged upstream into `claude/project-thread-u5ix0m`):
  - `ff89408a` — `TideWaves.cpp`: guard endless `WaveAt()` `static std::map<int, Set> Made` cache with `static std::mutex` (TSan data race).
  - `f5b541ae` — `TideDefense.h`: change `Structure::Dealt` from `float` to `double` (`2.21e9` by W200 exceeded `float` exact range and `INT_MAX`).
  - `e3b8ad6f` — `TideAttack.cpp`: scale `Whirlpool B3/B4 Drain` execute damage from fixed `1.e6f` to `std::max(1.e6f, U.Health * 16.f)` so `Floats` (`0.25x`) non-bosses past W165 still credit `Kills`/`ForXp`/`Domino`/`Iced`.
  - `74defafc` — `TideRules.cpp`: stop `Match::Deal()` infinite loop at Wave 95 endless under prize-banning twists (`Piggy bank`, 21 eligible prizes -> 2 left after 19 deals).
  - `a573150b` — `TideAttack.cpp`: remove O(`Pack²`) inner `Near()` allocations (`Crab B6`, `Perform()`, `Decoy B`) and 48+/0.2s `Support()` vector churn (`-24.0%` W1–200 time, zero drift).
  - `fef4ccb8` & `70a4cba4` — `TideHeroes.cpp`: eliminate `14–41 ms` single-frame `Match::Drop()` stalls on crowded islands via single-BFS reachability + cached `OnRoad`/bounding-box `BuildOpen()`, and rename `Bfs` to avoid MSVC C4458 shadowing `Match::Queue`.
  - `e2899b23`, `9cc7bfa7`, `679dbea3` — `harness/tide/endless_report.cpp`: curve, survival (per-game `Seed` passed to `Game.Begin`), wave-200 stress, TSan race, and deterministic bug checks.
  - This report (`docs/findings/tide-09-after-the-last-wave.md`): own commit.
- **What was found and reported only (balance design or forbidden files):**
  - **Endless difficulty is NOT even:** 20-wave lap resets plunge `0.25x–0.38x` (`W50→51`, `W190→191`); mid-lap `Iron chef` spikes `2.88x` (`137.1M HP` at W186 Storm — `1.71x` larger than W190's 26 bosses); King's Stage plunges `0.19x` (`Gouda is back`) then spikes `4.59x` (`Red carpet`). Non-boss HP grows cubically `O(W³)` while boss HP grows quadratically `O(W²)`, so ordinary `Pots and pans` overtakes `Surfer king` by W109–W167 (`1.36M` vs `979k` at W200 Storm; `1.81x` on Easy). Uncapped `Grades[Medium].Late = 0.046` vs `Grades[Hard].Late = 0.031` makes **Medium endless non-bosses tankier than Hard from Wave 33 onward** (`+16.9%` at W200), confirmed empirically in 200-game survival sweeps.
  - **Infinite wave stall before Wave 200 (`TideAttack.cpp:878, 891, 897`):** `Whirlpool B6`, `Ramp B6`, and `Guard A6` abilities reset `Along` directly inside `Match::Use()` outside `Match::Step()`, bypassing the `U.Mood()` anti-stall guard (`TideDefense.cpp:331-335`). Reproduced deterministically on `Sandcastle Storm Bot 2` seed `8120` **Wave 184** (`> 600 s` stuck with 5 units, right inside W1–200) and `Sunscreen Bay Storm Bot 2` seed `8119` Wave 280 (`> 600 s` stuck with 9 units). Reported rather than changed because modifying T6 ability pushback affects Storm balance.
  - **Forbidden-file fixes (`TideBoard.cpp`):** `int(T.Dealt)` `int32` overflow on save/resume (`lines 156, 215, 229`); `GoOn()` missing `Game.Deal(); Keep();` (`line 352`); `Farthest` off-by-one on defeat (`lines 114, 118`); F1 "Wave to try" capped at `60` (`lines 774, 778`).
  - **Unreal render loop (read-only):** `TideCrew.cpp:471-476` runs an O(`Pack²`) crowd-density loop (`108,900` checks at `Pack = 330`) every render frame.
- **How it was proven:**
  - `bash harness/tide/check.sh` on merged `befa6b4a`: all 6 checks `good` (`towers`, `merges`, `fuzz`, level 1 `80%`, level 2 `56%`, level 3 `18%`).
  - Zero warnings under `-std=c++20 -O3 -Wall -Wextra -Wshadow -Werror=shadow` (MSVC C4458 safe).
  - ThreadSanitizer (`-fsanitize=thread`): `0` warnings on 8-thread `WaveAt(51..200)` race and multi-threaded endless simulation (vs `WARNING: ThreadSanitizer: data race` before).
  - `timeout 2 /tmp/endless_report9 checks`: Check 1 (`Drain`), Check 2 (`Dealt`), Check 3 (`Deal` hang) all FAIL/timeout before and PASS after.
  - Full Wave 1–200 stress benchmark before vs after (`55.15 s -> 34.81 s` on Sunscreen Bay Storm; `MaxUs 41.18 ms -> 6.13 ms`; `34.12 s -> 23.34 s` on The King's Stage Storm; zero drift verified on stress totals and 24-game win rates).
  - **200 games per cell** (19 cells, 3,800 full endless games with per-game `Seed` passed to `Game.Begin`) across Sunscreen Bay, Sandcastle, Four Winds, and The King's Stage for Bots `0`, `1`, and `2`, bare and `TIDE_SHOP=1`.
- **What stays unproven:**
  - Unreal GPU/CPU render cost of `TideCrew.cpp:471-476` at 330 surfers / 614 effects (headless C++20 rules only).
  - `TideBoard.cpp` save/resume round-trip in Unreal (forbidden file, documented verbatim in Section 4).
  - Endless survival under all 12 special twists (`Twists[1..12]`) beyond the `Piggy bank` `Deal()` hang repro.

## Exact build & proof commands

```sh
# Full guard check (must print 'good' on all 6 lines)
bash harness/tide/check.sh

# Build endless_report & run deterministic bug checks (Drain, Dealt precision, Deal hang)
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -Wall -Wextra -Wshadow -Werror=shadow -pthread -I$S harness/tide/endless_report.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/endless_report9
timeout 2 /tmp/endless_report9 checks

# ThreadSanitizer check on concurrent WaveAt(51..200) and multi-threaded endless play
g++ -std=c++20 -O1 -g -fsanitize=thread -Wall -Wextra -Wshadow -pthread -I$S harness/tide/endless_report.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/endless_tsan
/tmp/endless_tsan race 8 200 && /tmp/endless_tsan robots 4 0 0 30 2

# Curves & Wave-200 stress benchmark
for L in 0 1 2 3; do /tmp/endless_report9 curve 0 $L 200; done; /tmp/endless_report9 curve 12 3 200
/tmp/endless_report9 stress 0 3 200 1
/tmp/endless_report9 stress 12 3 200 1

# 200-game seeded endless survival sweeps (befa6b4a, Game.Begin receives Seed)
/tmp/endless_report9 robots 200 <map> <level> 200 <bot> 8119 /tmp/befa_raw.csv
TIDE_SHOP=1 /tmp/endless_report9 robots 200 12 3 200 <bot> 8119 /tmp/befa_raw.csv
```

## 1. Does endless play get harder evenly?

**No.** Measured on `befa6b4a` (`Grades` health `.35 / .62 / .75 / .83`, `Late` `.05 / .046 / .031 / .037` in `TideIslands.h:85`), endless difficulty has four structural discontinuities:

### 1a. Huge sawtooth drops at 20-wave lap boundaries and mid-lap spikes

`WaveAt()` (`TideWaves.cpp:233-244`) repeats the last 20 written waves (`W31–W50` on standard islands; `W11–W30` on The King's Stage), adding `+Lap` bosses and scaling non-boss counts by `min(80, Count * (1 + 0.25 * Lap))` with gaps down to `0.28 s`:

| Island (Storm, `befa6b4a`) | Transition | From Total HP | To Total HP | Ratio | Why |
|---|---|---:|---:|---:|---|
| Sunscreen Bay | W50 `The perfect wave` → W51 `Beach party` | 865k | 318k | **0.37×** | End of Storm → Lap 1 breather (50 plain Surfers) |
| Sunscreen Bay | W185 `Black sky` → W186 `Iron chef` | 47.6M | **137.1M** | **2.88×** | 162 high-HP non-bosses (`Pans` + `Heavy` + `Leader`), 0 bosses |
| Sunscreen Bay | W186 `Iron chef` → W187 `Fruit salad` | 137.1M | 54.3M | **0.40×** | Melons + Twins replace armoured Pans |
| Sunscreen Bay | W190 `The perfect wave` (26 bosses) → W191 `Beach party` | 80.4M | 20.1M | **0.25×** | Lap 8 reset (and **0.15×** of W186 five waves earlier!) |
| The King's Stage | W186 `Last line of knights` → W187 `Gouda is back` | 91.0M | 17.3M | **0.19×** | Heavy armoured wave → light boss + rollers wave |
| The King's Stage | W188 `A short silence` → W189 `Red carpet` | 12.5M | 57.2M | **4.59×** | Plain Nippers → 11 bosses + Leaders + Chains + Hunters |

### 1b. Non-boss HP scales cubically `O(W³)` while boss HP scales quadratically `O(W²)`

`TideDefense.cpp:207` multiplies `1 + Grades[Level].Late * (Wave - 8)` **only on `!U.Boss()`**, while bosses use the slower quadratic coefficient (`0.012 W²` vs `0.028 W²`) AND are scaled down by `RoadBossScale = clamp(Length / Pace / 3200, 0.42, 1.0)`. Ordinary `Pots and pans` overtakes `Surfer king`:

| Island & Level (`befa6b4a`) | First wave non-boss > boss in same wave | First wave `Pans` > `Surfer king` | W200 `Pans` HP | W200 `Surfer king` HP | W200 `Pans / King` |
|---|---:|---:|---:|---:|---:|
| Sunscreen Bay — Easy | W58 | W110 | 748,852 | 413,029 | **1.81×** |
| Sunscreen Bay — Medium | W58 | W118 | **1,230,426** | 731,651 | **1.68×** |
| Sunscreen Bay — Hard | W78 | W167 | 1,052,430 | 885,062 | **1.19×** |
| Sunscreen Bay — Storm | W78 | W143 | 1,357,687 | 979,468 | **1.39×** |
| The King's Stage — Storm | W84 | W109 | 1,318,523 | 734,568 | **1.79×** |

At Wave 190 on Sunscreen Bay Storm (`The perfect wave`, 26 bosses), all 26 bosses combined make up only **16.0%** (`12.8M`) of the wave's `80.4M` HP; the other **84.0%** (`67.5M`) is ordinary riders.

### 1c. Uncapped `Late` makes Medium endless non-bosses tankier than Hard from Wave 33 onward

In `TideIslands.h:85`, `Grades[Medium].Late = 0.046` vs `Grades[Hard].Late = 0.031`. Because `TideDefense.cpp:207` does not cap `Wave - 8` at `Last()`, Medium non-boss HP (`0.62 × (1 + 0.046 × (W - 8))`) overtakes Hard (`0.75 × (1 + 0.031 × (W - 8))`) at **Wave 33** (three waves into Medium endless) and is **+16.9% higher than Hard by Wave 200** (`1,230,426` vs `1,052,430`, though Hard surfers still walk 10% faster).

### 1d. Hard wall once tower scaling caps out

- Tower DPS caps at T6 (`5.0×`) + merges (`1.15×`) + 22 prizes (finished by Wave 110) + board capacity (~34–47 towers), while wave HP grows `O(W³)` (`HP/CumXP` rises from `48.9` at W50 to `503.2` at W200 on Storm).
- `Armour` grows linearly (`16 × (1 + 0.05 W) = 176` on Thermidor, `121` on Pans at W200), stripping 80% of non-Spine/non-Heat damage; `Gouda.Ring` grows linearly (`24 + W/2 = 124` at W200).
- Only percentage-HP effects (`Whirlpool B3/B4 Drain`, `Bank B6` Tax Audit, `Prize::Straw`, `Gnorman`, island events) keep scaling past Wave 100.

## 2. When does endless end for each robot? (200 games per cell, `befa6b4a`)

Measured on merged `befa6b4a` with per-game `Seed` passed to `Game.Begin(Map, Level, 0, Seed)` (`MaxWave = 200`). `WaveHeld` is the last completed wave (matching `Task::Wave` in `TideCareer.cpp:67`; `0` if defeated on Wave 1). Standard wave counts are `20 / 30 / 40 / 50` on standard islands and `30` on all levels of The King's Stage.

### 2a. Bare career (no workshop, no souvenirs — 200 games each)

| Island | Level | Bot | Reached Endless | All games: p10 / med / mean / p90 / max | Endless-only: p10/med/p90/max | Top kill waves |
|---|---|---:|---:|---|---|---|
| Sunscreen Bay | Easy | 0 | 99.5% | 43 / **99** / 91.7 / 123 / 143 | 43/99/123/143 | W104:30 W120:28 W100:28 W124:19 |
| Sunscreen Bay | Medium | 0 | 56.0% | 19 / **34** / 34.5 / 43 / 103 | 34/39/63/103 | W40:51 W44:17 W20:15 W24:13 |
| Sunscreen Bay | Hard | 0 | 14.0% | 9 / **24** / 28.6 / 45 / 119 | 43/59/99/119 | W40:33 W20:24 W13:14 W14:13 |
| Sunscreen Bay | Storm | 0 | 0.5% | 6 / **13** / 16.3 / 29 / 79 | 79/79/79/79 | W20:28 W13:20 W9:20 W14:16 |
| Sunscreen Bay | Storm | 1 | 25.5% | 17 / **39** / 59.1 / 183 / 200 | 59/159/200/200 | W40:30 W20:18 W44:15 W30:13 |
| Sandcastle | Medium | 0 | 34.5% | 12 / **24** / 24.6 / 39 / 63 | 33/34/43/63 | W35:35 W25:19 W24:14 W40:13 |
| Sandcastle | Hard | 0 | 0.5% | 5 / **13** / 16.7 / 34 / 59 | 59/59/59/59 | W13:24 W9:19 W35:17 W14:15 |
| Sandcastle | Storm | 0 | 0.0% | 3 / **8** / 9.8 / 21 / 34 | -/-/-/- | W7:28 W13:26 W6:24 W4:19 |
| Sandcastle | Storm | 1 | 13.0% | 12 / **34** / 34.7 / 59 / 143 | 54/63/94/143 | W40:40 W35:28 W29:17 W44:14 |
| Sandcastle | Storm | 2 | 88.5% | 43 / **154** / 143.5 / 200 / 200 | 114/163/200/200 | W164:13 W135:12 W184:10 W124:10 |
| Four Winds | Hard | 0 | 11.0% | 9 / **17** / 22.1 / 42 / 83 | 42/56/79/83 | W16:24 W20:18 W11:17 W22:16 |
| Four Winds | Storm | 0 | 0.0% | 6 / **12** / 13.9 / 21 / 39 | -/-/-/- | W11:30 W14:29 W13:22 W7:18 |
| Four Winds | Storm | 1 | 15.0% | 9 / **21** / 32.1 / 79 / 119 | 59/85/103/119 | W22:28 W20:24 W32:11 W11:11 |
| The King's Stage | Hard | 0 | 9.0% | 3 / **7** / 14.0 / 25 / 76 | 35/44/64/76 | W8:50 W9:23 W25:22 W6:21 |
| The King's Stage | Storm | 0 | 1.0% | 1 / **6** / 7.5 / 15 / 44 | 35/35/35/44 | W6:41 W8:38 W9:22 W2:20 |
| The King's Stage | Storm | 1 | 58.0% | 7 / **43** / 46.7 / 104 / 165 | 42/64/105/165 | W65:30 W45:24 W23:23 W105:14 |
| The King's Stage | Storm | 2 | 99.5% | 144 / **164** / 162.3 / 184 / 200 | 144/164/184/200 | W165:62 W145:58 W185:40 W125:10 |

Key survival findings:
- **Medium endless really IS tougher than Hard (confirming Section 1c):** Once Bot 0 reaches endless, its endless-only survival is lower on Medium than on Hard across standard islands (e.g. Sunscreen Bay and Sandcastle in the table above).
- **Defeats cluster on repeating lap spikes:** `mod 20 == 4` (`Pushy parents`: W64/W84/W104/W124) and `mod 20 == 0` (`Everyone's favourite boss`: W60/W80/W100/W120) on standard islands, and `mod 20 == 5` (`The whole staff`: W65/W85/W105/W145/W165/W185) on The King's Stage.
- **Why strong bots push to Wave 200+ on long islands (and what happens past Wave 200):** Combining `Whirlpool B3/B4 Drain` (30% execute), `Bank B6` (34%/10% Max HP), `Guard` evening healing (+1–3 lives/wave), and the `Whirlpool B6` / `Guard A6` / `Ramp B6` `Along` resets (`TideAttack.cpp:878, 891, 897`) lets Bot 2 survive past Wave 200 on long islands. In a 4-game ceiling probe up to `MaxWave = 400` on Sunscreen Bay Storm (`9ecd36d3`, `/tmp/endless_report robots 4 0 3 400 2`), Bot 2 finally died at **W164, W224, and W269** (median **223**), while seed `8119` **stalled permanently at Wave 280** (`> 600 s` game time with 9 units left — see Section 3a).

### 2b. Full workshop + all 12 souvenirs (`TIDE_SHOP=1` — 200 games each)

| Island | Level | Bot | Reached Endless | All games: p10 / med / mean / p90 / max | Endless-only: p10/med/p90/max | Top kill waves |
|---|---|---:|---:|---|---|---|
| The King's Stage | Storm | 0 | 46.0% | 8 / **24** / 33.2 / 64 / 84 | 43/44/76/84 | W45:42 W25:29 W23:24 W9:19 |
| The King's Stage | Storm | 1 | 84.5% | 22 / **104** / 100.4 / 164 / 200 | 44/124/164/200 | W125:34 W23:25 W145:23 W105:20 |

## 3. Does anything overflow, freeze, or get slow by Wave 200?

### 3a. Correctness bugs, freezes, and numeric audit up to Wave 200+

| Check / Quantity | Status | Measured value / repro at W1..200+ | Fix / notes |
|---|---|---|---|
| `WaveAt()` endless `Made` map (`TideWaves.cpp:230`) | **Fixed (data race, merged)** | TSan `WARNING: data race` on concurrent `WaveAt(>50)` | Guarded with `static std::mutex`; TSan 8 threads W51..200 + multi-threaded sim = 0 warnings |
| `Match::Deal()` under Piggy bank (`TideRules.cpp:71-84`) | **Fixed (infinite loop, merged)** | Hangs forever (`exit=124`) at 19th prize (Wave 95 endless) | Counts eligible prizes first; Check 3 returns cleanly after 19 deals |
| `Structure::Dealt` (`TideDefense.h:147`) | **Fixed (precision loss, merged)** | Hits `2,206,846,720` (`> INT_MAX`) at W200; `float` drops hits `< 128` | Changed to `double`; Check 2 passes `50000/50000` at `2.2e9` |
| `Whirlpool B3/B4 Drain` (`TideAttack.cpp:351-357`) | **Fixed (`1e6f` cap, merged)** | At W175 Storm (`Floats` Pans `923k–1.0M` HP): `KillsDelta=0` before | Scaled to `std::max(1.e6f, U.Health * 16.f)`; Check 1 `KillsDelta=1` PASS |
| `Whirlpool B6`/`Ramp B6`/`Guard A6` (`TideAttack.cpp:878,891,897`) | **Reported (infinite wave stall)** | `Sandcastle Storm Bot 2 seed 8120 W184 pack 5` & `Sunscreen Bay Storm Bot 2 seed 8119 W280 pack 9` (`> 600 s`) | Direct `Along` resets inside `Use()` run outside `Step()` and bypass `U.Mood()` anti-stall (`TideDefense.cpp:331-335`); reported rather than edited so Storm balance is untouched |
| `TideBoard.cpp:156,215,229` save/load `int(T.Dealt)` | **Reported (forbidden file)** | Overflows `int32` at `2.21B` -> wraps negative | Exact replacement in Section 4 below |
| `Coins` / `Popped` / `Ids` / `Saved` | Safe to W200 | `Coins` `156k–275k`, `Popped` `30.6k`, `Ids` `~31k`, `Saved` `1,062` | Far below `2.14e9` (`int32`) |
| `Match::Time` / `Book.Clock` (`float`) | Safe to W200 | `13,092 s` (~3.6 h) at W200; ULP `~1 ms` (`bBeat` 2 Hz intact) | No drift by W200; degrades only past ~Wave 1,500+ |
| `Pack` / `Things` / `Effects` / `Coming` / `Parcels` | Bounded (0 leaks) | Peak `Pack=330`, `Things=168`, `Effects=614`, `Coming=0`, `Parcels<=2` | All pruned every tick; 0 NaN/Inf/negative alerts across 200 waves |
| `WaveAt` cache key (`Number * 13 + Map`) | Safe to W200 | `2,612` at W200 | Overflows only at wave `165,191,049` |

### 3b. CPU speed & single-frame hitches by Wave 200 (before vs after)

Measured with `/tmp/endless_report stress` (`Invincible=true`, Bot 2 full defense to Wave 200 on `9ecd36d3`, before/after `a573150b` and `fef4ccb8`, both now merged into `befa6b4a`). Zero gameplay drift verified on exact stress totals (`Time=13092.1 s, Coins=156498, Popped=30608, Towers=47`) and 24-game win rates:

| Scenario | Total W1–200 time | W10 (`ms` / `us/frm`) | W50 (`ms` / `us/frm`) | W150 (`ms` / `us/frm`) | W190 (`ms` / `us/frm`) | W200 (`ms` / `us/frm`) | Worst single frame (`MaxUs`) |
|---|---:|---|---|---|---|---|---:|
| Sunscreen Bay Storm — Bot 2 (47 towers), **BEFORE** (`9ecd36d3`) | **55.15 s** | 13.3 / 13.2 | 67.8 / 37.4 | 1283.0 / 389.4 | 1240.0 / 367.8 | 1020.0 / 237.9 | **41.18 ms** (W174) |
| Sunscreen Bay Storm — Bot 2 (47 towers), after `TideAttack` (`a573150b`) | **41.91 s** | 17.6 / 17.6 | 65.5 / 36.1 | 718.6 / 218.1 | 917.9 / 272.3 | 765.5 / 178.6 | **21.91 ms** (W181) |
| Sunscreen Bay Storm — Bot 2 (47 towers), after `TideAttack` + `TideHeroes` (`fef4ccb8`) | **34.81 s** | 13.3 / 13.3 | 62.5 / 34.4 | 632.9 / 192.1 | 776.3 / 230.3 | 638.5 / 148.9 | **6.13 ms** (W130; 0.7–3.5 ms W157–200) |
| The King's Stage Storm — Bot 2 (34 towers), **BEFORE** (`9ecd36d3`) | **34.12 s** | 11.2 / 13.4 | 57.2 / 30.0 | 504.7 / 238.2 | 1111.5 / 342.4 | 348.6 / 162.6 | **9.09 ms** (W163; 5.68 ms W200) |
| The King's Stage Storm — Bot 2 (34 towers), **AFTER** (`fef4ccb8`) | **23.34 s** | 10.2 / 12.2 | 48.9 / 25.7 | 413.8 / 195.3 | 672.1 / 207.1 | 222.7 / 103.9 | **4.47 ms** (W40; 0.53 ms W200) |

Root causes fixed:
1. **`Match::Drop()` + `Match::Route()` (`TideHeroes.cpp`):** Once 47 towers filled Sunscreen Bay (Wave 157+), `Drop()` called full 5,184-cell Dijkstra + `Sees()` `Route(From, P)` up to 60 times inside one frame, causing `14–41 ms` hitches every wave. Single-BFS reachability + cached `OnRoad`/bounding-box `BuildOpen()` reduced W157–200 worst frames to `0.7–3.5 ms`.
2. **`Crab B6` / `Perform()` / `Decoy B` / `Support()` (`TideAttack.cpp`):** Eliminated O(`Pack²`) inner `Near()` allocations (`330` vectors per Crab B6 shot) and 48+/0.2 s vector churn in `Support()`, cutting W1–200 CPU time by 24% alone (`-36.9%` combined).
3. **Unreal render loop note (`TideCrew.cpp:471-476`, read-only):** Computes per-surfer crowd density via an O(`Pack²`) loop (`108,900` pairs at `Pack = 330`) every render frame; sorting by `(Way, Along)` like `Match::Elbow()` would cut this to O(`Pack log Pack`).

## 4. Needed changes in forbidden files (not edited per Rule 7)

All four items below are in `Game/Source/WipeoutBuggy/TideBoard.cpp` (line numbers verified on `befa6b4a`):

1. **Prevent `int32` overflow of `T.Dealt` on save/resume (`TideBoard.cpp:156, 215, 229`):**
   - At Wave 200, `T.Dealt` reaches `2,206,846,720 > INT_MAX`. `int(T.Dealt)` wraps negative, breaking tower ranking in `TideCard.cpp:306-307` after Resume.
   - **`TideBoard.cpp:156`** — change field 13 from `%d` / `int(T.Dealt)` to `%lld` / `static_cast<long long>(T.Dealt)`:
     ```cpp
     Kept += FString::Printf(TEXT("|%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%d,%d,%d,%d,%d,%d,%d"),T.Type,T.A,T.B,int(T.Pos.X),int(T.Pos.Y),T.Paid,T.Merge,T.Mate.Type,T.Mate.A,T.Mate.B,int(T.Prefer),T.Kills,static_cast<long long>(T.Dealt),T.Star,T.Role,T.Level,T.Learned,int(T.Under),T.Goal[0],T.Goal[1]);
     ```
   - **`TideBoard.cpp:215`** and **`TideBoard.cpp:229`** — replace `T.Dealt = float(K(12));` with:
     ```cpp
     T.Dealt = double(FCString::Atoi64(*Of[12]));
     ```
2. **Deal the Wave-`Last()` prize and save the run when entering Endless (`TideBoard.cpp:352`):**
   - On winning Wave `Last()` (always a multiple of 5: `20/30/40/50`), `TideDefense.cpp:378` skips `Deal()` while `State == Phase::Won`, and `Forget()` clears the save. Clicking "Keep going" (`GoOn`) never calls `Game.Deal()` or `Keep()`, delaying the earned prize by 1 wave and losing the Endless run if the player quits before the next save.
   - **`TideBoard.cpp:352`** — replace `Game.Endless = true; Game.State = Tide::Phase::Ready;` with:
     ```cpp
     Game.Endless = true; Game.State = Tide::Phase::Ready; Game.Deal(); Keep();
     ```
3. **Fix off-by-one in `Farthest[Island][Level]` on defeat (`TideBoard.cpp:113-118`):**
   - On defeat during Wave `W`, `Game.Wave` is `W` instead of `W - 1` waves held (as `TideCareer.cpp:67` counts), recording "Farthest: wave 51" when Wave 51 was lost.
   - **`TideBoard.cpp:113-118`** — replace with:
     ```cpp
     const int Stars = StarsNow(), Held = Game.State == Tide::Phase::Lost ? FMath::Max(0, Game.Wave - 1) : Game.Wave;
     if (Best[Island][Level] >= Stars && Farthest[Island][Level] >= Held && bSaved) return;
     const int Before = Wins();
     const unsigned Had = Tide::Earned(AllStars());
     Best[Island][Level] = FMath::Max(Best[Island][Level],Stars);
     Farthest[Island][Level] = FMath::Max(Farthest[Island][Level],Held);
     ```
4. **Extend F1 "Wave to try" slider for deep endless testing (`TideBoard.cpp:774, 778`):**
   - **`TideBoard.cpp:774`** — raise max from `60` to `250`:
     ```cpp
     P.Number(TEXT("Wave to try"),TEXT(""),NAME_None,1,1,250,0,[] { return double(Jump); },[](double V) { Jump = int(V); }).Starts(1);
     ```
   - **`TideBoard.cpp:778`** — mark `Endless = true` when jumping past `Last()`:
     ```cpp
     P.Action(TEXT("Go to that wave on the board"),[] { if (auto* B = Live; B && !B->bSetup) { B->Game.Skip(Jump); if (Jump > B->Game.Last()) B->Game.Endless = true; B->bPaused = false; } });
     ```

