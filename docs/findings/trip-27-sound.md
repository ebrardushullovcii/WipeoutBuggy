# Road Trip — Sound of a Trip (Job 27)

- **Branch:** `trip-jobs/27-sound`
- **Start commit:** `b337c44d78a7ffbf3e025188c30377c3b8e29b76` (`origin/claude/project-thread-9mcjwf`)
- **Scope:** Full Road Trip sound audit, silent/broken/duplicate/fatiguing fixes using only existing `.wav` sounds in `art/sound/sounds.csv`, Road-Trip-only mix priority and fatigue control (`TripSound.h/.cpp` + `data/trip_sound.csv`), F1 live `Sound` page controls, 30-second WAV captures at minutes 3, 10, and 18 (`art/sound/demo/trip_min03.wav`, `trip_min10.wav`, `trip_min18.wav`), and automated tests in `harness/TripSoundTests.cpp`.
- **No new art or audio assets added.** Normal rounds and races stay untouched (`TripSound::Active()` is `false` outside `ARoadTrip`).

---

## 1. What there was before (problems found)

Auditing every `Trip*.cpp` file, `data/trip_*.csv`, `SoundBoard.cpp`, and recording 30 seconds each at minutes 3, 10, and 18 on unmodified `b337c44d` (seed 7, `player`, `CoastRoad`, `Medium`, 48 kHz stereo PCM with `FSoundLimit` look-ahead limiter, `0.35` master gain, `-8 dB` engine) revealed four concrete problems:

1. **Silent and broken events (no sound at all):**
   - **11 broken PascalCase cue names** that do not exist in `USoundBoard::Cues()` or `art/sound/sounds.csv`: `BoltStun`, `LinkZap`, `MonsterTruckLand`, `MonsterTruckWeight`, `SurferVoiceIcecream`, `RaceCrowdCheer` (race-only, filtered out in `SoundBoard::Open`), `FrostSneeze`, `FrostBreak`, `UfoGrab` in `TripCarRules.cpp`, plus `FrostSneeze` and `FrostBreak` in `TripDriverRanks.cpp`.
   - **Broken `"Arrive"` cue** in `TripExits.cpp` and `data/trip_shows.csv` (`Flight9`): maps to `{ "surfer_voice_cheer", 0.3f }` — 70% silent and 30% a tiny surfer cheer.
   - **Boss moves and telegraphs were completely silent:** `TripBosses.cpp` played generic `LastRush` for all 10 boss arrivals, and left `Charge`, `Slam`, `Rain`, `Summon`, `Drop`, `Arena`, phase anger transitions, all 9 `TripPatterns.cpp` moves (`Donuts`, `Fins`, `Rows`, `Swing`, `Bombs`, `Pincers`, `Carousel`, `Clock`, `Ripples`), and all `MoveDangers` impacts silent.
   - **Gameplay events with zero audio:** `CoinPickup` (`TripMoney.cpp`), `GoldPick` / `GoldMax` (`TripGold.cpp`), `StuntBunnyHop` / `StuntSlipstream` / `StuntFlipThrow` / `StuntFlipBomb` / `StuntSecondSpare` (`TripStunts.cpp`), `CleanLanding` / `SkiLanding` / `LandNew` (`TripPowers.cpp`), `SightHold` (`TripStops.cpp`), `ExitOpen` / `ExitReward` (`TripExits.cpp`, `TripRoute.cpp`), `JobOffer` / `JobStart` / `JobFail` / `JobStep` (`TripJobs.cpp`), `SpecialReady` / `SpecialCaptainJetlagBomb` / `SpecialAuntieSlam` (`TripSpecial.cpp`), `EliteSpawn` / `EliteDrummer` / `EliteThrower` / `EliteSlammer` / `EliteBomberFuse` / `EliteBomberBlast` / `EliteSplitter` / `FoeRollerCharge` / `FoeBullCharge` / `FoeKiteDive` / `ShockwaveBoost` / `ChainStrike` / `EndlessMinute` (`TripFoes.cpp`), `EventFlood` / `EventLink` / `EventRing` / `EventCross` / `EventThief` (`TripHunt.cpp`), `ShowIceRamp` / `ShowJumpOver` / `ShowGeyserBounce` (`TripShows.cpp`), `HazardLanding` (`TripLands.cpp`), `SetFirePop` / `SetWeirdGhost` (`TripSets.cpp`), `RulePick` (`TripMeta.cpp`), and `PauseResume` (`TripStop.cpp`).
