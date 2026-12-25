# Surprises and bosses audit

Findings from auditing all small surprises, Runaway Chest, Dustin, Tank Hats, and every boss (original, fresh, and Dam Finale) across all eight maps at odd moments (first/last second of a wave, two at once, save/load, game over, shop/building, and late Endless). Nothing here is decided; clear bugs were sent in PR #396 and PR #400, and player-noticeable or design-dependent findings are reported below. Date: 25 December.

## Summary

- **Maps audited:** Coast, Redwater, Dam, Ship, Corn, Airport, Ski, Moon (using headless Linux harness + real exported map geometry + static code review of `Game/Source/WipeoutBuggy`).
- **Clear bugs fixed in code PRs (disjoint files):**
  - **PR #396 (`fix/surprises-bugs`):** 7 commits covering `SmallDam.cpp`, `SmallSurprises.{h,cpp}`, `SmallShip.cpp`, `SmallSki.cpp`, `SmallRedwater.cpp`, `RunawayChest.cpp`, and `Dustin.cpp`.
  - **PR #400 (`fix/bosses-and-finale-bugs`):** 10 commits covering `FreshBosses.{h,cpp}`, `FreshFights.cpp`, `BossMoves.cpp`, `DamFinale.cpp`, `FinaleEnd.cpp`, `Crowd.{h,cpp}`, `SpecialEnemies.h`, `RoundGame.cpp`, `WhistlerAct.cpp`, and `EndlessReactions.cpp`.
- **Report-only findings below:** 17 ranked items (worst first) that either change player-noticeable behavior/balance, involve live F1 tuning, or need Unreal/owner judgment.

---

## Clear bugs fixed (PR #396 and PR #400)

### PR #396 — Small surprises, Runaway Chest, and Dustin

| # | Severity | Finding | File & line | Repro (map, seed, step) | Verified |
|---|---|---|---|---|---|
| 1 | Crash | `FPlugholeBurps::Spot()` dereferenced `Game.Car()` without a null check | `Game/Source/WipeoutBuggy/SmallDam.cpp:283` | Dam, seed 1, step 5 (`StartNow(ESmall::Burps)`, null `Buggy`, step to first burp at `Age >= 1.2s`) | Live harness probe |
| 2 | Lost surprise / stuck across waves | `FSmallSurprises::Fits()` lacked `ERoundPhase::Fighting` (started in `Ready`, aborted next frame, burned `Done`); `Advance()` did not check `Wave()` or `News.WaveStarted` across wave jumps/replays; `Advance()` skipped surprises permanently if called before `Prepare()` | `Game/Source/WipeoutBuggy/SmallSurprises.h:183`, `SmallSurprises.cpp:137-189, 272` | Moon, seed 1, Wave 9 in `Ready`; Ship, seed 1, step 11 (`StartNow(ESmall::Ducks)` + `SkipTo(10)` + `StartWave()`) | Live harness probe |
| 3 | Stuck surfer / repeated fling | `FReserved::Start()` called `KnockDown` on a lone surfer before checking for a second surfer and returning `false`, flinging that surfer every 0.5s while `Running == None`; `FLooseChange::Stop()` left `S.Tilt = 180.f` on `Lose()` | `Game/Source/WipeoutBuggy/SmallShip.cpp`, `SmallSki.cpp` | Ship, seed 1, Wave 9 (1 surfer on road 0); Ski, seed 1, step 70 (`StartNow(ESmall::Lift)` then `Lose(true)`) | Live harness probe |
| 4 | Lost reward | `FAbandonPool::Stop()` discarded an already-nudged duckling without dropping `PoolXp` when the wave ended during the 0.6s hop | `Game/Source/WipeoutBuggy/SmallShip.cpp` | Ship, seed 1, step 62 (`StartNow(ESmall::Ducks)`, nudge duckling, clear wave during 0.6s hop -> 0 drops instead of 6) | Live harness probe |
| 5 | Bad state / uninit field | `FMirage` held `Refused()` surfers (e.g. `TowerBreaker`) already inside the lake radius and left `Lure` set; `FTumbleweedDerby::Floor` was uninitialized | `Game/Source/WipeoutBuggy/SmallRedwater.cpp` | Redwater, seed 1, step 15 (`TowerBreaker` placed at lake before `StartNow(ESmall::Mirage)`) | Live harness probe |
| 6 | Lost chest / stuck state | `FRunawayChest::Watch()` wiped saved `EState::Sits` chest to `Away` before `Draw()` when `bArt == false`; `EState::Lies` relied on `Draw()` to advance `Age` | `Game/Source/WipeoutBuggy/RunawayChest.cpp` | Coast, seed 1 (`Mark(..., false)` + `Watch()`, and `CatchNow()` without `Draw()`) | Live harness probe |
| 7 | Post-game-over / bad save default | `FDustin` kept sucking XP drops after `Game.IsOver()`, spawned puffs when `Dt <= 0`, and `Load()` defaulted missing `comesIn` to `0.0` (immediate spawn) instead of `-1.0` | `Game/Source/WipeoutBuggy/Dustin.cpp` | Coast, seed 1, step 10 (`FetchNow()` then `Lose(true)`) | Live harness probe |

