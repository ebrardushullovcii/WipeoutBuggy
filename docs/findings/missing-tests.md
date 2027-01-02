# Missing Tests & Coverage Gaps (`Game/Source/WipeoutBuggy`)

Coverage audit and 10 new fast regression tests on `origin/next` (`66e7260bd`), branch `vm/missing-tests`, dated 2027-01-02 (agent work, not yet merged).

---

## 1. What GitHub CI Covers Today (Baseline on `66e7260bd`)

Built the headless harness with LLVM source-based line coverage (`make -C harness COV=1 build-cov/play -j$(nproc)` using `clang++ -O1 -fprofile-instr-generate -fcoverage-mapping`) and ran every test job from `.github/workflows/build-check.yml` with each job's exact map set:

- **`tests` job** (`Coast` only): `saves`, `mechanics`, `firsthour`, `problemzip`, `flyers`, `loot`, `risk`, `test_no_weapon.py`, `test_player_change.py`
- **`smoke` job** (`Coast` only): `smoke_check.py` (note: `evolution_comparison.py` is gated by `if: github.head_ref == 'audit/evolved-companions'`)
- **`flyers` job** (`Coast` only): `flyer_check.py`, `card_signs_check.py`, `surprises`, `specials`, `heights`
- **`saves` job** (all 8 defense maps `Coast,Redwater,Dam,Ship,Corn,Airport,Ski,Moon`): `saves --case=defense-maps` and `saves --case=continue_minute` (`HARNESS_RESUME_MODE=endless HARNESS_RESUME_AT=20`)
- **`play` job** (`Coast` only): `ci_rounds.py` parts 1–4 (`first-look.txt` and `against-unreal.txt`)

Merging all 348 `.profraw` profiles against the unmodified baseline binary (`llvm-profdata merge -sparse` + `llvm-cov export --summary-only`):

| Scope (`Game/Source/WipeoutBuggy/`) | Files | Baseline CI (`66e7260bd`) | After 10 New Gap Tests | Lift |
|---|---:|---:|---:|---:|
| **All game source files** | 664 | 76,648 / 135,565 (**56.54%**) | 79,310 / 135,565 (**58.50%**) | **+2,662 lines (+1.96 pp)** |
| **Gameplay subset** (excluding UI/Menu/Screen/Hud/Audio/Visual/Art/Test/F1 pages) | 435 | 60,963 / 85,049 (**71.68%**) | 63,506 / 85,049 (**74.67%**) | **+2,543 lines (+2.99 pp)** |

*(Three Unreal-only rendering/capture files excluded from `harness/Makefile` — `PlantDraw.cpp`, `FilmTape.cpp`, `SpeedMaterials.cpp` — cannot be instrumented in the headless harness.)*

### Crucial distinction: incidental execution vs. asserted behavior

Two areas looked high in raw line counts only because broad soak/save/flyer jobs touched them without asserting their gameplay rules:
- `EndlessReactions.cpp` jumped from 8.4% (Coast-only jobs) to 87.8% once the 8-map `saves` job ran an endless round, but `saves` only checks save/reload parity — it never checks that all 15 reactions trigger, deal primary + neighbor damage, respect `ReactsNow()` in normal waves, cap boss damage at `BossShare`, or enforce the once-per-surfer `M.Used` bit.
- The 4 newer shore-tower acts (`OuchAct.cpp` 85.0%, `NorbertAct.cpp` 88.8%, `SubletAct.cpp` 85.6%, `ClamAct.cpp` 92.6%) had high line counts from `flyer_check.py`, which only checks whether towers hit flyers — nothing asserted Auntie Ouch's bumper lift & flip drop, Norbert's bus bumps, Sublet walking off his square to slam surfers, or Clamantha's Rainy Day auto-repair and 50% KO vault spill.

---

## 2. Biggest Uncovered Gaps Ranked by Player Impact (Baseline)

