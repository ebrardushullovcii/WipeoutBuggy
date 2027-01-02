# Main Game Audit: What Cards, Tooltips and Tables Say vs What the Code Does

**Base commit:** `f417623b9d3dd053be5a6844718b284e188ad688` (`origin/claude/project-thread-4cjhg6`)
**Branch:** `vm/review-says-vs-does-main`
**Method:** Pure reading audit (no builds or simulation runs; Python scripts used only to cross-check CSV tables against formulas).

**What was read:**
- **Weapons, evolutions, super weapons, effects, reactions, card signs & Upgrade Book:** `data/weapons.csv`, `data/weapon_levels.csv`, `data/weapon_evolutions.csv`, `data/weapon_evolution_stats.csv`, `data/super_weapons.csv`, `data/merge_effect_stats.csv`, `data/effects.csv`, `data/reactions.csv`, `data/card_signs.csv`, plus `Loadout.h/.cpp`, `CarEffects.cpp`, `LootScreen.cpp`, `CardSigns.cpp`, `MenuBook.cpp`, `Arsenal.cpp`, `ArsenalWeapons.cpp`, `WeaponMerge.cpp`, `WeaponTrick.cpp`, `EndlessReactions.cpp`, and all Main Game `Weapon*.cpp/.h` files.
- **Towers, upgrades, merged towers, special squares & road items:** `data/towers.csv`, `data/tower_upgrades.csv`, `data/tower_stats.csv`, `data/merged_towers.csv`, `data/handbags.csv`, `data/items.csv`, `data/secret_towers.csv`, `data/square_kinds.csv`, `data/tower_flyers.csv`, plus `TowerLooks.inl`, `TowerActor.cpp`, `StormTowers.cpp`, `PhonyAct.cpp`, `GurgleAct.cpp`, `KickerAct.cpp`, `GlareAct.cpp`, `WhistlerAct.cpp`, `MaxAct.cpp`, `OuchAct.cpp`, `SubletAct.cpp`, `ToppsAct.cpp`, `NorbertAct.cpp`, `ClamAct.cpp`, `MergedTowers.cpp`, `MergedCrowds.cpp`, `MergedMax.cpp`, `MergedShows.cpp`, `TowerSquares.cpp`, `BuildCompare.cpp`, `BuildRules.cpp`, `ItemActs.cpp`.
- **Cars, drivers, garage, unlocks, hats, wheel, trophies, bosses, enemies & menus:** `data/cars.csv`, `data/car_extras.csv`, `data/garage_upgrades.csv`, `data/garage_stats.csv`, `data/secret_cars.csv`, `data/drivers.csv`, `data/unlocks.csv`, `data/tank_hats.csv`, `data/wheel_fields.csv`, `data/finds.csv`, `data/difficulties.csv`, `data/boss_tips.csv`, `data/enemy_tips.csv`, `data/enemies.csv`, `data/maps.csv`, `data/waves.csv`, `data/rules.csv`, `data/endless.csv`, `data/map_events.csv`, `data/enemy_moves.csv`, `data/trophies.csv`, `data/surprises.csv`, plus `Challenges.cpp`, `TankHats.cpp`, `Finds.cpp`, `FindsWheel.cpp`, `BuggySim.cpp`, `NewerEnemies.cpp`, `NewCars.h/.cpp`, `NewCarTricks.cpp`, `HomeCars.cpp`, `HomeCarTricks.cpp`, `CarTrick.cpp`, `FreshBosses.cpp`, `FreshFights.cpp`, `Newcomers.cpp`, `Trophies.cpp`, `MoonTrick.cpp`, `MenuPrep.cpp`, `MenuResults.cpp`, `MenuSettings.cpp`, `MenuTrophies.cpp`, `GameSettings.cpp`, and `RoundScreens.cpp` (HUD strings/tooltips).

**What wasn't reached:**
- Map-specific surprise scripts (`Surprises*.cpp`) line-by-line against `data/surprises.csv` developer descriptions (which are not player-facing tooltips).
- Phone-only layout overrides (`PhonePicture.cpp`, `BuildPhone.cpp`, `MenuPhone.cpp`, `RoundPhone.cpp`) beyond checking shared text constants.
- Tutorial step prompts (`Tutorial.cpp`, `FirstHour.cpp`) line-by-line.

**Deduplication:** Findings already reported in `origin/vm/review-*`, `origin/vm/check-*`, `origin/trip-jobs/4-10-windows-by-reading`, and the existing Main Game docs (`docs/findings/texts-and-truth.md`, `tables-against-code.md`, `upgrade-cards.md`, `cars-and-drivers.md`, `game-texts.md`) are intentionally omitted — including `GuestList`/`SmallSurfer` (`review-886-achievements-cloud-saves.md`), `LongerLasting` on sharks/ducks (`upgrade-cards.md`), `FasterFiring` on trigger-gated weapons (`upgrade-cards.md`), `Surfer king's crown` / `"boost board"` / `"Banks"` / `"beach"` / `"tower defense"` (`review-all-texts.md`), `FireBrigade` with `Tank()==nullptr` in Road Trip (`review-trip-weapons-and-merges.md`), `Dividend Day` tier 5 XP (`texts-and-truth.md`), and `BellaForte`/`ProfessorPuddle`/`RunawayPiano` (`cars-and-drivers.md`).