### PR #400 — Fresh bosses, Dam Finale, crowned wave-end, and multi-boss interactions

| # | Severity | Finding | File & line | Repro (map, seed, step) | Verified |
|---|---|---|---|---|---|
| 1 | Infinite loop / broken invulnerability | `Do(S, M, "Entrance")` overwrote `S.Boss.Act` from `EBossAct::Arrive` (0) to `Busy` (200), letting Gnorman / SendBack interrupt Entrance; side-ramming `LordThermidor` at >=10 m/s during Entrance set `M.Does = "Slide_L"`, making `Move()` restart `Entrance` and `"ThermidorArrives"` infinitely | `Game/Source/WipeoutBuggy/FreshBosses.cpp:360`, `FreshFights.cpp:154` | Ship, seed 1, step 62 (`LordThermidor` 1.0s into Entrance, side-ram at 15 m/s: `Act=200`, `Time` 0.98 -> 0.02) | Live harness probe |
| 2 | Unsmashable frozen boss | `CuckooKlaus` pendulum leg-gap check (`|Y| < 185`) returned early before checking Absolute Zero frozen `S.Smash > 0` | `Game/Source/WipeoutBuggy/FreshFights.cpp:113-144` | Ski, seed 1, step 235 (freeze `CuckooKlaus` with `Smash = 500`, drive straight in -> `Smash` stayed 500) | Live harness probe |
| 3 | Uninitialized angle jump | `FMind::CarAngle` defaulted to `0.f` with no init flag, causing a ~170-degree `Around` jump on tick 1 after Entrance when the car was near `BigBrenda`'s `-X` side | `Game/Source/WipeoutBuggy/FreshBosses.h:118`, `FreshFights.cpp:380-383` | Corn, seed 1, step 223 (`BigBrenda` first tick after `bArrived`: `Around = 169.6 deg`) | Live harness probe |
| 4 | Post-game-over artifacts & hits | `ACrowd::Celebrate()` skipped `Fresh.Move()`, leaving `M.MarkShare > 0` ground warning discs and frozen clips forever; `RunWaiters`, `RunSocks`, and `MoveWaves` lacked `Round->IsOver()` checks | `Game/Source/WipeoutBuggy/FreshBosses.{h,cpp}`, `FreshFights.cpp:310, 710`, `BossMoves.cpp:248`, `Crowd.cpp:1750` | Ship, seed 1, step 15 (`Lose(true)` with `MarkShare = 0.80` stayed 0.80) | Live harness probe |
| 5 | Wrong tower hushed on load | `FFreshBosses::SaveField()` saved only raw `W->Index`; `FRoundSave::Load()` reorders merged towers to the end of `R.Towers`, hushing/packing the wrong tower after restore | `Game/Source/WipeoutBuggy/FreshBosses.cpp:845, 887` | Code analysis + save/load roundtrip (`harness.py saves`) | Code + saves suite |
| 6 | Unwinnable Wave 30 / broken Crowd indices / infinite points | Dam Finale: (a) killing `SurferKing` on spawn tick left `bKingCame = false` (`KingOf()` filtered `!S.bDead`), stalling Wave 30; (b) `WinRound(true)` restored `Crowd->Surfers` without rebuilding `AliveCount`/`IdIndex`/`Bosses`/`Cells` and skipped cleanup when `SurferKing` died last (`Phase == Won`); (c) `Begin(Win)` called `SetBuilding(false)` before `WinRound(true)` and did not close `IsPicking()`; (d) `bKingShown` stayed `true` into Dam Endless; (e) `Begin(Lose)` omitted `Wish.bLongEnd && Menu()`; (f) `PointsForRide()` omitted `!HasSetup() || HasGuest()` | `Game/Source/WipeoutBuggy/DamFinale.cpp:199, 390, 406-419`, `FinaleEnd.cpp:51-90, 204`, `Crowd.{h,cpp}` | Dam, seed 1, step 5 (instant-kill `SurferKing` -> `bKingCame=0, Phase=1`); Dam, seed 1 (`WinRound(true)` -> `Surfers=2, Alive=0, Find=0`) | Live harness probe |
| 7 | Wave 30 can't end after boss dies | `bCrowned` cleared `Queue` and called `Leave` on surfers, but did not clear `Births`, `Special.Castles`, or `Fresh.Eggs`, leaving `Phase == Fighting` | `Game/Source/WipeoutBuggy/RoundGame.cpp:602-607`, `Crowd.h`, `SpecialEnemies.h`, `FreshBosses.h` | Moon, seed 1, step 10 (Wave 30 with finished sandcastle when `PlanetGouda` dies -> `Phase` stuck at `Fighting`) | Live harness probe |
| 8 | 2nd boss ignored | The Big Hunk (`WhistlerAct.cpp:522`) checked only `C->Boss()` (first living boss) instead of all `C->BossIndices()` | `Game/Source/WipeoutBuggy/WhistlerAct.cpp:521-524` | Code inspection (any 2-boss wave such as Dam Finale or Endless) | Code analysis |
| 9 | Missing boss death anim | `Crowd.cpp:1483` set `S.GoneAt = Now` when `Now < S.FlatUntil` without excluding `S.Info->bBoss`, deleting boss death animations under Gnorman | `Game/Source/WipeoutBuggy/Crowd.cpp:1498` | Coast, seed 1 (`SurfVan` killed while `Now < FlatUntil`: `DeathAnimLen <= 0s`) | Live harness probe |
| 10 | Stale `Smash` after thaw | `EReaction::IceCrack` cleared `FrozenUntil` without resetting `S->Smash = 0.f` | `Game/Source/WipeoutBuggy/EndlessReactions.cpp:362` | Code analysis | Code analysis |

