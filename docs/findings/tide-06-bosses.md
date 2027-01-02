# Tower Defense — Job 6: Bosses and Their Moves

- **Base commit:** `9ecd36d3fc97d6db4b5ae91fb151c026e141418d` (`origin/claude/project-thread-u5ix0m`)
- **Branch:** `tide-jobs/06-bosses-vm6`
- **Measuring harness:** [`harness/tide/bosses.cpp`](../../harness/tide/bosses.cpp) (commit `66754e96`)
- **Rule checks:** `/tmp/towers` -> `all checks passed` (zero `-Wshadow` warnings on all modified files)

---

## Executive Summary

Every boss (10 bosses, 14 moves) in `TideRiders.cpp`, `TideAttack.cpp`, `TideDefense.cpp`, and `TideHeroes.cpp` was audited across all 13 islands, all 4 difficulty levels (`Easy`, `Medium`, `Hard`, `Storm`), three crew styles (`Skill 1` average / parked car, `Skill 2` careful / driven car, `Skill 3` careful + actively obeying boss signs), and a controlled counter probe (`bosses signs 12`) comparing passive fire against car ram (`+Ram`), Backwash (`+Sea`), tower/hero ability (`+Abil`), and Giant fan (`+Fan`).

**What was wrong (5 clear bugs — fixed in 5 separate commits):**
1. **Surf van `Doors open` (`TideRiders.cpp:151, 177`)** — Sign says `"Now everything hurts him more"` only during the `0.8s` warning window, yet `U.Soft` was `0` (`softAtWarn = 0%` across >15,000 starts) until *after* the sign vanished.
2. **Lord Thermidor flip (`TideAttack.cpp:188-192`)** — Pushing him onto his back (`U.Tilt > 130`) set `Soft = 3; Held = 3` without calling `Break(U)`, so he finished `Snip` and `Butter` while upside down (13–26 times per 208 games).
3. **Board giant front shield during `Smash` (`TideAttack.cpp:137`)** — His tip says `"Hit him hard while he lifts the board, and he drops it"`, yet his `0.4x` front damage reduction stayed active during `Smash` windup, cutting head-on car ram breaks to `32/65` (49%) on Hard and `26/77` (34%) on Storm.
4. **Board giant `Smash` aiming at empty air (`TideRiders.cpp:454`)** — Checked for any tower within `260px` of `U.Pos` (even behind him) before smashing `Ahead(70)` with radius `165px`, causing 20–28% of all landed Smashes to hit empty air (`noTowerInWide` = 21/77 Easy, 26/94 Med, 30/123 Hard, 15/77 Storm; total `Zero%` = 36–43%).
5. **`Steady` immunity ignored by boss targeting and `Packing`, plus suitcases lingering between waves (`TideRiders.cpp:191, 432`; `TideAttack.cpp:898`)** — Max Volume (`"stay awake"`) and Lifeguard B4 (`"can't be put out of action"`) were respected by `Daze()` and island events, but ignored by `Tower()` (causing `Snip` to waste 11–19% of landings on immune towers) and by `Land(Packing)` (packing 6/51 immune `Steady` towers on Hard). `Evening()` also reset `T.Asleep = 0` without clearing `T.bPacked = false`.