---

## Summary Table

| # | Item | What it says (`file:line`) | Real number or behaviour (`file:line`) | Severity |
|---|---|---|---|---|
| 1 | `FireBrigade` super weapon | `"10 brigade kills can patch tank or car"` (`data/weapons.csv:47`) | Once the tank hits its per-wave repair cap (`MostPerWave = 20` HP) while still below 99.9% HP, `Send()` returns `false` instead of falling back to healing a damaged car (`Game/Source/WipeoutBuggy/WeaponFireBrigade.cpp:196-197`) | Medium |
| 2 | `RubberDuckArmy` Level 3 | `"A third duck. They run at surfers instead of waiting"` (`data/weapon_levels.csv:24`) | Ducks run at surfers identically at Levels 1 and 2; `MoveDucks` only checks `Level >= 5` for the giant duck (`Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:448-506`) | Medium |
| 3 | `SharkPack` Level 3 | `"A third shark. They jump and bite everyone they land on"` (`data/weapon_levels.csv:9`) | Sharks already leap and AoE-bite everyone within `W.Radius` (`1.5 m` at L1) from Level 1; `MoveSharks` only checks `Level >= 5` for the huge shark (`Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:129-196`) | Medium |
| 4 | `BubbleBlower` Level 3 | `"A third bubble. They float higher"` (`data/weapon_levels.csv:124`) | Every level lifts surfers to the same hardcoded height `Skyward(80 + 330 * Eased(A))` (`4.1 m`); L3 increases float duration `StopSeconds` `1.6 -> 1.8 s`, not height (`Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:739-741`) | Medium |
| 5 | `RiggedRita` in Upgrade Book | Listed under Main Game `"All upgrades -> Surfers"` with combat tip `"Her claw follows your car and then stops. Turn away when it stops"` (`Game/Source/WipeoutBuggy/MenuBook.cpp:227,756`, `data/enemies.csv:33`, `data/boss_tips.csv:12`) | Never spawns on any Main Game map (`data/maps.csv:2-9`, `data/waves.csv`) and has no Main Game fight logic; Road Trip-only boss (`data/trip_bosses.csv:12`), so `ComesOn()` is empty (`Game/Source/WipeoutBuggy/MenuBook.cpp:720-731,757-758`) | Medium |
| 6 | `MergesOne` (`Renovation`) trophy | `"Merge two towers in Endless"` (`data/trophies.csv:42`; also `data/README.md:188`) | Unlocks in normal rounds too: `MergeChance = 20` (`data/rules.csv:91`) allows merging in 20% of normal rounds, `GiveSticker` fires (`Game/Source/WipeoutBuggy/MergedTowers.cpp:144-156,214`), and `Trophies.cpp:100-102` does not require Endless | Medium |
| 7 | `RoofTower` Level 5 | `"Twin barrels"` (`data/weapon_levels.csv:51`) | Weapon mounts baby towers in roof car seats, not gun barrels; Level 5 (`Twins()`) adds a second baby seat (`Game/Source/WipeoutBuggy/WeaponRoofTower.cpp:17-40,225`) | Medium |
| 8 | `RampTower` `StuntShow` Tier 2 (`Score cards`) | `"Up to four flips off the ramp speed up its shots for 8 seconds"` (`data/tower_upgrades.csv:75`) | Already active from Base Tier 0 (`TrickFireRate = 0.1`, `TrickMost = 4`, `TrickSeconds = 8` in `data/tower_stats.csv:294-296`, `Game/Source/WipeoutBuggy/KickerAct.cpp:141`); Tier 2 triples `TrickFireRate` from `0.1` to `0.3` (`data/tower_stats.csv:299-301`) | Medium |
| 9 | `Decoy` `Superstar` Tier 4 (`Fan club`) | `"Goose knights fall for it too and leave you alone"` (`data/tower_upgrades.csv:53`) | Unlocks luring `CarHunter` (`Game/Source/WipeoutBuggy/PhonyAct.cpp:542-554`), which is named `"Car hunter"` everywhere else in `data/enemies.csv:6`, `data/enemy_tips.csv:7`, wave intros, and the Upgrade Book | Low-Medium |
| 10 | `Lawnmower` trick (`FreshCut`) | `"Sucks in small surfers and shoots them out of the side as hay bales"` (`data/car_extras.csv:7`) | `bNormalOnesToo = true` by default (`Game/Source/WipeoutBuggy/NewCars.h:62`), so `Fits()` (`Game/Source/WipeoutBuggy/NewCarTricks.cpp:202`) sucks in both `SmallSurfer` and ordinary `Surfer` | Low |
| 11 | `BeachBall` L4 & `TornadoDrift` L4 | `"Keeps bouncing much longer"` (`data/weapon_levels.csv:15`) / `"Lasts much longer"` (`data/weapon_levels.csv:60`) | `BeachBall` L4 adds only `+1` bounce (`7 -> 8`, `+14%`, half of L2's `5 -> 7` `"Two more bounces"`), while its main jump is fire rate (`Interval` `3.2 -> 2.2 s`). `TornadoDrift` L4 adds `+1 s` (`5 -> 6 s`, `+20%`, smaller proportionally than L2's `4 -> 5 s` `"Lasts longer"`) | Low |

