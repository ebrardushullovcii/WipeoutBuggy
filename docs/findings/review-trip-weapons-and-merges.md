# Road Trip review (part 1 of 3): weapons, merges, cards, and souvenirs

**Commit reviewed:** `18c58f3a4` (`origin/claude/project-thread-9mcjwf`).

**What was read:** `Loadout.h`, `Loadout.cpp`, `TripArms.h`, `TripArms.cpp`, `ChosenFurniture.h`, `GameData.cpp` (table loading & Road Trip overlay), `Arsenal.cpp` (Road Trip diff), `ArsenalWeapons.cpp`, `WeaponAct.cpp` & `WeaponTrick.cpp` (diffs), `WeaponMerge.cpp`, `WeaponFireBrigade.cpp`, `WeaponGhostCars.cpp` / `WeaponGiftWrap.cpp` / `WeaponLaserHeadlights.cpp` / `WeaponLightningLink.cpp` / `WeaponRoofTower.cpp` / `WeaponStormGrid.cpp` / `WeaponTsunami.cpp` / `WeaponWalkies.cpp` / `WeaponWhale.cpp` (diffs vs `origin/next`), all 10 new Road Trip weapons (`WeaponCouchSurfing.cpp`, `WeaponHoldTheLine.cpp`, `WeaponLoanShark.cpp`, `WeaponMovingDay.cpp`, `WeaponAngryGoose.cpp`, `WeaponLostProperty.cpp`, `WeaponPassTheCorn.cpp`, `WeaponBathTime.cpp`, `WeaponBusLine.cpp`, `WeaponCraterMice.cpp`), all 12 new Road Trip merges (`WeaponMovingHouse.cpp`, `WeaponConferenceCall.cpp`, `WeaponPyramidScheme.cpp`, `WeaponWildGooseChase.cpp`, `WeaponGarageSale.cpp`, `WeaponBlockbuster.cpp`, `WeaponBathtubRegatta.cpp`, `WeaponNightBus.cpp`, `WeaponSwissCheese.cpp`, `WeaponGrandFinale.cpp`, `WeaponCouchPotato.cpp`, `WeaponPawnShop.cpp`), `RoadTrip.cpp` (`HurtCar`, `WeaponMore`, `BeginPlay`), `TripCards.cpp`, `TripMeta.cpp`, `TripSets.cpp`, `TripStunts.cpp`, `TripGold.cpp`, `TripDeck.cpp`, `TripChoices.cpp`, `TripCurios.cpp`, `TripCurios2.cpp`, `TripRecipes.cpp`, `TripDares.cpp`, `TripDetours.cpp`, `TripSave.cpp`, `TripExtras.cpp`, `TripLadders.cpp`, `TripCarRules.cpp` (`FTripPush` and `Stats`), and the tables `data/trip_arms.csv`, `data/trip_arm_levels.csv`, `data/trip_arm_merges.csv`, `data/trip_arm_evolutions.csv`, `data/trip_arm_evolution_stats.csv`, `data/trip_arm_effects.csv`, `data/trip_arm_leaves.csv`, `data/trip_arm_signs.csv`, `data/trip_weapons.csv`, `data/trip_cards.csv`, `data/trip_sets.csv`, `data/trip_recipes.csv`, `data/trip_dares.csv`, `data/trip_luggage.csv`, `data/trip_laps.csv`, `data/trip_keepsakes.csv`, `data/trip_ranks.csv`, `data/effects.csv`, `data/weapons.csv`, `data/weapon_levels.csv`, `data/super_weapons.csv`.

**What wasn't reached:** Purely visual/render helpers (`TripHud.cpp`, `TripFeel.cpp`, `WeaponShow.h`, `SeeCar.*`), routes/scenery/enemies/bosses/shop/garage/scrapbook/vacations/deals/daily/secrets (covered by parts 2 and 3), and existing pre-Road-Trip base weapons untouched on this branch.

---

## 1. `AFinds::Blessings` overwrites `CritDamage` and `CarSize` instead of adding, breaking 7 Road Trip features (Critical)

- **Where:** `Game/Source/WipeoutBuggy/Loadout.cpp:108-127`, `Game/Source/WipeoutBuggy/TripMeta.cpp:131`, `Game/Source/WipeoutBuggy/TripCarRules.cpp:550`
- **How to trigger:**
  1. Win the `DucksOnly` dare (`data/trip_dares.csv:19`, trophy prize `CritDamage 0.04`). On every subsequent trip, `Power.CritDamage` is overwritten from `2.5` to `0.04` (62.5x weaker critical hits). Same for `LuckyDice` lap prize (`data/trip_laps.csv:22`, `CritDamage 0.5` sets crits to `0.5x`, weaker than normal hits).
  2. Start the `PocketSize` dare (`data/trip_dares.csv:21`, `CarSize -0.55`): `Power.CarSize` is overwritten to `-0.55` (inverted/negative car scale).
  3. Start `ExtraLarge` dare (`TripDares.cpp:192`, `Grow 0.22` starts at `0.0` at `t=0`): `Power.CarSize` is overwritten to `0.0`.
  4. Take `RoadHog` lap prize (`data/trip_laps.csv:23`, `CarSize 0.25`) or `TravelIron` keepsake (`data/trip_keepsakes.csv:21`, `CarSize 0.06`): shrinks the car to `0.25x` or `0.06x` instead of growing it.
  5. Take `WideLoad` (`data/trip_cards.csv:37`, `CarSize 1.45`) and then `GiantMode` level 1 (`CarSize 1.25`): `Effects` runs after `AFinds::Blessings` (`Loadout.cpp:118-126`), overwriting `CarSize` down from `1.45` to `1.25`.
  6. Note that `TripCarRules.cpp:550` (`MonsterTruck` step 10) already tried to work around this (`WideLoad ? .06f * R.N : 1.f + .09f * R.N`), which breaks as soon as any other `CarSize` source is active.
- **How bad:** Critical. Permanently ruins every player's critical hits after beating `DucksOnly`, turns `PocketSize` and `ExtraLarge` into negative/zero car sizes, shrinks the car on `RoadHog` / `TravelIron`, and makes `GiantMode` downgrade `WideLoad`. Confirmed live with a standalone harness regression test.
- **Suggested fix** (no-op outside Road Trip because `data/wheel_fields.csv` never emits `CritDamage` or `CarSize`):

