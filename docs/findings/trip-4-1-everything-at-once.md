# Road Trip List 4, Job 1 — Everything at Once (Sanitizers)

- **Branch:** `trip-jobs/4-1-everything-at-once`
- **Start commit (`origin/claude/project-thread-9mcjwf`):** `18c58f3a4`
- **Sanitizer build:** `cd harness && make -j$(nproc) GAME=../Game/Source/WipeoutBuggy OUT=build-san SAN=1` (`-O2 -fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=undefined`)
- **Fuzzer & regressions:** `harness/TripFuzzExtras.cpp` (registered as `play tripmore <repo> fuzzextras` and `play tripfuzzextras <repo> maps=maps [trips] [first_seed] [--out=<file>]`)
- **Per-trip verification:** Random dares (all 40), random & all 12 luggage bags, random/max ladder steps for all 15 cars (0..10) & 15 drivers (0..7), alternate guns, both specials, borrowed rule, back seat, all 8 land secrets, all souvenirs at once (classic + Curios + Curios2), save/continue at multiple moments (mid-drive, mid-pick, mid-secret, with altered garage luggage checkboxes), mid-trip Garage browsing across every shelf, launching a dare from a running trip, winning a dare in the exact same step the car breaks or a boss falls — followed after **every** trip by an ordinary defense round (`Coast`, 450 frames) and a race (`SaltRush`, 450 frames) asserted equal to the exact digit against a fresh-game baseline.

## Bugs Found & Fixed (1 commit per finding, each proven failing before and passing after under ASan+UBSan)

1. **`f2e139a68` — `AFinds::Blessings` overwrote `CritDamage` and `CarSize` instead of adding (`Loadout.cpp`, `TripMeta.cpp`, `TripCarRules.cpp`)**
   - *Bug:* `FLoadout::Recount` applied `AFinds::Blessings` before `Effects` and assigned `Power.CritDamage = V` / `Power.CarSize = V`. Winning `DucksOnly` (`CritDamage 0.04`) overwrote `CritDamage` from `2.5` to `0.04` on every future trip; `PocketSize` (`CarSize -0.55`) produced negative car scale `-0.55`; `ExtraLarge` (`Grow 0.22`) produced `0.0` at `t=0`; `GiantMode` overwrote `WideLoad` (`1.45`) down to `1.25`.
   - *Shared-file note (`Loadout.cpp`):* 100% no-op outside Road Trip because `data/wheel_fields.csv` never puts `CritDamage` or `CarSize` into `AFinds::Blessings`.
   - *Proof (`./build-san/play tripfuzzextras .. maps=maps --regress`):*
     - `regress1`: `FAIL (0.040000 / 3.000000)` -> `ok (2.540000 / 3.040000)`
     - `regress2`: `FAIL (PocketSize -0.55 / ExtraLarge 0.0 / WideLoad+GiantMode 1.25)` -> `ok (0.450000 / 1.000000 / 1.700000)`

2. **`e5289d14d` — Save/continue lost packed luggage and re-equipped weapons on `Unarmed` dares (`TripDares.cpp`, `TripSave.cpp`)**
   - *Bug:* `FTripDares::Resume` re-read live garage luggage checkboxes instead of the luggage packed when the trip began, and `FTripSave::Put` gated restoring `Load.Weapons` on `if (Guns.Num())`, leaving the car's default weapon equipped after continuing an `Unarmed` dare.
   - *Proof:* `regress3`: `FAIL` -> `ok` (Unarmed stays at 0 weapons and packed luggage pay/rules survive checkbox edits before continue).

3. **`382e11fb6` — `FTripDares` and `FTripDetours` never overrode `Leave()`, leaking dare state after leaving Road Trip (`TripDares.cpp`, `TripDetours.cpp`)**
   - *Bug:* `TripDares::Is()` stayed true and dare rules/filters remained active after tearing down a Road Trip.
   - *Proof:* `regress4`: `FAIL (TripDares::Is still true after Leave())` -> `ok` (zero leaked statics + exact-digit `Coast` round & `SaltRush` race match).