2. **Same sound reused across unrelated events:**
   - `"CannonSplash"` was reused for 12+ unrelated actions (Air/Speed/Ram/Weird sets, Dragster launch/gears, LostLuggage fireworks, stunts, and whirls).
   - `"Trick"` was reused for garage picks, route picks, dare weapon swaps, exits, jobs, challenge unlocks, and ram streaks.
   - `"LootEpic"` / `"LootRare"` were reused for sights, ladder ranks, set tiers, and Buggy Full House.
   - `"LastRush"` was reused for all 10 boss arrivals, boss kneel, and land hazards.
   - `"GooseHonk"` / `"PersonalWaveBig"` / `"LootOpen"` / `"BuildOpen"` were overloaded across unrelated mechanics.
   - All 15 driver specials shared a handful of generic cues instead of signature sounds.
3. **Mix hierarchy inverted — BossSigns and DriverVoice buried under Crowd:**
   - `crowd_far` and `crowd_big` loops ignored `CrowdEase`, staying at full density even with hundreds of surfers around the car.
   - Driver voice WAVs (`nana_nitro_*`, etc.) are mastered around `-12.3` to `-13.0 dBFS` and played at `FGameSettings::Live.Voice = 0.8` (`-1.9 dB`), while `surfer_bonk` peaks at `-1.7 dBFS`.
   - Before the fix:
     - **Min 3:** `BossSigns` was **-2.31 dB peak / -3.34 dB activeRMS below Crowd**; `DriverVoice` was **-10.59 dB peak / -7.95 dB activeRMS below Crowd**.
     - **Min 10:** `BossSigns` was **-3.65 dB peak / -3.09 dB activeRMS below Crowd**; `DriverVoice` was **-11.76 dB peak / -3.60 dB activeRMS below Crowd**; `Hits` peak was tied with `Crowd` (`+0.01 dB`).
     - **Min 18:** `BossSigns` was **-0.50 dB peak / -1.85 dB activeRMS below Crowd**; `DriverVoice` was **-15.69 dB peak / -7.76 dB activeRMS below Crowd**.
4. **Ear fatigue after an hour (machine-gun rapid-fire sounds):**
   - At minute 18, `flop_slap` fired **900/min** (max 4 at once), `flop_throw` **714/min** (max 4), `pinball_bumper` **596/min** (max 4), `pinball_bounce` **462/min** (max 5), `surfer_wipeout` **454/min** (max 10), `bubble_pop` **394/min**, `xp_small` **370/min** (max 3), `pinball_kid` **252/min**, and at minute 10 `ball_bounce` hit **540/min** (max 5) and `xp_small` **416/min** (max 3). Over a 60-minute session these create a continuous harsh buzz.

---

## 2. Complete Road Trip event inventory (before vs after)

Every Road Trip event is now routed through `data/trip_sound.csv` (`146` rows, every `Sound` verified against `art/sound/sounds.csv` and real `.wav` files on disk) via `TripSound.h/.cpp`, or directly mapped to verified cues in `data/trip_shows.csv`.

### 2.1 High-rate runtime events measured at Minutes 3, 10, and 18 (seed 7, 30s windows)

