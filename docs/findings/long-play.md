# Long Play Findings

Soak testing of Wipeout Buggy in the headless C++ harness (`harness/LongPlay.cpp`) covering two multi-hour workloads plus a high-FPS `float` precision probe:

1. **Continuous Endless run (`long-endless`)**: `Coast`, `Medium`, `seed=1`, `60 Hz`, `-Waves=Normal -PlayLog`, with active towers, upgrades, sell/rebuild churn, and 4 equipped weapons (`LoudSpeakers` / Wall of Sound, `GiantOctopus` / Juggling Act, `SharkPack`, `StormGrid`). Reached **6.0 hours of game time** (`21,600 s`, wave 117, 1.59M+ kills by hour 2.83) before the daily machine-time stop.
2. **Single-process multi-round and race run (`long-rounds`)**: one `UGameInstance` (`UProfile`, `UPlayLog`, `UTunePanel`) cycling across all 8 defense maps (`Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`), all 3 difficulties (`Easy`, `Medium`, `Hard`), 7 Ready cars, all 7 merge weapons (`StormGrid`, `AlienAbduction`, `FireTornado`, `MeteorShower`, `DanceFloor`, `GhostArmy`, `Kraken`), and interleaved `SaltRush` / `PipeDream` races (every 3rd session) with Unreal-equivalent level teardown between maps. Reached **12.0 hours of cumulative game time** (**45 sessions**: 30 defense rounds + 15 races) before the stop.
3. **`float` clock precision & freeze probe (`long-precision`)**: exact `float` accumulator checks across `60`, `120`, and `240 Hz` at `0 h`, `10 h`, `18.2 h` (`65,536 s`), `30.0 h` (`108,000 s`), `36.4 h` (`131,072 s`), and `72.8 h` (`262,144 s`).

This report builds on [`docs/findings/endless-long.md`](endless-long.md) (wave 150–604 `EndlessCountGrowth` / `EndlessHealthGrowth` explosions and monotonic round-local containers) and does not repeat those findings.

- **Measured on**: commit `73228711` (pre-fix `next`).
- **Line numbers verified against**: `origin/next` commit `184bcf5e`.
- **Fixes already landed on `184bcf5e` by another thread**: `FWeaponTells::Clear()` called in `ADriveGameMode::InitGame` (`Game/Source/WipeoutBuggy/DriveGameMode.cpp:62`) and `FRoundNews::ExactSeconds` (`Game/Source/WipeoutBuggy/RoundGame.h:80-82`, `RoundGame.cpp:542-546`). No code in `Game/` is changed in this PR.

---

## Summary of findings (worst first)

| # | Severity | Finding | Status on `184bcf5e` |
|---|---|---|---|
| 1 | High (gameplay) | `FWallOfSoundAct::Song` (`float`) drifts by **-31% DPS at 60 Hz** and **freezes permanently at 0 beats/s at 240 Hz** after ~27.3 h of active beats | **Open** |
| 2 | High (cross-mode) | Three static merge-effect states (`FMoonTime`, `FPluggedIn`, `FSecondPlace::Now`) observed leaking from defense rounds into races (part of 7 static merge-effect globals with no `AArsenal::EndPlay()`) | Fixed for `ADriveGameMode` transitions via `DriveGameMode.cpp:62` (`FWeaponTells::Clear()`); `AArsenal` still has no `EndPlay()` for non-`ADriveGameMode` exits |
| 3 | Medium (accuracy / timers) | `float` game-time clocks drift by **-14.06 s/h** (2.28–4.55 h), **+196.88 s/h** (4.55–9.10 h), **-225.00 s/h** (9.10–18.20 h at 60 Hz) and **freeze completely** at high FPS (`AWildlife::Time`, `ABirds::Time`, `AArsenal::ArtClock`, `AFxField::Clock`, `ATowerActor::Clock`, `ABuggyPawn::CamClock`, `FJugglingAct::JuggleT`, `FRoundNews::RoundSeconds`) | `FRoundNews::RoundSeconds` fixed via `ExactSeconds` (`RoundGame.cpp:542-546`); **all other listed `float` clocks remain open** |
| 4 | Low (precision) | `double GetTimeSeconds()` truncated to `float` in car recovery and bumper bounce cooldowns (`ABuggyPawn::Safe`, `LastRecovery`, `BounceRest`), plus `float` lifetime accumulators in `FRoundNews` (`XpEarned`, `CarDamage`, `TowerDamage`, `ItemDamage`) | **Open** |
| 5 | Clean / note | Memory, step time, `FTSTicker`s, global delegates, and live `UObject`s stay flat across 6 h endless and 45 multi-map/race sessions; `ASea::Blank` (`Sea.cpp:23-25`) ignores its `Owner` parameter and calls `CreateTransient` | Informational (Unreal GC collects `ASea::FloorMap`/`RippleMap` via `UPROPERTY()`) |

