# Tower Defense Job 8: Special Rules, Game of the Day, and Island Jobs

- **Branch:** `tide-jobs/08-special-rules-and-jobs-vm4`
- **Base commit:** `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`
- **Scope:** Every special rule (`Twists[1..12]`) across all 13 islands and all 4 difficulties (`L0`–`L3`), Game of the Day (`Daily(Day)`), and all 52 island jobs (`Jobs[13][4]` in `TideCareer.cpp`).
- **Methodology:** Every win rate and completion rate below uses at least **200 seeded games** via `harness/tide/audit_rules_jobs.cpp`, plus full rule verification via `harness/tide/towers.cpp` (`all checks passed`) and normal-play median verification via `harness/tide/play.cpp`. No number/balance tuning was mixed into bug-fix commits.

---

## 1. Bugs Found and Fixed (One Commit Each)

All 5 bug fixes are pure logic fixes (no balance number changes). Each has a deterministic regression check in `harness/tide/towers.cpp` verified to fail before the fix and pass after (`all checks passed`).

1. **Lifeguard B6 `Rescue` infinite stealth loop (`Game/Source/WipeoutBuggy/TideRiders.cpp:518`)** — commit `1f7970bc`
   - **What was wrong:** `Match::Rescue()` reset a surfer back to `Along = 0` without revealing it (`U.Shown` stayed `<= 0`). Under `Piggy bank` Hard (Sunscreen Bay, game 0, wave 11), 3 Tier-6 Lifeguards rescued an unseen `Cardboard sneak` 8 times each (24 full laps, stalling >900 s).
   - **Change:** Set `U.Shown = 1.e6f;` inside `Match::Rescue()`.
   - **Proof:** Regression check in `harness/tide/towers.cpp` fails before and passes after; `/tmp/towers rules 1 2` (`Piggy bank` Hard game 0 wave 11) completes cleanly instead of stalling.

2. **`Match::Elbow` permanent Sandcastle jam (`Game/Source/WipeoutBuggy/TideDefense.cpp:185, 201`)** — commit `0ac348d1`
   - **What was wrong:** `Match::Elbow()` put stationary `Stays` units (`Sandcastle`, `Egg`) into `Queue` and shoved `Back` backward without multiplying by `Back.Mood()`. On `Sandcastle` wave 35 (`Whole new town`: 14 Castle builders + 6 Worried mums), newly spawned sandcastles shoved walkers backward indefinitely even at `Stuck = 9.0` (`Mood() == 0`) while Worried mums healed them forever. Reproduced in 200-game Hard runs of `Piggy bank` (`map=8, seed=63353`) and `Locals only` (`map=8, seed=475141`).
   - **Change:** Exclude `U.Is(Stays)` from `Elbow()`'s queue and multiply backward `Along` push by `Back.Mood()`.
   - **Proof:** Two regression checks in `harness/tide/towers.cpp` fail before and pass after; `Stuck` count drops from `1 -> 0` in both 200-game Hard runs (`Piggy bank` L2 `bot 1` and `Locals only` L2 `bot 1`).

3. **`Special delivery` missing from `Match::Blind()` (`Game/Source/WipeoutBuggy/TideRules.cpp:118-123`)** — commit `6441a271`
   - **What was wrong:** `Special delivery` (`Rule().Boxes`) boxes every fifth non-boss, non-`Stays` surfer starting on wave 1 (`TideRiders.cpp:70`), but `Match::Blind()` only checked `Visitors[G.Type].Is(Hides)` (which first appears on wave 11), so waves 1–10 gave no stealth warning.
   - **Change:** Include `Rule().Boxes && !Visitors[G.Type].Is(Chief | Stays)` in `Match::Blind()` and return `Sneak` so the HUD displays the box warning and suggests Lighthouse / Sea Urchin.
   - **Proof:** Regression check in `harness/tide/towers.cpp` fails before and passes after.

4. **`No breaks` stops chaining on fast clears & `Evening()` wipes mid-fight state (`Game/Source/WipeoutBuggy/TideDefense.cpp:316-329`, `TideAttack.cpp:881-899`, `harness/tide/towers.cpp:655-666`)** — commit `d23bb280`
   - **What was wrong:**
     - If a wave cleared within 5 s of its last spawn (`Pack.empty()` while `WaveAge <= Calm + 5`), `bOn` was `false`, so `if (bOn) Send();` did not run and the game paused indefinitely in `Phase::Ready`.
     - When waves did overlap (`!Pack.empty()`), `Match::Evening()` still zeroed `W->Wait`, `W->Ramp`, `W->Rush`, `T.Special`, `T.Asleep`, `T.Hurry`, `T.Loud`, and `T.Caught` mid-fight — waking up suitcased/lullabied/avalanched towers for free and wiping active ramp-up/buffs.
     - `TideDefense.cpp:326` cleared `Act.Age = -1` without `Act.Leaps.clear(); Support();`, stranding `Short Cut` leapers or leaving `Sandstorm`'s `0.8f` range penalty until the next `Regroup`.
   - **Change:** Separate `bKeep` (chain `Send()` under `Nonstop`) from `bOn` (advance while `!Pack.empty()`), guard `Evening()`'s per-wave combat resets behind `Pack.empty()`, call `Act.Leaps.clear(); Support();` when ending an active event, and reset the stuck-wave counter per wave in `harness/tide/towers.cpp:Games()`.
   - **Proof:** Two regression checks in `harness/tide/towers.cpp` fail before and pass after. 200-game `No breaks` win rates before -> after:
     - `bot 1` Hard (L2): `68.5% -> 67.0%` (avg wave `36.5 -> 35.8`, avg life `13.8 -> 13.4`)
     - `bot 1` Storm (L3): `23.5% -> 19.5%` (avg wave `32.3 -> 30.1`, avg life `3.6 -> 2.9`)
     - `bot 2` Hard (L2): `99.5% -> 98.0%` (now below `Just play` `98.5%`)
     - `bot 2` Storm (L3): `87.5% -> 86.5%` (below `Just play` `89.0%`)

