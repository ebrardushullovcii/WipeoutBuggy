# Memory and Overflow Checks (`SAN=address,undefined`)

**Findings by an agent, 2 January 2027.** Not decided by the owner. Headless C++ harness sweep of `Game/Source/WipeoutBuggy` against `origin/next` (`66e7260b`) using the new `SAN=` switch in `harness/Makefile` (`b5834c7a`, merged with `95c6f0a9` / `528b1e16`). Stopped after the ASan+UBSan sweep per lead direction (zero memory errors found).

---

## Summary

- **AddressSanitizer memory errors in `Game/Source/WipeoutBuggy`:** **0** across all 8 defense maps, all 7 race tracks, endless mode past wave 60 (waves 30–62, 86,386 kills), major gameplay scenarios, core harness suites, and 135 random-player rounds across 5 maps.
- **UndefinedBehaviorSanitizer findings in `Game/Source/WipeoutBuggy`:** **2** signed 32-bit integer overflows triggered only with seeds near `INT32_MAX` (documented below, not modified here).
- **Harness stand-in findings (not game bugs):** `SignKit.cpp:274` null `FSlateRenderer*` in tests that draw signs (stand-in `harness/engine/Slate.h:71` returns `nullptr`, also noted in `docs/harness.md`), `harness/engine/Slate.h:58-61` `SAssignNew` discarding `__VA_ARGS__`, and `harness/engine/Engine.cpp:85` `NewObject_` having no UObject GC under LeakSanitizer.

---

## 1. Proven UBSan findings in `Game/Source/WipeoutBuggy` (worst first)

### 1.1 Tower RNG seed overflows signed `int32` near `INT32_MAX`
- **Where:** `Game/Source/WipeoutBuggy/TowerActor.cpp:240` (`ATowerActor::Build`)
- **UBSan report:**
  `runtime error: signed integer overflow: 2147483640 + 31 cannot be represented in type 'int'`
- **What happens / what should happen:** `Dice.Initialize(InRound->Seed() + InIndex * 31 + 7);` adds in signed `int32`. Because `ARoundGame::BeginPlay()` initializes `RoundSeed = FMath::Rand()` (up to `MAX_int32`), placing towers on a seed near `INT32_MAX` triggers signed overflow UB. All sibling seed-mixing sites (`RoundGame.cpp:228`, `Arsenal.cpp:73`, `LootField.cpp:30`, `Finds.cpp:272`, `Endless.cpp:49`) already compute in `uint32` and cast back: `int32(uint32(InRound->Seed()) + uint32(InIndex) * 31u + 7u)`.
- **What a player would notice:** Rare in normal builds (only seeds within ~1,000 of `INT32_MAX`), undefined behavior under aggressive optimization.
- **Repeat command:**
  ```bash
  make -C harness -j4 SAN=address,undefined
  ASAN_OPTIONS=detect_leaks=0:halt_on_error=0 UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=0 \
    ./harness/build-san-address-undefined/play . harness/maps Coast -RoundTest=mixed -Seed=2147483640
  ```

### 1.2 Main-road RNG seed overflows signed `int32` near `INT32_MAX`
- **Where:** `Game/Source/WipeoutBuggy/RoundGame.cpp:350` (`ARoundGame::MainRoad`)
- **UBSan report:**
  `runtime error: signed integer overflow: 2147483646 + 77 cannot be represented in type 'int'`
- **What happens / what should happen:** `FRandomStream Luck(RoundSeed + 77 + OfWave * 131);` overflows signed `int32` on seeds within `77 + OfWave * 131` of `INT32_MAX`. Should mix in `uint32`: `int32(uint32(RoundSeed) + 77u + uint32(OfWave) * 131u)`.
- **What a player would notice:** Rare (only seeds very close to `INT32_MAX` starting at `MainRoadFromWave`), undefined behavior under aggressive optimization.
- **Repeat command:**
  ```bash
  ASAN_OPTIONS=detect_leaks=0:halt_on_error=0 UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=0 \
    ./harness/build-san-address-undefined/play . harness/maps Coast -RoundTest=mixed -Waves=Normal -FromWave=12 -Seed=2147483646
  ```

---

## 2. Harness stand-in findings (separate from game bugs)

1. **`SignKit.cpp:274` (`Sign::Measure`) null `FSlateRenderer*` (false alarm in headless harness):**
   - Hit in `saves --case=garage_between_frames` and `mechanics --case=RaceControls` (`runtime error: member call on null pointer of type 'FSlateRenderer'`).
   - Caused by `harness/engine/Slate.h:71` returning `nullptr` from `FSlateApplication::GetRenderer()`. Note that `Sign::PreloadFonts` (`SignKit.cpp:171`) already guards with `if (!FSlateApplication::IsInitialized() || !FSlateApplication::Get().GetRenderer()) return;`, whereas `Sign::Measure` (`SignKit.cpp:261,274`) does not (relevant only in headless/`-nullrhi` or shutdown paths).