---

## Detailed Findings (Worst First)

### 1. `FireBrigade` stops healing a damaged car once the tank hits its per-wave repair cap (Medium)

- **What it says:** `data/weapons.csv:47`
  `"Fire and water make steam. 10 brigade kills can patch tank or car"`
- **What the code does:** `Game/Source/WipeoutBuggy/WeaponFireBrigade.cpp:193-205`
  ```cpp
  bool Send(const FVector& From)
  {
      if (Buckets.Num() >= 12 || Round().IsOver()) return false;
      const bool bTank = Round().TankShare() < 0.999f && Effect(TEXT("TankHealth")) > 0.f; // at 0 in F1 they are all for the car
      if (bTank ? Given >= Effect(TEXT("MostPerWave")) : Round().CarHealth() >= Round().CarMax()) return false;
  ```
  When the water tank is damaged (`TankShare() < 0.999f`) and has already received `MostPerWave` (`20` HP from `data/merge_effect_stats.csv:45`) in the current wave, `bTank` still evaluates to `true`, so line 197 hits `Given >= Effect(TEXT("MostPerWave"))` and returns `false`. Even if the player's car is badly damaged, `FireBrigade` holds its full bucket for the rest of the wave and never patches the car. (This is a Main Game bug, separate from the Road Trip `Tank()==nullptr` bug already noted in `review-trip-weapons-and-merges.md`.)
- **How to trigger:** Merge `FireBrigade` in any Main Game round. Let the tank take more than 20 HP of damage and let the car also take damage. Get 10+ `FireBrigade` kills until the tank receives its `MostPerWave` (20 HP) cap in that wave, then get 10 more `FireBrigade` kills in the same wave. No bucket is sent to the damaged car.
- **How bad:** Medium — breaks the promised car-healing fallback right when both tank and car are under heavy pressure in late waves.
- **Suggested fix:**
  ```diff
  --- a/Game/Source/WipeoutBuggy/WeaponFireBrigade.cpp
  +++ b/Game/Source/WipeoutBuggy/WeaponFireBrigade.cpp
  @@ -193,8 +193,9 @@
   	bool Send(const FVector& From)
   	{
   		if (Buckets.Num() >= 12 || Round().IsOver()) return false;
  -		const bool bTank = Round().TankShare() < 0.999f && Effect(TEXT("TankHealth")) > 0.f; // at 0 in F1 they are all for the car
  -		if (bTank ? Given >= Effect(TEXT("MostPerWave")) : Round().CarHealth() >= Round().CarMax()) return false;
  +		const bool bTank = Round().TankShare() < 0.999f && Effect(TEXT("TankHealth")) > 0.f && Given < Effect(TEXT("MostPerWave")); // at 0 in F1 they are all for the car
  +		if (!bTank && Round().CarHealth() >= Round().CarMax()) return false;
   		FBucket B;
   		B.From = From + Skyward(60); B.bTank = bTank;
  ```

---

### 2. `RubberDuckArmy` Level 3 promises a behavior change that already exists from Level 1 (Medium)

- **What it says:** `data/weapon_levels.csv:24`
  `RubberDuckArmy_3`: `"A third duck. They run at surfers instead of waiting"`
- **What the code does:** `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:407-506` (`FireDucks` and `MoveDucks`)
  `MoveDucks` checks `Level` only once, at line 464 (`const bool bGiant = Level >= 5 && i == Want - 1;`). Level 1 and Level 2 ducks already charge directly at surfers in the exact same way; there is no `"waiting"` phase at L1–L2 and no AI change at L3. What Level 3 actually changes in `data/weapon_levels.csv:23-24` is `Count` `2 -> 3`, `Damage` `53 -> 60`, `Interval` `3.5 -> 2.9 s`, `Radius` `3.2 -> 3.9 m`, and `Reach` `16.1 -> 19.5 m`.
- **How to trigger:** Pick `RubberDuckArmy` at Level 1 and watch the duck march out and charge surfers; then upgrade to Level 3 in a chest and read the card text.
- **How bad:** Medium — misleads the player into thinking Level 3 unlocks active targeting/chasing behavior.
- **Suggested fix:**
  ```diff
  --- a/data/weapon_levels.csv
  +++ b/data/weapon_levels.csv
  @@ -21,7 +21,7 @@
   CoconutMortar_5,CoconutMortar,5,34,1.74,3,7,90,0,0,0,0,0,0,0,1,Three coconuts at once
   RubberDuckArmy_1,RubberDuckArmy,1,52,4,1,3,14,0,0,0,0,0,0,0,0.7,One duck
   RubberDuckArmy_2,RubberDuckArmy,2,53,3.5,2,3.2,16.1,0,0,0,0,0,0,0,0.78,A second duck
  -RubberDuckArmy_3,RubberDuckArmy,3,60,2.9,3,3.9,19.5,0,0,0,0,0,0,0,0.86,A third duck. They run at surfers instead of waiting
  +RubberDuckArmy_3,RubberDuckArmy,3,60,2.9,3,3.9,19.5,0,0,0,0,0,0,0,0.86,A third duck, faster and with a bigger blast
   RubberDuckArmy_4,RubberDuckArmy,4,60,2.4,5,4.4,22,0,0,0,0,0,0,0,0.93,Five ducks
  ```