| Sound / Event | Before (min 3 / 10 / 18 rate/min, max at once) | Issue | After (min 3 / 10 / 18 rate/min, max at once) | Change |
|---|---|---|---|---|
| `flop_slap` | 136 (3) / 750 (3) / 900 (4) | Ear fatigue | 102 (1) / 300 (2) / 300 (2) | Road-Trip-only min gap `0.18 s` |
| `flop_throw` | 124 (3) / 630 (4) / 714 (4) | Ear fatigue | 62 (1) / 344 (2) / 360 (2) | Road-Trip-only min gap `0.14 s` |
| `pinball_bumper` | 0 / 0 / 596 (4) | Ear fatigue | 0 / 0 / 310 (2) | Road-Trip-only min gap `0.16 s` |
| `pinball_bounce` | 0 / 0 / 462 (5) | Ear fatigue | 0 / 0 / 310 (3) | Road-Trip-only min gap `0.16 s` |
| `ball_bounce` | 0 / 540 (5) / 0 | Ear fatigue | 0 / 336 (3) / 0 | Road-Trip-only min gap `0.16 s` |
| `xp_small` (`XpPickup`) | 186 (3) / 416 (3) / 370 (3) | Ear fatigue | 112 (1) / 206 (1) / 182 (1) | Road-Trip-only min gap `0.24 s` |
| `surfer_wipeout` | 354 (10) / 354 (8) / 454 (10) | Crowd wall / fatigue | 220 (5) / 282 (5) / 290 (5) | Density-scaled floor (`28%`) + wider gap (`1 + 4*Ease`) + `-6 dB` duck |
| `surfer_bonk` | 356 (3) / 130 (2) / 78 (4) | Crowd wall / fatigue | 188 (2) / 112 (2) / 62 (1) | Density-scaled floor + wider gap + duck |
| `surfer_slide` | 152 (3) / 182 (3) / 212 (4) | Crowd wall | 152 (4) / 146 (3) / 166 (4) | Scaled `-5` to `-11 dB` under `CrowdEase` + duck |
| `crowd_far` / `crowd_big` loops | Continuous (`1.0` level) | Never yielded to `CrowdEase` | Scaled down to `28%` floor + `-6 dB` duck | Controlled by `TripSound::CrowdLoopScale` |
| `CoinPickup` (`clam_saves`) | Silent (`0 / 0 / 0`) | Silent | 6 (2) / 8 (2) / 8 (2) | `clam_saves` vol `0.62`, gap `0.11 s`, cap `75/min` |
| `StuntBunnyHop` (`rubber_boing`) | Silent (`0 / 0 / 0`) | Silent | 12 (1) / 8 (1) / 10 (1) | `rubber_boing` vol `0.85`, cap `40/min` |
| `CleanLanding` (`ramp_score`) | Silent (`0 / 0 / 0`) | Silent | 12 (2) / 8 (1) / 10 (1) | `ramp_score` vol `0.85`, cap `30/min` |
| `BossSign` (`van_horn`, `van_doors_open`, `baggage_*`, `kite_captain_fall`, `king_wave_break`) | Silent (`0 / 0 / 0`) | Silent | 52 (4) / 38 (4) / 16 (2) | Per-move cues + `+3.5 dB` boost + crowd duck |
| `EliteSpawn` (`leader_chest`) | Silent (`0 / 0 / 0`) | Silent | 0 / 6 (1) / 0 | Distinct elite arrival cue + crowd duck |
| `FoeKiteDive` (`gull_dive`) | Silent (`0 / 0 / 0`) | Silent | 6 (1) / 0 / 0 | Distinct dive telegraph |

### 2.2 Full Road Trip event catalog (`data/trip_sound.csv` & `data/trip_shows.csv`)

