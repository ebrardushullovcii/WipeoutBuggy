# Harness missing-asset audit, fixes, and PR #387 / #389 re-check

**Findings and harness fixes by an agent, 25 December 2026.** Not decided by the owner; no game rules (`Game/Source/`) or balance tables (`data/*.csv`) were changed (`RampTower` was already fixed in `Game/Source/WipeoutBuggy/KickerAct.cpp` by PR #412 on `d7909de9` and was not touched).

Audit of every tower, merged tower, weapon, mini-evolution, super weapon, passive effect, thrown item, car & driver effect, boss, special enemy, and small surprise for anything that hits, slows, heals, spawns, or pays less (or not at all) in the headless harness because a model, clip, socket, picture, sound, or asset package is not loaded.

## How to run the checks again

- **Automated smoke check (CI-wired in `.github/workflows/build-check.yml`, 81 checks covering all 15 Ready towers + `RampTower` `0/0`/`4/0`/`0/3`, all 14 Ready merged towers, all 30 Ready base weapons, all 16 Ready super weapons, both Ready thrown items, and `SurfVan`/`BoardGiant` boss waves; fails on `0` damage or any `missing-asset:` error note):**
  ```bash
  python3 harness/smoke_check.py
  ```
- **Regenerate the 4 missing harness metadata JSONs from `art/*.blend` (Blender Python / `bpy`):**
  ```bash
  $BLENDER_PYTHON harness/art_meta.py
  ```
- **PR #387 and PR #389 re-checks on `d7909de9` (120 FPS, seed `1`):**
  ```bash
  python3 harness/harness.py run harness/scenarios/every-weapon-outliers.txt --fps 120 -n 1
  python3 harness/harness.py run harness/scenarios/every-tower-alone-findings.txt --fps 120 -n 1
  python3 harness/harness.py run harness/scenarios/ramp-tower-hits.txt
  ```
- **Commit measured:** `d7909de9` (branch `next`, includes PR #406 tower upgrade fixes, PR #408 `Goat` `WorksAfter`, PR #409 `Joyride`/`Synchronised Sharks`/`Wall of Sound` + test driver drifts/boosts, and PR #412 `RampTower` `KickerAct.cpp` fix) plus the harness-only fixes in this branch.
- **Frame rate:** `120` FPS for all PR #387/#389 re-checks (`60` FPS default for fast CI in `harness/smoke_check.py`).
- **Unreal Engine cross-check:** Not run on this VM (no Unreal Engine installation present); harness-only verification.

---

## 1. Complete audit: result-changing traps vs looks-only cases

### A. Result-changing missing-asset traps (FIXED in `harness/` — zero game code changed)

| # | Trap (harness gap) | Game code file & line | Gameplay result affected | Harness fix |
|---|---|---|---|---|
| **1** | **Missing `Content/Data/crowd.json` + `/Game/Art/Crowd/*_0` meshes** | `Crowd.cpp:233,240,351,420,1094`, `Bosses.cpp:14-228`, `BossMoves.cpp:123-562`, `FreshBosses.cpp:89-91,393,417`, `SpecialEnemies.cpp:81,97`, `MergedTowers.cpp:534`, `WhistlerAct.cpp:718,732` | **Severe:** `ACrowd::LoadClips()` returned early leaving only `Kinds[0]` (`Surfer`), and even with `crowd.json`, `Crowd.cpp:420` pruned every kind whose `Looks` array stayed empty because `/Game/Art/Crowd/*_0` returned false/null. Consequence: (a) `Crowd.cpp:1094` (`S.Kind != 0`) **disabled `MoveBoss()` completely for all 5 original bosses** (`SurfVan` never dropped surfers/rammed, `BoardGiant` never shielded/smashed, `KiteCaptain` never swooped/crashed, `SharkRider` never dived/popped, `SurferKing` never cast `BigWave`/drops/tantrums); (b) `BossMoves.cpp:123` cancelled `MoveSmash` on frame 1 when `ClipSeconds(Attack) == 0`; (c) **`SpecialEnemies.cpp:97` silently dropped ALL 9 special-job enemies** (`MelonDad`, `Builder`, `Lullaby`, `Beachcomber`, `BalloonSeller`, `Hitchhiker`, `WorriedMum`, `CrowdCarrier`, `Twins`) from every wave; (d) `Crowd.cpp:240` skipped the `Ways[]` table for 22 enemies/bosses (collapsing `Wide=8 -> 1`, `Stand=160..420 -> 0`, `Lands=0.13..1.53 s -> 0.4 s`); (e) `FreshBosses.cpp:89-91,393,417` lost `FreshKinds` timings and `ExcessBaggage` looks; (f) `MergedTowers.cpp:534` never staggered bosses and `WhistlerAct.cpp:718` fell back from `bOwn` boss wrestle. | Added `harness/art/crowd.json` (28 kinds, 1,533 clips, `looks` entries including 7 for `ExcessBaggage`, exact `towers` distances) via `harness/art_meta.py`, loaded in `harness/Stage.cpp`, plus `/Game/Art/Crowd/*_0` support in `harness/Assets.cpp`. |
| **2** | **Missing `Content/Data/wildlife.json`** | `WildArt.cpp:41`, `SmallSurprises.h:75,77`, `SmallSurprises.cpp:183,199,204` | **Result-changing:** All 6 original small surprises (`SmallCoast`: `LunchBreak`, `GullHeist`; `SmallRedwater`: `Mirage`, `TumbleweedDerby`; `SmallDam`: `SafetyInspection`, `PlugholeBurps`) have `UsesWild() = true, CanStandIn() = false`, so `bWild == false` caused `SmallSurprises.cpp:183` to **skip all 6 surprises 100% of the time** (no Lunch Break pauses, no Gull Heist XP steal/burst, no Mirage, no Tumbleweed Derby chest, no Safety Inspection `HardHat` damage reduction, no Plughole Burps). | Added `harness/art/wildlife.json` (21 pieces incl. `Beaver`, `Checklist`, `Whistle`, `Tumbleweed`, `Gopher`, `GoldenTumbleweed`, `ChestInside`, `StartNumber_01..12`) via `harness/art_meta.py` and loaded in `harness/Stage.cpp`. |
| **3** | **Missing `Content/Data/merged.json`** | `MergedArt.cpp:70`, `MergedTowers.cpp:216,471,602`, `MergedCrowds.cpp:35,189,429,614,628,643`, `MergedShows.cpp:154`, `MergedMax.cpp:48,74,75,312,335` | **Result-changing:** `FMergedArt::Has()` returned `false`, `Seconds()` returned `0`, `Spot()` returned `false`. Consequence: `SnowGlobe` & `FlumeOfDoom` skipped `PickRiders()` (instant-striking instead of holding & flinging 10/8 surfers), `CarWash` used a 15 m circle instead of its gate width for car boost refills, `Frankenfridge` skipped snowman walker holds, `FreeSamples` skipped cone/licker holds, `MergedTowers.cpp:471` clamped attack lock to `HitSecond + 0.5 s` instead of clip length, and `GoWithTheFlow`/`GoodCoachBadCoach` lacked `FlowPool`, `CoachArrows`, `Score_6..10`, and `GU_Lid` spots. | Added `harness/art/merged.json` (20 models, 33 spot sets, stripped clip names matching `bake_merged.py`) via `harness/art_meta.py` and loaded in `harness/Stage.cpp`. |
| **4** | **Missing `Content/Data/items.json`** | `Items.cpp:44,123,127`, `ItemArt.cpp:46,93,133` | **Result-changing:** `Seconds("Board_Out")` defaulted to `1.0 s` instead of `0.233 s` (8 frames), adding `+0.38 s` delay to quick-dropped (`bDrop = true`) `Grandpa`/`Goat` throws, and omitting per-car `Springboard` positions (`places.json`) and `Item_Spot`. | Added `harness/art/items.json` (`Goat`, `Grandpa`, `Springboard` incl. `Board_Out` 8 frames, `Board_Bend` 24 frames, `Item_Spot`, 11 car mounts) via `harness/art_meta.py` and loaded in `harness/Stage.cpp`. |
| **5** | **`FPackageName::DoesPackageExist` always returned `false`** | `harness/engine/Core.cpp:143`, `TowerActor.cpp:200`, `TowerAct.cpp:208`, `CarModels.cpp:130`, `Profile.cpp:122,251`, `MapActors.cpp:59` *(and `KickerAct.cpp:335,371` prior to PR #412)* | **Result-changing:** (a) Bypassed `harness/Assets.cpp:6-28` (`Bump()`), disabling **all 15 towers' solid car-collision hulls and `RampTower`'s drivable ramp triangles** and making `FTowerAct::Copy()` return `nullptr` (the trap that broke `RampTower` coconuts/stunts prior to PR #412); (b) `FCarModel::Ready()` returned empty `{}`; (c) `UProfile::InGame("Driver", ...)` reset saved drivers to `NanaNitro` and skipped `WelcomeDriver`; (d) `ADriveMap::Exists()` returned `false` for all maps. | Delegated `FPackageName::DoesPackageExist` in `harness/engine/Core.cpp` to `HasAsset_()` in `harness/Assets.cpp` for `/Game/Art/Towers/*` (excluding `Bases/`), `/Game/Art/Crowd/*_0`, `/Game/Maps/*`, `/Game/Art/Driver/Driver`, `/Game/Art/Drivers/*/Driver`, `/Game/Art/Buggy/Body`, `/Game/Art/Cars/*/Body`. |

### B. Runtime error reporting added in the harness (never silently do nothing again)

- **`harness/Stage.cpp` (`FStage::Wake`):** Fails immediately (`HarnessFail`) if any of the 8 required `harness/art/*.json` metadata files (`tower_parts.json`, `tower_moves.json`, `props.json`, `weapon_places.json`, `crowd.json`, `wildlife.json`, `merged.json`, `items.json`) cannot be read.
- **`harness/Rounds.cpp` + `harness/Makefile` (`--wrap` + `CheckAssets` + `Watch`):** Reports a `missing-asset:` error note (and prints `HARNESS ERROR:` to `stderr`) whenever:
  1. `FTowerAct::Copy(Part)` returns `nullptr` (catches any future `RampTower`-style missing tower mesh),
  2. `FTowerAct::Spot(Name)` is called for a missing piece,
  3. `FMergedArt::Seconds(Model, Clip)` returns `0` for an unloaded model,
  4. `FMergedArt::Spot(Model, Name, Clip, ...)` returns `false` for a missing socket,
  5. `FPropArt::Seconds` or `FPropArt::Spot` is called for an unloaded piece,
  6. Any spawned boss has `S.Kind == 0` or `ClipSeconds(S, ESurferClip::Attack) <= 0` (`MoveBoss` / `MoveSmash` broken),
  7. Any metadata table (`crowd.json` `Kinds`, `props.json`, `items.json`, `wildlife.json`, `merged.json`) or standing tower's meshes fail to load.
- **`.github/workflows/build-check.yml`:** Fails CI if `first-look.txt`, `against-unreal.txt`, or `harness/smoke_check.py` emits any `missing-asset:` error note, or if any of the 81 Ready towers/merged/weapons/supers/items/bosses deals `0` damage.

### C. Verified looks-only cases (NOT result-changing — left untouched)

- **All 30 base weapons, 30 mini-evolutions, 16 super weapons, 20 passive effects (`props.json` + `weapon_places.json`):** `harness/art/props.json` (585 pieces) and `weapon_places.json` were already shipped and loaded in `harness/Stage.cpp`. Zero weapon/effect missing-asset damage bugs exist.
- **`Decoy` (`PhonyAct.cpp:647,680,871,872`):** Guards `if (TomatoMesh/SplatMesh/XMarkMesh/XShadowMesh)`; deals full damage regardless.
- **`LifeguardPost` (`WhistlerAct.cpp:348,824`):** `Fly()` deals damage before `if (!G.Mesh) return;`.
- **`Whirlpool` (`GurgleAct.cpp:247,517`):** `DrawGeysers()` only draws `G.Mesh`.
- **`Lighthouse` (`GlareAct.cpp:82,85,457`):** `Copy()` only draws beam/disc visuals.
- **`Bank` (`ClamAct.cpp:237`):** `VisibleTopZ()` only positions the floating coupon visual.
- **`Lawnmower` (`NewCarTricks.cpp:35,236`):** `Tie()` (`B.bTied`) only changes the surfer animation clip; bale damage, compost healing, and knockdown work identically.
- **`FxField.cpp:203-214`:** `Throw(FFxShot)` fires its `Land` callback purely on `S.Time >= S.Flight`.
- **`BuggyPawn.cpp` (`Driver` skeletal mesh, `Surfboard`, `Wheels`), `NewCarLooks.cpp`, `TruckLooks.cpp`, `TankActor.cpp`, `CarEffects.cpp`, `SpecialStunts.cpp:233,382,452`, `SoundBoard.cpp`, `SmallCorn.cpp:191` (`UFO`), `SmallSki.cpp:357` (`Chair_float` falls back to `bOwn`), `MoonTrick.cpp:216` (`Lever_arm`), `AirportTrick.cpp:397` (`Flight_9` falls back to `Slabs()`), `DamFinale.cpp`, `FinaleWave.cpp`, `CornField.cpp`, `MovingWater.cpp`, `Finds.cpp:187`, `SmallCoast.cpp:346` (`Nest_Col` straw collider only), `CarTricksMore.cpp:468`, `TowerBase.cpp:27` (plinth bases), `RaceDirector.cpp:1245` (already stubbed in `Stage.cpp:38`):** All verified looks-only (or have gameplay-equivalent fallbacks).

---

## 2. Per-finding verdict on PR #387 (`every-weapon-and-item.md`) and PR #389 (`every-tower-alone.md`)

### A. PR #387 (`docs/findings/every-weapon-and-item.md`)

| PR #387 Finding | Verdict: Game code/data vs Measurement trap | Notes |
|---|---|---|
| **Executive summary: `0/159` win alone** | **Game balance** *(boss-wave totals & caps affected by `crowd.json`/`wildlife.json`)* | None win alone on `d7909de9` either, though Wave 10+ boss/special-enemy pressure (`SurfVan`, `BoardGiant`, `MelonDad`, `LunchBreak`/`GullHeist`) changes exact wave numbers. |
| **Finding 1: 11 of 30 mini-evolutions regress vs L5** (`UFO -> Joyride`, `LoudSpeakers -> Wall of Sound`, `SharkPack -> Synchronised Sharks`, `HarpoonChain -> Gift Wrap`, `BoomerangSurfboard`, `RoofTower`, `SawWheels`, `SeagullSwarm`, `GiantOctopus`, etc.) | **100% Real game code/data** *(NOT a missing-asset trap)* | `props.json` was already loaded. Three were since patched in PR #409 (`Joyride`, `Wall of Sound`, `Synchronised Sharks`); see rerun table below (`Wall of Sound` now ties L5; `Joyride` still trails on seed 1). |
| **Finding 2: `FireTrail`, `LightningLink`, `TornadoDrift` dead/near-dead solo** | **Game code + test-driver behavior** *(NOT a missing-asset trap)* | `LightningLink` needing towers is a real game rule (`WeaponLightningLink.cpp:156`). `FireTrail` and `TornadoDrift` were depressed because the test driver rarely boosted/drifted — fixed in PR #409 (`FireTrail` jumped `88 -> 2,886` own dmg, Wave `3.75 -> 6`; `TornadoDrift` jumped `1,226 -> 8,565` own dmg, Wave `5 -> 8`). |
| **Finding 3: 8 of 16 Super Weapons trail a single unmerged parent** (`GhostArmy`, `StormGrid` no towers, `AlienAbduction`, `DriveIn`, `CrabBombers`, `DanceFloor`, `FlamingoBlender`, `SlipAndSlide`) | **Real game code/data** *(high-wave boss interactions affected by `crowd.json`)* | Not a missing-asset bug in weapons, though with `crowd.json` + PR #409 driver changes on `d7909de9`, `GhostArmy` (`72.4k`, W13) now beats `RoofTower L5` (`66.0k`, W13), while `DriveIn` (`64.4k`, W13) still trails `PopcornCannon Evo` (`91.0k`, W14). |
| **Finding 4: `GiantMode` dominates passive effects; half add ~0 solo waves** | **100% Real game code/data** *(NOT a missing-asset trap)* | Purely `data/effects.csv` and `CarEffects.cpp`/`Loadout.cpp` math. |
| **Finding 5: `Goat` outperforms `Grandpa` (`1,040` vs `418` item dmg)** | **Partially affected by `items.json` trap** (+ PR #408 `Goat` fix) | Missing `items.json` delayed quick-dropped throws by `+0.38 s` (`Board_Out` `1.0 s` vs `0.233 s`). On `d7909de9` with `items.json` + PR #408, `Grandpa_WithStart` rose `418 -> 791.3` item dmg (`Goat_WithStart`: `895.9` item dmg, both Wave 6 on seed 1). |

### B. PR #389 (`docs/findings/every-tower-alone.md`)

| PR #389 Finding | Verdict: Game code/data vs Measurement trap | Notes |
|---|---|---|
| **`RampTower` (`0/0`, `1/0–6/0`, `6/2`, `0/1–0/2`) `0.0 DPS`** | **100% Harness measurement trap** (`Core.cpp:143` + `KickerAct.cpp:372`, fixed in PR #412) | PR #389 already flagged it as harness-only. On `d7909de9`, `RampTower 6/0` reaches **Wave 7** (`9,454` dmg, hits flyers `75/108 KiteSurfer` and bosses) and `6/2` reaches **Wave 9** (`14,147` dmg). |
| **Finding 1: `Decoy` unrescaled `HitBack` AoE & `0/3 -> 0/6` regression** | **`HitBack` AoE = 100% real game code/data**; **`0/3 -> 0/6` Real-Wave order affected by `crowd.json`/`wildlife.json`** | `Decoy 0/0` (`2,541` dmg, W5) and `Decoy 0/2` vs `KiteSurfer` (`106/108` kills) remain 100% real. On Real Waves with `crowd.json` + `wildlife.json`, `0/3` fell to W10 (`24,616`) while `0/6` reached W11 (`26,471`) — `0/3` is still 6× the XP efficiency (`114.5` vs `19.4 dmg/XP`). |
| **Finding 2: `Lighthouse 0/6` beats `6/0` everywhere; `0/6 -> 2/6` collapses `-99.9%`** | **100% Real game code/data** *(NOT a missing-asset trap)* | Confirmed on `d7909de9`: `W23` `0/6` = `293,840` vs `6/0` = `38,894` (`7.6×`); Real Waves `0/6` = `40,102` (W11) -> `2/6` = `44.1` (W1, `-99.9%`). |
| **Finding 3: `LifeguardPost 1/0` & `ShirtCannon 4/0` `SurferKitchen` exploits** | **100% Real game code/data** *(NOT a missing-asset trap)* | Confirmed identically on `d7909de9`: `LifeguardPost 1/0` = `20,417` (`12` kills), `ShirtCannon 4/0` = `39,123` (`23` kills) vs `WaterCannon 4/0` = `2,480` (`0` kills). |
| **Finding 4: `Bank / LoanShark` worst combat path; `14 m` `SnapReach` misses Road 1 bosses** | **100% Real game code/data** *(NOT a missing-asset trap)* | Confirmed on `d7909de9`: `Bank 0/6` dies W1 (`171` dmg), `Bank 0/6` vs `6/0` on `SurferKitchen` = `1,514` vs `5,400`. |
| **Finding 5: Severe upgrade regressions (`WaterCannon 0/6`, `ShirtCannon 6/0`, `HermitCrab 0/6 & 6/0`, `Signpost 6/0`, `LifeguardPost 5/0`, `MaxVolume 0/6`)** | **Real game code/data** *(except `LifeguardPost 4/0 -> 5/0` Real-Wave timing changed under `crowd.json`)* | All 5 code bugs fixed in PR #406 pass cleanly on `d7909de9`. With `crowd.json` active, `LifeguardPost 4/0 -> 5/0` flipped from `1,287 -> 422` to `391 (W2) -> 1,338 (W3)` (no longer a regression on Coast seed 1). `MaxVolume 0/6` `TapeDamage 0.75 -> 0.65` in `data/tower_stats.csv` remains a static data bug. |
| **Finding 6: `LightningTower 0/6` `BatteryPerSecond = 3500` vs weak `Storm 6/0`** | **100% Real game code/data** *(NOT a missing-asset trap)* | Confirmed on `d7909de9`: `0/6` still kills `4/4 BoardGiant` (`5,120` dmg, `0 KO`); `6/0` dies W7 (`8,156`, `1 KO`) vs `6/2` W9 (`18,612`, `0 KO`). |
| **Finding 7: Cross-path `Path A -> Path B` jackpots & dead `+80 XP` tiers** | **100% Real game code/data** *(NOT a missing-asset trap)* | Confirmed on `d7909de9`: `Whirlpool 0/6 -> 2/6` `12,196 -> 34,507`; `ShirtCannon 0/6 -> 2/6` `13,608 -> 13,608` (`+0.0%`). |
| **Finding 8: Blind spots (flyers, solo bosses, `Sneak`, `BoardGiant` KOs)** | **Flyers/`Sneak`/`ShirtCannon` = real code**; **Solo boss metrics (`SurfVan`, `BoardGiant`, `LifeguardPost` wrestle) = AFFECTED by `crowd.json` trap** | With real `MoveBoss()`: `ShirtCannon 0/6` vs `SurfVan` jumped **`0 -> 877` dmg (`24` kills)** via dropped crew; `WaterCannon 0/6` vs `SurfVan` jumped `4 -> 52` kills; `UrchinNursery 6/0` vs `BoardGiant` dropped from `4/4 (0 KO)` to **`3/4 (1 KO, 3,923 dmg)`**! |

---

## 3. Rerun deltas on `d7909de9` (with PR #412, PR #409, PR #408, PR #406 & all harness fixes)

All runs at **120 FPS**, `Coast` `Medium`, seed `1`, **0 missing-asset notes**.

### A. PR #387 (`every-weapon-outliers.txt` + top supers) — Before (`d84fe0af`, 8-seed mean) vs After (`d7909de9`, seed 1 + harness fixes)

| Variant | PR #387 (`d84fe0af`) | `d7909de9` + fixes (seed 1) | What changed & why |
|---|---:|---:|---|
| `FireTrail_L5` | W3.75, `88` own dmg | **W6, `2,886` own (`3,881` tot)** | **+32.8× own dmg** (PR #409 test driver boosts) |
| `TornadoDrift_L5` | W5.00, `1,226` own dmg | **W8, `8,565` own (`10,196` tot)** | **+7.0× own dmg** (PR #409 test driver drifts) |
| `LoudSpeakers_L5` / `Evo` | W13.25 (`109k`) / W11.75 (`43k`) | **W11 (`35.9k` own) / W11 (`28.9k` own)** | PR #409 fixed `Wall of Sound` (now ties L5 wave); `crowd.json` special enemies + real `SurfVan` lowered L5 ceiling |
| `SharkPack_L5` / `Evo` | W11.12 (`36.4k`) / W9.62 (`17.8k`) | **W11 (`25.6k` own) / W10 (`19.5k` own)** | PR #409 narrowed gap (`-51% -> -24%` own dmg), still `-1` wave on seed 1 |
| `UFO_L5` / `Evo` (`Joyride`) | W14.12 (`89.7k`) / W9.62 (`17.5k`) | **W14 (`73.2k` own) / W9 (`11.7k` own)** | Still a severe regression on seed 1 despite PR #409 |
| `RoofTower_L5` vs `GhostArmy` | W14.12 (`90.7k`) vs W11.88 (`45.4k`) | **W13 (`59.4k` own) vs W13 (`63.2k` own)** | **Flipped:** `GhostArmy` now beats `RoofTower L5` on seed 1 |
| `PopcornCannon_Evo` vs `DriveIn` | W15.12 (`148k`) vs W14.62 (`103k`) | **W14 (`86.9k` own) vs W13 (`61.4k` own)** | `PopcornCannon Evo` still beats `DriveIn` |
| `Sharknado_Super` | W21.88 (`921k` own) | **W22 (`1,008k` own, `7,088` kills)** | `MelonDad` (`15%` of tank dmg!) now spawns via `crowd.json` |
| `Tsunami_Super` | W18.88 (`3.38M`, range 16–30) | **W24 (`1.93M` own, `9,060` kills)** | `MelonDad` (`28%`) & `SurfVan` (`12%`) now active on late waves |
| `Kraken` / `MeteorShower` / `FireBrigade` | W17.9 / W16.4 / W16.3 | **W16 (`150k`) / W16 (`128k`) / W15 (`106k`)** | Consistent under real `MoveBoss()` & special-job enemies |
| `Grandpa_WithStart` / `Goat_WithStart` | W5.88 (`418` item) / W6.38 (`1,040` item) | **W6 (`791.3` item) / W6 (`895.9` item)** | `items.json` (`Board_Out` `0.233 s`) nearly doubled `Grandpa` item dmg; PR #408 updated `Goat` |

### B. PR #389 (`every-tower-alone-findings.txt` + `RampTower` & Bosses) — Before (`45dff962`) vs After (`d7909de9`, seed 1 + harness fixes)

| Variant | PR #389 (`45dff962`) | `d7909de9` + fixes (seed 1) | What changed & why |
|---|---:|---:|---|
| **`RampTower 0/0` (Real)** | W1, `0.0` dmg (blocked) | **W1, `195.8` dmg (`26` kills)** | PR #412 fixed coconuts; beats `WaterCannon 0/0` (`142.3`) |
| **`RampTower 3/0` / `4/0` / `6/0` / `6/2` (Real)** | `0.0` dmg (blocked) | **W4 (`1,755`) / W5 (`3,188`) / W7 (`9,454`) / W9 (`14,147`)** | Full `StuntShow` path now active; `6/0` hits `75/108 KiteSurfer` & `2/4 BoardGiant` |
| **`RampTower 0/6` / `2/6` (Real)** | W9 (`19,252`) / W9 (`19,252`) | **W9 (`19,299`) / W9 (`18,456`)** | `Kickboxer` unaffected; still stronger than `6/0` on Real Waves |
| **`UrchinNursery 6/0` vs `BoardGiant`** | `5,120` dmg, `4/4` kills, **`0 KO`** | **`3,923` dmg, `3/4` kills, `1 KO`** | Real `BoardGiant` `MoveSmash` + shield via `crowd.json` now knocks it out |
| **`WaterCannon 0/6` / `Freezer 0/6` / `Lightning 0/6` vs `BoardGiant`** | `5,120`, `4/4`, `0 KO` | **`5,120`, `4/4`, `0 KO`** | Still the only 3 builds to zero-KO all 4 `BoardGiant`s |
| **`ShirtCannon 0/6` vs `SurfVan`** | **`0.0` dmg, `0` kills** | **`877.0` dmg, `24` kills** | Real `SurfVan` `MoveBoss()` opens doors and drops surfers |
| **`WaterCannon 0/6` / `LifeguardPost 6/0` vs `SurfVan`** | `4` kills / `0` crew | **`52` kills (`2,702`) / `17` kills (`881`)** | Real `SurfVan` drops surfer crews |
| **`Decoy 0/3` vs `0/6` (Real)** | W11 (`31,870`) > W10 (`25,392`) | **W10 (`24,616`) < W11 (`26,471`)** | `crowd.json` + `wildlife.json` flipped W10/11 outcome (`0/3` still 6× XP value) |
| **`LifeguardPost 4/0` vs `5/0` (Real)** | W3 (`1,287`) > W2 (`422`) | **W2 (`391`) < W3 (`1,338`)** | No longer a regression with `crowd.json` |
| **`WaterCannon 0/5 -> 0/6` (`RubberSurfer`)** | `2,461 -> 967` (`-60.7%`) | **`2,543 -> 4,738` (`+86.3%`, `1 -> 26` kills)** | Fixed in PR #406 |
| **`ShirtCannon 5/0 -> 6/0` (Real)** | W5 (`2,770`) -> W1 (`214`) | **W6 (`4,320`) -> W6 (`4,507`, `0 KO`)** | Fixed in PR #406 |
| **`HermitCrab 0/5 -> 0/6` (Real)** | W10 (`19,996`) -> W8 (`12,683`) | **W10 (`21,092`) -> W10 (`22,686`)** | Fixed in PR #406 |
| **`Signpost 5/0 -> 6/0` (Real)** | W3 (`1,008`) -> W3 (`441`) | **W2 (`435`) -> W5 (`2,283`, `+425%`)** | Fixed in PR #406 |
| **`Lighthouse 0/6` vs `6/0` (`W23`) & `0/6 -> 2/6` (Real)** | `206k` vs `5.7k`; W11 (`39.5k`) -> W1 (`44`) | **`293.8k` vs `38.9k` (`7.6×`); W11 (`40.1k`) -> W1 (`44.1`)** | Still real game code/data (left for owner decision) |

---

## 4. What was tested and what was not

- **Tested:**
  - `python3 harness/harness.py build` (clean build on `d7909de9` + harness changes).
  - `node sim/check-data.mjs` (0 errors).
  - `python3 harness/harness.py saves` (37 passed, 0 failed).
  - `python3 harness/smoke_check.py` (81/81 passed with 0 missing-asset notes: all 15 Ready towers + `RampTower 0/0`, `4/0`, `0/3`, all 14 Ready merged towers, all 30 Ready base weapons, all 16 Ready super weapons, both Ready thrown items, `SurfVan` W10, `BoardGiant` W15).
  - `harness/scenarios/first-look.txt`, `against-unreal.txt`, `ramp-tower-hits.txt`, `every-weapon-outliers.txt`, `every-tower-alone-findings.txt`, and targeted `RampTower` + Bosses + top supers runs at 120 FPS (all 0 missing-asset notes).
- **Not tested:**
  - Unreal Engine Editor / packaged Windows build (no Unreal installation on this Linux VM; owner's PC performs the Unreal cross-check).
  - Full 3,780-run `every_tower_alone.py` or 1,272-run `weapon_item_bench.py` matrices (targeted reproducers and boss/`RampTower` suites were run to conserve machine time).

## The files in `harness/art` are the game's own now

`crowd.json`, `wildlife.json`, `merged.json`, `items.json` and `props.json` are copies of what the import on the PC writes into `Game/Content/Data`, only without line breaks (25 December 2026).

The copies `art_meta.py` made from the Blender files had every kind of surfer and all ten bosses right to the frame. These things were off against the game:

- **`crowd.json`:** 218 clips had another length, 131 didn't loop although they should, and 437 were missing. Most are how a surfer reacts to a weapon. The twins' attack took 46 frames instead of 61, and their wipeout was missing.
- **`merged.json`:** the riders' places while a tower idles or is knocked out were missing.
- **`props.json`:** 24 newer pieces were missing. The lengths of the others were right.

**When art changes,** copy the five files again from a PC that has imported it. `art_meta.py` is only the way out when nobody can.