---

### 3. `SharkPack` Level 3 promises a jump-and-AoE-bite behavior that already exists from Level 1 (Medium)

- **What it says:** `data/weapon_levels.csv:9`
  `SharkPack_3`: `"A third shark. They jump and bite everyone they land on"`
- **What the code does:** `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:129-196` (`BiteNow` and `MoveSharks`)
  Sharks already rush in, leap (`Shark_Bite`), and damage every surfer inside `W.Radius` (`1.5 m` at L1) starting at Level 1. `MoveSharks` only inspects `Level` at line 161 (`Level >= 5 && i == 0` for the huge shark). Level 3 actually upgrades `Count` `2 -> 3`, `Damage` `32 -> 43`, `Interval` `1.09 -> 0.85 s`, `Radius` `1.61 -> 1.95 m`, and `Reach` `11.8 -> 14.9 m`.
- **How to trigger:** Pick `SharkPack` at Level 1 (it already leaps and hits groups within `1.5 m`), then inspect the Level 3 upgrade card in a chest or the Upgrade Book.
- **How bad:** Medium — implies Level 3 unlocks leap/AoE splash when that is already the base attack.
- **Suggested fix:**
  ```diff
  --- a/data/weapon_levels.csv
  +++ b/data/weapon_levels.csv
  @@ -6,7 +6,7 @@
   PersonalWave_5,PersonalWave,5,41,1.03,1,0,15,360,0,0,1,0,0,0,1,A wave all around the car
   SharkPack_1,SharkPack,1,19.8,3.2,1,1.5,10,360,0,0,0,0,0,0,0.7,One shark
   SharkPack_2,SharkPack,2,32,1.09,2,1.61,11.8,360,0,0,0,0,0,0,0.78,A second shark
  -SharkPack_3,SharkPack,3,43,0.85,3,1.95,14.9,360,0,0,0,0,0,0,0.86,A third shark. They jump and bite everyone they land on
  +SharkPack_3,SharkPack,3,43,0.85,3,1.95,14.9,360,0,0,0,0,0,0,0.86,A third shark with a wider, faster bite
   SharkPack_4,SharkPack,4,60,0.66,4,2.1,17.2,360,0,0,0,0,0,0,0.93,A fourth shark
  ```

---

### 4. `BubbleBlower` Level 3 promises higher float height, but height is fixed at all levels (Medium)

- **What it says:** `data/weapon_levels.csv:124`
  `BubbleBlower_3`: `"A third bubble. They float higher"`
- **What the code does:** `Game/Source/WipeoutBuggy/ArsenalWeapons.cpp:739-741` (`MoveBubbles`)
  ```cpp
  const float Long = FMath::Max(B.W.L->StopSeconds, 0.5f);
  const float A = FMath::Min(B.T / Long, 1.f);
  B.At = B.From + Skyward(80.f + 330.f * Eased(A)) + FVector(FMath::Sin(B.T * 2.3f + B.Yaw), FMath::Cos(B.T * 1.9f + B.Yaw), 0) * 60.f * A;
  ```
  Every level lifts caught surfers to the exact same peak height (`80 + 330 = 410 cm` = `4.1 m`). What Level 3 actually changes in `data/weapon_levels.csv:123-124` is `StopSeconds` `1.6 -> 1.8 s` (longer hold time), `Count` `2 -> 3`, `Damage` `123 -> 225`, `Interval` `2.7 -> 2.0 s`, and `Reach` `17.2 -> 21 m`.
- **How to trigger:** Compare `BubbleBlower` at Level 2 and Level 3 in a round or check the Level 3 description in the Upgrade Book.
- **How bad:** Medium — describes a non-existent height change instead of the actual longer hold time and damage/reach jump.
- **Suggested fix:**
  ```diff
  --- a/data/weapon_levels.csv
  +++ b/data/weapon_levels.csv
  @@ -121,7 +121,7 @@
   SunscreenSlick_5,SunscreenSlick,5,26,0.52,1,5.3,0,0,0,0,0,8,0,1.3,1,A giant bottle
   BubbleBlower_1,BubbleBlower,1,72,3.2,1,0,15,0,0,0,0,0,0,1.5,0.8,One bubble
   BubbleBlower_2,BubbleBlower,2,123,2.7,2,0,17.2,0,0,0,0,0,0,1.6,0.85,A second bubble
  -BubbleBlower_3,BubbleBlower,3,225,2,3,0,21,0,0,0,0,0,0,1.8,0.9,A third bubble. They float higher
  +BubbleBlower_3,BubbleBlower,3,225,2,3,0,21,0,0,0,0,0,0,1.8,0.9,A third bubble. They float longer and pop harder
   BubbleBlower_4,BubbleBlower,4,230,1.74,5,0,24,0,0,0,0,0,0,2,0.95,Five bubbles
  ```

---

### 5. Road Trip-only boss `RiggedRita` is shown in the Main Game Upgrade Book with no maps/waves (Medium)

- **What it says:** `Game/Source/WipeoutBuggy/MenuBook.cpp:227,756-758`, `data/enemies.csv:33`, `data/boss_tips.csv:12`
  Opening `"All upgrades -> Surfers"` lists `"Rigged Rita"` alongside the 10 Main Game bosses with the tip `"Her claw follows your car and then stops. Turn away when it stops"`.