| Group | Events | Before (sound / issue) | After (`data/trip_sound.csv` sound, vol, cap, duck) |
|---|---|---|---|
| **Cards & Menus** | `CardMove`, `CardHold`, `CardReroll`, `CardBanish`, `CardPick`, `CardMerge`, `CardRare`, `CardEpic`, `PauseOpen`, `PauseResume`, `GaragePick`, `RoutePick`, `RulePick`, `RankUp`, `SecretFound` | `Click` reused 4x; `BuildOpen` for pause; `PauseResume`/`RulePick` silent; `Trick` reused for garage, routes & secrets; `LootEpic` reused for ranks | `ui_hop` (0.85), `sublet_keys` (0.75), `loot_open` (0.9), `ui_back` (0.85), `loot_choose` (0.95), `loot_merge` (1.05, duck 0.8s), `loot_rare` (1.0), `loot_epic` (1.0), `ui_pause` (0.9), `ui_resume` (0.9), `tower_build` (0.85), `road_open` (0.9), `tower_transform_3` (1.0), `tower_upgrade` (1.05), `unlock_new` (1.15) |
| **Gold & Coins** | `GoldPick`, `GoldMax`, `CoinPickup` | All 3 silent | `clam_pays` (1.0, duck 0.4s), `ramp_golden` (1.15, duck 0.9s), `clam_saves` (0.62, gap 0.11s, 75/min) |
| **Stunts & Landings** | `StuntSplash`, `StuntBackfire`, `StuntSlipstream`, `StuntSpeedTicket`, `StuntFlipThrow`, `StuntFlipBomb`, `StuntWhoopee`, `StuntSnowGlobe`, `StuntVacuum`, `StuntSecondSpare`, `StuntDoughnut`, `StuntCloseShave`, `StuntBunnyHop`, `CleanLanding`, `SkiLanding` | 7 silent (`Slipstream`, `FlipThrow`, `FlipBomb`, `SecondSpare`, `BunnyHop`, `CleanLanding`, `SkiLanding`); others reused `CannonSplash`/`Trick` | `personal_wave`, `klaus_backfire`, `fan_gust`, `speedtrap_attack`, `mortar_fire`, `mortar_land`, `rubber_pop`, `freezer_freeze`, `drain_open`, `lifeguard_rescue`, `ramp_fire_land`, `fan_boost`, `rubber_boing`, `ramp_score`, `freezer_shatter` (all rate-capped 12–45/min) |
| **Jobs** | `JobOffer`, `JobStart`, `JobStep`, `JobDone`, `JobFail` | `Offer`/`Start`/`Step`/`Fail` silent; `JobDone` reused `LootRare` | `norbert_stop`, `lifeguard_whistle`, `ramp_hoop`, `sublet_delivered` (duck 0.6s), `ui_denied` |
| **Exits, Lands & Sights** | `ExitOpen`, `ExitEnter`, `ExitReward`, `LandNew`, `SightHold`, `SightDone`, `DareSwap` | `ExitEnter` used broken `Arrive`; `ExitOpen`/`ExitReward`/`LandNew`/`SightHold` silent; `SightDone` reused `LootEpic`; `DareSwap` reused `Trick` | `road_open` (1.1, duck 0.7s), `fan_launch` (1.1, duck 0.8s), `clam_dividend` (1.05), `unlock_new` (1.05), `sublet_keys` (0.8), `clam_dividend` (1.05), `wheelie_up` (0.95) |
| **Sets (8 sets)** | `SetTier`, `SetSpeedBoom`, `SetAirSlam`, `SetWaterWave`, `SetFirePop`, `SetAnimalsRush`, `SetPartyBeat`, `SetRamShock`, `SetWeirdGhost`, `SetWeirdWhirl`, `SetWeirdPop` | `SetFirePop`/`SetWeirdGhost` silent; 4 sets reused `CannonSplash`; `SetTier` reused `LootRare` | `towers_merge`, `fan_launch`, `flop_lands`, `personal_wave_big`, `fire_start` (45/min), `goose_honk`, `speaker_loud`, `breaker_smash`, `ghost_boo` (40/min), `whirlpool_flush`, `whirlpool_maelstrom` |
| **Driver Specials (15 drivers)** | `SpecialReady`, `SpecialNanaNitro` .. `SpecialAuntieGravity`, `SpecialCaptainJetlagBomb`, `SpecialAuntieSlam` | `SpecialReady`, bomb drops & slam silent; drivers overlapped generic cues | `trick_ready` + 15 distinct verified sounds (`fire_tornado_start`, `tsunami_wave`, `disco_start`, `drain_open`, `crab_king`, `whirlpool_flush`, `car_repair_done`, `jackpot`, `bubble_blow`, `pinball_fire`, `freezer_ice_age`, `lighthouse_horn`, `speaker_loud`, `fan_category6`, `ufo_fire`) + `mortar_land` / `flop_lands` |
| **Elites & Crowd Events** | `EliteSpawn`, `EliteDrummer`, `EliteThrower`, `EliteSlammer`, `EliteBomberFuse`, `EliteBomberBlast`, `EliteSplitter`, `FoeRollerCharge`, `FoeBullCharge`, `FoeKiteDive`, `EventFlood`, `EventLink`, `EventRing`, `EventCross`, `EventThief`, `ShockwaveBoost`, `ChainStrike`, `EndlessMinute` | All 18 silent | `leader_chest`, `speaker_beat`, `melon_throw`, `breaker_smash`, `duck_out`, `duck_boom`, `bag_bursts`, `tire_rammed`, `breaker_growl`, `gull_dive`, `small_wipeout`, `chain_link`, `chain_close`, `wave_start`, `chest_appear`, `boost_full`, `chain_torn`, `bigone_siren` |
| **Shows & Land Hazards** | `ShowIceRamp`, `ShowJumpOver`, `ShowGeyserBounce`, 11 `data/trip_shows.csv` shows, 8 `Hazard*` (`BigWaves`, `OpenGates`, `Rockfall`, `Broadside`, `Popcorn`, `Landing`, `Avalanche`, `Meteors`) | `Flight9` used broken `Arrive`; `DuckFlood`/`Geysers` overlapped; show interactions & `HazardLanding` silent; hazards reused `LastRush` | `ramp_launch`, `ramp_perfect`, `whirlpool_geyser`; `data/trip_shows.csv` fixed (`bigone_siren`, `DuckOut`, `whirlpool_geyser`); 8 per-land hazard cues (`tsunami_wave`, `cannon_flood`, `meteor_fall`, `mortar_fire`, `popcorn_fire`, `bigone_siren`, `bolt_big_bang`, `meteor_fall`) |
| **Bosses (10 arrivals + 15 signs + 4 states)** | `BossArrive_*` (10), `BossPhase`, `BossSign*` (15 moves/patterns + `BossSignImpact`), `BossOpen`, `BossRamHit`, `BossKneel`, `BossDefeat` | All 10 arrivals used `LastRush`; all 15 moves/patterns, phase anger & danger impacts silent; `BossKneel` reused `LastRush` | 10 unique `*_entrance` cues, `king_tantrum`, 15 distinct move telegraphs (`van_horn`, `tiny_smash`, `mortar_fire`, `tiny_block`, `van_drop`, `king_tantrum`, `van_doors_open`, `shark_rider_dive`, `brenda_drops`, `tiny_hit`, `kite_captain_fall`, `thermidor_snip`, `baggage_spins`, `klaus_cuckoo`, `gouda_ring`, `king_wave_break`), `van_hit_weak`, `van_ram_hit`, `king_hurt`, `wave_clear` (all `BossSign` boosted `+3.5 dB` + crowd duck) |
| **Car Ladder Rules** | `CarRuleStun`, `CarRuleLink`, `CarRuleMonsterLand`, `CarRuleMonsterWeight`, `CarRuleIceCream`, `CarRuleCrowdCheer`, `CarRuleFrostSneeze`, `CarRuleFrostBreak`, `CarRuleUfoGrab`, `CarRuleLuggageDrop`, `CarRuleFireworks`, `CarRuleDragsterFlame` | 9 broken PascalCase names (`BoltStun`, `LinkZap`, `MonsterTruckLand`, `MonsterTruckWeight`, `SurferVoiceIcecream`, `RaceCrowdCheer`, `FrostSneeze`, `FrostBreak`, `UfoGrab`) were 100% silent; Dragster/Luggage reused `CannonSplash`/`BuildOpen` | `bolt_stun`, `link_zap`, `monster_truck_land`, `monster_truck_weight`, `surfer_voice_icecream`, `tsunami_cheer`, `frost_sneeze`, `frost_break`, `ufo_grab`, `bag_pops_out`, `decoy_fireworks`, `ramp_fire_land` |

