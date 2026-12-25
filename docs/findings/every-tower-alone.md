# Every tower alone

**Findings by an agent, 25 December 2026.** Not decided by the owner; no game values in `data/` or gameplay code in `Game/Source/` were changed.

**Don't use the ramp tower's numbers from this report: they are too low.** Before pull request 412 the harness didn't load its coconuts and stunt buggies and threw them away, so the ramp tower did little or no damage here. Count it again on a version with 412 before you compare it with anything.

Full 3,780-run matrix measured at **120 FPS** on `next` (`45dff962`, zero `data/` tower/enemy/wave changes between `45dff962` and `d8ec6f49`), and all worst findings re-verified at **120 FPS** on `d8ec6f49` (after PR #352 continuous-DoT fix and PR #377 effect-overwrite fix) using the C++ harness (`harness/build/play`).

## How to run it again (one command)

Because balance numbers in `data/` are still provisional, the whole benchmark runs from a single command that reads every Ready tower, upgrade cost, enemy and difficulty directly from `data/*.csv`:

```bash
python3 harness/every_tower_alone.py
```

- **Default frame rate:** `120` FPS (`--fps 120`, matching the physics step and harness standard).
- **Default seed & map:** `Coast`, `Medium`, `seed 1`, `player: idle`, `drop: PersonalWave`, `xp: 0`, idle car parked beside the tank (`place: 32 96 0`, verified `0.0` car damage across all 3,780 runs).
- **What the one command runs (3,780 runs, cached by `data/*.csv` + `play` binary fingerprint):**
  1. `real` (`225` runs): all `15` Ready towers x `15` builds (`0/0`, `1/0..6/0`, `0/1..0/6`, `6/2`, `2/6`) on `square 12` (15.0 m from Road 1, 29.1 m from Road 2; fits all 15 towers including `RampTower`) against unmodified Coast Waves 1–30.
  2. `stages` (`150` runs): all `15` towers x `5` checkpoints (`0/0`, `3/0`, `6/0`, `0/3`, `0/6`) on `square 12` dropped into unmodified Coast Wave 16 (`W16_MidBoss`, 75 s) and Wave 23 (`W23_LateArmor`, 75 s).
  3. `core` (`1,680` runs): all `15` towers x `13` pure builds (`0/0`, `1/0..6/0`, `0/1..0/6`) x `8` core enemy archetypes (`Surfer`, `SurferNoodles`, `SurferKitchen`, `RubberSurfer`, `KiteSurfer`, `TowerBreaker`, `CrowdCarrier`, `SurfVan`), plus finished cross-paths `6/2` and `2/6` on `SurferNoodles`, `SurferKitchen`, `RubberSurfer`, and `SurfVan`, on `square 11` (14.7 m from Road 1, staggered packs over 42 s / 41.5 s active).
  4. `rest` (`1,725` runs): all `15` towers x `5` checkpoints (`0/0`, `3/0`, `6/0`, `0/3`, `0/6`) x the remaining `23` enemy types (`SmallSurfer`, `CarHunter`, `SurferLeader`, `ChainSurfer`, `Beachcomber`, `MelonDad`, `WorriedMum`, `Sneak`, `Hitchhiker`, `Builder`, `BalloonSeller`, `Lullaby`, `Twins`, `TireRoller`, `KiteCaptain`, `BoardGiant`, `SharkRider`, `SurferKing`, `LordThermidor`, `BigBrenda`, `ExcessBaggage`, `CuckooKlaus`, `PlanetGouda`) on `square 11`.
- **Optional full all-pairs mode:** `python3 harness/every_tower_alone.py --all-pairs` (all 225 builds x all 31 enemies).
- **Quick seeded reproducer for the worst findings (~3 min):**
  ```bash
  python3 harness/harness.py run harness/scenarios/every-tower-alone-findings.txt
  ```

---

## Executive summary: verdicts

### Clearly too strong
1. **`Decoy` (`0/0`, `0/1–0/3` Stuntman, and `6/2` Superstar+Stuntman)** — `HitBack` (`4 / 12 / 20`) missed the damage rescale and fires as a 2.5 m **AoE** on every lured surfer poke ($O(N^2)$ damage). `Decoy 0/3` (`215 XP`) reaches **Wave 11** (`31,870` dmg, **`148.23 dmg/XP`**, #1 value in the entire game), beating `Decoy 0/4–0/6` and rivaling `1,370 XP` T6 towers for 1/6th the price; `Decoy 0/2` (`125 XP`) beats anti-air specialist `GiantFan 0/3` (`215 XP`) on value against `KiteSurfer`s by 72%; `Decoy 6/2` (`1,445 XP`) is **#1 overall on Real Waves** (**Wave 14**, `74,280` dmg, `1,741` kills).
2. **`LifeguardPost / BeachPatrol 1/0` (`80 XP`) and `6/0` (`1,370 XP`) vs `SurferKitchen`** — `PickUp` treats `SurferKitchen` (`1,701` HP on Medium) as weight 1 (`Basic`), carrying it off the road for an instant full-HP kill. An `80 XP` `1/0` tower hits **`492.2 DPS` (`615.28 DPS/100 XP`)** vs `SurferKitchen`; `6/0` hits **`983.7 DPS`** (`24/24` kills).
3. **`ShirtCannon / TeamSpirit 1/0–6/0` vs `SurferKitchen`** — `% MaxHealth` team-conversion damage accepts `SurferKitchen` as light, letting `4/0` (`420 XP`) deal **`942.7 DPS` (`224.46 DPS/100 XP`)** and `0/0` (`50 XP`) rank #2 in value on Wave 23 (`62.12 dmg/XP`), while dealing **`0.0 DPS`** to solo bosses at every tier.
4. **`Lighthouse / Lookout 0/6` (support path) eclipsing `Searchlight 6/0` (DPS path)** — `Lookout` stacks higher `BurnDps` (`28.21` vs `23.00`), adds `1.5x` `LitDamageTaken` (`42.32` effective burn DPS), widens `Range` to `70 m` (vs `40 m`) and `BeamWidth` to `8 m` (vs `5 m`), and sweeps faster (`4 s` vs `6 s`). On Wave 23 it deals **`206,334` dmg (`3,626 DPS`, `36.3x` `Searchlight 6/0`)** (`207,270` dmg on `d8ec6f49`); it also beats `6/0` on Wave 16 (`6.9x`), Real Waves, Core 8, and All 31 Enemies.
5. **`LightningTower / Overcharge 0/6` (`Mega Battery`)** — `BatteryPerSecond = 3500` missed the rescale, letting `0/6` delete all `4/4 BoardGiant`s (`0 KO`, `123.4 DPS`), `4/4 PlanetGouda`s (`169.6 DPS`), and `4/4 SurfVan`s (`65.1 DPS`) (#3 Boss DPS across all 10 bosses).
6. **`HermitCrab 0/0` (`55 XP`)** — Base stats (`Damage = 10.7`, `Range = 60`, `Health = 160`) carry it solo to **Wave 5** (`3,268` dmg, `59.42 dmg/XP`), **22x** `WaterCannon 0/0` (`147` dmg, Wave 1) and **30x** `LightningTower 0/0` (`109` dmg, Wave 1).
7. **Explosive cross-path multipliers (`2/6` & `6/2`)** — For `+80 XP`, `LifeguardPost 0/6 -> 2/6` adds **`+175.6%`** Core-4 DPS, `Whirlpool 0/6 -> 2/6` adds **`+127.5%`** Core-4 DPS (`SurferKitchen` `+205%`), `LightningTower 6/0 -> 6/2` adds **`+199%`** Real-Wave damage (Wave 8 -> 10), `WaterCannon 0/6 -> 2/6` adds **`+101.8%`** Real-Wave damage (Wave 10 -> 12), and `Freezer 6/0 -> 6/2` adds **`+91.1%`** Real-Wave damage (Wave 9 -> 11).

### Clearly useless / never worth their price at any point of a round (alone)
1. **`Bank / LoanShark` (`0/1–0/6`, `80–1,370 XP`)** — **Worst combat path in the game.** Dies on **Wave 1** at every tier (`106–170` dmg, `0.12 dmg/XP` at `0/6`), ranks dead last among combat T6s across all 31 enemies (`19.3 AvgDPS`, **`1.41 DPS/100 XP`**), and loses by **2.6x** to its own economy path `Bank / Savings 6/0` (`50.6 AvgDPS`).
2. **`Bank / Savings` (`1/0–6/0`, solo)** — Dies on **Wave 1** across all 6 tiers (`81–120` dmg, `0.09 dmg/XP` at `6/0`); T1/T2 and T4–T6 add `0.0` Real-Wave damage. *(Economy support tower — only makes sense with other towers, never alone; note `SnapReach = 14 m` cannot even reach single-file bosses on Road 1 from Coast's closest square `square 11`, `14.7 m`.)*
3. **`LightningTower / Storm` (`1/0–6/0`, solo without `6/2`)** — **#2 worst T6 combat value across all 31 enemies** (`40.0 AvgDPS`, `7.9 Boss DPS`, `2.91 DPS/100 XP`, knocked out by 8/31 enemies). `6/0` (`1,375 XP`) dies on **Wave 8** (`8,220` dmg, `5.98 dmg/XP`) — beaten by `125 XP` `Decoy 2/0` and `220 XP` `Whirlpool 3/0`. T3 (`Wet and wild`) does nothing without another wetting tower, T4–T5 clouds deal `1.97 DPS`, and T6 `Big Bang` deals `0.40 DPS` (`8.7` every `22 s`).
4. **`ShirtCannon / StarSigning` (`0/1–0/6`, solo)** — **#3 worst T6 combat value across all 31 enemies** (`44.0 AvgDPS`, `2.5 Boss DPS`, `3.21 DPS/100 XP`, `9/31` zero-DPS enemies). On Real Waves `0/6` (`1,370 XP`) dies on **Wave 2** (`435` dmg, `0.32 dmg/XP`) — worse than `0/1` (`80 XP`, Wave 3, `937` dmg) — and T6 deals **`0.0 DPS`** to every solo boss (only hits `BigBrenda`'s spawned minions).
5. **`Signpost / ScenicRoute` (`1/0–6/0`, solo)** — Pure detour/CC support path that peaks at **Wave 3** (`1,008` dmg at `5/0`, then drops to `441` dmg at `6/0`, `0.32 dmg/XP`), `4.19 DPS/100 XP` across 31 enemies, `0.0 DPS` vs flyers. Completely outclassed solo by its own `RushHour` B-path (Wave 9–10, `17,833–19,840` dmg).
6. **`LifeguardPost / Rescue` (`0/1–0/6`, solo)** — `0/1–0/3` (`80–220 XP`) all die on **Wave 1** (`142–187` dmg); `0/6` (`1,370 XP`) stalls at **Wave 6** (`5,517` dmg, `3.83 DPS/100 XP`, `0.0 DPS` vs flyers). *(Team revive/support path; T5 helicopter rings only fire when enemies are in tower range.)*
7. **`GiantFan / Tailwind` (`0/4–0/6`, solo)** — `0/3` (`215 XP`) is strong cheap anti-air, but spending `+1,150 XP` on `0/4–0/6` stalls at Wave 6 (`0/3`–`0/5`) and Wave 7 (`0/6`, `8,177` dmg, `4.82 DPS/100 XP`). *(Car/ally buff path, not worth its price solo past `0/3`.)*

### Pure support & harness-blocked towers (not broken combat paths)
- **`MaxVolume` (`BigTalk` & `Audiobook`, all 15 builds):** `0.0` damage / `0` kills everywhere **by design** ("never shoots"; pure aura/tape support). Note a data bug: `Audiobook T5 -> T6` lowers `TapeDamage` from `0.75` to `0.65` (`data/tower_stats.csv:469,472`).
- **`RampTower` (`0/0`, `StuntShow 1/0–6/0`, `6/2`, `Kickboxer 0/1–0/2`):** `0.0` damage **in the headless harness ONLY** because `harness/engine/Core.cpp:143` (`DoesPackageExist` returns `false`) causes `Game/Source/WipeoutBuggy/KickerAct.cpp:372` (`if (!N->Mesh) { Nuts.Pop(); return; }`) to discard every coconut projectile before launch. **Not tested in Unreal Engine; do not treat as broken in-game.** `Kickboxer 0/3–0/6` kicks DO run in the harness (reaching Wave 9, `19,252` dmg at `0/6`, though `0.0 DPS` vs flyers and `0/3–0/5` deal `0.0 DPS` vs bosses).

---

## Findings, worst first

### 1. `Decoy` (`Big Phony`) unrescaled `HitBack` + AoE poke loop breaks early/mid-game value (`148.23 dmg/XP`) and turns `0/3 -> 0/6` into a regression

- **Code & data:**
  - `data/tower_stats.csv:172,207,210`: `HitBack = 4` (`0/0`), `12` (`0/1`), `20` (`0/2`) — missed the damage rescale.
  - `Game/Source/WipeoutBuggy/PhonyAct.cpp:606-615`: every single lured surfer that pokes `Decoy` triggers a `2.5 m` **AoE** `C->Hurt(*Victim, HitBack, Me())` across ALL nearby surfers, creating $O(N^2)$ crowd damage.
  - `Game/Source/WipeoutBuggy/PhonyAct.cpp:315,878` (`AdvanceRocket`): `Stuntman 0/4–0/6` launches the dummy into the air on rockets ("while in the air he fools nobody and throws nothing"), breaking the lure and letting crowds leak past.
- **Measured (`Coast` Medium, 120 FPS, seed `1`; verified on `d8ec6f49` in `every-tower-alone-findings.txt`):**
  - `Decoy 0/0` (`45 XP`): **Wave 5**, `2,113.7` dmg (`46.97 dmg/XP`), `205` kills — **14.3x** `WaterCannon 0/0` (`50 XP`, Wave 1, `147.4` dmg, `15` kills). Across all 31 enemies, `Decoy 0/0` is **#1 in value** (`33.21 DPS/100 XP`).
  - `Decoy 0/1` (`75 XP`): solo-wipes all `20/20 TowerBreaker`s (`38.0 DPS`, `50.60 DPS/100 XP`, `0 KO`).
  - `Decoy 0/2` (`125 XP`): **Wave 9**, `14,517.7` dmg (`116.14 dmg/XP`); against `KiteSurfer`s (`F1_Decoy_0_2_Kites`), lures flyers into its AoE punch and wipes all `108/108` flyers (`65.6 DPS`, `52.46 DPS/100 XP`), **72% better value than anti-air specialist `GiantFan 0/3`** (`215 XP`, `108/108` kills, `30.50 DPS/100 XP`).
  - `Decoy 0/3` (`215 XP`): **Wave 11**, `31,870.1` dmg (**`148.23 dmg/XP`**, #1 value in the game), `985` kills.
  - **Regression (`0/3 -> 0/6`, `+1,150 XP`):** `0/3` (`31,870.1` dmg, Wave 11) -> `0/4` (`27,880.4`, Wave 11) -> `0/5` (`26,331.9`, Wave 11) -> `0/6` (`25,392.1` / `25,392.5` on `d8ec6f49`, **Wave 10**, `-20.3%` dmg for `6.3x` the price).
  - `Decoy 6/2` (`1,445 XP`): **#1 overall on Real Waves** (**Wave 14**, `74,279.5` dmg, `1,741` kills, `96.1 DPS`) by combining `Superstar 6/0` lure with unrescaled `HitBack = 20`.
  - *(Boss weakness: `Decoy 0/6` averages only `8.2 DPS` across 10 bosses and `1.5 DPS` vs `SurfVan` because solo bosses don't trigger $O(N^2)$ crowd pokes.)*
- **Repeat:** `python3 harness/harness.py run harness/scenarios/every-tower-alone-findings.txt` (`F1_Decoy_0_0_Real`, `F1_WaterCannon_0_0_Real`, `F1_Decoy_0_3_Real`, `F1_Decoy_0_6_Real`, `F1_Decoy_0_2_Kites`, `F1_GiantFan_0_3_Kites`).

### 2. `Lighthouse 0/6` (`Lookout` support path) outperforms `Searchlight 6/0` everywhere (36x on Wave 23), while `2/6` collapses `-99.9%` whenever the car is within 70 m

- **Code & data:**
  - `data/tower_stats.csv:339-378`: `Lookout` (`0/1–0/6`) stacks `BurnDps` to **`28.21`** vs `Searchlight`'s `23.00`, adds `LitDamageTaken = 1.5` (`42.32` effective burn DPS), widens `Range` to `70 m` (vs `40 m`) and `BeamWidth` to `8 m` (vs `5 m`), and sweeps faster (`4 s` vs `6 s`).
  - `Game/Source/WipeoutBuggy/GlareAct.cpp:152-155`: `bFollows = ... Dist2D(Car, Tower) < T.Range(); bTwo = T.Stat("BeamCount", 1.f) > 1.5f; bSweeps = bFight && (!bFollows || bTwo);`. Because `BeamCount = 2` only unlocks at `Searchlight T5` (`data/tower_stats.csv:352`), taking `Searchlight T2` (`Follow spot`) on a `Lookout 0/6` (`Range = 70 m`) **shuts off the sweeping road beam** whenever the player car is anywhere within 70 m.
- **Measured (`Coast` Medium, 120 FPS, seed `1`; verified on `d8ec6f49`):**
  - **`W23_LateArmor`:** `Lighthouse 0/6` deals **`206,333.6` dmg (`3,626.2 DPS`, `603` kills, `150.06 dmg/XP`; `207,269.5` dmg on `d8ec6f49`)** vs `Lighthouse 6/0`'s `5,678.2` dmg (`199.9 DPS`, `58` kills; `5,691.9` on `d8ec6f49`) — **36.3x** more damage on the support path.
  - **`W16_MidBoss`:** `0/6` is **#1 overall** (`15,472.5` dmg, `207.7 DPS`, survives full 75 s) vs `6/0`'s `2,236.2` dmg (**6.9x**).
  - **Real Waves:** `0/6` (`39,477.6` dmg, `1,117` kills; `39,483.3` on `d8ec6f49`) beats `6/0` (`33,685.9` dmg, `1,005` kills).
  - **All 31 Enemies:** `0/6` (`87.8 AvgDPS`, `44.8 Boss DPS`, `353.5 DPS` vs `SurferKitchen`) beats `6/0` (`84.1 AvgDPS`, `37.6 Boss DPS`, `237.3 DPS` vs `SurferKitchen`).
  - **Catastrophic `0/6 -> 2/6` trap (`+80 XP`):** On `square 12` (car `58 m` away, inside `70 m` `Range`), `Lighthouse 0/6` (`39,483.3` dmg, Wave 11) collapses to **`44.1` dmg, Wave 1 (`-99.9%`)** at `2/6`. (On `square 11`, car `93 m` away outside `70 m`, `2/6` gains `+29.9%` Core-4 DPS from `Searchlight T1` `BurnDps * 1.7` — proving the collapse is purely the `70 m` `Follow spot` lock.)
- **Repeat:** `F3_Lighthouse_0_6_W23`, `F3_Lighthouse_6_0_W23`, `F3_Lighthouse_0_6_Real`, `F3_Lighthouse_2_6_Real`.

### 3. `LifeguardPost / BeachPatrol 1/0` (`80 XP`) and `ShirtCannon 1/0–6/0` instant-kill / `% MaxHealth` exploits on `SurferKitchen`

- **Code & data:**
  - `data/tower_stats.csv:396-397` (`CarryEvery = 5`, `CarryWeight = 1` at `BeachPatrol T1`) + `Game/Source/WipeoutBuggy/WhistlerAct.cpp:588-617` (`PickUp`): treats `SurferKitchen` (`1,701` HP on Medium) as weight 1 (`Basic`), carrying it off the road for an instant full-HP kill.
  - `Game/Source/WipeoutBuggy/ToppsAct.cpp:250-252,361`: `Fits()` accepts `SurferKitchen` as `Light(S)` and deals `MaxHealth * TeamEndShare` (`0.5` = `850.5` HP) plus `% MaxHealth` ally damage, while rejecting `TowerBreaker`, `CrowdCarrier`, and all bosses (`0.0 DPS` to solo bosses at all 15 builds).
- **Measured (`Coast` Medium, 120 FPS, seed `1`):**
  - `LifeguardPost 1/0` (`80 XP`) vs `SurferKitchen`: **`492.2 DPS` (`615.28 DPS/100 XP`, `12` kills, `20,427.3` dmg)** — making `LifeguardPost 1/0` **#1 in value across Core 8 enemies** (`88.75 DPS/100 XP`), even though `LifeguardPost 1/0` dies on **Wave 1** (`104.5` dmg) in Real Waves!
  - `LifeguardPost 6/0` (`1,370 XP`, carries 12 at once): **`983.7 DPS` (`24/24` kills, `40,824.0` dmg)** vs `SurferKitchen`, #1 Core-8 AvgDPS (`190.1 DPS`).
  - `ShirtCannon 4/0` (`420 XP`) vs `SurferKitchen`: **`942.7 DPS` (`224.46 DPS/100 XP`, `23/24` kills, `39,123.0` dmg)** — **15.8x** a same-price `WaterCannon 4/0` (`420 XP`, `~59.8 DPS`, `0` kills). In `W23_LateArmor`, base `ShirtCannon 0/0` (`50 XP`) deals `106.7 DPS` (`62.12 dmg/XP`, #2 value in Wave 23).
- **Repeat:** `F2_Lifeguard_1_0_Kitchen`, `F2_ShirtCannon_4_0_Kitchen`, `F2_WaterCannon_4_0_Kitchen`, `F6_ShirtCannon_0_6_SurfVan`.

### 4. `Bank / LoanShark` (`0/1–0/6`) is the worst combat path in the game, and `Bank`'s `14 m` `SnapReach` misses Road 1 bosses

- **Code & data:**
  - `Game/Source/WipeoutBuggy/ClamAct.cpp:124,260`: `SnapReach = 14 m` (`data/tower_stats.csv`). Coast's closest build square to Road 1 (`square 11`) sits `14.7 m` from the road centerline, so single-file bosses walking the centerline (`SurfVan`, `PlanetGouda`) are never snapped by `Bank 0/0..6/0` (`0.0 DPS`).
- **Measured (`Coast` Medium, 120 FPS, seed `1`; verified on `d8ec6f49`):**
  - **Real Waves:** `Bank 0/1–0/6` dies on **Wave 1** at every tier (`105.8–170.4` dmg, `2–26` kills, `0.12 dmg/XP` at `0/6`). `Bank 1/0–6/0` (`Savings`) also dies on **Wave 1** (`80.6–119.7` dmg, `0.09 dmg/XP` at `6/0`).
  - **All 31 Enemies:** `Bank 0/6` (`1,370 XP`) averages **`19.3 DPS`** (`1.41 DPS/100 XP` — dead last among all combat T6s), losing by **2.6x** to its own economy path `Bank 6/0` (`50.6 AvgDPS`, `3.69 DPS/100 XP`). Against `SurferKitchen`, `LoanShark 0/6` deals `36.5 DPS` (`1,514` dmg) vs `Savings 6/0`'s `130.1 DPS` (`5,400` dmg).
- **Repeat:** `F6_Bank_0_6_Real`, `F6_Bank_0_6_Kitchen`, `F6_Bank_6_0_Kitchen`.

### 5. Severe upgrade regressions where paying XP makes the tower worse

| Tower & upgrade | Extra XP | Where | Before -> After | Root cause (verified on `d8ec6f49`) |
|---|---:|---|---|---|
| **`Lighthouse 0/6 -> 2/6`** | `+80` | Real Waves (`sq 12`) | **Wave 11 (`39,483`) -> Wave 1 (`44.1`, `-99.9%`)** | `GlareAct.cpp:152-154`: `Follow spot` disables road sweep when car < `70 m` (`BeamCount < 1.5`) |
| **`ShirtCannon 5/0 -> 6/0`** (`Home Game`) | `+600` | Real Waves (`sq 12`) | **Wave 5 (`2,770`) -> Wave 1 (`214.0`, `-92.3%`)** | `ToppsAct.cpp:49,136,250-252`: converting Wave-1 surfers burns `Worn(R)` one-shirt-per-round limit / bursts team early so survivors walk straight to tank |
| **`ShirtCannon 0/1 -> 0/2`** | `+50` | Real Waves (`sq 12`) | **Wave 3 (`937`) -> Wave 1 (`150`, `-84.0%`)** | `data/tower_stats.csv:596`: longer `TeamSeconds` (`13 s`) holds team cap full so fewer new Wave-1 surfers are converted |
| **`LifeguardPost 4/0 -> 5/0`** (`Beach closed`) | `+350` | Real Waves (`sq 12`) | **Wave 3 (`1,287`) -> Wave 2 (`422.1`, `-67.2%`)** | `data/tower_stats.csv:413` + `WhistlerAct.cpp:483-492`: `GuardHealth * 1.8` (`504 HP`) keeps guards alive longer, preventing death-respawn AoE `FlopDamage` |
| **`WaterCannon 0/5 -> 0/6`** (`Boss Melter`) | `+600` | `RubberSurfer` (`sq 11`) | **`59.3` -> `23.3 DPS` (`-60.7%`; `60.1 -> 23.6` on `d8ec6f49`)** | `TowerActor.cpp:1020-1039` returns early, dropping T4 `Boiling water` burn (which bypasses `ShrugsOff`) and switching to continuous beam hits crushed by `NewerEnemies.cpp:124` |
| **`Signpost 5/0 -> 6/0`** (`Spaghetti Junction`) | `+600` | Real Waves (`sq 12`) | **Wave 3 (`1,008`) -> Wave 3 (`441.0`, `-56.3%`)** | `NorbertAct.cpp:141,440-444`: `Knot()` scatters surfers into circles, breaking cluster targeting for falling signs and cancelling long detours |
| **`HermitCrab 0/5 -> 0/6`** (`Worldwide Shipping`) | `+600` | Real Waves (`sq 12`) | **Wave 10 (`19,996`) -> Wave 8 (`12,683`, `-36.6%`)** | `SubletAct.cpp:178,601`: `Deliver()` returns early while mailing himself off-road, halting claws, rolling, and all 3 flatmates |
| **`Decoy 0/3 -> 0/6`** (`Stuntman`) | `+1,150` | Real Waves (`sq 12`) | **Wave 11 (`31,870`) -> Wave 10 (`25,392`, `-20.3%`)** | `PhonyAct.cpp:315,878`: `AdvanceRocket` disables lure & attacks while airborne |
| **`HermitCrab 5/0 -> 6/0`** (`Grand Hotel`) | `+600` | Real Waves (`sq 12`) | **Wave 9 (`17,428`) -> Wave 9 (`14,555`, `-16.5%`)** | `SubletAct.cpp:169,518`: `Welcome()` sets `StandsUntil`, pausing attacks while hosting guests |
| **`Freezer 0/5 -> 0/6`** (`IceBeam`) | `+600` | Real Waves (`sq 12`) | **Wave 10 (`24,490`) -> Wave 10 (`20,562`, `-16.0%`)** | `0/6` beam locks single target while crowd leaks past (`0/6` is still stronger vs bosses: `101.0 Boss DPS`) |
| **`ShirtCannon 6/0 -> 6/2`** | `+80` | Core-4 Enemies | **`306.2` -> `270.5 DPS` (`-11.7%`)** | `GameData.cpp:302-303` + `data/tower_stats.csv:584,596`: Path B T2 `TeamSeconds: Set(13)` overwrites Path A T2 `Set(14)` downward |
| **`MaxVolume 0/5 -> 0/6`** (`Audiobook`) | `+600` | Data (`tower_stats.csv`) | **`TapeDamage 0.75 -> 0.65` (`-13.3%`)** | `data/tower_stats.csv:469,472`: T6 sets a lower multiplier than T5 *(static data finding — `MaxVolume` deals 0 solo dmg)* |

- **Repeat:** `F5_ShirtCannon_5_0_Real`, `F5_ShirtCannon_6_0_Real`, `F5_Lifeguard_4_0_Real`, `F5_Lifeguard_5_0_Real`, `F5_HermitCrab_0_5_Real`, `F5_HermitCrab_0_6_Real`, `F5_Signpost_5_0_Real`, `F5_Signpost_6_0_Real`, `F5_WaterCannon_0_5_Rubber`, `F5_WaterCannon_0_6_Rubber`.

### 6. `LightningTower / Overcharge 0/6` unrescaled `BatteryPerSecond = 3500` vs `Storm 6/0` weak solo

- **Code & data:**
  - `data/tower_stats.csv:160` (`BatteryPerSecond = 3500`) + `Game/Source/WipeoutBuggy/StormTowers.cpp:199`.
- **Measured (`Coast` Medium, 120 FPS, seed `1`; verified on `d8ec6f49`):**
  - `LightningTower 0/6` (`1,375 XP`) wipes all `4/4 BoardGiant`s (`123.4 DPS`, `0 KO`), `4/4 PlanetGouda`s (`169.6 DPS`), and `4/4 SurfVan`s (`65.1 DPS`), ranking **#3 in Boss DPS across all 10 bosses** (`97.4 DPS`, `0/10` boss KOs) and hitting `461.7 DPS` vs `SurferKitchen` (`755.7 DPS` at `2/6`).
  - Conversely, `LightningTower 6/0` (`Storm`, `1,375 XP`) dies on **Wave 8** (`8,219.9` dmg, `KO = 1`, `5.98 dmg/XP`) and averages only **`40.0 DPS`** (`7.9 Boss DPS`, `2.91 DPS/100 XP`, `8/31 KO`) across all 31 enemies — #2 worst combat T6 value. Adding `+80 XP` for `6/2` (`Overcharge T1–T2`) jumps Real-Wave damage **`+199%`** (`8,219.9 -> 24,586.7` dmg, Wave 8 -> 10) and Core-4 DPS `+75.2%`.
- **Repeat:** `F4_Lightning_0_6_BoardGiant`, `F4_Lightning_6_0_Real`, `F4_Lightning_6_2_Real`.

### 7. Cross-path application order (`Path A` then `Path B`) creates both `+176%` jackpots and completely dead `+80 XP` upgrades

- **Code:** `Game/Source/WipeoutBuggy/GameData.cpp:299-303`: applies `Base`, then all `Path A` tiers, then all `Path B` tiers. Any `Path B` `Set` silently erases `Path A` `Add`/`Multiply`/`Set`, while `Path A` `Add` gets multiplied by `Path B` `Multiply` stacks.
- **Measured (`+80 XP` cross-path deltas, 120 FPS, seed `1`):**
  - **Huge jackpots:**
    - `LifeguardPost 0/6 -> 2/6`: Core-4 DPS **`+175.6%`** (`74.5 -> 205.2`, `SurferKitchen 104.7 -> 555.0`); Real Waves `+49.1%` (`5,517 -> 8,225`, Wave 6 -> 7).
    - `Whirlpool 0/6 -> 2/6`: Core-4 DPS **`+127.5%`** (`139.5 -> 317.5`, `SurferKitchen 293.8 -> 895.1`, verified `293.8 -> 813.5` on `d8ec6f49`) because Path A `PoolDps +1.4` multiplies by Path B's `20.97x`.
    - `LightningTower 6/0 -> 6/2`: Real Waves **`+199.1%`** (`8,220 -> 24,587`, Wave 8 -> 10); Core-4 DPS `+75.2%`.
    - `WaterCannon 0/6 -> 2/6`: Real Waves **`+101.8%`** (`21,423 -> 43,234`, Wave 10 -> 12). `6/0 -> 6/2`: Core-4 DPS `+43.0%` (`SurferKitchen 595.5 -> 948.2`).
    - `Freezer 6/0 -> 6/2`: Real Waves **`+91.1%`** (`14,153 -> 27,048`, Wave 9 -> 11).
    - `GiantFan 6/0 -> 6/2`: Real Waves **`+56.7%`** (`40,104 -> 62,828`, Wave 12 -> 13, **#2 overall on Real Waves**, `135.1 DPS`).
    - `Decoy 6/0 -> 6/2`: Real Waves **`+53.6%`** (`48,352 -> 74,280`, Wave 12 -> 14, **#1 overall on Real Waves**).
  - **Completely dead (`+0.0%` for `+80 XP`):**
    - `ShirtCannon 0/6 -> 2/6`: `+0.0%` on Real Waves and Core-4 (Path B `Set` overwrites Path A `TeamMost`, `Interval`, `TeamSeconds`).
    - `Bank 0/6 -> 2/6`: `+0.0%` on Real Waves and Core-4 (`Savings` T1/T2 only buff economy stats).
    - `LightningTower 0/6 -> 2/6`: `+0.0%` on Real Waves (`8,673 -> 8,673`, Path B `Jumps: Set(1)` wipes Path A T2 `Jumps: Add(4)`; only T1 `Damage *1.8` survives against high-HP targets like `SurferKitchen`).
    - `Freezer 0/6 -> 2/6`: `+0.0%` on Real Waves (`20,562 -> 20,562`), `-1.1%` on Core-4.
    - `LifeguardPost 6/0 -> 6/2`: `+0.0%` on Core-4 (`335.3 -> 335.3`), `+0.02%` on Real Waves.
- **Repeat:** `F6_Whirlpool_0_6_Kitchen`, `F6_Whirlpool_2_6_Kitchen`, `F6_ShirtCannon_0_6_Kitchen`, `F6_ShirtCannon_2_6_Kitchen`.

### 8. Widespread enemy blind spots (flyers, solo bosses, `Sneak`, and `BoardGiant` knockouts)

- **Airborne flyers (`KiteSurfer`, `BalloonSeller`, `KiteCaptain`):** `7` of `13` active combat towers deal **`0.0 DPS`** to all flyers on one or both T6 paths: `Bank` (all), `LifeguardPost` (all), `Signpost` (all), `UrchinNursery` (all), `RampTower 0/3–0/6` (`KickerAct.cpp:167,408,448`; **corrected 25 December:** only its kicks miss flyers, the slingshot hits them on every tier, see [flyers.md](../flyers.md)), `HermitCrab 0/6` (`PropertyLadder 4/0–6/0` flowerpots DO hit flyers at `43.1 DPS`), and `Whirlpool 6/0` (`GurgleAct.cpp:51,328` filters out airborne flyers; `Plughole 0/4–0/6` Gulp/RoyalFlush hits flyers at `39.4 DPS`).
- **Solo bosses (10 boss types):** `ShirtCannon` deals `0.0 DPS` to 9/10 bosses across all 15 builds (only converts `BigBrenda`'s spawned minions); `Bank 0/0–6/2` deals `0.0 DPS` to `SurfVan` and `PlanetGouda` from `square 11`; `RampTower 0/3–0/5` deals `0.0 DPS` to all bosses (`KickerAct.cpp:408` requires `bGold` at `0/6`, and `0/6` gets KO'd by `BoardGiant` before firing `Golden Boot`).
- **`Sneak` (stealth/burrowed):** `WaterCannon`, `Freezer`, `GiantFan 0/6`, `LightningTower 0/6`, `Whirlpool`, `Lighthouse 0/6`, `LifeguardPost`, `Signpost 6/0`, and `RampTower 0/6` all deal `0.0 DPS` to solo `Sneak`s on `square 11`; `Lighthouse 6/0`, `GiantFan 6/0`, `LightningTower 6/0`, `Decoy`, `UrchinNursery`, `HermitCrab`, `Signpost 0/6`, `Bank`, and `ShirtCannon` DO hit `Sneak`.
- **`BoardGiant` tower smasher:** Knocks out **65 of 75** checkpoint builds before they can stop all 4 giants. Only **4 builds** kill all `4/4 BoardGiant`s with `0 KO`: `WaterCannon 0/6`, `Freezer 0/6`, `LightningTower 0/6`, and `UrchinNursery 6/0` (`123.4 DPS`, `5,120` dmg each).

---

## Full ranked tables (`Coast` Medium, 120 FPS, seed `1`, commit `45dff962`)

### A. Real Waves (Coast Waves 1–30) — All 15 towers, base + finished T6 + cross-paths

| Tower (Path A / Path B) | `0/0` (XP) | `6/0` (XP) | `6/2` (XP) | `0/6` (XP) | `2/6` (XP) | Best value tier (`dmg/XP`) |
|---|---:|---:|---:|---:|---:|---|
| **Decoy** (`Superstar` / `Stuntman`) | W5, 2,114 (45) | W12, 48,352 (1365) | **W14, 74,280** (1445) | W10, 25,392 (1365) | W11, 31,906 (1445) | **`0/3` (148.23)** |
| **GiantFan** (`Hurricane` / `Tailwind`) | W1, 115 (45) | W12, 40,104 (1365) | **W13, 62,828** (1445) | W7, 8,177 (1365) | W9, 15,228 (1445) | `6/2` (43.48) |
| **WaterCannon** (`Flood` / `Pressure`) | W1, 147 (50) | W11, 32,356 (1370) | W11, 34,402 (1450) | W10, 21,423 (1370) | **W12, 43,234** (1450) | `4/0` (32.78) |
| **Lighthouse** (`Searchlight` / `Lookout`) | W1, 212 (55) | W11, 33,686 (1375) | W11, 33,682 (1455) | **W11, 39,478** (1375) | **W1, 44** (1455) | `0/6` (28.71) |
| **UrchinNursery** (`Playtime` / `Pinch`) | W3, 1,027 (45) | W11, 28,051 (1365) | **W11, 28,969** (1445) | W9, 13,413 (1365) | W10, 21,487 (1445) | `3/0` (36.77) |
| **Freezer** (`Blizzard` / `IceBeam`) | W1, 108 (45) | W9, 14,153 (1365) | **W11, 27,048** (1445) | W10, 20,562 (1365) | W10, 20,562 (1445) | `0/5` (32.01) |
| **LightningTower** (`Storm` / `Overcharge`) | W1, 109 (55) | W8, 8,220 (1375) | **W10, 24,587** (1455) | W7, 8,673 (1375) | W7, 8,673 (1455) | `6/2` (16.90) |
| **HermitCrab** (`PropertyLadder` / `AlwaysMoving`) | **W5, 3,268** (55) | W9, 14,555 (1375) | **W10, 24,095** (1455) | W8, 12,683 (1375) | W8, 12,683 (1455) | **`0/0` (59.42)** |
| **Whirlpool** (`SpinCycle` / `Plughole`) | W2, 491 (50) | W10, 21,850 (1370) | **W10, 22,745** (1450) | W9, 17,212 (1370) | W9, 18,737 (1450) | **`3/0` (66.79)** |
| **Signpost** (`ScenicRoute` / `RushHour`) | W1, 154 (45) | W3, 441 (1365) | W5, 2,090 (1445) | W9, 17,833 (1365) | **W10, 19,840** (1445) | `0/4` (20.62) |
| **RampTower** (`StuntShow`\* / `Kickboxer`) | W1, 0\* (50) | W1, 0\* (1370) | W1, 0\* (1450) | **W9, 19,252** (1370) | W9, 19,252 (1450) | `0/4` (33.84) |
| **LifeguardPost** (`BeachPatrol` / `Rescue`) | W1, 141 (50) | W7, 6,557 (1370) | W7, 6,559 (1450) | W6, 5,517 (1370) | **W7, 8,225** (1450) | `0/5` (6.20) |
| **ShirtCannon** (`TeamSpirit` / `StarSigning`) | W1, 150 (50) | **W1, 214** (1370) | W1, 208 (1450) | W2, 435 (1370) | W2, 435 (1450) | `0/1` (11.71) |
| **Bank** (`Savings` / `LoanShark`) | W1, 81 (50) | W1, 120 (1370) | W1, 120 (1450) | W1, 170 (1370) | W1, 170 (1450) | `0/0` (1.61) |
| **MaxVolume** (`BigTalk` / `Audiobook`) | W1, 0 (50) | W1, 0 (1370) | W1, 0 (1450) | W1, 0 (1370) | W1, 0 (1450) | Support aura |

*\*`RampTower` base and `StuntShow` coconuts are blocked in the headless harness (`Core.cpp:143` + `KickerAct.cpp:372`).*

### B. All 31 Enemy Types (21 Regular + 10 Bosses) — All 30 T6 builds ranked by Average DPS

| Rank | Tower & Path | Tier | XP | All-31 DPS | Reg-21 DPS | Boss-10 DPS | Flyer-3 DPS | DPS / 100 XP | Zero-DPS enemies | KO count |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **UrchinNursery** (`Playtime`) | `6/0` | 1365 | **111.7** | 122.6 | 88.9 | 0.0 | **8.18** | 3 (flyers) | 1 |
| 2 | **Whirlpool** (`SpinCycle`) | `6/0` | 1370 | **107.0** | 121.0 | 77.7 | 0.0 | 7.81 | 4 (flyers, Sneak) | 3 |
| 3 | **Freezer** (`IceBeam`) | `0/6` | 1365 | **106.0** | 108.4 | **101.0** | 47.0 | 7.76 | 1 (Sneak) | 1 |
| 4 | **WaterCannon** (`Pressure`) | `0/6` | 1370 | **104.9** | 102.8 | **109.2** | 59.1 | 7.66 | 1 (Sneak) | **0** |
| 5 | **WaterCannon** (`Flood`) | `6/0` | 1370 | **99.3** | 114.8 | 66.7 | 50.0 | 7.25 | 1 (Sneak) | 3 |
| 6 | **HermitCrab** (`PropertyLadder`) | `6/0` | 1375 | **94.3** | 101.0 | 80.3 | 43.1 | 6.86 | **0** | 2 |
| 7 | **LightningTower** (`Overcharge`) | `0/6` | 1375 | **94.2** | 92.7 | **97.4** | 28.8 | 6.85 | 1 (Sneak) | 2 (`0` boss) |
| 8 | **LifeguardPost** (`BeachPatrol`) | `6/0` | 1370 | **93.1** | **126.7** | 22.6 | 0.0 | 6.80 | 4 (flyers, Sneak) | 2 |
| 9 | **Lighthouse** (`Lookout`) | `0/6` | 1375 | **87.8** | 108.3 | 44.8 | **60.8** | 6.39 | 1 (Sneak) | 6 |
| 10 | **GiantFan** (`Hurricane`) | `6/0` | 1365 | **86.9** | 102.2 | 54.8 | 60.7 | 6.37 | **0** | 3 |
| 11 | **Freezer** (`Blizzard`) | `6/0` | 1365 | 85.0 | 106.7 | 39.4 | **60.8** | 6.23 | 1 (Sneak) | 3 |
| 12 | **Lighthouse** (`Searchlight`) | `6/0` | 1375 | 84.1 | 106.2 | 37.6 | **60.8** | 6.11 | **0** | 6 |
| 13 | **HermitCrab** (`AlwaysMoving`) | `0/6` | 1375 | 77.8 | 86.4 | 59.6 | 0.0 | 5.66 | 3 (flyers) | 3 |
| 14 | **Signpost** (`RushHour`) | `0/6` | 1365 | 77.2 | 99.7 | 29.8 | 0.0 | 5.65 | 3 (flyers) | 6 |
| 15 | **ShirtCannon** (`TeamSpirit`) | `6/0` | 1370 | 74.6 | 109.4 | **1.3** | 12.6 | 5.44 | 12 (9 bosses, 3 heavy) | 7 |
| 16 | **Whirlpool** (`Plughole`) | `0/6` | 1370 | 73.0 | 98.1 | 20.2 | 39.4 | 5.33 | 1 (Sneak) | **0** |
| 17 | **Decoy** (`Stuntman`) | `0/6` | 1365 | 72.6 | 103.2 | 8.2 | 47.5 | 5.32 | **0** | **0** |
| 18 | **Decoy** (`Superstar`) | `6/0` | 1365 | 68.8 | 92.9 | 18.1 | 51.3 | 5.04 | **0** | **0** |
| 19 | **UrchinNursery** (`Pinch`) | `0/6` | 1365 | 68.4 | 84.1 | 35.4 | 0.0 | 5.01 | 3 (flyers) | 8 |
| 20 | **GiantFan** (`Tailwind`) | `0/6` | 1365 | 65.7 | 88.3 | 18.4 | **60.8** | 4.82 | 1 (Sneak) | 5 |
| 21 | **RampTower** (`Kickboxer`) | `0/6` | 1370 | 64.5 | 92.6 | 5.4 | 0.0 | 4.71 | 8 (flyers, 4 bosses, Sneak) | 7 |
| 22 | **Signpost** (`ScenicRoute`) | `6/0` | 1365 | 57.3 | 70.8 | 28.8 | 0.0 | 4.19 | 4 (flyers, Sneak) | 5 |
| 23 | **LifeguardPost** (`Rescue`) | `0/6` | 1370 | 52.5 | 70.5 | 14.8 | 0.0 | 3.83 | 4 (flyers, Sneak) | 6 |
| 24 | **Bank** (`Savings`) | `6/0` | 1370 | 50.6 | 66.1 | 18.0 | 0.0 | 3.69 | 5 (flyers, 2 bosses) | 6 |
| 25 | **ShirtCannon** (`StarSigning`) | `0/6` | 1370 | 44.0 | 63.8 | **2.5** | 5.0 | **3.21** | 9 (9 bosses) | 5 |
| 26 | **LightningTower** (`Storm`) | `6/0` | 1375 | 40.0 | 55.3 | **7.9** | 41.2 | **2.91** | **0** | 8 |
| 27 | **Bank** (`LoanShark`) | `0/6` | 1370 | **19.3** | 22.5 | 12.6 | 0.0 | **1.41** | 3 (flyers) | 7 |
| — | **RampTower** (`StuntShow`\*) | `6/0` | 1370 | 0.0\* | 0.0\* | 0.0\* | 0.0\* | 0.00\* | 31\* (harness-blocked) | 9 |
| — | **MaxVolume** (`BigTalk` / `Audiobook`) | `6/0`, `0/6` | 1370 | 0.0 | 0.0 | 0.0 | 0.0 | 0.00 | 31 (support aura) | 9 |

### C. Best value builds across All 31 Enemies (Top 10 by `DPS / 100 XP`, 75 checkpoint builds)

| Rank | Tower | Tier | XP | All-31 DPS | Reg-21 DPS | Boss-10 DPS | DPS / 100 XP | Zero-DPS |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | **Decoy** | `0/0` | 45 | 14.9 | 21.3 | 1.6 | **33.21** | 0 |
| 2 | **Decoy** | `0/3` | 215 | 62.6 | 91.3 | 2.3 | **29.13** | 0 |
| 3 | **ShirtCannon** | `0/0` | 50 | 14.2 | 20.8 | 0.3 | **28.37** | 12 |
| 4 | **HermitCrab** | `0/0` | 55 | 14.3 | 19.6 | 3.2 | **26.07** | 3 |
| 5 | **UrchinNursery** | `0/0` | 45 | 11.4 | 15.3 | 3.1 | **25.24** | 3 |
| 6 | **Decoy** | `3/0` | 215 | 51.3 | 73.6 | 4.4 | **23.86** | 0 |
| 7 | **Lighthouse** | `3/0` | 225 | 53.6 | 75.3 | 8.1 | **23.83** | 1 |
| 8 | **Whirlpool** | `3/0` | 220 | 50.9 | 70.7 | 9.5 | **23.15** | 4 |
| 9 | **UrchinNursery** | `3/0` | 215 | 49.3 | 66.4 | 13.4 | **22.91** | 3 |
| 10 | **Whirlpool** | `0/0` | 50 | 11.4 | 16.3 | 1.0 | **22.82** | 4 |

### D. Mid-game & Late-game Stage Checkpoints (`W16_MidBoss` & `W23_LateArmor`, Top 8 by damage)

| Rank | `W16_MidBoss` (75 s) | Damage | DPS | Kills | `dmg/XP` | `W23_LateArmor` (75 s) | Damage | DPS | Kills | `dmg/XP` |
|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | **Lighthouse `0/6`** | **15,472.5** | 207.7 | 227 | 11.25 | **Lighthouse `0/6`** | **206,333.6** | **3,626.2** | 603 | **150.06** |
| 2 | **UrchinNursery `6/0`** | 13,389.5 | 179.7 | 228 | 9.81 | **WaterCannon `6/0`** | 32,259.9 | 1,089.9 | 280 | 23.55 |
| 3 | **HermitCrab `6/0`** | 10,214.4 | 154.5 | 187 | 7.43 | **LifeguardPost `0/6`** | 26,782.2 | 423.1 | 249 | 19.55 |
| 4 | **LifeguardPost `0/6`** | 9,509.1 | 129.9 | 173 | 6.94 | **HermitCrab `0/6`** | 24,819.9 | 873.9 | 126 | 18.05 |
| 5 | **Decoy `6/0`** | 8,440.9 | 113.3 | 194 | 6.18 | **GiantFan `6/0`** | 18,213.3 | 589.4 | 156 | 13.34 |
| 6 | **WaterCannon `0/6`** | 6,710.8 | 157.2 | 81 | 4.90 | **Signpost `0/6`** | 16,703.7 | 592.3 | 88 | 12.24 |
| 7 | **HermitCrab `0/6`** | 5,904.9 | 116.2 | 97 | 4.29 | **RampTower `0/6`** | 13,062.8 | 453.6 | 95 | 9.54 |
| 8 | **LightningTower `0/6`** | 5,378.1 | 169.7 | 79 | 3.91 | **Decoy `0/6`** | 11,925.7 | 384.7 | 90 | 8.74 |

---

## What was tested and what wasn't

### Tested
- **3,780 solo harness runs at 120 FPS** on `Coast` (`Medium`, seed `1`, commit `45dff962`) via `python3 harness/every_tower_alone.py`:
  - All `15` Ready towers x all `15` builds (`0/0`, `1/0–6/0`, `0/1–0/6`, `6/2`, `2/6`) on unmodified Coast Waves 1–30 (`225` runs).
  - All `15` towers x `5` checkpoints (`0/0`, `3/0`, `6/0`, `0/3`, `0/6`) on Coast Wave 16 and Wave 23 (`150` runs).
  - All `15` towers x all `13` pure builds (`0/0`, `1/0–6/0`, `0/1–0/6`) against `8` core enemy archetypes (`Surfer`, `SurferNoodles`, `SurferKitchen`, `RubberSurfer`, `KiteSurfer`, `TowerBreaker`, `CrowdCarrier`, `SurfVan`), plus `6/2` and `2/6` on `SurferNoodles`, `SurferKitchen`, `RubberSurfer`, and `SurfVan` (`1,680` runs).
  - All `15` towers x `5` checkpoints against the remaining `23` enemy types (all `31` enemies in `data/enemies.csv` covered; `1,725` runs).
  - Zero crashes, zero stuck rounds, and `0.0` car damage across all 3,780 runs.
- **Seeded reproducer scenario on newest `next` (`d8ec6f49`, after PR #352 and PR #377):**
  - `python3 harness/harness.py run harness/scenarios/every-tower-alone-findings.txt` (`34` variants at `120 FPS`, `seed 1`), confirming every reported finding reproduces on `d8ec6f49`.
- **Standard data and harness checks on `d8ec6f49`:** `node sim/check-data.mjs`, `harness/scenarios/first-look.txt`, and `harness/scenarios/against-unreal.txt`.

### Not tested
- **Unreal Engine runtime:** All runs used the headless C++ harness (`harness/build/play`), not `UnrealEditor-Cmd` or packaged builds.
- **`RampTower` coconuts (`0/0`, `StuntShow 1/0–6/0`, `6/2`, `Kickboxer 0/1–0/2`):** Blocked in the harness by `harness/engine/Core.cpp:143` (`DoesPackageExist` returns `false`) + `Game/Source/WipeoutBuggy/KickerAct.cpp:372`; untested in Unreal.
- **Other 7 maps (`Redwater`, `Dam`, `Ship`, `Corn`, `Airport`, `Ski`, `Moon`) and `Easy`/`Hard` difficulties:** Only `Coast` (`Medium`) was measured; different road geometries or square-to-road distances (such as `< 14 m` for `Bank`'s `SnapReach`) will shift range-sensitive towers.
- **Multi-seed statistical sweeps across all 3,780 runs:** The full matrix ran with `seed 1` only; exact wave-cutoffs on close ties can shift by +/-1 wave across seeds.
- **Team play, synergies, support value, merged towers, and active car driving:** Pure support/economy paths (`MaxVolume`, `Bank / Savings`, `Signpost / ScenicRoute`, `LifeguardPost / Rescue`, `GiantFan / Tailwind`, `LightningTower / Storm` wet-synergy) are evaluated strictly alone here; their team-multiplier value is intentionally outside this solo benchmark.
- **Full all-pairs `225 x 31` (`6,975`-duel) expansion:** Intermediate tiers `1/0, 2/0, 4/0, 5/0, 0/1, 0/2, 0/4, 0/5` were tested on Real Waves and all 8 Core enemies, and checkpointed (`0/0, 3/0, 6/0, 0/3, 0/6`) on the remaining 23 enemies. Pass `--all-pairs` to `harness/every_tower_alone.py` to run the full 6,975-duel expansion.