---

## Report-only findings (ranked worst first)

These change player-visible gameplay, balance, or UI, or need Unreal to judge, so they are reported here without changing code or `data/`.

### 1. Dam Waves 19 and 20 open Road 4 while its valley is still submerged under the 10 m lake
- **Where:** `Game/Source/WipeoutBuggy/DamFinale.cpp:155, 176` (`WaveOfFifteen` maps 30-wave Normal waves 19–20 to `WaveOfFifteen == 10`, whereas Road 4 tower sites open at `11` = Wave 21).
- **What happens:** On Dam in 30-wave Normal mode, `RoadsOpen` becomes `4` at Wave 19, so surfers spawn on Road 4 while `Lake == 10.0 m` and all Road 4 tower sites (`Site32`, etc.) still report `IsDry == false` (cannot be built on until Wave 21).
- **Repro:** Dam, seed 1, `SkipTo(19)` / `SkipTo(20)` in Normal mode (`RoadsOpen = 4`, `WaveOfFifteen = 10`, `Lake = 10.0`, `IsDry(Site32) = 0`; opens at Wave 21). Verified live in harness probe and included in `harness/scenarios/surprises-and-bosses.txt` (`Dam_Wave19_Road4_Submerged`).

### 2. `FGullHeist` `GullKeep` formula is inverted relative to `data/surprises.csv` and the F1 menu range
- **Where:** `Game/Source/WipeoutBuggy/SmallCoast.cpp:213` (`const float Pay = FMath::Max(0.f, 1.f - FMath::Clamp(SmallTools::Num(TEXT("GullKeep")), 0.f, 1.f));`) vs `data/surprises.csv:26` and F1 slider range `0..2`.
- **What happens:** Setting `GullKeep = 1.0` returns `0` XP drops (`Pay = 0`), whereas `GullKeep = 0.0` returns 100%, and values `> 1.0` are clamped to `1.0` (0 payback). Whether `GullKeep` is meant to be "fraction the gulls keep" (so `0..2` in F1 is wrong) or "fraction the player keeps" (so `1 - Clamp(...)` is inverted) needs owner/designer confirmation.
- **Repro:** Coast, seed 1, step 366 (`StartNow(ESmall::Gulls)` with `GullKeep = 1.0`: `DropsBeforeEnd = 8`, `DropsAfterStop = 8`, 0 returned). Verified live in harness probe and `harness/scenarios/surprises-and-bosses.txt` (`Coast_GullHeist_GullKeep1`).