---

## 3. 30-second WAV proof (Minutes 3, 10, and 18)

Recorded via `TRIP_SOUND_CAPTURE=../art/sound/demo ./build/play tripmore .. sound` (seed 7, `player`, `CoastRoad`, `Medium`, 48 kHz 16-bit stereo PCM with `FSoundLimit` look-ahead limiter). Files committed at:
- `art/sound/demo/trip_min03.wav` (30.0 s, 5.76 MB)
- `art/sound/demo/trip_min10.wav` (30.0 s, 5.76 MB)
- `art/sound/demo/trip_min18.wav` (30.0 s, 5.76 MB)

### Before vs After stem loudness (Peak dBFS / Active RMS dBFS)

| Minute | Metric | Before (`b337c44d`) | After (`trip-jobs/27-sound`) | Margin over Crowd (After) |
|---|---|---|---|---|
| **Min 3** (`trip_min03.wav`) | Master (Peak / RMS / Clipped) | `-2.22` / `-21.91` / `0` (`967` shots) | `-2.15` / `-20.76` / `0` (`774` shots) | 0 clipped |
| Min 3 | `Crowd` | `-6.65` / `-26.86` | `-13.59` / `-35.58` | baseline |
| Min 3 | `BossSigns` | `-8.96` / `-30.20` (`-2.31` / `-3.34` below) | `-2.24` / `-23.77` | **+11.35 dB peak / +11.81 dB activeRMS** |
| Min 3 | `Hits` | `-2.64` / `-25.18` | `-1.62` / `-23.71` | **+11.97 dB peak / +11.87 dB activeRMS** |
| Min 3 | `DriverVoice` | `-17.24` / `-34.81` (`-10.59` / `-7.95` below) | `-10.74` / `-27.05` | **+2.85 dB peak / +8.53 dB activeRMS** |
| **Min 10** (`trip_min10.wav`) | Master (Peak / RMS / Clipped) | `-4.48` / `-20.42` / `0` (`2032` shots) | `-2.13` / `-19.39` / `0` (`1414` shots) | 0 clipped |
| Min 10 | `Crowd` | `-7.65` / `-29.36` | `-15.01` / `-36.95` | baseline |
| Min 10 | `BossSigns` | `-11.30` / `-32.45` (`-3.65` / `-3.09` below) | `-3.49` / `-23.00` | **+11.52 dB peak / +13.95 dB activeRMS** |
| Min 10 | `Hits` | `-7.64` / `-25.84` (`+0.01` peak) | `-5.41` / `-23.45` | **+9.60 dB peak / +13.50 dB activeRMS** |
| Min 10 | `DriverVoice` | `-19.41` / `-32.96` (`-11.76` / `-3.60` below) | `-10.40` / `-22.04` | **+4.61 dB peak / +14.91 dB activeRMS** |
| **Min 18** (`trip_min18.wav`) | Master (Peak / RMS / Clipped) | `-2.62` / `-19.94` / `0` (`2574` shots) | `-2.00` / `-18.68` / `0` (`1654` shots) | 0 clipped |
| Min 18 | `Crowd` | `-7.69` / `-28.45` | `-15.86` / `-37.28` | baseline |
| Min 18 | `BossSigns` | `-8.19` / `-30.30` (`-0.50` / `-1.85` below) | `-2.20` / `-21.21` | **+13.66 dB peak / +16.07 dB activeRMS** |
| Min 18 | `Hits` | `-3.51` / `-23.98` | `-2.29` / `-23.41` | **+13.57 dB peak / +13.87 dB activeRMS** |
| Min 18 | `DriverVoice` | `-23.38` / `-36.21` (`-15.69` / `-7.76` below) | `-14.25` / `-27.48` | **+1.61 dB peak / +9.80 dB activeRMS** |