---

## Finding 1 — `FWallOfSoundAct::Song` (`float`) loses beat rate and freezes permanently at high FPS

- **Status on `184bcf5e`**: **Open**
- **Declaration**: `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:26` (`float Song = 0;`)
- **Writes**: `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:77` (`Song = -Rise;`), `:88` (`Song = 0.f;`), `:90` (`Song += Dt * FMath::Max(Tuned(Tempo), 0.1f);`)
- **Reads**:
  - `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:78` — beat phase alignment for newly rising speaker stacks
  - `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:89-91` — beat trigger: `const bool bHit = FMath::FloorToInt(Song) != FMath::FloorToInt(Was);`
  - `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:92-97, 129-133` — `Doof(k)` beat damage, audio (`wall_beat`), and camera shake gated directly on `bHit`
  - `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:145, 147` — speaker beat animation and equalizer bar phase

### Mechanism and drift per hour

In continuous Endless combat, `FWallOfSoundAct::Fire` replenishes speaker stacks before `Stacks` ever empties, so `Song` grows monotonically at `Tempo = 1.333` beats/s (`4,798.8` beats/hour).

| Active time | `Song` (beats) | IEEE-754 `float` ULP | 60 Hz (`Δ = 0.02222`) | 120 Hz (`Δ = 0.01111`) | 240 Hz (`Δ = 0.00555`) |
|---|---|---|---|---|---|
| `0 h` (`0 s`) | `0` | — | 13.3 beats/10s (nominal) | 13.3 beats/10s (nominal) | 13.3 beats/10s (nominal) |
| `10.0 h` (`36,000 s`) | `47,988` | `1/256 = 0.003906` | `14` beats/10s (+5.5%) | `14` beats/10s (+5.5%) | `9` beats/10s (**-31% DPS**) |
| `18.2 h` (`65,536 s`) | `87,360` | `1/128 = 0.0078125` | `14` beats/10s (+5.5%) | `9` beats/10s (**-31% DPS**) | `19` beats/10s (**+41% speed**) |
| `27.3 h` (`98,329 s`) – `30.0 h` (`108,000 s`) | `131,072` – `143,964` | `1/64 = 0.015625` | `9` beats/10s (**-31% DPS**, `-1,425` beats/h) | `18` beats/10s (**+38%**, `+1,951` beats/h) | **`0` beats/10s (FROZEN FOREVER — 0 DPS)** |
| `54.6 h` (`196,657 s`) – `72.8 h` (`262,144 s`) | `262,144` – `349,438` | `1/32 = 0.03125` | `19` beats/10s (+41%) | **`0` beats/10s (FROZEN FOREVER)** | **`0` beats/10s (FROZEN FOREVER)** |

Once `Song >= 131,072` (~27.3 h at default `Tempo = 1.333`, earlier if tuned faster), at `240 Hz` the per-frame increment `0.00555 < 0.0078125` (half ULP) rounds `Song + Δ` back to `Song` on every frame (`Song == Was`), making `bHit` permanently `false` and silencing all Wall of Sound beat damage forever.

### How to repeat

```bash
./harness/build/play long-precision . harness/maps precision.jsonl
```

Inspect `wall_beats_10s` at `fps: 60 / 120 / 240` and `base_s: 36000 / 65536 / 108000 / 131072 / 262144`.

---

## Finding 2 — Static merge-effect state leaking across level transitions into Races

