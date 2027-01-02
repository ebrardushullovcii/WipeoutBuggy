# Second-pair-of-eyes check: `docs/findings/review-trip-weapons-and-merges.md`

**Base commit checked:** `50dc623f1` (`origin/vm/review-trip-weapons-and-merges`, reviewing `18c58f3a4` on `origin/claude/project-thread-9mcjwf`)
**Scope checked:** Every one of the 26 findings (and the clean cross-checks in #27) in `docs/findings/review-trip-weapons-and-merges.md`, plus a full pass over the same Road Trip weapon, merge, card, souvenir, set, stunt, recipe, dare, curio, and save/resume code to catch missed bugs.
**Tally:** **25 CONFIRMED**, **1 CONFIRMED (partial — headline claim WRONG: #3)**, **0 wholly WRONG**, **0 CAN'T TELL BY READING** — plus **4 broken/incomplete suggested fixes flagged (#2, #4, #8, #23)** and **8 MISSED findings**.

---

## Summary table (Findings #1–#26)

| # | Finding | Verdict | Real severity | Suggested fix verdict |
| --- | --- | --- | --- | --- |
| 1 | `AFinds::Blessings` overwrites `CritDamage` and `CarSize` | **CONFIRMED** | Critical | Works (harmless outside Road Trip; editing `WideLoad` in CSV is cleaner than `> 1.f` heuristic) |
| 2 | `SecondSpare` fails on lethal hits from `>= 22%` HP | **CONFIRMED** | High | **BROKEN** — runs *after* `Super::HurtCar` already called `Lose(true)` (`Buggy->SetWrecked(true)`, `Surfers->Celebrate()`, `bWrecked = true`) |
| 3 | `FireBrigade` never heals car + `FMergeAct::TankAt()` targets `(0, 0)` | **CONFIRMED (partial — `FireBrigade` claim WRONG)** | Medium-High (`TankAt()` only) | `FireBrigade` guard is harmless no-op; `TankAt()` fix works (safer to check `!Round().Tank() && P.IsNearlyZero()` or `Map().Name == "Blank"`) |
| 4 | `ExtraSpicy` soaks & 100%-freezes surfers instead of burning | **CONFIRMED** | High | **INCOMPLETE** — only burns at pool spawn time, not surfers stepping into the puddle over its 4 s life |
| 5 | `TripDares::Swap` deletes weapons when `Can.Num() < Were.Num()` | **CONFIRMED** | High | Works |
| 6 | `TripDares` and `TripDetours` never override `Leave()` | **CONFIRMED** | Medium (lower than High: `Start()` resets on next trip) | Works (does not wipe `FTripBook::Get().Loan`) |
| 7 | Recipe `JumpStart` (`LightningLink` + `SpareBattery`) unreachable | **CONFIRMED** | High | Works |
| 8 | `WeaponMovingDay` L5 `TelephoneBox` never spawns | **CONFIRMED** | High | **MAIN DIFF BREAKS L1 & L3** (`2 + (Level() + 1) / 2` spawns Sofa at L1 and Bathtub at L3; use the parenthetical `Level() >= 5 ? ...` alternative) |
| 9 | `LongerLasting` nerfs DPS on `Blockbuster` and `GrandFinale` | **CONFIRMED** | High | Works (defensively guard `W.L ? W.L->Seconds : W.Seconds`) |
| 10 | Evolved `LoanShark` deletes debt & skips last `0.62s` | **CONFIRMED** | High | Works (tiny cap off-by-one when `Debts.Num() == Most`) |
| 11 | `Ram` set At6 `"Bosses feel every ram"` dead code (`NextBossRam`) | **CONFIRMED** | Medium-High | Design decision accurately framed |
| 12 | `Animals` set At6 still requires 60 kills | **CONFIRMED** | Medium | Works |
| 13 | `SnowGlobe` and `ColdShoulder` never set `FrozenUntil` | **CONFIRMED** | Medium | Works (`ESurferClip::Hit` matches `TripSpecial.cpp:115`) |
| 14 | `WeaponCouchSurfing` orphans `Held` surfers when `Couches` shrinks | **CONFIRMED** | Low-Medium | Works |
| 15 | `WeaponSwissCheese` teleports `Held` surfers | **CONFIRMED** | Medium | Works |
| 16 | `Everything` / `TheyAreHere` trophy prizes `ExtraHits = 0.05` round to `0` | **CONFIRMED** | Medium | Works |
| 17 | `TripMeta.cpp:243` clamps negative `XpGain` at `0`, breaking `SlowLearner` | **CONFIRMED** | Medium | Mostly works (small rounding loss when `Trip.Xp` just reset to `0` on level-up) |
| 18 | `WeaponCraterMice` div-by-zero when F1 `DigFor == 0` | **CONFIRMED** | Low (F1-only) | Works |
| 19 | `WeaponPassTheCorn` infinite cob spawning when F1 `HelpingHit >= 1.0` | **CONFIRMED** | Low (F1-only) | Works |
| 20 | `WeaponBathtubRegatta` stalls if `Thickest` == `CarAt()` | **CONFIRMED** | Low-Medium | Works |
| 21 | `WeaponMovingHouse` launches newly added pieces from `(0, 0, 0)` | **CONFIRMED** | Medium (fires on very first frame because `Next = 0.f`) | Works |
| 22 | `ExcuseMe` recipe deals `0` damage to bosses and heavy enemies | **CONFIRMED** | Medium | Works |
| 23 | `TripCurios2::Costs()` can still kill the car under high `DamageTaken` | **CONFIRMED** (verified — no longer a guess) | Medium | First fix works; **parenthetical clamp-after-`HurtCar` alternative is BROKEN** (`Lose(true)` already ran) |
| 24 | `TripDares` luggage, `Pocket`, and empty `weapons` in `TripSave` | **CONFIRMED** (with nuance on luggage & `Unarmed`) | Medium | Works |
| 25 | 11 of 12 new Road Trip merges ignore F1 `AskedFor()` | **CONFIRMED** | Low-Medium | Works |
| 26 | `FTripPush::FPool` hardcodes `"CarRule"` attribution | **CONFIRMED** | Low | Works |

---

## Detailed verdicts on Findings #1–#26

### #1. `AFinds::Blessings` overwrites `CritDamage` and `CarSize`
- **Verdict:** **CONFIRMED (Critical)**
- **Why:** Verified in `Loadout.h:53` (`CritDamage = 2.5f`, `CarSize = 1`), `Loadout.cpp:110-111,118-126`, `data/trip_dares.csv:19` (`DucksOnly` `CritDamage,0.04`), `data/trip_dares.csv:21` (`PocketSize` `CarSize -.55`), `data/trip_dares.csv:7` + `TripDares.cpp:192` (`ExtraLarge` `Grow .22` emits `CarSize = 0.f` at `t=0`), `data/trip_laps.csv:22-23` (`LuckyDice` `CritDamage,0.5`, `RoadHog` `CarSize,0.25`), `data/trip_keepsakes.csv:21` (`TravelIron` `CarSize,0.06`), `data/trip_cards.csv:37` (`WideLoad` `CarSize,1.45`), `data/effects.csv:10` (`GiantMode` `CarSize,1.25/1.5/1.8`), and `TripCarRules.cpp:550` (`MonsterTruck` step 10). All 6 failure modes are real.
- **Shortest trigger:** Beat `DucksOnly` dare and start any trip -> `Power.CritDamage` becomes `0.04` instead of `2.54`.
- **Suggested fix check:** **Works.** Verified via `rg "Blessings"` that `FindsWheel.cpp:47-48` is the only non-Trip writer of `AFinds::Blessings` and `data/wheel_fields.csv` never emits `CritDamage` or `CarSize`, so main-game rounds are unaffected. Moving `AFinds::Blessings` after `Effects` and adding `CritDamage`/`CarSize` with floors `1.f`/`0.35f` works for all 7 sources. Minor cleanliness note: changing `WideLoad` in `data/trip_cards.csv:37` directly from `1.45` to `0.45` is cleaner than a `P->Value > 1.f ? P->Value - 1.f : P->Value` heuristic in `TripMeta.cpp`.

### #2. `SecondSpare` epic souvenir fails on lethal hits from `>= 22%` HP
- **Verdict:** **CONFIRMED (High)**
- **Why:** `TripStunts.cpp:245` (`if (Trip.CarHealth() < Trip.CarMax() * .22f && Meta.UseUp("SecondSpare"))`) only runs inside `FTripStunts::Step`, which `ARoadTrip::Tick` (`RoadTrip.cpp:271,274`) never runs once `Super::HurtCar` (`RoundGame.cpp:1349`) calls `Lose(true)`.
- **Shortest trigger:** Hold `SecondSpare` at `>= 22%` HP (e.g. `MadeOfGlass` or `LastDrop` dare) and take a single lethal hit.
- **Suggested fix check:** **BROKEN — DO NOT APPLY AS WRITTEN.**
  - `Super::HurtCar(Damage, By, Who)` (`RoundGame.cpp:1347-1351`) calls `Lose(true)` (`RoundGame.cpp:996-1009`) **immediately** when `Health <= 0.f`.
  - `Lose(true)` sets `bWrecked = true`, `News.Ended = Surfers->Clock()`, calls **`Surfers->Celebrate()`** (surfers stop fighting permanently), calls **`Buggy->SetWrecked(true)`** (permanently wrecks/disables the car), and plays `"CarWrecked"` and `"Lose"`.
  - The review's diff runs *after* `Super::HurtCar` and only restores `Phase = ERoundPhase::Fighting; Health = MaxHealth * .6f;` — leaving the car wrecked, `bWrecked = true`, `News.Ended` populated, and the crowd celebrating.
  - **Working fix:** Add a `virtual bool RescueCar() { return false; }` hook in `ARoundGame::HurtCar` (`RoundGame.cpp:1349`: `if (!FWhistler::Rescue(*this) && !RescueCar()) Lose(true);`) and override `ARoadTrip::RescueCar()` to consume `SecondSpare`, heal to `0.6f * MaxHealth`, trigger the bang/banner/sound, and return `true` **before** `Lose(true)` is ever called.

### #3. `FireBrigade` never heals the car in Road Trip, and `FMergeAct::TankAt()` targets `(0, 0)`
- **Verdict:** **CONFIRMED (partial — `FireBrigade` headline claim is WRONG; `FMergeAct::TankAt()` claim is CONFIRMED; real severity: Medium-High)**
- **What the review missed (WRONG part):**
  - `RoundGame.h:597` initializes `float TankHealth = 1000, TankMax = 1000;`, and `ARoadTrip` never modifies `TankHealth` or `TankMax` (`ARoadTrip::BeginPlay` calls `AActor::BeginPlay()`, and nothing in Road Trip calls `HurtTank`).
  - Therefore `Round().TankShare()` (`RoundGame.h:448`) returns **`1.0f`**, NOT `0.f`.
  - At `WeaponFireBrigade.cpp:196`, `Round().TankShare() < 0.999f` is **`false`**, so `bTank == false`, and `FireBrigade` **already heals the car** in Road Trip.
- **What is real (CONFIRMED part):**
  - In Road Trip, `Round().Tank()` is `nullptr` and `Round().Map().Tank` is default `(0, 0)`. `FMergeAct::TankAt()` (`WeaponMerge.cpp:93-98`) therefore returns `OnFloor((0, 0), CarAt().Z)` instead of `CarAt()`.
  - Confirmed callers affected in Road Trip: `WeaponSharknado.cpp:95` (shark moat orbits world origin `(0, 0)` instead of the car), `WeaponGhostArmy.cpp:321,350` (babysitter patrols/avoids `(0, 0)`), `WeaponSlipAndSlide.cpp:266` (`WayOut` steers away from `(0, 0)`), and `WeaponTsunami.cpp:384` (reads floor Z at `(0, 0)`).
- **Suggested fix check:**
  - Adding `Round().Tank() != nullptr` at `WeaponFireBrigade.cpp:196` is a harmless defensive guard (no-op in normal rounds; protects Road Trip if `TankHealth` were ever altered).
  - Adding `if (P.IsNearlyZero()) return CarAt();` at `WeaponMerge.cpp:97` works for Road Trip and all current maps (in normal rounds `Round().Tank()` is non-null so line 95 returns first; checking `Round().Map().Name == "Blank" || P.IsNearlyZero()` is even clearer).

### #4. `ExtraSpicy` recipe (`FireTrail` + `HotSauce`) soaks and 100%-freezes surfers instead of burning them
- **Verdict:** **CONFIRMED (High)**
- **Why:** `data/trip_recipes.csv:10` defines `ExtraSpicy` as `Do=Tail` (the only `Tail` recipe; `"Boosting leaves burning puddles that stay"`). `TripRecipes.cpp:180` writes `P.Chill = D == "Moat" ? .45f : 1.f;`, giving `Tail` `P.Chill = 1.f`. `FTripPush::Step` (`TripCarRules.cpp:121`) then calls `Crowd.Chill(*S, S->Info->bBoss ? 0.4f : 1.f, 1.f)` and sets `S->WetUntil = FMath::Max(S->WetUntil, Crowd.Clock() + 2.)` — soaking and 100%-freezing normal surfers instead of burning them.
- **Shortest trigger:** Carry `FireTrail` + `HotSauce` and boost; surfers hit by the puddle become wet and frozen instead of burning.
- **Suggested fix check:** **INCOMPLETE.** The review's diff sets `S->Burn` only once inside `TripRecipes.cpp:177-182` at the instant the puddle spawns; surfers who walk into the burning puddle during its remaining 4 seconds never catch fire. **Better fix:** add `float Burn = 0.f;` to `FTripPush::FPool` (`TripLadders.h`), set `P.Burn = 14.f * TripRecipes::Power;` for `D == "Tail"` (and `P.Chill = 0.f`), and apply burn on every `0.5s` pool tick inside `FTripPush::Step` (`TripCarRules.cpp:118-122`). (This also fixes `ThermosFlask`, Missed Finding #6 below.)

### #5. `TripDares::Swap` deletes carried weapons when `Can.Num() < Were.Num()`
- **Verdict:** **CONFIRMED (High)**
- **Why:** `TripDares.cpp:305-312` strips every carried weapon first (`for (const FCarried& C : Were) Load.Give(C.Name, 0);`), then loops over `Were` and `break`s as soon as `Can.IsEmpty()`. When `Can.Num() < Were.Num()` (e.g. `DucksOnly` + `MixedBags`, `TheyAreHere` with 2–3 weapons + `MixedBags`, or F1 `Swap` in any `Only` dare), `Were.Num() - Can.Num()` weapons are permanently deleted.
- **Shortest trigger:** Enter `DucksOnly` dare (`Only RubberDuckArmy`) and trigger F1 `"Turn all weapons into other ones now"` -> weapons drop from `1` to `0`.
- **Suggested fix check:** **Works cleanly.** Swaps only `FMath::Min(Were.Num(), Can.Num())` weapons and exits early when `Can.IsEmpty()`.

### #6. `TripDares` and `TripDetours` never override `Leave()`, leaking active dare/detour state across trips
- **Verdict:** **CONFIRMED (Medium — downgraded from High)**
- **Why:** Confirmed in `TripDares.cpp:123-351` and `TripDetours.cpp:91-150`: neither overrides `FTripExtra::Leave()`, so leaving a dare/detour trip leaves `FTripDares::Only().Mine`, `Rules`, `Extra`, `Won`, and `FTripDetours` fields populated until a subsequent trip calls `Start()`. Downgraded to **Medium** because `RoadTrip.cpp:43` calls `TripDares::Want(NAME_None)` and `FTripDares::Start()` / `FTripDetours::Start()` both reset `*this` when the next trip starts, so leakage only affects queries made *between* trips (or tests/menus calling `TripDares::Is()` / `TripExtras::Allows()` after `Leave()`).
- **Suggested fix check:** **Works cleanly.** `TripDares::Want()` writes to `FTripBook::Get().Loan`, not `FTripDares`, and `TripStop.cpp:56` calls `SameAgain()` before `StartTrip()`/`EndPlay()`, so `*this = FTripDares()` in `Leave()` does not break restarting dares/detours/vacations.

### #7. Recipe `JumpStart` (`LightningLink` + `SpareBattery`) is completely unreachable in Road Trip
- **Verdict:** **CONFIRMED (High)**
- **Why:** `data/trip_recipes.csv:29` requires `A=LightningLink`, `B=SpareBattery`. `TripCards::NeedsTowers("LightningLink")` (`TripCards.cpp:83`) returns `true`, so `FTripMeta::Start` (`TripMeta.cpp:82,91`) puts `LightningLink` into `Load.ThrownOut` on every trip. It can never be offered or carried in normal play, making 36/36 recipe discovery impossible.
- **Shortest trigger:** Play Road Trip and inspect the weapon pool — `LightningLink` is always in `ThrownOut`.
- **Suggested fix check:** **Works** (swap `LightningLink` in `data/trip_recipes.csv:29` for a Road Trip weapon such as `HoldTheLine` or `BusLine`).

### #8. `WeaponMovingDay` level 5 `TelephoneBox` can never spawn
- **Verdict:** **CONFIRMED (High)**
- **Why:** `ChosenFurniture.h:14` has 5 entries (`0=Fridge`, `1=Piano`, `2=Sofa`, `3=OldBathtub`, `4=TelephoneBox`). `WeaponMovingDay.cpp:52` computes `FMath::Clamp(2 + Level() / 2, 2, FFurniture::All().Num())`. At `Level() == 5`, `2 + 5 / 2 == 4`, so `Next++ % May` only produces `0..3` and index `4` (`TelephoneBox`) never spawns despite `data/trip_arm_levels.csv:21` promising `"Three pieces and the phone box"`.
- **Shortest trigger:** Upgrade `MovingDay` to level 5 and observe dropped furniture — `TelephoneBox` never appears.
- **Suggested fix check:** **MAIN DIFF BREAKS L1 AND L3.**
  - `data/trip_arm_levels.csv:17-21` defines: L1 `"A fridge or a piano"` (2 pieces), L2 `"Here comes the couch"` (3 pieces), L3 `"Two pieces at once"` (3 pieces), L4 `"The bathtub comes down too"` (4 pieces), L5 `"Three pieces and the phone box"` (5 pieces).
  - The review's diff (`2 + (Level() + 1) / 2`) yields `3, 3, 4, 4, 5` — prematurely spawning the Sofa at L1 and the Bathtub at L3.
  - Use the review's parenthetical alternative instead: `Level() >= 5 ? FFurniture::All().Num() : FMath::Clamp(2 + Level() / 2, 2, FFurniture::All().Num())`, which gives the exact `2, 3, 3, 4, 5` progression.

### #9. `LongerLasting` nerfs DPS on both `Blockbuster` and `GrandFinale` merges
- **Verdict:** **CONFIRMED (High)**
- **Why:** `data/trip_arms.csv:17,21` gives `Blockbuster` (`LongerLastingStat=Seconds, Share=0.5`) and `GrandFinale` (`LongerLastingStat=Seconds, Share=0.4`). Both `WeaponBlockbuster.cpp:59` and `WeaponGrandFinale.cpp:61` compute their tick interval as `W.Seconds / FMath::Max(W.Count, 1)`. Scaling `W.Seconds` up via `LongerLasting`/`Duration` stretches the interval by the exact same factor, firing the exact same `W.Count` kernels/beats over a longer duration (lower DPS) while delaying the final explosion by the full duration increase.
- **Shortest trigger:** Merge `Blockbuster` or `GrandFinale` and pick `LongerLasting` L3 / `CoolBox` -> firing rate slows proportionally to the duration gain.
- **Suggested fix check:** **Works cleanly.** Using `W.L ? W.L->Seconds : W.Seconds` keeps the kernel/beat cadence constant so extra duration adds proportionally more kernels/beats.

### #10. Evolved `LoanShark` (`Family Plan`) deletes debt on lone targets and skips inheritance in the last `0.62s`
- **Verdict:** **CONFIRMED (High)**
- **Why:**
  1. `WeaponLoanShark.cpp:122` calls `Debts.RemoveAtSwap(i)` before the heir search (`lines 125-131`). When `Found == 0` — which happens not only on lone targets, **but also whenever all nearby surfers within 14 m already owe a debt (`Owes(O.Id)` at line 126)** — the debt vanishes without triggering `Collect(i)`'s bystander splash, whereas unevolved `LoanShark` (line 121) sets `Left = 0.f` and collects immediately.
  2. `WeaponLoanShark.cpp:70-71` sets `D.Walk = 0.f` when `D.Left <= BiteAt` (`0.62f`) and gates `Inherit(i)` on `D.Walk < 0.f`, so killing any debtor during the final `0.62s` skips `Family Plan` inheritance.
- **Shortest trigger:** Evolve `LoanShark`, tag a surfer in a small group where nearby surfers already owe debt (or kill any debtor with `< 0.62s` left on the contract).
- **Suggested fix check:** **Works** (setting `Debts[i].Left = 0.f` when `!Found` hits `if (D.Left <= 0.f)` at line 63 on the next tick, so removing `&& D.Walk < 0.f` at line 70 does not loop). Minor nit: moving `Debts.RemoveAtSwap(i)` after the `for` loop means `Debts.Num() < Most` at line 125 blocks inheritance when `Debts.Num() == Most`; use `Debts.Num() <= Most` since index `i` is removed right after when `Found > 0`.

### #11. `Ram` set tier 3 (`At6`) `"Bosses feel every ram"` is dead code (`NextBossRam` never read)
- **Verdict:** **CONFIRMED (Medium-High)**
- **Why:** `TripSets.h:76` declares `NextBossRam = 0.f;` and `TripSets.cpp:281` decrements `NextBossRam -= Dt;`, with zero reads or assignments anywhere in the repo. `FTripMeta::BossRam()` (`TripGold.cpp:111`) scales linearly at all tiers `(1.f + .25f * Sets.Tier("Ram"))` rather than unlocking a tier-3 effect, while `data/trip_sets.csv:6` (note: line 6, not line 7) promises `"Bigger shock waves that repair the car. Bosses feel every ram"` at `At6`.
- **Suggested fix check:** Accurately frames the design choice (either wire `NextBossRam` into a boss-ram trigger at `Tier("Ram") >= 3`, or remove the dead field and update `data/trip_sets.csv:6`).

### #12. `Animals` set tier 3 (`At6`) `"Feeding time comes twice as often"` still requires 60 kills
- **Verdict:** **CONFIRMED (Medium)**
- **Why:** `data/trip_sets.csv:4` (note: line 4, not line 5) promises `At4` `"after every 60 knockouts"` and `At6` `"Feeding time comes twice as often and repairs the car a little"`. `TripSets.cpp:244-246` halves `WildRest` (`19.f -> 10.f`) but still requires `WildKills >= 60`.
- **Suggested fix check:** **Works cleanly** (`WildKills >= (T >= 3 ? 30 : 60)`).

### #13. `SnowGlobe` souvenir and `ColdShoulder` (`Freeze`) recipe never set `FrozenUntil`
- **Verdict:** **CONFIRMED (Medium)**
- **Why:** `TripStunts.cpp:232` (`SnowGlobe`) sets `StopUntil` and `StopClip = ESurferClip::Cheer` without setting `S->FrozenUntil`. `TripRecipes.cpp:127-131,198` (`ColdShoulder`, `Do=Freeze`) calls `Hold(Trip, *S, 2.5f, ESurferClip::Idle)` without setting `S->FrozenUntil`. As a result, neither triggers `Water` set damage (`TripSets.cpp:107`), **Brrnard**'s +60% vs frozen (`TripSpecial.cpp:41`), **SnowCat**'s frozen check (`TripCarRules.cpp:443`), or the frozen ice visual (`CrowdFast.cpp:748`).
- **Suggested fix check:** **Works cleanly.** (Using `ESurferClip::Hit` instead of `Idle` matches `TripSpecial.cpp:115` and `TripCarRules.cpp:434`, though `Idle` also works.)

### #14. `WeaponCouchSurfing` orphans surfers in `ESurferMood::Held` when `Couches` shrinks
- **Verdict:** **CONFIRMED (Low-Medium)**
- **Why:** `WeaponCouchSurfing.cpp:44` resizes `Couches` to `FMath::Clamp(W.Count, 1, Most)`, and line 103 removes `Guests[k]` when `!Couches.IsValidIndex(Guests[k].Couch)` without calling `Release(*S, FVector::ZeroVector)`. Those surfers stay permanently stuck in `ESurferMood::Held`. (Downgraded to Low-Medium because `W.Count` rarely decreases in normal trips without F1.)
- **Suggested fix check:** **Works cleanly.**

### #15. `WeaponSwissCheese` teleports `ESurferMood::Held` surfers out of grab weapons
- **Verdict:** **CONFIRMED (Medium)**
- **Why:** `WeaponSwissCheese.cpp:50` checks `if (!Crowd().InAir(*S))` without `&& S->Mood != ESurferMood::Held` (unlike line 51 right below it), then line 69 teleports `S->Pos` to another hole and line 73 launches them with `Strike`.
- **Suggested fix check:** **Works cleanly.**

### #16. `data/trip_dares.csv` trophy prizes for `Everything` and `TheyAreHere` (`ExtraHits = 0.05`) round to `0`
- **Verdict:** **CONFIRMED (Medium)**
- **Why:** `data/trip_dares.csv:34,38` award `ExtraHits,0.05`. `Loadout.cpp:91` applies `Power.ExtraHits += FMath::RoundToInt(V);`. Even with both trophies (`0.10`), `RoundToInt(0.10f) == 0`, so both hard-dare trophies do nothing.
- **Suggested fix check:** **Works** (the review rightly warns that `ExtraHitShare` currently overwrites at `Loadout.cpp:109`, so either make `ExtraHitShare` additive or swap the trophy stat to an additive float stat).

### #17. `TripMeta.cpp:243` clamps negative `XpGain` at `0`, partially breaking `SlowLearner` luggage
- **Verdict:** **CONFIRMED (Medium)**
- **Why:** `data/trip_luggage.csv:9` sets `Stats = XpGain -.25`. `TripMeta.cpp:243` guards with `Gain > 0.f`, so whenever net `Gain <= 0.f`, `SlowLearner` is completely ignored.
- **Suggested fix check:** **Mostly works, with one minor edge case.** Because `ARoadTrip::TravelStep` (`RoadTrip.cpp:332,346,360`) adds drop/travel XP *after* `Meta.Step`, a level-up that resets `Trip.Xp` to `0` happens before `Meta.Step` subtracts the negative `Gain` on the next tick, and `FMath::Max(Trip.Xp + Whole, 0)` discards that tick's negative delta (losing a fraction of the reduction on level-up ticks). Still much better than `0%` reduction; scaling XP directly at the XP-award site (`TakeStars` / drop pickup) would be exact.

### #18. `WeaponCraterMice` divides by zero (`NaN` transform) when F1 `DigFor` is set to `0`
- **Verdict:** **CONFIRMED (Low — F1-only)**
- **Why:** `WeaponCraterMice.cpp:111` allows F1 slider `DigFor` down to `0`, and line 74 divides `H.T / Tuned(DigFor)` unconditionally (`0 / 0 = NaN` on the spawn frame, propagated by `FMath::Clamp` into `FTransform` scale and `Fx().Disc`).
- **Suggested fix check:** **Works cleanly.**

### #19. `WeaponPassTheCorn` infinite cob multiplication when F1 `HelpingHit >= 1.0`
- **Verdict:** **CONFIRMED (Low — F1-only)**
- **Why:** `WeaponPassTheCorn.cpp:173` allows F1 `HelpingHit` up to `2.0`, and line 153 gates Second Helping recursion on `C.Small > 0.99f` instead of a `bool bChild` flag, so every child cob spawns more child cobs until the pool cap fills permanently.
- **Suggested fix check:** **Works cleanly.**

### #20. `WeaponBathtubRegatta` collapses to a stationary wave if `Thickest` lands on `CarAt()`
- **Verdict:** **CONFIRMED (Low-Medium)**
- **Why:** `WeaponBathtubRegatta.cpp:24` computes `(Mid - CarAt()).GetSafeNormal2D()` with no zero fallback, producing `Way = (0, 0, 0)` and `Side = (0, 0, 0)` if `Mid` overlaps `CarAt()` in XY.
- **Suggested fix check:** **Works cleanly.**

### #21. `WeaponMovingHouse` launches newly added pieces from world origin `(0, 0, 0)`
- **Verdict:** **CONFIRMED (Medium)**
- **Why:** `WeaponMovingHouse.cpp:27,43-48` sets `P.From = P.At` (still `(0, 0, 0)` for newly added `FPiece`s) before line 48/61 initializes `P.At` from `Home`. Worse than the review noted: `WeaponMovingHouse.cpp:13` initializes `float Next = 0.f;` (only `Forget()` sets `4.f`), so on the **very first frame** of acquiring `MovingHouse` if `Forget()` has not run, `bDrop` is immediately `true` and *all* initial pieces fly in from `(0, 0, 0)`.
- **Suggested fix check:** **Works cleanly.**

### #22. `ExcuseMe` recipe (`Backfire` + `WhoopeeCushion`) deals zero damage to bosses and heavy enemies
- **Verdict:** **CONFIRMED (Medium)**
- **Why:** `TripRecipes.cpp:208-212` calls `Meta.Stunts.Hit` for `Juggle` at line 208 (before `if (S->bDead || Heavy(*S)) continue;` at line 209), but calls `Meta.Stunts.Hit` for `Sneeze` (`ExcuseMe`, `data/trip_recipes.csv:36`) at line 212 (after line 209), skipping all bosses and heavy surfers (`PushTaken < .4f`).
- **Suggested fix check:** **Works cleanly.**

### #23. `TripCurios2::Costs()` ("never ends a trip") can still kill the car under high `DamageTaken`
- **Verdict:** **CONFIRMED (Medium — exact math verified, no longer a guess)**
- **Why:** `TripCurios2.cpp:109-110` divides by `Journey.Level.Hits` (cancelled by `RoadTrip.cpp:228`), then `ARoundGame::HurtCar` (`RoundGame.cpp:1319`) multiplies by `FMath::Max(1.f + Weapons->Power().DamageTaken, 0.2f)`. So `Costs()` actually deals up to `0.5f * (Health - 0.05f * MaxHealth) * (1.f + DamageTaken)`. This kills from `20%` HP whenever `DamageTaken >= +1.67` — **reachable in normal Endless Laps without F1** via `TripLaps.cpp:299,304` (`NoBreather` `+0.35`, lap scaling `+0.12 * (Lap - 6)`) + `PaperCrown` (`TripCurios2.cpp:657`, `+0.25`) + `Passengers` (`+0.20`) + `SluiceRush` (`+0.15`).
- **Suggested fix check:**
  - Dividing `Most * .5f` (and `Want`) by `FMath::Max(1.f + N.Trip.Arms()->Power().DamageTaken, 0.2f)` inside `Costs()` **works cleanly**.
  - **The parenthetical alternative** (`"or clamp Health >= CarMax * .05f after calling HurtCar"`) is **BROKEN** for the same reason as Finding #2: `Super::HurtCar` has already called `Lose(true)` and wrecked the car.

### #24. `TripDares` packed luggage, `Pocket`, and empty `weapons` in `TripSave`
- **Verdict:** **CONFIRMED (Medium — with nuance on luggage & `Unarmed`)**
- **Why:**
  1. **Packed luggage:** `FTripDares::Keep` (`TripDares.cpp:329-334`) does not serialize which luggage was packed. `FTripDares::Resume` (`TripDares.cpp:340`) calls `Take(D)` (`TripDares.cpp:150-152`), which reads whatever is **currently packed** in `FTripBook::Get()` (requiring `Feature/Luggage` open). So luggage is *not* unconditionally lost if left untouched in the garage/book, **but** changing luggage in the garage before continuing a saved trip silently drops penalties or adds free `+Pay` luggage mid-trip (and tests/books without `Feature/Luggage` open lose it completely).
  2. **`Pocket` ("ON HOLD"):** Completely absent from `TripSave.cpp:135-347` — always lost on save/continue.
  3. **`if (Guns.Num()) Load.Weapons = Guns;` (`TripSave.cpp:297`):** Confirmed. Nuance: `Unarmed` *dares* (`BumperCars`/`SundayDriver`/`BareHands`) already clear `Load.Weapons` inside `FTripDares::Start()` during `Meta.Start()` (`RoadTrip.cpp:170`), so they stay unarmed; it *does* restore a spurious starting weapon if a saved trip had 0 weapons from `Swap` (#5) or unpacked `Unarmed` luggage (note: `trip_luggage.csv` has no `Unarmed` luggage today).
- **Suggested fix check:** **Works cleanly.**

### #25. 11 of 12 new Road Trip merges ignore F1 `"Start the effects of the merges on the car now"` (`AskedFor()`)
- **Verdict:** **CONFIRMED (Low-Medium)**
- **Why:** Verified across all `Weapon*.cpp` files: all 15 original main-game merges call `AskedFor()`, while among the 12 new Road Trip merges only `WeaponMovingHouse.cpp:34` calls `AskedFor()`. The other 11 never poll it even though `WeaponMerge.cpp:140,160` displays the trigger button on the `"Road Trip merges"` F1 page.
- **Suggested fix check:** **Works cleanly.**

### #26. `FTripPush::FPool` hardcodes `"CarRule"` attribution instead of `P.Of`
- **Verdict:** **CONFIRMED (Low)**
- **Why:** `TripCarRules.cpp:24,120` calls `Hit(Trip, *S, P.Flat, P.Share, FVector::ZeroVector);` omitting `Of` (which defaults to `Mine = "CarRule"`). Affects `ThermosFlask` (`TripCurios.cpp:377`), `DuckOnIce` & `ExtraSpicy` (`TripRecipes.cpp:178`), and `SwanBoat` (`TripCarRules.cpp:389` — note: the review named `IceCreamTruck`, but line 389 is `SwanBoat`).
- **Suggested fix check:** **Works cleanly.**

---

## What the review MISSED (worst first)

### Missed #1. `GoldenTicket` epic souvenir never grants its extra reroll (and starting `SpareKey` grants 0 rerolls) (High)
- **Where:** `data/trip_cards.csv:30,107`, `Game/Source/WipeoutBuggy/TripMeta.cpp:71-73,559`
- **How to trigger:**
  1. Pick up the epic souvenir `GoldenTicket` (`data/trip_cards.csv:107`: `Stat=Luck,0.12`, `Stat2=Rolls,1`, `"12% more luck and one more roll for new cards"`). `FTripMeta::Give` (`TripMeta.cpp:559`) hardcodes `if (Name == "SpareKey") Rolls += int32(P->Value) * Many;`, and `Loadout.cpp` ignores `"Rolls"` completely, so `GoldenTicket` grants **0 rerolls**.
  2. Buy `StartSouvenirs` in the shop (`TripMeta.cpp:73`) and start a trip where `RandomSouvenir` rolls `SpareKey` or `GoldenTicket`. Line 73 calls `Add(Souvenirs, P->Name, 1)` directly instead of `Give()`, bypassing line 559 and granting **0 rerolls**.
- **How bad:** **High.** Half of an epic souvenir's reward (`GoldenTicket`) never works, and `SpareKey` fails whenever granted at trip start.
- **Small fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripMeta.cpp
+++ b/Game/Source/WipeoutBuggy/TripMeta.cpp
@@ -70,7 +70,7 @@ void FTripMeta::Start(ARoadTrip& Trip)
 	if (const FTripPart* P = TripCards::Find(FirstStunt)) Add(Stunted, P->Name, FMath::Min(1 + FMath::RoundToInt(Shop.FindRef("StuntLevel")), StuntLevels));
 	Line(TEXT("trip_drivers.csv"), Trip.DriverName(), [&](const FDataRow& R) { if (const FTripPart* P = TripCards::Find(R.Name("Souvenir"))) Add(Souvenirs, P->Name, 1); });
 	if (const int32 Spares = FMath::Max(FMath::RoundToInt(Shop.FindRef("SecondSpare")), int32(TripSettings::bFirstSpare && Book.IsBeginner()))) Add(Souvenirs, "SecondSpare", Spares);
-	for (int32 i = FMath::RoundToInt(Shop.FindRef("StartSouvenirs")); i > 0; --i) if (const FTripPart* P = RandomSouvenir(0.f, false)) Add(Souvenirs, P->Name, 1);
+	for (int32 i = FMath::RoundToInt(Shop.FindRef("StartSouvenirs")); i > 0; --i) if (const FTripPart* P = RandomSouvenir(0.f, false)) { Add(Souvenirs, P->Name, 1); if (P->Stat == "Rolls") Rolls += FMath::RoundToInt(P->Value); if (P->Stat2 == "Rolls") Rolls += FMath::RoundToInt(P->Value2); }
@@ -556,7 +556,8 @@ void FTripMeta::Give(ARoadTrip& Trip, FName Name, int32 Many)
 	else if (P->Kind == ETripCard::Souvenir)
 	{
 		Add(Souvenirs, Name, Many); Count("Souvenirs", float(Many));
-		if (Name == "SpareKey") Rolls += int32(P->Value) * Many;
+		if (P->Stat == "Rolls") Rolls += FMath::RoundToInt(P->Value) * Many;
+		if (P->Stat2 == "Rolls") Rolls += FMath::RoundToInt(P->Value2) * Many;
 	}
```

### Missed #2. `Party` set tier 3 (`At6`: `"dancers take 75% more"`) ignores `DancePoint`, `DanceSwim`, and `DanceTwist` (High)
- **Where:** `Game/Source/WipeoutBuggy/TripSets.cpp:109`, `data/trip_sets.csv:5`, `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:1019`, `WeaponDanceFloor.cpp:168`, `WeaponGrandFinale.cpp:44`, `TripRecipes.cpp:192,198`
- **How to trigger:** Collect 6 `Party` set members (`At6`: `"A bigger beat every 7 seconds and dancers take 75% more"`), including Party flagship weapons/merges `DiscoBall`, `DanceFloor`, `GrandFinale`, or Party recipes `BeachOrchestra` / `SaturdayNight`. All of those put surfers into `ESurferClip::DancePoint`, `DanceSwim`, or `DanceTwist` (and `GrandFinale` lures them with `A.Clip = ESurferClip::DanceTwist`). `TripSets.cpp:109` only checks `S.StopClip == ESurferClip::Cheer` (and `Now < S.StopUntil`), so **zero actual dancing weapons or recipes trigger the +75% damage bonus**!
- **How bad:** **High.** Breaks the signature tier-3 synergy of the `Party` set with every dancing weapon and recipe in the set.
- **Small fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripSets.cpp
+++ b/Game/Source/WipeoutBuggy/TripSets.cpp
@@ -106,7 +106,8 @@ float FTripSets::More(const ARoadTrip& Trip, const FSurfer& S, FName Weapon) con
 	const double Now = Trip.Surfers->Clock();
 	if (const int32 T = Tier("Water"); T && (Now < S.WetUntil || S.IsSlowed(Now) || Now < S.FrozenUntil)) M *= T >= 3 ? 1.6f : 1.25f;
 	if (Tier("Animals") && IsOf(Weapon, "Animals")) M *= 1.25f;
-	if (Tier("Party") >= 3 && Now < S.StopUntil && S.StopClip == ESurferClip::Cheer) M *= 1.75f;
+	const auto bDancing = [](ESurferClip C) { return C == ESurferClip::Cheer || C == ESurferClip::DancePoint || C == ESurferClip::DanceSwim || C == ESurferClip::DanceTwist; };
+	if (Tier("Party") >= 3 && ((Now < S.StopUntil && bDancing(S.StopClip)) || (S.Lure && bDancing(S.Clip)))) M *= 1.75f;
 	return M;
 }
```

### Missed #3. `Trip.Pocket` ("ON HOLD" card) breaks on `Roll()` and can resurrect banished Stunts (High)
- **Where:** `Game/Source/WipeoutBuggy/TripMeta.cpp:412-427,577-586,601`
- **How to trigger:**
  1. On a level-up screen, press `P` / `LB` (`"Hold it"`) on a card to save it for the next level (`Trip.Pocket = Card.Name`), then press `R` / `X` (`"New cards"` / `Roll()`) to reroll the *current* level's cards. `Roll()` calls `DealLevel(Trip, Were)` (`TripMeta.cpp:584`), where `Were` contains the held card. `DealLevel` (`TripMeta.cpp:412-427`) never checks `!NotThese.Contains(Trip.Pocket)` and unconditionally clears `Trip.Pocket = NAME_None` at line 427 — so rerolling **immediately puts the held card back into the current reroll** (wasting a reroll slot) AND **destroys the hold** so it does not return on the next level.
  2. Put a Stunt on hold (`P` / `LB`), then immediately press `X` / `Y` (`"Never again"` / `Throw()`) on that Stunt (`Out.Add(Gone.Name)` at line 601). On the next level-up, `TripMeta.cpp:416-419` never checks `!Out.Contains(N)`, re-dealing the banished Stunt.
- **How bad:** **High.** Directly breaks the common `"Hold this card for next level, then reroll for something else right now"` play pattern and bypasses Stunt banishing.
- **Small fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripMeta.cpp
+++ b/Game/Source/WipeoutBuggy/TripMeta.cpp
@@ -409,11 +409,11 @@ void FTripMeta::DealLevel(ARoadTrip& Trip, TConstArrayView<FName> NotThese)
 		if (FindGold(Trip, Gold, NotThese)) { if (Deck.IsValidIndex(i)) Deck[i] = Gold; else Deck.Add(Gold); }
 	}
 	// Whatever was put aside last time.
-	if (!Trip.Pocket.IsNone() && !Has(Trip.Pocket))
+	if (!Trip.Pocket.IsNone() && !Has(Trip.Pocket) && !NotThese.Contains(Trip.Pocket))
 	{
 		const FName N = Trip.Pocket;
 		const TArray<FOffer> Can = Load.Possible();
-		if (const FTripPart* P = TripCards::Find(N))
+		if (const FTripPart* P = TripCards::Find(N); P && !Out.Contains(N))
 		{
 			const int32 L = Stunt(N);
 			if (P->Kind != ETripCard::Stunt || (L ? L < StuntLevels : Stunted.Num() < StuntPlaces())) Instead(Card(*P), Deck.Num() - 1);
@@ -423,8 +423,8 @@ void FTripMeta::DealLevel(ARoadTrip& Trip, TConstArrayView<FName> NotThese)
 			FOffer O = *Found; O.To = O.From + 1; Lift(Trip, O); Load.Describe(O);
 			Instead(Card(Trip, O), Deck.Num() - 1);
 		}
+		Trip.Pocket = NAME_None;
 	}
-	Trip.Pocket = NAME_None;
```
(Also clear `if (Trip.Pocket == Gone.Name) Trip.Pocket = NAME_None;` inside `FTripMeta::Throw` at `TripMeta.cpp:601`.)

### Missed #4. `NoRolls` rule (`FirstCome` luggage) breaks as soon as Boss #1 dies or any roll bonus is gained (Medium-High)
- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:163`, `Game/Source/WipeoutBuggy/TripMeta.h:46`, `Game/Source/WipeoutBuggy/TripMeta.cpp:223,559,588-591`, `TripLaps.cpp:262`, `TripDeals.cpp:437`
- **How to trigger:** Pack `FirstCome` luggage (`data/trip_luggage.csv:10`: `NoRolls`, `"No card can be rolled again or thrown out"`, `+10%` gas money) or play any detour/vacation stop with `NoRolls`. `TripDares.cpp:163` only sets `Trip.Meta.Rolls = Trip.Meta.Throws = 0;` once at `Start()`. As soon as Boss #1 is beaten, `TripMeta.cpp:223` executes `Rolls += Trip.BossCount - BossesWas;`, and `SpareKey` (`TripMeta.cpp:559`), Lap rewards (`TripLaps.cpp:262`), and Deals (`TripDeals.cpp:437`) also increment `Rolls`. Because `CanRoll()` (`TripMeta.h:46`) and `CanThrow()` (`TripMeta.cpp:590`) never check `!TripDares::HasRule("NoRolls")`, rerolls come right back on the very next level-up.
- **How bad:** **Medium-High.** Gives free `+10%` luggage gas money while the penalty stops working after the first boss.
- **Small fix:** Check `!TripDares::HasRule("NoRolls")` inside `CanRoll()`, `CanThrow()`, and `RollsLeft()`/`ThrowsLeft()` (or gate all increments to `Rolls`/`Throws` on `!TripDares::HasRule("NoRolls")`).

### Missed #5. `RubberChicken` souvenir immediately overwrites its own `Cheer` animation with `Hit` (Medium)
- **Where:** `Game/Source/WipeoutBuggy/TripCurios.cpp:361-365`, `Game/Source/WipeoutBuggy/TripStunts.cpp:33-37`
- **How to trigger:** Carry `RubberChicken` (`data/trip_cards.csv:92`: `"Taking a hit lets out a loud honk that makes nearby surfers stop and laugh"`) and take a hit near surfers. `TripCurios.cpp:363` sets `S->StopClip = ESurferClip::Cheer;`, and two lines later (`TripCurios.cpp:365`) calls `CurioHit(...)` with a non-zero `Kick`. `FTripStunts::Hit` (`TripStunts.cpp:33-37`) then overwrites `S.StopClip = ESurferClip::Hit;` (contrast `Kazoo` at `TripCurios.cpp:408-411`, which sets `StopClip = Cheer` *after* `CurioBang`).
- **How bad:** **Medium.** Wrong animation on `RubberChicken` and breaks its `Party` At6 synergy (`TripSets.cpp:109`).
- **Small fix:**
```diff
--- a/Game/Source/WipeoutBuggy/TripCurios.cpp
+++ b/Game/Source/WipeoutBuggy/TripCurios.cpp
@@ -359,10 +359,10 @@ struct FTripCurios : FTripExtra
 			for (FSurfer* S : Crowd.Gather(C, Radius))
 			{
 				if (S->bDead || S->Info->bBoss) continue;
-				S->StopUntil = FMath::Max(S->StopUntil, Until);
-				S->StopClip = ESurferClip::Cheer;
 				const FVector2f PushOut = (S->Flat() - C).GetSafeNormal() * 780.f;
 				CurioHit(Trip, *S, 18.f * StackScale(N), .24f * StackScale(N), FVector(PushOut.X, PushOut.Y, 360.f), "RubberChicken");
+				if (!S->bDead) { S->StopUntil = FMath::Max(S->StopUntil, Until); S->StopClip = ESurferClip::Cheer; }
 			}
```

### Missed #6. `ThermosFlask` puddles only burn at spawn time, and `FTripPush::Step` gives car boost from every `FPool` (Medium)
- **Where:** `Game/Source/WipeoutBuggy/TripCurios.cpp:375-392`, `Game/Source/WipeoutBuggy/TripCarRules.cpp:110-126`
- **How to trigger:**
  1. Carry `ThermosFlask` (`data/trip_cards.csv:93`: `"Ending a drift spills a hot coffee puddle that burns whoever steps in it"`) and finish a drift. `TripCurios.cpp:386-392` only applies `S->Burn` at spawn time; surfers stepping into the puddle over the next 5.5–9.5 seconds take raw pool damage without ever catching fire (missing `Fire` set fireworks at `TripSets.cpp:128`).
  2. Drive over any `FPool` (`ThermosFlask` hot coffee, `ExtraSpicy` burning puddle, `DuckOnIce` cold puddle). `TripCarRules.cpp:123` unconditionally grants `Trip.Car()->AddBoost(.06f)` every 0.5 s for all `FPool`s, not just `SwanBoat` water puddles.
- **How bad:** **Medium.** `ThermosFlask` misses its advertised burn-on-step behavior and `Fire` set synergy; all non-water puddles give unintended boost refill.
- **Small fix:** Add `float Burn = 0.f; bool bBoost = false;` to `FTripPush::FPool`, set `P.Burn` in `ThermosFlask` and `ExtraSpicy`, set `P.bBoost = true` only on `SwanBoat` (`TripCarRules.cpp:389`), and apply both inside `FTripPush::Step` (`TripCarRules.cpp:121-123`).

### Missed #7. `FTripMeta::Throw` skips `Lift()`, offering unlifted Level 1 replacement weapons late in a trip (Low-Medium)
- **Where:** `Game/Source/WipeoutBuggy/TripMeta.cpp:362-367,382,604-606`
- **How to trigger:** Reach `Trip.Rank >= 17` (where `Lift()` bumps new weapon offers to Level 2–4 so they stay viable) and press `X`/`Y` (`"Never again"` / Banish) on a level-up card. `FTripMeta::Throw` (`TripMeta.cpp:604-605`) calls `Load.Roll(...)` and inserts `Card(Trip, New[0])` without calling `Lift(Trip, New[0])` first (unlike `DealLevel` at line 382 and `Pocket` at line 423).
- **How bad:** **Low-Medium.** Replacement new weapons after a banish arrive 1–3 levels weaker than normal late-game offers.
- **Small fix:** Call `FOffer O = New[0]; Lift(Trip, O); Load.Describe(O); Deck[Index] = Card(Trip, O);` at `TripMeta.cpp:605`.

### Missed #8. `WeaponGarageSale` overwrites its own junk stagger timer, and `WeaponBathTime` spams launches when F1 `Room == 0` (Low)
- **Where:** `Game/Source/WipeoutBuggy/WeaponGarageSale.cpp:103-105`, `Game/Source/WipeoutBuggy/WeaponBathTime.cpp:150,207`
- **How to trigger:**
  1. Let `GarageSale`'s whirlwind finish (`Clear2()`). `WeaponGarageSale.cpp:103` sets `J.T = -0.03f * k;` to stagger the 12 flying junk pieces, and line 105 immediately overwrites it with `J.T = 0.f;`, causing all 12 pieces to fly, land, and play `"trip_sale_lands"` simultaneously on the exact same frame.
  2. Set F1 `"Bathtub express: how many fit in"` (`Room`, allowed range `0..16`, `WeaponBathTime.cpp:207`) to `0`. Whenever any surfer touches the front tub, `Tubs[0].Inside.Num() >= Fits` (`0 >= 0`) at `WeaponBathTime.cpp:150` is immediately `true`, bypassing the fire interval and launching a full salvo every ~0.45 s (`Ready` ramp).
- **How bad:** **Low.** Minor audio/visual bug on `GarageSale`; F1-only spam on `BathTime`.
- **Small fix:** Remove the redundant `J.T = 0.f;` at `WeaponGarageSale.cpp:105` (and guard `if (J.T < 0.f) continue;` in `Move`/`Draw`), and guard `WeaponBathTime.cpp:150` with `if (Fits > 0 && Tubs[0].Inside.Num() >= Fits)`.