### 3. Late Endless `float32` HP precision loss (~Extra 75+), `int32` count overflow (~Extra 360), and `+inf` unkillable boss (~Extra 560)
- **Where:** `Game/Source/WipeoutBuggy/GameData.cpp:323` (`FMath::Pow` scaling of Endless wave HP and counts).
- **What happens:** Verified live in harness probe: by Extra wave 80, boss HP reaches `1.946e10`, where `float32` ULP exceeds 1024 so single hits like `500` damage satisfy `HP - 500.f == HP` (boss becomes immune to small hits); by Extra wave ~560, boss HP overflows to `+inf` (unkillable). Full multi-map measurements past wave 150 are already documented in [findings/endless-long.md](endless-long.md).

### 4. Endless reaction neighbor splash melts any boss in ~1 second
- **Where:** `Game/Source/WipeoutBuggy/EndlessReactions.cpp:203, 284, 330, 373, 549, 566, 652`.
- **What happens:** Each reacting regular surfer near a boss deals ~1.5% `MaxHealth` splash (`FMath::Min(I.NeighborShare, I.BossShare)`) to the boss with no per-boss cooldown or damage cap per tick. In dense Endless waves, 60–70 neighboring surfers reacting around a boss delete 100% of the boss's HP almost instantaneously regardless of Endless HP scaling.
- **Status:** Code analysis (player-noticeable balance change; not modified).

### 5. Nonstop + `FRoundSave::CanKeep` erases up to 30% of remaining enemies during the 3-second wave-transition `Ready` window
- **Where:** `Game/Source/WipeoutBuggy/RoundSave.cpp:136`, `Nonstop.cpp:31-37`.
- **What happens:** With Nonstop enabled, `IsNearlyOver()` allows the wave to advance into `Ready` while up to 30% of the wave's enemies are still alive. If a round save triggers during that window (`CanKeep`), restoring the save drops those remaining enemies without awarding their XP or tank threat.
- **Status:** Code analysis.

### 6. Wave-end `FRoundSave::Watch` races `FSmallSurprises::End()`, and Wave 30 Win -> Endless suppresses surprise payback
- **Where:** `Game/Source/WipeoutBuggy/RoundGame.cpp:615`, `SmallSurprises.cpp:174`, `SmallCoast.cpp:211`, `SmallRedwater.cpp:260`, `SmallDam.cpp:222`.
- **What happens:** (a) `ARoundGame::CheckEnd()` changes `Phase` to `Ready` on frame N, while `FSmallSurprises::Advance()` does not run `End()` until the next tick (verified live: Coast seed 1 step 366 `StillRunningAfterCheckEnd = 1`), so a wave-end save taken immediately after `CheckEnd()` misses surprise payback drops. (b) On Wave 30 Win, `Game.IsOver()` is `true`, so `FGullHeist::Stop`, `FTumbleweedDerby::Stop`, and `FPlugholeBurps::Stop` suppress their payback drops even if the player clicks "Endless tide" immediately afterwards.
- **Status:** (a) verified live in harness probe; (b) code analysis.

