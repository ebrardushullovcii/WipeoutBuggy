# Every weapon and item (solo carry, upgrades, evolutions, super versions and costs)

**Findings by an agent, 25 December 2026.** Not decided by the owner; no game code (`Game/Source/`) or balance tables (`data/*.csv`) were changed. Measured on `next` (`d84fe0af`) at **120 FPS** across **1,272 rounds** (159 variants × 8 seeds, seeds `1..8`, 0 crashes, 0 broken rounds, 0 accidental chest pickups).

## Re-running the whole benchmark (one command)

The balance numbers in `data/` are provisional, so the durable deliverable is the repeatable scenario and runner:

```bash
python3 harness/weapon_item_bench.py --fps 120 -n 8
```

- **Raw harness command:** `python3 harness/harness.py run harness/scenarios/every-weapon-and-item.txt --fps 120 -n 8`
- **Fast outlier reproducer (worst findings only, seed `1`):** `python3 harness/harness.py run harness/scenarios/every-weapon-outliers.txt --fps 120 -n 1`
- **Commit measured:** `d84fe0af` (branch `next`, plus harness-only `loot: off` and `item: Grandpa|Goat` support in `harness/Rounds.cpp` and `harness/scenario.py`). *(Note: later commits on `next` such as PR #378 `fe824f7a` adjusted `SawWheels` Loose Screws and `RoofTower` Day Out; re-run the command above on any newer commit to refresh all numbers.)*
- **Frame rate:** `120` FPS (`Dt = 1/120 s`)
- **Same start for every variant:** Map `Coast` (30 waves, `Normal`), Difficulty `Medium`, Car `Buggy` (`garage: 1`, ~60% upgrades), Driver `NanaNitro`, Player `driver, towers 0, chests 0, stars 0`, `loot: off`, `drop: PersonalWave`, seeds `1..8`.
- **Coverage:** All 30 base weapons (`L1` alone, `L5` upgraded, `Evo` = L5 + primary key effect L1), all 16 super weapons (`Super` + primary key effect L1, the minimum legal in-game merged state), all 20 passive effects (`L1` and `L3` on the Buggy's default `PersonalWave 1`, plus a `LongerLasting` control on `SharkPack 1`), both thrown road items (`Grandpa`, `Goat`, alone and with `PersonalWave 1`), and 4× non-shooting `MaxVolume 0/0` (`0` tower damage) pylon controls for tower-dependent weapons (`LightningLink`, `StormGrid`).

## Cost model (from `data/rules.csv`, `data/loot.csv`, `data/super_weapons.csv`, `data/items.csv`)

Car weapons, effects and thrown items cost **0 XP** (`docs/decisions.md`: XP only builds/upgrades towers). Their real cost is **loadout slots**, **chest picks**, **merge delay**, and **car survival risk (`CarLost`)**. At `0` luck (`data/loot.csv`: Common 50% = 1 lvl, Rare 37% = 2 lvls, Epic 13% = 3 lvls), each chest pick gives an expected **1.63 levels**:

| Stage | Slots used | Total levels | Expected chest picks (0 luck) | Extra prerequisites |
|---|---|---:|---:|---|
| Base weapon `L1` (alone) | `1W` (of 6) | 1 | ~1.0 (1) | None |
| Base weapon `L5` (upgraded) | `1W` (of 6) | 5 | ~3.1 (2–5) | None |
| Mini-evolution (`Evo`) | `1W + 1E` | 6 (5W + 1E) | ~4.1 (3–6) | Requires paired key effect at `L1` (`rules.csv:29`) |
| Super weapon (`Super`) | `1W` final (`2W` peak) + `1E` | 11 (5+5W + 1E) | ~7.2 + 1 merge chest | Both parents evolved + `30 s` wait (`rules.csv:32`) + 1 extra chest |
| Passive effect `L1` / `L3` | `1E` (of 6) | 1 / 3 | ~1.0 / ~1.8 (1–3) | None |
| Thrown item (`Grandpa` / `Goat`) | `1I` (of 2) | 0 | 0 (free) | Refills `1/wave` (`data/items.csv:2-3`) |

---

## Executive summary: wins alone & never pick

### Ones that win alone

**None (`0 / 159` variants, `0 / 1,272` rounds won on `Coast` `Medium`, 30 waves, 0 towers).** No single weapon, mini-evolution, super weapon, effect, or thrown item clears all 30 waves solo at current `data/` values — which aligns with `docs/decisions.md` ("One or two towers shouldn't hold a whole side most of the time, and neither should the car").

The closest solo carries (all 8 seeds, 120 FPS):

1. **`Sharknado` (Super):** avg wave **`21.88`** (`21–22` on every seed, `921,298` dmg, `6,588` kills; `7/8` tank burst on wave 22, `1/8` car wreck on wave 21).
2. **`Tsunami` (Super):** avg wave **`18.88`** (`16–30`, `3,377,627` avg dmg; **only variant to reach Wave 30** — on **seed `4`** it cleared waves 1–29 with 55.7% tank HP left, killed `29,706` surfers for `25.3M` dmg over 42.2 min, and fell to `BoardGiant` dealing `572` tank dmg in Wave 30; lost to `SurfVan` on waves 16–20 on other seeds).
3. **`Kraken` (Super):** avg wave **`17.88`** (`16–21`, `313,346` dmg; `3/8` seeds reached wave 21 and ended by **car wreck** rather than tank burst).
4. **`MeteorShower` (Super):** avg wave **`16.38`** (`16–19`, `151,320` dmg).
5. **`FireBrigade` (Super):** avg wave **`16.25`** (`13–22`, `280,114` dmg; reached wave 21–22 on seeds `5` and `7`, ending by car wreck).
6. **`Pinball` (Super):** avg wave **`15.88`** (`15–18`, `140,824` dmg).
7. **`StormGrid` (Super, with 4× `MaxVolume 0/0` zero-damage pylons):** avg wave **`15.62`** (`15–16`, `120,908` dmg — drops to `11.75` without towers).
8. **Top non-super weapon — `PopcornCannon` Evolved (`Movie Night`):** avg wave **`15.12`** (`13–19`, `148,063` dmg — beats 9 of 16 super weapons including its own super `DriveIn`!).

### Ones nobody should ever pick (worst first)

| Category | Never pick | Measured at 120 FPS (8 seeds) | Why (code + line) |
|---|---|---|---|
| **Dead base weapon** | **`FireTrail` (L1, L5, Evo)** | Wave **`3.75`** (`3–4`) at L1, L5, **and** Evo (`17` / `88` / `113` dmg — identical to bare ramming `3.75`!) | Only lays tiles while `State.bBoosting` (`ArsenalWeapons.cpp:748`), which rarely overlaps crowds during combat (`RoundTest.cpp:636`); ignores `Interval` and `FasterFiring` (`ArsenalWeapons.cpp:778-788`). Only a tax to craft `FireBrigade` / `FireTornado`. |
| **Tower-locked weapon (solo)** | **`LightningLink` (0 towers)** | Wave **`3.75`** (`3–5`), **`0` weapon damage** at L1, L5, and Evo | Links exclusively to `Round().AllTowers()` (`WeaponLightningLink.cpp:156`). Even with 4 zero-damage anchor pylons around the tank, L1 is still **`4.12`** (`514` dmg, +0.37 over ramming), L5 is `9.62` (bottom 4 of all L5s), and Evo adds only `+0.13` waves (`9.75`). |
| **Near-dead trigger weapon** | **`TornadoDrift` (L1, L5, Evo)** | L1 **`4.12`** (`148` dmg), L5 **`5.00`** (`1,226` dmg), Evo **`4.75`** (`1,095` dmg) — L5 loses to **24 of 30 Level 1 weapons** | Requires `DriftTime >= 2.0 s` continuous drift with 6× decay on pause (`Arsenal.cpp:914,933`); `Walkies` Evo regresses `-0.25` waves (`WeaponWalkies.cpp:41-46,192`). Only ever picked as a dead slot toward `Sharknado`. |
| **Catastrophic Evo trap** | **`UFO` → `Joyride`** | L5 **`14.12`** (`89,681` dmg) → Evo **`9.62`** (`17,533` dmg): **`-4.50` waves, `-80.4%` dmg** | Replaces base UFO (`TEvolvingAct`), caps to `3` riders, silently drops shots while busy, and divides damage by `max(Net.Num(), 4)` (`WeaponJoyride.h:40,54-69,144` vs `WeaponUfo.cpp:41-60`). |
| **Severe Evo trap** | **`LoudSpeakers` → `Wall of Sound`** | L5 **`13.25`** (`108,969` dmg) → Evo **`11.75`** (`42,991` dmg): **`-1.50` waves, `-60.5%` dmg** | Replaces 27.6 m moving ring with stationary 7.3 m towers, ignores `BiggerArea`/`FasterFiring`, drops slow/stun via `Wound()` (`WeaponWallOfSound.cpp:38,53,161,178,195`). |
| **Severe Evo trap** | **`SharkPack` → `Synchronised Sharks`** | L5 **`11.12`** (`36,417` dmg) → Evo **`9.62`** (`17,838` dmg): **`-1.50` waves, `-51.0%` dmg** | Caps to 1 pool on a ~4 s cycle and divides `Saved` by `Hit.Num()` including unpruned dead IDs (`WeaponSynchronisedSharks.cpp:48-50,174-185`). |
| **Severe Evo trap** | **`HarpoonChain` → `Gift Wrap`** | L5 **`12.12`** (`54,004` dmg) → Evo **`10.62`** (`29,327` dmg): **`-1.50` waves, `-45.7%` dmg** | Caps to `AtOnce = 2` parcels on a ~4.9 s cycle vs base L5's 3.5 hooks/s (`WeaponGiftWrap.cpp:37,47-48,62`). |
| **Net-negative merge** | **`GhostArmy`** | **`11.88`** (`45,358` dmg) vs parent `RoofTower` L5 **`14.12`** (`90,711` dmg) / Evo **`13.38`** | Costs 11 levels + merge chest + 30 s wait and destroys `RoofTower` to lose **`-2.24` waves** and **`-50%` dmg** (`WeaponGhostArmy.cpp`). |
| **Net-negative merge** | **`SlipAndSlide`** | **`10.62`** (`26,246` dmg) — worst super of all 16, below `FrostExhaust` Evo **`10.75`** (`30,879` dmg) | 11-level merge that loses **`-0.13` waves** and **`-15%` dmg** vs one parent (`WeaponSlipAndSlide.cpp`). |
| **Net-negative merge** | **`AlienAbduction`**, **`DriveIn`**, **`DanceFloor`**, **`CrabBombers`**, **`FlamingoBlender`**, **`StormGrid` (no towers)** | Every one scores **below at least one single base L5 or Evo parent** (see Super vs Parents table below) | Consumes 2 evolved weapons + merge chest to produce less solo carry than keeping the stronger parent unmerged. |
| **Dead/weak combat effects** | **`WetSocks`**, **`BigTank`**, **`Snacks`**, **`LastStand`**, **`LongerLasting` (on 11/30 weapons)** | `0.00` to `-0.25` waves over `PersonalWave 1` (`6.00`) at both L1 and L3 | `LongerLastingStat = None` on 11 base weapons (`data/weapons.csv`); `LastStand` rarely triggers below 60% HP; `WetSocks`/`BigTank`/`Snacks` give negative or zero wave gain solo (`CarEffects.cpp:76-119`, `Loadout.cpp:53-98`). *(Note: `Lucky` and `Magnet` also give `0.00` solo combat waves because `loot: off` and `towers 0`, but have loot/XP economy roles.)* |

---

## Detailed findings, worst first

### 1. Mini-evolutions are net downgrades on 11 of 30 weapons (up to `-4.50` waves / `-80%` damage)

Despite costing an extra effect slot and chest pick (`1W+1E`, ~4.1 picks vs ~3.1 picks for L5), **11 of 30 mini-evolutions carried fewer waves than plain Level 5**, and **7 lost more than half a wave**:

1. **`UFO` → `Joyride`**: `14.12 → 9.62` (**`-4.50` waves**, `-80.4%` dmg: `89,681 → 17,533`) — `Game/Source/WipeoutBuggy/WeaponJoyride.h:40,54-69,144` vs `WeaponUfo.cpp:41-60`. Repro: `every-weapon-outliers.txt` (`UFO_L5` vs `UFO_Evo`, seed `1`).
2. **`LoudSpeakers` → `Wall of Sound`**: `13.25 → 11.75` (**`-1.50` waves**, `-60.5%` dmg: `108,969 → 42,991`) — `Game/Source/WipeoutBuggy/WeaponWallOfSound.cpp:38,53,161,178,195`. Repro: `every-weapon-outliers.txt` (`LoudSpeakers_L5` vs `LoudSpeakers_Evo`, seed `1`).
3. **`SharkPack` → `Synchronised Sharks`**: `11.12 → 9.62` (**`-1.50` waves**, `-51.0%` dmg: `36,417 → 17,838`) — `Game/Source/WipeoutBuggy/WeaponSynchronisedSharks.cpp:48-50,174-185`. Repro: `every-weapon-outliers.txt` (`SharkPack_L5` vs `SharkPack_Evo`, seed `1`).
4. **`HarpoonChain` → `Gift Wrap`**: `12.12 → 10.62` (**`-1.50` waves**, `-45.7%` dmg: `54,004 → 29,327`) — `Game/Source/WipeoutBuggy/WeaponGiftWrap.cpp:37,47-48,62`. *(Trade-off: `GiantMode 1` cuts `CarLost` from `78` to `9`.)*
5. **`BoomerangSurfboard` → `Dizzy Board`**: `13.00 → 12.25` (**`-0.75` waves**, `-30.2%` dmg: `76,728 → 53,564`) — `Game/Source/WipeoutBuggy/WeaponDizzyBoard.cpp`.
6. **`RoofTower` → `Day Out`**: `14.12 → 13.38` (**`-0.74` waves**, `-18.8%` dmg: `90,711 → 73,617`) — `Game/Source/WipeoutBuggy/WeaponRoofTower.cpp:83-104,276-277`.
7. **`SawWheels` → `Loose Screws`**: `10.12 → 9.50` (**`-0.62` waves**, `-24.3%` dmg: `23,259 → 17,617`, and `CarLost` jumps **`5 → 67`**, 13× worse) — `Game/Source/WipeoutBuggy/WeaponSawWheels.cpp:234`.
8. **`SeagullSwarm` → `Finders Keepers`**: `14.00 → 13.38` (**`-0.62` waves**, `-7.4%` dmg even with `FasterFiring 1`) — `Game/Source/WipeoutBuggy/WeaponSeagullSwarm.cpp`.
9. **`GiantOctopus` → `Juggling Act`**: `11.88 → 11.38` (**`-0.50` waves**, `-15.2%` dmg even with `GiantMode 1`; `CarLost` drops `35 → 2`).
10. Minor dips: **`BlackHoleDrain`** (`10.88 → 10.50`, `-20%` dmg), **`BeachBall`** (`14.12 → 13.75`), **`RubberDuckArmy`** (`12.62 → 12.25`), **`TornadoDrift`** (`5.00 → 4.75`), **`FlipFlopLauncher`** (`14.00 → 13.88`).

By contrast, the biggest **genuine evolution upgrades** were **`DiscoBall` → `Conga Line`** (`+2.50` waves, `+185%` dmg), **`LaserHeadlights` → `Hall of Mirrors`** (`+2.00` waves, `+71%` dmg), **`InflatableFlamingo` → `Gulp`** (`+1.87` waves, `+126%` dmg), **`PopcornCannon` → `Movie Night`** (`+1.74` waves, `+40%` dmg), **`PersonalWave` → `Grabby Water`** (`+1.38` waves, `+87%` dmg), **`SquirtGun` → `Fire Drill`** (`+1.25` waves, `+51%` dmg), and **`CrabCrew` → `Wobbly Tower`** (`+1.00` waves, `+57%` dmg).

### 2. Three base weapons (`FireTrail`, `LightningLink`, `TornadoDrift`) are dead or unusable solo across all levels

- **`FireTrail`** (`Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:742-795`, `data/weapon_levels.csv:32-36`): Wave `3.75` at L1 (`17` dmg), L5 (`88` dmg), and Evo (`113` dmg) — indistinguishable from `None_RamOnly` (`3.75`, `0` weapon dmg). `MoveFire` only spawns fire tiles while `State.bBoosting` is active, and `ARoundTest::Drive` (`RoundTest.cpp:636`) boosts only on straightaways `> 45 m` with `< 12°` turn (between crowds, not inside them). Repro: `every-weapon-outliers.txt` (`FireTrail_L5` vs `None_RamOnly`, seed `1`).
- **`LightningLink`** (`Game/Source/WipeoutBuggy/WeaponLightningLink.cpp:156`): Wave `3.75` (`0` weapon dmg) at L1, L5, and Evo when 0 towers exist. Even with **4× non-shooting `MaxVolume 0/0` anchor pylons** placed in a ring around the Coast tank (squares `1, 2, 3, 5`, `0` tower dmg), `LightningLink` L1 only reaches `4.12` (`514` dmg), L5 reaches `9.62` (`17,708` dmg), and Evo reaches `9.75` (`18,708` dmg). Repro: `every-weapon-outliers.txt` (`LightningLink_L5_NoTowers` vs `LightningLink_L5_WithPylons`, seed `1`).
- **`TornadoDrift`** (`Game/Source/WipeoutBuggy/Arsenal.cpp:914,933`): Wave `4.12` at L1 (`148` dmg), `5.00` at L5 (`1,226` dmg), and `4.75` at Evo (`1,095` dmg). Because `DriftTime` must stay continuously above `2.0 s` and decays at `6× Dt` on any break, normal combat turns rarely spawn a tornado.

### 3. Half of the 16 Super Weapons fail to beat a single unmerged parent

Merging requires **11 total levels** (`2× L5 + 1E`, ~7.2 chest picks) + `30 s` wait + 1 merge chest (`Loadout.cpp:153-178`, `rules.csv:32`) and consumes both parents. Yet **8 of 16 super weapons scored lower than at least one single base L5 or Evolved parent** (solo, 0 towers):

- **`GhostArmy`** (`11.88`, `45.4k` dmg) vs `RoofTower` L5 (`14.12`, `90.7k` dmg) / Evo (`13.38`, `73.6k` dmg) → **`-2.24` / `-1.50` waves**
- **`StormGrid` (0 towers)** (`11.75`, `38.8k` dmg) vs `LaserHeadlights` Evo (`14.12`, `91.2k` dmg) → **`-2.37` waves** *(with 4 anchor pylons, `T_StormGrid` rises to `15.62` / `120.9k` dmg, `+1.50` waves over `LaserHeadlights` Evo)*
- **`AlienAbduction`** (`12.38`, `60.6k` dmg) vs `UFO` L5 (`14.12`, `89.7k` dmg) → **`-1.74` waves** *(only beats `UFO` Evo `9.62` because `Joyride` is broken)*
- **`DriveIn`** (`14.62`, `103.1k` dmg) vs `PopcornCannon` Evo (`15.12`, `148.1k` dmg) → **`-0.50` waves**
- **`CrabBombers`** (`13.50`, `78.0k` dmg) vs `SeagullSwarm` L5 (`14.00`, `89.9k` dmg) → **`-0.50` waves**
- **`DanceFloor`** (`13.00`, `63.6k` dmg) vs `LoudSpeakers` L5 (`13.25`, `109.0k` dmg) & `DiscoBall` Evo (`13.12`, `77.8k` dmg) → **`-0.25` / `-0.12` waves**
- **`FlamingoBlender`** (`11.50`, `44.8k` dmg) vs `InflatableFlamingo` Evo (`11.75`, `48.5k` dmg) → **`-0.25` waves** *(upside: `CarLost = 1` HP)*
- **`SlipAndSlide`** (`10.62`, `26.2k` dmg) vs `FrostExhaust` Evo (`10.75`, `30.9k` dmg) → **`-0.13` waves**

Meanwhile, the merges that genuinely **transform a round** are **`Sharknado`** (`+10.76` waves over best L5 / `+12.26` over best Evo), **`FireTornado`** (`+9.12` / `+9.37`, rescuing two dead parents), **`Tsunami`** (`+7.88` / `+6.50`), **`Kraken`** (`+5.76` / `+6.50`), **`FireBrigade`** (`+4.00` / `+2.75`), and **`MeteorShower`** (`+3.88` / `+3.38`).

### 4. `GiantMode` dominates passive effects (beating every L1 base weapon), while half the effect pool adds ~0 waves solo

- **`GiantMode` L3** on `PersonalWave 1` reached wave **`8.50` (`+2.50` waves, `12,620` dmg, `CarLost` cut `112 → 38`)** — outperforming **all 30 Level 1 base weapons** (top L1 weapon is `LoudSpeakers` at `8.25`)! Even at L1 it added `+0.88` waves (`6.88`, `CarLost = 28.5`).
- Next best combat effects at L3: **`Bounce`** (`+1.00`, `7.00`), **`MoreAtOnce`** (`+0.75`, `6.75` — even though `PersonalWave` only gets `+12%/lvl` damage from `MoreAtOnceDamage` instead of extra projectiles!), **`FasterFiring`** (`+0.75`, `6.75`), **`BiggerArea`** (`+0.62`, `6.62`), **`ShowOff`** (`+0.50`, `6.50`), **`CactusHug`** (`+0.50`, `6.50`).
- **Bottom combat effects (`0.00` to `-0.25` waves at L3):** `WetSocks` (`-0.12`), `BigTank` (`-0.12`), `Snacks` (`-0.12`), `Grudge` (`-0.12` on slow-firing `PersonalWave`; stronger on fast jets like `SquirtGun`), `LastStand` (`0.00`), `Armor` (`0.00` waves, but `-33%` car damage taken: `112 → 75`), `LongerLasting` (`0.00` on `PersonalWave` since `LongerLastingStat = None`; even on `SharkPack 1` it added only `+0.13` at L1 / `+0.00` at L3).
- **Economy/utility effects (`0.00` combat waves in locked-loot, 0-tower runs):** `Lucky` (`0.00` here; raises chest rarity EV from `1.63` to `1.81 / 1.98 / 2.19` levels/pick in real runs) and `Magnet` (`0.00` combat waves here; raised `xp_earned` from `1,190` to `1,277` L1 / `1,288` L3, `+8%`, which only converts to power via towers).

### 5. Thrown road items (`data/items.csv`): `Goat` clearly outperforms `Grandpa`

Both are **free (`0` XP, `0` chest picks, `1/wave`)** and tested through the real `AItemThrower` (`Items.cpp`, `ItemActs.cpp`):

- **`Goat` ("Angry goat"):** alone `4.00 (4–4)` (`+0.25` waves, `299` item dmg, `56.6` hits over 4 throws); with `PersonalWave 1`: **`6.38 (6–7)`** (`+0.38` waves over `PersonalWave 1`, **`1,040` item dmg**, **`84.1` hits** over 6 throws).
- **`Grandpa` ("Grandpa's Nap"):** alone `3.75 (3–5)` (`+0.00` waves, `170` item dmg, `25.2` hits over 3.8 throws); with `PersonalWave 1`: **`5.88 (5–6)`** (`-0.12` waves, `418` item dmg, `35.8` hits over 5.9 throws). Grandpa hits once per wave (`16 m` ring, 35% HP), whereas Goat roams for 30 s / 15 butts seeking whoever is closest to the tank (`ItemActs.cpp:118-207`) and deals **2.5× the item damage**. Both remain weakened against `RubberSurfer` by `NewerEnemies.cpp:100` (`From.IsCar()` excludes thrown items, already noted in `docs/promises.md`).

---

## Complete ranked tables (120 FPS, Coast Medium, seeds `1..8`)

### A. Super Weapons (16/16) — ranked by mean wave reached

| Rank | Super Weapon | Key Effect | Cost | Win | Wave (min–max) | ±95% CI | Own Dmg | Car Lost | Best L5 Parent | Best Evo Parent | Δ vs Best L5 | Δ vs Best Evo |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|
| 1 | **`Sharknado`** | `MoreAtOnce` | `1W(2→1)+1E` (~8.2p) | 0/8 | **21.88** (21–22) | ±0.24 | 921,298 | 284 | `SharkPack` (11.12) | `SharkPack` (9.62) | **+10.76** | **+12.26** |
| 2 | **`Tsunami`** | `BiggerArea` | `1W(2→1)+1E` (~8.2p) | 0/8 | **18.88** (16–30) | ±3.30 | 3,377,627 | 43 | `PersonalWave` (11.00) | `PersonalWave` (12.38) | **+7.88** | **+6.50** |
| 3 | **`Kraken`** | `GiantMode` | `1W(2→1)+1E` (~8.2p) | 0/8 | **17.88** (16–21) | ±1.79 | 313,346 | 194 | `HarpoonChain` (12.12) | `GiantOctopus` (11.38) | **+5.76** | **+6.50** |
| 4 | **`MeteorShower`** | `AirTime` | `1W(2→1)+1E` (~8.2p) | 0/8 | **16.38** (16–19) | ±0.73 | 151,320 | 105 | `CoconutMortar` (12.50) | `CoconutMortar` (13.00) | **+3.88** | **+3.38** |
| 5 | **`FireBrigade`** | `Grudge` | `1W(2→1)+1E` (~8.2p) | 0/8 | **16.25** (13–22) | ±2.31 | 280,114 | 156 | `SquirtGun` (12.25) | `SquirtGun` (13.50) | **+4.00** | **+2.75** |
| 6 | **`Pinball`** | `Bounce` | `1W(2→1)+1E` (~8.2p) | 0/8 | **15.88** (15–18) | ±0.69 | 140,824 | 58 | `BeachBall` (14.12) | `BeachBall` (13.75) | **+1.76** | **+2.13** |
| — | *`StormGrid` (+4 pylons)* | `Bounce` | *+4× MaxVolume 0/0* | 0/8 | *15.62 (15–16)* | *±0.36* | *120,908* | *74* | *`LaserHeadlights` (12.12)* | *`LaserHeadlights` (14.12)* | *+3.50* | *+1.50* |
| 7 | **`DriveIn`** | `ChainReaction` | `1W(2→1)+1E` (~8.2p) | 0/8 | **14.62** (13–16) | ±0.73 | 103,097 | 45 | `FlipFlopLauncher` (14.00) | `PopcornCannon` (15.12) | +0.62 | **-0.50** |
| 8 | **`FireTornado`** | `LongerLasting` | `1W(2→1)+1E` (~8.2p) | 0/8 | **14.12** (12–16) | ±1.01 | 90,947 | 51 | `TornadoDrift` (5.00) | `TornadoDrift` (4.75) | **+9.12** | **+9.37** |
| 9 | **`NuclearDucks`** | `ChainReaction` | `1W(2→1)+1E` (~8.2p) | 0/8 | **13.88** (12–16) | ±0.94 | 81,025 | 127 | `RubberDuckArmy` (12.62) | `RubberDuckArmy` (12.25) | +1.26 | +1.63 |
| 10 | **`CrabBombers`** | `FasterFiring` | `1W(2→1)+1E` (~8.2p) | 0/8 | **13.50** (12–16) | ±0.83 | 78,008 | 119 | `SeagullSwarm` (14.00) | `SeagullSwarm` (13.38) | **-0.50** | +0.12 |
| 11 | **`DanceFloor`** | `BiggerArea` | `1W(2→1)+1E` (~8.2p) | 0/8 | **13.00** (12–15) | ±0.74 | 63,584 | 53 | `LoudSpeakers` (13.25) | `DiscoBall` (13.12) | **-0.25** | **-0.12** |
| 12 | **`AlienAbduction`** | `Magnet` | `1W(2→1)+1E` (~8.2p) | 0/8 | **12.38** (12–14) | ±0.52 | 60,628 | 88 | `UFO` (14.12) | `BlackHoleDrain` (10.50) | **-1.74** | +1.88 |
| 13 | **`GhostArmy`** | `LongerLasting` | `1W(2→1)+1E` (~8.2p) | 0/8 | **11.88** (11–13) | ±0.58 | 45,358 | 170 | `RoofTower` (14.12) | `RoofTower` (13.38) | **-2.24** | **-1.50** |
| 14 | **`StormGrid` (0 towers)** | `Bounce` | `1W(2→1)+1E` (~8.2p) | 0/8 | **11.75** (11–12) | ±0.32 | 38,842 | 69 | `LaserHeadlights` (12.12) | `LaserHeadlights` (14.12) | **-0.37** | **-2.37** |
| 15 | **`FlamingoBlender`** | `CriticalHits` | `1W(2→1)+1E` (~8.2p) | 0/8 | **11.50** (10–14) | ±1.05 | 44,844 | 1 | `SawWheels` (10.12) | `InflatableFlamingo` (11.75) | +1.38 | **-0.25** |
| 16 | **`SlipAndSlide`** | `SpeedIsPower` | `1W(2→1)+1E` (~8.2p) | 0/8 | **10.62** (10–12) | ±0.52 | 26,246 | 68 | `FrostExhaust` (10.50) | `FrostExhaust` (10.75) | +0.12 | **-0.13** |

### B. All 30 Base Weapons — full L1 → L5 → Mini-Evolution → Super progression

Baseline `None_RamOnly`: wave **`3.75`** (`3–5`), `148` kills, `0` weapon dmg, `104` car lost. Sorted by **Level 5** mean wave reached (`1W`, ~3.1 picks):

| Rank (L5) | Weapon | L1 Wave (1p) | L1 Dmg | L5 Wave (~3.1p) | L5 Dmg | Evo Wave (~4.1p) | Evo Dmg | Δ Evo vs L5 | Super(s) Wave |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | **`RoofTower`** | 6.50 | 4,115 | **14.12** | 90,711 | 13.38 | 73,617 | -0.74 | `GhostArmy` (11.88) |
| 2 | **`BeachBall`** | 8.00 | 9,011 | **14.12** | 90,311 | 13.75 | 86,883 | -0.37 | `Pinball` (15.88) |
| 3 | **`UFO`** | 7.00 | 5,414 | **14.12** | 89,681 | **9.62** | 17,533 | **-4.50** | `AlienAbduction` (12.38) |
| 4 | **`FlipFlopLauncher`** | 5.38 | 1,864 | **14.00** | 97,430 | 13.88 | 92,876 | -0.12 | `DriveIn` (14.62) |
| 5 | **`SeagullSwarm`** | 5.00 | 1,155 | **14.00** | 89,868 | 13.38 | 83,252 | -0.62 | `CrabBombers` (13.50) |
| 6 | **`PopcornCannon`** | 7.75 | 7,835 | **13.38** | 105,464 | **15.12** | 148,063 | **+1.74** | `DriveIn` (14.62) |
| 7 | **`LoudSpeakers`** | **8.25** | 10,016 | **13.25** | 108,969 | 11.75 | 42,991 | **-1.50** | `DanceFloor` (13.00) |
| 8 | **`BoomerangSurfboard`** | 6.88 | 5,223 | **13.00** | 76,728 | 12.25 | 53,564 | -0.75 | `Pinball` (15.88) |
| 9 | **`RubberDuckArmy`** | 7.50 | 7,284 | **12.62** | 66,677 | 12.25 | 56,285 | -0.37 | `NuclearDucks` (13.88) |
| 10 | **`CoconutMortar`** | 7.88 | 8,697 | **12.50** | 57,413 | 13.00 | 68,842 | +0.50 | `MeteorShower` (16.38) |
| 11 | **`SquirtGun`** | 7.00 | 5,874 | **12.25** | 52,572 | 13.50 | 79,372 | **+1.25** | `FireBrigade` (16.25) |
| 12 | **`HarpoonChain`** | 5.88 | 2,202 | **12.12** | 54,004 | 10.62 | 29,327 | **-1.50** | `Kraken` (17.88) |
| 13 | **`LaserHeadlights`** | 4.62 | 939 | **12.12** | 53,225 | **14.12** | 91,225 | **+2.00** | `StormGrid` (11.75 / 15.62*) |
| 14 | **`GiantOctopus`** | 5.38 | 1,953 | **11.88** | 47,872 | 11.38 | 40,591 | -0.50 | `Kraken` (17.88) |
| 15 | **`CrabCrew`** | 5.00 | 1,321 | **11.25** | 33,596 | 12.25 | 52,740 | **+1.00** | `CrabBombers` (13.50) |
| 16 | **`SharkPack`** | 5.12 | 1,469 | **11.12** | 36,417 | 9.62 | 17,838 | **-1.50** | `Sharknado` (21.88) |
| 17 | **`PersonalWave`** | 6.00 | 3,150 | **11.00** | 31,992 | 12.38 | 59,878 | **+1.38** | `Tsunami` (18.88) |
| 18 | **`BlackHoleDrain`** | 5.25 | 2,095 | **10.88** | 31,311 | 10.50 | 24,928 | -0.38 | `AlienAbduction` (12.38) |
| 19 | **`DiscoBall`** | 5.62 | 2,247 | **10.62** | 27,284 | 13.12 | 77,840 | **+2.50** | `DanceFloor` (13.00) |
| 20 | **`FrostExhaust`** | 4.75 | 814 | **10.50** | 24,951 | 10.75 | 30,879 | +0.25 | `SlipAndSlide` (10.62) |
| 21 | **`BubbleBlower`** | 5.25 | 1,726 | **10.38** | 23,320 | 10.62 | 26,074 | +0.24 | `NuclearDucks` (13.88) |
| 22 | **`SawWheels`** | 6.88 | 5,497 | **10.12** | 23,259 | 9.50 | 17,617 | -0.62 | `FlamingoBlender` (11.50) |
| 23 | **`GhostCars`** | 7.00 | 5,903 | **10.00** | 21,265 | 10.25 | 22,766 | +0.25 | `GhostArmy` (11.88) |
| 24 | **`InflatableFlamingo`** | 6.75 | 5,432 | **9.88** | 21,449 | 11.75 | 48,532 | **+1.87** | `FlamingoBlender` (11.50) |
| 25 | **`SunscreenSlick`** | 4.62 | 494 | **9.50** | 16,917 | 9.50 | 17,793 | +0.00 | `SlipAndSlide` (10.62) |
| 26 | **`WhaleDrop`** | 5.00 | 1,564 | **9.38** | 16,372 | 10.25 | 22,052 | +0.87 | `Tsunami` (18.88) |
| 27 | **`MeteorLanding`** | 5.00 | 1,643 | **9.12** | 15,184 | 9.75 | 19,256 | +0.63 | `MeteorShower` (16.38) |
| 28 | **`TornadoDrift`** | 4.12 | 148 | **5.00** | 1,226 | 4.75 | 1,095 | -0.25 | `Sharknado` (21.88), `FireTornado` (14.12) |
| 29 | **`FireTrail`** | 3.75 | 17 | **3.75** | 88 | 3.75 | 113 | +0.00 | `FireBrigade` (16.25), `FireTornado` (14.12) |
| 30 | **`LightningLink` (0 towers)** | 3.75 | 0 | **3.75** | 0 | 3.75 | 0 | +0.00 | `StormGrid` (11.75 / 15.62*) |
| — | *`LightningLink` (+4 pylons)* | *4.12* | *514* | *9.62* | *17,708* | *9.75* | *18,708* | *+0.13* | *`StormGrid` (15.62)* |

**Top 5 at Level 1 (alone, 1 pick):** `LoudSpeakers` (`8.25`, `10,016` dmg), `BeachBall` (`8.00`, `9,011`), `CoconutMortar` (`7.88`, `8,697`), `PopcornCannon` (`7.75`, `7,835`), `RubberDuckArmy` (`7.50`, `7,284`).
**Top 5 Evolved (`1W+1E`, ~4.1 picks):** `PopcornCannon` (`15.12`, `148k`), `LaserHeadlights` (`14.12`, `91k`), `FlipFlopLauncher` (`13.88`, `93k`), `BeachBall` (`13.75`, `87k`), `SquirtGun` (`13.50`, `79k`).

### C. All 20 Passive Effects (`data/effects.csv`) — ranked by L3 on `PersonalWave 1`

Baseline `PersonalWave 1`: wave **`6.00`**, `3,150` own dmg, `1,190` XP earned, `111.6` car HP lost. Cost: `1E` (`1` pick at L1, `~1.8` picks at L3).

| Rank (L3) | Effect | L1 Wave (Δ) | L1 Dmg | L3 Wave (Δ) | L3 Dmg | L3 XP | L3 Car Lost | Notes |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | **`GiantMode`** | 6.88 (+0.88) | 6,846 | **8.50 (+2.50)** | 12,620 | 2,545 | **37.8** | Beats every L1 weapon; crushes crowds & cuts car dmg by 66% |
| 2 | **`Bounce`** | 6.12 (+0.12) | 3,942 | **7.00 (+1.00)** | 5,914 | 1,695 | 127.0 | Strongest pure weapon multiplier on `PersonalWave` |
| 3 | **`MoreAtOnce`** | 6.12 (+0.12) | 3,778 | **6.75 (+0.75)** | 5,603 | 1,626 | 117.0 | Even stronger on multi-projectile weapons |
| 4 | **`FasterFiring`** | 6.00 (+0.00) | 3,578 | **6.75 (+0.75)** | 4,752 | 1,517 | 114.9 | Ignored by `FireTrail`, `SunscreenSlick`, `InflatableFlamingo` (`docs/promises.md`) |
| 5 | **`BiggerArea`** | 6.12 (+0.12) | 3,674 | **6.62 (+0.62)** | 4,638 | 1,447 | 134.6 | Strong AoE scaling |
| 6 | **`ShowOff`** | 6.00 (+0.00) | 3,238 | **6.50 (+0.50)** | 4,865 | 1,522 | 120.9 | Triggers on drifts >1.5 s & flips (`CarEffects.cpp:151-191`) |
| 7 | **`CactusHug`** | 6.38 (+0.38) | 4,048 | **6.50 (+0.50)** | 4,387 | 1,495 | 125.3 | Good early L1 spike (+0.38 waves) when taking hits |
| 8 | **`AirTime`** | 5.75 (-0.25) | 3,468 | **6.38 (+0.38)** | 4,284 | 1,418 | 115.7 | Scales with Coast hills/jumps |
| 9 | **`ChainReaction`** | 6.12 (+0.12) | 3,462 | **6.38 (+0.38)** | 3,735 | 1,362 | 116.4 | Scales better in denser late waves |
| 10 | **`SpeedIsPower`** | 5.88 (-0.12) | 3,264 | **6.25 (+0.25)** | 4,298 | 1,435 | 119.9 | Moderate speed-scaled damage |
| 11 | **`CriticalHits`** | 6.12 (+0.12) | 3,272 | **6.25 (+0.25)** | 4,205 | 1,399 | 115.1 | +25–60% expected DPS (`10–30%` × `2.5–3×`) |
| 12 | **`Armor`** | 6.00 (+0.00) | 3,188 | **6.00 (+0.00)** | 3,236 | 1,206 | **75.2** | Cuts car HP lost by -33%; no tank protection |
| 13 | **`LastStand`** | 6.00 (+0.00) | 3,186 | **6.00 (+0.00)** | 3,207 | 1,191 | 108.8 | Robot repairs at <40% HP so <60% uptime is brief |
| 14 | **`LongerLasting`** | 6.00 (+0.00) | 3,150 | **6.00 (+0.00)** | 3,150 | 1,190 | 111.6 | `None` on 11/30 weapons; on `SharkPack 1` (`5.12`): `5.25` L1 / `5.12` L3 (`1,469 → 1,754` dmg) |
| 15 | **`Lucky`** | 6.00 (+0.00) | 3,150 | **6.00 (+0.00)** | 3,150 | 1,190 | 111.6 | Loot-only (`loot: off` here); lifts chest EV `1.63 → 2.19` lvls/pick at L3 |
| 16 | **`Magnet`** | 6.00 (+0.00) | 3,150 | **6.00 (+0.00)** | 3,150 | **1,288** | 111.6 | Tower-XP economy only (+8% XP collected); 0 combat dmg |
| 17 | **`Grudge`** | 6.00 (+0.00) | 3,217 | **5.88 (-0.12)** | 3,674 | 1,324 | 114.4 | Needs rapid multi-hit weapons; slow `PersonalWave` barely stacks it |
| 18 | **`Snacks`** | 6.00 (+0.00) | 3,303 | **5.88 (-0.12)** | 3,095 | 1,193 | 120.7 | Healing only; no wave-carry gain when tank bursts first |
| 19 | **`BigTank`** | 5.75 (-0.25) | 2,983 | **5.88 (-0.12)** | 3,051 | 1,222 | 115.1 | Boost utility only; no wave-carry gain |
| 20 | **`WetSocks`** | 5.88 (-0.12) | 2,963 | **5.88 (-0.12)** | 2,955 | 1,148 | 106.3 | Slight negative wave/dmg delta on close-range `PersonalWave` |

### D. Thrown Road Items (`data/items.csv`, free, 1/wave)

| Variant | Cost | Wave (min–max) | Δ vs Base | Kills | Own Dmg | Item Dmg | Throws/rd | Item Hits/rd | Car Lost |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `None_RamOnly` (control) | 0 | 3.75 (3–5) | — | 148 | 0 | 0 | 0.0 | 0.0 | 104 |
| **`I_Goat_Alone`** | `1I` (free) | **4.00** (4–4) | **+0.25** | 166 | 0 | **299** | 4.0 | 56.6 | 102 |
| **`I_Both_Alone`** | `2I` (free) | **4.00** (4–4) | **+0.25** | 176 | 0 | **408** | 8.0 | 76.2 | 105 |
| **`I_Grandpa_Alone`** | `1I` (free) | **3.75** (3–5) | +0.00 | 141 | 0 | **170** | 3.8 | 25.2 | 89 |
| `W_PersonalWave_L1` (control) | `1W` | 6.00 (6–6) | — | 291 | 3,150 | 0 | 0.0 | 0.0 | 112 |
| **`I_Goat_WithStart`** | `1W + 1I` | **6.38** (6–7) | **+0.38** | 358 | 3,339 | **1,040** | 6.0 | 84.1 | 147 |
| **`I_Grandpa_WithStart`** | `1W + 1I` | **5.88** (5–6) | -0.12 | 285 | 2,590 | **418** | 5.9 | 35.8 | 109 |

---

## Scope and limitations

- **What was tested:** All 30 base weapons (`L1`, `L5`, `Evo`), all 16 super weapons, all 20 passive effects (`L1`, `L3`, plus `LongerLasting` on `SharkPack 1`), both thrown road items (`Grandpa`, `Goat`), and 4× non-shooting `MaxVolume 0/0` pylon controls for `LightningLink` and `StormGrid` — 159 variants × 8 seeds = **1,272 full rounds at 120 FPS** in the headless C++ harness (`harness/build/play`) on `Coast` `Medium` (`Buggy`, `NanaNitro`, `garage: 1`, `loot: off`).
- **What was not tested:**
  - Multi-weapon synergies, full 6-weapon + 6-effect builds, or tower + car combined builds (covered separately by `harness/mixes.py` and `sim/mixes.mjs`).
  - Other maps (`Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`), other difficulties (`Easy`, `Hard`), other cars/drivers, or Unreal Engine visual/audio behavior.
  - Human-optimized boost/drift play for `FireTrail` and `TornadoDrift`: the harness `driver` robot drives naturally toward fronts and crowds without artificially drifting in 2-second circles or boosting back and forth through crowds; a human deliberately farming triggers could score higher than the robot, though the `2.0 s` continuous drift requirement and boost-only tile trigger remain real gameplay friction.
  - Effect utility in open-chest / tower-building rounds (`Lucky`, `Magnet`, `Armor`, `Snacks`, `BigTank`), where economy and car survivability matter over 30 waves alongside towers.