- **What the code/data does:** None of the 8 Main Game maps in `data/maps.csv:2-9` assign `RiggedRita` as `MidBoss` or `EndBoss`, `data/waves.csv` contains zero `RiggedRita` rows, and neither `BossMoves.cpp` nor `FreshFights.cpp` implements her fight. She only exists as a Road Trip boss (`data/trip_bosses.csv:12`, `TripBosses.cpp`). Consequently `ComesOn("RiggedRita")` (`MenuBook.cpp:720-731`) always returns empty, so her Main Game Upgrade Book entry shows a boss tip with no `"Where and when"` section.
- **How to trigger:** From the Main Game title or pause menu, open `"All upgrades"` -> `"Surfers"` and select `"Rigged Rita"`.
- **How bad:** Medium — presents a boss from another mode inside the Main Game's reference book, making players wonder where to find her.
- **Suggested fix:** Filter `EnemyList` in `MenuBook.cpp:227` to exclude bosses that never appear in any Main Game map's wave list (unless `bUnfinished` is enabled in F1):
  ```diff
  --- a/Game/Source/WipeoutBuggy/MenuBook.cpp
  +++ b/Game/Source/WipeoutBuggy/MenuBook.cpp
  @@ -224,7 +224,14 @@
   			for (const FDataRow& R : Data().Table("cars").Rows) if (const FName N(*R.Cells[0]); bUnfinished ? Data().Table("car_extras").Find(N) != nullptr : UProfile::InGame("Car", N) && !Menu.Me().IsSecret(N)) Out.Add(N);
   			Out.Append(UProfile::Parts());
   		}
  -		if (Part == EnemyList) for (const bool bBoss : { false, true }) for (const FDataRow& R : Data().Table("enemies").Rows) if (const FName N(*R.Cells[0]); Data().Enemy(N).bBoss == bBoss) Out.Add(N);
  +		if (Part == EnemyList) for (const bool bBoss : { false, true }) for (const FDataRow& R : Data().Table("enemies").Rows)
  +		{
  +			const FName N(*R.Cells[0]);
  +			if (Data().Enemy(N).bBoss != bBoss) continue;
  +			if (bBoss && !bUnfinished && !Data().Table("maps").Rows.ContainsByPredicate([N](const FDataRow& M) { return M.Name("MidBoss") == N || M.Name("EndBoss") == N; })) continue;
  +			Out.Add(N);
  +		}
   		return Out;
   	}
  ```

---

### 6. Achievement `MergesOne` (`Renovation`) still says `"Merge two towers in Endless"`, even though normal rounds allow merges too (Medium)

- **What it says:** `data/trophies.csv:42`
  `MergesOne,Renovation,Main,Collection,MergedTowers,1,10,False,tower-slushie-machine,Merge two towers in Endless`
  (The same outdated statement also remains in `data/README.md:188`: `"Two finished towers may only merge in endless mode, for MergeXp."`)
- **What the code/data does:**
  - `data/rules.csv:91`: `MergeChance = 20` (`20%` of normal rounds allow merging one pair of finished neighbours for `MergeRoundXp = 1500` XP).
  - `Game/Source/WipeoutBuggy/MergedTowers.cpp:144-156,214`: `AllowedThisRound()` permits the merge on lucky normal rounds and `Buy()` calls `Round.GiveSticker(Becomes.Name, Becomes.DisplayName)`.
  - `Game/Source/WipeoutBuggy/Trophies.cpp:100-102`: `FromProfile()` counts `Me.HasSticker(...)` for `MergedTowers` with no Endless-mode requirement.
  - Note: `MenuBook.cpp:782` was already updated to say `"Merge two finished towers side by side."` whenever `MergedTowers::Chance() > 0.f`, leaving `trophies.csv:42` out of sync.
- **How to trigger:** Play a normal (non-Endless) round whose seed passes `IsLucky()` (`20%` chance), max two compatible neighbouring towers, merge them for 1,500 XP. `Renovation` unlocks immediately without entering Endless.
- **How bad:** Medium — tells players they must reach Endless mode to earn an achievement that actually triggers in normal rounds.
- **Suggested fix:**
  ```diff
  --- a/data/trophies.csv
  +++ b/data/trophies.csv
  @@ -39,7 +39,7 @@
   HatsThree,Hat Trick,Main,Collection,Hats,3,10,False,tank-face-worried,Win 3 hats for the water tank
   HatsAll,One Head Too Few,Main,Collection,Hats,All,20,False,tower-bad-hair-day,Win every hat for the water tank
   SupersAll,Mad Scientist's License,Main,Collection,SuperWeapons,All,20,False,nuclear-ducks,Have every super weapon once
  -MergesOne,Renovation,Main,Collection,MergedTowers,1,10,False,tower-slushie-machine,Merge two towers in Endless
  +MergesOne,Renovation,Main,Collection,MergedTowers,1,10,False,tower-slushie-machine,Merge two finished towers
   MergesAll,Urban Planning,Main,Collection,MergedTowers,All,30,False,tower-frankenfridge,Have every merged tower once
  ```

---

### 7. `RoofTower` Level 5 says `"Twin barrels"` instead of two baby towers/seats (Medium)