| Rank | Area & Files | Baseline CI Coverage | What Could Break Silently for a Player | Status |
|---:|---|---:|---|---|
| 1 | **Mini-evolution weapons (9 core combat evolutions)**: `WeaponStickyBall.cpp`, `WeaponJugglingAct.cpp`, `WeaponJoyride.h`, `WeaponWobblyTower.h`, `WeaponGulp.cpp`, `WeaponDizzyBoard.cpp`, `WeaponSynchronisedSharks.cpp`, `WeaponBubbleWrap.cpp`, `WeaponCongaLine.cpp` | **4.8%–33.8%** (`evolution_comparison.py` is gated off on normal PRs in `build-check.yml`) | Evolved weapons fail to grab/stick/swallow/repel surfers, deal zero damage, or leave surfers stuck `Held` forever on wave clear | **Covered by Tests #2 & #3** (now **83.3%–100.0%**) |
| 2 | **Super weapon Tsunami & The Big One**: `WeaponTsunami.cpp`, `WeaponSendBack.h` | **25.6%** / **0.0%** | Player's super weapon never launches the Big One, fails to wash crowds back to the tower-heavy road, fails to soak them, or fails to slide bosses back | **Covered by Test #4** (now **63.0%** / **100.0%**) |
| 3 | **Race items, item boxes, bridges & AI driving**: `RaceDirector.cpp`, `RaceBrain.cpp` | **50.7%** / **47.5%** (CI exports 0 race maps) | Item boxes stop granting items or respawning; WaterBalloon, BananaBoard, MiniWave, or Seagull theft break; bridges stop detecting ahead; rival AI breaks | **Covered by Test #5** (`RaceDirector` **66.6%**, `RaceBrain` **56.3%**) |
| 4 | **Race rubber-banding, moving plane finish & GC hold**: `RaceHunt.cpp`, `RacePlane.cpp`, `RaceMemory.cpp` | **56.5%** / **18.2%** / **0.0%** | Late racers finish after the cargo plane door shuts (`1e9f` gate broken); rivals don't ease off when the player crashes or keep chasing while shaken | **Covered by Test #6** (`RacePlane` **37.3%**, `RacePlaneRules` **88.4%**, `RaceHunt` **65.8%**) |
| 5 | **Endless mode 15 elemental reactions**: `EndlessReactions.cpp` | **8.4%** Coast-only (87.8% incidental in `saves`, **0 behavioral assertions**) | Reactions fire in normal waves, fail to trigger or deal splash damage, repeat infinitely on one surfer, or one-shot bosses instead of capping at `BossShare` | **Covered by Test #1** (all 15 reactions + invariants asserted) |
| 6 | **Merged tower crowd combos**: `MergedCrowds.cpp` | **35.6%** (`docs/harness.md`: robots never merge towers on their own) | CarWash stops sweeping/wetting surfers or stops refilling car boost; SnowGlobe fails to trap/damage; BugZapper fails to shock | **Covered by Test #7** (now **53.1%**) |
| 7 | **Special enemy stunts**: `SpecialStunts.cpp`, `SpecialJobs.cpp` | **66.1%** / **64.1%** | Hitchhiker refuses to board or won't get thrown off during a drift; Get-Along Twins die on first lethal hit instead of partner saving/reviving; BalloonSeller dies to 1 hit; TireRoller fails to bowl surfers | **Covered by Test #8** (`SpecialStunts` **81.0%**) |
| 8 | **New tower signature abilities**: `OuchAct.cpp`, `NorbertAct.cpp`, `SubletAct.cpp`, `ClamAct.cpp` | **85.0%–92.6%** incidental in `flyer_check.py` (**0 ability assertions**) | Auntie Ouch bumper lift/flip drop, Norbert bus bumps, Sublet off-square walk+slam, Clamantha Rainy Day auto-repair or 50% KO vault spill silently break | **Covered by Test #9** (`OuchAct` **94.2%**, `NorbertAct` **91.8%**) |
| 9 | **Hardware auto-tiering, QuickTower bulk group orders & Gnorman boss toss**: `FirstStart.cpp`, `QuickTower.cpp`, `FindsGnorman.cpp` | **35.1%** / **28.8%** / **39.0%** | 4K/weak/non-SM6 PCs get wrong quality tier on first launch; QuickTower group orders include merged halves, ignore tower savings, or break path clamping; Gnorman fails to hook/toss boss or leaves boss upside-down if sold mid-hook | **Covered by Test #10** (`FindsGnorman` **90.9%**, `FirstStart` **47.0%**, `QuickTower` **31.1%**) |
| 10 | **Newer map tricks, bosses & Dam finale**: `SkiTrick.cpp` (38.9%), `ShipTrick.cpp` (49.4%), `MoonTrick.cpp` (57.2%), `FreshFights.cpp` (58.6%), `DamFinale.cpp` (61.3%), `CornCritics.cpp` (26.8%) | **26.8%–61.3%** | Map-specific hazards and multi-phase boss moves only get light save/reload coverage in CI | Open (see Section 5) |
| 11 | **SharedSettings CVar arbitration**: `SharedSettings.cpp` | **17.0%** | Quality/comfort/graphics CVar arbitration cannot be tested in harness while `harness/engine/Engine.h:279` stubs `FindConsoleVariable` to `nullptr` | Open (see Section 5) |
| 12 | **Remaining race track features & mini-evolutions**: `RaceCorn.cpp` (8.6%), `RaceFlight.cpp` (14.5%), `PipeDreamShows.cpp` (36.4%), `WeaponFryingPan.cpp` (14.6%), `WeaponSawWheels.cpp` (31.8%), `WeaponLaserHeadlights.cpp` (45.3%), `WeaponRoofTower.cpp` (51.7%) | **8.6%–51.7%** | Track-specific race gags (corn cutting, airport flight, PipeDream shows) and 4 remaining mini-evolutions not run in CI | Open (see Section 5) |