**Moves that couldn't be stopped as their sign said or rarely/never mattered (9 proposed changes — each in its own `Proposal:` commit):**
1. **`Grip` missing on Backwash, abilities, and merged tricks (`e518a1a8`)** — `TideRiders.cpp:148` states `"Usual fire alone isn't enough. An ability, the Backwash, a merged tower's trick or the car is."` Yet only the car ram (`TideHeroes.cpp:288`) set `Grip = 5`; Backwash, tower/hero abilities, and merged tricks all hit at `Grip = 1`, breaking only 7–28% of moves on Hard/Storm. Proposed: Backwash `Grip = 4`, tower/hero abilities `Grip = 3`, merged tricks `Grip = 2.5`.
2. **Lord Thermidor `Butter` (`Pour`) Grit bar (`5e6a776a`)** — Sign says `"Push them while they slip"` (not `"Hit him hard"`), yet it showed a 1.3s yellow Grit bar against 40–56 Armour (only 8–14% broken by ordinary crews). Proposed: exclude `Pour` from Grit (`1e9f`) like `Doors` and `Dive`.
3. **Lord Thermidor `Snip` windup (`ef45b12c`)** — Shortest hard-hit windup (`1.7s`) paired with highest Armour (`40–56`), yielding 13% Skill 1 break rate on Hard/Storm. Proposed: `1.7s -> 2.2s`.
4. **Big Brenda `Wings` (`Flap`) almost never triggered (`53402f29`)** — Required both `Did % 3 == 2` and a ground trap within `250px` on that exact tick, else skipped for 18s (only 10 starts across 48 `signs 12` games; 0–14 landings per 208 games in Skill 2; 0–4 in Skill 3), and ignored nearby slowed/held allies even though `Land(Flap)` clears them. Proposed: trigger whenever `U.Did >= 2` and traps or slowed/held allies are in range, and clarify sign (`"Hit her hard, or she clears traps and slows"`).
5. **Cuckoo Klaus `Midnight` never triggered on Easy and stalled on interrupts (`15b5caf2`)** — `11s` cooldown + `3s` windup meant 0 starts on Easy across all 624 games (Skill 1/2/3), and `Break()` never incremented `U.Did`, so interrupting `On the hour` prevented `Midnight` completely (`0/62`, `0/69`, `0/75` in `+Ram`). Proposed: `11s -> 8.5s` cycle and `if (Was == Strike) ++U.Did;` in `Break()`.
6. **Planet Gouda wasted turns and overly long `Big breath` (`d5ef976f`)** — When `Did % 2 == 1` and `Ring >= 12`, Gouda executed `else ++U.Did;` and sat idle for `8.5s` (~20% of her turns wasted). Meanwhile `Big breath` (`2.8s`) was auto-broken by passive fire 68–100% of the time. Proposed: perform `Hop` instead of idling when `Ring >= 12`, and tighten `Big breath` to `2.3s`.
7. **Shark rider `Dive` misses towers and `Soft` window too brief (`66c01777`)** — ~40% of Dives landed with no tower inside `Wide = 120` (`tooFar = 38–43%`), and her post-dive `Soft = 1.2s` was shorter than most tower fire intervals (`1.4–2.5s`) despite her tip `"Save the big hits for when she's there."` Proposed: `Wide 120 -> 155`, `Soft 1.2s -> 2.0s`.
8. **Excess Baggage `Packing` sign (`e3a45d0b`)** — Shows an interruptible yellow Grit bar (`0.085 * Max`), yet its sign only said `"Drive there to free the tower"`. Proposed: `"Hit him hard, or drive there to free it"`. (Note: Excess Baggage is `Tough` against `Blow`, so car ram deals `0.35x` to his Grit bar; driving to the suitcase frees the tower reliably, with `unreachable = 0` across all 13 islands.)
9. **Storm W50 Surfer king Grit cap (`39f86f10`)** — At Storm W50, Surfer king has ~46,450 HP -> `Grit = 3,948`, exceeding a full-speed level-12 car ram (`~2,300`, breaking only `37/60` = 62% in `+Ram`). Proposed: cap Grit at `std::min(U.Max * .085f, 2200.f)`.

---

## Commit List (`tide-jobs/06-bosses-vm6`)

