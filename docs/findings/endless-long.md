# Endless, very long (150+ waves)

**Findings by an agent, 25 December 2026.** Not decided by the owner; nothing in `data/` or gameplay rules was changed here. Measured on `next` (commits `842b0c5b`–`45dff962`) across all 8 maps (`Airport`, `Coast`, `Corn`, `Dam`, `Moon`, `Redwater`, `Ship`, `Ski`) using the headless C++ harness (`harness/build/play`) with `seed = 1`, `Waves = Normal` (30 base waves + 155 endless waves to wave 185, plus a deep push to wave 271 on `Coast` and direct `EndlessWave` / `Spawn` / `Hurt` scans up to wave 1200 on `Medium` and `Hard`).

Related container-pruning fixes already opened as separate pull requests into `next` (under review):
- [PR #343](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/343) — prune removed surfer IDs from `FChainRings::Members` (`ChainRings.cpp`)
- [PR #344](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/344) — prune expired entries from `AArsenal::BurnRest` (`ArsenalWeapons.cpp`)
- [PR #345](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/345) — prune expired entries from `WeaponSunscreen` `Rested` (`WeaponSunscreen.cpp`)
- [PR #348](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/348) — prune expired entries from `AirportTrick` `Grumpy` (`AirportTrick.cpp`)
- [PR #349](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/349) — prune removed surfer IDs in `CornTrick`, `NorbertAct`, and `ToppsAct`
- *(Already merged in PR #325: O(1) head-index pop for `ARoundGame::Queue`, replacing the O(N) `Queue.RemoveAt(0)`.)*

---

## Findings, worst first

### 1. Exponential enemy count growth (`EndlessCountGrowth = 1.05`) freezes wave starts, exhausts RAM, and overflows `int32`

- **Code:**
  - `data/rules.csv:47`: `EndlessCountGrowth,1.05`
  - `Game/Source/WipeoutBuggy/GameData.cpp:327` (`FGameData::EndlessWave`): `G.Count = FMath::RoundToInt(G.Count * FMath::Pow(Rule("EndlessCountGrowth"), Extra));`
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:363, 373-389, 394` (`ARoundGame::StartWave`): expands every group into individual `FGroup` entries in `Queue`, sums `WaveSize += Count` in `int32`, and sorts the entire `Queue` (`O(M log M)`).
  - `Game/Source/WipeoutBuggy/Nonstop.cpp:31-38` (`FNonstop::IsNearlyOver`): compares `Left <= WaveSize * ...`; a negative `WaveSize` makes every endless wave immediately "nearly over".
- **Why it breaks:** Multiplying enemy counts by $1.05^{\text{Extra}}$ without a cap multiplies `Queue.Num()` by $1.05\times$ every wave (~$1{,}925\times$ at wave 185, ~$121{,}740\times$ at wave 270). Even though `Crowd` caps live surfers in play (`MAX_SURFERS`), `StartWave` still allocates, pushes, and sorts millions of `FGroup` structs on the game thread, causing multi-second freezes and gigabyte allocations before `int32` wraps negative around wave 296–324.
- **Per-map measurements (`Medium`, `seed = 1`, 30 base waves + 155 endless waves to wave 185, 28 s/wave):**

| Map | Wave `StartWave` ≥ 10 ms | Wave 185 `StartWave` | Wave 185 avg / max tick | RSS w30 → w185 (Δ) | Wave 185 `Queue` peak | Wave 185 `WaveSize` | Wave 185 `NextId` |
|---|---|---|---|---|---|---|---|
| `Dam` | **w109** (+79) | `76.8 ms` | `1.552 / 45.3 ms` | `207 → 257 MB` (`+51 MB`) | `683,153` | `7,765,725` | `350,283` |
| `Moon` | **w150** (+120) | `69.3 ms` | `1.494 / 41.8 ms` | `153 → 215 MB` (`+62 MB`) | `679,390` | `7,788,819` | `447,528` |
| `Coast` | **w150** (+120) | `56.4 ms` | `0.982 / 19.3 ms` | `192 → 236 MB` (`+44 MB`) | `504,296` | `7,650,250` | `328,841` |
| `Airport` | **w155** (+125) | `53.2 ms` | `1.519 / 19.2 ms` | `158 → 196 MB` (`+39 MB`) | `497,634` | `7,228,763` | `300,174` |
| `Redwater` | **w155** (+125) | `52.7 ms` | `1.228 / 19.8 ms` | `165 → 206 MB` (`+42 MB`) | `446,095` | `5,519,728` | `325,307` |
| `Corn` | **w127** (+97) | `46.2 ms` | `1.729 / 21.8 ms` | `157 → 195 MB` (`+39 MB`) | `476,694` | `6,393,492` | `303,567` |
| `Ski` | **w160** (+130) | `42.0 ms` | `1.071 / 14.1 ms` | `162 → 199 MB` (`+37 MB`) | `399,466` | `5,800,719` | `256,562` |
| `Ship` | **w165** (+135) | `30.9 ms` | `1.046 / 17.5 ms` | `154 → 189 MB` (`+35 MB`) | `281,441` | `4,364,972` | `200,065` |

- **Deep push (`Coast`, `Hard`, `seed = 1`, waves 30 → 271):**

| Wave (Endless +N) | `StartWave` | Avg / Max tick | RSS | `Queue` peak | `WaveSize` |
|---|---|---|---|---|---|
| w30 (+0) | `0.8 ms` | `0.369 / 8.8 ms` | `190 MB` | `314` | `4,771` |
| w100 (+70) | `1.3 ms` | `0.365 / 1.7 ms` | `197 MB` | `9,571` | `145,138` |
| w150 (+120) | `10.7 ms` | `0.445 / 5.3 ms` | `205 MB` | `109,709` | `1,664,301` |
| w185 (+155) | `70.0 ms` | `0.540 / 22.0 ms` | `228 MB` | `605,154` | `9,180,300` |
| w200 (+170) | `177.2 ms` | `0.957 / 64.5 ms` | `252 MB` | `1,258,069` | `19,085,167` |
| w220 (+190) | `528.5 ms` | `2.107 / 189.9 ms` | `315 MB` | `3,338,021` | `50,638,578` |
| w240 (+210) | `1,649.1 ms` | `5.176 / 518.1 ms` | `410 MB` | `8,856,753` | `134,359,091` |
| w260 (+230) | `4,570.1 ms` | `12.990 / 1,355.8 ms` | `746 MB` | `23,499,577` | `356,494,358` |
| w268 (+238) | `4,513.7 ms` | `28.072 / 2,960.8 ms` | `894 MB` | `21,446,638` | `224,727,173` |
| w270 (+240) | **`9,105.2 ms`** | `23.777 / 2,501.3 ms` | **`1,084 MB`** | **`38,278,318`** | `580,691,473` |

- **Exact `int32` overflow waves per map (`seed = 1`, direct `EndlessWave` / `StartWave` scan):**

| Map | `WaveSize < 0` (`Hard`) | `G.Count * EnemyCount` wraps → `1` (`Hard`) | `GameData.cpp:327` `G.Count` → `INT32_MIN` (`Medium` & `Hard`) |
|---|---|---|---|
| `Dam` | **w296** (+266) | **w309** (+279) | **w312** (+282) |
| `Moon` | **w296** (+266) | **w309** (+279) | **w312** (+282) |
| `Coast` | **w299** (+269; `Medium` w304) | **w309** (+279) | **w310** (+280) |
| `Airport` | **w300** (+270) | **w310** (+280) | **w314** (+284) |
| `Corn` | **w304** (+274) | **w315** (+285) | **w319** (+289) |
| `Redwater` | **w305** (+275) | **w317** (+287) | **w320** (+290) |
| `Ski` | **w305** (+275) | **w315** (+285) | **w319** (+289) |
| `Ship` | **w310** (+280) | **w320** (+290) | **w324** (+294) |

*(Note: Unreal's x64 `FMath::RoundToInt` uses `_mm_cvtss_si32(x + x + 0.5f) >> 1`, which wraps `int32` at `2^30` — roughly 14 waves earlier (~w295 on `Coast`/`Dam`/`Moon`) than the harness's `std::lround`.)*

---

### 2. Exponential health & damage growth (`1.16` / `1.08`) overflows `float` to `+inf`, then `-nan`, making surfers immortal

- **Code:**
  - `data/rules.csv:46, 48`: `EndlessHealthGrowth,1.16`, `EndlessDamageGrowth,1.08`
  - `Game/Source/WipeoutBuggy/GameData.cpp:323-324` (`FGameData::EndlessWave`): `W.HealthMultiplier = Last.HealthMultiplier * FMath::Pow(1.16f, Extra);`, `W.DamageMultiplier = Last.DamageMultiplier * FMath::Pow(1.08f, Extra);`
  - `Game/Source/WipeoutBuggy/Crowd.cpp:563` (`ACrowd::Spawn`): `S.Health = S.MaxHealth = S.Info->Health * HealthScale;`
  - `Game/Source/WipeoutBuggy/Crowd.cpp:1376-1382` (`ACrowd::Hurt`): `const float Real = FMath::Min(S.Health, Damage); S.Health -= Real; ... if (S.Health <= 0.001f && !Special.Saves(S)) Beat(S, From);`
  - `Game/Source/WipeoutBuggy/EndlessReactions.cpp:181` (`AEndless::Harm`): `Round->Crowd()->Hurt(S, S.MaxHealth * Share * ..., From);` (also `Freezer` Shatter and `SkiTrick` Avalanche `% MaxHealth` hits)
  - `Game/Source/WipeoutBuggy/RoundGame.cpp:800-818` (`ARoundGame::OnHit`): `const float Share = Real / FMath::Max(S.MaxHealth, 0.01f) * ...; T->Feed(Share + Credit);`
- **Why it breaks:** Once `S.MaxHealth` hits `float` `+inf`, any `% MaxHealth` hit (`AEndless::Harm`, Shatter, Avalanche) passes `Damage = +inf`. In `ACrowd::Hurt`:
  1. `Real = FMath::Min(+inf, +inf) = +inf`
  2. `S.Health -= Real` computes `(+inf) - (+inf) = -nan`
  3. `S.Health <= 0.001f` evaluates to **`false` forever** — the surfer becomes permanently immortal and the wave can never finish by combat.
  4. `OnHit` computes `Share = (+inf) / (+inf) = -nan` and feeds `-nan` into `ATowerActor::Earned`, while `News.TowerDamage`, `News.DoneBy`, and `News.TowerBy` become `+inf`.
- **Exact overflow waves per map (`seed = 1`, direct `EndlessWave` / `Spawn` / `Hurt` scan):**

| Map | Boss `S.MaxHealth == +inf` (`Hard` / `Medium`) | Regular enemy `S.MaxHealth == +inf` (`Hard` / `Medium`) | `HealthMultiplier == +inf` | `TankDamage * Hits == +inf` (`Hard` / `Medium`) | `DamageMultiplier == +inf` |
|---|---|---|---|---|---|
| `Coast` | **w550** / **w550** | **w557** / **w559** | **w597** | **w1115** / **w1120** | **w1174** |
| `Dam` | **w550** / **w555** | **w559** / **w561** | **w600** | **w1115** / **w1125** | **w1175** |
| `Corn` | **w550** / **w555** | **w559** / **w560** | **w599** | **w1115** / **w1120** | **w1174** |
| `Airport` | **w550** / **w555** | **w560** / **w562** | **w600** | **w1115** / **w1120** | **w1174** |
| `Ski` | **w550** / **w555** | **w560** / **w562** | **w600** | **w1115** / **w1120** | **w1174** |
| `Moon` | **w550** / **w555** | **w561** / **w563** | **w601** | **w1115** / **w1125** | **w1175** |
| `Redwater` | **w555** / **w560** | **w557** / **w559** | **w597** | **w1115** / **w1120** | **w1174** |
| `Ship` | **w555** / **w560** | **w564** / **w567** | **w604** | **w1120** / **w1130** | **w1174** |

---

### 3. Unbounded per-surfer / per-wave containers that only grow across endless waves

Five unbounded surfer-ID maps/sets already have PRs open (#343, #344, #345, #348, #349). The remaining monotonic containers observed during the 155-wave runs and code audit are:

1. **`FNewerEnemies::Robbed`** (`Game/Source/WipeoutBuggy/NewerEnemies.cpp:73, 133`) — `TSet<int32>` of leader surfer IDs that reached the tank; never pruned until round reset (`Reset()` at line 46). *(Deferred from our PR batch to avoid overlapping open PR #327.)*
2. **`ARoundGame::Waves`** (`Game/Source/WipeoutBuggy/RoundGame.cpp:697`) — grows by 1 full `FWaveInfo` per endless wave (186 entries at w185) and keeps every past wave definition for the whole round.
3. **`ARoundGame::MainRoads`** (`Game/Source/WipeoutBuggy/RoundGame.cpp:333`) — `TMap<int32, int32>` grows by 1 entry per endless wave (156 entries at w185); only `OfWave - 1` is ever consulted (`line 316`).
4. **`ALootField::Picks`** (`Game/Source/WipeoutBuggy/LootField.cpp:274, 287`) — `TArray<FString>` keeps a log string for every chest pick and merge for the entire round.
5. **`ABuggyPawn::Troubles`** (`Game/Source/WipeoutBuggy/BuggyPawn.cpp:595`) — `TArray<FString>` appends a string on every vehicle trouble event and is never bounded.
6. **`FMergedAct::Joined`** (`Game/Source/WipeoutBuggy/MergedTowers.cpp:534`) — `TSet<int32>` of boss surfer IDs that joined a merged-tower show; never pruned as bosses die across endless boss waves (every 5 waves).
7. **`SmallRedwater` `Rested`** (`Game/Source/WipeoutBuggy/SmallRedwater.cpp:328, 379`) — `TMap<int32, double>` stores `Clock + 5.0` per knocked surfer ID and is only cleared when the Redwater trick resets (`lines 199, 261`), not as entries expire.
8. **`UPlayLog` JSONL file** (`Game/Source/WipeoutBuggy/PlayLog.cpp:518-525`) — appends every event to disk with no file size cap. Across 155 endless waves (`ev185`, `seed = 1`), `playlog.jsonl` reaches **4.9–5.0 MB** on every map (~32 KB/wave).

Measured growth of the two largest live-round maps (`Chains.Members` fixed in PR #343, `BurnRest` fixed in PR #344) during the 155-wave `ev185` (`Medium`, `seed = 1`) run before those fixes:

| Map | `FChainRings::Members` at w185 (first leak wave) | `AArsenal::BurnRest` at w185 (first > 200 wave) | `playlog.jsonl` at w185 |
|---|---|---|---|
| `Redwater` | `121` (w31) | `2,977` (w44) | `4.9 MB` |
| `Airport` | `103` (w31) | `1,759` (w40) | `4.9 MB` |
| `Ski` | `100` (w31) | `1,577` (w36) | `4.9 MB` |
| `Corn` | `121` (w31) | `596` (w36) | `5.0 MB` |
| `Moon` | `93` (w31) | `352` (w37) | `4.9 MB` |
| `Coast` | `69` (w31) | `143` (w37) | `4.9 MB` |
| `Dam` | `46` (w31) | `103` (w36) | `4.9 MB` |
| `Ship` | `0` (`-`) | `3` (w43) | `4.9 MB` |

---

### 4. Secondary findings noticed during endless testing

1. **`RoundClock::SendHome` resets `NextId = 1` mid-round** (`Game/Source/WipeoutBuggy/RoundClock.h:13-18`, `Game/Source/WipeoutBuggy/Crowd.cpp:515`): if `SendHome` is invoked while any per-surfer ID map/set still holds old IDs (`Robbed`, `BurnRest`, `Rested`, `Grumpy`, `Joined`, etc.), newly spawned surfers reuse IDs `1, 2, ...` and inherit stale cooldowns or state.
2. **`RoundFile::Put` does not guard non-finite `double` values** (`Game/Source/WipeoutBuggy/RoundSave.cpp:33`): if `+inf` or `NaN` reaches `News.TowerDamage`, `ATowerActor::Earned`, or `Surfer.Health` (Finding 2), saving the round writes non-finite numbers into the round save JSON.
3. **Harness `waves: endless N` wave count off by 15** (`harness/scenario.py:310`): `job["endless"], last = True, 15 + int(m[1] or 10)` assumes a 15-wave normal round instead of the 30 waves in `data/waves.csv` (`Waves = Normal`), so `waves: endless 150` stops at wave 165 (+135 endless) rather than wave 180 (+150 endless).

---

## How to reproduce

1. **Build the C++ harness and export maps** (if not already present in `harness/maps/`):
   ```bash
   make -C harness -j4
   python3 harness/harness.py maps
   ```
2. **Wave-start freeze & queue growth (Finding 1):** Run `harness/build/play` on any map with `-Waves=Normal -Difficulty=Medium -Seed=1` (or `Hard`) in endless mode past wave 150 (e.g., via a saved-state `job` starting at wave 30 with `mode: "Endless"`, or by running a scenario with `waves: endless 170` — note `harness/scenario.py:310` adds 15 instead of 30).
   - At `Coast`, `Hard`, `seed = 1`: `StartWave` crosses `10 ms` at wave 150, `177 ms` at wave 200, `1.65 s` at wave 240, and `9.11 s` / `1.08 GB` RSS at wave 270.
3. **`int32` count overflow & `float` `+inf` / `-nan` immortal surfers (Findings 1 & 2):**
   - Call `FGameData::Get().EndlessWave(Usual, Extra, MapName)` for `Extra = 266..294` (waves 296–324) to observe `WaveSize < 0` and `G.Count == INT32_MIN`.
   - For `Extra = 520..537` (waves 550–567), spawn a boss or regular surfer at that wave's `HealthMultiplier` and apply any `% MaxHealth` hit (`AEndless::Harm`, Shatter, or Avalanche): `S.MaxHealth == +inf`, `S.Health` becomes `-nan`, `Beat()` never fires, and `ATowerActor::Earned` becomes `-nan`.
4. **Data check:**
   ```bash
   node sim/check-data.mjs
   ```

## What was tested and what was not

- **Tested:** Headless C++ harness (`harness/build/play`) on Linux across all 8 maps (`Airport`, `Coast`, `Corn`, `Dam`, `Moon`, `Redwater`, `Ship`, `Ski`), `seed = 1`, `Waves = Normal`, waves 30 → 185 (`Medium`, 28 s/wave), deep run to wave 271 on `Coast` (`Hard`), and direct `EndlessWave` / `Spawn` / `Hurt` scans to wave 1200 (`Medium` and `Hard`).
- **Not tested:** Unreal Editor / Windows packaged build (not available in the Linux cloud environment), visual/particle/audio leak behaviour in Unreal, and multi-hour real-time client sessions.