5. **Winning-wave payout omitted from `Book.Richest` (`Game/Source/WipeoutBuggy/TideDefense.cpp:324`)** — commit `3787f3aa`
   - **What was wrong:** `Match::Step()` updated `Book.Richest = std::max(Book.Richest, Coins)` at line 236, before adding the wave-end payout `Coins += Saved` (line 323) and setting `State = Phase::Won` (line 327). In Unreal (`TideBoard.cpp:474`), once `Game.Finished()` is true `Game.Advance()` is never called again, so XP earned on the winning wave never counted toward `Task::Rich` jobs (`Money in the bank`, `Treasure chest`).
   - **Change:** Add `Book.Richest = std::max(Book.Richest, Coins);` right after `Coins += Saved;`.
   - **Proof:** Single-60 Hz-frame regression check in `harness/tide/towers.cpp` fails before and passes after.

---

## 2. Forbidden-File UI / Text Bugs (Not Edited — Exact Replacements)

Per rule (7), these files were not modified:

1. **`Game/Source/WipeoutBuggy/TidePaint.cpp:692` — `Small crew` counts the hero in `"Crew X / 8"`**
   - Current:
     ```cpp
     P.Text(Game.Rule().Most ? FString::Printf(TEXT("Crew  %d / %d"),int(Game.Towers.size()),Game.Rule().Most) : FString(TEXT("Towers")),{Left+210,39},EFont::Sign,45,Mustard,EAlign::Center);
     ```
   - Problem: `Game.Towers.size()` includes the hired driver/hero, so `Small crew` shows `"Crew  1 / 8"` with 0 towers and `"Crew  9 / 8"` at the 8-tower cap.
   - Replacement:
     ```cpp
     P.Text(Game.Rule().Most ? FString::Printf(TEXT("Crew  %d / %d"),Game.Built(),Game.Rule().Most) : FString(TEXT("Towers")),{Left+210,39},EFont::Sign,45,Mustard,EAlign::Center);
     ```

2. **`Game/Source/WipeoutBuggy/TideShelf.cpp:235` — `No breaks` prize screen shows wave + 1**
   - Current:
     ```cpp
     P.Text(FString::Printf(TEXT("%d waves held!"),Game.Wave),{Mid,150},EFont::Black,86,Mustard,EAlign::Center,9);
     ```
   - Problem: Under `No breaks`, `TideDefense.cpp:328-329` calls `Deal()` and then `Send()`, incrementing `Game.Wave` before the prize modal renders, so it displays `"6 waves held!"`, `"11 waves held!"`, etc.
   - Replacement:
     ```cpp
     P.Text(FString::Printf(TEXT("%d waves held!"),Game.State == Tide::Phase::Running ? Game.Wave - 1 : Game.Wave),{Mid,150},EFont::Black,86,Mustard,EAlign::Center,9);
     ```

3. **`Game/Source/WipeoutBuggy/TideShelf.cpp:102` and `:108` (minor Game of the Day text/wave note)**
   - Line 102 says Game of the Day plays "without souvenirs", omitting that the workshop is also disabled (`TideClub.cpp:42`).
   - Line 108 uses `Tide::Grades[D.Level].Waves` instead of `Tide::WavesOn(D.Map, D.Level)` (harmless today only because `Daily()` excludes `The King's Stage`).

4. **`Game/Source/WipeoutBuggy/TideBoard.cpp:239` — `Resume()` does not recompute `Game.Support()` after restoring tower tiers/merges/prizes**
   - Current: lines 221–226 call `Game.Build()` (which runs `Support()` on tier-0 unmerged towers) and *then* restore `T.A`, `T.B`, `T.Merge`, `T.Mate`; line 239 calls `Game.Deal()` without calling `Game.Support()`.
   - Problem: Immediately after resuming a saved game (between waves), Clamantha A4 coupons (`T.Cheap`), Lighthouse B2/B6 sight (`T.Sight`), Fan B2 updraft (`T.High`), and Max Volume auras are missing until 0.2 s into the next wave — so pre-wave upgrades overpay and `Match::Blind()` can show false warnings.
   - Replacement: add `Game.Support();` right before `Game.Deal();` on line 239.

---

## 3. Special Rules Audit (200 Games Each Across All 13 Islands)

Command:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/audit_rules_jobs.cpp \
  $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/audit_rules_jobs