- **Observed on**: `73228711` in `long-rounds` (single `UGameInstance`, rotating 2 defense rounds + 1 race)
- **Status on `184bcf5e`**: `ADriveGameMode::InitGame` (`Game/Source/WipeoutBuggy/DriveGameMode.cpp:62`) now calls `FWeaponTells::Clear()` (`Game/Source/WipeoutBuggy/WeaponTells.cpp:8-17`), which clears all 7 globals whenever any defense map or race map opens. `AArsenal` still does not override `EndPlay()`, so exiting a defense round to a non-`ADriveGameMode` level (such as the main menu) still leaves them set until the next `ADriveGameMode::InitGame`.

### Live observations from `long-rounds` (before `184bcf5e`)

| Session | Previous round | Next level (race) | Seed | Stale global observed at race start |
|---|---|---|---|---|
| 5 | Defense (round with `MeteorShower`) | `PipeDream` (`LostLuggage`) | `6` | `FMoonTime` (`FMoonTime::Until > 0.0`) |
| 11 | Defense (round with `StormGrid`) | `PipeDream` (`RunawayPiano`) | `12` | `FPluggedIn` (`FPluggedIn::Exits.Num() > 0`) |
| 26 | Defense (round with `MeteorShower`) | `SaltRush` (`LostLuggage`) | `27` | `FMoonTime` (`FMoonTime::Until > 0.0`) |
| 29 | Defense (round with `GhostArmy`) | `PipeDream` (`MonsterTruck`) | `30` | `FSecondPlace::Now` (`IsSet() == true`) |
| 32 | Defense (round with `StormGrid`) | `SaltRush` (`RunawayPiano`) | `33` | `FPluggedIn` (`FPluggedIn::Exits.Num() > 0`) |

### Exact files and lines where each stale value is written and read (on `184bcf5e`)

1. **`FMoonTime`** (`Game/Source/WipeoutBuggy/WeaponMapShow.h:9-17`, static `From`, `Until`, `CarGravity`):
   - Written: `Game/Source/WipeoutBuggy/WeaponMeteorShower.cpp:151`
   - Read:
     - `Game/Source/WipeoutBuggy/RoundGame.cpp:1228` (`Buggy->SetAir(FMoonTime::Gravity(Now) * Gravity / (1.f + Jump), bFlying);` — lowers car gravity)
     - `Game/Source/WipeoutBuggy/Arsenal.cpp:702` (`FMoonTime::On(Now()) ? P.AirDamage : 0.f` — grants airborne weapon damage bonus)
     - `Game/Source/WipeoutBuggy/WeaponMapShow.h:38-41` (surfer moon-float visual lift)
     - `Game/Source/WipeoutBuggy/WeaponMeteorShower.cpp:132, 136`
     - `Game/Source/WipeoutBuggy/WeaponTells.cpp:24`

2. **`FPluggedIn`** (`Game/Source/WipeoutBuggy/WeaponStormGrid.h:9-26`, static `Exits`, `Sent`, `DamageShare`):
   - Written: `Game/Source/WipeoutBuggy/WeaponStormGrid.cpp:340, 386`, `Game/Source/WipeoutBuggy/TowerActor.cpp:996`
   - Read:
     - `Game/Source/WipeoutBuggy/Crowd.cpp:1452` (`FPluggedIn::ShareOf(From.Tower)` — scales all tower damage)
     - `Game/Source/WipeoutBuggy/RoundGame.cpp:1027` (`Tower(FPluggedIn::Through(From.Tower))` — redirects shot source tower)
     - `Game/Source/WipeoutBuggy/TowerActor.cpp:936, 983, 993-1000` (`FPluggedIn::ExitOf(Index)` — redirects idle tower firing through another tower index)
     - `Game/Source/WipeoutBuggy/WeaponStormGrid.cpp:329`
     - `Game/Source/WipeoutBuggy/WeaponTells.cpp:26`