- **What it says:** `data/weapon_levels.csv:51`
  `RoofTower_5`: `"Twin barrels"`
- **What the code does:** `Game/Source/WipeoutBuggy/WeaponRoofTower.cpp:17-40,225`
  `RoofTower` is implemented as baby towers riding in roof car seats (`FBabyAct`), not a gun turret with barrels. At Level 5 (`Count = 2`), `Twins()` activates a second baby tower seat (`for (int32 i = 0; i < (Twins() ? 2 : 1); ++i)`).
- **How to trigger:** Level `RoofTower` from 4 to 5 in a chest, or view `RoofTower` Level 5 in the Upgrade Book.
- **How bad:** Medium — leftover description from an earlier turret concept that clashes with what the player sees on their car roof.
- **Suggested fix:**
  ```diff
  --- a/data/weapon_levels.csv
  +++ b/data/weapon_levels.csv
  @@ -48,7 +48,7 @@
   RoofTower_2,RoofTower,2,37,2.7,1,2.9,32,0,0,0,0,0,0,0,0.58,Hits harder
   RoofTower_3,RoofTower,3,64,1.65,1,3.4,37,0,0,0,0,0,0,0,0.72,Fires faster
   RoofTower_4,RoofTower,4,64,1.04,1,4.2,42,0,0,0,0,0,0,0,0.86,Bigger shots
  -RoofTower_5,RoofTower,5,64,0.68,2,4.7,45,0,0,0,0,0,0,0,1,Twin barrels
  +RoofTower_5,RoofTower,5,64,0.68,2,4.7,45,0,0,0,0,0,0,0,1,Two seats on the roof
  ```

---

### 8. `RampTower` `StuntShow` Tier 2 (`Score cards`) reads like a new unlock, but flips already speed up shots at Tier 0 (Medium)

- **What it says:** `data/tower_upgrades.csv:75`
  `RampTower_StuntShow_2` (`Score cards`): `"Up to four flips off the ramp speed up its shots for 8 seconds"`
- **What the data/code does:**
  - `data/tower_stats.csv:294-296`: `RampTower_Base_0` already sets `TrickFireRate = 0.1`, `TrickMost = 4`, `TrickSeconds = 8`.
  - `Game/Source/WipeoutBuggy/KickerAct.cpp:141`: `if (Flips && T.Stat("TrickFireRate") > 0.f) { Hot = FMath::Min(T.Stat("TrickMost", 4.f), (float)Flips) * T.Stat("TrickFireRate"); HotUntil = Now + T.Stat("TrickSeconds", 8.f); ... }` runs on an un-upgraded Tier 0 ramp tower (`+10%` per flip, up to `+40%` for 8 s).
  - `data/tower_stats.csv:299-301`: `RampTower_StuntShow_2` keeps `TrickMost = 4` and `TrickSeconds = 8` identical, and triples `TrickFireRate` from `0.1` to `0.3` (`+30%` per flip, up to `+120%` for 8 s).
- **How to trigger:** Build a Tier 0 `RampTower`, flip off it (the HUD already reports `", her kid shoots faster"` via `KickerAct.cpp:144`), then inspect `StuntShow` Tier 2 (`Score cards`) in the build screen or Upgrade Book.
- **How bad:** Medium — hides that the base tower already rewards flips and obscures that Tier 2 triples the flip speed bonus.
- **Suggested fix:**
  ```diff
  --- a/data/tower_upgrades.csv
  +++ b/data/tower_upgrades.csv
  @@ -72,7 +72,7 @@
   Whirlpool_Plughole_5,Whirlpool,Plughole,5,Going down,340,Pulls surfers in from wider out and washes them down for longer
   Whirlpool_Plughole_6,Whirlpool,Plughole,6,Royal flush,720,Every two minutes washes the whole road 90 m back
   RampTower_StuntShow_1,RampTower,StuntShow,1,Springy ramp,30,Launches you higher and farther
  -RampTower_StuntShow_2,RampTower,StuntShow,2,Score cards,50,Up to four flips off the ramp speed up its shots for 8 seconds
  +RampTower_StuntShow_2,RampTower,StuntShow,2,Score cards,50,Flips off the ramp speed up its shots three times as much (up to four flips for 8 seconds)
   RampTower_StuntShow_3,RampTower,StuntShow,3,Ring of fire,120,Jump through the burning hoop and land with a fiery blast
  ```

---

### 9. `Decoy` `Superstar` Tier 4 (`Fan club`) calls `CarHunter` `"Goose knights"` (Low-Medium)

- **What it says:** `data/tower_upgrades.csv:53`
  `Decoy_Superstar_4` (`Fan club`): `"Goose knights fall for it too and leave you alone"`