/tmp/audit_rules_jobs rules 200
```

### 3.1 Summary Matrix (`Won%` across 200 games per rule/level; `No breaks` shows post-fix numbers)

| Rule | `bot 1` L0 | `bot 1` L1 | `bot 1` L2 | `bot 1` L3 | `bot 2` L0 | `bot 2` L1 | `bot 2` L2 | `bot 2` L3 | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Just play` (baseline) | 99.5% | 88.0% | 50.5% | 7.5% | 100.0% | 99.5% | 98.5% | 89.0% | Baseline |
| `Pay cut` (0.8x XP) | 99.5% | 55.0% | 20.5% | 0.5% | 100.0% | 95.0% | 95.0% | 56.0% | Solid challenge; very tight on L3 |
| `Piggy bank` (all XP upfront) | 99.5% | 82.5% | **73.0%** | **36.0%** | 100.0% | 98.5% | **99.5%** | **90.5%** | **TRIVIAL / BACKWARDS on L2–L3 & King's Stage** |
| `No breaks` (nonstop) | 100.0% | 87.0% | **67.0%** | **19.5%** | 100.0% | 99.0% | 98.0% | 86.5% | **EASIER for `bot 1` on L2–L3** (early payout + mid-wave shopping); near-baseline for `bot 2` |
| `Big trouble` (+45% large/boss HP) | 99.0% | 62.5% | 25.5% | 3.5% | 100.0% | 98.5% | 95.5% | 71.0% | Well-calibrated challenge |
| `Hot sand` (+30% speed) | 100.0% | 68.5% | 28.0% | 2.5% | 100.0% | 98.5% | 94.5% | 77.0% | Well-calibrated challenge |
| `Special delivery` (1/5 boxed) | 89.5% | 60.0% | 38.0% | 3.5% | 100.0% | 100.0% | 99.0% | 84.5% | **TRIVIAL for `bot 2`** (1 Lighthouse neutralizes it); harsh on unaware players until Blind() fix |
| `Boss parade` (boss every 5 waves) | 100.0% | 74.0% | 41.0% | 6.0% | 100.0% | 100.0% | 99.0% | 87.0% | **NEAR-TRIVIAL for `bot 2`** (-2% vs baseline on Storm) |
| `Small crew` (max 8 towers) | 98.0% | 83.0% | **64.0%** | **14.5%** | 100.0% | **100.0%** | **99.0%** | **94.0%** | **TRIVIAL / BACKWARDS** — easier than `Just play` on L2–L3 for BOTH bots! |
| `Wind and water` (5 towers) | 100.0% | 63.5% | 22.5% | 1.5% | 100.0% | 98.0% | 96.5% | 84.0% | Good challenge; tough for `bot 1` on L2–L3 (no Light/Urchin), winnable for `bot 2` |
| `Locals only` (7 towers, Fan only anti-air) | 96.0% | 73.0% | 53.0%* | 9.0% | 99.5% | 92.5% | 91.5% | 64.0% | Hard on Rush Hour Storm (`11.0%` over 200 games for `bot 2`; `Fan` is only anti-air) |
| `Lucky dip` (6 random towers) | 100.0% | 74.5% | 37.0% | 2.5% | 100.0% | 96.5% | 94.0% | 72.5% | Good challenge (Bend() guarantees flyer + crowd towers) |
| `No mercy` (1 life, Pure) | 44.5% | 9.0% | 1.0% | **0.0%** | 99.0% | 59.5% | 33.0% | **2.5%** | **NEAR-IMPOSSIBLE on Storm** (`bot 1` 0.0%, `bot 2` 2.5%; see per-island audit below) |

*\*`Locals only` L2 `bot 1` was 48.5% (1 stuck) before the Elbow fix and 53.0% (0 stuck) after.*

### 3.2 Trivial / Backwards Special Rules — Root Causes

1. **`Piggy bank` (`TideRules.cpp:16`, `Purse = { 3600, 7000, 13000, 20000 }`):**
   - Normal earned XP across the 12 standard islands is ~`4,180` (L0), ~`7,370` (L1), ~`12,380` (L2), ~`19,240` (L3).
   - On Hard and Storm, `Piggy bank` gives **more total XP than normal (+5% on Hard, +4% on Storm), all upfront on wave 1**, allowing immediate Tier-5/6 towers and merges from wave 1!
   - Worse, **`The King's Stage` has 30 waves on EVERY difficulty** and normally earns **~9,200 XP** on all 4 levels (`9,264 / 9,224 / 9,184 / 9,184`). Because `Purse[Level]` ignores `WavesOn(Map, Level)`, `The King's Stage` gets **-61% XP on Easy (3,600)** and **+118% XP on Storm (20,000 -> 100% win rate for `bot 1` on Storm with zero workshop!)**.
   - Proposed direction (not applied, balance call): scale `Purse` down (e.g. ~75–85% of normal total income) and scale by `WavesOn(Map, Level) / Grades[Level].Waves` so `The King's Stage` is consistent across levels.

2. **`Small crew` (`TideRules.cpp:22`, `Most = 8`):**
   - Makes Hard and Storm **easier than `Just play` for both bots** (`bot 1`: Hard `64.0%` vs `50.5%`, Storm `14.5%` vs `7.5%`; `bot 2`: Storm `94.0%` vs `89.0%`).
   - Why: Capping at 8 towers prevents unfocused builds from spreading XP thin across 14–17 under-upgraded towers, and unlimited merging (`Merge` reduces `Built()` by 1) lets 8 slots hold 16 towers' worth of weapons!
   - Proposed direction: lower `Most` to `5` or `6` so the cap actually constrains late-game coverage.