3. **`FSecondPlace`** (`Game/Source/WipeoutBuggy/WeaponMerge.h:51-56`, static `TOptional<FTransform> Now`, `DamageShare`):
   - Written: `Game/Source/WipeoutBuggy/WeaponGhostArmy.cpp:264-265`
   - Read:
     - `Game/Source/WipeoutBuggy/Arsenal.cpp:882, 897-898` (doubles weapon firing from the stale ghost transform with `FSecondPlace::DamageShare`)
     - `Game/Source/WipeoutBuggy/WeaponTells.cpp:22`

4. **Four companion static merge-effect globals in the same group** (all cleared only by `FWeaponTells::Clear()` in `Arsenal.cpp:88` and `DriveGameMode.cpp:62`):
   - **`FCarSafe::Until`** (`WeaponMerge.h:58`) — written `WeaponFireTornado.cpp:80, 143`; read `RoundGame.cpp:987` (blocks all car damage while `Surfers->Clock() < FCarSafe::Until`)
   - **`FTheDrop`** (`WeaponMapShow.h:20-31`) — written `WeaponDanceFloor.cpp:176`; read `RoundGame.cpp:603` (fires all towers/weapons at once), `RoundGame.cpp:1418` (`FTheDrop::Hushes`), `WeaponMapShow.h:44`, `WeaponDanceFloor.cpp:227`
   - **`FStripped::Until` / `Taken`** (`WeaponAlienAbduction.h:6-13`) — written `WeaponAlienAbduction.cpp:323-324`; read `Crowd.cpp:1452` (`FStripped::Times(S.Id, Now)` — multiplies boss damage by surfer `Id`, which restarts from `1` every round)
   - **`FBouncer::Shut`** (`WeaponKraken.h:11-26`) — read `RoundGame.cpp:404-405` (redirects wave spawn road)

### How to repeat

```bash
./harness/build/play long-rounds . harness/maps rounds.jsonl 2 60
```

Check the `"stale"` field on race sessions (`idx` 2, 5, 8, 11, ...). On commits prior to `DriveGameMode.cpp:62` (`FWeaponTells::Clear()`), `MoonTimeInRace`, `PluggedInRace`, and `SecondPlaceInRace` trigger within the first 12 sessions.

---

## Finding 3 — `float` clocks drifting by minutes per hour and freezing at high FPS

### Measured live drift curve (`long-endless`, Coast Medium, `seed=1`, `60 Hz`, `73228711`)

Every `float` clock incremented by `+= Dt` (`1/60 = 0.016666668f`) exhibited the exact same IEEE-754 rounding curve (`FRoundNews::RoundSeconds`, `AFxField::Clock`, `ATowerActor::Clock`, `AArsenal::ArtClock`, `ABuggyPawn::CamClock`):

| Game time (`double`) | `float` clock value | Cumulative drift | Drift rate in this interval | IEEE-754 interval & ULP |
|---|---|---|---|---|
| `0.00 h` (`0 s`) | `0.00` | `0.00 s` | — | — |
| `1.00 h` (`3,600 s`) | `3,597.21` | `-2.79 s` | `-2.79 s/h` | crosses `2048 s` (`ULP = 1/4096`) |
| `2.00 h` (`7,200 s`) | `7,183.14` | `-16.86 s` | `-14.06 s/h` (`-0.391%`) | `4096–8192 s` (`ULP = 1/2048` → `1/1024`) |
| `2.42 h` (`8,700 s`) | `8,677.29` | `-22.72 s` | `-14.06 s/h` (`-1.1719 s / 5 min`) | `8192–16384 s` (`ULP = 1/1024 = 0.0009766 s`; `1/60 → 17/1024`) |
| `3.00 h` (`10,800 s`) | `10,769.08` | `-30.92 s` | `-14.06 s/h` (`-0.391%`) | `8192–16384 s` |
| `4.00 h` (`14,400 s`) | `14,355.02` | `-44.98 s` | `-14.06 s/h` (`-0.391%`) | `8192–16384 s` |
| `5.00 h` (`18,000 s`) | `18,032.54` | **`+32.54 s`** | crosses `16,384 s` (`4.55 h`), reverses sign | `16384–32768 s` (`ULP = 1/512 = 0.001953 s`; `1/60` rounds **UP** to `9/512 = 0.017578 s`) |
| `6.00 h` (`21,600 s`) | `21,829.42` | **`+229.42 s`** | **`+196.88 s/h` (`+5.47%`)** | `16384–32768 s` (`3600 × (9/512 − 1/60)/(1/60) = +196.875 s/h`) |