2. **`harness/engine/Slate.h:58-61` (`SAssignNew` drops `__VA_ARGS__`):**
   - `#define SAssignNew(O, W, ...) SAsgM_<W>(O) <<= W::FArguments()` discards extra constructor arguments, so `SAssignNew(Menus, SMenuScreens, this)` in `RoundController.cpp:66` never calls `Construct(a, this)`. Under `-MenuTest=slopes` this leaves `Menus->Profile == nullptr` and triggers UBSan `reference binding to null pointer of type 'UProfile'` at `MenuScreens.h:268`.
3. **`harness/engine/Engine.cpp:85` (`NewObject_` under LeakSanitizer):**
   - Running with `ASAN_OPTIONS=detect_leaks=1` on `first-look.txt` and `races.txt` reported only transient `UStaticMesh` allocations from `NewObject_` (`LightShapes.cpp:139`), because the headless stand-in has no UObject garbage collector. Zero non-`NewObject_` leaks in `Game/Source/WipeoutBuggy`.

---

## 3. Unhit sibling sites (code audit only, not triggered in runs)

- `Game/Source/WipeoutBuggy/CrowdWalk.cpp:123`: `FRandomStream Luck(Round->Seed() + Open);` (signed `int32` addition near `INT32_MAX`).
- `Game/Source/WipeoutBuggy/RaceDirector.cpp:350`: `Dice.Initialize(Seed ? Seed + Runs : FMath::Rand());` (signed `int32` addition near `INT32_MAX`).
- `Game/Source/WipeoutBuggy/Crowd.cpp:1692`: `(S.Id * 7919) % 13 - 6.f, (S.Id * 104729) % 13 - 6.f` (fallback separation path when `FCrowdFast::bEnabled == false` and `S.Id >= 20506`).
- `Game/Source/WipeoutBuggy/SpeedTest.cpp:1392,1439`: `Dice.Initialize(Scene.Seed * 7919 + 17);`.

---

## 4. Coverage: what ran and what was not run

### Completed under `SAN=address,undefined` (`0` ASan errors)
- **Suites (`rc=0`, 0 game errors):** `arrows`, `problemzip`, `firsthour`, `flyers`, `loot`, `specials`, `heights` (all 8 maps), `clock-reset`, `long-precision`, `drivetest` (`-DriveTest=all`), `test_no_weapon.py`, `test_player_change.py`.
- **Per-case suites:** `mechanics` (72/73 cases ran; 0 ASan; `RaceControls` hit stand-in `SignKit.cpp:274` only), `risk` (68/106 cases `[0:68]` ran here, 0 errors; all 106 also verified clean in `95c6f0a9`), `saves` (113/238 cases + `checkpoint_cost`, plus partial `defense-maps` and `continue_minute`; 0 ASan; `garage_between_frames` hit stand-in `SignKit.cpp:274` only).
- **All 7 race tracks (`harness/scenarios/all-races.txt`):** `SaltRush`, `DownTheDrain`, `PipeDream`, `AbandonShip`, `ShortCut`, `FinalBoardingCall`, `BlackRun` (`rc=0`, 0 ASan, 0 UBSan).
- **Endless mode past wave 60 (3 runs, 86,386 kills total, 0 ASan, 0 UBSan):** waves 30→42 (`extra_waves=11`, 33,107 kills), waves 55→59 (`extra_waves=28`, 32,853 kills), waves 60→62 (`extra_waves=31`, 20,426 kills).
- **Gameplay scenarios (`rc=0`, 0 ASan, 0 UBSan):** `new-maps-and-bosses.txt` (Ship, Corn, Airport, Ski, Moon early + Wave 30 bosses + Dam Finale), `endless-reactions.txt` (all 15 reactions), `movement-weapons-and-cars.txt` (11 newer cars + movement weapons), `late-crowd.txt` (1,000 surfers + 35 towers on Coast, Dam, Ship).
- **Random player (`--difficulties Easy,Medium,Hard --modes normal,endless,own_waves --rounds 3 --real-seconds 15`, 27 rounds per map, 0 ASan, 0 UBSan):** `Coast` (`--seed 1000`), `Redwater` (`1027`), `Dam` (`1054`), `Ship` (`1081`), `Corn` (`1108`) — 135 rounds total.
- **LeakSanitizer (`detect_leaks=1`):** `first-look.txt` and `races.txt` (0 game leaks; stand-in `NewObject_` only).

### Not run (job closed per lead instruction)
- Remaining random-player maps (`Airport`, `Ski`, `Moon` and extra seeds `3000+`), remaining 125 `saves` cases, `surprises` full completion, `smoke_check.py`, `flyer_check.py`, `card_signs_check.py`, `chests`.
- `SAN=thread` (ThreadSanitizer) build/sweep and `origin/ios/morning-120` sanitizer build/sweep.