```diff
--- a/Game/Source/WipeoutBuggy/Loadout.cpp
+++ b/Game/Source/WipeoutBuggy/Loadout.cpp
@@ -115,15 +115,19 @@ void FLoadout::Recount()
 		else if (Stat == "SnackHeal") Power.SnackHeal = V;
 	};
 	if (!GiftStat.IsNone()) Add(GiftStat, Gift);
-	for (const TPair<FName, float>& B : AFinds::Blessings) Add(B.Key, B.Value);
 	for (const FCarried& C : Effects)
 	{
 		const FEffectInfo* E = Effect(C.Name);
 		if (!E) continue;
 		const int32 i = FMath::Clamp(C.Level - 1, 0, 2);
 		Add(E->Stat, E->Level[i]);
 		if (E->Stat2 != "None" && !E->Stat2.IsNone()) Add(E->Stat2, E->Level2[i]);
 	}
+	for (const TPair<FName, float>& B : AFinds::Blessings)
+	{
+		if (B.Key == "CritDamage") Power.CritDamage = FMath::Max(Power.CritDamage + B.Value, 1.f);
+		else if (B.Key == "CarSize") Power.CarSize = FMath::Max(Power.CarSize + B.Value, 0.35f);
+		else Add(B.Key, B.Value);
+	}
 	Evolve();
 }
--- a/Game/Source/WipeoutBuggy/TripMeta.cpp
+++ b/Game/Source/WipeoutBuggy/TripMeta.cpp
@@ -128,7 +128,11 @@ void FTripMeta::AddUp(ARoadTrip& Trip)
 	Sums.Reset();
 	const auto Put = [this](FName Stat, float V) { if (!Stat.IsNone() && Stat != "None") Sums.FindOrAdd(Stat) += V; };
 	for (const TArray<FTripHas>* List : { &Souvenirs, &Rules, &TuneUps })
-		for (const FTripHas& H : *List) if (const FTripPart* P = TripCards::Find(H.Name)) { Put(P->Stat, P->Value * H.Count); Put(P->Stat2, P->Value2 * H.Count); }
+		for (const FTripHas& H : *List) if (const FTripPart* P = TripCards::Find(H.Name))
+		{
+			Put(P->Stat, (P->Stat == "CarSize" && P->Value > 1.f ? P->Value - 1.f : P->Value) * H.Count);
+			Put(P->Stat2, (P->Stat2 == "CarSize" && P->Value2 > 1.f ? P->Value2 - 1.f : P->Value2) * H.Count);
+		}
 	for (const TPair<FName, float>& X : Shop) Put(X.Key, X.Value);
--- a/Game/Source/WipeoutBuggy/TripCarRules.cpp
+++ b/Game/Source/WipeoutBuggy/TripCarRules.cpp
@@ -547,7 +547,7 @@ void FTripCarRules::Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)
 		if (!R.bBig) { if (R.Car == "Dragster" && R.C > 0.f) Put("Damage", .35f * P); continue; }
 		if (R.Car == "Buggy" && R.N) Put("FireRate", .8f * P);
 		else if (R.Car == "Motorcycle" && R.N) Put("DamageTaken", -.3f * FMath::Min(P, 2.f));
-		else if (R.Car == "MonsterTruck" && R.N) { Put("CarSize", const_cast<ARoadTrip&>(Trip).Upgrades().Rule("WideLoad") ? .06f * R.N : 1.f + .09f * R.N); Put("Ram", .16f * R.N * P); Put("DamageTaken", -.025f * R.N); }
+		else if (R.Car == "MonsterTruck" && R.N) { Put("CarSize", (const_cast<ARoadTrip&>(Trip).Upgrades().Rule("WideLoad") ? .06f : .09f) * R.N); Put("Ram", .16f * R.N * P); Put("DamageTaken", -.025f * R.N); }
```

---

## 2. `SecondSpare` epic souvenir fails to save the player from lethal hits from `>= 22%` HP (High)

- **Where:** `Game/Source/WipeoutBuggy/TripStunts.cpp:245-250`, `Game/Source/WipeoutBuggy/RoadTrip.cpp:224-237`
- **How to trigger:** Hold `SecondSpare` (`data/trip_cards.csv:60`: "Once per trip: when the car is nearly gone, it repairs itself and blows everybody away") with `>= 22%` health (or on the `Glass` / `LastDrop` dare where a single boss hit exceeds 22% of `MaxHealth`). Take a single hit that brings `Health` from `>= 22%` directly to `<= 0`. `Super::HurtCar` ends the trip (`IsOver() == true`), and `ARoadTrip::Tick` stops stepping `Meta.Step` / `Stunts.Step`, so `TripStunts.cpp:245` never runs and the player dies with `SecondSpare` still unused.
- **How bad:** High. The player's one-time cheat-death souvenir silently fails on the exact lethal spikes it exists to prevent.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/RoadTrip.cpp
+++ b/Game/Source/WipeoutBuggy/RoadTrip.cpp
@@ -234,6 +234,14 @@ void ARoadTrip::HurtCar(float Damage, const FString& By, const FSurfer* Who)
 	// A boss who simply stands on the car counts like his big moves.
 	if (Who && Who->Info->bBoss && !By.StartsWith(TEXT("Trip "))) Damage = Foes.Spare(*this, Damage);
 	Super::HurtCar(Damage, By, Who);
+	if (Health <= 0.f && Damage < 1e6f && Meta.UseUp("SecondSpare"))
+	{
+		Phase = ERoundPhase::Fighting;
+		Health = MaxHealth * .6f;
+		if (Buggy) Meta.Stunts.Bang(*this, Meta, Buggy->GetActorLocation(), 16.f, 60.f, .8f, "SecondSpare", FLinearColor(1.f, .82f, .45f), 1100.f);
+		Say(TEXT("Phew! That was your second spare tire"), true);
+		Noise2D("TripSpare");
+	}
```

---

## 3. `FireBrigade` never heals the car in Road Trip, and `FMergeAct::TankAt()` targets `(0, 0)` (High)

- **Where:** `Game/Source/WipeoutBuggy/WeaponFireBrigade.cpp:196`, `Game/Source/WipeoutBuggy/WeaponMerge.cpp:93-98`
- **How to trigger:** Merge `FireBrigade` (`SquirtGun` + `FireTrail`) in Road Trip and kill 10+ surfers while damaged. `Round().Tank()` is `nullptr` in Road Trip, so `Round().TankShare()` returns `0.f < 0.999f`. `WeaponFireBrigade.cpp:196` sets `bTank = true` and sends buckets to a nonexistent tank at `Round().Map().Tank == (0, 0)` until `Given >= MostPerWave` (and because `Wave` ticks once per minute, `Given` resets and buckets go to `(0, 0)` again). `FMergeAct::TankAt()` returning `(0, 0)` also misdirects `Sharknado` spare sharks, `GhostArmy` babysitter, and `SlipAndSlide` coffin sleds in Road Trip whenever they query `TankAt()` without checking `Round().Tank()`.
- **How bad:** High. Breaks the signature merge effect of `FireBrigade` and misdirects three other classic merges in Road Trip.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponFireBrigade.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponFireBrigade.cpp
@@ -193,7 +193,7 @@ private:
 	bool Send(const FVector& From)
 	{
 		if (Buckets.Num() >= 12 || Round().IsOver()) return false;
-		const bool bTank = Round().TankShare() < 0.999f && Effect(TEXT("TankHealth")) > 0.f; // at 0 in F1 they are all for the car
+		const bool bTank = Round().Tank() != nullptr && Round().TankShare() < 0.999f && Effect(TEXT("TankHealth")) > 0.f; // at 0 in F1 they are all for the car
 		if (bTank ? Given >= Effect(TEXT("MostPerWave")) : Round().CarHealth() >= Round().CarMax()) return false;
--- a/Game/Source/WipeoutBuggy/WeaponMerge.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponMerge.cpp
@@ -93,6 +93,7 @@ bool FMergeAct::Fighting() const { return Round().GetPhase() == ERoundPhase::Fig
 FVector FMergeAct::TankAt() const
 {
 	if (const ATankActor* T = Round().Tank()) return T->GetActorLocation();
 	const FVector2f P = Round().Map().Tank;
+	if (P.IsNearlyZero()) return CarAt();
 	return OnFloor(P, CarAt().Z);
 }
```

