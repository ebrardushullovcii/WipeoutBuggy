# The bosses, special enemies, and small surprises that never ran in the harness

*Audit findings (not decided). Written on 26 December 2026 from code inspection against `origin/next` (`aacf1a2d`) and a before/after harness rerun of `harness/scenarios/surprises-and-bosses.txt` around PR #430 (`7894d8bf`).*

## Scope and what was tested vs. not tested

Until PR #430 / PR #434 (`5dddf5b7`) added `crowd.json`, `wildlife.json`, `merged.json`, `items.json`, and `FPackageName::DoesPackageExist` wiring to the headless harness:

- The **5 original bosses** (`SurfVan`, `BoardGiant`, `KiteCaptain`, `SharkRider`, `SurferKing`) never executed `MoveBoss()` (`S.Kind == 0`; `BoardGiant`'s smash was cancelled on frame 1).
- The **10 special enemy jobs** in `ESpecialJob` (`MelonDad`, `Builder`, `Lullaby`, `Beachcomber`, `BalloonSeller`, `Hitchhiker`, `WorriedMum`, `CardboardSneak`, `Twins`, `TireRoller`) were dropped at spawn in `SpecialEnemies.cpp`.
- The **6 original small surprises** (`FLunchBreak`, `FGullHeist`, `FMirage`, `FTumbleweedDerby`, `FSafetyInspection`, `FPlugholeBurps`) were skipped when `bWild == false`.

**Tested:**
- Live harness comparison of all 10 variants in `harness/scenarios/surprises-and-bosses.txt` before PR #430 vs. with PR #430 (`7894d8bf`).
- Full code-level audit of the 5 original bosses, 10 special enemy jobs, and 6 original small surprises across odd moments (wave start/end, `Ready` break, `Won`/`Lost`, mid-move `FRoundSave::Snap`/`LoadOther`, two at once, Endless mode, and missing `Car`).
- Line numbers verified against `origin/next` (`aacf1a2d`).

**Not tested:**
- Live C++ reproducer probes and patches for the findings below were not run or applied because the `count3/average-wide-coast-vm6` balance count took priority and chats wrapped up immediately afterward. Every bug below is marked as a **code-level finding** ready for seeded verification and fixes.
- No Unreal Editor / Windows MSVC testing.

---

## 1. Impact of PR #430 on PR #396, #400, and #401

### 1.1 Before vs. with PR #430 on `harness/scenarios/surprises-and-bosses.txt`

8 of 10 scenario variants changed once PR #430 enabled `crowd.json`, `wildlife.json`, `merged.json`, and `items.json`:

| Variant | Changed? | Kills | Total dmg | Peak alive | Tank | Car | Why |
|---|---:|---:|---:|---:|---:|---:|---|
| `Coast_GullHeist_GullKeep1` | No | 0 -> 0 | 0.0 -> 0.0 | 20 -> 20 | 100.0 -> 100.0 | 130.0 -> 130.0 | `player: idle` with no killing towers yields no XP drops for Gull Heist |
| `Coast_TwoBosses_AtOnce` | Yes | 3 -> 2 | 18.9 -> 12.6 | 8 -> 21 | 100.0 -> 100.0 | 126.6 -> 124.3 | `SurfVan` now runs `MoveBoss()` and unloads crew |
| `Redwater_Mirage_And_Boss` | No | 0 -> 0 | 0.0 -> 0.0 | 20 -> 20 | 100.0 -> 100.0 | 130.0 -> 130.0 | Mirage only lures; `player: idle` deals no damage |
| `Dam_Wave19_Road4_Submerged` | Yes | 7 -> 8 | 605.7 -> 511.2 | 561 -> 560 | 86.5 -> 89.6 | 82.1 -> 100.7 | Special enemies & real `crowd.json` timings now active |
| `Dam_Wave30_Finale_Bosses` | Yes | 19 -> 16 | 407.7 -> 244.8 | 626 -> 626 | 89.0 -> 92.1 | 76.1 -> 93.9 | Original bosses run `MoveBoss()` with real clip lengths |
| `Ship_LordThermidor_Entrance` | Yes | 0 -> 2 | 0.0 -> 12.6 | 6 -> 6 | 99.5 -> 99.5 | 125.4 -> 128.3 | Real `crowd.json` clip timings and `Ways[]` |
| `Corn_BigBrenda_And_Eggs` | Yes | 1 -> 3 | 6.3 -> 18.9 | 11 -> 9 | 100.0 -> 99.7 | 126.0 -> 128.3 | Real `crowd.json` clip timings and `Ways[]` |
| `Airport_ExcessBaggage_Boss` | Yes | 1 -> 2 | 6.3 -> 12.6 | 6 -> 6 | 100.0 -> 99.7 | 126.0 -> 128.9 | Real `crowd.json` clip timings and `Ways[]` |
| `Ski_CuckooKlaus_Boss` | Yes | 1 -> 1 | 6.3 -> 6.3 | 6 -> 6 | 100.0 -> 99.1 | 126.0 -> 128.9 | Real `crowd.json` clip timings and `Ways[]` |
| `Moon_PlanetGouda_Wave30` | Yes | 1 -> 3 | 6.3 -> 18.9 | 5 -> 5 | 100.0 -> 100.0 | 125.7 -> 127.9 | Real `crowd.json` clip timings and `Ways[]` |

### 1.2 Which earlier PR #396 / PR #400 proofs rested on un-run features

- **PR #396 (small surprises):** Standalone C++ probes manually forced `bArt[...] = true` and called `StartNow()` to bypass missing `wildlife.json`. Natural `Prepare()` + `Advance()` triggering of the 6 original small surprises had not run in the harness prior to PR #430.
- **PR #400 (bosses & finale):** The 5 original bosses had `S.Kind == 0` so `MoveBoss()` never executed; the `bCrowned` sandcastle wave-end fix was verified via a manually injected `FCastle` because real `Builder` spawns were skipped in `SpecialEnemies.cpp`; the 5 fresh bosses ran on fallback clip timings rather than `crowd.json`.

---

## 2. Original 5 bosses — code-level findings (`SurfVan`, `BoardGiant`, `KiteCaptain`, `SharkRider`, `SurferKing`)

### Clear bug candidates (no intentional balance change)

1. **`SurferKing` `BigWave` survives wave end, hits car during `Ready` break, and keeps running after `Won`/`Lost`**
   - **Files:** `Game/Source/WipeoutBuggy/Crowd.h`, `Game/Source/WipeoutBuggy/BossMoves.cpp:221-250`, `Game/Source/WipeoutBuggy/Crowd.cpp:942`
   - **Cause:** `DropPending()` does not clear `Waves`, and `MoveWaves(float Dt)` checks `!Round->IsOver()` rather than `Round->GetPhase() == ERoundPhase::Fighting` (and continues advancing/exploding/playing audio after round end).
   - **Suggested fix:** Clear `Waves` in `DropPending()` and stop/clear `Waves` outside `ERoundPhase::Fighting`.

2. **Deferred `Births` (`SurfVan` `Unload`, `SurferKing` angry `Drop`/`Burst`) spawn live fighting surfers after `Lose()`/`Celebrate()` or during `Ready` break**
   - **Files:** `Game/Source/WipeoutBuggy/Crowd.cpp:1855-1860`, `Game/Source/WipeoutBuggy/RoundGame.cpp`
   - **Cause:** `ACrowd::Celebrate()` does not clear `Births`, and Nonstop `CheckEnd()` transitioning to `Ready` can leave pending deferred spawns queued (`+0.3s` / `+0.47s`).
   - **Suggested fix:** Clear `Births` in `ACrowd::Celebrate()` and guard deferred `Births` execution when `Round->IsOver()` or not `Fighting`.

3. **`ACrowd::Celebrate()` clears `S.bUnder` without calling `EndAct(S)`**
   - **Files:** `Game/Source/WipeoutBuggy/Crowd.cpp:1855-1865`, `Game/Source/WipeoutBuggy/BossMoves.cpp`
   - **Cause:** Clearing `S.bUnder` directly leaves `SharkRider`'s `SharkFin`/`SandWake`/`SandBulge` props and `KiteCaptain`'s ground landing target disc lingering on game over.
   - **Suggested fix:** Call `EndAct(S)` for active bosses in `Celebrate()`.

4. **Merged towers take 2x AoE damage from `SurferKing::BigWave` and boss `StrikeAhead`**
   - **Files:** `Game/Source/WipeoutBuggy/BossMoves.cpp:107, 422, 544`
   - **Cause:** Loops iterate `Round->AllTowers()` without skipping hidden sub-towers of a merged tower (`Halves[0]`, `Halves[1]`, and the merged actor share the same position), so `FMergedAct::ShareHealth()` sums damage across halves.
   - **Suggested fix:** Skip hidden merged halves (`MergedTowers::IsHidden(*T)` or equivalent) in boss tower AoE loops.

5. **`KiteCaptain` frozen/stopped mid-air triggers a phantom crash from ground level**
   - **Files:** `Game/Source/WipeoutBuggy/Bosses.cpp:114-126`, `Game/Source/WipeoutBuggy/BossMoves.cpp`
   - **Cause:** `StopUntil` sinks `KiteCaptain` to `Lift == 0` while leaving `B.bFalls = true` and `Act != Fall`; once `StopUntil` expires, `MoveCaptain` enters `Fall` from `Lift == 0` and crashes on the ground. Also airborne death does not sync `Was.Z`.

6. **`BoardGiant` back-kick overwrites longer `StopUntil` and replays stale `StopClip`**
   - **Files:** `Game/Source/WipeoutBuggy/Bosses.cpp:313`
   - **Cause:** `S.StopUntil = Now + 2.0;` truncates a longer existing stun/freeze (instead of `FMath::Max(S.StopUntil, Now + 2.0)`) and leaves a previous `StopClip` (e.g. `Wrestled`) untouched instead of resetting to `ESurferClip::Dazed`.

7. **`SeeCar()` returns `(1e6, 0)` when `Car == nullptr`, rotating bosses due East (+X)**
   - **Files:** `Game/Source/WipeoutBuggy/BossMoves.cpp:61-70`
   - **Cause:** When `Round->Car()` is null, `SeeCar()` returns a large `+X` vector instead of `FVector2f::ZeroVector`, causing `TurnBoss` during `BoardGiant::Shield`, `SurfVan::Warn`, and `MoveSmash` to turn due East.

8. **Additional boss lifecycle & interaction bugs (code-level)**
   - `ACrowd::BringBack()` teleports bosses without calling `EndAct()`.
   - `ACrowd::Pieces` leaks entries belonging to dead bosses.
   - `FindsGnorman` leaves `SurfVan` in `Charge` while hooked and writes `Mood = Walk` directly, leaking `TankSlot`.
   - `ToppsAct::BossEvery` targets `bUnder` `SharkRider` and only inspects `C->Boss()` rather than `BossIndices()`.
   - `WeaponFlamingoBlender` spends its smoothie jug on a submerged (`bUnder`) `SharkRider`.
   - `StartMove()` does not validate `EBossAct` against the boss type.
   - `RoundSave::PutMoment()` skips `WalkOn` for off-road bosses.

### Report-only / player-noticeable boss notes

- Mid-wave `FRoundSave::Snap()` does not serialize active boss move state (`Waves`, `Births`, `bUnder`, airborne `Lift`, mid-move cooldowns).
- `SurfVan` charge can clip through map walls on tight turns.
- HUD and `TankHats` assume a single boss (`C->Boss()`) when two bosses are alive simultaneously.

---

## 3. Special enemies — code-level findings (all 10 `ESpecialJob` roles)

### Clear bug candidates

1. **`LastWaveGivesUp` never calls `Surfers->DropPending()`**
   - **Files:** `Game/Source/WipeoutBuggy/RoundGame.cpp:650-660`
   - **Cause:** If an open `Builder` sandcastle still has `C.Left > 0` when `LastWaveGivesUp` clears the final few surfers, `Alive()` hits `0` while the castle stays pending, hanging the last wave until `WaveHangs` fires.

2. **Missing `Car` while a `Hitchhiker` is riding (`Phase > 0`) leaves her hidden and invulnerable forever**
   - **Files:** `Game/Source/WipeoutBuggy/SpecialStunts.cpp:150-165`
   - **Cause:** Early `if (!Car) return;` prevents detaching/dropping riding Hitchhikers when the car is gone, hanging the wave.
   - **Suggested fix:** Detach and drop any riding Hitchhikers back onto the road when `Car == nullptr`.

3. **`Hitchhiker` boarding an already-drifting or airborne car is `ThrowOff()`'d on the same tick**
   - **Files:** `Game/Source/WipeoutBuggy/SpecialStunts.cpp:147-205`
   - **Cause:** `CarDrifts` / `CarInAir` accumulate while `!Riders()` and are not cleared on `GetOn()`, so a Hitchhiker jumping on while the car is already drifting/landing is immediately thrown off on the boarding tick.

4. **Mid-wave `Snap()` + `LoadOther()` duplicates `Twins` (`2 -> 4 -> 8`) and resets `J.Force` to `1.f`**
   - **Files:** `Game/Source/WipeoutBuggy/RoundSave.cpp`, `Game/Source/WipeoutBuggy/SpecialEnemies.cpp`, `Game/Source/WipeoutBuggy/SpecialStunts.cpp:547-590`
   - **Cause:** Reloading a mid-wave snapshot re-initializes Twin pairing for each saved Twin, spawning extra partners and clobbering `J.Force`.
   - **Related `Twins` lifecycle bugs (`SpecialStunts.cpp:551`):** When a partner exits via `Leave()`, `KeepTogether()` leaves `Lead.Hits = 2 * Force`, can copy a `Wipeout` clip for 0.6s, and can wake a hanging Twin during `Lose()`.

5. **`FlyMelons()`, `RunCastles()`, and `RunNaps()` keep acting during `Ready` wave breaks and after Game Over**
   - **Files:** `Game/Source/WipeoutBuggy/SpecialEnemies.cpp:309-311`, `Game/Source/WipeoutBuggy/SpecialJobs.cpp:129-155, 400-445, 554-580`
   - **Cause:** In-flight melons can damage the tank or car during `Ready` and still play splats/mutate `News.TankHitFrom` after `Won`/`Lost`; `RunCastles()` spawns guests during Nonstop `Ready` and allows a coasting car to smash castles after `Won`; `RunNaps()` wakes towers / plays sounds after Game Over and does not clear naps on knocked-out or merged sub-towers.

6. **Dead `Lullaby` singer locks its target tower out from a second singer for ~3.3–3.55 s**
   - **Files:** `Game/Source/WipeoutBuggy/SpecialEnemies.cpp:449-490`, `Game/Source/WipeoutBuggy/SpecialJobs.cpp`
   - **Cause:** `Beaten()` does not clear `J->Phase = 0; J->Tower = nullptr;`.

7. **`FRoundRules::Check()` false-positives `SurferStuck` on stationary active special enemies**
   - **Files:** `Game/Source/WipeoutBuggy/RoundRules.cpp:51-58`
   - **Cause:** Standing `MelonDad` (after 15s), `Builder`, and `Lullaby` trip `SurferStuck` because `RoundRules` does not check whether `Special` has an active stationary job on that surfer.

8. **Smaller special-enemy code bugs**
   - `BalloonSeller` `Disturb()` (`SpecialEnemies.cpp:340-370`) attributes car-freeze pop damage to a stale `S.HeldBy` tower.
   - `TireRoller` rammed while dizzy returns straight to bowling (`SpecialStunts.cpp`).
   - Stand-in `CardboardSneak` (`Kind == 0`) cancels its first swing before `0.667s` (`SpecialJobs.cpp`).

### Report-only / balance-sensitive special-enemy findings

- **Sandcastle `SmallSurfer` guests skip `Newer.Health()` (`SpecialJobs.cpp`):** In late waves and Endless, castle guests spawn with ~106x–108x intended HP because `Newer.Health()` scaling is bypassed. Fixing this is player-visible and balance-significant, so it is reported only.
- **Mid-wave `FRoundSave::Snap()` drops transient special state:** `Melons`, `Castles`, `Naps`, `Jobs`, `Outfits`, and `Props` are not serialized across mid-wave saves.
- **Endless `%HP` scaling:** `BalloonSeller` airborne vs. grounded damage inversion, `TireRoller`, `Hitchhiker`, and uncapped `MelonDad` car damage scale aggressively in Endless.

---

## 4. Original 6 small surprises — code-level findings

(`FLunchBreak`, `FGullHeist`, `FMirage`, `FTumbleweedDerby`, `FSafetyInspection`, `FPlugholeBurps`)

### Clear bug candidates

1. **Cross-round reward leak on `Restart()` / `Load()`**
   - **Files:** `Game/Source/WipeoutBuggy/Surprises.cpp:62-70`, `Game/Source/WipeoutBuggy/SmallSurprises.cpp:136-145`, `Game/Source/WipeoutBuggy/SmallCoast.cpp:211`, `Game/Source/WipeoutBuggy/SmallRedwater.cpp:263`, `Game/Source/WipeoutBuggy/SmallDam.cpp:222`
   - **Cause:** `ARoundGame::Restart()` sets `Phase = Ready` (`IsOver() == false`) before `ASurprises::NewRound()` calls `Small.Reset()` -> `It->Stop(*Round)`. An active `GullHeist`, `TumbleweedDerby`, or `PlugholeBurps` therefore pays out the previous round's stolen XP or chest into the newly started or loaded round.
   - **Suggested fix:** Pass a silent-reset flag (or suppress payouts inside `Reset()` when transitioning to a new round `Serial`).

2. **`FMirage` traps `Twins` (`S.Kind > 0`) for 10s and leaves 21s `FooledRest` Decoy immunity on refused specials**
   - **Files:** `Game/Source/WipeoutBuggy/SmallRedwater.cpp:57, 73-83`, `Game/Source/WipeoutBuggy/SpecialStunts.cpp`
   - **Cause:** `Mirage` lures surfers first and only checks `Has(S, SmallCrowd::Dive)` inside `Falls` (`Refused`). `Twins` bypass `Refused` cleanly and get stuck in Mirage without dive clips; refused `MelonDad`/`WorriedMum`/`Lullaby` have their moves aborted and inherit 21s `FooledRest` Decoy immunity.
   - **Suggested fix:** Filter eligibility (`Has(S, Dive)` / normal non-special check) before `Crowd.Lure()` instead of rejecting after arrival.

3. **`FTumbleweedDerby::Start()` can fail to spawn the golden tumbleweed (`i == 0`) while still announcing the chest**
   - **Files:** `Game/Source/WipeoutBuggy/SmallRedwater.cpp:205-238`
   - **Cause:** If `CanRoll(Game, P)` rejects `i == 0`, the loop `continue`s without spawning the golden ball, yet Derby still starts and announces `"The golden one has a chest inside"`.

4. **`FGullHeist::Stop()` drops payback XP if `Game.Car() == nullptr`**
   - **Files:** `Game/Source/WipeoutBuggy/SmallCoast.cpp:210-218`
   - **Cause:** When `Car()` is null, payback XP is skipped instead of falling back to `Nest` or `Game.Map().Tank`.

5. **`FLunchBreak::Stop()` truncates longer non-freeze tower stuns; live F1 `LunchSeconds` shrink freezes surfers in `LunchGetUp`**
   - **Files:** `Game/Source/WipeoutBuggy/SmallCoast.cpp:46, 64-105`

6. **`FSmallSurprises::Prepare()` is never invoked from `Advance()` after `Restart()` if `Draw()` does not run**
   - **Files:** `Game/Source/WipeoutBuggy/SmallSurprises.cpp:140, 181, 197`

7. **`FSafetyInspection` seats 21–29 stack at `Along = 0` when `Front` is 25–35 m, and credits `++FTankHats::Queued` on `Leave()`**
   - **Files:** `Game/Source/WipeoutBuggy/SmallDam.cpp:42-140`

8. **Same-frame `ASurprises::Advance()` before `CheckEnd()` races `FRoundSave::Watch()`**
   - **Files:** `Game/Source/WipeoutBuggy/RoundGame.cpp`

### Report-only / player-noticeable surprise findings

- **`FPlugholeBurps::Land()` (`SmallDam.cpp:324`) multiplies base `Surfer` HP by `W->HealthMultiplier`:** Produces 9.5x–63x intended damage in late waves.
- **`FGullHeist` `GullKeep` (`SmallCoast.cpp:213`) uses `1.f - FMath::Clamp(Num("GullKeep"), 0.f, 1.f)`:** Inverted relative to `data/surprises.csv` and the F1 slider range `0..2`.
- **`FPlugholeBurps` cut short before 6.1 s drops no chest** despite announcing `"One of these is a chest"`.
- **`FGullHeist` can be won on an empty nest** before any gull reaches it (`Taken > 0` vs. `bHeld`).
- **`NonstopShareLeft = 0.30` aborts all 6 small surprises** while 30% of the wave is still fighting.
- **`Beachcomber` + `GullHeist` XP multiplication loop** when stolen/returned XP stars are re-collected.
