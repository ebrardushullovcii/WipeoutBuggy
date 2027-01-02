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

## Method & Attribution Notes

- **Baseline & isolation:** Both `None x0` and every souvenir run clear `T->Meta.Souvenirs` at trip start (removing `NanaNitro`'s starting `JerryCan` and the beginner `SecondSpare`) before calling `T->Meta.Give(*T, SouvName, Copies)`. Chests and level-ups run normally during the trip so `Luck`, `SpareKey`, `GoldenTicket`, `FortuneCookie`, `DiscoKeychain`, and `SundaeDash` behave as in real play.
- **Buggy `Water At4` set synergy note:** `Buggy` starts with `PersonalWave` (`Water`), `SidewaysSplash` (`Water`), and car set `Water` (3/4). Giving any of the 7 `Water` souvenirs (`SnowGlobe`, `PicnicBox`, `BeachTowel`, `RustyAnchor`, `LawnSprinkler`, `WateringCan`, `PawnShark`) immediately activates `Water At4` ("A breaker rolls out ahead of the car every 9 seconds") from minute 1. Their win-rate lift includes that real in-game set trigger.
- **Damage share attribution:**
  - Direct hits credited to `Dealt[SouvName]` (`TripStunts`, `TripCurios`, `TripCurios2`).
  - `HotSauce`, `NitroSticker`, and `ThermosFlask` set `S->BurnBy = INDEX_NONE`, crediting burn ticks to `Dealt[NAME_None]`; `ThermosFlask` puddles (`FTripPush::FPool`) credit to `Dealt["Ranks"]`. For those three, baseline mean `noneDealt` / `ranksDealt` is subtracted to isolate their damage share.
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

## Measured Results (Updated Per Batch)

Baseline (`None x0`, n=40): **75.0% wins** (30/40), mean damage 6213090084, mean total healed 661 HP. Coverage: **6/140** souvenir configs with >=4 seeds, **0/140** with 40 seeds.

| Souvenir | R | Sets | n(1/3) | 1x Win% (Δ) | 1x Dmg% | 1x Trig/m | 1x Heal | 1x Self | 3x Win% (Δ) | 3x Dmg% | 3x Trig/m | 3x Heal | 3x Self |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `WaspNest` | 2 | Animals | 4/4 | 100.0% (+25.0) | 3.19% | 63.27 | 0 | 55 | 100.0% (+25.0) | 5.97% | 47.56 | 0 | 58 |
| `PaperCrown` | 2 | Party | 4/4 | 25.0% (-50.0) | 0.00% | 4.95 | 0 | 0 | 75.0% (+0.0) | 0.00% | 4.98 | 0 | 0 |
| `GlassDuck` | 2 | Weird | 4/4 | 100.0% (+25.0) | 0.62% | 2.44 | 0 | 0 | 75.0% (+0.0) | 2.01% | 3.06 | 0 | 0 |