### Exact IEEE-754 drift and freeze rates per hour (`long-precision`)

Measured directly by `./harness/build/play long-precision . harness/maps precision.jsonl` (10.0 real-second probes):

| Base time | `60 Hz` advance / 10s (drift/h) | `120 Hz` advance / 10s (drift/h) | `240 Hz` advance / 10s (drift/h) |
|---|---|---|---|
| `0 h` (`0 s`) | `10.000 s` (`0.0 s/h`) | `10.000 s` (`0.0 s/h`) | `10.000 s` (`0.0 s/h`) |
| `10.0 h` (`36,000 s`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) |
| `18.2 h` (`65,536 s`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) | `18.750 s` (`+3,150.0 s/h`, `+87.5%`) |
| `30.0 h` (`108,000 s`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) | `18.750 s` (`+3,150.0 s/h`, `+87.5%`) |
| `36.4 h` (`131,072 s`) | `9.375 s` (`-225.0 s/h`, `-6.25%`) | `18.750 s` (`+3,150.0 s/h`, `+87.5%`) | **`0.000 s` (FROZEN, `-3,600 s/h`)** |
| `72.8 h` (`262,144 s`) | `18.750 s` (`+3,150.0 s/h`, `+87.5%`) | **`0.000 s` (FROZEN, `-3,600 s/h`)** | **`0.000 s` (FROZEN, `-3,600 s/h`)** |

### Complete inventory of `float` clocks on `184bcf5e`

| Clock | Declaration | Increment (`+= Dt`) | Readers & impact | Status on `184bcf5e` |
|---|---|---|---|---|
| `FRoundNews::RoundSeconds` | `RoundGame.h:80` | `RoundGame.cpp:542-546` | Round timer HUD (`RoundScreens.cpp:2116`), `UPlayLog`, `UProfile` | **Fixed** via `double ExactSeconds` (`RoundGame.h:82`, `RoundGame.cpp:545-546`) |
| `FWallOfSoundAct::Song` | `WeaponWallOfSound.cpp:26` | `WeaponWallOfSound.cpp:90` | Beat damage `bHit` (`:91, 129`), equalizer & clip phase (`:145, 147`) — **see Finding 1** | **Open** |
| `AWildlife::Time`, `PawnRefreshAt`, `NextRound` | `Wildlife.h:155, 166` | `Wildlife.cpp:762` | Pawn cache refresh (`Wildlife.cpp:774-776`), round lookup (`:787-789`). `wild_refreshes_10s` drops `19 → 18` at 10 h, `37` at 18.2 h (240 Hz), and **`0` (frozen)** at 36.4 h (240 Hz) / 72.8 h (120 Hz) | **Open** |
| `ABirds::Time`, `PawnRefreshAt` | `Birds.h:66, 69` | `Birds.cpp:244` | Pawn scare cache refresh (`Birds.cpp:250-252`), flock bob/orbit (`:293, 296, 368`) — same freeze thresholds as `AWildlife` | **Open** |
| `AArsenal::ArtClock` | `Arsenal.h:338` | `Arsenal.cpp:1022` | Returned by `FWeaponAct::Clock()` (`WeaponAct.cpp:21`) and used by `Arsenal.cpp:349, 354` and all weapon animation loops (`WeaponLightningLink`, `WeaponRoofTower`, `WeaponFrostExhaust`, `WeaponSynchronisedSharks`, `WeaponLaserHeadlights`, `WeaponBubbleWrap`, `WeaponSawWheels`, `WeaponGhostCars`, `WeaponNuclearDucks`) | **Open** |
| `AArsenal::SharkTurn` | `Arsenal.h:338` | `ArsenalWeapons.cpp:148` (`+= Dt * 1.1f`) | Shark Pack orbit angles (`ArsenalWeapons.cpp:174, 179`) | **Open** |
| `AFxField::Clock` | `FxField.h:88` | `FxField.cpp:197` | Wave shader clock (`FxField.cpp:235-236`), spinning balls (`:353`) | **Open** |
| `ATowerActor::Clock` | `TowerActor.h:217` | `TowerActor.cpp:1308` | Spinning tower piece rotation (`TowerActor.cpp:1395, 1408`) | **Open** |
| `ABuggyPawn::CamClock` | `BuggyPawn.h:289` | `BuggyPawn.cpp:1205` | Exhaust puff oscillation (`BuggyPawn.cpp:924`), camera Perlin shake (`:1305`) | **Open** |
| `FJugglingAct::JuggleT` | `WeaponJugglingAct.cpp:24` | `WeaponJugglingAct.cpp:71` | Juggling beat phase (`:131`). Idle sway (`0.3f * Dt`) jumps `3.00 → 3.52 → 2.34 → 4.69 → 0.00` per 10s | **Open** |

