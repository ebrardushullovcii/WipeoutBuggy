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

## Measured Results (Updated Per Batch)

Baseline (`None x0`, n=40): **75.0% wins** (30/40), mean damage 6213090084, mean total healed 661 HP. Coverage: **24/140** souvenir configs with >=4 seeds, **0/140** with 40 seeds.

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
| `LawnSprinkler` | 1 | Water | 4/4 | 100.0% (+25.0) | 0.86% | 27.64 | 0 | 0 | 100.0% (+25.0) | 1.48% | 45.15 | 0 | 0 |
| `Tuba` | 1 | Party | 4/4 | 100.0% (+25.0) | 1.40% | 6.65 | 0 | 0 | 100.0% (+25.0) | 2.52% | 6.64 | 0 | 0 |