---

## 3. The 10 New Fast Tests (`harness/GapTests.cpp`)

Wired into `harness/Makefile`, `harness/Main.cpp` (`play gaps <repo> <maps> [--case=<name>]`), `harness/harness.py` (`python3 harness/harness.py gaps`), and `.github/workflows/build-check.yml` (`tests` job, `Coast`-only).

- **Normal `-O3` runtime:** **29.7 s** wall time (`real 0m29.679s`, `user 0m26.557s`, `10/10 passed`) on `Coast` alone (`HARNESS_MAPS=... python3 harness/harness.py gaps`).
- **Checks verified on `vm/missing-tests`:** normal `-O3` harness build (`harness/build/play`, all strict `-Werror=*` flags), `make -C harness arrows`, `python3 harness/harness.py gaps` (10/10 pass), 10/10 single-line mutation proofs (each failing on broken `Game/Source` and passing again after revert), `node sim/check-data.mjs`, `python3 harness/path_lines_check.py`, `node --test sim/test/check-data.test.mjs sim/ground.test.mjs` (8/8), 80 scenario parses (`0 failed`), and `unittest` for `harness/test_ci_workflows.py` (10/10) plus `test_cache.py`, `test_frames.py`, `test_ci_rounds.py`, `test_worker_limits.py`. Not tested: Unreal Editor/packaged builds, GPU rendering, Slate UI painting, and audio output.
- **How to run:**
  ```bash
  python3 harness/harness.py build
  python3 harness/harness.py gaps
  ```

### What each of the 10 tests guards