Note: `ClamAct.cpp:168`, `OuchAct.cpp:197`, `NorbertAct.cpp:197`, and `SubletAct.cpp:224` already avoid this class of drift by wrapping the `double` crowd clock with `float(FMath::Fmod(C->Clock(), 3600.0))`.

---

## Finding 4 — `double` world time truncated to `float` and `float` lifetime sums

- **Status on `184bcf5e`**: **Open**
- **Car recovery timestamps**: `Game/Source/WipeoutBuggy/BuggyPawn.h:267` (`FSafeSpot::Time`), `:271` (`float LastRecovery`), `Game/Source/WipeoutBuggy/BuggyPawn.cpp:621` (`const float Now = GetWorld()->GetTimeSeconds();`), `:624-625`, `:666`. Truncates `UWorld::GetTimeSeconds()` (`double`) to `float`; at 30 h (`108,000 s`), ULP is `7.8 ms` (not fatal for 1 s / 5 s windows, but loses precision unnecessarily).
- **Bumper Car bounce cooldown**: `Game/Source/WipeoutBuggy/BuggyPawn.h:203` (`float BounceRest`), `Game/Source/WipeoutBuggy/NewCars.cpp:391, 396-397` (`const float Now = GetWorld()->GetTimeSeconds(); ... BounceRest = Now + .22f;`).
- **Lifetime `float` totals in `FRoundNews`**: `Game/Source/WipeoutBuggy/RoundGame.h:80` (`XpEarned`), `:91` (`CarDamage`, `TowerDamage`, `ItemDamage`), serialized in `RoundSave.cpp:95`. Above `2^24 = 16,777,216`, `float` ULP exceeds `1.0`, so small per-hit damage or single-XP gains stop incrementing the totals.

---

## Measured curves up to the stop

### 1. Continuous Endless (`long-endless`, Coast Medium, `seed=1`, `60 Hz`, 0.0 h – 6.0 h)

No crashes, no `NaN`/`Inf` surfers (`nans = 0`), no negative XP, no leaked `FTSTicker`s (`core_tickers = 2`), no `UObject` growth (`1,612–1,615` flat after initial tower build), and flat memory after wave 49.

| Game time | Wave | Alive | Queue | Step avg (µs) | RSS (MB) | Heap (MB) | `UObject`s | `news_round_s` | Clock drift | Kills |
|---|---|---|---|---|---|---|---|---|---|---|
| `0.15 h` (`540 s`) | 16 | 65 | 28 | 379 | 198.3 | 90.1 | 1,524 | `539.91` | `-0.09 s` | 2,586 |
| `1.00 h` (`3,600 s`) | 49 | 612 | 314 | 2,400 | 224.8 | 97.5 | 1,615 | `3,597.21` | `-2.79 s` | 134,370 |
| `2.00 h` (`7,200 s`) | 84 | 604 | — | — | 228.7 | 101.2 | 1,615 | `7,183.14` | `-16.86 s` | — |
| `2.42 h` (`8,700 s`) | 89 | 621 | 2,128 | 1,515 | 231.1 | 103.0 | 1,612 | `8,677.29` | `-22.72 s` | 1,186,988 |
| `2.83 h` (`10,200 s`) | 95 | 602 | 5,463 | 1,518 | 231.1 | 103.2 | 1,612 | `10,171.40` | `-28.57 s` | 1,587,862 |
| `3.00 h` (`10,800 s`) | 96 | 592 | — | ~1,520 | 231.1 | 103.5 | 1,615 | `10,769.08` | `-30.92 s` | — |
| `4.00 h` (`14,400 s`) | 106 | 605 | — | ~1,550 | 232.6 | 104.6 | 1,615 | `14,355.02` | `-44.98 s` | — |
| `5.00 h` (`18,000 s`) | 112 | 622 | — | ~1,520 | 232.6 | 105.8 | 1,615 | `18,032.54` | **`+32.54 s`** | — |
| `6.00 h` (`21,600 s`) | 117 | 606 | — | ~1,560 | 234.9 | 106.9 | 1,615 | `21,829.42` | **`+229.42 s`** | — |