---

## 4. How it plays & F1 menu controls

- **Readability in dense crowds:** As `CrowdEase` rises toward minute 10–18, surfer loops and bonks/wipeouts smoothly step back toward the `28%` density floor and duck an extra `-6 dB` whenever a boss sign, driver voice, or major event fires. Boss arrivals and every boss telegraph cut cleanly over the mix, hits stay punchy, and the driver's voice stays intelligible above the crowd.
- **1-hour comfort:** Total one-shot density dropped by **20%** at minute 3 (`967 -> 774`), **30%** at minute 10 (`2032 -> 1414`), and **36%** at minute 18 (`2574 -> 1654`), cutting the worst rapid-fire offenders (`flop_slap`, `flop_throw`, `pinball_bumper`, `xp_small`, `surfer_wipeout`) by 40–67%.
- **F1 menu (`Sound` page, `TripSound.cpp`):** Six live, resettable, saved controls work immediately while driving without restarting:
  1. `Road Trip events loudness` (`%`, default `100%`)
  2. `Road Trip boss signs boost` (`dB`, default `3.5 dB`)
  3. `Road Trip driver voice boost in crowds` (`dB`, default `11.5 dB`)
  4. `Road Trip crowd loudness at full density` (`%`, default `28%`)
  5. `Road Trip crowd ducking under boss signs and voice` (`dB`, default `-6.0 dB`)
  6. `Road Trip coin and stunt rate cap` (`x`, default `1.00x`)
  7. `Road Trip: audition next event sound` (live action showing `Event (sound)` and playing it on the spot)