| # | Case (`--case=`) | Systems Guarded & Key Assertions |
|---:|---|---|
| 1 | `endless_elemental_reactions` | `EndlessReactions.cpp`: normal-wave gating (`!ReactsNow()`), `LeftBy()` mapping for all 6 states, all 15 reactions triggered & `Seen`, primary + neighbor damage, once-per-surfer `M.Used` bit enforcement, boss `BossShare` cap |
| 2 | `evolved_capture_and_throw` | `WeaponStickyBall.cpp`, `WeaponJugglingAct.cpp`, `WeaponJoyride.h`, `WeaponWobblyTower.h`: live combat damage, `ESurferMood::Held` grab/stick/scoop lifecycle, flyer targeting, clean unhold on `Arms()->Start(NAME_None)` |
| 3 | `evolved_gulp_dizzy_sharks_conga` | `WeaponGulp.cpp`, `WeaponDizzyBoard.cpp`, `WeaponSynchronisedSharks.cpp`, `WeaponCongaLine.cpp`, `WeaponBubbleWrap.cpp`: swallow/hold/burp, dizzy boomerang, shark pack, conga hold while driving, and BubbleWrap `Repel()` holding close surfers with `HoldClip != ESurferClip::Bubble` + knockback |
| 4 | `super_weapon_tsunami_big_one` | `WeaponTsunami.cpp`, `WeaponSendBack.h`: car ring damage + full Big One launch (>40 surfers), washing surfers back toward beach onto tower-heavy road, soaking (`WetUntil`), and sliding boss backward (`MaxBossDrop >= 12 m`) |
| 5 | `race_items_boxes_and_bridges` | `RaceDirector.cpp`, `RaceBrain.cpp`: synthetic straight track item box pickup + respawn cooldown, WaterBalloon hit, BananaBoard drop + rival hit + consumption, MiniWave hit, Seagull item theft + return, bridge `PlateAhead`, and `RaceThink` driving output |
| 6 | `race_hunt_and_plane_boarding` | `RaceHunt.cpp`, `RacePlane.cpp`, `RaceMemory.cpp`: `FRaceHunt` `Eager` catch-up, player-crash `Owed` forgiveness & leader slowdown, `Shaken` zeroing chase, `Fits(Ram)`, `ARacePlane::LineFor` open vs shut `1e9f` gate + `LaneFor` funneling, `RaceMemory::Told()` |
| 7 | `merged_tower_crowd_combos` | `MergedCrowds.cpp`: live CarWash road brush pushback/wetting + car drive-through boost refill, SnowGlobe trap/shake/damage, BugZapper shock damage |
| 8 | `special_enemy_stunts` | `SpecialStunts.cpp`, `SpecialJobs.cpp`: Hitchhiker boarding slow car + real physics drift throw-off, Get-Along Twins auto-pairing + lethal `Saves()` + partner revival after `WakeSeconds`, BalloonSeller 1-balloon-per-hit & `FliesAt` drop, TireRoller `Rammed()` bowling surfers |
| 9 | `new_tower_signatures` | `OuchAct.cpp`, `NorbertAct.cpp`, `SubletAct.cpp`, `ClamAct.cpp`: Auntie Ouch bumper lift + `CarLanded` drop, Norbert bus bumps + damage, Sublet walking off square + slam damage, Clamantha vault fill + Rainy Day auto-repair (`RainWait = 10 s`) + 50% KO vault spill |
| 10 | `first_start_group_orders_and_gnorman` | `FirstStart.cpp`, `QuickTower.cpp`, `FindsGnorman.cpp`: `FFirstStart::Pick` (`Gpu=0` Careful, 1080p vs 4K step-down, non-SM6 skip, weak-GPU 5%-step `RenderSize`), QuickTower bulk group orders (excluding merged halves, `Side=2` clamp, `Bar` savings deduction, `ApplyGroup`), Gnorman auto-hook + 12.2 s toss to `Along=0` + `GnormanHealthShare` cut + soak + mid-hook removal `Tilt=0` |

### Coverage lift across newly covered files