- **What the code/data does:** `Game/Source/WipeoutBuggy/PhonyAct.cpp:542-554` checks `T.Stat("LuresAll") > 0.f` so the Decoy lures `CarHunter`. In `data/enemies.csv:6`, `data/enemy_tips.csv:7`, wave intros, and the Upgrade Book, this enemy is called `"Car hunter"` (`DisplayName = Car hunter`). The name `"Goose knights"` does not appear anywhere else in `data/` or the UI (only `data/unlocks.csv:17` descriptively mentions `"knights off their geese"`).
- **How to trigger:** Inspect `Decoy` -> `Superstar` Tier 4 (`Fan club`) in the build screen or Upgrade Book.
- **How bad:** Low-Medium — players checking the Upgrade Book for `"Goose knights"` will not find an entry under that name.
- **Suggested fix:**
  ```diff
  --- a/data/tower_upgrades.csv
  +++ b/data/tower_upgrades.csv
  @@ -50,7 +50,7 @@
   Decoy_Superstar_1,Decoy,Superstar,1,Flashy entrance,30,Flashes and hurts everyone around when it lands
   Decoy_Superstar_2,Decoy,Superstar,2,Red carpet,50,Surfers drop everything for it and stay longer
   Decoy_Superstar_3,Decoy,Superstar,3,Paparazzi,120,Blinds surfers with flashbulbs and holds even more
  -Decoy_Superstar_4,Decoy,Superstar,4,Fan club,240,Goose knights fall for it too and leave you alone
  +Decoy_Superstar_4,Decoy,Superstar,4,Fan club,240,Car hunters fall for it too and leave you alone
   Decoy_Superstar_5,Decoy,Superstar,5,VIP pass,380,Surfers who admire it drop more XP when beaten
  ```

---

### 10. `Lawnmower` trick (`FreshCut`) says it only sucks in `"small surfers"`, but sucks in ordinary surfers too (Low)

- **What it says:** `data/car_extras.csv:7`
  `"Sucks in small surfers and shoots them out of the side as hay bales"`
- **What the code does:** `Game/Source/WipeoutBuggy/NewCars.h:62` sets `static inline bool bNormalOnesToo = true;`, and `Game/Source/WipeoutBuggy/NewCarTricks.cpp:202` checks:
  ```cpp
  static bool Fits(const FSurfer& S) { return S.Info->Name == "SmallSurfer" || (FNewCars::bNormalOnesToo && S.Info->Name == "Surfer"); }
  ```
  By default, `FreshCut` bales both `SmallSurfer` and ordinary `Surfer` enemies, while shaving larger specials/bosses.
- **How to trigger:** Drive the `Lawnmower` in any normal wave with regular surfers (`Surfer`) and activate `FreshCut` — regular surfers are sucked in and shot out as hay bales.
- **How bad:** Low — understates the trick's usefulness; players reading the garage card may think it only works when `CrowdCarrier` spawns `SmallSurfer`s.
- **Suggested fix:**
  ```diff
  --- a/data/car_extras.csv
  +++ b/data/car_extras.csv
  @@ -4,7 +4,7 @@
   MonsterTruck,MonsterTruck,Sand,1.6,Tricks,Bodyguard,0.5,40,0,BellyFlop,12,0,9,0.45,0.04,0.5,Jumps and flips that land on sand fill a lot more boost,Towers near you take less damage,Slams down out of a jump and leaves a crater,True
   TowTruck,TowTruck,Dirt,1.6,Drifts,MoveTower,1,10,0,HammerThrow,14,2,11,0.4,0.03,0,Drifts on dirt roads fill a lot more boost,Can tow a tower to another square with all its upgrades,Spins on the spot with everyone on its chain and lets go,True
   IceCreamTruck,IceCreamTruck,Sand,1.4,Both,Queue,0.25,35,0,DroppedScoop,16,5,12,0.35,0.03,0,Tricks and drifts on sand fill more boost,Surfers queuing for ice cream take more damage from towers,Drops a giant scoop. Surfers fight over it until it bursts,True
  -Lawnmower,Lawnmower,Grass,1.4,Both,Compost,0.03,4,0,FreshCut,14,3,5,0.4,0.03,0,Tricks and drifts on grass fill more boost,A hay bale that rolls into a tower repairs it a little,Sucks in small surfers and shoots them out of the side as hay bales,True
  +Lawnmower,Lawnmower,Grass,1.4,Both,Compost,0.03,4,0,FreshCut,14,3,5,0.4,0.03,0,Tricks and drifts on grass fill more boost,A hay bale that rolls into a tower repairs it a little,Sucks in surfers and shoots them out of the side as hay bales,True
  ```

---

### 11. `BeachBall` Level 4 and `TornadoDrift` Level 4 texts exaggerate a `+1` step while omitting the real main upgrade (Low)

- **What they say:**
  - `data/weapon_levels.csv:15` (`BeachBall_4`): `"Keeps bouncing much longer"`
  - `data/weapon_levels.csv:60` (`TornadoDrift_4`): `"Lasts much longer"`
- **What the data actually does:**
  - `BeachBall` (`data/weapon_levels.csv:12-15`): L2 raises `Bounces` `5 -> 7` (`+2`, `+40%`, `"Two more bounces"`). L4 raises `Bounces` only `7 -> 8` (`+1`, `+14%`), while its real standout upgrade is firing `+45%` faster (`Interval` `3.2 -> 2.2 s`) with wider splash (`Radius` `1.49 -> 1.72 m`).
  - `TornadoDrift` (`data/weapon_levels.csv:57-60`): L2 raises `Seconds` `4 -> 5` (`+1 s`, `+25%`, `"Lasts longer"`). L4 raises `Seconds` `5 -> 6` (`+1 s`, `+20%`), alongside `Interval` `5.8 -> 4.8 s`, `Radius` `4.4 -> 5.1 m`, and `Power` `0.6 -> 0.7`.