### 7. Two identical fresh bosses clobber single-slot `Waiters*` and `Ramps[2]` (can leave invisible solid wall)
- **Where:** `Game/Source/WipeoutBuggy/FreshBosses.h:233, 238`, `FreshBosses.cpp:462-463`, `FreshFights.cpp:321`.
- **What happens:** `WaitersTo`/`WaitersCall` and `Ramps[2]` are single-instance slots on `FFreshBosses`. If two `LordThermidor` bosses exist at once (Endless / F1), the second cancels the first's waiter attraction; if two `ExcessBaggage` bosses shed shells, the second overwrites `Ramps[0..1]` while the first ramp's collision actor is replaced or orphaned.
- **Status:** Code analysis (needs Unreal collision actor check to judge visual/collision impact).

### 8. `FRoundSave::Load()` resets super-weapon `BornWave = 0` and clamps Endless egg / boss HP
- **Where:** `Game/Source/WipeoutBuggy/RoundSave.cpp:423, 497, 686`, `FreshBosses.cpp:866`.
- **What happens:** Restoring a round save resets super-weapon `BornWave` to `0` (affecting wave-age scaling), clamps restored `MaxHealth` to `1e9` (`RoundSave.cpp:686`), and clamps restored Big Brenda egg `Health`/`Hits` to `1000.0` (`FreshBosses.cpp:866`), dramatically weakening late-Endless bosses and eggs after reload.
- **Status:** Code analysis.

### 9. Endless Nonstop `Sell()` / `Move()` mid-fight wipes all map FX / Tornadoes / Waters and bypasses Excess Baggage suitcase / Klaus silence
- **Where:** `Game/Source/WipeoutBuggy/Endless.cpp:201, 219`.
- **What happens:** Selling or moving a tower mid-fight in Endless calls broad field resets that clear active map FX/tornadoes/waters and also clears `ExcessBaggage` suitcase-pack / `CuckooKlaus` silence on the moved tower.
- **Status:** Code analysis.

### 10. `FRunawayChest::Watch()` loses chests moved >= 10 cm by `FMapTrick::Carry`, and `PutAhead()` mismatches `ALootField::Beside()`
- **Where:** `Game/Source/WipeoutBuggy/RunawayChest.cpp:120, 477`.
- **What happens:** On Airport conveyor belts or Ship tilt, `FMapTrick::Carry` slides chests by more than 10 cm between frames, causing `Watch()`'s 10 cm position match to lose track of the sitting chest. Separately, `PutAhead()` uses a different placement heuristic than `ALootField::Beside()`.
- **Status:** Code analysis.

### 11. Car immobilized in Drive-Thru Garage (`bInGarage`) remains vulnerable to boss hits and unshakeable `ExcessBaggage` `Hang`
- **Where:** `Game/Source/WipeoutBuggy/RoundGame.cpp:1025-1054`, `FreshFights.cpp:645-656`.
- **What happens:** While the player is parked in the Drive-Thru Garage UI (`bInGarage`), bosses can still strike the car and `ExcessBaggage` can latch onto it (`Hang`) while steering inputs to shake it off are locked by the shop.
- **Status:** Code analysis.

### 12. HUD BossBar, off-screen boss arrow, and `TankHats` only track `Crowd->Boss()` (first living boss); `FTankHats::Save` omits `Met`
- **Where:** `Game/Source/WipeoutBuggy/RoundScreens.cpp:474, 924`, `TankHats.cpp:149, 225-242`.
- **What happens:** When two bosses are alive (Dam Finale returning bosses, Endless multi-boss waves, or Nonstop overlap), only the first boss in `Bosses` gets a HUD health bar, off-screen indicator, and Tank Hat tracking; also `FTankHats::Save` does not persist the `Met` set across save/load.
- **Status:** Code analysis.

### 13. `SurfVan` `Charge` has no wall, cliff, or tower collision checks
- **Where:** `Game/Source/WipeoutBuggy/Bosses.cpp:177-186`.
- **What happens:** During `EBossAct::Charge`, `SurfVan` advances directly along its charge vector without checking `Grid.CanWalk` or tower collision, so it can clip through houses, cliffs, or tower bases.
- **Status:** Code analysis (needs Unreal visual check).