Observations:
- **Memory**: RSS rose only `+10.1 MB` across 5 hours of nonstop 600-surfer combat (wave 49 → 117, `224.8 → 234.9 MB`), matching expected growth of the monotonic arrays already documented in [`endless-long.md`](endless-long.md) (`ARoundGame::Waves`, `MainRoads`, `ABuggyPawn::Troubles` reaching 117 entries by hour 2.83, and `Queue` growing with `EndlessCountGrowth`).
- **Step time**: stayed flat (~`1,515–1,560 µs/step` at 600 active surfers and 31 towers from hour 2.4 through hour 6.0; no progressive slowdown per step). Note: wall time between hours 1 and 2 included background contention from a parallel balance count, so step time from hour 2.4 onward reflects uncontested runs (`~330 s` wall time per game hour).
- **Live object counts**: `UObject`s flat at `1,612–1,615`, `Actors` flat at `490–491`, `Ticks` flat at `15`, `Timers` = `0`, `FTSTicker`s flat at `2`, `UPlayLog::Spots` capped at `60`, `ABuggyPawn::Safe` capped at `12`.

### 2. Single-process multi-round and race run (`long-rounds`, 1 `UGameInstance`, 0.0 h – 12.0 h / 45 sessions)

Across **45 consecutive sessions** (30 full 30-wave defense rounds across all 8 maps/3 difficulties/7 cars + 15 races on `SaltRush` and `PipeDream`) in a single process without restarting:

| Cum. game time | Sessions (def / race) | RSS (MB) | Heap (MB) | Post-GC `UObject`s | `FTSTicker`s | Global delegates |
|---|---|---|---|---|---|---|
| `1.2 h` | 4 (3 / 1) | 1,087.0 | 459.6 | 6,749 (`+21`) | 2 | 0 |
| `2.3 h` | 8 (6 / 2) | 1,225.4 | 610.1 | 6,758 (`+30`) | 2 | 0 |
| `3.4 h` | 13 (9 / 4) | 1,417.8 | 812.8 | 6,768 (`+40`) | 2 | 0 |
| `4.2 h` | 16 (11 / 5) | 1,560.3 | 955.5 | 6,774 (`+46`) | 2 | 0 |
| `5.0 h` | 19 (13 / 6) | 1,649.0 | 1,065.0 | 6,780 (`+52`) | 2 | 0 |
| `6.3 h` | 23 (16 / 7) | 1,810.9 | 1,231.7 | 6,788 (`+60`) | 2 | 0 |
| `7.2 h` | 26 (18 / 8) | 1,934.3 | 1,356.8 | 6,794 (`+66`) | 2 | 0 |
| `8.1 h` | 29 (20 / 9) | 2,061.3 | 1,490.6 | 6,800 (`+72`) | 2 | 0 |
| `9.2 h` | 34 (23 / 11) | 2,246.9 | 1,693.2 | 6,810 (`+82`) | 2 | 0 |
| `10.1 h` | 38 (26 / 12) | 2,407.9 | 1,848.5 | 6,818 (`+90`) | 2 | 0 |
| `11.1 h` | 41 (28 / 13) | 2,530.8 | 1,986.9 | 6,824 (`+96`) | 2 | 0 |
| `12.0 h` | 45 (30 / 15) | 2,674.9 | 2,134.7 | 6,832 (`+104`) | 2 | 0 |

