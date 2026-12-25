# Upgrade Cards vs Measured Reality (Every Level)

Findings report (no `data/` numbers, texts, or gameplay code changed), measured on `next` (baseline `b0ebfdd3`, delta-verified on `11111322` after PR #372 / PR #406 / PR #412, 2026-12-25).

This report compares **every upgrade card** shown to the player across **20 passive effects** (L1–L3), **30 Ready base weapons** (L1→L5 + mini-evolution), **15 Ready towers** (both 6-tier paths + `TowerLooks.inl` 3-bar meters), and **7 Ready cars** (4 garage parts × L1–L10, plus static formula check of the 8 `Ready = False` cars) against **real C++ harness measurements** in the same build (`harness/build/play`, Coast / Ski / Moon at 120 FPS, seed 1) and exact C++ formula inspection.

**Code-bug check summary:** Core stat aggregation and damage pipelines (`FLoadout::AddUp`, `AArsenal::MakeShot`, `AArsenal::Boosted`, `AArsenal::Wound`, `FCarEffects`, `FGameData::TowerStats`, `FGameData::Car`, `FCarInfo::Drive`) apply bonuses once at the intended level — no double-applied or wrong-level bonus bugs were found in the upgrade pipeline itself. The real discrepancies below are **text-vs-data**, **data-vs-cap/clamp**, **UI chip/meter mismatches**, or **weapon-specific ignored stats** (reported only; PR #372 already fixed `FasterFiring` on `InflatableFlamingo`, `FireTrail`, and `SunscreenSlick`, while `InflatableFlamingo`'s per-level `Interval` remains ignored on `11111322`).

---

## 1. Worst Discrepancies First

| # | Category | Entry / Level | What the card says | What happens (measured / code) | How far off | Looks like mistake in | Proof (file:line / scenario) |
|---|---|---|---|---|---|---|---|
| 1 | Weapon + UI chip | `InflatableFlamingo` L1→L2 & L3→L4 | L1→L2: `"Pecks faster"` (`Damage +500%`); L3→L4 chip: **`Speed +57%`**, `"Sharper beaks"` (`Interval 0.69→0.44 s`) | `MoveBirds()` (`ArsenalWeapons.cpp:1150`, even after PR #372) scales orbit speed by `RateNow()` (`FasterFiring`), **never by `W.L->Interval`**. On `11111322`, `InflatableFlamingo 4` with `Interval = 0.44` vs `4.4` (10× slower) deals **identical `489.0` dmg** (`0%` speed gain across levels). Worse: `Reach` growing `7→15.6 m` widens the inner deadzone so a `BoardGiant` 7 m away takes **`0` dmg at L4/L5** (`1064.4` at L2/L3). | Per-level speed gain **`0%` vs `+57%` chip** (and `0%` vs `"Pecks faster"`); `-100%` inside inner ring | **Code + Data** (`MoveBirds` ignores `W.L->Interval`; `weapon_levels.csv` shrinks `Interval`) | `ArsenalWeapons.cpp:1150-1155`, `LootScreen.cpp:66`; `upgrade-cards.txt` (`flamingo_l4_int044`/`int440`, `flamingo_giant_l3`/`l4`) |
| 2 | Tower | `MaxVolume / Audiobook` T5→T6 (`Live on Air`) | `"Drive past and every tower on the map hears him"` (T6 upgrade) | Upgrading T5 (`0/5`) → T6 (`0/6`) **lowers `TapeDamage` from `0.75` to `0.65` (`-13.3%`)**. With `WaterCannon 0/0` on square 11 + `MaxVolume` on square 10 (26 s), tower damage **drops `358.2 → 337.8` (`-5.7%`)** (both idle Podcast and with car beside Max). | **`-13.3%` stat regression** (`-5.7%` measured ally DPS) | **Data** (`data/tower_stats.csv` `MaxVolume_Audiobook_6_TapeDamage = 0.65` < T5 `0.75`) | `data/tower_stats.csv`, `MaxAct.cpp:441`; `upgrade-cards.txt` (`max_ab_t5`/`t6`) |
| 3 | Tower | `LifeguardPost / Rescue` T4 (`Life jackets`) | `"Nearby towers take half the damage"` (`-50%`) | `tower_stats.csv` sets `AllyDamageTaken = 0.65` (**`-35%`**, not `-50%`). Under 10 `TowerBreaker` on Coast (10 s), `WaterCannon 0/0` (110 max HP) ends at `106.58` HP (`3.42` net HP lost) with `0.65` vs `107.51` HP (`2.49` lost) with `0.50`. | **15 pp off** (`-35%` vs `-50%`; takes **30% more** damage than promised) | **Text or Data** (decide whether card says "about a third less" or stat becomes `0.50`) | `WhistlerAct.cpp:114`, `TowerActor.cpp:825`; `upgrade-cards.txt` (`lifeguard_t4_default`/`half`) |
| 4 | Weapon | `BlackHoleDrain` L2→L5 (esp. L3→L4 `"Pulls harder"`) | L3→L4: `"Pulls harder"`, chip `Speed +20%` (`Slow 0.60→0.65`, `Interval 6.6→5.5 s`, `Radius 6.0→7.1 m`); L4→L5 `Slow 0.65→0.70` | `Crowd::Chill` silently clamps `Slow` at `rules.MostSlow = 0.55` (`0%` slow gain at L3/L4/L5). Worse: at L4, `Interval 5.5 s` overlaps previous drain life + closing while `O.W.Radius + W.Radius = 14.2 m` rejects overlapping placements, **dropping real damage `2543 → 2170` (`-14.7%`) on `SurferNoodles` and `198.0 → 182.0` (`-8.1%`) on `BoardGiant`**. | **`0%` slow gain** above L2; **`-8.1%` to `-14.7%` damage drop** at L4 | **Data + Code** (`Slow > 0.55` exceeds `MostSlow`; `WeaponBlackHoleDrain.cpp:88` overlap rejection) | `WeaponBlackHoleDrain.cpp:86-93`, `Crowd.cpp`; `upgrade-cards.txt` (`drain_l3`/`l4`) |
| 5 | Passive effect | `LongerLasting` L1/L2/L3 | `"Sharks ducks trails and tornadoes stay longer"`, chip `Time +30% / +30% / +40%` | Only trails/pools/tornadoes (`LongerLastingStat = Seconds * 1`) gain duration (`BlackHoleDrain`: `518→1150→1339→1798`, `+247%` at L3). **`SharkPack`** maps to `Damage * 0.35` (`99.0→109.4→119.8→133.6`, `+34.9%` dmg, **`0%` time**). **`RubberDuckArmy`** maps to `Reach * 0.4` (`3773→2693` `-28.6%` at L1 due to longer march). **13 Ready base weapons** map to `None * 0` (`PersonalWave`: `273.6` at L0..L3, **`+0.0%`**). | **`0%` duration** on Sharks, Ducks, and 13 other weapons; Ducks lost `-28.6%` DPS at L1 | **Text** (card names Sharks & Ducks as staying longer when table deliberately redirects them) | `Arsenal.cpp:663-669`, `data/weapons.csv`; `upgrade-cards.txt` (`longer_wave_l0`/`l3`, `longer_sharks_l0`/`l3`) |
| 6 | Car / Garage | Tires L2 (`LostLuggage`, `RunawayPiano`, `FlyingSaucer`, + `Ready=False` `Motorcycle` L2/L5, `Dragster` L2) & `PopcornHarvester` L2/L5/L7 | `"X% faster on sand with Y% more grip. Mud and water too"` | `FCarInfo::Drive()` clamps `S->TopSpeed = max(1 - (1 - Base)*Slow, 0.5)`. For `LostLuggage` (`Slow 3.2→2.35`), Mud and Water stay pinned at **`0.50` (`+0.0%`)** at L2; for `RunawayPiano` & `FlyingSaucer`, Mud stays **`0.50` (`+0.0%`)** at L2. For `PopcornHarvester`, `CarsHome.cpp:70` already floors Mud at `0.96` at L0, so **Mud gets `+0.0%` at L2, L5, and L7**. | **`+0.0%` on Mud** (and Water on `LostLuggage`/`Dragster`/`Motorcycle`) despite card promise | **Data / Clamp** (see quantified proposal in PR #410) | `GameData.cpp:394-399`, `CarsHome.cpp:70`, `data/garage_upgrades.csv` |
| 7 | Car / Garage UI | Armor L10 maxed card (`MenuPrep.cpp:109`) | `"Fully upgraded: damage taken"` | Armor garage upgrades (`garage_stats.csv`) change `Health`, `RamDamage`, `RamSlowdown`, `RepairTime`, and `RamDamageTaken` — they **never reduce general surfer damage taken** (only ram self-damage). | Misstates what all 10 Armor levels upgraded | **Text** (`MenuPrep.cpp:109` `PartCards[0].Finished`) | `MenuPrep.cpp:109`, `data/garage_stats.csv` |
| 8 | Passive effect | `FasterFiring` L1/L2/L3 on non-interval triggers & step chips | `"Weapons go off more often"`, chip `Speed +18% / +20% / +22%` | Clean **`+18.3% / +38.3% / +60.0%`** on `SquirtGun 1` vs `BoardGiant` (`192.0→227.2→265.6→307.2`). PR #372 (`0b322515`) fixed `FasterFiring` on `InflatableFlamingo`, `FireTrail`, and `SunscreenSlick`; it still has **`0%` effect** on trigger-gated `MeteorLanding` (`Trigger=Landing`) and `TornadoDrift` (`Trigger=Drift`). Chip shows additive percentage points (`+20% / +22%`) instead of relative step speedup (`+16.9% / +15.9%`). | **`0%`** on `MeteorLanding`/`TornadoDrift`; step chips overstate L2/L3 ratio by `3.1 / 6.1 pp` | **UI chip convention** (additive pp) + trigger-gated weapons | `Arsenal.cpp:687,934-938`, `LootScreen.cpp:45` |
| 9 | Tower | `Bank / LoanShark` T6 (`Hostile Takeover`) | `"Every 15 seconds he takes a tenth of the strongest enemy"` (`10%`) | Normal enemies take `TakeShare = 0.10` (`10%`), but **bosses take `TakeBossShare = 0.03` (`3%`)** — 3.3× less than a tenth (`ClamAct.cpp:151`). Measured on `BoardGiant` (1064.4 HP): T5 `298.6` → T6 `556.9` (includes `+70%` shark dmg + `31.9` Takeover proc, not `106.4`). | **3.3× less vs bosses** (`3%` vs `10%`) | **Text** (should add "less on bosses") | `ClamAct.cpp:151`, `data/tower_stats.csv` |
| 10 | Tower | `Bank / Savings` T6 (`Dividend Day`) | `"After each wave the least upgraded tower gets its next upgrade for free"` | `tower_stats.csv` sets `DividendMost = 400.0` (`ClamAct.cpp:296`), silently skipping any tower whose next upgrade costs `> 400 XP` (all T5/T6 upgrades). | Unmentioned `400 XP` hard ceiling | **Text** (omit-cap wording) | `ClamAct.cpp:296`, `data/tower_stats.csv` |
| 11 | Weapon | `FrostExhaust` L4→L5, `GhostCars` L3→L4, `PersonalWave` L3→L4 | `FrostExhaust` L5: `"Two exhausts and a long freeze"`; `GhostCars` L4: `"Ghosts shoot farther"`; `PersonalWave` L4: `"Surfers ride it and get carried away"` | `FrostExhaust` L5 keeps **`Count = 1`** (one wider `230°` cone; second pipe is visual-only). `GhostCars` L4 keeps **`Reach` unchanged** (only boo-ring `Radius 5.2→6.1 m` grows). `PersonalWave` already carries surfers on the crest at L1–L3 (L4 only raises `Push 2.5→3.5`). | Three misleading level-up descriptions | **Text** (`data/weapon_levels.csv` `NewAtThisLevel`) | `WeaponFrostExhaust.cpp:179`, `WeaponGhostCars.cpp:235`, `ArsenalWeapons.cpp:95` |
| 12 | Weapon + Passive | `LaserHeadlights` Evolved (`Hall of Mirrors`) + `MoreAtOnce` | `MoreAtOnce` chip: `Shots +1 / +1 / +1` | `WeaponLaserHeadlights.cpp:98` spawns `FMath::Max(W.Count / 2, 1)` beams. At L5 (`Count = 2`): L0=`2/2=1`, **L1=`3/2=1` (`+0%` beams!)**, L2=`4/2=2`, **L3=`5/2=2` (`+0%` over L2!)**. Verified on `4 BoardGiant`: `1064.4` (1 kill cap) at L0..L3. | **`+0%` beams** at `MoreAtOnce` L1 and L3 | **Code / Design** (integer division `W.Count / 2`) | `WeaponLaserHeadlights.cpp:85,98` |
| 13 | Tower UI meters | `TowerLooks.inl` 3-bar meters (`RoundScreens.cpp:1739-1747`) | Live 10-pip bars + `+N` deltas shown on every tower upgrade card | `LightningTower / Overcharge T3` has `Speed` **drop `5→4`** (`RoundScreens.cpp:1742` hides drops via `FMath::Max`, while `Interval` is unchanged) and `Targets` stays `2` even though `Jumps` drops `2→1`; `T4` shows `Damage +0` when `Damage` **doubles** (`33.8→67.6`); `T5` shows `Targets +1 (2→3)` when `Jumps` stays `1`. Across all 15 towers, 36 tiers show `+N` on a meter whose underlying numeric stat did not change (most reflect qualitative specials, some contradict the stats). | Multiple meters show `+0` on 2× upgrades or `+1` on unchanged stats | **UI metadata** (`Game/Source/WipeoutBuggy/TowerLooks.inl`) | `TowerLooks.inl:3-17`, `RoundScreens.cpp:1739-1747` |
| 14 | Passive UI chips | 8 passive effects with hidden `Stat2` & `GiantMode` missing units | `FLootScreen::Change()` prints only `Stat` (`Level1..3`); `GiantMode` prints `Crushing +40 / +50 / +110` | `Bounce` (`ExtraHitShare 25/30/35%`), `CriticalHits` (`CritDamage 2.5/2.75/3.0×`), `GiantMode` (`CarSize 1.25/1.5/1.8×`), `BigTank` (`BoostRefill +20/40/60%`), `ChainReaction` (`ExplodeHealthShare 35/45/55%`), `Grudge` (`GrudgeMost 60/100/150%`), `ShowOff` (`TrickDamage +40/70/100%`), `Snacks` (`SnackHeal 4/6/8%`) all upgrade a hidden second stat never shown on the chip. `GiantMode` also omits `dmg` units and silently scales `GiantOctopus`/`HarpoonChain` reach & radius by `CarSize`. | Second upgrade stat invisible on card chip | **UI chip** (`LootScreen.cpp:41-57`) | `LootScreen.cpp:41-57`, `data/effects.csv`, `Arsenal.cpp:682` |

---

## 2. All 20 Passive Effects (L1, L2, L3)

Every passive effect in `data/effects.csv` was audited against `FLoadout::AddUp()` (`Loadout.cpp:53-99`), `FLootScreen::Change()` (`LootScreen.cpp:41-57`), and C++ gameplay consumers, then measured at L0, L1, L2, and L3 in seeded Coast/Ski scenarios.

| Effect | Card text (`What`) | Chips (L1 / L2 / L3) | Hidden `Stat2` / code rule | Measured in harness (L0 → L1 → L2 → L3) | How far off | Verdict |
|---|---|---|---|---|---|---|
| `MoreAtOnce` | Extra sharks ducks balls and so on for every weapon | `Shots +1 / Shots +1 / Shots +1` | None; `PersonalWave` uses `MoreAtOnceDamage=0.12` + `+20%` arc instead of extra shots; evolved `LaserHeadlights` uses `max(Count/2, 1)` | `SharkPack`: `99.0 → 237.6 (+140.0%) → 396.0 → 475.2`; `Flamingo`: `672→1664→2524→3434`; `PersonalWave`: `274→339 (+24%)→643 (+135%)→1195 (+337%)` | Matches on count weapons; `LaserHeadlights` Evo gets `0%` extra beams at L1 & L3 | OK (note Evo `LaserHeadlights`) |
| `BiggerArea` | Waves and blasts cover more ground | `Size +20% / Size +20% / Size +25%` | None (`Area = 1 + 0.20 / 0.40 / 0.65` multiplies `Reach` and `Radius`) | `CoconutMortar`: `1298 → 1320 → 1386 → 1804` (`+39%` at L3); `PersonalWave`: `274→317→403→374` (L3 pushes surfers out faster) | Chip shows additive pp (`+20/+20/+25%`) vs relative step (`+20/+16.7/+17.9%`) | OK (additive-pp chip) |
| `FasterFiring` | Weapons go off more often | `Speed +18% / Speed +20% / Speed +22%` | None (`RateNow = 1 + 0.18 / 0.38 / 0.60`, floored at `0.08 s` interval) | `SquirtGun 1` vs `BoardGiant`: `192.0 → 227.2 (+18.3%) → 265.6 (+38.3%) → 307.2 (+60.0%)`; PR #372 (`0b322515`) wired `RateNow()` into `InflatableFlamingo`, `FireTrail`, and `SunscreenSlick` | Exact on interval weapons; **`0%` on `MeteorLanding` & `TornadoDrift`** (non-interval triggers); additive-pp step chips | OK (note trigger-gated weapons) |
| `LongerLasting` | Sharks ducks trails and tornadoes stay longer | `Time +30% / Time +30% / Time +40%` | Redirects per `weapons.csv`: `Seconds*1` (trails/drains/tornadoes), `Damage*0.35` (`SharkPack`), `Reach*0.4` (`RubberDuckArmy`), `Bounces*1` (`BeachBall`/`FlipFlop`), `None*0` (13 base weapons) | `BlackHoleDrain`: `518→1150 (+122%)→1339 (+158%)→1798 (+247%)`; `SharkPack`: `99.0→109.4 (+10.5%)→119.8 (+21.0%)→133.6 (+34.9%)` (dmg, not time); `RubberDuckArmy`: `3773→2693 (-28.6%)→3247→3400`; `PersonalWave`: **`273.6 → 273.6 → 273.6 → 273.6 (+0.0%)`** | **`0%` duration** on Sharks, Ducks & 13 weapons; Ducks lose DPS at L1 | **WRONG (Text vs table)** |
| `Bounce` | Every hit jumps to more surfers for part of the damage | `Extra hits +1 / Extra hits +1 / Extra hits +1` | Hidden `ExtraHitShare = 25% / 30% / 35%` in `7 m` jump radius; `Ball`/`Chain` patterns get `+1/+2/+3` projectile bounces instead of splash hops | `FlipFlopLauncher` (`Chain`): `162.0 → 216.0 (+33%) → 259.2 (+60%) → 291.6 (+80%)`; `SquirtGun` (splash hops): `387.2 → 664.0 (+71%) → 710.7 (+84%) → 1445.1 (+273%)` | Matches code; card hides `ExtraHitShare` (`25/30/35%`) and `7 m` hop radius | OK (hides `Stat2`) |
| `CriticalHits` | A chance for big damage | `Chance +10% / Chance +10% / Chance +10%` | Hidden `CritDamage = 2.5× / 2.75× / 3.0×` (expected DPS gain `+15% / +35% / +60%`) | `SquirtGun 1` (30 s): `65.3 → 74.9 (+14.7%) → 89.9 (+37.7%) → 105.0 (+60.8%)` | Within `±2.7 pp` of theoretical `+15.0 / +35.0 / +60.0%` (seeded RNG); hides `CritDamage` | OK (hides `Stat2`) |
| `SpeedIsPower` | Up to this much more damage the faster you drive | `Damage +30% / Damage +30% / Damage +40%` | Capped at `1.0× TopSpeed` (`FMath::Min(Speed, 1.f)` in `Arsenal.cpp:696`), so boosting above `TopSpeed` gives no extra bonus | Driving `SquirtGun 1` (Coast, ~49% avg `TopSpeed`): `459.0 → 526.7 (+14.7%) → 594.5 (+29.5%) → 684.8 (+49.2%)` | Exact `0.3 : 0.6 : 1.0` ratio (`+14.7 : +29.5 : +49.2%`) | OK (note boost cap) |
| `AirTime` | More damage in the air and for 1.5 seconds after landing | `Damage +80% / Damage +80% / Damage +70%` | Also secretly adds `+1 / +2 / +2` extra `CoconutMortar` coconuts while airborne or 1.5 s after landing (`Arsenal.cpp:683`) | Driving `SquirtGun 1` on Ski: `350.8 → 425.0 (+21.2%) → 499.3 (+42.3%) → 558.8 (+59.3%)` | Exact `0.8 : 1.6 : 2.3` ratio (`+21.2 : +42.3 : +59.3%`) | OK (bonus coconuts undocumented) |
| `GiantMode` | A bigger car that crushes small surfers without slowing down | `Crushing +40 / Crushing +50 / Crushing +110` | Hidden `CarSize = 1.25× / 1.5× / 1.8×` (also scales `GiantOctopus`/`HarpoonChain` reach & radius); chip omits `dmg` units | Ramming `Surfer`: `car_lost 4.4 → 0.0 (-100%)` at L1; kills `14 → 10 (L1) → 18 (L2) → 26 (L3)` (L1 crushes skip ram bowling) | Crush damage & no-slowdown work; chip omits `dmg` units and `CarSize` | OK (chip omits units & `Stat2`) |
| `Lucky` | Better choices and more rare loot | `Luck +25% / Luck +25% / Luck +30%` | Adds `0.25 / 0.50 / 0.80` to `Power.Luck` in `FLoadout::Roll` (`Loadout.cpp:244`); scales Rare/Epic rarity probabilities | Code-verified (`Loadout.cpp:244`): Rare/Epic probability increases by `ChancePerLuck * Power.Luck`. 4-seed Coast chest test showed seed 3 shift (`130→141 XP` at L1) from RNG draw change, not enough chests to measure exact %. | Formula exact in code; chest RNG distribution not statistically measured | OK (code-verified) |
| `Magnet` | Pulls in XP from farther away (m) | `Reach +7 m / Reach +8 m / Reach +13 m` | Adds `+7 / +15 / +28 m` to base `CarInfo.PickupRadius` (`5 m` → `12 / 20 / 33 m`) for both XP (`RoundGame.cpp:1288`) and hot dogs (`CarEffects.cpp:197`) | Staggered `Surfer` groups at 10 m, 17 m, 27 m: `xp_left` `45 → 50 → 65 → 85` | Exact monotonic pickup step at every level (`+7 / +8 / +13 m`) | OK |
| `BigTank` | More boost and it fills faster | `Boost +1.5 s / Boost +1.5 s / Boost +2.0 s` | Hidden `BoostRefill = +20% / +40% / +60%` (`BuggyPawn.h:125`, `BuggySim.cpp:208`) | Driving on Coast (`boost_percent`): `5.0% → 6.3% (+26%) → 8.2% (+64%) → 10.9% (+118%)` | Matches `+1.5/+3/+5 s` + hidden refill boost; chip hides `BoostRefill` | OK (hides `Stat2`) |
| `Armor` | The car takes less damage | `Damage taken -12% / Damage taken -12% / Damage taken -11%` | Reduces all car damage by `-12% / -24% / -35%` (`RoundGame.cpp:936`, floored at `0.2×`) | `car_lost` (15 s): `30.4 → 26.8 (-11.8%) → 23.1 (-24.0%) → 19.8 (-34.9%)` | Exact (`0.1–0.2 pp` rounding) | OK |
| `ChainReaction` | Beaten surfers may explode and hurt everyone within 4 m | `Chance +8% / Chance +6% / Chance +6%` | Hidden `ExplodeHealthShare = 35% / 45% / 55%` of beaten surfer's `MaxHealth` in `4 m * (1 + Area)` after `0.12 s` (`Arsenal.cpp:817-819,984`) | 25 `Surfer` + 2 `BoardGiant` together: `451.3 → L1/L2 451.3 → L3 454.1` (`+2.8` = `55%` of 5-HP `Surfer` onto `BoardGiant`) | Matches code; chip hides `ExplodeHealthShare` (`35/45/55%`) | OK (hides `Stat2`) |
| `LastStand` | Below 60% health you hit harder and harder | `Damage +40% / Damage +40% / Damage +50%` | Linear ramp from `60%` HP down to `15%` HP (`clamp((0.6 - Hp)/0.45, 0, 1)` in `Arsenal.cpp:696` — card doesn't mention `15%` max threshold) | Car at `15%` HP (`SquirtGun 1`): `39.7 → 55.6 (+40.1%) → 71.4 (+79.8%) → 91.3 (+130.0%)` | Exact (`±0.2 pp`) | OK (note `15%` max) |
| `WetSocks` | Everyone you hit walks this much slower for 3 seconds | `Slowdown +12% / Slowdown +8% / Slowdown +10%` | Applies `Crowd::Chill(S, HitSlow, 3.0)` — subject to `MostSlow = 0.55` cap and refreshes rather than stacking (`CarEffects.cpp:85`) | Car damage taken from walking crowd: `car_lost` `28.1 → 40.4 (L1) → 33.3 (L2) → 25.7 (L3)` (slowed surfers bunch differently; `CarEffects.cpp:85` verified exact `0.12/0.20/0.30`) | Exact in code; crowd-spacing test sensitive to arrival timing | OK |
| `Grudge` | Every hit on the same enemy makes the next one stronger | `Damage per hit +6% / Damage per hit +4% / Damage per hit +5%` | Hidden `GrudgeMost = 60% / 100% / 150%` (10-hit cap) and `GrudgeRest = 0.5 s` per-enemy cooldown (`CarEffects.cpp:21,67,94`) | `SquirtGun 1` vs `BoardGiant` (20 s): `124.8 → 173.6 (+39.1%) → 206.1 (+65.1%) → 246.7 (+97.7%)` | Exact match with `0.5 s` step cooldown and `60/100/150%` cap; card hides `GrudgeMost` & `0.5 s` rest | OK (hides `Stat2` & cooldown) |
| `ShowOff` | Flips and long drifts reload weapons and make them stronger for 5 seconds | `Weapons reloaded +1 / Weapons reloaded +2 / Weapons reloaded +3` | Hidden `TrickDamage = +40% / +70% / +100%` for `5 s`; requires drift `> 1.5 s` or flip, `3 s` cooldown (`CarEffects.cpp:22-24,151-191`) | Driving/drifting on Coast: `1790.8 → 1822.5 (+1.8%) → 2139.3 (+19.5%) → 2130.1 (+18.9%)` | Works on flips & `>1.5 s` drifts; chip hides `TrickDamage` (`+40/70/100%`) | OK (hides `Stat2`) |
| `Snacks` | Beaten surfers sometimes drop a hot dog that repairs the car | `Chance +5% / Chance +3% / Chance +4%` | Hidden `SnackHeal = 4% / 6% / 8%` of `CarMax` per hot dog; capped by `rules.SnackMost` per wave; requires car kills (`From.IsCar()`) and pickup within `PickupRadius` (`CarEffects.cpp:114,193-222`) | Damaged car (`128.24 / 130 HP`) + `RoofTower 5` + `Magnet 3` killing 60 `Surfer`: `carHP` `128.24 (L0) → 130.0 (L1/L2/L3)` (full heal); without `Magnet`, pushed surfers drop hot dogs out of `5 m` pickup range | Works; chip hides `SnackHeal` (`4/6/8%`) and per-wave cap | OK (hides `Stat2`) |
| `CactusHug` | Whoever hits the car stumbles and loses some of their health | `Hurts them +12% / Hurts them +10% / Hurts them +13%` | Deals `MaxHealth * 12% / 22% / 35%` (`* ThornBossShare` on bosses) + `0.5 s` stumble, `ThornRestSeconds` cooldown (`CarEffects.cpp:121-149`) | Idle car hit by `SurferNoodles` (14 s): `cdmg` `0.0 → 292.3 → 519.1 → 621.6` (kills `0→0→2→6`) | Matches `0.12 : 0.22 : 0.35` (`292.3 → 519.1` = `1.78×` vs `1.83×`; L3 kills surfers early) | OK |

---

## 3. All 30 Ready Base Weapons (L1→L5 + Mini-Evolution)

Measured on Coast wave 6 vs `60 SurferNoodles` (`~4,200–5,040` total HP pool depending on group survival) for `18 s` (or `24 s` for driving weapons), reporting **DPS (`cdmg / active_sec`)** and total `cdmg` (`kills` / `sec`), plus targeted `4 BoardGiant` high-HP runs for weapons that saturated `SurferNoodles` (`InflatableFlamingo`, `BlackHoleDrain`, `FrostExhaust`, `LaserHeadlights`, `PersonalWave`).

Note on `FLootScreen::Change()` (`LootScreen.cpp:59-72`):
- If `Count` increases, the chip always prints `<Many> +N` (4 weapons fall back to generic `Shots`: `BlackHoleDrain`, `CrabCrew`, `UFO`, `WhaleDrop`).
- Otherwise the chip prints whichever single stat grew by the highest percentage (`Damage`, `Size`, `Reach`, `Time`, `Speed`, `Bounces`).
- Mini-evolution cards show `"New trick now: <DisplayName>!"` (`LootScreen.cpp:80`) with **no numeric damage chip**, even though `weapon_evolutions.csv` multiplies `W.Damage` by `DamageShare` (`1.0×` to `12×`).

### PersonalWave (`Personal wave`)
> **WRONG text at L4:** `New="Surfers ride it and get carried away"`, but crest-riding is active from L1 (`ArsenalWeapons.cpp:95`); L4 only raises `Push` (`2.5→3.5`) + `Speed +23%`. On `BoardGiant`: `57.6→168→252→329→517` (clean monotonic scaling).

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | A wave in front of the car | (new) | Dmg `14.4`, Int `3.5`, Cnt `1`, Rad `0`, Rch `12` | `274` (`15/s`, 0k, 18.0s) | Baseline |
| L2 | Hits harder | `Damage +94%` | Damage `14.4→28`, Interval `3.5→3.2`, Reach `12→14`, ArcDegrees `130→150`, Push `1.5→2` | `840` (`47/s`, 0k, 18.0s) | OK |
| L3 | A second wave behind you | `Waves +1` | Damage `28→42`, Count `1→2`, Reach `14→16.1`, ArcDegrees `150→260`, Push `2→2.5` | `4242` (`241/s`, 43k, 17.6s) | OK |
| L4 | Surfers ride it and get carried away | `Speed +23%` | Damage `42→47`, Interval `3.2→2.6`, Reach `16.1→19.6`, ArcDegrees `260→280`, Push `2.5→3.5` | `4035` (`269/s`, 43k, 15.0s) | **WRONG text (already rides)** |
| L5 | A full ring of water around the car | `Speed +60%` | Interval `2.6→1.63`, Reach `19.6→23`, ArcDegrees `280→360`, Push `3.5→4.5` | `4317` (`304/s`, 43k, 14.2s) | OK |
| **Evo** (`Grabby Water`) | Two hands of water pull surfers into a dizzy heap | `New trick now: Grabby Water!` | `DamageShare = 1.65×` (hidden on card) | `4924` (`328/s`, 42k, 15.0s) | OK (hides `DamageShare`) |

### SharkPack (`Shark pack`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One shark | (new) | Dmg `19.8`, Int `3.2`, Cnt `1`, Rad `1.5`, Rch `10` | `99` (`6/s`, 0k, 18.0s) | Baseline |
| L2 | A second shark | `Sharks +1` | Damage `19.8→32`, Interval `3.2→1.09`, Count `1→2`, Radius `1.5→1.61`, Reach `10→11.8` | `892` (`50/s`, 3k, 18.0s) | OK |
| L3 | A third shark. They jump and bite everyone they land on | `Sharks +1` | Damage `32→43`, Interval `1.09→0.85`, Count `2→3`, Radius `1.61→1.95`, Reach `11.8→14.9` | `3533` (`196/s`, 34k, 18.0s) | OK |
| L4 | A fourth shark | `Sharks +1` | Damage `43→60`, Interval `0.85→0.66`, Count `3→4`, Radius `1.95→2.1`, Reach `14.9→17.2` | `3888` (`282/s`, 42k, 13.8s) | OK |
| L5 | Six sharks and one of them is huge | `Sharks +2` | Damage `60→67`, Interval `0.66→0.48`, Count `4→6`, Radius `2.1→2.5`, Reach `17.2→21` | `3719` (`307/s`, 44k, 12.1s) | OK |
| **Evo** (`Synchronised Sharks`) | They circle one group and leap together | `New trick now: Synchronised Sharks!` | `DamageShare = 4.8×` (hidden on card) | `5040` (`329/s`, 60k, 15.3s) | OK (hides `DamageShare`) |

### BeachBall (`Beach ball`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One ball | (new) | Dmg `9.9`, Int `3.2`, Cnt `1`, Rad `1`, Rch `25` | `1065` (`59/s`, 5k, 18.0s) | Baseline |
| L2 | Two more bounces | `Bounces +40%` | Damage `9.9→13.7`, Radius `1→1.29`, Reach `25→27`, Bounces `5→7` | `2182` (`121/s`, 14k, 18.0s) | OK |
| L3 | Two balls | `Balls +1` | Damage `13.7→18.2`, Count `1→2`, Radius `1.29→1.49`, Reach `27→32` | `3957` (`220/s`, 37k, 18.0s) | OK |
| L4 | Keeps bouncing much longer | `Speed +45%` | Interval `3.2→2.2`, Radius `1.49→1.72`, Reach `32→34`, Bounces `7→8` | `4230` (`296/s`, 43k, 14.3s) | OK |
| L5 | Three balls that can grow bigger than the car | `Balls +1` | Interval `2.2→1.36`, Count `2→3`, Radius `1.72→2.1`, Reach `34→39` | `4200` (`400/s`, 50k, 10.5s) | OK |
| **Evo** (`Sticky Ball`) | Rolls and everyone sticks to it until it bursts | `New trick now: Sticky Ball!` | `DamageShare = 9×` (hidden on card) | `3610` (`328/s`, 42k, 11.0s) | OK (hides `DamageShare`) |

### CoconutMortar (`Coconut mortar`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One coconut | (new) | Dmg `22`, Int `3.4`, Cnt `1`, Rad `4.5`, Rch `60` | `1298` (`72/s`, 0k, 18.0s) | Baseline |
| L2 | Bigger blast that hits harder | `Size +16%` | Damage `22→25`, Interval `3.4→3.2`, Radius `4.5→5.2`, Reach `60→65` | `2410` (`134/s`, 7k, 18.0s) | OK |
| L3 | Two coconuts at two crowds | `Coconuts +1` | Damage `25→32`, Count `1→2`, Radius `5.2→5.5`, Reach `65→66` | `4550` (`253/s`, 41k, 18.0s) | OK |
| L4 | Reaches most of the map | `Speed +19%` | Damage `32→34`, Interval `3.2→2.7`, Radius `5.5→6.4`, Reach `66→76` | `4588` (`256/s`, 43k, 17.9s) | OK |
| L5 | Three coconuts at once | `Coconuts +1` | Interval `2.7→1.74`, Count `2→3`, Radius `6.4→7`, Reach `76→90` | `4128` (`393/s`, 49k, 10.5s) | OK |
| **Evo** (`Angry Palm`) | A palm grows where it lands and throws coconuts | `New trick now: Angry Palm!` | `DamageShare = 1.25×` (hidden on card) | `4200` (`400/s`, 50k, 10.5s) | OK (hides `DamageShare`) |

### RubberDuckArmy (`Rubber duck army`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One duck | (new) | Dmg `52`, Int `4`, Cnt `1`, Rad `3`, Rch `14` | `3773` (`210/s`, 27k, 18.0s) | Baseline |
| L2 | A second duck | `Ducks +1` | Damage `52→53`, Interval `4→3.5`, Count `1→2`, Radius `3→3.2`, Reach `14→16.1` | `3869` (`215/s`, 40k, 18.0s) | OK |
| L3 | A third duck. They run at crowds instead of waiting | `Ducks +1` | Damage `53→60`, Interval `3.5→2.9`, Count `2→3`, Radius `3.2→3.9`, Reach `16.1→19.5` | `3813` (`246/s`, 43k, 15.5s) | OK |
| L4 | Five ducks | `Ducks +2` | Interval `2.9→2.4`, Count `3→5`, Radius `3.9→4.4`, Reach `19.5→22` | `3972` (`286/s`, 43k, 13.9s) | OK |
| L5 | Eight ducks and the last one is a giant | `Ducks +3` | Interval `2.4→1.7`, Count `5→8`, Radius `4.4→4.9`, Reach `22→26` | `3753` (`318/s`, 43k, 11.8s) | OK |
| **Evo** (`Nest Egg`) | Every duck leaves an egg that hatches on the spot | `New trick now: Nest Egg!` | `DamageShare = 1.25×` (hidden on card) | `4169` (`397/s`, 49k, 10.5s) | OK (hides `DamageShare`) |

### BoomerangSurfboard (`Boomerang surfboard`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Out and back | (new) | Dmg `11.7`, Int `3.2`, Cnt `1`, Rad `1.6`, Rch `20` | `1287` (`72/s`, 0k, 18.0s) | Baseline |
| L2 | Flies farther | `Damage +97%` | Damage `11.7→23`, Radius `1.6→1.94`, Reach `20→25` | `3032` (`168/s`, 13k, 18.0s) | OK |
| L3 | Two boards in two directions | `Boards +1` | Damage `23→35`, Interval `3.2→2.8`, Count `1→2`, Radius `1.94→2.1`, Reach `25→29` | `4700` (`278/s`, 42k, 16.9s) | OK |
| L4 | Wider boards | `Speed +61%` | Interval `2.8→1.74`, Radius `2.1→2.6`, Reach `29→34` | `4314` (`342/s`, 42k, 12.6s) | OK |
| L5 | Three boards in every direction | `Boards +1` | Interval `1.74→1.02`, Count `2→3`, Radius `2.6→3`, Reach `34→39` | `4389` (`418/s`, 46k, 10.5s) | OK |
| **Evo** (`Dizzy Board`) | Hovers at the far end as a propeller and bats surfers away | `New trick now: Dizzy Board!` | `DamageShare = 9×` (hidden on card) | `4144` (`395/s`, 49k, 10.5s) | OK (hides `DamageShare`) |

### FireTrail (`Fire trail`)
> PR #372 (`0b322515`) wired both `Interval` and `FasterFiring` into `MoveFire()`. Requires boosting over surfers (`driver` bot on `b0ebfdd3` saw `152` ram dmg only; `Damage 135→2365`, `Radius 2.4→5.2 m`, `Seconds 8→15 s` and `Interval` scaling verified in `ArsenalWeapons.cpp:784-800`).

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | The ground burns for 8 seconds | (new) | Dmg `135`, Int `0.5`, Cnt `1`, Rad `2.4`, Rch `0` | `152` (`6/s`, 0k, 24.0s) | Baseline |
| L2 | Burns longer and hotter | `Damage +133%` | Damage `135→315`, Interval `0.5→0.46`, Radius `2.4→2.8`, Seconds `8→10` | `152` (`6/s`, 0k, 24.0s) | OK |
| L3 | A wider trail | `Damage +117%` | Damage `315→685`, Interval `0.46→0.41`, Radius `2.8→3.7` | `152` (`6/s`, 0k, 24.0s) | OK |
| L4 | Blue flames | `Damage +100%` | Damage `685→1370`, Interval `0.41→0.37`, Radius `3.7→4.3`, Seconds `10→12` | `152` (`6/s`, 0k, 24.0s) | OK |
| L5 | A burning road for 15 seconds | `Damage +73%` | Damage `1370→2365`, Interval `0.37→0.32`, Radius `4.3→5.2`, Seconds `12→15` | `152` (`6/s`, 0k, 24.0s) | OK |
| **Evo** (`Frying Pan`) | Close a circle and everything inside sizzles | `New trick now: Frying Pan!` | `DamageShare = 1.5×` (hidden on card) | `152` (`6/s`, 0k, 24.0s) | OK (hides `DamageShare`) |

### MeteorLanding (`Meteor landing`)
> L1–L4 scales cleanly (`53→76→143→202/s`). L4/L5/Evo all cleared the 44 reachable `SurferNoodles` in `18.3 s` (ceiling-clipped on low-HP crowd; `Count 2→3` and `Damage 460→570` verified in `ArsenalWeapons.cpp`).

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Landing hits everyone around you | (new) | Dmg `144`, Int `0`, Cnt `1`, Rad `5`, Rch `0` | `1260` (`53/s`, 8k, 24.0s) | Baseline |
| L2 | Hits harder | `Damage +74%` | Damage `144→250`, Radius `5→5.8`, Push `1→1.5` | `1822` (`76/s`, 20k, 24.0s) | OK |
| L3 | A meteor hits a crowd nearby as well | `Meteors +1` | Damage `250→365`, Count `1→2`, Radius `5.8→6.7`, Push `1.5→2` | `3431` (`143/s`, 40k, 24.0s) | OK |
| L4 | Bigger blasts | `Damage +26%` | Damage `365→460`, Radius `6.7→7.8`, Push `2→2.5` | `3696` (`202/s`, 44k, 18.3s) | OK |
| L5 | Two meteors come down with you | `Meteors +1` | Damage `460→570`, Count `2→3`, Radius `7.8→9.1`, Push `2.5→3` | `3696` (`202/s`, 44k, 18.3s) | OK |
| **Evo** (`Dinosaur Boots`) | The feet walk on to the nearest group | `New trick now: Dinosaur Boots!` | `DamageShare = 1.05×` (hidden on card) | `3696` (`202/s`, 44k, 18.3s) | OK (hides `DamageShare`) |

### GhostCars (`Ghost cars`)
> **WRONG text at L4:** `New="Ghosts shoot farther"`, but `Reach` is unchanged; only boo-ring `Radius` (`5.2→6.1 m`) grows (`WeaponGhostCars.cpp:235`). Real DPS still grows `+12%` (`133→149/s`).

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One ghost follows 2 seconds behind you | (new) | Dmg `26`, Int `0.8`, Cnt `1`, Rad `4`, Rch `0` | `717` (`30/s`, 1k, 24.0s) | Baseline |
| L2 | Hits harder | `Damage +138%` | Damage `26→62`, Interval `0.8→0.73`, Radius `4→4.8` | `1930` (`80/s`, 8k, 24.0s) | OK |
| L3 | A second ghost | `Ghosts +1` | Damage `62→107`, Interval `0.73→0.66`, Count `1→2`, Radius `4.8→5.2` | `3195` (`133/s`, 35k, 24.0s) | OK |
| L4 | Ghosts shoot farther | `Damage +50%` | Damage `107→160`, Interval `0.66→0.55`, Radius `5.2→6.1` | `3581` (`149/s`, 39k, 24.0s) | **WRONG text (`Reach` flat)** |
| L5 | Three ghosts | `Ghosts +1` | Damage `160→235`, Interval `0.55→0.45`, Count `2→3`, Radius `6.1→7.2` | `4043` (`186/s`, 47k, 21.7s) | OK |
| **Evo** (`Spare Sheets`) | Scared surfers become small ghosts and scare others | `New trick now: Spare Sheets!` | `DamageShare = 1.5×` (hidden on card) | `3542` (`199/s`, 42k, 17.8s) | OK (hides `DamageShare`) |

### RoofTower (`Roof tower`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Shoots like the tower it copies | (new) | Dmg `12.6`, Int `3.2`, Cnt `1`, Rad `2.5`, Rch `28` | `517` (`29/s`, 0k, 18.0s) | Baseline |
| L2 | Hits harder | `Damage +194%` | Damage `12.6→37`, Interval `3.2→2.7`, Radius `2.5→2.9`, Reach `28→32` | `1527` (`85/s`, 8k, 18.0s) | OK |
| L3 | Fires faster | `Damage +73%` | Damage `37→64`, Interval `2.7→1.65`, Radius `2.9→3.4`, Reach `32→37` | `3870` (`215/s`, 37k, 18.0s) | OK |
| L4 | Bigger shots | `Speed +59%` | Interval `1.65→1.04`, Radius `3.4→4.2`, Reach `37→42` | `3975` (`329/s`, 45k, 12.1s) | OK |
| L5 | Twin barrels | `Babies +1` | Interval `1.04→0.68`, Count `1→2`, Radius `4.2→4.7`, Reach `42→45` | `4200` (`400/s`, 50k, 10.5s) | OK |
| **Evo** (`Day Out`) | Baby towers climb out and shoot from the grass | `New trick now: Day Out!` | `DamageShare = 1.25×` (hidden on card) | `4188` (`399/s`, 47k, 10.5s) | OK (hides `DamageShare`) |

### LoudSpeakers (`Loud speakers`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Every beat makes surfers stumble and slows them | (new) | Dmg `19.5`, Int `4`, Cnt `1`, Rad `0`, Rch `12` | `2379` (`132/s`, 0k, 18.0s) | Baseline |
| L2 | Turned up | `Damage +105%` | Damage `19.5→40`, Interval `4→3.6`, Reach `12→14`, Push `2→2.5`, Slow `0.2→0.25` | `4508` (`250/s`, 35k, 18.0s) | OK |
| L3 | A faster song | `Damage +205%` | Damage `40→122`, Interval `3.6→3.2`, Reach `14→17.2`, StopSeconds `0.6→0.8`, Push `2.5→3`, Slow `0.25→0.3` | `3742` (`256/s`, 42k, 14.6s) | OK |
| L4 | More bass | `Damage +80%` | Damage `122→220`, Interval `3.2→3.1`, Reach `17.2→20`, StopSeconds `0.8→0.9`, Push `3→3.5`, Slow `0.3→0.35` | `3913` (`282/s`, 42k, 13.9s) | OK |
| L5 | The drop | `Speed +69%` | Damage `220→240`, Interval `3.1→1.83`, Reach `20→23`, StopSeconds `0.9→1`, Push `3.5→4.5`, Slow `0.35→0.4` | `3528` (`299/s`, 42k, 11.8s) | OK |
| **Evo** (`Wall of Sound`) | Speakers shoot out of the ground among the crowds | `New trick now: Wall of Sound!` | `DamageShare = 1.45×` (hidden on card) | `4436` (`339/s`, 49k, 13.1s) | OK (hides `DamageShare`) |

### TornadoDrift (`Tornado drift`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | A small tornado for 4 seconds | (new) | Dmg `19.5`, Int `8`, Cnt `1`, Rad `3`, Rch `0` | `474` (`20/s`, 0k, 24.0s) | Baseline |
| L2 | Lasts longer | `Damage +54%` | Damage `19.5→30`, Interval `8→6.8`, Radius `3→3.7`, Seconds `4→5` | `851` (`35/s`, 4k, 24.0s) | OK |
| L3 | Stronger wind | `Damage +80%` | Damage `30→54`, Interval `6.8→5.8`, Radius `3.7→4.4`, StopSeconds `0.5→0.6` | `1612` (`67/s`, 10k, 24.0s) | OK |
| L4 | Lasts much longer | `Speed +21%` | Damage `54→60`, Interval `5.8→4.8`, Radius `4.4→5.1`, StopSeconds `0.6→0.7`, Seconds `5→6` | `1820` (`76/s`, 16k, 24.0s) | OK |
| L5 | Two tornadoes that throw everyone around | `Tornadoes +1` | Interval `4.8→3.4`, Count `1→2`, Radius `5.1→5.8`, StopSeconds `0.7→0.8` | `2587` (`108/s`, 29k, 24.0s) | OK |
| **Evo** (`Walkies`) | The tornado is on a lead behind your car | `New trick now: Walkies!` | `DamageShare = 3.1×` (hidden on card) | `1858` (`77/s`, 17k, 24.0s) | OK (hides `DamageShare`) |

### HarpoonChain (`Harpoon chain`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Hooks one surfer | (new) | Dmg `19.5`, Int `3.2`, Cnt `1`, Rad `1.5`, Rch `18` | `136` (`8/s`, 0k, 18.0s) | Baseline |
| L2 | Hooks more often | `Damage +156%` | Damage `19.5→50`, Interval `3.2→2.2`, Radius `1.5→1.61`, Reach `18→22` | `500` (`28/s`, 0k, 18.0s) | OK |
| L3 | A second harpoon | `Dogs +1` | Damage `50→73`, Count `1→2`, Radius `1.61→2.1`, Reach `22→25`, StopSeconds `1→1.2` | `1698` (`94/s`, 6k, 18.0s) | OK |
| L4 | A third harpoon | `Dogs +1` | Damage `73→96`, Interval `2.2→1.91`, Count `2→3`, Radius `2.1→2.4`, Reach `25→29`, StopSeconds `1.2→1.4` | `3494` (`194/s`, 38k, 18.0s) | OK |
| L5 | Drags a whole pile behind you | `Dogs +1` | Interval `1.91→1.13`, Count `3→4`, Radius `2.4→3.2`, Reach `29→34`, StopSeconds `1.4→1.6` | `3830` (`333/s`, 44k, 11.5s) | OK |
| **Evo** (`Gift Wrap`) | The dog ties up a whole group and you drag the parcel | `New trick now: Gift Wrap!` | `DamageShare = 4×` (hidden on card) | `3780` (`254/s`, 45k, 14.9s) | OK (hides `DamageShare`) |

### LightningLink (`Lightning link`)
> Scales L1→L3 (`20→65→149/s`) and L5 (`168/s`, Evo `185/s`). L3 & L4 matched (`149/s`) in our 2-tower setup because only 2 towers were present to link to (`Count 2→3` requires a 3rd nearby tower).

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Links to the nearest tower | (new) | Dmg `27`, Int `3.2`, Cnt `1`, Rad `1.4`, Rch `35` | `351` (`20/s`, 0k, 18.0s) | Baseline |
| L2 | Thicker lightning | `Damage +304%` | Damage `27→109`, Interval `3.2→1.1`, Radius `1.4→1.72`, Reach `35→41` | `1176` (`65/s`, 14k, 18.0s) | OK |
| L3 | Links to two towers | `Links +1` | Interval `1.1→0.69`, Count `1→2`, Radius `1.72→1.95`, Reach `41→45` | `2688` (`149/s`, 32k, 18.0s) | OK |
| L4 | Links to three towers | `Links +1` | Interval `0.69→0.48`, Count `2→3`, Radius `1.95→2.2`, Reach `45→46` | `2688` (`149/s`, 32k, 18.0s) | OK |
| L5 | Links to four towers | `Links +1` | Interval `0.48→0.28`, Count `3→4`, Radius `2.2→2.9`, Reach `46→52` | `3024` (`168/s`, 36k, 18.0s) | OK |
| **Evo** (`Static Cling`) | Surfers stick to the lightning until it breaks | `New trick now: Static Cling!` | `DamageShare = 1.4×` (hidden on card) | `3337` (`185/s`, 37k, 18.0s) | OK (hides `DamageShare`) |

### SawWheels (`Saw wheels`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Blades on all four wheels | (new) | Dmg `22`, Int `0.4`, Cnt `1`, Rad `0`, Rch `3.2` | `856` (`36/s`, 3k, 24.0s) | Baseline |
| L2 | Sharper blades | `Damage +105%` | Damage `22→45`, Interval `0.4→0.36`, Reach `3.2→3.8` | `1736` (`72/s`, 15k, 24.0s) | OK |
| L3 | Longer blades | `Damage +196%` | Damage `45→133`, Interval `0.36→0.33`, Reach `3.8→4.6` | `2958` (`123/s`, 33k, 24.0s) | OK |
| L4 | Spin faster | `Damage +58%` | Damage `133→210`, Interval `0.33→0.26`, Reach `4.6→5.4` | `3171` (`132/s`, 36k, 24.0s) | OK |
| L5 | Blades wider than the road | `Damage +31%` | Damage `210→275`, Interval `0.26→0.2`, Reach `5.4→6.8` | `3024` (`126/s`, 36k, 24.0s) | OK |
| **Evo** (`Loose Screws`) | The blades roll off in four directions and return | `New trick now: Loose Screws!` | `DamageShare = 5.5×` (hidden on card) | `3528` (`193/s`, 42k, 18.3s) | OK (hides `DamageShare`) |

### FrostExhaust (`Frost exhaust`)
> **WRONG text at L5:** `New="Two exhausts and a long freeze"`, but `Count` stays `1` (`WeaponFrostExhaust.cpp:179`); L5 spawns one wider `230°` cone (second pipe is visual-only). L1–L4 scaling matches.

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Slows whoever is behind you | (new) | Dmg `3.6`, Int `3.2`, Cnt `1`, Rad `0`, Rch `10` | `241` (`13/s`, 0k, 18.0s) | Baseline |
| L2 | Colder | `Damage +294%` | Damage `3.6→14.2`, Interval `3.2→2.2`, Reach `10→11.8`, ArcDegrees `140→150`, Slow `0.25→0.35` | `1918` (`107/s`, 6k, 18.0s) | OK |
| L3 | Freezes them for a moment | `Speed +142%` | Damage `14.2→16.8`, Interval `2.2→0.91`, Reach `11.8→13.8`, ArcDegrees `150→170`, StopSeconds `0→0.6`, Slow `0.35→0.4` | `4435` (`246/s`, 37k, 18.0s) | OK |
| L4 | A wider cloud | `Time +33%` | Damage `16.8→21`, Interval `0.91→0.74`, Reach `13.8→16.5`, ArcDegrees `170→190`, StopSeconds `0.6→0.8`, Slow `0.4→0.45` | `4699` (`273/s`, 44k, 17.2s) | OK |
| L5 | Two exhausts and a long freeze | `Time +38%` | Damage `21→26`, Interval `0.74→0.59`, Reach `16.5→21`, ArcDegrees `190→230`, StopSeconds `0.8→1.1`, Slow `0.45→0.5` | `4157` (`263/s`, 42k, 15.8s) | **WRONG text (`Count=1`)** |
| **Evo** (`It's Catching`) | The cold jumps to the surfers next to him | `New trick now: It's Catching!` | `DamageShare = 1.4×` (hidden on card) | `4506` (`296/s`, 42k, 15.2s) | OK (hides `DamageShare`) |

### LaserHeadlights (`Laser headlights`)
> Base L1–L5 scales cleanly (`9→26→69→96→178/s`, Evo `357/s`). Note: evolved `Hall of Mirrors` spawns `max(Count/2, 1)` beams (`WeaponLaserHeadlights.cpp:98`), so `MoreAtOnce` L1 (`3/2=1`) and L3 (`5/2=2`) add `0` beams.

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One line of light | (new) | Dmg `2.7`, Int `0.5`, Cnt `1`, Rad `1`, Rch `24` | `167` (`9/s`, 0k, 18.0s) | Baseline |
| L2 | Brighter | `Damage +115%` | Damage `2.7→5.8`, Interval `0.5→0.46`, Radius `1→1.18`, Reach `24→28` | `473` (`26/s`, 1k, 18.0s) | OK |
| L3 | High beams | `Damage +241%` | Damage `5.8→19.8`, Interval `0.46→0.37`, Radius `1.18→1.49`, Reach `28→32` | `1237` (`69/s`, 6k, 18.0s) | OK |
| L4 | Burns through whole crowds | `Damage +41%` | Damage `19.8→28`, Interval `0.37→0.3`, Radius `1.49→1.96`, Reach `32→38` | `1736` (`96/s`, 19k, 18.0s) | OK |
| L5 | Each headlight aims by itself | `Beams +1` | Damage `28→34`, Interval `0.3→0.26`, Count `1→2`, Radius `1.96→2.3`, Reach `38→45` | `3196` (`178/s`, 34k, 18.0s) | OK |
| **Evo** (`Hall of Mirrors`) | The beam zigzags from surfer to surfer | `New trick now: Hall of Mirrors!` | `DamageShare = 2.35×` (hidden on card) | `3748` (`357/s`, 42k, 10.5s) | OK (hides `DamageShare`) |

### SeagullSwarm (`Seagull swarm`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One seagull | (new) | Dmg `39`, Int `3.2`, Cnt `1`, Rad `0`, Rch `22` | `162` (`9/s`, 1k, 18.0s) | Baseline |
| L2 | A second seagull | `Seagulls +1` | Damage `39→59`, Interval `3.2→1.47`, Count `1→2`, Reach `22→26` | `874` (`49/s`, 9k, 18.0s) | OK |
| L3 | Three hungry seagulls | `Seagulls +1` | Damage `59→115`, Interval `1.47→1.05`, Count `2→3`, Reach `26→30` | `3528` (`211/s`, 42k, 16.7s) | OK |
| L4 | A fourth seagull | `Seagulls +1` | Interval `1.05→0.74`, Count `3→4`, Reach `30→34` | `3528` (`321/s`, 42k, 11.0s) | OK |
| L5 | Seven seagulls | `Seagulls +3` | Interval `0.74→0.66`, Count `4→7`, Reach `34→40` | `4032` (`373/s`, 48k, 10.8s) | OK |
| **Evo** (`Finders Keepers`) | Gulls steal surfboards and the owners chase them | `New trick now: Finders Keepers!` | `DamageShare = 1.25×` (hidden on card) | `3780` (`347/s`, 45k, 10.9s) | OK (hides `DamageShare`) |

### GiantOctopus (`Giant octopus`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One arm | (new) | Dmg `22`, Int `3.2`, Cnt `1`, Rad `2`, Rch `9` | `396` (`22/s`, 0k, 18.0s) | Baseline |
| L2 | Faster slaps | `Damage +164%` | Damage `22→58`, Interval `3.2→1.28`, Radius `2→2.1`, Reach `9→10.8` | `2443` (`136/s`, 17k, 18.0s) | OK |
| L3 | A second arm | `Arms +1` | Damage `58→96`, Count `1→2`, Radius `2.1→2.8`, Reach `10.8→12.6`, Push `1→1.5` | `3662` (`225/s`, 42k, 16.3s) | OK |
| L4 | A third arm | `Arms +1` | Damage `96→115`, Interval `1.28→1.13`, Count `2→3`, Radius `2.8→3.2`, Reach `12.6→14.7` | `3649` (`270/s`, 42k, 13.5s) | OK |
| L5 | Four arms | `Arms +1` | Interval `1.13→0.68`, Count `3→4`, Radius `3.2→4`, Reach `14.7→18.2`, Push `1.5→2` | `3820` (`298/s`, 45k, 12.8s) | OK |
| **Evo** (`Juggling Act`) | Juggles surfers and throws them at the others | `New trick now: Juggling Act!` | `DamageShare = 1.8×` (hidden on card) | `3864` (`302/s`, 46k, 12.8s) | OK (hides `DamageShare`) |

### BlackHoleDrain (`Black hole drain`)
> **WRONG (Data+Code):** `Slow` at L3/L4/L5 (`0.60/0.65/0.70`) is silently clamped at `rules.MostSlow = 0.55` (`0%` slow gain; L3→L4 says `"Pulls harder"`). At L4, shorter `Interval 5.5 s` + wider `2×Radius = 14.2 m` overlap guard (`WeaponBlackHoleDrain.cpp:88`) **reduces damage `-14.7%`** (`2543→2170`) on `SurferNoodles` and **`-8.1%`** (`198→182`) on `BoardGiant`.

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | A small drain for 3 seconds | (new) | Dmg `10.8`, Int `9`, Cnt `1`, Rad `4`, Rch `30` | `518` (`29/s`, 0k, 18.0s) | Baseline |
| L2 | Lasts longer | `Size +20%` | Damage `10.8→12.2`, Interval `9→7.8`, Radius `4→4.8`, Reach `30→34`, Seconds `3→3.5`, Slow `0.5→0.55` | `1049` (`58/s`, 0k, 18.0s) | OK |
| L3 | A wider drain | `Damage +80%` | Damage `12.2→22`, Interval `7.8→6.6`, Radius `4.8→6`, Reach `34→39`, Slow `0.55→0.6` | `2543` (`141/s`, 16k, 18.0s) | **WRONG (`Slow` clamped)** |
| L4 | Pulls harder | `Speed +20%` | Damage `22→26`, Interval `6.6→5.5`, Radius `6→7.1`, Reach `39→45`, Seconds `3.5→4`, Slow `0.6→0.65` | `2170` (`121/s`, 15k, 18.0s) | **WRONG (`Slow` clamped & DPS drop)** |
| L5 | Two drains | `Shots +1` | Interval `5.5→3.9`, Count `1→2`, Radius `7.1→8.4`, Seconds `4→4.5`, Slow `0.65→0.7` | `4410` (`252/s`, 46k, 17.5s) | **WRONG (`Slow` clamped)** |
| **Evo** (`Walkabout`) | The hole roams to the nearest group and eats | `New trick now: Walkabout!` | `DamageShare = 1.5×` (hidden on card) | `4096` (`325/s`, 45k, 12.6s) | OK (hides `DamageShare`) |

### UFO (`UFO`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Lifts one surfer | (new) | Dmg `40`, Int `3.2`, Cnt `1`, Rad `2.5`, Rch `22` | `600` (`33/s`, 0k, 18.0s) | Baseline |
| L2 | Lifts one more often | `Damage +112%` | Damage `40→85`, Interval `3.2→2.6`, Radius `2.5→2.7`, Reach `22→25` | `1780` (`99/s`, 18k, 18.0s) | OK |
| L3 | Lifts two and drops them harder | `Shots +1` | Damage `85→135`, Count `1→2`, Radius `2.7→3.2`, Reach `25→29`, StopSeconds `1.2→1.4` | `3980` (`233/s`, 44k, 17.1s) | OK |
| L4 | Lifts three | `Shots +1` | Damage `135→156`, Interval `2.6→2.5`, Count `2→3`, Radius `3.2→3.7`, Reach `29→33` | `3830` (`278/s`, 43k, 13.8s) | OK |
| L5 | Lifts four and throws them | `Shots +1` | Interval `2.5→1.58`, Count `3→4`, Radius `3.7→4.2`, Reach `33→39`, StopSeconds `1.4→1.6` | `4200` (`400/s`, 50k, 10.5s) | OK |
| **Evo** (`Joyride`) | Roams and drags a net of surfers from group to group | `New trick now: Joyride!` | `DamageShare = 8×` (hidden on card) | `3780` (`338/s`, 45k, 11.2s) | OK (hides `DamageShare`) |

### CrabCrew (`Crab crew`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One crab | (new) | Dmg `45`, Int `3.2`, Cnt `1`, Rad `0`, Rch `12` | `180` (`10/s`, 0k, 18.0s) | Baseline |
| L2 | A second crab | `Shots +1` | Damage `45→72`, Interval `3.2→1.28`, Count `1→2`, Reach `12→14` | `1140` (`63/s`, 5k, 18.0s) | OK |
| L3 | Four crabs with sharper claws | `Shots +2` | Damage `72→215`, Count `2→4`, Reach `14→16.1`, StopSeconds `0.5→0.6` | `3024` (`168/s`, 36k, 18.0s) | OK |
| L4 | Six crabs | `Shots +2` | Damage `215→270`, Interval `1.28→1.04`, Count `4→6`, Reach `16.1→19.6` | `3528` (`225/s`, 42k, 15.7s) | OK |
| L5 | Nine crabs and a king | `Shots +3` | Damage `270→360`, Interval `1.04→0.63`, Count `6→9`, Reach `19.6→25`, StopSeconds `0.6→0.8` | `3528` (`243/s`, 42k, 14.5s) | OK |
| **Evo** (`Wobbly Tower`) | Crabs stack up and fall over onto the crowd | `New trick now: Wobbly Tower!` | `DamageShare = 12×` (hidden on card) | `3528` (`238/s`, 42k, 14.8s) | OK (hides `DamageShare`) |

### DiscoBall (`Disco ball`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Everyone nearby dances for a moment | (new) | Dmg `16.5`, Int `7`, Cnt `1`, Rad `0`, Rch `10` | `842` (`47/s`, 0k, 18.0s) | Baseline |
| L2 | Dance longer | `Damage +124%` | Damage `16.5→37`, Interval `7→6.1`, Reach `10→11.8`, StopSeconds `1.5→1.8` | `2072` (`115/s`, 0k, 18.0s) | OK |
| L3 | A bigger ball | `Damage +216%` | Damage `37→117`, Interval `6.1→5.3`, Reach `11.8→14.4`, StopSeconds `1.8→2` | `3953` (`220/s`, 39k, 18.0s) | OK |
| L4 | Dancing hurts more | `Damage +34%` | Damage `117→157`, Interval `5.3→4.4`, Reach `14.4→17.2`, StopSeconds `2→2.4` | `5040` (`296/s`, 60k, 17.0s) | OK |
| L5 | A party for the whole crowd | `Speed +42%` | Damage `157→180`, Interval `4.4→3.1`, Reach `17.2→22`, StopSeconds `2.4→3` | `4116` (`312/s`, 49k, 13.2s) | OK |
| **Evo** (`Conga Line`) | Surfers dance in a line behind your car | `New trick now: Conga Line!` | `DamageShare = 6.5×` (hidden on card) | `4368` (`333/s`, 52k, 13.1s) | OK (hides `DamageShare`) |

### SunscreenSlick (`Sunscreen slick`)
> PR #372 (`0b322515`) wired both `Interval` and `FasterFiring` into `WeaponSunscreen.cpp:51-65`; real DPS scales strongly (`12→22→85→124→189/s`).

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | A slippery trail | (new) | Dmg `0.45`, Int `1`, Cnt `1`, Rad `2.5`, Rch `0` | `278` (`12/s`, 0k, 24.0s) | Baseline |
| L2 | Lasts longer | `Damage +327%` | Damage `0.45→1.92`, Interval `1→0.91`, Radius `2.5→2.9`, StopSeconds `0.4→0.5`, Seconds `5→5.5` | `533` (`22/s`, 0k, 24.0s) | OK |
| L3 | A wider trail | `Damage +311%` | Damage `1.92→7.9`, Interval `0.91→0.78`, Radius `2.9→3.6`, StopSeconds `0.5→0.8`, Seconds `5.5→6` | `2032` (`85/s`, 0k, 24.0s) | OK |
| L4 | Surfers fall harder | `Damage +87%` | Damage `7.9→14.8`, Interval `0.78→0.66`, Radius `3.6→4.3`, StopSeconds `0.8→1`, Seconds `6→7` | `2965` (`124/s`, 16k, 24.0s) | OK |
| L5 | A giant bottle | `Damage +76%` | Damage `14.8→26`, Interval `0.66→0.52`, Radius `4.3→5.3`, StopSeconds `1→1.3`, Seconds `7→8` | `4478` (`189/s`, 43k, 23.7s) | OK |
| **Evo** (`Strike!`) | Whoever slips slides on like a bowling ball | `New trick now: Strike!!` | `DamageShare = 1.25×` (hidden on card) | `3979` (`166/s`, 37k, 24.0s) | OK (hides `DamageShare`) |

### BubbleBlower (`Bubble blower`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One bubble | (new) | Dmg `72`, Int `3.2`, Cnt `1`, Rad `0`, Rch `15` | `288` (`16/s`, 0k, 18.0s) | Baseline |
| L2 | A second bubble | `Bubbles +1` | Damage `72→123`, Interval `3.2→2.7`, Count `1→2`, Reach `15→17.2`, StopSeconds `1.5→1.6` | `672` (`37/s`, 8k, 18.0s) | OK |
| L3 | A third bubble. They float higher | `Bubbles +1` | Damage `123→225`, Interval `2.7→2`, Count `2→3`, Reach `17.2→21`, StopSeconds `1.6→1.8` | `924` (`51/s`, 11k, 18.0s) | OK |
| L4 | Five bubbles | `Bubbles +2` | Damage `225→230`, Interval `2→1.74`, Count `3→5`, Reach `21→24`, StopSeconds `1.8→2` | `1764` (`98/s`, 21k, 18.0s) | OK |
| L5 | Eight bubbles | `Bubbles +3` | Interval `1.74→1.07`, Count `5→8`, Reach `24→30`, StopSeconds `2→2.4` | `3528` (`215/s`, 42k, 16.4s) | OK |
| **Evo** (`Bubble Wrap`) | A bubble around your car bounces attackers off | `New trick now: Bubble Wrap!` | `DamageShare = 1×` (hidden on card) | `3675` (`236/s`, 42k, 15.6s) | OK (hides `DamageShare`) |

### WhaleDrop (`Whale drop`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | A whale every 10 seconds | (new) | Dmg `22`, Int `10`, Cnt `1`, Rad `5`, Rch `40` | `310` (`17/s`, 0k, 18.0s) | Baseline |
| L2 | A heavier whale | `Damage +73%` | Damage `22→38`, Interval `10→8.7`, Radius `5→5.9`, Reach `40→45` | `467` (`26/s`, 0k, 18.0s) | OK |
| L3 | Lands much harder | `Damage +192%` | Damage `38→111`, Interval `8.7→7.4`, Radius `5.9→6.9`, Reach `45→46`, StopSeconds `0.6→0.8` | `1735` (`96/s`, 19k, 18.0s) | OK |
| L4 | A bigger splash | `Damage +28%` | Damage `111→142`, Interval `7.4→6.3`, Radius `6.9→8.3`, Reach `46→52` | `2776` (`154/s`, 30k, 18.0s) | OK |
| L5 | She brings her calf | `Shots +1` | Damage `142→161`, Interval `6.3→4.5`, Count `1→2`, Radius `8.3→9.8`, Reach `52→60`, StopSeconds `0.8→1` | `4022` (`341/s`, 45k, 11.8s) | OK |
| **Evo** (`Bouncy Whale`) | She naps as a bouncy castle and you can jump off her | `New trick now: Bouncy Whale!` | `DamageShare = 1.15×` (hidden on card) | `5030` (`312/s`, 59k, 16.1s) | OK (hides `DamageShare`) |

### InflatableFlamingo (`Inflatable flamingo`)
> **WRONG (Code+Data):** Even after PR #372 (`0b322515` wired `FasterFiring`), `MoveBirds()` still **never reads `W.L->Interval`** (`3.2→1.0→0.69→0.44→0.25 s`). On `11111322`, `InflatableFlamingo 4` with `Interval=0.44` vs `4.4` deals identical `489.0` dmg, so L1→L2 `"Pecks faster"` and L3→L4 chip **`Speed +57%`** give `0%` speed gain. On `4 BoardGiant` 7 m away, `Reach` growing `10.3→12.2→15.6 m` drops damage from `1064.4` (L2/L3) to **`0.0` (L4/L5)** (inner deadzone).

| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Pecks one surfer at a time | (new) | Dmg `32`, Int `3.2`, Cnt `1`, Rad `0`, Rch `7` | `672` (`37/s`, 0k, 18.0s) | Baseline |
| L2 | Pecks faster | `Damage +500%` | Damage `32→192`, Interval `3.2→1`, Reach `7→8.6` | `2957` (`164/s`, 32k, 18.0s) | **WRONG (`Interval` ignored)** |
| L3 | A second flamingo | `Flamingos +1` | Damage `192→340`, Interval `1→0.69`, Count `1→2`, Reach `8.6→10.3` | `3528` (`225/s`, 42k, 15.7s) | OK |
| L4 | Sharper beaks | `Speed +57%` | Damage `340→410`, Interval `0.69→0.44`, Reach `10.3→12.2` | `3528` (`225/s`, 42k, 15.7s) | **WRONG (`Interval` ignored)** |
| L5 | Three flamingos | `Flamingos +1` | Damage `410→525`, Interval `0.44→0.25`, Count `2→3`, Reach `12.2→15.6` | `3528` (`280/s`, 42k, 12.6s) | OK |
| **Evo** (`Gulp`) | Swallows surfers and burps them out | `New trick now: Gulp!` | `DamageShare = 8.5×` (hidden on card) | `4956` (`370/s`, 59k, 13.4s) | OK (hides `DamageShare`) |

### PopcornCannon (`Popcorn cannon`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | Three kernels at a time | (new) | Dmg `5.4`, Int `0.55`, Cnt `3`, Rad `1`, Rch `20` | `670` (`37/s`, 0k, 18.0s) | Baseline |
| L2 | A fourth kernel | `Kernels +1` | Damage `5.4→6`, Interval `0.55→0.46`, Count `3→4`, Radius `1→1.08`, Reach `20→24`, ArcDegrees `30→34` | `1488` (`83/s`, 7k, 18.0s) | OK |
| L3 | The cob spins up | `Kernels +1` | Damage `6→8.9`, Interval `0.46→0.37`, Count `4→5`, Radius `1.08→1.38`, Reach `24→28`, ArcDegrees `34→38` | `3848` (`214/s`, 35k, 18.0s) | OK |
| L4 | Bigger pops | `Kernels +1` | Damage `8.9→11.5`, Interval `0.37→0.33`, Count `5→6`, Radius `1.38→1.72`, Reach `28→32`, ArcDegrees `38→42` | `4103` (`268/s`, 42k, 15.3s) | OK |
| L5 | Eight kernels in a wide spray | `Kernels +2` | Damage `11.5→14.3`, Interval `0.33→0.26`, Count `6→8`, Radius `1.72→1.95`, Reach `32→36`, ArcDegrees `42→48` | `3741` (`356/s`, 43k, 10.5s) | OK |
| **Evo** (`Movie Night`) | A giant tub lands and surfers sit down to eat until it bursts | `New trick now: Movie Night!` | `DamageShare = 1.5×` (hidden on card) | `3868` (`361/s`, 42k, 10.7s) | OK (hides `DamageShare`) |

### SquirtGun (`Squirt gun`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One thin jet | (new) | Dmg `3.2`, Int `0.25`, Cnt `1`, Rad `0.7`, Rch `18` | `387` (`22/s`, 0k, 18.0s) | Baseline |
| L2 | More pressure | `Damage +56%` | Damage `3.2→5`, Interval `0.25→0.23`, Radius `0.7→0.86`, Reach `18→22` | `1245` (`69/s`, 5k, 18.0s) | OK |
| L3 | A thicker jet that reaches farther | `Damage +68%` | Damage `5→8.4`, Interval `0.23→0.21`, Radius `0.86→1.15`, Reach `22→26` | `3276` (`182/s`, 24k, 18.0s) | OK |
| L4 | It pushes them back | `Size +28%` | Damage `8.4→10.5`, Interval `0.21→0.18`, Radius `1.15→1.47`, Reach `26→32`, Push `0→0.1` | `3854` (`214/s`, 34k, 18.0s) | OK |
| L5 | A second jet for the second closest | `Jets +1` | Damage `10.5→11.6`, Interval `0.18→0.16`, Count `1→2`, Radius `1.47→1.69`, Reach `32→38` | `3969` (`358/s`, 42k, 11.1s) | OK |
| **Evo** (`Fire Drill`) | The hose gets loose and knocks down everybody around the car | `New trick now: Fire Drill!` | `DamageShare = 1.25×` (hidden on card) | `3973` (`378/s`, 43k, 10.5s) | OK (hides `DamageShare`) |

### FlipFlopLauncher (`Flip-flop launcher`)
| Level | Card text (`NewAtThisLevel` / Evo `What`) | UI chip (`FLootScreen::Change`) | Key stat changes (`weapon_levels.csv`) | Measured (`cdmg`, DPS, kills, sec) | Verdict |
|---|---|---|---|---|---|
| L1 | One flip-flop slaps three surfers | (new) | Dmg `10.8`, Int `3.2`, Cnt `1`, Rad `7`, Rch `20` | `162` (`9/s`, 0k, 18.0s) | Baseline |
| L2 | It hops once more | `Damage +169%` | Damage `10.8→29`, Interval `3.2→1.56`, Radius `7→8.1`, Reach `20→24`, Bounces `2→3` | `1084` (`60/s`, 6k, 18.0s) | OK |
| L3 | A left and a right one | `Flip-flops +1` | Interval `1.56→1.02`, Count `1→2`, Radius `8.1→9.2`, Reach `24→28` | `3210` (`178/s`, 32k, 18.0s) | OK |
| L4 | They hop once more | `Speed +57%` | Interval `1.02→0.65`, Radius `9.2→10.4`, Reach `28→32`, Bounces `3→4` | `3818` (`287/s`, 42k, 13.3s) | OK |
| L5 | Three flip-flops that slap six surfers each | `Flip-flops +1` | Interval `0.65→0.39`, Count `2→3`, Radius `10.4→11.7`, Reach `32→36`, Bounces `4→5` | `3992` (`373/s`, 42k, 10.7s) | OK |
| **Evo** (`Sole Mates`) | A giant pair claps surfers flat after the last bounce | `New trick now: Sole Mates!` | `DamageShare = 1.3×` (hidden on card) | `3992` (`366/s`, 42k, 10.9s) | OK (hides `DamageShare`) |

---

## 4. All 15 Ready Towers (Every Tier, Support Pairs, and `TowerLooks.inl` Meters)

Every Ready tower was measured solo on Coast `square 11` against 4 staggered packs of `12 SurferNoodles` (`48` total, `~3,353` total HP pool) spawned directly at `road 1 at 212` over `18 s` (`RampTower` re-measured on `11111322` after PR #412 enabled headless coconuts), plus paired support tests (`WaterCannon 0/0` on `square 11` + support tower on `square 10`, `18 m` apart), boss duels (`1 BoardGiant`), and `TowerBreaker` damage-reduction checks.

### Support Tower & Boss Verification Results

| Test | Measured result | Expected from card/table | Verdict |
|---|---|---|---|
| `MaxVolume BigTalk` (`0/0`..`6/0`) + `WaterCannon 0/0` (18 s) | Alone `119.6`; `0/0` `161.5` (`1.350×`); `1/0` `167.4` (`1.400×`); `2/0` `167.4` (radius); `3/0` `179.4` (`1.500×`); `4/0` `185.4` (`1.550×`); `5/0` `191.4` (`1.600×`); `6/0` `209.0` (`1.747×`, `2.05×` during Keynote) | `PepDamage` `+35/40/50/55/60%`, `Keynote +45%` (`2.05×` = `"more than twice as hard"`) | **OK (exact)** |
| `MaxVolume Audiobook` (`0/1`..`0/6`) + `WaterCannon 0/0` (26 s) | Alone `179.4`; `0/1..0/4` `242.2` (`1.35×` base aura); **`0/5` `358.2` (`2.00×`) → `0/6` `337.8` (`1.88×`, `-5.7%` DROP)** (same with car parked at Max) | Card T6 promises map-wide broadcast; **`TapeDamage` drops `0.75→0.65` (`-13.3%`)** | **WRONG (T6 regression)** |
| `LifeguardPost Rescue T4` (`Life jackets`) under 10 `TowerBreaker` (10 s) | `WaterCannon` (110 HP): no guard `66.32` HP; `0/3` `104.39` HP; **`0/4` (`0.65`) `106.58` HP (`3.42` net lost)**; `0/4` (`0.50` override) `107.51` HP (`2.49` net lost) | Card says `"half the damage"` (`0.50`), table has `AllyDamageTaken = 0.65` (`-35%`) | **WRONG (15 pp off)** |
| `Lighthouse Lookout` (`0/1`..`0/6`) + `WaterCannon 0/0` (18 s) | Total tower dmg `395 → 464 → 1827 → 2864 → 3304 → 3353`; `WaterCannon` earned XP rises `7.4 → 10.5` at T3 (`LitDamageTaken 1.35×`) and `21.0` at T5 (`Foghorn`) | Matches `AllyRange`, `LitDamageTaken 1.35/1.5`, `Foghorn` | **OK** |
| `Bank LoanShark` `0/5` vs `0/6` vs `1 BoardGiant` (`1064.4` HP, 22 s) | `0/5`: `298.6`; `0/6`: `556.9` (`+258.3` = `+70%` shark dmg + `3%` `31.9`-dmg Takeover proc) | Card says `"takes a tenth"` (`10%` = `106.4`), bosses get `TakeBossShare = 0.03` (`3%`) | **WRONG text on bosses** |
| `WaterCannon Pressure` `0/4`..`0/6` vs `1 BoardGiant` (22 s) | `0/4`: `354.4`; `0/5` (`StrongestDamage 3.0×`): `1064.4` (killed!); `0/6` (`Boss Melter`): `1064.4` (killed!) | Matches `3×` strongest & ramping beam | **OK** |
| `Freezer IceBeam` `0/3` vs `0/4` (`Double damage`) vs `1 BoardGiant` (22 s) | Solo: `279.6 → 402.5` (`+44%` from `BeamDps +50%`); paired w/ `WaterCannon`: `311.8 → 434.7` (boss immune to standard freeze until T6 `Absolute Zero`; regular frozen surfers take exact `2.0×` via `TowerActor.cpp:1137`) | Matches `FrozenDamageTaken = 2.0` on frozen surfers; bosses only freeze at T6 | **OK (note boss freeze at T6)** |

### WaterCannon (`Water cannon`) — Base `0/0` solo: `120` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Flood` T1 | **Wide spray**: Each blast hits a wider area | Damage `2.3→2.63` (+14.3%), SplashRadius `4→6` (+50.0%) | `221` | OK |
| `Flood` T2 | **Soapy water**: Surfers slide farther and fall over | Damage `2.63→3.02` (+14.8%), Push `1.5→3` (+100.0%), SlideSeconds=`0.8` | `184` | OK |
| `Flood` T3 | **Twin barrels**: Two barrels, each at its own crowd | Damage `3.02→6.946` (+130.0%), Shots `1→2` (+100.0%) | `988` | OK |
| `Flood` T4 | **Rolling waves**: Every blast rolls down the road as a wave | Damage `6.946→11.8082` (+70.0%), WaveLength=`20` | `3200` | OK |
| `Flood` T5 | **Monster waves**: Much bigger waves | Damage `11.8082→25.978` (+120.0%), Push `3→5` (+66.7%), WaveLength `20→32` (+60.0%) | `3335` | OK |
| `Flood` T6 | **Tsunami Machine**: Every few seconds the whole road is flooded | Damage `25.978→49.3583` (+90.0%), RoadFloodDamage=`29`, RoadFloodEvery=`16`, RoadFloodPush=`25` | `3353` | OK |
| `Pressure` T1 | **Long lance**: Reaches farther | Damage `2.3→2.53` (+10.0%), Range `38→52` (+36.8%) | `114` | OK |
| `Pressure` T2 | **High pressure**: Hits harder | Damage `2.53→5.06` (+100.0%) | `228` | OK |
| `Pressure` T3 | **Cutting jet**: The jet cuts through everyone in a line | Damage `5.06→11.132` (+120.0%), LineLength=`43`, LineWidth=`5` | `1026` | OK |
| `Pressure` T4 | **Boiling water**: Hit surfers keep burning | BurnSeconds=`3`, BurnShare=`0.5`, Damage `11.132→14.4716` (+30.0%) | `1587` | OK |
| `Pressure` T5 | **Sharpshooter**: Hits the strongest enemy from far away | Damage `14.4716→27.496` (+90.0%), Range `52→72.8` (+40.0%), StrongestDamage=`3`, TargetStrongest=`1` | `3339` | OK |
| `Pressure` T6 | **Boss Melter**: A constant beam that gets stronger the longer it stays on one enemy | BeamMostRamp=`4`, BeamRampPerSecond=`0.4`, Damage `27.496→54.9921` (+100.0%) | `3353` | OK |

### Freezer (`Freezer`) — Base `0/0` solo: `100` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Blizzard` T1 | **Deep chill**: Slows more | Damage `1.25→1.7` (+36.0%), Slow `0.3→0.45` (+50.0%), SlowSeconds `2.5→3` (+20.0%) | `124` | OK |
| `Blizzard` T2 | **Icy roads**: The road around it is always slippery | Damage `1.7→2.35` (+38.2%), IceRoadSlow=`0.25` | `188` | OK |
| `Blizzard` T3 | **Giant snowballs**: Throws giant snowballs that really hurt | Damage `2.35→9.15` (+289.4%), Push=`1`, SplashRadius `4.5→6` (+33.3%) | `954` | OK |
| `Blizzard` T4 | **Snowmen**: Snowmen block the road | Damage `9.15→14.64` (+60.0%), SnowmanEvery=`9`, SnowmanHolds=`20`, SnowmanSeconds=`4` | `2030` | OK |
| `Blizzard` T5 | **Snowstorm**: Everyone in range is always slowed and hurt | IceRoadSlow `0.25→0.45` (+80.0%), StormDps=`2.3` | `2709` | OK |
| `Blizzard` T6 | **Ice Age**: Freezes the whole map for a few seconds | Damage `14.64→36.6` (+150.0%), IceAgeEvery=`20`, IceAgeSeconds=`4`, StormDps `2.3→11.5` (+400.0%) | `3353` | OK |
| `IceBeam` T1 | **Spyglass**: Reaches farther | Damage `1.25→1.46` (+16.8%), Range `31→43` (+38.7%) | `127` | OK |
| `IceBeam` T2 | **Longer freeze**: Frozen for longer | Damage `1.46→2.08` (+42.5%), FreezeSeconds `0.8→1.6` (+100.0%) | `162` | OK |
| `IceBeam` T3 | **Constant beam**: Holds one enemy frozen and hurts it | BeamDps=`11.3`, Damage `2.08→2.82` (+35.6%) | `381` | OK |
| `IceBeam` T4 | **Double damage**: Frozen enemies take double damage from everything | BeamDps `11.3→16.95` (+50.0%), FrozenDamageTaken=`2` | `837` | OK |
| `IceBeam` T5 | **Ice burst**: Frozen enemies explode into ice | BeamDps `16.95→40.68` (+140.0%), ShatterRadius=`5.5`, ShatterShare=`0.5` | `3353` | OK |
| `IceBeam` T6 | **Absolute Zero**: Freezes bosses, and you can smash them with your car | BeamDps `40.68→130.176` (+220.0%), BossFreezeEvery=`12`, BossFreezeSeconds=`3`, BossSmashDamage=`139` | `3353` | OK |

### GiantFan (`Giant fan`) — Base `0/0` solo: `115` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Hurricane` T1 | **Longer reach**: Reaches farther | Range `31→42` (+35.5%) | `128` | OK |
| `Hurricane` T2 | **Stronger push**: Pushes farther | Damage `0.91→1.18` (+29.7%), Push `2.5→4` (+60.0%) | `164` | OK |
| `Hurricane` T3 | **Lift off**: Lifts small surfers and drops them | Damage `1.18→1.78` (+50.8%), FallDamage=`4.9`, LiftSeconds=`1.2` | `795` | OK |
| `Hurricane` T4 | **Tornado**: Sends a tornado down the road | TornadoCount=`1`, TornadoDps=`6.1`, TornadoEvery=`9`, TornadoRadius=`5`, TornadoSeconds=`10` | `1249` | OK |
| `Hurricane` T5 | **Twin tornadoes**: Two tornadoes that chase crowds | TornadoChases=`1`, TornadoCount `1→2` (+100.0%), TornadoDps `6.1→12.2` (+100.0%) | `2376` | OK |
| `Hurricane` T6 | **Category 6**: Throws a whole road of surfers into the sea | HurricaneDamage=`51`, HurricaneEvery=`18`, TornadoDps `12.2→26.84` (+120.0%) | `2746` | OK |
| `Tailwind` T1 | **Boost breeze**: Drive past to fill your boost | BoostEvery=`8`, BoostFill=`0.5`, Damage `0.91→1.37` (+50.5%) | `173` | OK |
| `Tailwind` T2 | **Higher jumps**: Much higher jumps nearby | Damage `1.37→2.26` (+65.0%), JumpBonus `0.3→1` (+233.3%) | `285` | OK |
| `Tailwind` T3 | **Flyer catcher**: Pulls flyers down from far away | Damage `2.26→14.66` (+548.7%), GroundedDamageTaken=`2.5`, PullRange=`72` | `1454` | OK |
| `Tailwind` T4 | **Wind tunnel**: Shoots your car across the map and lands with a blast | Damage `14.66→20.36` (+38.9%), LaunchBlastDamage=`17.3`, LaunchBlastRadius=`10`, LaunchEvery=`10`, LaunchSpeed=`45` | `1717` | OK |
| `Tailwind` T5 | **Long arms**: Nearby towers reach farther | AllyRadius=`55`, AllyRange=`0.5`, Damage `20.36→27.06` (+32.9%) | `2515` | OK |
| `Tailwind` T6 | **Flying Circus**: Your car can fly for a few seconds | Damage `27.06→38.76` (+43.2%), FlyDamage=`2`, FlyEvery=`24`, FlySeconds=`9` | `3353` | OK |

### LightningTower (`Lightning tower`) — Base `0/0` solo: `63` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Storm` T1 | **Bigger zap**: Hits harder | Damage `2.6→4.68` (+80.0%) | `114` | OK |
| `Storm` T2 | **Jumping sparks**: Jumps between more surfers | Jumps `2→6` (+200.0%) | `220` | OK |
| `Storm` T3 | **Wet and wild**: Wet surfers shock everyone near them | Damage `4.68→9.36` (+100.0%), ShockRadius=`4`, ShockShare=`0.3` | `440` | OK |
| `Storm` T4 | **Storm cloud**: A storm cloud over the road | CloudCount=`1`, CloudDamage=`1.48`, CloudEvery=`1.2`, CloudRadius=`5`, CloudReach=`54` | `595` | OK |
| `Storm` T5 | **Cloudy day**: Clouds over every nearby road | CloudCount `1→3` (+200.0%), CloudDamage `1.48→2.368` (+60.0%), CloudReach `54→84` (+55.6%) | `700` | OK |
| `Storm` T6 | **Big Bang**: One strike hits every surfer on the map | BigBangDamage=`8.7`, BigBangEvery=`22`, Damage `9.36→17.784` (+90.0%) | `1100` | OK |
| `Overcharge` T1 | **Quick charge**: Fires faster | Interval `2→1.1` (-45.0%) | `113` | OK |
| `Overcharge` T2 | **Stunner**: Hits stop surfers for a moment | Damage `2.6→3.38` (+30.0%), StunSeconds=`0.6` | `147` | OK |
| `Overcharge` T3 | **One huge bolt**: One huge bolt | Damage `3.38→33.8` (+900.0%), Jumps `2→1` (-50.0%) | `915` | OK (stats); **meter bug in `TowerLooks.inl`** |
| `Overcharge` T4 | **Power lines**: Nearby towers fire faster | AllyFireRate=`0.5`, AllyRadius=`45`, Damage `33.8→67.6` (+100.0%) | `1424` | OK (stats); **meter bug in `TowerLooks.inl`** |
| `Overcharge` T5 | **Drive-by charge**: Drive past to supercharge your weapons | CarChargeEvery=`12`, CarChargeFireRate=`0.75`, CarChargeSeconds=`8`, Damage `67.6→141.96` (+110.0%) | `2235` | OK (stats); **meter bug in `TowerLooks.inl`** |
| `Overcharge` T6 | **Mega Battery**: Saves up power all wave, then lets it all out | BatteryPerSecond=`3500`, BatteryRadius=`60`, Damage `141.96→283.92` (+100.0%) | `2235` | OK |

### Decoy (`Decoy`) — Base `0/0` solo: `638` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Superstar` T1 | **Spotlights**: Fools surfers from farther away | Damage `1.58→1.82` (+15.2%), LureHolds `5→8` (+60.0%), LureRange `75→95` (+26.7%), TurnShare=`0.25` | `1152` | OK |
| `Superstar` T2 | **Autographs**: Surfers queue for longer and more of them fit | Damage `1.82→2.18` (+19.8%), LureHolds `8→12` (+50.0%), LureSeconds `3→4.5` (+50.0%), TurnShare `0.25→0.4` (+60.0%) | `2691` | OK |
| `Superstar` T3 | **Paparazzi**: A movie star now. Camera flashes stun and hurt everyone around it | Damage `2.18→4.36` (+100.0%), FlashDamage=`2.5`, FlashEvery=`3`, FlashRadius=`12`, FlashSeconds=`0.7`, LureHolds `12→17` (+41.7%) | `3302` | OK |
| `Superstar` T4 | **Fan club**: Goose knights fall for it too and leave you alone | Damage `4.36→6.976` (+60.0%), FlashDamage `2.5→7.5` (+200.0%), LureHolds `17→21` (+23.5%), LuresAll=`1` | `3343` | OK |
| `Superstar` T5 | **Souvenir shop**: Fooled surfers drop XP around it. Drive over to collect it | Damage `6.976→11.1616` (+60.0%), FlashDamage `7.5→15` (+100.0%), FlashRadius `12→14` (+16.7%), LureXp=`4`, LureXpChance=`0.35` | `3353` | OK |
| `Superstar` T6 | **World Premiere**: A whole road walks off to see the show | FlashDamage `15→28.5` (+90.0%), PremiereDamage=`22`, PremiereEvery=`20`, PremiereRadius=`26` | `3083` | OK |
| `Stuntman` T1 | **Boxing gloves**: Whoever pokes it gets punched | Damage `1.58→1.82` (+15.2%), HitBack `4→12` (+200.0%) | `1537` | OK |
| `Stuntman` T2 | **Crash helmet**: Takes a lot less damage and has room for more fans | Damage `1.82→2.12` (+16.5%), DamageTaken=`0.55`, HitBack `12→20` (+66.7%), LureHolds `5→9` (+80.0%) | `2811` | OK |
| `Stuntman` T3 | **Wobble man**: Topples onto the crowd and bounces back up. Ram it to set it off right away | LureHolds `9→15` (+66.7%), RamEvery=`4`, RamSwing=`1.5`, SwingDamage=`9.8`, SwingEvery=`7`, SwingRadius=`9`, SwingSeconds=`0.8`, Swings=`1` | `3344` | OK |
| `Stuntman` T4 | **Ten-ton bottom**: Swings both ways and flattens more | SwingDamage `9.8→11.27` (+15.0%), SwingRadius `9→10` (+11.1%), Swings `1→2` (+100.0%) | `3343` | OK |
| `Stuntman` T5 | **Firework shorts**: Every landing sets off fireworks and burns | SwingBurnShare=`0.4`, SwingDamage `11.27→19.159` (+70.0%), SwingRadius `10→12` (+20.0%) | `3310` | OK |
| `Stuntman` T6 | **Blockbuster**: Rockets into the sky and lands on the biggest crowd on the map. Ramming it makes that happen sooner | BagReach `75→999` (+1232.0%), RocketBagWait=`3`, RocketDamage=`76`, RocketEvery=`14`, RocketRadius=`14`, RocketRamSkip=`3`, SwingDamage `19.159→32.5703` (+70.0%) | `3215` | OK |

### Whirlpool (`Whirlpool`) — Base `0/0` solo: `353` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `SpinCycle` T1 | **Wider bowl**: Bigger whirlpools and whoever comes out takes more damage from everything | PoolDps `1.11→1.61` (+45.0%), PoolRadius `5→6.5` (+30.0%), WornDamageTaken=`1.35`, WornSeconds=`4` | `805` | OK |
| `SpinCycle` T2 | **Stir it up**: Drift next to a whirlpool and it spins faster and wider | PoolDps `1.61→2.51` (+55.9%), StirDamage=`1`, StirRadius=`1.3`, StirReach=`20` | `1256` | OK |
| `SpinCycle` T3 | **Three of a kind**: Three whirlpools at once | PoolCount `2→3` (+50.0%), PoolDps `2.51→7.028` (+180.0%) | `2834` | OK |
| `SpinCycle` T4 | **Dizzy**: Dizzy surfers swing their boards around and hit each other | DizzyDamage=`1.39`, DizzySeconds=`3`, PoolDps `7.028→17.57` (+150.0%) | `3208` | OK |
| `SpinCycle` T5 | **Heavy duty**: The big ones get stuck too and their armor gets washed off | DizzyDamage `1.39→2.78` (+100.0%), HoldsBig=`1`, PoolCount `3→4` (+33.3%), PoolDps `17.57→36.897` (+110.0%), PoolRadius `6.5→8.5` (+30.8%), WashesArmor=`1`, WornDamageTaken `1.35→1.5` (+11.1%) | `3353` | OK |
| `SpinCycle` T6 | **Maelstrom**: Swallows a whole road and everything hurts twice as much in there | DizzyDamage `2.78→5.56` (+100.0%), MaelstromDamageTaken=`2`, MaelstromDps=`6.5`, MaelstromEvery=`16`, MaelstromRadius=`18`, MaelstromSeconds=`6`, PoolDps `36.897→51.6558` (+40.0%) | `3353` | OK |
| `Plughole` T1 | **Strong pull**: Hurts more | PoolDps `1.11→1.776` (+60.0%) | `565` | OK |
| `Plughole` T2 | **Soaked**: Everyone comes out soaking wet | PoolDps `1.776→2.3088` (+30.0%), WetSeconds=`7` | `735` | OK |
| `Plughole` T3 | **Plughole**: Surfers who are nearly beaten go straight down the drain | FlushBelow=`0.3`, Interval `5→4.25` (-15.0%), PoolCount `2→3` (+50.0%), PoolDps `2.3088→6.9264` (+200.0%) | `2998` | OK |
| `Plughole` T4 | **Big gulp**: Swallows the strongest surfer nearby | GulpDamage=`26`, GulpEvery=`3`, PoolDps `6.9264→11.0822` (+60.0%) | `3132` | OK |
| `Plughole` T5 | **Blocked pipes**: Everyone who goes down comes back up as a geyser | FlushBelow `0.3→0.4` (+33.3%), GeyserDamage=`3.8`, GeyserRadius=`5`, PoolCount `3→4` (+33.3%), PoolDps `11.0822→15.5151` (+40.0%) | `3353` | OK |
| `Plughole` T6 | **Royal Flush**: Flushes even a boss back to the start of the road | GulpDamage `26→46.8` (+80.0%), PoolDps `15.5151→23.2727` (+50.0%), RoyalBack=`90`, RoyalDamage=`128`, RoyalEvery=`14` | `3353` | OK |

### RampTower (`Ramp tower`) — Base `0/0` solo: `156` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `StuntShow` T1 | **Springy ramp**: Launches you higher and farther | Damage `4→4.48` (+12.0%), RampAir `1.7→2.3` (+35.3%) | `175` | OK |
| `StuntShow` T2 | **Score cards**: Every flip off the ramp makes it shoot faster for a while | Damage `4.48→5.13` (+14.5%), TrickFireRate `0.1→0.3` (+200.0%) | `200` | OK |
| `StuntShow` T3 | **Ring of fire**: Jump through the burning hoop and land with a fiery blast | Damage `5.13→20.52` (+300.0%), LandBurnShare=`0.3`, LandDamage=`27`, LandRadius=`9` | `903` | OK |
| `StuntShow` T4 | **Ooooh!**: Surfers stop and stare while you fly over | Damage `20.52→45.144` (+120.0%), GawkRadius=`28`, GawkSeconds=`2.2`, LandDamage `27→40.5` (+50.0%) | `1627` | OK |
| `StuntShow` T5 | **Stunt team**: Three stunt buggies jump with you and land on other crowds | Damage `45.144→76.7448` (+70.0%), LandDamage `40.5→60.75` (+50.0%), StuntCars=`3` | `3143` | OK |
| `StuntShow` T6 | **Perfect Ten**: Every flip makes the landing blast bigger | Damage `76.7448→168.839` (+120.0%), LandDamage `60.75→103.275` (+70.0%), LandRadius `9→13` (+44.4%), RampAir `2.3→3` (+30.4%), TenPerFlip=`0.6` | `3143` | OK |
| `Kickboxer` T1 | **Better aim**: Shoots farther | Damage `4→4.36` (+9.0%), Range `36→48` (+33.3%) | `183` | OK |
| `Kickboxer` T2 | **Heavy coconuts**: Hits harder | Damage `4.36→8.284` (+90.0%) | `372` | OK |
| `Kickboxer` T3 | **Bowling kick**: Kicks a surfer down the road into everyone behind | KickCount=`1`, KickDamage=`12.5`, KickEvery=`3.5`, KickLength=`28`, KickWidth=`5` | `948` | OK |
| `Kickboxer` T4 | **One-two**: Two kicks at once | KickCount `1→2` (+100.0%), KickDamage `12.5→27.5` (+120.0%), KickLength `28→36` (+28.6%) | `2058` | OK |
| `Kickboxer` T5 | **Heavy bowling**: Kicks breakers and carriers too, and they hit twice as hard | KickDamage `27.5→44` (+60.0%), KickHeavy=`1`, KickWidth `5→6` (+20.0%) | `2970` | OK |
| `Kickboxer` T6 | **Golden Boot**: Kicks the strongest one down the entire road | GoldenDamage=`48`, GoldenEvery=`12`, GoldenWidth=`9`, KickDamage `44→70.4` (+60.0%) | `3178` | OK |

### Lighthouse (`Lighthouse`) — Base `0/0` solo: `276` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Searchlight` T1 | **Brighter bulb**: Burns hotter | BurnDps `0.92→1.564` (+70.0%) | `470` | OK |
| `Searchlight` T2 | **Follow spot**: The beam follows your car and burns whoever is near it | BurnDps `1.564→1.804` (+15.3%), FollowRadius=`8` | `542` | OK |
| `Searchlight` T3 | **Magnifying glass**: Focuses the light into one very hot spot | BurnDps `1.804→5.412` (+200.0%), FocusDps=`5.6`, FocusRadius=`6` | `2100` | OK |
| `Searchlight` T4 | **Sunburn**: Burning surfers set fire to each other | BurnDps `5.412→13.53` (+150.0%), SpreadRadius=`3.5`, SpreadShare=`0.7` | `2976` | OK |
| `Searchlight` T5 | **Second eye**: One beam follows you and the other watches the road | BeamCount=`2`, BurnDps `13.53→23.001` (+70.0%), FocusDps `5.6→16.8` (+200.0%) | `3296` | OK |
| `Searchlight` T6 | **High Noon**: Turns into a small sun and everyone around burns | FocusDps `16.8→28.56` (+70.0%), NoonDps=`7.6`, NoonEvery=`16`, NoonRadius=`85`, NoonSeconds=`6` | `3353` | OK |
| `Lookout` T1 | **Binoculars**: Nearby towers reach farther | AllyRange `0.1→0.2` (+100.0%), BurnDps `0.92→1.1` (+19.6%) | `331` | OK |
| `Lookout` T2 | **Signal flags**: Helps towers farther away | AllyRadius `40→60` (+50.0%), BurnDps `1.1→1.37` (+24.5%) | `412` | OK |
| `Lookout` T3 | **Caught in the light**: Lit surfers take more damage from everything | BeamWidth `5→8` (+60.0%), BurnDps `1.37→3.562` (+160.0%), LitDamageTaken=`1.35`, LitSeconds=`4`, SweepSeconds `6→4` (-33.3%) | `1565` | OK |
| `Lookout` T4 | **High beams**: Your weapons cover more ground near it | BurnDps `3.562→7.8364` (+120.0%), CarArea=`0.35` | `2696` | OK |
| `Lookout` T5 | **Foghorn**: One honk and every nearby tower shoots again at once | BurnDps `7.8364→15.6728` (+100.0%), HornEvery=`7`, HornSkip=`1.5` | `3040` | OK |
| `Lookout` T6 | **All-Seeing Eye**: Every tower on the map reaches much farther | AllyRadius `60→999` (+1565.0%), AllyRange `0.2→0.45` (+125.0%), BurnDps `15.6728→28.211` (+80.0%), LitDamageTaken `1.35→1.5` (+11.1%), Range `40→70` (+75.0%) | `3353` | OK |

### LifeguardPost (`Lifeguard post`) — Base `0/0` solo: `206` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `BeachPatrol` T1 | **Double shift**: A third lifeguard. They pick up surfers and carry them off one by one | CarryEvery=`5`, CarryReach=`10`, CarryWeight=`1`, GuardCount `2→3` (+50.0%), GuardHolds `4→0` (-100.0%), RingDamage `2.2→2.5` (+13.6%) | `634` | OK |
| `BeachPatrol` T2 | **Tough swim caps**: Lifeguards last much longer | CarryEvery `5→4.5` (-10.0%), GuardHealth `70→140` (+100.0%), RingDamage `2.5→2.92` (+16.8%) | `637` | OK |
| `BeachPatrol` T3 | **Muscle Beach**: Strong enough for tower breakers and crowd carriers | CarryEvery `4.5→3.5` (-22.2%), CarryWeight `1→3` (+200.0%), GuardHealth `140→280` (+100.0%), RingDamage `2.92→11.68` (+300.0%) | `1072` | OK |
| `BeachPatrol` T4 | **Belly flop**: Every lifeguard arrives with a belly flop | CarryEvery `3.5→2.8` (-20.0%), FlopDamage=`18.9`, FlopRadius=`6`, GuardEvery `9→7` (-22.2%), RingDamage `11.68→23.36` (+100.0%) | `1541` | OK |
| `BeachPatrol` T5 | **Beach closed**: Lifeguards on every nearby road at once | CarryEvery `2.8→2.2` (-21.4%), FlopDamage `18.9→30.24` (+60.0%), GuardHealth `280→504` (+80.0%), GuardRoads `1→4` (+300.0%), RingDamage `23.36→37.376` (+60.0%) | `2006` | OK |
| `BeachPatrol` T6 | **The Big Hunk**: One gigantic lifeguard carries off a whole armful and wrestles even bosses | FlopDamage `30.24→48.384` (+60.0%), HunkCarries=`12`, HunkCarryEvery=`3`, HunkDamage=`3.8`, HunkEvery=`14`, HunkHealth=`2600`, HunkHolds=`12` | `3353` | OK |
| `Rescue` T1 | **First aid kit**: Repairs faster and keeps nearby towers healthy | HealPerSecond=`2`, RepairEvery `18→7` (-61.1%), RingDamage `2.2→2.44` (+10.9%) | `216` | OK |
| `Rescue` T2 | **Taxi!**: Drive past and two lifeguards hop on. They jump off at the next crowd | RideDamage=`3.6`, RideEvery=`9`, RideGuards=`2`, RingDamage `2.44→2.74` (+12.3%) | `230` | OK |
| `Rescue` T3 | **Pit stop**: Drive past and it patches up your car. Throws much bigger rescue rings | CarHealEvery=`12`, CarHealShare=`0.25`, RingDamage `2.74→6.028` (+120.0%), RingRadius `3.5→5` (+42.9%) | `428` | OK |
| `Rescue` T4 | **Life jackets**: Nearby towers take half the damage | AllyDamageTaken=`0.65`, AllyRadius=`55`, RideDamage `3.6→12.6` (+250.0%), RingCount `1→2` (+100.0%), RingDamage `6.028→10.2476` (+70.0%) | `933` | **WRONG (`-35%` vs `"half"` `-50%`)** |
| `Rescue` T5 | **Rescue helicopter**: Drops rings and repairs towers anywhere on the map | RingAnywhere=`1`, RingDamage `10.2476→19.4704` (+90.0%), RingRadius `5→5.5` (+10.0%) | `2253` | OK |
| `Rescue` T6 | **Nobody Gets Left Behind**: Wrecked? The helicopter brings you back once every few waves | RescueDamage=`87`, RescueWaves=`8`, RingDamage `19.4704→25.3116` (+30.0%) | `2301` | OK |

### MaxVolume (`Max Volume`) — Base `0/0` solo: `0` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `BigTalk` T1 | **Deep breath**: Nearby towers hit harder | PepDamage `0.35→0.4` (+14.3%) | ally `167.4` (+40.0%) | OK |
| `BigTalk` T2 | **The long cable**: Reaches towers farther away | PepRadius `55→70` (+27.3%) | ally `167.4` (+40.0%) | OK |
| `BigTalk` T3 | **Power suit**: A real motivational show now. Nearby towers hit much harder | PepDamage `0.4→0.5` (+25.0%) | ally `179.4` (+50.0%) | OK |
| `BigTalk` T4 | **Group hug**: Nearby towers believe in themselves even more | PepDamage `0.5→0.55` (+10.0%) | ally `185.4` (+55.0%) | OK |
| `BigTalk` T5 | **Bestseller**: Everybody has read the book. Nearby towers hit harder still | PepDamage `0.55→0.6` (+9.1%) | ally `191.4` (+60.0%) | OK |
| `BigTalk` T6 | **Maximum Volume**: Every 20 seconds he turns all the way up and nearby towers hit more than twice as hard | KeynoteDamage=`0.45`, KeynoteEvery=`20`, KeynoteSeconds=`6` | ally `209.0` (+74.7%) | OK |
| `Audiobook` T1 | **Side B**: Tapes last longer | TapeSeconds `15→25` (+66.7%) | ally `242.2` (+35.0%) | OK |
| `Audiobook` T2 | **Fast forward**: The tower with the tape fires faster too | TapeFireRate=`0.25` | ally `242.2` (+35.0%) | OK |
| `Audiobook` T3 | **Box set**: Three tapes per stop and each one helps much more | TapeCount `1→3` (+200.0%), TapeDamage `0.2→0.5` (+150.0%) | ally `242.2` (+35.0%) | OK |
| `Audiobook` T4 | **In-car audio**: Pick up a tape and your own weapons hit harder | CarPep=`0.25`, CarPepSeconds=`10` | ally `242.2` (+35.0%) | OK |
| `Audiobook` T5 | **Podcast**: He sends the busiest tower a tape by himself | PodcastEvery=`10`, TapeDamage `0.5→0.75` (+50.0%) | ally `358.2` (+99.7%) | OK |
| `Audiobook` T6 | **Live on Air**: Drive past and every tower on the map hears him | LiveEvery=`25`, LiveSeconds=`8`, TapeDamage `0.75→0.65` (-13.3%) | ally `337.8` (+88.3%) | **WRONG (`TapeDamage 0.75→0.65`, `-5.7%` ally dmg)** |

### UrchinNursery (`Auntie Ouch`) — Base `0/0` solo: `396` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Playtime` T1 | **Bigger class**: More urchins, and they lie down sooner | NapEvery `1.5→1.1` (-26.7%), NapMost `24→36` (+50.0%) | `561` | OK |
| `Playtime` T2 | **Field trip**: They walk farther before their nap | Damage `6.1→6.75` (+10.7%), Range `36→48` (+33.3%) | `662` | OK |
| `Playtime` T3 | **Hopscotch**: Three at a time, and whoever hops lands on the next one | Damage `6.75→12.15` (+80.0%), HopNext=`1`, NapCount `1→3` (+200.0%), NapMost `36→45` (+25.0%) | `2214` | OK |
| `Playtime` T4 | **Recess**: A bell rings and urchins roll to the nearest surfer | Damage `12.15→24.3` (+100.0%), RollReach `4→7` (+75.0%) | `2840` | OK |
| `Playtime` T5 | **Sleepover**: They also nap around the water tank | Damage `24.3→51.03` (+110.0%), NapMost `45→60` (+33.3%), TankRing=`30` | `3353` | OK |
| `Playtime` T6 | **School's Out**: Every 20 seconds the whole school rolls through the thickest crowd | Damage `51.03→91.854` (+80.0%), SchoolCount=`40`, SchoolDamage=`22`, SchoolEvery=`20`, SchoolRadius=`22` | `3353` | OK |
| `SharpLessons` T1 | **Extra pointy**: Steps hurt more | Damage `6.1→6.87` (+12.6%) | `446` | OK |
| `SharpLessons` T2 | **Splinters**: Whoever stepped on one limps for a while | Damage `6.87→7.94` (+15.6%), LimpSeconds=`4`, LimpSlow=`0.35` | `675` | OK |
| `SharpLessons` T3 | **Big Sister**: One giant urchin that is not used up by the first step | Damage `7.94→13.498` (+70.0%), SisterDamage=`7.7`, SisterEvery=`12`, SisterHits=`14`, SisterRadius=`4.5` | `1026` | OK |
| `SharpLessons` T4 | **Growing pains**: Big Sister hurts more with every step | Damage `13.498→21.5968` (+60.0%), SisterDamage `7.7→15.4` (+100.0%), SisterGrow=`0.12` | `1565` | OK |
| `SharpLessons` T5 | **Steel toecaps**: Breakers and carriers hop too, and gear does not help | Damage `21.5968→43.1936` (+100.0%), HopsBig=`1`, SisterDamage `15.4→30.8` (+100.0%), SisterHits `14→20` (+42.9%) | `2584` | OK |
| `SharpLessons` T6 | **Please Sit Down**: A giant beanbag waits under the strongest enemy. It is not a beanbag | Damage `43.1936→77.7485` (+80.0%), SisterDamage `30.8→55.44` (+80.0%), SitDamage=`80`, SitEvery=`16`, SitRadius=`9`, SitSeconds=`3` | `2724` | OK |

### HermitCrab (`Sublet`) — Base `0/0` solo: `546` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `PropertyLadder` T1 | **Door knocker**: His claw hits harder | Damage `10.7→13.6` (+27.1%) | `694` | OK |
| `PropertyLadder` T2 | **Housewarming**: Hot coals set everyone around him on fire | BurnSeconds=`3`, BurnShare=`0.4`, Damage `13.6→15.7` (+15.4%) | `1323` | OK |
| `PropertyLadder` T3 | **Beach villa**: He sits down on them with a whole villa | Damage `15.7→26.69` (+70.0%), SplashRadius `5→8.5` (+70.0%) | `1701` | OK |
| `PropertyLadder` T4 | **Nosy neighbors**: Two old lobsters throw flowerpots from the balcony | Damage `26.69→48.042` (+80.0%), PotDamage=`10.6`, PotEvery=`1`, PotRadius=`4`, PotRange=`22` | `2113` | OK |
| `PropertyLadder` T5 | **Extension**: Flattens breakers and carriers | BigDamage=`3`, Damage `48.042→96.084` (+100.0%), PotDamage `10.6→21.2` (+100.0%) | `2754` | OK |
| `PropertyLadder` T6 | **Grand Hotel**: Surfers check in at the front door and leave through the laundry chute | Damage `96.084→144.126` (+50.0%), HotelDamage=`205`, HotelEvery=`15`, HotelHolds=`30`, HotelSeconds=`3`, PotDamage `21.2→38.16` (+80.0%) | `2420` | OK |
| `AlwaysMoving` T1 | **Running shoes**: He runs instead of walking | Damage `10.7→11.95` (+11.7%), WalkSpeed `6→9` (+50.0%) | `466` | OK |
| `AlwaysMoving` T2 | **Long lease**: He goes farther from home | Damage `11.95→14.45` (+20.9%), Range `60→85` (+41.7%) | `561` | OK |
| `AlwaysMoving` T3 | **Camper van**: He drives and runs people over on the way | Damage `14.45→21.675` (+50.0%), RollDamage=`14.1`, RollRadius=`4`, WalkSpeed `9→14` (+55.6%) | `1144` | OK |
| `AlwaysMoving` T4 | **House keys**: He follows your car longer and hits harder while he does | Damage `21.675→36.8475` (+70.0%), FollowDamage=`0.5`, FollowSeconds `12→25` (+108.3%), RollDamage `14.1→25.38` (+80.0%) | `1852` | OK |
| `AlwaysMoving` T5 | **Flatmates**: Three small crabs go to other crowds | Damage `36.8475→62.6407` (+70.0%), MateCount=`3`, MateDamage=`17.1`, MateRadius=`4`, RollDamage `25.38→45.684` (+80.0%) | `2259` | OK |
| `AlwaysMoving` T6 | **Worldwide Shipping**: He mails himself under the thickest crowd anywhere on the map | Damage `62.6407→106.489` (+70.0%), MateDamage `17.1→30.78` (+80.0%), RollDamage `45.684→73.0944` (+60.0%), ShipDamage=`183`, ShipEvery=`12`, ShipRadius=`14` | `2995` | OK |

### ShirtCannon (`Tank Topps`) — Base `0/0` solo: `793` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `TeamSpirit` T1 | **Bigger squad**: Five team members at once | Interval `3→2.2` (-26.7%), TeamMost `3→5` (+66.7%) | `491` | OK |
| `TeamSpirit` T2 | **Extra starch**: Shirts last longer | TeamSeconds `10→14` (+40.0%) | `421` | OK |
| `TeamSpirit` T3 | **Triple shirt**: Three shirts per shot | ShirtCount=`3`, TeamMost `5→8` (+60.0%) | `527` | OK |
| `TeamSpirit` T4 | **Pompoms**: The team hits everyone around them | TeamHit `0.35→0.42` (+20.0%), TeamRadius `2.5→3.5` (+40.0%) | `1435` | OK |
| `TeamSpirit` T5 | **Hand-me-downs**: When a shirt comes off, the nearest surfer puts it on | HandDown=`1`, TeamMost `8→11` (+37.5%) | `2342` | OK |
| `TeamSpirit` T6 | **Home Game**: Every 30 seconds twelve shirts at once, and the crowd does the wave | HomeEvery=`30`, HomeShirts=`12`, HomeStop=`2.5`, TeamMost `11→18` (+63.6%) | `2748` | OK |
| `StarSigning` T1 | **Size XL**: Team members hit harder | TeamHit `0.35→0.5` (+42.9%) | `1030` | OK |
| `StarSigning` T2 | **Shin pads**: Team members last longer and hit harder | TeamHit `0.5→0.6` (+20.0%), TeamSeconds `10→13` (+30.0%) | `1146` | OK |
| `StarSigning` T3 | **Team captain**: One captain who hits much harder and stays longer | CaptainHit=`3`, CaptainSeconds=`25`, TeamMost `3→4` (+33.3%) | `1341` | OK |
| `StarSigning` T4 | **Size XXXL**: Shirts fit breakers and carriers now | TeamBig=`1`, TeamHit `0.6→0.7` (+16.7%), TeamMost `4→6` (+50.0%) | `681` | OK |
| `StarSigning` T5 | **Trophy cabinet**: Everyone a team member beats adds time to the shirt | Interval `3→2.5` (-16.7%), TeamHit `0.7→0.75` (+7.1%), TeamMost `6→8` (+33.3%), TrophySeconds=`2` | `917` | OK |
| `StarSigning` T6 | **Transfer of the Century**: Signs a boss for a few seconds. He hits his own crowd | BossEvery=`40`, BossHit=`0.012`, BossSeconds=`6`, TeamHit `0.75→0.85` (+13.3%), TeamMost `8→12` (+50.0%) | `927` | OK |

### Signpost (`Norbert`) — Base `0/0` solo: `90` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `ScenicRoute` T1 | **Group ticket**: Bigger groups follow the sign | Damage `4.5→5.21` (+15.8%), PointCount `10→18` (+80.0%) | `136` | OK |
| `ScenicRoute` T2 | **Scenic view**: The detour gets longer | Damage `5.21→6.16` (+18.2%), PointLength `35→50` (+42.9%) | `166` | OK |
| `ScenicRoute` T3 | **Roundabout**: They walk round in a circle first | Damage `6.16→12.32` (+100.0%), LapRadius=`5`, LapSeconds=`7` | `345` | OK |
| `ScenicRoute` T4 | **Guided tour**: They come out in single file, all looking the same way | Damage `12.32→22.176` (+80.0%), FileSeconds=`6`, PointEvery `6→5` (-16.7%) | `1211` | OK |
| `ScenicRoute` T5 | **Coach parties**: Breakers and carriers follow the sign too | Damage `22.176→42.1344` (+90.0%), PointBig=`1`, PointCount `18→30` (+66.7%) | `1930` | OK |
| `ScenicRoute` T6 | **Spaghetti Junction**: Every 25 seconds everybody near him drives in circles | Damage `42.1344→84.2688` (+100.0%), KnotEvery=`25`, KnotRadius=`60`, KnotSeconds=`8` | `2585` | OK |
| `RushHour` T1 | **Heavy signs**: Falling signs hurt more | Damage `4.5→6.04` (+34.2%) | `121` | OK |
| `RushHour` T2 | **Wet paint**: Surfers slip on the white line | Damage `6.04→8.04` (+33.1%), SlipSeconds=`0.8` | `185` | OK |
| `RushHour` T3 | **The Number 9**: A bus drives along the arrow and takes nobody along | BusDamage=`31`, BusEvery=`8`, BusLength=`40`, BusWidth=`5`, Damage `8.04→12.864` (+60.0%) | `1046` | OK |
| `RushHour` T4 | **Request stop**: They wait for the bus in one neat heap | BusDamage `31→52.7` (+70.0%), Damage `12.864→20.5824` (+60.0%), StopRadius=`9`, StopSeconds=`2` | `2047` | OK |
| `RushHour` T5 | **Double-decker**: A wider bus that flattens the big ones too | BusBig=`2.5`, BusDamage `52.7→105.4` (+100.0%), BusWidth `5→8` (+60.0%), Damage `20.5824→34.9901` (+70.0%) | `2446` | OK |
| `RushHour` T6 | **Rush Hour**: Buses from every side drive through the thickest crowd | BusDamage `105.4→189.72` (+80.0%), Damage `34.9901→59.4831` (+70.0%), RushBuses=`6`, RushDamage=`76`, RushEvery=`20`, RushRadius=`20` | `2822` | OK |

### Bank (`Clamantha`) — Base `0/0` solo: `112` dmg

| Path / Tier | Card name & text (`What`) | Real stat delta (`tower_stats.csv`) | Measured solo (`tdmg`, 18 s) | Verdict |
|---|---|---|---|---|
| `Savings` T1 | **Long gloves**: She collects from farther away | Range `40→55` (+37.5%) | `112` | OK |
| `Savings` T2 | **Bigger vault**: Room for more savings | VaultMost `150→400` (+166.7%) | `112` | OK |
| `Savings` T3 | **Gold card**: Much more interest | Damage `4→12` (+200.0%), Interest `0.2→0.4` (+100.0%) | `336` | OK |
| `Savings` T4 | **Coupons**: Upgrades for towers near her cost less | CouponRadius=`50`, CouponShare=`0.1`, Damage `12→24` (+100.0%) | `672` | OK |
| `Savings` T5 | **Rainy day fund**: Repairs one knocked-out tower near her for free in each wave | Damage `24→60` (+150.0%), RainyRadius=`50`, RainyRepairs=`1`, VaultMost `400→700` (+75.0%) | `1559` | OK |
| `Savings` T6 | **Dividend Day**: After each wave the least upgraded tower gets its next upgrade for free | Damage `60→150` (+150.0%), DividendMost=`400` | `1956` | **PARTIAL (`DividendMost=400` cap unmentioned)** |
| `LoanShark` T1 | **Small print**: The shell shuts harder | Damage `4→5.48` (+37.0%) | `153` | OK |
| `LoanShark` T2 | **Credit**: You may go below zero | CreditMost=`150`, Damage `5.48→7.26` (+32.5%) | `203` | OK |
| `LoanShark` T3 | **The loan shark**: He visits the strongest enemy and bites | SharkDamage=`12.5`, SharkEvery=`4`, SharkReach=`45`, SharkXp=`1` | `253` | OK |
| `LoanShark` T4 | **Better credit**: You may go much further below zero | CreditMost `150→400` (+166.7%), SharkDamage `12.5→20` (+60.0%) | `283` | OK |
| `LoanShark` T5 | **Repo men**: Takes gear and boards away. No gear, no protection | RepoCount=`3`, RepoSeconds=`4`, RepoTaken=`1.5`, SharkDamage `20→34` (+70.0%) | `354` | OK |
| `LoanShark` T6 | **Hostile Takeover**: Every 15 seconds he takes a tenth of the strongest enemy | SharkDamage `34→57.8` (+70.0%), TakeBossShare=`0.03`, TakeEvery=`15`, TakeShare=`0.1` | `497` | **WRONG on bosses (`3%` vs `"tenth"` `10%`)** |

### `TowerLooks.inl` 3-Bar Meter Discrepancies (`RoundScreens.cpp:1739-1747`)

The in-round tower upgrade screen draws three 1–10 pip bars and `+N` callouts from hand-authored arrays in `Game/Source/WipeoutBuggy/TowerLooks.inl` rather than computing them from `tower_stats.csv`. Notable mismatches:
- **`LightningTower / Overcharge T3` (`One huge bolt`):** `Speed` drops `5→4` (`RoundScreens.cpp:1742` hides drops via `FMath::Max`, while `Interval` is unchanged), and `Targets` stays `2` even though `Jumps` drops `2→1` (`-50%`).
- **`LightningTower / Overcharge T4` (`Power lines`):** `Damage` bar shows **`+0` (`8→8`)** even though `Damage` **doubles** (`33.8→67.6`).
- **`LightningTower / Overcharge T5` (`Drive-by charge`):** `Targets` bar shows **`+1` (`2→3`)** even though `Jumps` stays `1`.
- Across all 15 towers, 36 tiers display `+N` on `Reach`, `Speed`, or `Damage` meters with no corresponding numeric stat change in `tower_stats.csv` (usually representing qualitative abilities such as global T6 triggers or `Rescue helicopter`, which is fine where obvious, but inaccurate on the `LightningTower` cases above).

---

## 5. All 7 Ready Cars (+ 8 `Ready = False` Cars) — Garage Cards L1–L10

Every garage card (`600` rows across all 15 cars × 4 parts × 10 levels in `data/garage_upgrades.csv`) was statically verified against `data/garage_stats.csv` + `FCarInfo::Drive()` (`GameData.cpp:374-401`), and all **7 Ready cars** (`Buggy`, `MonsterTruck`, `SnowCat`, `PopcornHarvester`, `RunawayPiano`, `LostLuggage`, `FlyingSaucer`) were measured at L0..L10 for all 4 parts (`308` harness runs) on Coast and Moon.

**What matches 100% across all 15 cars:**
- Every **Engine** card (`Top speed X to Y km/h`, `Boost speed X to Y km/h`, `Boost lasts X to Y s`, `Drift/Trick boost`) matches `garage_stats.csv` and `FCarInfo::Drive()` exactly (`0` formula mismatches across all 150 rows).
- Every **Armor** card (`Car health X to Y`, `Repairs take X to Y s`, `Ramming +X%`, `Ram damage taken`) matches `garage_stats.csv` and measured `carHealth` in `moments` down to the exact integer at every level L0..L10 — **except** the maxed-out card label in `MenuPrep.cpp:109` (`"Fully upgraded: damage taken"`), which misstates what Armor upgrades do.
- Every **Suspension** card (`Jump height`, `Air control`, `Smoother landings`, `Trick boost`) matches `garage_stats.csv` and `FCarInfo::Drive()` (`Gravity /= JumpPower`, `DampingIn/Out/LandingAbsorb *= Damping`, `AirSteer *= AirControl`).

**What disagrees with the cards (Tires soft-ground clamping):**
- `FCarInfo::Drive()` (`GameData.cpp:394-399`) clamps `S->TopSpeed = max(1 - (1 - Base) * Slow, 0.5)` (`DefaultBuggy.ini`: Sand `0.87`, Mud `0.74`, Water `0.78`). Whenever `(1 - Base) * Slow >= 0.50`, Mud (`Slow >= 1.923`) or Water (`Slow >= 2.273`) stays pinned at `0.50`, giving **`+0.0%`** speed gain despite the card claiming `"Mud and water too"`.
- `PopcornHarvester` has `CarsHome.cpp:70` (`Mud.TopSpeed = max(Mud.TopSpeed, 0.96f)`), so Mud is already `0.96` at L0 and gets **`+0.0%`** at Tires L2, L5, and L7.

### Ready Cars (7 cars, harness-measured L0..L10)

| Car | Armor HP (L0 → L1 → L5 → L10, card vs measured) | Engine `boost_percent` (L0 → L5 → L10) | Tires soft-ground card vs actual (`FCarInfo::Drive`) | Suspension (`L1..L10`) | Verdict |
|---|---|---|---|---|---|
| `Buggy` | `91 → 109 → 130 → 160` (exact match) | `2.6% → 5.1% → 8.0%` (exact scaling) | All soft-ground levels improve Sand, Mud & Water | All 10 levels match `Drive()` | OK (except Armor L10 maxed label) |
| `MonsterTruck` | `120 → 147 → 175 → 225` (exact match) | `2.2% → 4.2% → 8.1%` (exact scaling) | All soft-ground levels improve Sand, Mud & Water | All 10 levels match `Drive()` | OK (except Armor L10 maxed label) |
| `SnowCat` | `108 → 132 → 158 → 203` (exact match) | `2.3% → 4.9% → 9.4%` (exact scaling) | All soft-ground levels improve Sand, Mud & Water | All 10 levels match `Drive()` | OK (except Armor L10 maxed label) |
| `PopcornHarvester` | `100 → 123 → 146 → 188` (exact match) | `2.3% → 4.3% → 8.1%` (exact scaling) | L2 (`Slow 1.4→0.93`): Sand `+7.5%`, Mud `+0.0%`, Water `+14.9%`; L5 (`Slow 0.93→0.47`): Sand `+6.8%`, Mud `+0.0%`, Water `+12.7%` | All 10 levels match `Drive()` | **WRONG (Tires Mud/Water `+0%` + Armor L10 text)** |
| `RunawayPiano` | `88 → 106 → 126 → 155` (exact match) | `2.7% → 5.4% → 10.2%` (exact scaling) | L2 (`Slow 2.8→2.05`): Sand `+15.3%`, Mud `+0.0%`, Water `+9.8%` | All 10 levels match `Drive()` | **WRONG (Tires Mud/Water `+0%` + Armor L10 text)** |
| `LostLuggage` | `74 → 89 → 105 → 130` (exact match) | `2.2% → 4.7% → 8.4%` (exact scaling) | L2 (`Slow 3.2→2.35`): Sand `+18.9%`, Mud `+0.0%`, Water `+0.0%` | All 10 levels match `Drive()` | **WRONG (Tires Mud/Water `+0%` + Armor L10 text)** |
| `FlyingSaucer` | `70 → 84 → 100 → 117` (exact match) | `3.3% → 6.9% → 10.2%` (exact scaling) | L2 (`Slow 2.4→2.04`): Sand `+6.8%`, Mud `+0.0%`, Water `+10.2%` | All 10 levels match `Drive()` | **WRONG (Tires Mud/Water `+0%` + Armor L10 text)** |

### `Ready = False` Cars (8 cars, static formula audit against `garage_stats.csv` + `FCarInfo::Drive`)

| Car | Base `SoftGroundSlowdown` | Tires card vs actual (`FCarInfo::Drive`) | Engine / Armor / Suspension formulas |
|---|---|---|---|
| `Motorcycle` | `2.9` | L2 (`Slow 2.9→2.47`): Sand `+9.0%`, Mud `+0.0%`, Water `+0.0%`; L5 (`Slow 2.47→2.03`): Sand `+8.4%`, Mud `+0.0%`, Water `+10.7%` | Exact formula match (Armor L10 maxed label applies to all cars) |
| `TowTruck` | `1.9` | All soft-ground levels improve Sand, Mud & Water | Exact formula match (Armor L10 maxed label applies to all cars) |
| `IceCreamTruck` | `1.9` | All soft-ground levels improve Sand, Mud & Water | Exact formula match (Armor L10 maxed label applies to all cars) |
| `Lawnmower` | `1.6` | All soft-ground levels improve Sand, Mud & Water | Exact formula match (Armor L10 maxed label applies to all cars) |
| `BumperCar` | `2.2` | All soft-ground levels improve Sand, Mud & Water | Exact formula match (Armor L10 maxed label applies to all cars) |
| `SwanBoat` | `2.2` | All soft-ground levels improve Sand, Mud & Water | Exact formula match (Armor L10 maxed label applies to all cars) |
| `Dragster` | `3.2` | L2 (`Slow 3.2→2.35`): Sand `+18.9%`, Mud `+0.0%`, Water `+0.0%` | Exact formula match (Armor L10 maxed label applies to all cars) |
| `StretchLimo` | `2.1` | All soft-ground levels improve Sand, Mud & Water | Exact formula match (Armor L10 maxed label applies to all cars) |

---

## 6. What Was Tested and What Wasn't

- **Tested in the C++ harness (`harness/build/play`, baseline `b0ebfdd3` + delta-verified on `11111322`, 120 FPS, seed 1):**
  - All **20 passive effects** across L0–L3 (`124` suite runs + `35` targeted single-target/mixed/Ski/Magnet/Snacks fixup runs + `4` PR #372 Flamingo delta runs).
  - All **30 Ready base weapons** across L1–L5 and mini-evolutions (`180` suite runs + `29` high-HP `BoardGiant` runs + `2` Flamingo L4 `Interval` override runs on `11111322`).
  - All **15 Ready towers** across `0/0`, `1/0..6/0`, `0/1..0/6` (`232` runs at `road 1 at 212` + `13` `RampTower` runs on `11111322` after PR #412), plus support pairs (`MaxVolume` BigTalk & Audiobook, `Lighthouse` Lookout, `LifeguardPost` Rescue T4 life jackets) and boss duels (`Bank` LoanShark, `WaterCannon` Pressure, `Freezer` IceBeam).
  - All **7 Ready cars** across `Engine`, `Suspension`, `Tires`, `Armor` L0–L10 (`308` runs verifying exact `carHealth` and `boost_percent` scaling).
- **Verified by C++ code & table formula audit only (not directly measured in harness):**
  - `Lucky` chest rarity weights: `Loadout.cpp:244` verified in code; 4-seed Coast runs don't open enough chests to measure exact Rare/Epic percentages.
  - `FireTrail` L1–L5 trail DPS: the harness `driver` bot on `b0ebfdd3` rarely overlapped boost with crowds, so L1–L5 runs saw ram damage only (`152`); `Damage`/`Radius`/`Seconds` scaling and PR #372's `Interval`/`FasterFiring` wiring were verified in `ArsenalWeapons.cpp:784-800`.
  - `RampTower` StuntShow T5 `StuntCars` (3 stunt buggies jumping alongside the player): requires car jumping off the ramp with active stunt-car launches (`KickerAct.cpp:325-362`).
  - The **8 `Ready = False` cars**: audited statically across all 320 `garage_upgrades.csv` / `garage_stats.csv` rows + `FCarInfo::Drive()`, not run in the harness.
  - Visual/HUD rendering of `LootScreen.cpp`, `RoundScreens.cpp`, and `MenuPrep.cpp`: audited by reading the C++ formatting code, not visually screenshotted in Unreal.

---

## 7. Repeat Commands & Seeded Scenarios

Run the compact reproducer scenario covering the worst card-vs-reality mismatches:

```bash
python3 harness/harness.py run harness/scenarios/upgrade-cards.txt
```

It reproduces (all on Coast, seed 1, 120 FPS):
1. `lifeguard_t4_default` vs `lifeguard_t4_half`: `LifeguardPost 0/4` leaves `WaterCannon` at `106.58` HP (`AllyDamageTaken = 0.65`, `-35%`) vs `107.51` HP at `0.50` (`"half the damage"`).
2. `max_ab_t5` vs `max_ab_t6`: `MaxVolume Audiobook` T5 (`358.2`) → T6 (`337.8`, **`-5.7%` drop**) because `TapeDamage` regresses `0.75 → 0.65`.
3. `flamingo_l4_int044` vs `flamingo_l4_int440` & `flamingo_giant_l3` vs `flamingo_giant_l4`: `InflatableFlamingo 4` deals identical **`489.0` dmg** at `Interval = 0.44` vs `4.4` (proving `Speed +57%` chip is ignored even after PR #372), and drops **`1064.4 → 0.0`** on `BoardGiant` 7 m away due to the widening inner deadzone.
4. `drain_l3` vs `drain_l4`: `BlackHoleDrain` drops **`198.0 → 182.0` (`-8.1%`)** on `BoardGiant` while `Slow 0.60 → 0.65` is clamped at `0.55`.
5. `longer_wave_l0` vs `longer_wave_l3` & `longer_sharks_l0` vs `longer_sharks_l3`: `LongerLasting` L3 gives **`+0.0%`** on `PersonalWave` (`202 → 202`) and **`+22.8%` damage** (not duration) on `SharkPack` (`79 → 97`).