| File | Baseline CI | After `play gaps` | Delta |
|---|---:|---:|---:|
| `Game/Source/WipeoutBuggy/WeaponTsunami.cpp` | 225 / 880 (25.6%) | **554 / 880 (63.0%)** | +329 |
| `Game/Source/WipeoutBuggy/RaceDirector.cpp` | 752 / 1,484 (50.7%) | **989 / 1,484 (66.6%)** | +237 |
| `Game/Source/WipeoutBuggy/WeaponJugglingAct.cpp` | 25 / 294 (8.5%) | **245 / 294 (83.3%)** | +220 |
| `Game/Source/WipeoutBuggy/WeaponJoyride.h` | 12 / 250 (4.8%) | **230 / 250 (92.0%)** | +218 |
| `Game/Source/WipeoutBuggy/WeaponGulp.cpp` | 59 / 260 (22.7%) | **249 / 260 (95.8%)** | +190 |
| `Game/Source/WipeoutBuggy/WeaponWobblyTower.h` | 10 / 209 (4.8%) | **191 / 209 (91.4%)** | +181 |
| `Game/Source/WipeoutBuggy/WeaponStickyBall.cpp` | 20 / 199 (10.1%) | **199 / 199 (100.0%)** | +179 |
| `Game/Source/WipeoutBuggy/WeaponDizzyBoard.cpp` | 21 / 182 (11.5%) | **181 / 182 (99.5%)** | +160 |
| `Game/Source/WipeoutBuggy/WeaponBubbleWrap.cpp` | 33 / 180 (18.3%) | **170 / 180 (94.4%)** | +137 |
| `Game/Source/WipeoutBuggy/WeaponSynchronisedSharks.cpp` | 16 / 146 (11.0%) | **145 / 146 (99.3%)** | +129 |
| `Game/Source/WipeoutBuggy/WeaponCongaLine.cpp` | 70 / 207 (33.8%) | **188 / 207 (90.8%)** | +118 |
| `Game/Source/WipeoutBuggy/FindsGnorman.cpp` | 64 / 164 (39.0%) | **149 / 164 (90.9%)** | +85 |
| `Game/Source/WipeoutBuggy/MergedCrowds.cpp` | 171 / 480 (35.6%) | **255 / 480 (53.1%)** | +84 |
| `Game/Source/WipeoutBuggy/SpecialStunts.cpp` | 327 / 495 (66.1%) | **401 / 495 (81.0%)** | +74 |
| `Game/Source/WipeoutBuggy/RacePlane.cpp` | 63 / 346 (18.2%) | **129 / 346 (37.3%)** | +66 |
| `Game/Source/WipeoutBuggy/OuchAct.cpp` | 305 / 359 (85.0%) | **338 / 359 (94.2%)** | +33 |
| `Game/Source/WipeoutBuggy/RaceBrain.cpp` | 151 / 318 (47.5%) | **179 / 318 (56.3%)** | +28 |
| `Game/Source/WipeoutBuggy/RacePlaneRules.h` | 49 / 86 (57.0%) | **76 / 86 (88.4%)** | +27 |
| `Game/Source/WipeoutBuggy/RaceHunt.cpp` | 147 / 260 (56.5%) | **171 / 260 (65.8%)** | +24 |
| `Game/Source/WipeoutBuggy/WeaponSendBack.h` | 0 / 23 (0.0%) | **23 / 23 (100.0%)** | +23 |
| `Game/Source/WipeoutBuggy/FirstStart.cpp` | 47 / 134 (35.1%) | **63 / 134 (47.0%)** | +16 |
| `Game/Source/WipeoutBuggy/NorbertAct.cpp` | 324 / 365 (88.8%) | **335 / 365 (91.8%)** | +11 |
| `Game/Source/WipeoutBuggy/QuickTower.cpp` | 87 / 302 (28.8%) | **94 / 302 (31.1%)** | +7 |
| `Game/Source/WipeoutBuggy/WeaponMapShow.h` | 27 / 33 (81.8%) | **33 / 33 (100.0%)** | +6 |
| `Game/Source/WipeoutBuggy/RaceMemory.cpp` | 0 / 42 (0.0%) | **3 / 42 (7.1%)** | +3 |

---