---

## 4. `ExtraSpicy` recipe (`FireTrail` + `HotSauce`) soaks and 100%-freezes surfers instead of burning them (High)

- **Where:** `Game/Source/WipeoutBuggy/TripRecipes.cpp:174-183`, `Game/Source/WipeoutBuggy/TripCarRules.cpp:121`, `data/trip_recipes.csv:10`
- **How to trigger:** Hold `FireTrail` and `HotSauce` (recipe `ExtraSpicy`: "Boosting leaves burning puddles that stay") and boost. `TripRecipes.cpp:180` sets `P.Chill = D == "Moat" ? .45f : 1.f;` so `Tail` (`ExtraSpicy`, the only `Tail` recipe) gets `P.Chill = 1.f` instead of `0.f` + burn. In `FTripPush::Step` (`TripCarRules.cpp:121`), `P.Chill > 0.f` calls `Crowd.Chill(*S, 1.f, 1.f)` (100% slow — stopping normal surfers dead, 40% slow on bosses) and sets `S->WetUntil = Crowd.Clock() + 2.` (soaking them, which also triggers the Water set's +25%/+60% bonus!).
- **How bad:** High. Wrong element and massive unintended 100% stun-lock slow on a fire recipe.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TripRecipes.cpp
+++ b/Game/Source/WipeoutBuggy/TripRecipes.cpp
@@ -177,7 +177,12 @@ struct FTripRecipes : FTripExtra
 			{
 				FTripPush::FPool P;
 				P.At = D == "Tail" ? C - Way * 350.f : C + Toward(i * UE_TWO_PI / R.Times) * Wide * 1.2f;
-				P.Left = D == "Tail" ? 4.f : 6.f; P.Wide = D == "Tail" ? Wide : Wide * .55f; P.Flat = Flat * .25f; P.Share = Share * .25f; P.Chill = D == "Moat" ? .45f : 1.f; P.Color = R.Color;
+				P.Left = D == "Tail" ? 4.f : 6.f; P.Wide = D == "Tail" ? Wide : Wide * .55f; P.Flat = Flat * .25f; P.Share = Share * .25f; P.Chill = D == "Moat" ? .45f : 0.f; P.Color = R.Color;
 				Push.Pools.Add(P);
+				if (D == "Tail") for (FSurfer* S : Near(P.At, P.Wide)) if (!S->bDead)
+				{
+					S->Burn = FMath::Max(S->Burn, 14.f * TripRecipes::Power);
+					S->BurnUntil = FMath::Max(S->BurnUntil, Crowd.Clock() + 3.f); S->BurnBy = INDEX_NONE;
+				}
 			}
 		}
```

---

## 5. `TripDares::Swap` deletes carried weapons when `Can.Num() < Were.Num()` (High)

- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:299-317`
- **How to trigger:** Play any dare/detour/luggage with `Swap` (`WheelOfFortune`, `Everything`, `TheWorst`, `MixedBags`) combined with an `Only ...` weapon filter (or trigger F1 `Swap` when the car already holds all allowed weapons, e.g. `DucksOnly`). Line 306 strips all carried weapons first (`for (const FCarried& C : Were) Load.Give(C.Name, 0);`), and then line 309 breaks as soon as `Can.IsEmpty()`, leaving the car with 0 weapons. Confirmed live under ASan+UBSan (`1 -> 0` weapons).
- **How bad:** High. Leaves the player unarmed mid-trip with no recovery.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TripDares.cpp
+++ b/Game/Source/WipeoutBuggy/TripDares.cpp
@@ -303,11 +303,12 @@ struct FTripDares : FTripExtra
 		for (const FDataRow& R : FGameData::Get().TripTable(TEXT("weapons")).Rows)
 			if (const FName N(*R.Cells[0]); R.Text("Kind") != TEXT("Super") && R.Flag("Ready") && !TripCards::NeedsTowers(N) && !Load.WeaponLevel(N) && Allows(N)) Can.Add(N);
 		const TArray<FCarried> Were = Load.Weapons;
-		for (const FCarried& C : Were) Load.Give(C.Name, 0);
-		for (const FCarried& C : Were)
+		const int32 Swaps = FMath::Min(Were.Num(), Can.Num());
+		if (!Swaps) return;
+		for (int32 k = 0; k < Swaps; ++k) Load.Give(Were[k].Name, 0);
+		for (int32 k = 0; k < Swaps; ++k)
 		{
-			if (Can.IsEmpty()) break;
 			const int32 i = Trip.Meta.Dice.RandHelper(Can.Num());
-			Load.Give(Can[i], FMath::Clamp(C.Level, 1, FLoadout::MostWeaponLevel(Can[i]))); Can.RemoveAtSwap(i);
+			Load.Give(Can[i], FMath::Clamp(Were[k].Level, 1, FLoadout::MostWeaponLevel(Can[i]))); Can.RemoveAtSwap(i);
 		}
```

---

## 6. `TripDares` and `TripDetours` never override `Leave()`, leaking active dare/detour state across trips (High)

- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:54-56`, `Game/Source/WipeoutBuggy/TripDetours.cpp`
- **How to trigger:** Start any dare or detour, leave Road Trip, and inspect `TripDares::Is()` / `TripExtras::Allows(...)` or enter a non-dare context. 10 of 12 `FTripExtra` subclasses override `Leave()`; `FTripDares` and `FTripDetours` do not. Confirmed live under ASan+UBSan (`TripDares::Is` stays `true` after `Leave()`).
- **How bad:** High. Stale dare/detour rules and `Allows()` weapon filters remain active after leaving Road Trip.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TripDares.cpp
+++ b/Game/Source/WipeoutBuggy/TripDares.cpp
@@ -330,6 +330,7 @@ struct FTripDares : FTripExtra
 		Trip.Say(TEXT("Dare won!   /   ") + D->PrizeTitle + TEXT(": ") + D->PrizeWhat, true);
 		Trip.Noise2D("LootEpic");
 	}