### 14. Endless Wave 10+ `ReleaseEscort()` triggers early if `EndBoss` dies before `MidBoss` spawns at `t = 20s`
- **Where:** `Game/Source/WipeoutBuggy/RoundGame.cpp:831`.
- **What happens:** In Endless waves that schedule both an `EndBoss` and a delayed `MidBoss` (`t = 20s`), killing the `EndBoss` before `t = 20s` sees no living boss and releases the escort early before the `MidBoss` arrives.
- **Status:** Code analysis.

### 15. Dam F1 `FinaleOn = false` silently disables `EndBossEndsRound`
- **Where:** `Game/Source/WipeoutBuggy/RoundGame.cpp:829`, `DamFinale.cpp:284`.
- **What happens:** Switching off the Dam Finale in F1 suppresses the finale's win trigger without restoring the standard `bCrowned` wave-end path, so players must kill every remaining regular surfer on Wave 30 after `SurferKing` dies.
- **Status:** Code analysis.

### 16. Live F1 tuning gaps across small surprises
- **Where & what happens:**
  - `FLunchBreak` (`SmallCoast.cpp:64-78`): lowering `LunchSeconds` live leaves already-assigned `S.StopUntil` frozen at the old longer duration.
  - `FCraterMice` (`SmallMoon.cpp:63`): negative `Fmod` result when angle wraps negatively.
  - `FPlugholeBurps` (`SmallDam.cpp:179`): changing `BurpCount` mid-run can cause 0 or 2 chests to drop.
  - `FReturnToSender` (`SmallCorn.cpp:72`): setting `CowHighMetres = 6` causes an instant bounce on frame 1.
  - `FSoupToGo` (`SmallSki.cpp:88`): no frame-0 grace window (instant pickup if car is already on the spot).
  - `FAbandonPool` (`SmallShip.cpp:286`): `PoolRingMetres` is clamped to `5.f` in code even though the F1 slider allows down to `3.f`.
- **Status:** Code analysis.

### 17. Minor player-noticeable surprise quirks (reported for design judgment)
- `HitWorth` scales with `W->HealthMultiplier` while basic `Surfer` has `HealthGrows = False`.
- `FGullHeist` can steal a 690 XP boss star if active when a boss dies.
- `FLooseChange` holds the wave open up to 18s (recently raised from 12s in `04f6cff5`).
- `FSoupToGo` awards the full 25% heal even if triggered at `0.1s`.
- `FCraterMice` final shout says `"+30 XP"` (total, not just the bonus).
- `FGooseControl` can trigger late in a wave; `FDustin` can drop in `Ready`; `FSafetyInspection` credits `FTankHats::Queued` even on `Leave()`.
- `FGullHeist::MakeSolid` enables `BlockAll` collision at 0.7s even if the car is overlapping the spot (needs Unreal check).
- `SmallNew::Bump` leaves `S.Kick` unset; `FReturnToSender` dust ignores `Drift`; `FGooseControl` and `FMintCondition` do not exclude `ChainSurfer`; `FReserved` and `FLooseChange` allow `CrowdCarrier`.

---

## Seeded scenarios

`harness/scenarios/surprises-and-bosses.txt` provides reproducible seeded runs across all 8 maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`), including:
- Dam Waves 19–20 (Road 4 active under 10 m lake) and Wave 30 (`SurferKing` + returning bosses)
- Coast `GullHeist` with `GullKeep = 1.0`
- Fresh bosses (`LordThermidor` on Ship, `BigBrenda` on Corn, `ExcessBaggage` on Airport, `CuckooKlaus` on Ski, `PlanetGouda` on Moon)
- Two bosses at once (`SurfVan` + `KiteCaptain` on Coast, Wave 30 on Moon)

Run with:
```bash
python3 harness/harness.py run harness/scenarios/surprises-and-bosses.txt
```

## What was tested and what was not tested
- **Tested:** Headless Linux C++ harness builds, `node sim/check-data.mjs`, `python3 Game/Tools/speed_check.py lint`, `python3 harness/harness.py saves` (37/37), `first-look.txt`, `against-unreal.txt`, `surprises-and-bosses.txt`, and targeted C++ probes on all 8 real exported maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`).
- **Not tested:** Unreal Engine Windows/Editor build, live visual/audio rendering, Dam Finale camera/cutscene playback, `BlockAll` overlap physics in Unreal, and `python Game/Tools/speed_check.py count`.