## 4. Mutation Proofs (Every Test Proven to Fail on a Real Break)

Each test was proven by injecting a 1-line bug into `Game/Source/WipeoutBuggy/`, rebuilding, confirming the test fails with the exact expected diagnostic, and immediately reverting `Game/Source/WipeoutBuggy/` (`git diff origin/next -- Game/Source` is empty on this branch).

| # | Test Case (`--case=`) | Injected 1-Line Bug (`Game/Source/WipeoutBuggy/`) | Observed Failure on Broken Build |
|---:|---|---|---|
| 1 | `endless_elemental_reactions` | `EndlessReactions.cpp:159` — comment out `M.Used \|= 1 << (int32)Best;` (allows infinite repeat Popsicle on the same surfer) | `FAIL endless_elemental_reactions`: `First Wet+Cold must mark Popsicle as Used on surfer`; `Same reaction must never trigger twice on the same surfer` |
| 2 | `evolved_capture_and_throw` | `WeaponStickyBall.cpp:172` — early `return;` in `RollOver(int32 k)` (StickyBall rolls without sticking or hurting surfers) | `FAIL evolved_capture_and_throw`: `StickyBall (BeachBall+) dealt too little damage: 0.000000`; `StickyBall must stick (Hold) surfers while rolling` |
| 3 | `evolved_gulp_dizzy_sharks_conga` | `WeaponBubbleWrap.cpp:130` — early `return;` in `Repel()` (BubbleWrap stops repelling close attackers; note: running this mutation caught that base `BubbleBlower` also sets `ESurferMood::Held` with `ESurferClip::Bubble`, so the test was tightened to require `HoldClip != ESurferClip::Bubble`) | `FAIL evolved_gulp_dizzy_sharks_conga`: `BubbleWrap::Repel must grab and bounce close surfers off the bubble skin` |
| 4 | `super_weapon_tsunami_big_one` | `WeaponTsunami.cpp:208` — replace `if (bManual \|\| bMany \|\| TankLost > ...)` with `if (false)` (Big One never launches) | `FAIL super_weapon_tsunami_big_one`: `Tsunami Big One must wash surfers back toward the beach (washed=0/45)`; `soaked=10/45`; `slide boss back down the road (peak=339.236023, maxDrop=0.000000)` |
| 5 | `race_items_boxes_and_bridges` | `RaceDirector.cpp:1336` — remove `Hit(...)` inside `ERaceItem::Balloon` burst (balloons explode without hurting target rival) | `FAIL race_items_boxes_and_bridges`: `WaterBalloon must damage and hit target rival ahead` |
| 6 | `race_hunt_and_plane_boarding` | `RacePlane.cpp:114` — comment out `if (Now.IsShut()) return 1e9f;` (allows late racers to finish through closed cargo door) | `FAIL race_hunt_and_plane_boarding`: `Shut plane LineFor must block late finishers with 1e9f (950.000000)` |
| 7 | `merged_tower_crowd_combos` | `MergedCrowds.cpp:67` — remove `R.Car()->AddBoost(Merge.BoostFill);` in `FCarWashAct::Always` | `FAIL merged_tower_crowd_combos`: `Driving through CarWash must refill car boost (before=0.500000, after=0.091234)` |
| 8 | `special_enemy_stunts` | `SpecialStunts.cpp:516` — `return false;` at top of `FSpecialEnemies::Saves(FSurfer& S)` (Twins die on first lethal hit instead of partner saving) | `FAIL special_enemy_stunts`: `Partner must save TwinA from first lethal hit instead of dying`; `Partner must revive downed twin after WakeSeconds (low=0.000000, after=-1.000000)` |
| 9 | `new_tower_signatures` | `ClamAct.cpp:72` — change `const float Spills = Vault * 0.5f;` to `const float Spills = 0.f;` (Clamantha spills 0 XP on knockout) | `FAIL new_tower_signatures`: `Knocking out Clamantha must spill half her vault as XP drops (before=700.000000, after=700.000000)` |
| 10 | `first_start_group_orders_and_gnorman` | `FirstStart.cpp:97` — drop `/ FMath::Max(Dots, .25f)` in `FFirstStart::Pick` (4K monitor wrongly assigned 1080p Ultra 100%) | `FAIL first_start_group_orders_and_gnorman`: `4K resolution with same GPU must step down below Ultra 100%` |