| Commit | Kind | Summary |
|---|---|---|
| `66754e96` | Harness | Add `harness/tide/bosses.cpp` (`games`, `signs`, `detail`) |
| `d906aa0c` | Bug fix | Surf van: soften during `Doors open` windup while sign is shown (total `Soft` unchanged at `1.8s`) |
| `e83ad19f` | Bug fix | Lord Thermidor: `Break(U)` when pushed onto his back |
| `1bd6a016` | Bug fix | Board giant: drop front shield (`0.4x`) while lifting board for `Smash` |
| `b99ab46f` | Bug fix | Board giant: only start `Smash` when a tower is within `Stunts[Smash].Wide` of `Mark` |
| `0a8e8b84` | Bug fix | Boss targeting & `Packing`: respect `T.Steady`; clear `T.bPacked` in `Evening()` |
| `e518a1a8` | Proposal | Give Backwash (`4x`), abilities (`3x`), and merged tricks (`2.5x`) `Grip` against boss Grit |
| `5e6a776a` | Proposal | Exclude Lord Thermidor's `Butter` (`Pour`) from Grit bar to match its sign |
| `ef45b12c` | Proposal | Widen Lord Thermidor's `Snip` windup (`1.7s -> 2.2s`) |
| `53402f29` | Proposal | Let Big Brenda's `Wings` trigger reliably for nearby traps or slowed/held allies |
| `15b5caf2` | Proposal | Let Cuckoo Klaus reach `Midnight` (`8.5s` cycle, advance clock on `Strike` break) |
| `d5ef976f` | Proposal | Stop Planet Gouda wasting turns when `Ring >= 12`, tighten `Big breath` (`2.8s -> 2.3s`) |
| `66c01777` | Proposal | Widen Shark rider `Dive` radius (`120 -> 155`) and post-dive `Soft` (`1.2s -> 2.0s`) |
| `e3a45d0b` | Proposal | Clarify Excess Baggage `Packing` sign to match its interruptible Grit bar |
| `39f86f10` | Proposal | Cap boss Grit at `2200` so Storm W50 Surfer king stays stoppable |
| `4454f230` | Proposal | Advance Cuckoo Klaus clock on `Midnight` break too so `Midnight` does not repeat back-to-back |

---

## Balance & Win-Rate Verification (≥ 200 Games Each)

Build command:
```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/play.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/play
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/towers.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers
g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/bosses.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/bosses
```

Win-rate commands (16 games × 13 islands = **208 games** per cell):
- Average Medium: `/tmp/play 16 1 1 1 -1 1 1`
- Average Hard: `/tmp/play 16 1 1 1 -1 1 2`
- Average Storm: `/tmp/play 16 1 1 1 -1 1 3`
- Careful Hard: `/tmp/play 16 1 1 1 -1 2 2`

| Bot / Level | Target | Baseline (`9ecd36d3`) | Bug Fixes Only (`0a8e8b84`) | + All Proposals (`39f86f10`) |
|---|---|---|---|---|
| Average (`bot 1`) Medium (208 games) | ~81% | median **75%** (mean 72.2%) | median **75%** (mean 72.1%) | median **75%** (mean 75.1%) |
| Average (`bot 1`) Hard (208 games) | ~62% | median **62%** (mean 57.7%) | median **56%** (mean 55.5%) | median **56%** (mean 55.8%) |
| Average (`bot 1`) Storm (208 games) | ~14% | median **12%** (mean 16.0%) | median **12%** (mean 16.0%) | median **12%** (mean 14.5%) |
| Careful (`bot 2`) Hard (208 games) | 88–100% | median **100%** (mean 98.9%, range 93–100%) | median **100%** (mean 99.0%, range 87–100%) | median **100%** (mean 100.0%, range 100–100%) |

(Per-island 16-game win rates at `39f86f10`: Med `81, 93, 75, 62, 87, 87, 87, 75, 81, 56, 62, 56, 75`; Hard `43, 37, 81, 56, 68, 56, 56, 68, 75, 56, 56, 18, 56`; Storm `18, 6, 18, 12, 0, 18, 25, 0, 6, 12, 31, 6, 37`; Careful Hard `100` on all 13 islands. Commit `4454f230` only changes `++U.Did` after an interrupted `Midnight` and passed `/tmp/towers` -> `all checks passed`.)

---

## Controlled Sign Counter Probe (`/tmp/bosses signs 12`) — Before vs After