---

## 5. Changes proposed for hands-off files (NOT edited on this branch)

Per the hands-off rule, these files were left untouched. Suggested minimal edits:

1. **`Game/Source/WipeoutBuggy/TripFeel.cpp`**
   - **Line 7** (includes): add `#include "TripSound.h"`.
   - **Line 38** (`ARoadTrip::FeelRams` streak callout, currently uses generic `"Trick"`):
     - Old: `if (Sounds) Sounds->Play("Trick", nullptr, .9f, 1.f + .07f * Feel.Step);`
     - New: `if (Sounds) Sounds->Play("ramp_score", nullptr, .9f, 1.f + .06f * Feel.Step);`
   - **Line 71** (`ARoadTrip::Breathe`, post-card crowd pushback is currently silent):
     - Old: `if (Many) Effects->Ring(FVector(At.X, At.Y, FloorAt(C) + 50.f), 800.f, FLinearColor(1.f, .75f, .1f), .35f);`
     - New:
       ```cpp
       if (Many) { Effects->Ring(FVector(At.X, At.Y, FloorAt(C) + 50.f), 800.f, FLinearColor(1.f, .75f, .1f), .35f); Noise("FanGust", At, .75f); }
       ```
2. **`harness/web/art/sounds.py`**
   - **Line 8 (`GROUPS`):** currently omits `'Drivers'` and the 6 newer boss groups (`'Boss: kite captain'`, `'Boss: lord thermidor'`, `'Boss: big brenda'`, `'Boss: excess baggage'`, `'Boss: cuckoo klaus'`, `'Boss: planet gouda'`), plus tower/car sound families referenced by `data/trip_sound.csv`.
   - Suggested addition right after line 9:
     ```python
     TRIP_SOUNDS = {r['Sound'] for r in csv.DictReader(open(os.path.join(repo, 'data', 'trip_sound.csv'), encoding='utf-8'))}
     ```
     and include `'Drivers'` in `GROUPS`, then change line 12 to:
     ```python
     if r['Group'] not in GROUPS and r['Name'] not in MUSIC and r['Name'] not in TRIP_SOUNDS: continue
     ```

---

## 6. How it was proven & what stays unproven

### Proven (automated tests & measurements)
- **Sound suite (`harness/TripSoundTests.cpp`):**
  - `TRIP_SOUND_CAPTURE=../art/sound/demo ./build/play tripmore .. sound` -> **0 failed**:
    - All `146` rows in `data/trip_sound.csv` exist in `art/sound/sounds.csv` with real `.wav` files on disk and produce audible `USoundBoard::Heard` callbacks.
    - All `10` bosses have unique arrival sounds and all `15` boss moves/patterns produce audible signs.
    - All `15` driver specials have unique audible sounds; all `8` land hazards and all `11` `data/trip_shows.csv` `Sound` cues are audible.
    - `FTripSave::Keep` + `FTripSave::GoOnNext()` resume keeps `TripSound` active and audible.
    - Normal-round isolation: when `TripSound::Active()` is `false`, all mix multipliers return `1.0` and `AllowBoardSound` returns `true`.
    - All three 30s WAVs (`trip_min03.wav`, `trip_min10.wav`, `trip_min18.wav`) have **0 clipped samples** and pass `BossSigns > Crowd`, `Hits > Crowd`, and `DriverVoice > Crowd` (both Peak dBFS and Active RMS dBFS).