3. **`No breaks` (`TideDefense.cpp:316-329`):**
   - Even after fixing the fast-clear pause and mid-fight `Evening()` reset bugs, `No breaks` still pays full wave-clear XP, Clamantha rent/A6 free upgrades, Hero XP, and Lifeguard heals **5 s after spawning finishes** while the previous wave is still fighting. That early cash + heal boost offsets much of the overlap pressure (`bot 2` Storm `86.5%` vs `89.0%` `Just play`).
   - Note: In `audit_rules_jobs.cpp`, `bot 1` also shops every 2 s mid-wave under `No breaks` (mirroring `towers.cpp:641`) vs only between waves under `Just play`, which accounts for part of `bot 1`'s `67.0%` vs `50.5%` gap.
   - Proposed direction: shorten the overlap delay (`Calm + 5` -> `Calm + 2` or overlap while spawning) and/or delay wave-end payout until that wave's surfers actually finish or arrive.

4. **All 12 rules on Easy (L0) & `Special delivery` / `Boss parade` for careful play:**
   - On Easy (L0), **11 of 12 rules are 100.0% (200/200)** for `bot 2` (`Locals only` 99.5%, `No mercy` 99.0%). Because island medals (`TideBoard.cpp:110`) can be earned on Easy, every medal except `No mercy` is effectively guaranteed on Easy.
   - `Special delivery` (`bot 2` L1 100%, L2 99%, L3 84.5%) and `Boss parade` (`bot 2` L1 100%, L2 99%, L3 87.0%) barely move careful win rates once countered.

### 3.3 Impossible / Near-Impossible Special Rule Combinations

- **`No mercy` on Storm (L3):** `bot 1` **0.0% (0/200)** (avg wave 8.7), `bot 2` **2.5% (5/200)** (avg wave 20.6). Also note the rule text (`"One life. No selling, no backwash, no Clamantha."`) does not mention that `Pure = true` ALSO disables **all 5-wave prizes, all crates, Lifeguard tank healing, and the Life Ring souvenir**.
- **`Locals only` on `Rush Hour` Storm (L3):** `Locals only` allows only `Fan` against flyers (`Without({ Fan, Volume, Urchin, Crab, Shirt, Signpost, Bank })`) on a 2-road opposite-ends map with heavy flyers.

#### Per-Island 200-Game Storm (`L3`) Deep Dives

Command: `/tmp/audit_rules_jobs rule-island <rule> <level> 200 <bot> [fromMap] [toMap]`

| Island | `No mercy` L3 (`bot 2`, all 13) | `Locals only` L3 (`bot 2`, spot) | `Piggy bank` L3 (`bot 1`, spot) |
|---|---:|---:|---:|
| Sunscreen Bay | 4.0% (8/200, avg w25.3) | — | 35.5% (71/200, avg w45.7) |
| Rubber Ring | 7.0% (14/200, avg w31.8) | — | 42.5% (85/200, avg w46.0) |
| Lazy River | 1.0% (2/200, avg w20.6) | — | — |
| Cactus Crossing | 2.5% (5/200, avg w23.9) | — | — |
| Flip-Flop | 7.0% (14/200, avg w18.3) | — | — |
| Twin Piers | 0.5% (1/200, avg w17.2) | 54.5% (109/200, avg w34.6) | — |
| Low Tide | 0.5% (1/200, avg w15.4) | — | — |
| Slippery Slope | 0.5% (1/200, avg w22.4) | — | — |
| Sandcastle | **0.0%** (0/200, avg w20.5) | — | — |
| Rush Hour | **0.0%** (0/200, avg w15.2) | **11.0%** (22/200, avg w20.5) | — |
| Short Cut | 3.0% (6/200, avg w18.8) | 96.5% (193/200, avg w49.1) | — |
| Four Winds | **0.0%** (0/200, avg w20.0) | 47.5% (95/200, avg w36.6) | — |
| The King's Stage | 12.5% (25/200, avg w15.4/30) | — | **100.0%** (200/200, avg w30.0/30) |

- Under `No mercy` Storm (`L3`), **3 islands hit 0.0% (0/200)** for `bot 2` (`Sandcastle`, `Rush Hour`, `Four Winds`), and 3 more sit at `0.5%` (1/200).
- Under `Locals only` Storm (`L3`), `Rush Hour` is harsh (`11.0%`, 22/200) because `Fan` is the only anti-air tower on a 2-road opposite-ends map, but not impossible.
- Under `Piggy bank` (`bot 1`), `The King's Stage` is literally inverted by difficulty: **Easy (`L0`, 3,600 XP) wins 86.5% (173/200)** while **Storm (`L3`, 20,000 XP) wins 100.0% (200/200)**.

---

## 4. Game of the Day (`Daily(Day)`) Audit

Command: `/tmp/audit_rules_jobs daily 200` (`TideRules.cpp:99-106`, `TideClub.cpp:42`).

- **Structure (verified across days `0..9999`):**
  - Covers all **12 main islands** evenly (`833–834` times each; **never picks `The King's Stage`** because `Throne = 12`).
  - Weekly difficulty rhythm: **2 Easy (L0), 4 Medium (L1), 1 Hard (L2)** per 7-day week; **never Storm (L3)**.
  - Covers all **12 special rules** evenly (`833–834` times each; never `Just play`).
  - No consecutive repeated island or consecutive repeated rule. Total unique `(Map, Level, Play)` triples: `12 * 3 * 12 = 432`.
  - Souvenirs and workshop are both disabled (`TideClub.cpp:42`, `TideBoard.cpp:411`).
