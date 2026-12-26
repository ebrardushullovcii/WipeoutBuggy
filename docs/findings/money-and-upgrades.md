# Money and Upgrades — Partial Wrap-Up Report

**Status:** Partial measurement wrapped up without running remaining batches (26 December 2026). **Missing batches (not played):** `Ski` Batch B (`Ski_WideLow`, `Ski_SaveLate`, `Ski_SaveBank`, `Ski_SpendBlind`), all 8 `Moon` variants (`Moon_*`), and all 7 `Coast` garage-point & extreme-choice controls (`Coast_Garage0_Balanced`, `Coast_Garage2_Balanced`, `Coast_Garage0_AllCar`, `Coast_Garage2_AllCar`, `Coast_UltraTall4`, `Coast_SaveTooLate18`, `Coast_PureTowers_NoLoot`).

---

## Run Provenance & One-Command Rerun

- **One-command rerun (full 71 variants × 4 seeds = 284 rounds):**
  ```bash
  python3 harness/money_upgrades_bench.py --fps 120 -n 4
  ```
- **Scenario & runner:** `harness/scenarios/money-and-upgrades.txt`, `harness/money_upgrades_bench.py`
- **Saved raw results (208 completed rounds, 52 variants):**
  - `harness/counts/money-and-upgrades/rounds.jsonl` (all 208 finished round records)
  - `harness/counts/money-and-upgrades/summary.json` (machine-readable summary produced by `money_upgrades_bench.py --show --fps 120 -n 4 --json`)