---

## 5. What Is Still Left Untested

Ranked by player impact (post-`GapTests` coverage on `66e7260bd`):

1. **Multi-map hazards, finales & boss phases on the 5 newer maps + Dam:** `SkiTrick.cpp` (38.9%, 512 missed), `ShipTrick.cpp` (49.4%, 355 missed), `MoonTrick.cpp` (57.2%, 154 missed), `FreshFights.cpp` (58.6%, 450 missed), `DamFinale.cpp` (61.3%, 186 missed), `CornCritics.cpp` (26.8%, 188 missed). CI only runs `saves` on those 7 maps (checking save/reload parity, not asserting hazard/boss rules).
2. **Race-map-specific gameplay (CI exports 0 race maps):** `RaceCorn.cpp` (8.6%, 127 missed), `RaceFlight.cpp` (14.5%, 206 missed), `RacePlane.cpp` remaining animation/boarding states (37.3%, 217 missed), `PipeDreamShows.cpp` (36.4%, 192 missed), `RaceDirector.cpp` lap/finish/collision paths (66.6%, 495 missed). Exporting even 1–2 lightweight race tracks in CI or adding synthetic-track cases for corn lanes and full lap completion would close this.
3. **Remaining 4 mini-evolutions + movement weapons:** `WeaponFryingPan.cpp` (14.6%, 135 missed), `WeaponSawWheels.cpp` (31.8%, 182 missed), `WeaponLaserHeadlights.cpp` (45.3%, 185 missed), `WeaponRoofTower.cpp` (51.7%, 216 missed), `WeaponStrike.h` (10.5%, 119 missed), plus `FireTrail`, `LightningLink`, and `TornadoDrift` (still noted in `docs/harness.md` "Not covered yet").
4. **Remaining merged tower combos in `MergedCrowds.cpp` (53.1%, 225 missed):** Dunk Tank, Wacky Walter, Flume of Doom, Speed Trap, and Free Samples still need dedicated effect tests alongside CarWash, SnowGlobe, and BugZapper.
5. **`SharedSettings.cpp` (17.0%, 239 missed):** Console-variable arbitration between quality presets, comfort settings, and F1 overrides cannot run in the harness today because `harness/engine/Engine.h:279` stubs `IConsoleManager::FindConsoleVariable` to return `nullptr`. Adding a small in-memory CVar map to `harness/engine/Engine.h` would unlock unit testing of `SharedSettings.cpp`.
6. **Whole-campaign progression & robot-driven merges (from `docs/harness.md` "Not covered yet"):** No automated test plays a full multi-map playthrough from fresh save to Moon with garage growth, and robot players never merge towers on their own.
7. **Tower solid-body car collisions (from `docs/harness.md` "Not covered yet"):** Only the 5 tower kinds that carry their own collision shape block the car in the harness; others are pass-through.
8. **Unreal-only rendering, Slate UI, audio, GPU/preload & performance:** `BuildIsland.cpp` (3.4%), `BuildCompare.cpp` (0.0%), `BuildBoard.cpp` (0.0%), `Census.cpp` (0.0%), `Birds.cpp` (0.0%), `TuneView.cpp` (0.0%), `SceneryCasters.cpp` (2.5%), `RoundPreload.cpp` (4.8%), `PlantDraw.cpp`, `FilmTape.cpp`, `SpeedMaterials.cpp`, `*Screen.cpp`, `*Hud.cpp`, and sound playback — these require real Unreal Editor/packaged builds on PC/Mac, not the headless harness.