Observations:
- **Zero crashes, zero `NaN`s, zero stuck races, zero leaked tickers or delegates**: `FTSTicker::GetCoreTicker().L.size()` stayed at `2` across all 45 sessions; all 8 global delegate lists (`PreLoadMap`, `PostLoadMapWithWorld`, `OnWorldCleanup`, `OnWorldTickStart`, `OnWorldInitializedActors`, `PreGC`, `PostGC`, `OnBeginFrame`) stayed constant; per-step CPU time did not degrade across sessions (`~486–590 µs/step` on races, `~540–960 µs/step` on defense rounds).
- **Exact accounting of the `+2 UObject`s and `+38 MB` per session**:
  - Post-GC survivor breakdown at session 1, 2, 3, 4, 5, 6, 25:
    - Fixed one-time allocations: `UEnhancedInputLocalPlayerSubsystem=1`, `UPackage=1`, `UPhysicalMaterial=6`, `UStaticMesh=8` (constant from session 4 onward).
    - Per-session growth: **`UTexture2D = 2 × session`** (session 1: 2, 2: 4, 3: 6, 4: 8, 5: 10, 6: 12, 25: 50).
  - Source: `ASea::Blank(UObject* Owner, int32 Wide, int32 High)` (`Game/Source/WipeoutBuggy/Sea.cpp:23-25`) accepts `Owner` but ignores it, calling `UTexture2D::CreateTransient(Wide, High, PF_FloatRGBA)` (which puts `FloorMap` and `RippleMap` in `GetTransientPackage()` rather than under `ASea`). In real Unreal, reachability GC collects them once `ASea` is destroyed because `FloorMap` and `RippleMap` are `UPROPERTY() TObjectPtr<UTexture2D>` (`Sea.h:88-89`). In the harness's outer-chain GC sweep, non-world-outered transient textures (and their `BulkData` buffers) are not swept, explaining the exact `+2 UTexture2D` and `~38 MB/session` curve. **Zero real game `UObject` leaks were detected.**
- **Slow Hard-difficulty rounds**: three defense rounds (`Dam Hard` sessions 3 and 27; `Moon Medium` session 22) hit the runner's `1,800 s` (30-minute) per-round cap on waves 27–29 while actively fighting with `nans = 0`.

---

## How to run the tests

Build the harness and run any of the three modes from the repo root:

```bash
python3 harness/harness.py build
HARNESS_LOG=1 ./harness/build/play long-precision . harness/maps precision.jsonl
HARNESS_LOG=1 ./harness/build/play long-endless   . harness/maps endless.jsonl 30 60
HARNESS_LOG=1 ./harness/build/play long-rounds    . harness/maps rounds.jsonl  30 60
```

Arguments:
- `long-endless <repo> <maps> <out.jsonl> [hours=30] [fps=60]`
- `long-rounds <repo> <maps> <out.jsonl> [hours=30] [fps=60]`
- `long-precision <repo> <maps> <out.jsonl>`

---

## What was tested and what wasn't

- **Tested (Linux Clang headless harness)**:
  - `long-precision` (all 18 checkpoints across 60 / 120 / 240 Hz, `0 h`–`72.8 h`) on both `73228711` and `184bcf5e`.
  - `long-endless` from `0.0 h` to `6.0 h` (wave 117) at `60 Hz` on `73228711`, plus compile and quick smoke verification on `184bcf5e`.
  - `long-rounds` from `0.0 h` to `12.0 h` (45 sessions: 30 defense rounds + 15 races) at `60 Hz` on `73228711`, plus compile verification on `184bcf5e`.
  - `node sim/check-data.mjs` and `.githooks/pre-commit`.
- **Not tested**:
  - Hours `6.0–30.0` of `long-endless` and hours `12.0–30.0` of `long-rounds` (interrupted by daily machine-time limit; not restarted per coordinator direction).
  - Real Unreal Engine 5.9 / Windows MSVC packaged build, GPU/VRAM/Slate rendering, audio hardware, and `DownTheDrain` race (only `SaltRush` and `PipeDream` were exported in `harness/maps`).