4. **`849085129` — `FTripDares::Swap` deleted carried weapons when fewer replacements were allowed (`TripDares.cpp`)**
   - *Bug:* `Swap()` removed all carried weapons before checking `Can.Num()`, leaving the car with 0 weapons under `Only ...` filters (e.g. `DucksOnly` + Swap).
   - *Proof:* `regress7`: `FAIL (1 -> 0)` -> `ok (1 -> 1)`.

5. **`f3f682772` — Launching a dare from the mid-trip Garage during a Vacation stop bounced to the Vacation map (`TripStop.cpp`)**
   - *Bug:* `FTripPages::Again` redirected to `Open(Trip, Vacation)` whenever `TripVacation::IsStop(TripDares::Running())` was true, ignoring a different dare already queued in `FTripBook::Get().Loan.Dare`.
   - *Proof:* `regress8`: `FAIL` -> `ok`.

6. **`04a1a6bb2` — `SlowLearner` luggage (`XpGain -0.25`) was ignored once net `XpGain` dropped below `0` (`TripMeta.cpp`)**
   - *Bug:* `FTripMeta::Step` gated XP adjustment on `Gain > 0.f`, so negative XP luggage only canceled positive XP bonuses and never subtracted XP once net gain went negative.
   - *Proof:* `regress9`: `FAIL (97 -> 82)` -> `ok (97 -> 73)`.

## Sanitizer Fuzz Batches (`harness/counts/trip-4-1-san.log`)

| Batch | Seeds | Trips | Failed | Notes |
| --- | --- | --- | --- | --- |
| Regressions | `--regress` | 9 checks | 0 | All 9 regressions + fresh-game `Coast` round & `SaltRush` race baseline pass under ASan+UBSan |
| Batch 1 | `1..16` | 16 | 0 | First 16 trips + 16 post-trip `Coast` + `SaltRush` exact-digit checks clean (`3f0e7caf8`) |
| Batch 2 | `17..64` | 48 | 0 | 48/48 clean in 7m50s under ASan+UBSan (`64/64` cumulative, 0 failed) |
| Batch 3 | `65..112` | 48 | 0 | 48/48 clean in 8m18s under ASan+UBSan (`112/112` cumulative, 0 failed) |
| Batch 4 | `113..152` | 40 | 0 | 40/40 clean in 6m29s under ASan+UBSan (`152/152` cumulative, 0 failed) |
| Batch 5 | `153..200` | 48 | 0 | 48/48 clean in 7m53s under ASan+UBSan (`200/200` cumulative, 0 failed) |
| Batch 6 | `201..248` | 48 | 0 | 48/48 clean in 7m17s under ASan+UBSan (`248/248` cumulative, 0 failed) |
| Batch 7 | `249..296` | 48 | 0 | 48/48 clean in 7m10s under ASan+UBSan (`296/296` cumulative, 0 failed) |
| Batch 8 | `297..344` | 48 | 0 | 48/48 clean in 7m25s under ASan+UBSan (`344/344` cumulative, 0 failed) |
| Batch 9 | `345..392` | 48 | 0 | 48/48 clean in 7m23s under ASan+UBSan (`392/392` cumulative, 0 failed) |
| Batch 10 | `393..440` | 48 | 0 | 48/48 clean in 7m31s under ASan+UBSan (`440/440` cumulative, 0 failed) |
| Batch 11 | `441..488` | 48 | 0 | 48/48 clean in 6m46s under ASan+UBSan (`488/488` cumulative, 0 failed) |
| Batch 12 | `489..536` | 48 | 0 | 48/48 clean in 8m36s under ASan+UBSan (`536/536` cumulative, 0 failed) |
| Batch 13 | `537..584` | 48 | *running* | In progress |

## What Remains Unproven (WIP)

- Batches `537..1000` (1,000-trip sanitizer target in progress; `536/1000` complete with 0 failures).
- Final `tripkeys`, `foes`, `tripmore`, `names.py`, `trip_tables.py` pass after all 1,000 trips complete.
