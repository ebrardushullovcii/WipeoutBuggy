# Road Trip List 4, Job 3: Each souvenir alone

- **Branch:** `trip-jobs/4-3-each-souvenir`
- **Start commit:** `9bd791a6789a7450538a013ec8c3a15f41845b11`, merged `origin/claude/project-thread-9mcjwf` at `18c58f3a47e722a68b59737e2c6fde0ecd2ed057` (`>= aec8ecca6`)
- **Setup:** All 70 souvenirs in `data/trip_cards.csv`, tested one at a time as **1 copy** and **3 copies** from minute 1 (`RoundSeconds = 0`), compared on the same 40 seeds (`1..40`) against 40 baseline trips without any starting souvenir (`None x0`).
- **Driver / Level / Route / Car:** `player` on `Medium` on `CoastRoad` in `Buggy`, no shop upgrades, starting driver souvenir (`JerryCan`) and beginner `SecondSpare` cleared on both baseline and souvenir runs so each souvenir is tested truly alone.

## Status

In progress (measuring baseline and all 70 souvenirs in short pushed batches). Raw per-trip JSONL lives in `docs/findings/trip-4-3-raw.jsonl`.

## Real Bugs Found & Fixed

### 1. `GoldenTicket` never granted its `+1` Roll (`Game/Source/WipeoutBuggy/TripMeta.cpp:559`)
- **What was wrong:** `data/trip_cards.csv` defines `GoldenTicket` with `Stat=Luck (0.12)` and `Stat2=Rolls (1)` ("12% more luck and one more roll for new cards"). However, `FTripMeta::Give` hardcoded `if (Name == "SpareKey") Rolls += int32(P->Value) * Many;`, and `Rolls` is never read from `Sums`. Taking `GoldenTicket` therefore gave `+0` rerolls for any copy count.
- **Fix:** Check `P->Stat == "Rolls"` and `P->Stat2 == "Rolls"` in `FTripMeta::Give`.
- **Proof:** `./build/play tripmore .. souvenirs` failed before the fix (`GoldenTicket adds 1 roll per copy (0 for 3 copies)`) and passes (`0 failed`) after the fix.