- **Measured commit:** `73228711` (`next` after PR #409) + local `harness/Rounds.cpp` fix for the `"second"` timing-field collision (rebased onto `3786e36e` on this wrap-up branch).
- **Important harness caveat:** These 208 rounds ran on `73228711`, **before** PR #430/#434 loaded full model data for bosses, special enemies, merged towers, and thrown items into the harness. No `RampTower` was used in any plan; every plan's exact tower loadout is listed below.
- **Settings:** `fps: 120`, `difficulty: Medium`, `waves: all` (30 waves), `car: Buggy`, `driver: NanaNitro`, `garage: 1` (3,940 Garage Points: Engine 7, Armor 7, Suspension 6, Tires 6), `skill: 0.85`, `careless: 0`, `seeds: 1..4` (4 seeds per map/plan).
- **No game values changed:** `data/*.csv` and `Game/Source/` were not modified.

---

## Executive Summary (From the 6 Complete Maps + Ski Batch A)

1. **Two spending plans are completely dead (0% wins across every tested map):**
   - **`AllCar` (0 towers, 100% car combat & chests):** **0/28 wins (0%)**, average wave **7.46** (range 5–14), **109.5%** of earned XP left unspent (starting purse + earned XP never spent). Fails on every single map (`Coast` 8.0w, `Redwater` 11.0w, `Dam` 6.0w, `Ship` 7.2w, `Corn` 6.0w, `Airport` 8.2w, `Ski` 5.8w).
   - **`AllTowers` (0 chests, `fight 0.02`, pure tower building):** **0/28 wins (0%)**, average wave **18.07** (range 13–30), car damage share drops to **12%** vs **34–39%** for viable plans. Giving up car weapons/chests starves total DPS and collapses in mid-to-late waves despite building 22–27 towers.
2. **Blind/random spending (`SpendBlind`) is near-dead:** **1/24 wins (4%)** across the 6 complete maps (average wave **20.00**, tank left **2.9%**), only winning once on `Coast` (25%).
3. **No single fixed plan dominates every map:**
   - Across the **6 complete maps** (apples-to-apples, 24 rounds per plan), **`Balanced`** (**4/24 = 17%**, avg **23.12w**, avg tank left **20.3%**) and **`SaveLate`** (**4/24 = 17%**, avg **21.67w**, tank **6.0%**) tie for the most wins, with **`Balanced`** winning another **1/4** on `Ski` (**5/28 = 18%** overall) and holding the highest average remaining tank HP by a wide margin.
   - **`WideLow`** achieved the highest 6-map average wave (**23.29w**, 3/24 wins) — but note a real economy interaction: even with `full towers 0`, free tower-bar upgrades (`Game/Source/WipeoutBuggy/RoundGame.cpp:1487`, `RoundTest.cpp:462`) push towers past Tier 3, after which `harness/Rounds.cpp` (`bGoesOn = Max(Tier[0], Tier[1]) > 3`) pays to finish them (~5 full towers by wave 30).
   - **`FewHigh`** (cap 8 maxed towers) wins on chokepoint maps (`Coast` 2/4, `Dam` 1/4) and pushes deep on `Airport` (26.0w), but leaves **24.2–25.2% of all earned XP unspent** once its 8 towers reach `6/2`, and collapses on wider multi-lane maps (`Ship` 18.8w, `Corn` 19.8w).
   - **`SaveBank`** (adding Clamantha / `Bank` with `likes Bank 1.05`) pays off on `Coast` (**2/4**, 26.0w, 5.8 banks, 20,968 XP earned) and `Airport` (**1/4**, 23.0w, 5.0 banks, 15,556 XP earned), but **hurts** on the other four complete maps (`Redwater` 19.5w, `Dam` 18.8w, `Ship` 21.2w, `Corn` 19.5w — all 0/4 wins, averaging only 2.0–2.8 banks and 427–6,812 Bank damage while diluting early combat slots).

---

## Apples-to-Apples Ranking: 6 Complete Maps Pooled (192 Rounds, 24/Plan)

Maps included: `Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, `Airport` (seeds 1–4 each, 120 FPS).

| Rank | Plan | Wins | Win% (95% Wilson CI) | Avg Wave (min–max) | Tank Left% | End Towers (Full/Half) | Car Dmg% | XP Earned | Unspent XP% | Wrecks / Tank Bursts |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **Balanced** | 4/24 | 17% (7–36%) | 23.12 (14–30) | 20.3% | 24.6 (6/18) | 34% | 13,143 | 3.0% | 4w / 16t |
| 2 | **SaveLate** | 4/24 | 17% (7–36%) | 21.67 (10–30) | 6.0% | 26.0 (5/21) | 35% | 11,900 | 9.9% | 0w / 20t |
| 3 | **WideLow** | 3/24 | 12% (4–31%) | 23.29 (14–30) | 8.4% | 34.0 (5/28) | 36% | 13,477 | 5.0% | 1w / 20t |
| 4 | **FewHigh** | 3/24 | 12% (4–31%) | 22.96 (11–30) | 7.9% | 7.1 (7/0) | 39% | 12,561 | 25.2% | 1w / 20t |
| 5 | **SaveBank** | 3/24 | 12% (4–31%) | 21.33 (15–30) | 9.8% | 22.9 (7/16) | 34% | 12,476 | 1.6% | 2w / 19t |
| 6 | **SpendBlind** | 1/24 | 4% (1–20%) | 20.00 (13–30) | 2.9% | 21.8 (2/20) | 23% | 9,444 | 1.0% | 1w / 22t |
| 7 | **AllTowers** | 0/24 | 0% (0–14%) | 18.25 (13–30) | 3.3% | 24.3 (3/21) | 13% | 8,248 | 2.9% | 2w / 22t |
| 8 | **AllCar** | 0/24 | 0% (0–14%) | 7.75 (5–14) | 0.0% | 0.0 (0/0) | 100% | 2,061 | 109.2% | 0w / 24t |

### Partial Map 7 (`Ski` Batch A — 4 of 8 Plans Completed, 16 Rounds)

| Variant | Wins | Avg Wave (min–max) | Tank Left% | End Towers (Full/Half) | Unspent XP% |
|---|---:|---:|---:|---:|---:|
| `Ski_Balanced` | 1/4 (25%) | 23.00 (16–30) | 17.6% | 24.0 (7/17) | 2.0% |
| `Ski_FewHigh` | 0/4 (0%) | 22.00 (14–25) | 7.3% | 7.2 (7/0) | 18.1% |
| `Ski_AllTowers` | 0/4 (0%) | 17.00 (14–23) | 0.0% | 22.2 (2/19) | 5.3% |
| `Ski_AllCar` | 0/4 (0%) | 5.75 (5–6) | 0.0% | 0.0 (0/0) | 111.3% |

*(Missing on `Ski`: `Ski_WideLow`, `Ski_SaveLate`, `Ski_SaveBank`, `Ski_SpendBlind`.)*

---

## Per-Map Matrix (Win% / Avg Wave)

| Plan | Coast | Redwater | Dam | Ship | Corn | Airport | Ski (partial) | Moon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Balanced** | 25% / 21.0w | **0% / 25.5w** | 0% / 22.8w | 0% / 22.5w | **50% / 28.0w** | 25% / 19.0w | **25% / 23.0w** | missing |
| **SaveLate** | **50% / 28.2w** | 0% / 21.0w | 0% / 22.0w | **25% / 18.2w** | 25% / 22.0w | 0% / 18.5w | missing | missing |
| **WideLow** | 50% / 26.8w | 0% / 22.8w | 0% / 27.0w | 0% / 20.0w | 25% / 25.5w | 0% / 17.8w | missing | missing |
| **FewHigh** | 50% / 25.0w | 0% / 23.0w | **25% / 25.2w** | 0% / 18.8w | 0% / 19.8w | 0% / 26.0w | 0% / 22.0w | missing |
| **SaveBank** | 50% / 26.0w | 0% / 19.5w | 0% / 18.8w | 0% / 21.2w | 0% / 19.5w | **25% / 23.0w** | missing | missing |
| **SpendBlind** | 25% / 20.0w | 0% / 21.2w | 0% / 17.5w | 0% / 24.5w | 0% / 21.8w | 0% / 15.0w | missing | missing |
| **AllTowers** | 0% / 20.8w | 0% / 17.0w | 0% / 19.8w | 0% / 19.0w | 0% / 17.2w | 0% / 15.8w | 0% / 17.0w | missing |
| **AllCar** | 0% / 8.0w | 0% / 11.0w | 0% / 6.0w | 0% / 7.2w | 0% / 6.0w | 0% / 8.2w | 0% / 5.8w | missing |

---

## Towers Each Result Rests On (No `RampTower` Used)

Mean tower damage per round by tower kind across all completed rounds for each plan:

- **`Balanced` (28 rounds):** `[WaterCannon, Freezer, GiantFan, LightningTower]` — `WaterCannon` 2,593,276 | `Freezer` 786,686 | `GiantFan` 465,893 | `LightningTower` 166,521
- **`SaveLate` (24 rounds):** `[WaterCannon, Freezer, GiantFan, LightningTower]` — `WaterCannon` 3,155,369 | `GiantFan` 339,749 | `Freezer` 137,224 | `LightningTower` 124,127
- **`WideLow` (24 rounds):** `[WaterCannon, Freezer, GiantFan, LightningTower]` — `WaterCannon` 2,714,640 | `Freezer` 625,322 | `GiantFan` 348,318 | `LightningTower` 246,140
- **`SaveBank` (24 rounds):** `[WaterCannon, Freezer, GiantFan, LightningTower, Bank]` — `WaterCannon` 1,730,433 | `Freezer` 414,498 | `LightningTower` 212,630 | `GiantFan` 146,038 | `Bank` 41,472
- **`FewHigh` (28 rounds):** `[WaterCannon, Freezer, GiantFan, LightningTower]` — `WaterCannon` 2,334,158 | `Freezer` 279,180 | `LightningTower` 238,925 | `GiantFan` 88,678
- **`SpendBlind` (24 rounds):** `[WaterCannon, Freezer, GiantFan, LightningTower]` — `WaterCannon` 750,742 | `Freezer` 256,304 | `LightningTower` 95,582 | `GiantFan` 79,073
- **`AllTowers` (28 rounds):** `[WaterCannon, Freezer, GiantFan, LightningTower]` — `WaterCannon` 421,611 | `Freezer` 385,842 | `LightningTower` 72,180 | `GiantFan` 70,403
- **`AllCar` (28 rounds):** `none (0 towers)` — 0 tower damage

---

## Harness Bug Found (Fixed on This Wrap-Up Branch, Not Yet in `next`)

- **File & lines (on `next` `3786e36e`):** `harness/Rounds.cpp:242` (`Become`) and `harness/Rounds.cpp:346` (`Shop`), triggered by `harness/scenario.py:348`.
- **What went wrong:** Any scheduled mid-round player change (`in wave 12: player: planner, ...`, used by all `*_SaveLate` variants) has `"second": 0.0` (the wave-timing offset) attached to the action JSON by `harness/scenario.py:348`. When `Do()` passed the action object to `Become(A)`, line 242 checked `if (P->HasField(TEXT("second"))) Second = FName(*Text(P, TEXT("second")));`, turning numeric `0.0` into `Second = FName("0")` (preferred second tower). Under `place: smart`, `Kind()` returned `"0"`, `Square("0")` picked a valid site, and line 346 dereferenced `FGameData::Get().Tower(PlanType)->BuildXp` on `nullptr` (`SIGSEGV` / signal 11 on all 4 seeds of `Coast_SaveLate`).
- **Fix included on this wrap-up branch (`harness/Rounds.cpp`):** Only set `Second` when `Text(P, TEXT("second"))` matches a real tower in `FGameData::Get().Tower(...)`, and null-check `Tower(PlanType)` before reading `BuildXp` in `Shop()`. Verified on all 24 `*_SaveLate` rounds run across 6 maps (0 crashes).

---

## Between-Round Garage Costs (Static Table Reference Only — Not Yet Played)

Exact Buggy Garage Point costs computed from `data/garage_upgrades.csv` and `Game/Source/WipeoutBuggy/CarModels.cpp:137`:

- `garage: 0` (all L0): **0 pts**
- `garage: 1` (Engine 7, Armor 7, Suspension 6, Tires 6): **3,940 pts** (38% of max cost)
- `garage: 2` (all L10): **10,440 pts** (+6,500 pts over `garage: 1`)

The `Coast_Garage0_*` and `Coast_Garage2_*` variants in `harness/scenarios/money-and-upgrades.txt` were **not played** before wrap-up.

---

## What Was Tested and What Was Not Tested

- **Tested (headless Linux C++ harness at 120 FPS, `73228711` + `Rounds.cpp` fix):**
  - 208 completed rounds across 52 variants (seeds 1–4): all 8 core spending plans on `Coast`, `Redwater`, `Dam`, `Ship`, `Corn`, and `Airport` (192 rounds), plus `Ski_Balanced`, `Ski_FewHigh`, `Ski_AllTowers`, and `Ski_AllCar` (16 rounds).
  - `harness/Rounds.cpp` `"second"` fix verified on `73228711` (all 24 `*_SaveLate` rounds completed cleanly).
- **Not tested / missing:**
  - `Ski` Batch B (`Ski_WideLow`, `Ski_SaveLate`, `Ski_SaveBank`, `Ski_SpendBlind` — 16 rounds).
  - All 8 `Moon` variants (`Moon_*` — 32 rounds).
  - All 7 `Coast` controls (`Coast_Garage0_Balanced`, `Coast_Garage2_Balanced`, `Coast_Garage0_AllCar`, `Coast_Garage2_AllCar`, `Coast_UltraTall4`, `Coast_SaveTooLate18`, `Coast_PureTowers_NoLoot` — 28 rounds).
  - Re-running on `3786e36e` (after PR #430/#434 model-data loading) or compiling `harness/Rounds.cpp` on `3786e36e`.
  - Unreal Engine Editor / Windows MSVC build.