- **Regression, data & Windows checks:**
  - `./build/play tripmore .. sound` -> **0 failed** (re-run after `Name` CSV header update)
  - `./build/play tripmore ..` -> all other modules **0 failed** (run before `Name` header update; `sound` re-verified `0 failed` after)
  - `./build/play tripkeys ..` -> **0 failed**
  - `./build/play foes ..` -> **0 failed**
  - `python3 harness/trip_tables.py` -> **0 problems**
  - `node sim/check-data.mjs` -> `data/trip_sound.csv` passes all schema and `data/README.md` checks (`0` issues on any file touched by this branch)
  - `python3 harness/names.py` -> clean (no output)
- **Balance & gameplay invariance check (`CoastRoad`, `Medium`, `player`):**
  - `TRIP_SEED_FROM=1 python3 harness/trip_count.py player 8 Medium route=CoastRoad` -> `won 8 of 8, wrecked 0, 1340 s, level 48, 6.8 bosses` (health by minute: `[100, 99, 97, 96, 100, 100, 94, 98, 98, 96, 98, 100, 97, 99, 97, 95, 94, 100, 99, 99, 97, 85]`).
  - **Code-level gameplay invariance:** zero physics, damage, spawning, AI, or RNG lines changed; in headless `play trips`, `USoundBoard::Start` returns immediately on `!GEngine->UseSound() && !Heard`. A full 200-trip before/after rerun was omitted to save machine time and is listed under Unproven below.

### Unproven
- **Full 200-trip before/after balance rerun:** Only 8 trips (`seeds 1..8`) were executed on `trip-jobs/27-sound` after the sound changes; gameplay invariance rests on 0 gameplay/RNG diff and `USoundBoard::Start`'s headless early return.
- **Real Unreal PC playback and spatial 3D attenuation:** WAV captures were mixed offline in the harness from the exact `USoundBoard::Heard` trigger stream, loop levels, `UEngineSound` PCM, and `FSoundLimit` limiter, not captured from Unreal Engine's runtime audio mixer on speakers/headphones.
- **Subjective 60-minute listening fatigue:** Rate caps and density scaling were proven numerically from minute 3/10/18 telemetry; real human listening over a full hour in Unreal is still needed.
- **Hands-off `TripFeel.cpp` and web `sounds.py` edits:** Described above rather than modified on this branch.

---

## 7. Which three things I'd throw out again

1. **Separate `BossSign*` rows for all 15 individual boss move names in `data/trip_sound.csv`:** Many moves are one-off boss patterns that could share 5 clean family archetypes (`Charge`, `Slam`, `Rain`, `Arena`, `Pattern`) plus each boss's own signature group in `TripSound::BossSign`, cutting ~10 rows of CSV maintenance without losing readability.
2. **Per-event `MinGap` + `MaxPerMin` sliding-window maps on rare menu/exit events (`CardMove`, `PauseOpen`, `ExitOpen`, etc.):** Only rapid-fire gameplay cues (`CoinPickup`, stunts, `SetFirePop`, `SetWeirdGhost`, `Elite*`) actually need sliding-window rate caps; keeping a `TArray<double>` history for rare 2D menu clicks adds complexity with zero audible benefit.
3. **The `Road Trip: audition next event sound` F1 action cycling all 146 events linearly:** Stepping through 146 entries one click at a time is awkward in F1; once the owner verifies the cues, replacing it with a 4-button category preview (`BossSign`, `DriverVoice`, `Special`, `Hazard`) or dropping the linear cycler keeps the F1 `Sound` page tighter.