### 2. `SnowGlobe` never set `FrozenUntil` and played `Cheer` instead of freezing (`Game/Source/WipeoutBuggy/TripStunts.cpp:232`)
- **What was wrong:** `data/trip_cards.csv` defines `SnowGlobe` (in the `Water` set) as `"Freezes everybody around you every 20 seconds"`, and `TripSets.cpp:107` grants the `Water` set `+25%`/`+60%` bonus damage when `Now < S.FrozenUntil` (and `Crowd.cpp:2564` / `Crowd.h:493` freeze animation and icy look via `FrozenUntil`). However, `TripStunts.cpp:232` only set `S->StopUntil` and `S->StopClip = ESurferClip::Cheer` without setting `S->FrozenUntil` or checking `!S->bDead`, so surfers cheered instead of freezing and never received `Water` set freeze vulnerability (instead matching `Party At6`'s `Cheer` check).
- **Fix:** Guard `!S->bDead && !S->Info->bBoss`, set `S->FrozenUntil = FMath::Max(S->FrozenUntil, Until)`, `S->FrozenBy = INDEX_NONE`, and `S->StopClip = ESurferClip::Idle`.
- **Proof:** `./build/play tripmore .. souvenirs` failed before the fix (`FAIL SnowGlobe sets FrozenUntil on nearby surfers (0/7)`) and passes (`0 failed`) after the fix.

## Structural Findings (Reported, Not Changed)

These are cross-cutting or player-visible behaviours discovered while auditing all 70 souvenirs; reported for the mode owner rather than silently changed:

1. **`FTripMoves::Rams` (`Game/Source/WipeoutBuggy/TripCarRules.cpp:141`) counts ram kills instead of ram hits:** `FTripMoves::Read` tracks `Trip.News.Rammed` (which only increments when a ram delivers the killing blow, `RoundGame.cpp:1235`). Once surfer HP outscales `RamDamage` after minutes 2–5, `Moves.Rams` drops to near zero for the rest of the trip — starving `Dominoes` (`0.0002%–0.0009%` total trip damage, only 26–35 early triggers!), `SqueakyHorn`, and car/recipe ram triggers. `TripJobs.cpp:198` already had to switch to `Trip.Weapons->Hits.FindRef("Ram")` with the comment `"later in a trip few go down from one hit, so a hit counts"`.
2. **Undocumented `% MaxHealth` healing on 5 `TripCurios.cpp` souvenirs:** `RubberChicken` (`2.5%–5%` per hit, line 367), `DiscoKeychain` (`4%–8%` per level, line 490), `Kazoo` (`2%–4%` per 25..19 stars, line 413), `Pinata` (`3%–6%` per 150..110 kills / boss, line 156), and `BeachUmbrella` (`1.5%–3.5%` per jump landing, line 347) all call `Trip.HealCar(...)` even though their `data/trip_cards.csv` descriptions never mention healing (only `PicnicBox` and `SqueakyHorn` advertise repair).
3. **Flat burn DPS on `ThermosFlask` and `NitroSticker` (`TripCurios.cpp:389,700`):** Both set `S->Burn = 14.f * StackScale(N)` (flat DPS), unlike `HotSauce` (`TripStunts.cpp:121`), which uses `7% * S->MaxHealth`. Against late-game surfers with thousands/millions of HP, 14–28 DPS burn is effectively zero.
4. **`BowlingBall` `SpeedDrop >= 2.0f` is per-frame (`TripCurios.cpp:226`):** `SpeedDrop = SpeedWas - Moves.Speed` is measured over a single 60 Hz frame (`Dt = 1/60s`), so `2.0 m/s` requires `120 m/s²` (12 G — collision deceleration, not normal braking; normal braking only fires via the `Throttle < -0.4f && Moves.Speed >= 8.f` branch).

## Method & Attribution Notes

- **Baseline & isolation:** Both `None x0` and every souvenir run clear `T->Meta.Souvenirs` at trip start (removing `NanaNitro`'s starting `JerryCan` and the beginner `SecondSpare`) before calling `T->Meta.Give(*T, SouvName, Copies)`. Chests and level-ups run normally during the trip so `Luck`, `SpareKey`, `GoldenTicket`, `FortuneCookie`, `DiscoKeychain`, and `SundaeDash` behave as in real play.
- **Buggy `Water At4` set synergy note:** `Buggy` starts with `PersonalWave` (`Water`), `SidewaysSplash` (`Water`), and car set `Water` (3/4). Giving any of the 7 `Water` souvenirs (`SnowGlobe`, `PicnicBox`, `BeachTowel`, `RustyAnchor`, `LawnSprinkler`, `WateringCan`, `PawnShark`) immediately activates `Water At4` ("A breaker rolls out ahead of the car every 9 seconds") from minute 1. Their win-rate lift includes that real in-game set trigger.
- **Damage share attribution:**
  - Direct hits credited to `Dealt[SouvName]` (`TripStunts`, `TripCurios`, `TripCurios2`).
  - `HotSauce`, `NitroSticker`, and `ThermosFlask` apply `FSurfer::Burn` with `S->BurnBy = INDEX_NONE`, which `TripHunt.cpp:498` credits to `Dealt["Burning"]` (`burnDealt`); `ThermosFlask` puddles (`FTripPush::FPool`) credit to `Dealt["Ranks"]` (`ranksDealt`). For those three, baseline mean `burnDealt` / `ranksDealt` is subtracted to isolate their damage share.
- **Healing attribution:** Tracked both directly per tick for all 11 healing souvenirs (`DuctTape`, `SecondSpare`, `PicnicBox`, `Pinata`, `BeachUmbrella`, `RubberChicken`, `Kazoo`, `DiscoKeychain`, `SqueakyHorn`, `WateringCan`, `FortuneCookie`) and via total trip HP healed vs baseline (`dHeal`).
- **Trigger cadence:** `TripCurios::Went`, `TripCurios2::Went`, `TripStunts` timer resets (`HotSauce`, `SpeedTicket`, `WhoopeeCushion`, `SnowGlobe`, `VacuumCleaner`, `SecondSpare`), and actual damage hits for `CrystalBall` (since `CrystalBall` calls `Note` on both beam spawn and pickup).
- **`player` bot trigger caveats (important when interpreting 0-trigger souvenirs):**
  - `FTripBot` (`player`) never invokes `Trip.Meta.Roll` (`harness/TripBot.h:86`), so `SpareKey` (`+2` rolls) cannot produce a win-rate lift under `player` (and `GoldenTicket` only gets its `+12%` Luck under `player`, though its `+1` Roll bug is fixed and unit-tested).
  - Without `TRIP_TRICKS`, `player` does not intentionally drift, spin doughnuts, flip, or stop on purpose — so `ThermosFlask` (end drift >= 0.55s), `PlasticFlamingo` (doughnut), `RustyAnchor` (land flip), `HulaHoop` / `BeachUmbrella` / `PaperAirplane` (airtime >= 0.45s), `BowlingBall` (hard brake), and `MagnetBell` (stop >= 1.4s) only fire when terrain/crowd incidents cause those states naturally. We separate "bot doesn't perform the stunt" from "souvenir is weak even when triggered."

## Verification Run So Far

- `./harness/build/play tripmore . souvenirs`: `0 failed` (after `TripMeta.cpp:559` fix; failed before fix on `GoldenTicket`).
- `./harness/build/play tripkeys .`: `0 failed`.
- `./harness/build/play foes .`: `0 failed`.
- `python3 harness/names.py`: no output (exit 0).

## Early Patterns Observed (Live Notes)

- **`SundaeDash` almost never melts:** `TripCurios2::SundaeDash` gives 60s of `+50%` (1x) / `+100%` (3x) Damage on every chest, decaying to `-20%` once melted. On CoastRoad Medium, `player` opens **59–75 chests per trip (~3.0 chests/min)**, so the sundae melts only **3–8 times in 22 minutes** (`~0.2/min`). It behaves like an almost-free `+40%` (1x) / `+80%` (3x) permanent damage card (**8/8 wins** across 1x and 3x so far).
- **`PaperCrown` takes +25% damage for 0 damage output:** Stuns non-bosses every 12s (`~5/min`) and drops coins, while adding `+25% DamageTaken` permanently (including against bosses). `1x` fell to **1/4 wins (-50%)** on seeds 1..4; stacking `3x` only widens the stun radius from 17m to 21m without increasing stun duration or coins.
- **`WaspNest` price is mild compared to its AoE:** At `1x`/`3x`, `WaspNest` deals **3.2% / 6.0%** of total trip damage (`~48–63 triggers/min`) while costing only **~55–58 HP** total across a 22-minute trip (**8/8 wins** across 1x and 3x so far).
- **`GlassDuck` breaks ~1.2–1.6 times/min:** Spends ~37–46% of the trip broken (`-25%` damage) and ~54–63% whole (`+45%` / `+90%` damage), while each shatter deals a 12m AoE burst (`0.62%` / `2.01%` direct damage share) that cuts incoming damage (`dHeal ~ -150 HP`).
- **`FireworkCrate` is a huge AoE powerhouse despite ~300 HP self-damage:** Fires `~8.9 times/min` (`1x`: **5.99%**, `3x`: **10.35%** of all trip damage!) and hits the player with its own red-spot rocket ~3 times/min (**260–310 HP self-hurt**), yet still won **8/8** trips across 1x and 3x because `Costs` cannot kill the car and the 5–9 rockets clear crowds every 6 seconds.
- **`PawnShark` rarely bites after minute 1:** Because CoastRoad earns ~60 gas money/min, paying 5 gas money/min (`0.98 bad/min`) leaves only **~2 HP mean self-damage** (one bite at minute 1 when broke). Even with `Water At4` active, it contributed a modest **1.17% / 1.85%** damage share (`3/4` at 1x, `2/4` at 3x).
- **`DiscountGas` burns ~155 HP of self-damage for tiny rear-blast payoff:** Triggers `~34 times/min` while boosting (`155 HP` self-hurt at both 1x and 3x) while dealing only **0.61% / 1.38%** damage share because bombs explode 0.45s behind a fast-moving car.
- **`GooseInTheBack` bites for ~93 HP for ~0.8–1.0% damage:** Fires every 8s (`~7.45/min`) and bites every 3rd time (`~2.46 bad/min`, ~93 HP mean self-hurt, up to 160 HP on a full trip). `1x` fell to **1/4 wins (-50%)**, while `3x` won 4/4 despite identical self-hurt.
- **`Megaphone` `+20%` crowd size feeds extra XP:** Deals only **0.41% / 0.86%** direct damage (`~6/min`), but the extra 20% surfers pushed winning runs to ~128k kills and level 49–54 (`3/4` wins at both 1x and 3x, `dHeal -204 / -320 HP`).
- **`BlackCat` deals a huge 19m burst when dodged and hurts 65–83 HP when crossed:** `player` crosses the cat's 26m-wide path on ~37% of spawns (`0.77 bad/min`, 65–83 HP self-hurt) and avoids/misses it on ~63% (`1.28 good/min`, **0.74% / 3.83%** direct damage share, `4/4` wins at 1x, `3/4` at 3x).
- **`LawnSprinkler` + `Water At4` wins 8/8 (`100%`, Δ+25%) with huge damage reduction:** Sweeps a 11.5m soaking jet (`27.6 / 45.2` triggers/min, **0.86% / 1.48%** direct damage share), keeps nearby surfers soaked (`+25%` Water Tier 1 vulnerability), and activates Buggy's `Water At4` from minute 1 (`dHeal -184 / -291 HP`).
- **`Tuba` wins 8/8 (`100%`, Δ+25%) with zero downside:** Toots every 9s (`6.65/min`), scaling up to a 16m / 55% share blast when unhurt (`1.40% / 2.52%` direct damage share, `dHeal -155 HP` at 3x).
- **`Dominoes` deals almost zero late-game damage (`0.07% / 0.06%`):** Triggers only `~2.8–3.3/min` early in the trip before surfer HP outscales ram kills (`TripCarRules.cpp:141`), so `3x` produces no more damage than `1x` (still won 8/8 on seeds 1..4 via early knockdowns and `Ram` set progress).

## Preliminary Proposed Numbers (Do Not Edit CSVs — Updated Per Group)

Target band for solo souvenirs (from minute 1 on CoastRoad Medium): `1x` lifts win rate by roughly `+5%` to `+15%` (rarity 0 -> 2) with `~0.5%–2.5%` direct damage share (or equivalent utility/healing), and `3x` stays clearly stronger without guaranteeing 100% solo wins or crippling the player.

| Souvenir | File / Source | Current Numbers | Proposed Numbers | Why (Measured) |
|---|---|---|---|---|
| `SundaeDash` | `TripCurios2.cpp:210,660` | 60s melt; `+50%*Many` fresh, `-20%` melted | **22s** melt; **`+35%*Many`** fresh (cap `1.8x`), **`-25%`** melted | CoastRoad gives ~3 chests/min, so 60s melts only `0.22/m` -> almost permanent `+45%/+90%` dmg at Rarity 1 (`8/8` wins) |
| `FireworkCrate` | `TripCurios2.cpp:182,185-192` | 200 kills, 6s cd, `5+2*(N-1)` rockets, `0.40*P` share, `0.07` self | **350 kills**, **10s cd**, `4+2*(N-1)` rockets, **`0.28*P`** share, **`0.05`** self | `5.99% / 10.35%` of ALL trip damage (`8.9/m`) and `8/8` wins despite `260–310 HP` self-hurt |
| `WaspNest` | `TripCurios2.cpp:132-138` | `0.8s/0.4s` cd, `5+N` targets, `0.13*P` share, `0.015` self | **`1.0s/0.55s`** cd, `5+N` targets, **`0.09*P`** share, **`0.025`** self | `3.19% / 5.97%` dmg share (`48–63/m`) for only `55–58 HP` self-hurt (`8/8` wins) |
| `PaperCrown` | `TripCurios2.cpp:148-154,657` | `+25% DamageTaken`; 3s stun `15+2*N`m every 12s; 0 dmg | **`+12% DamageTaken`**; stun **`3.0+0.5*(N-1)`s** + **`0.18*P`** burst + `+15% Money` | `25%` wins (`-50%`) at 1x; `0.00%` dmg; 3x barely scales (`+4m` radius only) |
| `DiscountGas` | `TripCurios2.cpp:260,263` | `0.45s` fuse, `5.6m`, `0.28*P` share, `0.003` self/bomb | **`0.20s` fuse**, **`7.5m`**, **`0.36*P`** share, **`0.0015`** self/bomb | `155 HP` self-hurt (`34/m`) for only `0.61% / 1.38%` dmg because bombs detonate 9m behind the car |
| `GooseInTheBack` | `TripCurios2.cpp:160-165` | 8s cd, `6.2m` wide lane, `0.34*P` share, `0.03` self every 3rd | **`6.5s` cd**, **`8.0m` wide**, `0.34*P` share, **`0.018`** self every 4th | `93 HP` mean self-hurt (160 HP on full trip) for `0.96% / 0.77%` dmg (`25%` wins at 1x) |
| `PawnShark` | `TripCurios2.cpp:223-233` | 2.2s snap `4.6m`, `0.46*P`; `5` gas money/min rent | **`1.6s`** snap **`6.5m`**, `0.46*P`; **`18`** gas money/min rent | Only `2 HP` self-hurt (CoastRoad earns ~60/m) and modest `1.17% / 1.85%` dmg for Rarity 2 |
| `GlassDuck` | `TripCurios2.cpp:248,661` | `+45%*Many` whole, `-25%` broken (18s) | **`+35%*Many`** whole (cap `1.8x`), **`-15%`** broken (18s) | Solid at 1x (`0.62%` dmg, `1.23` breaks/m), `+90%` dmg at 3x is steep |
| `BlackCat` | `TripCurios2.cpp:301-303` | `0.06` self if crossed; `19m`, `0.50*P` burst if dodged | `0.05` self; `19m`, **`0.40*P`** burst | `3.83%` dmg at 3x; good risk/reward (`65–83 HP` self), slight trim on 3x burst |
| `Megaphone` | `TripCurios2.cpp:269-273,658` | `+20% Crowd`, 10s cd lane `0.18*P` + 2.8s stun | Keep (`+20% Crowd`, bump `0.18 -> 0.22`) | Already right in band (`75% / 75%`, `0.41% / 0.86%` dmg, `dHeal -204 / -320 HP`) |

## Measured Results (Updated Per Batch)

Baseline (`None x0`, n=40): **75.0% wins** (30/40), mean damage 6213090084, mean total healed 661 HP. Coverage: **33/140** souvenir configs with >=4 seeds, **0/140** with 40 seeds.

| Souvenir | R | Sets | n(1/3) | 1x Win% (Δ) | 1x Dmg% | 1x Trig/m | 1x Heal | 1x Self | 3x Win% (Δ) | 3x Dmg% | 3x Trig/m | 3x Heal | 3x Self |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `WaspNest` | 2 | Animals | 4/4 | 100.0% (+25.0) | 3.19% | 63.27 | 0 | 55 | 100.0% (+25.0) | 5.97% | 47.56 | 0 | 58 |
| `PaperCrown` | 2 | Party | 4/4 | 25.0% (-50.0) | 0.00% | 4.95 | 0 | 0 | 75.0% (+0.0) | 0.00% | 4.98 | 0 | 0 |
| `GooseInTheBack` | 1 | Animals | 4/4 | 25.0% (-50.0) | 0.96% | 7.43 | 0 | 93 | 100.0% (+25.0) | 0.77% | 7.47 | 0 | 93 |
| `FireworkCrate` | 2 | Fire | 4/4 | 100.0% (+25.0) | 5.99% | 8.81 | 0 | 260 | 100.0% (+25.0) | 10.35% | 8.98 | 0 | 310 |
| `SundaeDash` | 1 | Speed | 4/4 | 100.0% (+25.0) | 0.00% | 2.95 | 0 | 0 | 100.0% (+25.0) | 0.00% | 2.91 | 0 | 0 |
| `PawnShark` | 2 | Water,Animals | 4/4 | 75.0% (+0.0) | 1.17% | 7.41 | 0 | 2 | 50.0% (-25.0) | 1.85% | 8.35 | 0 | 2 |
| `GlassDuck` | 2 | Weird | 4/4 | 100.0% (+25.0) | 0.62% | 2.44 | 0 | 0 | 75.0% (+0.0) | 2.01% | 3.06 | 0 | 0 |
| `DiscountGas` | 1 | Fire | 4/4 | 75.0% (+0.0) | 0.61% | 33.93 | 0 | 155 | 75.0% (+0.0) | 1.38% | 34.27 | 0 | 155 |
| `Megaphone` | 1 | Speed | 4/4 | 75.0% (+0.0) | 0.41% | 5.96 | 0 | 0 | 75.0% (+0.0) | 0.86% | 5.97 | 0 | 0 |
| `BlackCat` | 2 | Animals,Weird | 4/4 | 100.0% (+25.0) | 0.74% | 1.26 | 0 | 83 | 75.0% (+0.0) | 3.83% | 1.30 | 0 | 65 |
| `JackInTheBox` | 1 | Party | 4/0 | 100.0% (+25.0) | 0.56% | 4.97 | 0 | 0 | - | - | - | - | - |
| `LawnSprinkler` | 1 | Water | 4/4 | 100.0% (+25.0) | 0.86% | 27.64 | 0 | 0 | 100.0% (+25.0) | 1.48% | 45.15 | 0 | 0 |
| `Tuba` | 1 | Party | 4/4 | 100.0% (+25.0) | 1.40% | 6.65 | 0 | 0 | 100.0% (+25.0) | 2.52% | 6.64 | 0 | 0 |
| `FortuneCookie` | 1 | Weird | 4/4 | 75.0% (+0.0) | 0.03% | 2.25 | 46 | 0 | 100.0% (+25.0) | 0.02% | 2.28 | 11 | 0 |
| `YoYo` | 1 | Air | 4/4 | 75.0% (+0.0) | 0.99% | 11.97 | 0 | 0 | 50.0% (-25.0) | 0.72% | 11.96 | 0 | 0 |
| `WateringCan` | 1 | Water | 4/4 | 100.0% (+25.0) | 0.00% | 9.61 | 122 | 0 | 75.0% (+0.0) | 0.00% | 9.36 | 148 | 0 |
| `Dominoes` | 1 | Ram | 4/4 | 100.0% (+25.0) | 0.07% | 3.26 | 0 | 0 | 100.0% (+25.0) | 0.06% | 2.82 | 0 | 0 |