- **Hardest and easiest Hard Daily combinations (200 games each, `bot 2`, zero workshop/souvenirs):**
  - **Hardest (brutal, still non-zero for careful bot):**
    - `Rush Hour` L2 `No mercy`: **7.0% (14/200)**, avg wave 22.6
    - `Four Winds` L2 `No mercy`: **12.5% (25/200)**, avg wave 25.9
    - `Short Cut` L2 `No mercy`: **21.5% (43/200)**, avg wave 24.9
    - `Sunscreen Bay` L2 `No mercy`: **33.5% (67/200)**, avg wave 28.1
    - `Slippery Slope` L2 `No mercy`: **37.5% (75/200)**, avg wave 32.8
  - **Trivial Hard Dailies:**
    - `Short Cut` L2 `Piggy bank`: **100.0% (200/200)**
    - `Four Winds` L2 `Piggy bank`: **99.5% (199/200)**
    - `Short Cut` L2 `Wind and water`: **99.5% (199/200)**
    - `Short Cut` L2 `Hot sand` / `Special delivery`: **98.5% (197/200)** each
    - All Easy Dailies tested (`Sunscreen Bay` L0 `Piggy bank` / `No breaks` / `Small crew` / `Wind and water`): **100.0% (200/200)**.
  - **Verdict on Daily:** No Daily combination is mathematically impossible (since Storm is excluded), but Hard `No mercy` on `Rush Hour` (7.0%) and `Four Winds` (12.5%) with zero souvenirs/workshop/prizes/crates is an extreme difficulty spike compared to 90–100% on most other Hard Dailies.

---

## 5. All 52 Island Jobs Audit

All 52 island jobs (`Jobs[13][4]` in `Game/Source/WipeoutBuggy/TideCareer.cpp`) were audited across 200 seeded games each in 4 modes: passive `bot 1`, passive `bot 2`, targeted `bot 2` with empty workshop/souvenirs (`Tgt0`), and targeted `bot 2` with full workshop+souvenirs (`TgtFull`), at each job's minimum difficulty `L`.

### 5.1 `One trick pony` (`Flip-Flop` Easy, `Kinds == 1`) — All 15 Single Tower Kinds (200 Games Each)

Command: `/tmp/audit_rules_jobs kinds1 200`

| Tower Kind | Done% (200 games) | Avg Wave |
|---|---:|---:|
| Water cannon, Freezer, Giant fan, Lightning, Lighthouse, Lifeguard, Clamantha (7 kinds) | **100.0%** (200/200) | 20.0 |
| Tank Topps | 80.0% (160/200) | 19.5 |
| Auntie Ouch | 63.0% (126/200) | 18.9 |
| Max Volume | 58.5% (117/200) | 19.1 |
| Sublet | 54.0% (108/200) | 18.2 |
| Norbert | 49.5% (99/200) | 18.2 |
| Decoy | 46.5% (93/200) | 17.5 |
| Ramp tower | 45.0% (90/200) | 17.2 |
| Whirlpool | 43.5% (87/200) | 18.2 |

Every single one of the 15 tower kinds — even pure support towers (`Max Volume` 58.5%, `Clamantha` 100.0%) when paired with the hero/car — can complete `One trick pony` on Easy.

### 5.2 Complete 52 Island Jobs Table (200 Games Each)