+	virtual void Leave() override { *this = FTripDares(); }
```
(And add `virtual void Leave() override { *this = FTripDetours(); }` to `FTripDetours` in `TripDetours.cpp`.)

---

## 7. Recipe `JumpStart` (`LightningLink` + `SpareBattery`) is completely unreachable in Road Trip (High)

- **Where:** `data/trip_recipes.csv:29`, `Game/Source/WipeoutBuggy/TripCards.cpp:83`, `Game/Source/WipeoutBuggy/TripMeta.cpp:82,91`
- **How to trigger:** Try to discover all 36 recipes in Road Trip (or complete recipe scrapbook/goals). Row 29 of `data/trip_recipes.csv` requires `A=LightningLink` and `B=SpareBattery`. `TripCards::NeedsTowers("LightningLink")` returns `true`, so `TripMeta::Start` throws `LightningLink` out of `Load.ThrownOut` at the start of every Road Trip and it can never be offered or carried (except via F1 `TripRecipes::Try`).
- **How bad:** High. 1 of the 36 recipes cannot be discovered or used in normal play, making 36/36 recipe completion impossible.
- **Suggested fix:** Replace `LightningLink` in `data/trip_recipes.csv:29` with an available Road Trip weapon that fits the electric/speed theme (e.g. `HoldTheLine` or `BusLine`), or update `data/trip_recipes.csv` and any scrapbook expectations.

---

## 8. `WeaponMovingDay` level 5 `TelephoneBox` ("Three pieces and the phone box") can never spawn (High)

- **Where:** `Game/Source/WipeoutBuggy/WeaponMovingDay.cpp:52`, `Game/Source/WipeoutBuggy/ChosenFurniture.h:14`, `data/trip_arm_levels.csv:21`
- **How to trigger:** Upgrade `MovingDay` to level 5 (`NewAtThisLevel`: "Three pieces and the phone box"). `FFurniture::All()` has 5 entries (indices `0..4`, with `TelephoneBox` at index 4), but line 52 computes `const int32 May = FMath::Clamp(2 + Level() / 2, 2, FFurniture::All().Num());`. With `Level() == 5`, integer division `2 + 5 / 2` equals `4`, so `D.Piece = Next++ % May` only ever produces `0, 1, 2, 3`. Index 4 (`TelephoneBox`) is completely unreachable.
- **How bad:** High. The flagship level 5 unlock of `MovingDay` never appears.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponMovingDay.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponMovingDay.cpp
@@ -49,7 +49,7 @@ public:
 				D.At = S ? Meet(*S, 0.5f) : Grounded(CarAt() + Ahead() * 1500.);
 			}
 			// The bigger pieces come with the levels.
-			const int32 May = FMath::Clamp(2 + Level() / 2, 2, FFurniture::All().Num());
+			const int32 May = FMath::Clamp(2 + (Level() + 1) / 2, 2, FFurniture::All().Num());
 			D.Piece = Next++ % May;
```
(Gives `May = 3` at L1–L2, `4` at L3–L4, `5` at L5; or `Level() >= 5 ? FFurniture::All().Num() : FMath::Clamp(2 + Level() / 2, 2, FFurniture::All().Num())` if L1 should stay at 2 pieces.)

---

## 9. `LongerLasting` nerfs DPS on both `Blockbuster` and `GrandFinale` merges (High)

- **Where:** `Game/Source/WipeoutBuggy/WeaponBlockbuster.cpp:59`, `Game/Source/WipeoutBuggy/WeaponGrandFinale.cpp:61`, `data/trip_arms.csv:17,21`
- **How to trigger:** Carry `Blockbuster` (`LongerLastingStat=Seconds, Share=0.5`) or `GrandFinale` (`LongerLastingStat=Seconds, Share=0.4`) and pick `LongerLasting` / `Duration` cards. Both weapons fire every `W.Seconds / FMath::Max(W.Count, 1)` seconds, where `W.Seconds` is already scaled by `Duration`. Increasing `W.Seconds` by +50% stretches the per-kernel / per-beat interval by +50%, so the exact same total `W.Count` kernels/beats fire over a 50% longer window (33% lower DPS) AND the final explosion is delayed by 50%.
- **How bad:** High. An upgrade effect (`LongerLasting`) actively makes two super-weapon merges weaker.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponBlockbuster.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponBlockbuster.cpp
@@ -56,7 +56,7 @@ public:
 				continue;
 			}
 			// Two arms of a spiral, and every third one aims.
-			for (int32 k = 0; k < 4 && Every(C.Next, k ? 0.f : Dt, W.Seconds / FMath::Max(W.Count, 1)); ++k)
+			for (int32 k = 0; k < 4 && Every(C.Next, k ? 0.f : Dt, W.L->Seconds / FMath::Max(W.Count, 1)); ++k)
--- a/Game/Source/WipeoutBuggy/WeaponGrandFinale.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponGrandFinale.cpp
@@ -58,7 +58,7 @@ public:
 				continue;
 			}
 			Hum("disco_loop", At, 0.35f); // the piano plays the tune
-			if (C.T > FallFor + W.Seconds || !Every(C.Next, Dt, W.Seconds / FMath::Max(W.Count, 1))) continue;
+			if (C.T > FallFor + W.Seconds || !Every(C.Next, Dt, W.L->Seconds / FMath::Max(W.Count, 1))) continue;
```

---

## 10. Evolved `LoanShark` (`Family Plan`) deletes debt on lone targets and skips inheritance in the last 0.62s (High)

- **Where:** `Game/Source/WipeoutBuggy/WeaponLoanShark.cpp:70,118-133`
- **How to trigger:**
  1. Evolve `LoanShark` into `Family Plan`. Put a debt on a lone surfer (or boss with no nearby untargeted surfers within 14 m) and kill them before the contract expires. `Inherit(i)` calls `Debts.RemoveAtSwap(i)` on line 122 before searching for heirs; when `Found == 0`, the debt simply disappears without collecting. Unevolved `LoanShark` (line 121) sets `Debts[i].Left = 0.f` and immediately collects on the spot — so evolving `LoanShark` is a downgrade whenever no heir is in range.
  2. Kill any debtor during the last `BiteAt = 0.62f` seconds of its `2.2s` contract (28% of the contract duration). Line 71 sets `D.Walk = 0.f` once `D.Left <= BiteAt`, and line 70 gates `Inherit(i)` on `D.Walk < 0.f`, so `Family Plan` never passes the debt on if the debtor dies in the final 0.62s.
- **How bad:** High. Evolution loses damage on isolated targets/bosses and misses ~28% of inheritance triggers.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponLoanShark.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponLoanShark.cpp
@@ -67,7 +67,7 @@ public:
 				if (!Collect(i)) return;
 				continue;
 			}
-			if (!bHere && D.Walk < 0.f) { if (!Inherit(i)) return; continue; }
+			if (!bHere) { if (!Inherit(i)) return; continue; }
 			if (D.Walk < 0.f && D.Left <= BiteAt) { D.Walk = 0.f; D.Yaw = bHere ? S->Yaw + 90.f : 0.f; }
@@ -119,7 +119,6 @@ private:
 	{
 		const FDebt D = Debts[i];
 		if (!IsOn() || D.Heirs >= FMath::RoundToInt(Tuned(HeirsDeep)) || Level() == 0) { Debts[i].Left = 0.f; Debts[i].Walk = BiteAt; return true; } // he collects right away from whoever stands there
-		Debts.RemoveAtSwap(i);
 		int32 Found = 0;
 		const int32 Want = FMath::RoundToInt(Tuned(Heirs));
 		for (int32 k = 0; k < Want && Debts.Num() < Most; ++k)
@@ -129,6 +128,8 @@ private:
 				FWeaponStage::Ray(Fx(), D.At + Skyward(110), S->Pos + Skyward(110), 30.f, Sun, 0.5f);
 				++Found;
 			}
+		if (!Found) { Debts[i].Left = 0.f; Debts[i].Walk = BiteAt; return true; }
+		Debts.RemoveAtSwap(i);
 		return true;
 	}
```