- **How to trigger:** Inspect `BeachBall` L4 or `TornadoDrift` L4 in a chest choice or the Upgrade Book.
- **How bad:** Low — mildly misleading expectations on the upgrade card, though the numeric chips (`FLootScreen::Change`) show the true numbers alongside the line.
- **Suggested fix:**
  ```diff
  --- a/data/weapon_levels.csv
  +++ b/data/weapon_levels.csv
  @@ -12,7 +12,7 @@
   BeachBall_1,BeachBall,1,9.9,3.2,1,1,25,0,5,0.1,0,0,0,0,0.5,One ball
   BeachBall_2,BeachBall,2,13.7,3.2,1,1.29,27,0,7,0.1,0,0,0,0,0.62,Two more bounces
   BeachBall_3,BeachBall,3,18.2,3.2,2,1.49,32,0,7,0.1,0,0,0,0,0.75,Two balls
  -BeachBall_4,BeachBall,4,18.2,2.2,2,1.72,34,0,8,0.1,0,0,0,0,0.88,Keeps bouncing much longer
  +BeachBall_4,BeachBall,4,18.2,2.2,2,1.72,34,0,8,0.1,0,0,0,0,0.88,Fires faster and bounces once more
   BeachBall_5,BeachBall,5,18.2,1.36,3,2.1,39,0,8,0.12,0,0,0,0,1,Three balls that can grow bigger than the car
  ```
  ```diff
  --- a/data/weapon_levels.csv
  +++ b/data/weapon_levels.csv
  @@ -57,7 +57,7 @@
   TornadoDrift_1,TornadoDrift,1,19.5,8,1,3,0,0,0,0,0,4,0,0.5,0.45,A small tornado for 4 seconds
   TornadoDrift_2,TornadoDrift,2,30,6.8,1,3.7,0,0,0,0,0,5,0,0.5,0.58,Lasts longer
   TornadoDrift_3,TornadoDrift,3,54,5.8,1,4.4,0,0,0,0,0,5,0,0.6,0.72,Stronger wind
  -TornadoDrift_4,TornadoDrift,4,60,4.8,1,5.1,0,0,0,0,0,6,0,0.7,0.86,Lasts much longer
  +TornadoDrift_4,TornadoDrift,4,60,4.8,1,5.1,0,0,0,0,0,6,0,0.7,0.86,Wider, stronger and lasts a second longer
   TornadoDrift_5,TornadoDrift,5,60,3.4,2,5.8,0,0,0,0,0,6,0,0.8,1,Two tornadoes that throw everyone around
  ```

---

## Verified Clean (Notable Checks Passed)

- **All 600 rows of `data/garage_upgrades.csv`** match `data/cars.csv` and `data/garage_stats.csv` (including all 30 `RepairTime` upgrades, which multiply `rules.csv` `RepairSeconds = 4` via `RoundGame.h:455`).
- **All 30 weapon evolutions and 16 super weapons** read every row in `data/weapon_evolution_stats.csv` and `data/merge_effect_stats.csv` (`0` unread stats); `DanceFloor` (`FTheDrop`) reloads both towers and car weapons (`RoundGame.cpp:883`); `StormGrid` checks `!Act` for idle starter towers (`TowerActor.cpp:1066`); `CrabCrew` L5 spawns 9 crabs + 1 king (`WeaponCrabs.cpp:58`); `FlipFlopLauncher` and `DriveIn` enforce `Blow.bAlone = true`.
- **All 40 numeric promises in `data/tower_upgrades.csv`** match `data/tower_stats.csv` and tower C++ (`RoadFloodEvery=16`, `SnowmanHolds=12`, `IceAgeSeconds=3`, `BoostEvery=8`, `FlySeconds=9`, `CloudCount=3`, `BigBang > 8`, `LureXpChance=0.35`, `RoyalBack=90`, `RoyalFlushRest=120`, `KickHeavy` 2x, `Golden Boot` 60 m, `HornSkip=1.5`, `GuardCount=3`, `RideGuards=2`, `AllyDamageTaken=0.65`, `RescueWaves=8`, `MaxVolume BigTalk T6` `+105%`, `TapeFireRate=0.25`, `SchoolEvery=20`, `TeamMost=5`, `ShirtCount=3`, `HomeShirts=12`, `KnotEvery=25`, `CreditMost=150/400`, `TakeEvery=15, 10%, 3%`, `CarWash` 7 s boost).
- **All 14 driver challenges in `Challenges.cpp`** match `data/unlocks.csv`; **all 5 new bosses in `FreshFights.cpp`** match `data/boss_tips.csv`; **`RubberSurfer`** car-hit bypass (`NewerEnemies.cpp:122`) matches `data/enemy_tips.csv:10`; **`FishBowl` tank hat** (`data/tank_hats.csv:22`, `MoonTrick.cpp:304`) matches Moon's Wave 16 `MidBoss = SurferKing`; **`ShoppingCart`** inherits Buggy `car_extras` dynamically via `Finds.cpp:1032-1057`; **`SquareWheels`** (`FindsWheel.cpp:223`) works on the Motorcycle too because `BuggySim.cpp:154` always sweeps 4 wheels.