Command: `/tmp/audit_rules_jobs jobs 200 <fromMap> <toMap>` (each row tests passive `bot 1`, passive `bot 2`, targeted `bot 2` with empty workshop/souvenirs `Tgt0`, and targeted `bot 2` with full workshop+souvenirs `TgtFull`, at the job's minimum difficulty `L`).

| Island | Job | Task | L | Pass B1 | Pass B2 | Tgt0 (Win%) | TgtFull (Win%) | Avg Has/Need | Avg Min |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Sunscreen Bay | Not a drop | Dry | 0 | 68.0% | **100.0%** | 100.0% (100%) | 100.0% (100%) | 0.0 / 0 | 7.1m |
| Sunscreen Bay | Joyride | Ram 100 | 0 | 0.0% | **91.5%** | 87.5% (100%) | 94.5% (100%) | 98.7 / 100 | 7.0m |
| Sunscreen Bay | Three's a crowd | Few 3 | 1 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 3.0 / 3 | 13.4m |
| Sunscreen Bay | First glue | Merge 1 | 0 | 0.0% | 3.5% | 100.0% (100%) | 100.0% (100%) | 1.0 / 1 | 7.2m |
| Rubber Ring | Simple tastes | Kinds 2 | 0 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 2.0 / 2 | 9.7m |
| Rubber Ring | Postman | Crates 12 | 0 | 0.0% | 9.5% | 100.0% (100%) | 100.0% (100%) | 12.0 / 12 | 10.2m |
| Rubber Ring | No tide today | NoSea | 1 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 0.0 / 0 | 21.0m |
| Rubber Ring | Round and round | Wave 35 | 1 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 35.0 / 35 | 25.0m |
| Lazy River | Before lunch | Quick 10m | 0 | 58.0% | **100.0%** | 100.0% (100%) | 100.0% (100%) | 398.6 / 600s | 6.7m |
| Lazy River | Day off for the driver | Hands | 1 | **82.0%** | 0.0% | 91.5% (92%) | 100.0% (100%) | 0.0 / 0 | 16.7m |
| Lazy River | Not a drop | Dry | 1 | 48.0% | **91.0%** | 91.0% (96%) | 99.5% (100%) | 1.1 / 0 | 13.7m |
| Lazy River | Money in the bank | Rich 1500 | 0 | 0.0% | 0.0% | 100.0%* | 100.0%* | 1500 / 1500 | 4.5m |
| Cactus Crossing | Bowling alley | Ram 250 | 1 | 0.0% | 0.0% | **1.0%** (99%) | **7.5%** (100%) | 154.7 / 250 | 13.5m |
| Cactus Crossing | Minimalist | Few 4 | 1 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 4.0 / 4 | 13.6m |
| Cactus Crossing | Hit and run | Topple 1 | 0 | 0.0% | 50.0% | 63.0%* | 80.0%* | 0.6 / 1 | 7.0m |
| Cactus Crossing | Two of a kind | Merge 2 | 0 | 0.0% | 0.0% | 99.0% (100%) | 100.0% (100%) | 2.0 / 2 | 7.4m |
| Flip-Flop | One trick pony | Kinds 1 | 0 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 1.0 / 1 | 8.9m |
| Flip-Flop | Not a drop | Dry | 1 | 32.5% | **99.0%** | 98.5% (100%) | 100.0% (100%) | 0.1 / 0 | 16.8m |
| Flip-Flop | Before dinner | Quick 14m | 1 | 0.0% | 1.5% | **6.0%** (98%) | 49.0% (100%) | 948.0 / 840s | 15.8m |
| Flip-Flop | Flip, flop, flip | Wave 45 | 1 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 45.0 / 45 | 28.5m |
| Twin Piers | Delivery service | Crates 20 | 1 | 0.0% | 0.5% | 100.0% (100%) | 100.0% (100%) | 20.0 / 20 | 10.9m |
| Twin Piers | Skeleton crew | Few 5 | 1 | 0.0% | 0.0% | 88.5% (88%) | 99.5% (100%) | 5.0 / 5 | 10.6m |
| Twin Piers | No tide today | NoSea | 1 | 0.0% | 0.0% | 99.5% (100%) | 100.0% (100%) | 0.0 / 0 | 10.9m |
| Twin Piers | Boss bumper | Topple 2 | 1 | 0.0% | 4.5% | **10.0%*** | **14.5%*** | 0.7 / 2 | 10.2m |
| Low Tide | High and dry | Dry | 1 | 7.0% | **87.0%** | 74.0% (94%) | 98.5% (100%) | 2.8 / 0 | 10.9m |
| Low Tide | Ebb and flow | Kinds 3 | 1 | 0.0% | 0.0% | 99.0% (99%) | 100.0% (100%) | 3.0 / 3 | 10.4m |
| Low Tide | Glue factory | Merge 3 | 1 | 0.0% | 2.0% | 90.0% (94%) | 100.0% (100%) | 2.8 / 3 | 10.5m |
| Low Tide | Demolition derby | Ram 300 | 1 | 0.0% | 0.0% | **0.0%** (98%) | **0.0%** (100%) | 139.5 / 300 | 10.8m |
| Slippery Slope | Small is beautiful | Small | 1 | 67.5% | **98.5%** | 99.5% (100%) | 100.0% (100%) | 0.0 / 0 | 14.1m |
| Slippery Slope | Ski lift | Quick 15m | 1 | 0.0% | **85.0%** | 97.5% (100%) | 100.0% (100%) | 811.7 / 900s | 13.5m |
| Slippery Slope | Snow day | Hands | 1 | **67.5%** | 0.0% | 93.0% (93%) | 100.0% (100%) | 0.0 / 0 | 17.5m |
| Slippery Slope | Not a drop | Dry | 2 | 9.0% | **98.0%** | 98.5% (100%) | 100.0% (100%) | 0.2 / 0 | 21.0m |
| Sandcastle | Simple tastes | Kinds 2 | 1 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 2.0 / 2 | 17.6m |
| Sandcastle | Airlift | Crates 24 | 1 | 0.0% | 0.0% | 99.0% (100%) | 99.5% (100%) | 24.0 / 24 | 17.2m |
| Sandcastle | Four towers | Few 4 | 2 | 0.0% | 0.0% | 48.5% (48%) | 90.0% (90%) | 4.0 / 4 | 28.4m |
| Sandcastle | Treasure chest | Rich 3000 | 1 | 0.0% | 0.0% | 42.0%* | 97.5%* | 2224.6 / 3000 | 8.0m |
| Rush Hour | Traffic warden | Ram 200 | 1 | 0.0% | 0.0% | **1.0%** (98%) | **9.0%** (100%) | 128.9 / 200 | 11.4m |
| Rush Hour | No tide today | NoSea | 2 | 0.0% | 0.0% | 92.0% (92%) | 100.0% (100%) | 0.0 / 0 | 16.2m |
| Rush Hour | Green wave | Quick 12m | 1 | 1.0% | **80.5%** | 75.0% (82%) | 100.0% (100%) | 674.0 / 720s | 11.2m |
| Rush Hour | All day long | Wave 50 | 1 | 0.0% | 0.0% | 95.0% (98%) | 99.5% (100%) | 49.5 / 50 | 23.2m |
| Short Cut | Small is beautiful | Small | 2 | 19.0% | 14.0% | 99.0% (99%) | 100.0% (100%) | 0.0 / 0 | 15.1m |
| Short Cut | Boss bumper | Topple 3 | 2 | 0.0% | 5.0% | 39.0%* | 51.5%* | 1.8 / 3 | 14.9m |
| Short Cut | Not a drop | Dry | 2 | 20.0% | **90.0%** | 85.5% (98%) | 99.0% (100%) | 1.3 / 0 | 15.0m |
| Short Cut | Glue factory | Merge 4 | 1 | 0.0% | 1.0% | 98.0% (100%) | 99.5% (100%) | 4.0 / 4 | 10.2m |
| Four Winds | Specialists | Kinds 3 | 2 | 0.0% | 0.0% | 100.0% (100%) | 100.0% (100%) | 3.0 / 3 | 14.4m |
| Four Winds | Hands off the wheel | Hands | 2 | **53.0%** | 0.0% | 90.5% (90%) | 100.0% (100%) | 0.0 / 0 | 16.0m |
| Four Winds | No tide today | NoSea | 2 | 0.0% | 0.0% | 91.0% (91%) | 98.5% (100%) | 0.0 / 0 | 15.0m |
| Four Winds | The perfect storm | Dry | 3 | 0.0% | 59.0% | 52.5% (82%) | 79.5% (98%) | 5.0 / 0 | 19.4m |
| The King's Stage | Crown jewels | Merge 4 | 0 | 0.0% | 4.0% | 99.0% (100%) | 100.0% (100%) | 4.0 / 4 | 14.0m |
| The King's Stage | Tip the crown | Topple 4 | 1 | 0.0% | 1.5% | 28.5%* | 49.0%* | 2.5 / 4 | 15.0m |
| The King's Stage | Court of six | Few 6 | 2 | 0.0% | 0.0% | 99.5% (100%) | 100.0% (100%) | 6.0 / 6 | 15.0m |
| The King's Stage | Royal flush | Dry | 2 | 13.5% | **93.0%** | 95.0% (100%) | 100.0% (100%) | 0.3 / 0 | 15.9m |

*\*`Rich`, `Topple`, and `Wave` do not require winning (`bWin = false` in `TideCareer.cpp:65-67`), so targeted runs stop as soon as the job triggers.*

### 5.3 Impossible / Near-Impossible Island Jobs (at Minimum Level `J.Level`)

All 52 island jobs are **possible** if a player is willing to play on Hard (`L2`) / Endless (`Topple`) or tailor their defense, **except `Low Tide — Demolition derby` on Medium (`L1`) with empty workshop (`0.0%`)**, which is a severe trap at its listed minimum difficulty `L1`:

1. **`Low Tide` — `Demolition derby` (`Ram 300`, `"on Medium or up"`):**
   - Medium `L1` normal defense: **`0.0%`** empty / **`0.0%`** full workshop (avg `139.5 / 300`).
   - Medium `L1` minimal exit-only defense (200 games each): **`0.0%`** empty (avg `182.9 / 300`, 75.5% win) / **`11.5%`** full workshop (avg `244.1 / 300`, 98.5% win).
   - **Why:** Medium on `Low Tide` spawns only **671 ground surfers** across 30 waves, so ramming 300 requires killing **44.7%** of all ground surfers with the car while still surviving.
   - **On Hard `L2` (40 waves, full workshop):** jumps to **`58.5%`** normal defense (avg `323.7 / 300`, 100% win) and **`64.0%`** minimal-exit defense (avg `333.3 / 300`, 73.0% win).

2. **`Cactus Crossing` — `Bowling alley` (`Ram 250`, `"on Medium or up"`) & `Rush Hour` — `Traffic warden` (`Ram 200`, `"on Medium or up"`):**
   - Both look nearly impossible under normal Medium defense (`1.0% / 7.5%` and `1.0% / 9.0%`) because towers steal ground kills before the car reaches 200–250 rams.
   - With **minimal exit-only defense on Medium `L1`** (200 games each): `Bowling alley` rises to **`26.5%`** empty / **`82.0%`** full (avg `285.3 / 250`); `Traffic warden` rises to **`9.5%`** empty / **`48.5%`** full (avg `189.8 / 200`).
   - On **Hard `L2`** (normal defense, full workshop, 200 games each): `Bowling alley` hits **`95.0%`** (avg `396.1 / 250`, 99.5% win) and `Traffic warden` hits **`85.5%`** (avg `299.8 / 200`, 97.5% win).

3. **`Twin Piers` — `Boss bumper` (`Topple 2`, `"on Medium or up"`):**
   - Medium `L1` (30 waves, no Endless): **`10.0%`** empty / **`14.5%`** full workshop (avg `0.7 / 2`).
   - **Why:** Medium's 3 bosses are wave 10 (`Crab`), wave 20 (`Captain` — **flies**, unreachable by the car unless grounded by `Fan`), and wave 30 (`Giant`). Without grounding `Captain`, there are only **2 ground bosses total** in a Medium game.
   - On **Hard `L2`** (no Endless, full workshop): **`90.5%`** (avg `2.85 / 2`); on **Medium `L1` + Endless** (up to wave 50): **`96.0%`** (avg `2.94 / 2`).

4. **`Flip-Flop` — `Before dinner` (`Quick 14m`, Medium `L1`):**
   - Generic bot (builds `Ice` which stalls waves): `6.0%` empty / `49.0%` full (avg `15.8m`).
   - Dedicated **zero-slow entrance-DPS build** (200 games each): **`10.0%`** empty (avg `15.32m`, best `12.50m`) / **`92.0%`** full workshop (avg `12.61m`, best `10.39m`). Very tough without workshop, clean and fair with zero-slow entrance DPS + workshop.

5. **Hard but Clearly Fair / Solvable Challenges:**
   - `Sandcastle` — `Four towers` (`Few 4`, Hard `L2`): `48.5%` empty / `90.0%` full.
   - `Four Winds` — `The perfect storm` (`Dry`, Storm `L3`): `52.5%` empty / `79.5%` full.
   - `The King's Stage` — `Tip the crown` (`Topple 4`, Medium `L1`): `28.5%` empty / `49.0%` full (`The King's Stage` spawns bosses every 3 waves).
   - `Short Cut` — `Boss bumper` (`Topple 3`, Hard `L2`): `39.0%` empty / `51.5%` full (rises to **`87.5%`**, avg `3.46 / 3`, on Hard `L2` + Endless up to wave 50).

### 5.4 Trivial / Passive Island Jobs

1. **All 3 `Task::Hands` jobs (`Lazy River` `Day off for the driver` `82.0%` PassB1, `Slippery Slope` `Snow day` `67.5%` PassB1, `Four Winds` `Hands off the wheel` `53.0%` PassB1):**
   - **Design/text mismatch (`TideCareer.cpp:35, 61`):** `Asks()` says `"Win without your driver beating anybody"`, but `Judge()` only checks `L.Rammed == 0` — NOT hero ranged shots or hero ability kills! Any player who simply hires a hero and doesn't drive over surfers completes all 3 jobs passively on their first normal win.
2. **Passive `Dry` jobs for careful play (`PassB2`):**
   - `Sunscreen Bay` `Not a drop` (`L0`): **100.0%**
   - `Flip-Flop` `Not a drop` (`L1`): **99.0%**
   - `Slippery Slope` `Not a drop` (`L2`): **98.0%**
   - `The King's Stage` `Royal flush` (`L2`): **93.0%**
   - `Lazy River` `Not a drop` (`L1`): **91.0%**
   - `Short Cut` `Not a drop` (`L2`): **90.0%**
   - `Low Tide` `High and dry` (`L1`): **87.0%**
3. **Other high-passive jobs (`PassB2` / `PassB1`):**
   - `Lazy River` `Before lunch` (`Quick 10m`, L0): **100.0%** `PassB2` (`58.0%` `PassB1`), avg `6.7m` vs `10m` cap.
   - `Slippery Slope` `Small is beautiful` (`Small`, L1): **98.5%** `PassB2` (`67.5%` `PassB1`).
   - `Sunscreen Bay` `Joyride` (`Ram 100`, L0): **91.5%** `PassB2`.
   - `Slippery Slope` `Ski lift` (`Quick 15m`, L1): **85.0%** `PassB2`.
   - `Rush Hour` `Green wave` (`Quick 12m`, L1): **80.5%** `PassB2`.
4. **Trivial `Rich` and `Kinds 1` jobs:**
   - `Lazy River` `Money in the bank` (`Rich 1500`, L0) and `Sandcastle` `Treasure chest` (`Rich 3000`, L1): `bWin = false` (`TideCareer.cpp:66`), so hoarding XP or selling all towers completes the job even in a lost game (`100.0%` / `97.5%`).
   - `Flip-Flop` `One trick pony` (`Kinds 1`, L0): all 15 tower kinds succeed at `43.5%–100.0%` (7 kinds at `100.0%`).

---

## 6. Verification & What Stays Unproven

### 6.1 Rule Checks (`harness/tide/towers.cpp`)
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/towers.cpp \
  $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers
/tmp/towers
```
Result: **`all checks passed`** (including all 5 new regression checks added for Bugs #1–#5).

### 6.2 Normal-Play Balance Medians (`harness/tide/play.cpp`, 20 runs x 13 islands = 260 games each)
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/play.cpp \
  $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/play
/tmp/play 20 1 1 1 -1 1 1   # bot 1 Medium (L1): median 75% (range 50%–95%, mean 73.8%)
/tmp/play 20 1 1 1 -1 1 2   # bot 1 Hard   (L2): median 60% (range 35%–80%, mean 58.8%)
/tmp/play 20 1 1 1 -1 1 3   # bot 1 Storm  (L3): median 10% (range  0%–35%, mean 11.9%)
/tmp/play 20 1 1 1 -1 2 2   # bot 2 Hard   (L2): median 100% (range 95%–100%, mean 97.7%)
```
No balance numbers were altered; all 5 commits are pure logic fixes.

### 6.3 What Stays Unproven
- **Unreal HUD / rendering / save-load UI:** The 4 forbidden-file issues (`TidePaint.cpp:692`, `TideShelf.cpp:235`, `TideShelf.cpp:102,108`, `TideBoard.cpp:239`) were audited by code inspection only; Unreal was not built or run.
- **Human manual driving micro:** Targeted `Ram` and `Topple` rates reflect the automated driving bot (`Steer()` + boost). A skilled human deliberately delaying tower builds or steering manually around boss last-hits can exceed the bot's `Topple` and `Ram` percentages, though the underlying ground-surfer and ground-boss counts (`671` ground surfers on `Low Tide` L1; only `2` non-flying bosses on `Twin Piers` L1) remain hard structural constraints.
- **Individual per-island 200-game splits for non-extreme rules:** All 13 rules were tested at 200 games/level across all 13 islands (~15–16 games/island/level); `No mercy` Storm (`L3`, `bot 2`) was additionally audited at 200 games on every single island (2,600 games), and `Locals only` Storm (`bot 2`) plus `Piggy bank` Easy/Storm (`bot 1`) were audited at 200 games on their extreme islands.