Command: `/tmp/bosses signs 12` (12 runs per boss × level × counter mode; ordinary Skill 1 crew at each boss's natural wave).

| Boss | Level / Wave | `Fire` (before -> after) | `+Ram` (before -> after) | `+Sea` Backwash (before -> after) | `+Abil` (before -> after) |
|---|---|---|---|---|---|
| **Surf van** (`Charge`) | Easy W10 | 5/12 -> 5/10 | 10/10 -> 9/9 | 11/11 -> 10/10 | 4/10 -> 6/10 |
| | Med W10 | 5/19 -> 5/16 | 20/20 -> 25/25 | 12/18 -> **25/25** | 7/18 -> 8/17 |
| | Hard W10 | 7/25 -> 5/26 | 32/32 -> 33/33 | 14/24 -> **35/35** | 14/29 -> 13/28 |
| | Storm W10 | 7/31 -> 8/29 | 35/35 -> 36/36 | 14/25 -> **38/38** | 12/31 -> 13/29 |
| **Kite captain** (`Swoop`) | Easy W20 | 4/32 -> 4/29 | 4/32 -> 4/29 (aloft) | 9/27 -> **14/24** | 10/27 -> 9/26 |
| | Med W20 | 0/41 -> 0/39 | 0/41 -> 0/39 (aloft) | 7/34 -> **28/40** | 7/38 -> 10/41 |
| | Hard W20 | 2/43 -> 5/41 | 2/43 -> 5/41 (aloft) | 6/41 -> **34/45** | 7/40 -> 9/42 |
| | Storm W20 | 4/44 -> 3/40 | 4/44 -> 3/39 (aloft) | 6/37 -> **35/46** | 7/38 -> 9/37 |
| **Board giant** (`Smash`) | Easy W20 | 10/49 -> 14/38 | 37/42 -> 30/31 | 24/43 -> **35/35** | 12/46 -> 17/37 |
| | Med W20 | 6/71 -> 14/62 | 38/52 -> **42/43** | 14/59 -> **48/48** | 11/68 -> 18/56 |
| | Hard W20 | 4/84 -> 8/66 | 32/65 (49%) -> **53/53 (100%)** | 13/64 -> **52/52** | 11/75 -> 18/56 |
| | Storm W20 | 7/89 -> 10/71 | 26/77 (34%) -> **65/66 (98%)** | 9/79 (11%) -> **58/63 (92%)** | 8/86 -> 13/66 |
| **Lord Thermidor** (`Snip`) | Med W30 | 11/35 -> 12/28 | 41/45 -> 28/31 | 15/34 -> **29/35 (83%)** | 10/31 -> 10/27 |
| | Hard W30 | 6/41 -> 8/36 | 49/53 -> 49/52 | 8/36 -> **27/42 (64%)** | 10/36 -> **17/38 (45%)** |
| | Storm W30 | 4/47 -> 10/35 | 47/56 -> 39/44 | 3/41 (7%) -> **17/39 (44%)** | 6/43 -> **17/38 (45%)** |
| **Big Brenda** (`Wings`) | Easy W20 | 0/1 -> 5/11 | 1/1 -> **11/11** | 1/1 -> **10/10** | 0/1 -> 4/11 |
| | Med W20 | 0/2 -> 2/14 | 4/4 -> **14/14** | 1/2 -> **12/12** | 0/2 -> 6/15 |
| | Hard W20 | 0/4 -> 4/19 | 6/6 -> **17/17** | 0/3 -> **14/14** | 0/3 -> 6/17 |
| | Storm W20 | 0/3 -> 4/31 | 4/4 -> **23/23** | 0/3 -> **24/24** | 0/3 -> 4/28 |
| **Excess Baggage** (`Packing`) | Med W30 | 7/67 -> 7/62 | 37/51 -> 38/54 (Tough:Blow) | 12/57 -> **57/57 (100%)** | 11/59 -> 10/55 |
| | Hard W30 | 1/71 -> 5/71 | 39/60 -> 38/58 (Tough:Blow) | 9/60 -> **60/60 (100%)** | 8/70 -> 11/63 |
| | Storm W30 | 3/84 -> 4/78 | 49/81 -> 44/76 (Tough:Blow) | 3/83 (4%) -> **45/78 (58%)** | 9/78 -> 10/67 |
| **Cuckoo Klaus** (`Strike` / `Mid`) | Med W30 | 10/55, 6/18 -> 14/56, 3/23 | 61/62, **0/0** -> 24/24, **44/44** | 9/44, 11/22 -> **24/35, 39/45** | 10/51, 6/20 -> 14/52, 8/25 |
| | Hard W30 | 9/53, 4/19 -> 12/56, 9/29 | 66/69, **0/0** -> 24/24, **48/48** | 10/48, 8/22 -> **25/38, 43/50** | 11/51, 8/21 -> 14/51, 15/30 |
| | Storm W30 | 2/50, 8/23 -> 10/57, 12/32 | 74/75, **0/0** -> 22/24, **58/58** | 11/54, 10/24 -> **29/39, 52/60** | 5/50, 7/22 -> 14/53, 18/34 |
| **Planet Gouda** (`Hop` / `Inhale`) | Med W30 | 4/16, 0/1 -> 9/23, 5/6 | 33/33 -> 30/30 | 35/35 -> 35/35 | 9/19 -> 11/22, 6/6 |
| | Hard W30 | 2/18, 3/3 -> 7/21, 4/4 | 34/34 -> 28/29 | 27/31 -> **37/37** | 9/21 -> 10/21, 4/5 |
| | Storm W30 | 4/21, 4/6 -> 8/28, 4/6 | 35/35 -> 35/37 | 22/29 -> **40/40** | 10/24 -> 10/27, 4/4 |
| **Surfer king** (`Big wave`) | Easy W30 | 13/36 -> 12/37 | 35/35 -> 35/35 | 16/36 -> **39/39 (100%)** | 16/36 -> 15/35 |
| | Med W30 | 10/41 -> 14/43 | 42/42 -> 40/40 | 15/42 -> **29/41 (71%)** | 15/41 -> 17/41 |
| | Hard W40 | 6/75 -> 16/64 | 69/69 -> 64/64 | 12/64 (19%) -> **48/62 (77%)** | 10/68 (15%) -> **29/61 (48%)** |
| | Storm W50 | 11/59 -> 39/55 | 37/60 (62%) -> **58/58 (100%)** | 12/57 (21%) -> **55/57 (96%)** | 12/59 (20%) -> **42/54 (78%)** |

(Note: `Shark rider` `Dive` and `Surf van` `Doors open` are unbreakable by design (`Grit = 1e9f`) and omitted from Grit counts; `Lord Thermidor` `Butter` is also `Grit = 1e9f` after `5e6a776a`, and its occasional 1–7 breaks in `POST` come cleanly from flipping him onto his back via `e83ad19f`. Commit `4454f230` additionally advances Klaus's clock on `Midnight` breaks so `+Ram` alternates `On the hour` -> `On the hour` -> `Midnight` instead of repeating `Midnight`.)

---

## Full-Game Move Audit (`/tmp/bosses games 16 1` & `/tmp/bosses detail 8`) — Before vs After

Commands: `/tmp/bosses games 16 1` (208 games/level across all 13 islands, Skill 1) and `/tmp/bosses detail 8` (104 games/level × Skill 1 & Skill 3).

| Metric | Easy (before -> after) | Medium (before -> after) | Hard (before -> after) | Storm (before -> after) |
|---|---|---|---|---|
| **Surf van** `Doors open` `softAtWarn` | 0% -> **100%** | 0% -> **100%** | 0% -> **100%** | 0% -> **100%** |
| **Thermidor** flips during windup | 1/5 -> **0/5** | 13/68 -> **0/75** | 17/98 -> **0/82** | 16/70 -> **0/72** |
| **Board giant** `Smash` `noTowerInWide` (`detail 8`) | 21/77 -> **0/45** | 26/94 -> **0/53** | 30/123 -> **0/79** | 15/77 -> **0/55** |
| **Board giant** `Smash` `Zero%` / `Brk%` (`games 16 1`) | 43.0% / 30.1% -> **11.4% / 48.7%** | 43.1% / 21.8% -> **7.6% / 39.9%** | 35.6% / 12.4% -> **11.7% / 30.6%** | 42.3% / 12.9% -> **10.6% / 21.4%** |
| **Thermidor** `Snip` `allSteady` (`detail 8`) / `Brk%` | 0 / 66.7% -> **0 / 66.7%** | 9 / 22.9% -> **1 / 38.6%** | 2 / 13.2% -> **0 / 31.8%** | 4 / 13.3% -> **0 / 23.3%** |
| **Excess Baggage** `Packing` on `Steady` (`detail 8`) | 0/14 -> **0/10** | 1/48 -> **0/56** | 6/51 -> **0/37** | 0/15 -> **0/14** |
| **Big Brenda** `Wings` starts (`games 16 1`) | 8 -> **41** | 14 -> **70** | 13 -> **70** | 18 -> **58** |
| **Cuckoo Klaus** `Midnight` starts (`games 16 1`) | 0 -> **12** | 37 -> **71** | 33 -> **49** | 31 -> **34** |
| **Cuckoo Klaus** died before `Midnight` (`detail 8`) | 8/8 (100%) -> **2/8 (25%)** | 10/22 -> **5/26** | 10/20 -> **6/20** | 4/12 -> **2/10** |
| **Planet Gouda** wasted idle turns (`Ring>=12`, `detail 8`) | 4 -> **0** | 14 -> **0** | 17 -> **0** | 7 -> **0** |
| **Shark rider** `Dive` `Tw/Lnd` (`games 16 1`) | 0.44 -> **0.59** | 0.43 -> **0.58** | 0.38 -> **0.55** | 0.40 -> **0.58** |
| **Surfer king** `Big wave` Skill 1 `Brk%` (`games 16 1`) | 33.3% -> 32.6% | 21.6% -> **32.4%** | 18.4% -> **35.1%** | 20.9% -> **43.9%** |

---

## UI / Forbidden-File Notes (Not Edited)

- **`Game/Source/WipeoutBuggy/TideShelf.cpp:193-203`** (forbidden file, read-only): When two or more bosses wind up at the same time (e.g., Wave 25/33/39/42/50, Boss Parade, or The King's Stage Wave 30), the `for (const auto& U : Game.Pack)` loop returns on the first winding-up boss (`return;` at line 202). Picking the boss with the smallest remaining `U.Wind` (most urgent move) — or preferring a boss with `U.GritFull < 1e8f` over an unbreakable `Doors`/`Dive`/`Pour` sign — prevents an unbreakable `Doors open` on Surf van #1 from hiding an interruptible `Charge` or `Big wave` on Surf van #2 / Surfer king:
  ```cpp
  // TideShelf.cpp:193 (suggested replacement for single-loop first-match)
  const Tide::Unit* Urgent = nullptr;
  for (const auto& U : Game.Pack)
      if (U.Boss() && U.Health > 0 && U.Plan > 0 && U.Wind > 0)
          if (!Urgent || (U.GritFull < 1e8f && Urgent->GritFull >= 1e8f) || ((U.GritFull < 1e8f) == (Urgent->GritFull < 1e8f) && U.Wind < Urgent->Wind))
              Urgent = &U;
  if (Urgent) { const auto& U = *Urgent; ... }
  ```

---

## What Stays Unproven

1. **Visual & audio readability in Unreal (`/Game/Maps/Tide`):** Whether the red ground warning circle, yellow Grit bar, and entrance/move banners read clearly at real frame rates and camera angles (including at-the-wheel view) was not tested in Unreal.
2. **Human reaction timing & at-the-wheel driving:** The harness tests bots polling at 2 Hz (`Act()` every 0.5s) and instant controlled probes (`bosses signs 12`), not human mouse/gamepad reaction times or manual steering with `Match::Steer()`.
3. **Endless waves beyond Wave 50:** Endless scaling (`Wave > 50`, multiple overlapping bosses with `Lap` scaling) was not stress-tested with 200-game sweeps; the `2200` Grit cap guarantees late Endless bosses remain stoppable rather than scaling Grit past any single ability or ram.
4. **Kite captain `Swoop` with a Fan placed directly on his path:** In `bosses signs 12`, `+Fan` placed one `0/3` Fan at a random high-coverage spot, which grounded Kite captain whenever he entered its range (preventing `Swoop` entirely there); when he swooped outside that Fan's radius, the Fan could not reach him. Code inspection (`TideAttack.cpp:436`, `TideRiders.cpp:393`) confirms any Fan hit sets `U.Low >= 2.5s` and immediately calls `Break(U)` on the next tick.