---

## 11. `Ram` set tier 3 (`At6`) "Bosses feel every ram" is dead code (`NextBossRam` never read) (Medium-High)

- **Where:** `Game/Source/WipeoutBuggy/TripSets.cpp:281-295`, `data/trip_sets.csv:7`
- **How to trigger:** Collect 6 `Ram` set members (`At6`: "Wider shock waves, and bosses feel every ram"). `TripSets.cpp:281` decrements `NextBossRam -= Dt;`, and `NextBossRam` is never read anywhere in the codebase. Only `BossRam()` (a flat damage multiplier active at all tiers 1/2/3) exists.
- **How bad:** Medium-High. Half of the tier-3 6-piece set bonus promised in `data/trip_sets.csv` is unimplemented.
- **Suggested fix:** Either implement the boss-ram trigger in `TripSets.cpp` / `RoadTrip.cpp` using `NextBossRam` (e.g. heavy ram shockwave/knockback when ramming a boss at `Tier("Ram") >= 3`), or remove the dead `NextBossRam` field and update `data/trip_sets.csv:7` if `BossRam()` + `HealCar` is the intended bonus.

---

## 12. `Animals` set tier 3 (`At6`) "Feeding time comes twice as often" still requires 60 kills (Medium)

- **Where:** `Game/Source/WipeoutBuggy/TripSets.cpp:244-246`, `data/trip_sets.csv:5`
- **How to trigger:** Collect 6 `Animals` set members (`At4`: "After 60 beaten surfers, animals fire much faster for 5 seconds"; `At6`: "Feeding time comes twice as often and heals the car"). Line 246 halves the cooldown (`WildRest = T >= 3 ? 10.f : 19.f`), but line 244 still checks `WildKills >= 60` instead of `WildKills >= (T >= 3 ? 30 : 60)`. Whenever kill rate is under 3 kills/s, At6 triggers no more often than At4.
- **How bad:** Medium. Tier-3 set bonus fails to halve the kill requirement as advertised.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TripSets.cpp
+++ b/Game/Source/WipeoutBuggy/TripSets.cpp
@@ -241,7 +241,7 @@ void FTripSets::Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
 	if (const int32 T = Tier("Animals"); T >= 2 && Wild <= 0.f)
 	{
 		WildKills += Kills;
-		if (WildKills >= 60 && WildRest <= 0.f)
+		if (WildKills >= (T >= 3 ? 30 : 60) && WildRest <= 0.f)
 		{
 			WildKills = 0; Wild = 5.f; WildRest = T >= 3 ? 10.f : 19.f;
```

---

## 13. `SnowGlobe` souvenir and `ColdShoulder` (`Freeze`) recipe never set `FrozenUntil` (Medium)

- **Where:** `Game/Source/WipeoutBuggy/TripStunts.cpp:231-232`, `Game/Source/WipeoutBuggy/TripRecipes.cpp:198`
- **How to trigger:**
  1. Carry `SnowGlobe` (`data/trip_cards.csv:51`: "Every 20 seconds, everybody near the car freezes in place") and wait 20 seconds. Line 232 sets `StopUntil` and `StopClip = ESurferClip::Cheer` (making surfers cheer/dance instead of freezing) and never sets `S->FrozenUntil`.
  2. Trigger `ColdShoulder` (`FrostExhaust` + `SnowGlobe`, `Do=Freeze`) when hurt. `TripRecipes.cpp:198` calls `Hold(Trip, *S, 2.5f, ESurferClip::Idle)` and never sets `S->FrozenUntil`.
  Because `TripSets.cpp:107` (`Water` set +25%/+60% bonus) checks `Now < S.FrozenUntil`, neither freeze triggers the Water set synergy!
- **How bad:** Medium. Wrong animation on `SnowGlobe` and broken synergy with the `Water` set (which `SnowGlobe` belongs to!).
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TripStunts.cpp
+++ b/Game/Source/WipeoutBuggy/TripStunts.cpp
@@ -229,7 +229,7 @@ void FTripStunts::Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
 		Globe = FMath::Max(20.f - 3.f * (N - 1), 8.f);
 		const double Until = Trip.Crowd()->Clock() + 2.2 + .4 * N;
 		for (FSurfer* S : Trip.Crowd()->Gather(FVector2f(At.X, At.Y), 1500.f + 150.f * N))
-			if (!S->Info->bBoss) { S->StopUntil = FMath::Max(S->StopUntil, Until); S->StopClip = ESurferClip::Cheer; }
+			if (!S->Info->bBoss) { S->FrozenUntil = FMath::Max(S->FrozenUntil, Until); S->StopUntil = FMath::Max(S->StopUntil, Until); S->StopClip = ESurferClip::Idle; }
--- a/Game/Source/WipeoutBuggy/TripRecipes.cpp
+++ b/Game/Source/WipeoutBuggy/TripRecipes.cpp
@@ -196,6 +196,7 @@ struct FTripRecipes : FTripExtra
 				if (S->bDead || (D == "Loud" && FVector2f::DotProduct(S->Flat() - C, Way) < 0.f)) continue;
 				Meta.Stunts.Hit(Trip, Meta, *S, Flat, Share, R.Name);
 				Hold(Trip, *S, D == "Freeze" ? 2.5f : 3.f, D == "Dance" ? Dances[FMath::Abs(S->Id) % 3] : D == "Loud" ? ESurferClip::Loud : ESurferClip::Idle);
+				if (D == "Freeze" && !S->bDead && !S->Info->bBoss) S->FrozenUntil = FMath::Max(S->FrozenUntil, Crowd.Clock() + 2.5);
 			}
```

---

## 14. `WeaponCouchSurfing` orphans surfers in `ESurferMood::Held` when `Couches` shrinks (Medium)

- **Where:** `Game/Source/WipeoutBuggy/WeaponCouchSurfing.cpp:44,103`
- **How to trigger:** Seat surfers on the last towed couch (e.g. while an extra-count buff is active or when `ExtraCount` decreases via F1 / `Loadout` recount). Line 44 shrinks `Couches`, and line 103 removes `Guests[k]` because `!Couches.IsValidIndex(Guests[k].Couch)` WITHOUT calling `Release(*S, FVector::ZeroVector)`. Those surfers remain stuck forever in `ESurferMood::Held` floating in place.
- **How bad:** Medium. Permanently freezes surfers in `Held` mood and leaks active crowd slots.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponCouchSurfing.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponCouchSurfing.cpp
@@ -100,7 +100,11 @@ public:
 		for (int32 k = Guests.Num() - 1; k >= 0; --k)
 		{
 			FSurfer* S = Who(Guests[k].Id);
-			if (!S || S->bDead || S->Mood != ESurferMood::Held || !Couches.IsValidIndex(Guests[k].Couch)) { Guests.RemoveAtSwap(k); continue; }
+			if (!S || S->bDead || S->Mood != ESurferMood::Held) { Guests.RemoveAtSwap(k); continue; }
+			if (!Couches.IsValidIndex(Guests[k].Couch))
+			{
+				Release(*S, FVector::ZeroVector); Guests.RemoveAtSwap(k); continue;
+			}
```

---

## 15. `WeaponSwissCheese` teleports `ESurferMood::Held` surfers out of grab weapons (Medium)

- **Where:** `Game/Source/WipeoutBuggy/WeaponSwissCheese.cpp:50-51`
- **How to trigger:** Carry `SwissCheese` alongside any grab weapon (`CouchSurfing`, `BathTime`, `GiantOctopus`, `HarpoonChain`, `AlienAbduction`). Line 51 checks `S->Mood != ESurferMood::Held` before pushing, but line 50 omits `&& S->Mood != ESurferMood::Held` before adding the surfer to `In` and teleporting `S->Pos` to another hole on line 59.
- **How bad:** Medium. Yanks held surfers out of grab weapons (and drops them in mid-air/another hole while still `Held`).
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponSwissCheese.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponSwissCheese.cpp
@@ -47,7 +47,7 @@ public:
 			{
 				if (S->bDead) continue;
 				int32 Best = 0; for (int32 k = 1; k < Num; ++k) if (FVector::DistSquared2D(At[k], S->Pos) < FVector::DistSquared2D(At[Best], S->Pos)) Best = k;
-				if (FVector::Dist2D(At[Best], S->Pos) <= Wide + BodyOf(*S)) { if (!Crowd().InAir(*S)) { In.Add(S->Id); Where.Add(Best); } }
+				if (FVector::Dist2D(At[Best], S->Pos) <= Wide + BodyOf(*S)) { if (!Crowd().InAir(*S) && S->Mood != ESurferMood::Held) { In.Add(S->Id); Where.Add(Best); } }
 				else if (!TooHeavy(*S) && !Crowd().InAir(*S) && S->Mood != ESurferMood::Held) { const FVector D = (At[Best] - S->Pos).GetSafeNormal2D(); Crowd().Push(*S, 1.3f, FVector2f(float(D.X), float(D.Y))); }
```

---

## 16. `data/trip_dares.csv` trophy prizes for `Everything` and `TheyAreHere` (`ExtraHits = 0.05`) round to `0` (Medium)

- **Where:** `data/trip_dares.csv:34,38`, `Game/Source/WipeoutBuggy/Loadout.cpp:91`
- **How to trigger:** Beat the `Everything` ("Everything at once") or `TheyAreHere` ("They are here") hard dares. Both award `ExtraHits = 0.05` ("A little more goes through on every trip"). In `Loadout.cpp:91`, `ExtraHits` is applied with `Power.ExtraHits += FMath::RoundToInt(V);`. Even after beating BOTH dares (`0.05 + 0.05 = 0.10`), `FMath::RoundToInt(0.10f) == 0`, so both hard-dare trophies do literally nothing.
- **How bad:** Medium. Two endgame hard-dare trophy rewards are completely dead.
- **Suggested fix:** Change `Prize` on `data/trip_dares.csv:34,38` to a fractional stat that `Loadout.cpp` accumulates as a `float` (e.g. `ExtraHitShare` — wait: `ExtraHitShare` also overwrites at `Loadout.cpp:109`, so use an additive stat like `Area` / `Damage` / `FireRate`, or make `ExtraHitShare` additive in `Loadout.cpp`).

---

## 17. `TripMeta.cpp:243` clamps negative `XpGain` at `0`, partially breaking `SlowLearner` luggage (Medium)

- **Where:** `Game/Source/WipeoutBuggy/TripMeta.cpp:243`, `data/trip_luggage.csv` (`SlowLearner`: `XpGain -0.25`)
- **How to trigger:** Pack `SlowLearner` luggage (`XpGain -0.25`, "25% less XP") on a normal trip with no positive XP bonuses. `Gain = -0.25f`, so `if (...; Gain > 0.f)` skips the block completely, awarding 100% XP instead of 75%. Confirmed live under ASan+UBSan (`97` base XP only dropped to `82` instead of `73` when another small bonus was present, and `0%` reduction when `Gain <= 0.f`).
- **How bad:** Medium. Negative XP luggage is ignored whenever net XP bonus is `<= 0%`.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TripMeta.cpp
+++ b/Game/Source/WipeoutBuggy/TripMeta.cpp
@@ -240,11 +240,12 @@ void FTripMeta::Step(ARoadTrip& Trip, float Dt)
 	Best("Minutes", News.RoundSeconds / 60.f); Best("Level", float(Trip.Rank)); Best("Zones", float(FMath::CountBits(uint64(Trip.SeenZones))));
 
 	// ---- the more XP
-	if (const float Gain = Sum("XpGain") + Special.Xp() + Trip.Journey.XpNow() - 1.f + LandMore; Gain > 0.f)
+	if (const float Gain = FMath::Max(Sum("XpGain") + Special.Xp() + Trip.Journey.XpNow() - 1.f + LandMore, -.9f); !FMath::IsNearlyZero(Gain))
 	{
 		XpRest += FMath::Max(News.XpEarned - XpWas, 0.f) * Gain;
-		const int32 Whole = FMath::FloorToInt(XpRest);
-		Trip.Xp += Whole; XpRest -= Whole;
+		const int32 Whole = int32(FMath::TruncToInt(XpRest));
+		Trip.Xp = FMath::Max(Trip.Xp + Whole, 0);
+		XpRest -= float(Whole);
 	}
```

---

## 18. `WeaponCraterMice` divides by zero (`NaN` transform) when F1 `DigFor` is set to `0` (Medium)

- **Where:** `Game/Source/WipeoutBuggy/WeaponCraterMice.cpp:74,111`
- **How to trigger:** In F1, set `"Crater mice: they dig for"` (`DigFor`, range `0..3`) to `0` while carrying `CraterMice`. Line 74 computes `H.T / Tuned(DigFor)` -> `NaN`/`Inf`, feeding a non-finite scale into `FTransform` and `Fx().Disc`.
- **How bad:** Medium. Produces `NaN` transforms / UBSan division-by-zero from a valid F1 slider value.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponCraterMice.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponCraterMice.cpp
@@ -71,7 +71,7 @@ public:
 		for (FHole& H : Holes)
 		{
 			if (H.T < 0.f) continue;
-			const float Size = 1.05f * Grown(H.W, 0.8f), In = FMath::Clamp(H.T / Tuned(DigFor), 0.05f, 1.f), Out = FMath::Clamp((H.W.Seconds - H.T) / 0.4f, 0.05f, 1.f);
+			const float Dig = Tuned(DigFor), Size = 1.05f * Grown(H.W, 0.8f), In = Dig > 0.f ? FMath::Clamp(H.T / Dig, 0.05f, 1.f) : 1.f, Out = FMath::Clamp((H.W.Seconds - H.T) / 0.4f, 0.05f, 1.f);
```

---

## 19. `WeaponPassTheCorn` infinite cob multiplication when F1 `HelpingHit >= 1.0` (Medium)

- **Where:** `Game/Source/WipeoutBuggy/WeaponPassTheCorn.cpp:153,173`
- **How to trigger:** Evolve `PassTheCorn` (`Second Helping`) and raise F1 `"Pass the corn, Second Helping: how strong they are"` (`HelpingHit`, slider range `0..2`) to `>= 1.0`. Line 153 uses `C.Small > 0.99f` as the recursion stop condition instead of a `bool bChild` flag, so every child cob spawns more child cobs recursively until the pool cap saturates permanently.
- **How bad:** Medium. Unbounded exponential cob spawning from an allowed F1 setting.
- **Suggested fix:** Add `bool bChild = false;` to `FCob`, set `bChild = true` when spawning from `Pop`, and gate line 153 on `!C.bChild` instead of `C.Small > 0.99f`.

---

## 20. `WeaponBathtubRegatta` collapses to a stationary wave if `Thickest` lands on `CarAt()` (Medium)

- **Where:** `Game/Source/WipeoutBuggy/WeaponBathtubRegatta.cpp:24`
- **How to trigger:** Fire `BathtubRegatta` when the thickest surfer cluster's center `Mid` is right on top of `CarAt()` (within `SMALL_NUMBER` in 2D). `(Mid - CarAt()).GetSafeNormal2D()` returns `(0, 0, 0)` with no fallback to `Ahead()`, so the wave never moves (`V.At += V.Way * Speed * Dt` stays fixed at `CarAt()`).
- **How bad:** Medium. Wave stalls in place instead of sailing out.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponBathtubRegatta.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponBathtubRegatta.cpp
@@ -21,7 +21,8 @@ public:
 		if (!Car() || Waves.Num() >= Most) return false;
 		const FVector Mid = Thickest(W.Reach, W.Radius, W);
 		if (Mid.IsZero() && !Always()) return false;
-		FWave V; V.W = W; V.Way = Mid.IsZero() ? Ahead() : (Mid - CarAt()).GetSafeNormal2D(); V.From = V.At = Grounded(CarAt() - V.Way * 500.); V.Long = W.Reach;
+		FVector Dir = Mid.IsZero() ? Ahead() : (Mid - CarAt()).GetSafeNormal2D();
+		if (Dir.IsNearlyZero()) Dir = Ahead();
+		FWave V; V.W = W; V.Way = Dir; V.From = V.At = Grounded(CarAt() - V.Way * 500.); V.Long = W.Reach;
```

---

## 21. `WeaponMovingHouse` launches newly added pieces from world origin `(0, 0, 0)` (Medium)

- **Where:** `Game/Source/WipeoutBuggy/WeaponMovingHouse.cpp:42-48`
- **How to trigger:** Acquire `MovingHouse` (or increase `Pieces2` via `ExtraCount`) on a frame when `bDrop` fires (`Next <= 0.f` or F1 `AskedFor()`). New `FPiece` entries start with `P.At == (0, 0, 0)`. Line 46 sets `P.From = P.At` BEFORE line 48/61 initializes `P.At` from `Home`, launching the flying furniture piece across the entire map from `(0, 0, 0)`.
- **How bad:** Medium. Visual teleport from world origin on first drop / extra piece.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/WeaponMovingHouse.cpp
+++ b/Game/Source/WipeoutBuggy/WeaponMovingHouse.cpp
@@ -43,7 +43,7 @@ public:
 			if (bDrop && P.Out < 0.f)
 			{
 				const FSurfer* S = Toughest(CarFlat(), 4000.f, W, [&](const FSurfer& O) { return Taken.Contains(O.Id); });
-				if (S) { Taken.Add(S->Id); P.Out = 0.f; P.From = P.At; P.To = Meet(*S, DropFor); }
+				if (S) { Taken.Add(S->Id); P.Out = 0.f; P.From = P.At.IsZero() ? Home : P.At; P.To = Meet(*S, DropFor); }
 			}
```

---

## 22. `ExcuseMe` recipe (`Backfire` + `WhoopeeCushion`, `Do=Sneeze`) deals zero damage to bosses and heavy enemies (Medium)

- **Where:** `Game/Source/WipeoutBuggy/TripRecipes.cpp:203-213`, `data/trip_recipes.csv:36`
- **How to trigger:** Trigger `ExcuseMe` (`Backfire` + `WhoopeeCushion`) near a boss or heavy surfer (`PushTaken < .4f`). Line 209 executes `if (S->bDead || Heavy(*S)) continue;` BEFORE line 212 (`if (D == "Sneeze") Meta.Stunts.Hit(...)`), whereas `Juggle` calls `Hit` on line 208 before the `Heavy` check.
- **How bad:** Medium. `ExcuseMe` deals 0 damage to bosses and heavy surfers (asymmetry with `Juggle` on the same branch).
- **Suggested fix:** Move `Meta.Stunts.Hit` above the `Heavy(*S)` skip for both `Juggle` and `Sneeze` (or keep `KnockDown` after `Heavy(*S)` while always dealing damage).

---

## 23. `TripCurios2::Costs()` ("never ends a trip") can still kill the car under high `DamageTaken` (Medium, guess on threshold)

- **Where:** `Game/Source/WipeoutBuggy/TripCurios2.cpp:106-112`, `Game/Source/WipeoutBuggy/RoadTrip.cpp:224-237`
- **How to trigger:** Carry a self-damaging curio/rule (`WaspNest`, `NoParking`, `Pothole`, etc.) at ~6% HP while carrying `DamageTaken > +100%` (e.g. `PaperCrown` + `GlassCannon` / dares / F1). `Costs()` clamps the raw damage to `Most * .5f / Journey.Level.Hits`, compensating for `Journey.Level.Hits`, but does NOT compensate for `RoundGame::HurtCar`'s `(1 + Power.DamageTaken)` multiplier. **Guess:** if `DamageTaken > 1.0f`, `Most * 0.5 * (1 + DamageTaken) > Most`, which can drop `Health` below 5% or to `0` (verify exact `Super::HurtCar` formula for `DamageTaken`).
- **How bad:** Medium. Can violate the documented guarantee `"It hurts, but it never ends a trip"`.
- **Suggested fix:** Divide by `FMath::Max(1.f + N.Trip.Arms()->Power().DamageTaken, 1.f)` in `Costs()` (or clamp `Health >= CarMax * .05f` after calling `HurtCar`).

---

## 24. `TripDares` packed luggage is not persisted by `TripSave`, and `Pocket` ("ON HOLD") card is not persisted either (Medium)

- **Where:** `Game/Source/WipeoutBuggy/TripDares.cpp:336-351`, `Game/Source/WipeoutBuggy/TripSave.cpp:135-195,253-347`
- **How to trigger:**
  1. Start a trip with packed luggage (e.g. `SlowLearner`, `HeavyTrunk`, `MixedBags`, `Unarmed`), save/leave after 20s, and continue. `FTripDares::Keep` only saves `dare` and timers, not packed `Bag` luggage, so all luggage rules and stats silently vanish on continue. Confirmed live under ASan+UBSan.
  2. Press `P` / `LB` on a level-up card to put it "ON HOLD" (`Trip.Pocket`), leave, and continue. `FTripSave::Picture` / `Put` never reads or writes `R.Pocket`, so the held card is lost.
  3. Also in `TripSave.cpp:296-297`: `if (Guns.Num()) Load.Weapons = Guns;` — if a saved trip legitimately had 0 weapons (`Unarmed` dare or luggage), `Guns` is empty so `Put` leaves the car's default starting weapon equipped instead of clearing `Load.Weapons`.
- **How bad:** Medium. Breaks save/continue fidelity for luggage, `Unarmed`, and held cards.
- **Suggested fix:** Serialize packed luggage names in `FTripDares::Keep`/`Resume` (and reapply before `Start` in `TripSave::Before`), serialize `pocket` in `FTripSave::Picture`/`Put`, and replace `if (Guns.Num()) Load.Weapons = Guns;` with `if (O.HasField(TEXT("weapons"))) Load.Weapons = Guns;`.

---

## 25. 11 of 12 new Road Trip merges ignore the F1 `"Start the effects of the merges on the car now"` button (`AskedFor()`) (Low-Medium)

- **Where:** `Game/Source/WipeoutBuggy/WeaponMerge.cpp:140,160` vs `WeaponConferenceCall.cpp`, `WeaponPyramidScheme.cpp`, `WeaponWildGooseChase.cpp`, `WeaponGarageSale.cpp`, `WeaponBlockbuster.cpp`, `WeaponBathtubRegatta.cpp`, `WeaponNightBus.cpp`, `WeaponSwissCheese.cpp`, `WeaponGrandFinale.cpp`, `WeaponCouchPotato.cpp`, `WeaponPawnShop.cpp`
- **How to trigger:** Carry any of those 11 new Road Trip merges and press `"Start the effects of the merges on the car now"` in the F1 menu. Only `WeaponMovingHouse.cpp:34` checks `if (AskedFor())`; the other 11 never poll `AskedFor()`, so the F1 trigger button does nothing for them.
- **How bad:** Low-Medium. Violates the F1 menu testing contract for 11 of the 12 new merges.
- **Suggested fix:** Add `if (AskedFor())` handling to trigger each merge's signature effect immediately in `Move(float Dt)`.

---

## 26. `FTripPush::FPool` hardcodes `"CarRule"` attribution instead of `P.Of` (Low)

- **Where:** `Game/Source/WipeoutBuggy/TripCarRules.cpp:120`
- **How to trigger:** Deal damage with any `FTripPush::FPool` (`ThermosFlask`, `DuckOnIce`, `ExtraSpicy`, `IceCreamTruck`). Line 120 calls `Hit(Trip, *S, P.Flat, P.Share, FVector::ZeroVector);` without passing a source name, defaulting to `"CarRule"`. Damage/kills from `ThermosFlask` and pool recipes are misattributed to `"CarRule"` in end-of-trip breakdowns (`DoneBy`).
- **How bad:** Low. Misleading damage breakdown; no gameplay effect.
- **Suggested fix:** Add `FName Of = "CarRule";` to `FTripPush::FPool`, set `P.Of` in `TripCurios.cpp:377` / `TripRecipes.cpp:178`, and pass `P.Of` on `TripCarRules.cpp:120`.

---

## 27. Quick cross-checks that came back clean

- **CSV integrity across all 22 new Road Trip weapons/merges:** All 10 base weapons have levels 1–5 in `data/trip_arm_levels.csv`, evolutions in `data/trip_arm_evolutions.csv`, stats in `data/trip_arm_evolution_stats.csv`, entries in `data/trip_weapons.csv`, `data/trip_arm_leaves.csv`, `data/trip_arm_signs.csv`, and memberships in `data/trip_sets.csv`. All 12 merges have level 1, valid ingredients, no duplicate merge pairs against `data/super_weapons.csv`, and valid `trip_arm_effects.csv` rows.
- **Card / rank tables:** Zero orphan `Stat=None` cards in `data/trip_cards.csv` (all 106 cards have either stats or C++ handlers). All `Gun`, `Stunt`, `Souvenir`, and `Tune` entries in `data/trip_ranks.csv` exist and none use banned tower weapons.
- **Recipes:** No duplicate `(A, B)` pairs or duplicate `(When, Do)` pairs across the 36 rows of `data/trip_recipes.csv` (only `JumpStart` is unreachable due to `LightningLink`, #7 above).
- **Save/resume of curios & recipes:** `TripCurios` and `TripCurios2` both isolate their keys inside per-extra sub-objects (`TripExtras::Keep`), call `ClearState()`/`Clear()` in `Resume()`, and `TripSave::Put` runs `M.AddUp(R)` + `R.Weapons->Refresh()` after `TripExtras::Resume`, so `NitroSticker` (`TurboLeft`) and `TripCurios2::Stats` are re-applied immediately on resume.
