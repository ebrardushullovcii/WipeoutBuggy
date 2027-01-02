#include "Loadout.h"
#include "Finds.h"
#include "Nonstop.h"

FString FEffectInfo::OtherBonus(int32 AtLevel) const
{
	if (AtLevel < 1 || AtLevel > int32(UE_ARRAY_COUNT(Level2)) || Stat2.IsNone()) return {};
	const float Amount = Level2[AtLevel - 1];
	const int32 Percent = FMath::RoundToInt(Amount * 100.f);
	if (Stat2 == "ExtraHitShare") return FString::Printf(TEXT("Spread hits do %d%%"), Percent);
	if (Stat2 == "CritDamage") return FString::Printf(TEXT("%.2fx damage"), Amount);
	if (Stat2 == "CarSize") return FString::Printf(TEXT("%.2fx size"), Amount);
	if (Stat2 == "BoostRefill") return FString::Printf(TEXT("Refill +%d%%"), Percent);
	if (Stat2 == "ExplodeHealthShare") return FString::Printf(TEXT("Blast uses %d%% max HP"), Percent);
	if (Stat2 == "GrudgeMost") return FString::Printf(TEXT("Up to +%d%%"), Percent);
	if (Stat2 == "TrickDamage") return FString::Printf(TEXT("Damage +%d%%"), Percent);
	if (Stat2 == "SnackHeal") return FString::Printf(TEXT("Repairs %d%%"), Percent);
	return {};
}

void FLoadout::Reset(FName Starting)
{
	const FGameData& D = FGameData::Get();
	Kinds.Reset(); EffectKinds.Reset(); WeaponOrder.Reset(); EffectOrder.Reset(); Recipes.Reset(); Merged.Reset(); ThrownOut.Reset(); Own.Reset(); News.Reset(); Evolutions.Reset();
	for (const FDataRow& R : D.Table("weapons").Rows)
	{
		FWeaponInfo W;
		W.Name = FName(*R.Cells[0]); W.DisplayName = R.Text("DisplayName"); W.What = R.Text("What");
		W.Pattern = R.Name("Pattern"); W.Trigger = R.Name("Trigger"); W.LongerStat = R.Name("LongerLastingStat");
		W.bSuper = R.Text("Kind") == TEXT("Super"); W.bReady = R.Flag("Ready");
		W.FlyerDamage = R.Num("FlyerDamage"); W.LongerShare = R.Num("LongerLastingShare"); W.MoreDamage = R.Num("MoreAtOnceDamage");
		WeaponOrder.Add(W.Name); Kinds.Add(W.Name, W);
	}
	for (const FDataRow& R : D.Table("effects").Rows)
	{
		FEffectInfo E;
		E.Name = FName(*R.Cells[0]); E.DisplayName = R.Text("DisplayName"); E.What = R.Text("What"); E.Stat = R.Name("Stat"); E.Stat2 = R.Name("Stat2");
		static const FName One[3] = { "Level1", "Level2", "Level3" }, Two[3] = { "Stat2Level1", "Stat2Level2", "Stat2Level3" };
		for (int32 i = 0; i < 3; ++i) { E.Level[i] = R.Num(One[i]); E.Level2[i] = R.Num(Two[i]); }
		EffectOrder.Add(E.Name); EffectKinds.Add(E.Name, E);
	}
	for (const FDataRow& R : D.Table("super_weapons").Rows)
		Recipes.Add({ FName(*R.Cells[0]), R.Name("Weapon1"), R.Name("Weapon2"), R.Name("EffectNeeded"), FMath::Max(R.Int("EffectLevelNeeded"), 1), R.Flag("Ready"), R.Name("Effect2") });
	for (const FDataRow& R : D.Table("weapon_evolutions").Rows) Evolutions.Add(FName(*R.Cells[0]), { R.Text("DisplayName"), R.Text("What"), R.Num("DamageShare"), R.Flag("Ready") });
	First = Starting;
	Weapons = { { Starting, 1 } };
	Effects.Reset();
	AddUp();
}

int32 FLoadout::MostWeaponLevel(FName Name)
{
	int32 Most = 1;
	for (const FDataRow& R : FGameData::Get().Table("weapon_levels").Rows) if (R.Name("Weapon") == Name) Most = FMath::Max(Most, R.Int("Level"));
	return Most;
}

bool FLoadout::IsSpreadThin() const
{
	int32 Sum = 0, Least = MAX_int32;
	for (const FCarried& W : Weapons)
	{
		// A super weapon only has one level, so it counts as finished.
		const int32 Most = MostWeaponLevel(W.Name);
		if (W.Level >= Most - 1) return false;
		Sum += W.Level; Least = FMath::Min(Least, Most);
	}
	return Weapons.Num() >= 3 && Sum >= Least;
}

void FLoadout::TakeNumbers()
{
	for (const FDataRow& R : FGameData::Get().Table("effects").Rows)
		if (FEffectInfo* E = EffectKinds.Find(FName(*R.Cells[0])))
		{
			static const FName One[3] = { "Level1", "Level2", "Level3" }, Two[3] = { "Stat2Level1", "Stat2Level2", "Stat2Level3" };
			for (int32 i = 0; i < 3; ++i) { E->Level[i] = R.Num(One[i]); E->Level2[i] = R.Num(Two[i]); }
		}
	AddUp();
}

void FLoadout::AddUp()
{
	Power = FPower();
	const auto Add = [this](FName Stat, float V)
	{
		if (Stat == "ExtraCount") Power.ExtraCount += FMath::RoundToInt(V);
		else if (Stat == "Area") Power.Area += V;
		else if (Stat == "FireRate") Power.FireRate += V;
		else if (Stat == "Duration") Power.Duration += V;
		else if (Stat == "ExtraHits") Power.ExtraHits += FMath::RoundToInt(V);
		else if (Stat == "CritChance") Power.CritChance += V;
		else if (Stat == "DamageAtTopSpeed") Power.DamageAtTopSpeed += V;
		else if (Stat == "AirDamage") Power.AirDamage += V;
		else if (Stat == "CrushDamage") Power.CrushDamage += V;
		else if (Stat == "Luck") Power.Luck += V;
		else if (Stat == "PickupRadius") Power.PickupRadius += V;
		else if (Stat == "BoostSeconds") Power.BoostSeconds += V;
		else if (Stat == "BoostRefill") Power.BoostRefill += V;
		else if (Stat == "DamageTaken") Power.DamageTaken += V;
		else if (Stat == "ExplodeChance") Power.ExplodeChance += V;
		else if (Stat == "LowHealthDamage") Power.LowHealthDamage += V;
		else if (Stat == "HitSlow") Power.HitSlow += V;
		else if (Stat == "GrudgePerHit") Power.GrudgePerHit += V;
		else if (Stat == "TrickReload") Power.TrickReload += FMath::RoundToInt(V);
		else if (Stat == "SnackChance") Power.SnackChance += V;
		else if (Stat == "Thorns") Power.Thorns += V;
		// These replace the usual number instead of adding to it.
		else if (Stat == "ExtraHitShare") Power.ExtraHitShare = V;
		else if (Stat == "CritDamage") Power.CritDamage = V;
		else if (Stat == "CarSize") Power.CarSize = V;
		else if (Stat == "ExplodeHealthShare") Power.ExplodeHealthShare = V;
		else if (Stat == "GrudgeMost") Power.GrudgeMost = V;
		else if (Stat == "TrickDamage") Power.TrickDamage = V;
		else if (Stat == "SnackHeal") Power.SnackHeal = V;
	};
	if (!GiftStat.IsNone()) Add(GiftStat, Gift);
	for (const FCarried& C : Effects)
	{
		const FEffectInfo* E = Effect(C.Name);
		if (!E) continue;
		const int32 i = FMath::Clamp(C.Level - 1, 0, 2);
		Add(E->Stat, E->Level[i]);
		if (E->Stat2 != "None" && !E->Stat2.IsNone()) Add(E->Stat2, E->Level2[i]);
	}
	// Road Trip blessings for CritDamage and CarSize are additive deltas; ordinary rounds never put either stat in AFinds::Blessings.
	for (const TPair<FName, float>& B : AFinds::Blessings)
	{
		if (B.Key == "CritDamage") Power.CritDamage = FMath::Max(Power.CritDamage + B.Value, 1.f);
		else if (B.Key == "CarSize") Power.CarSize = FMath::Max(Power.CarSize + B.Value, 0.35f);
		else Add(B.Key, B.Value);
	}
	Evolve();
}

// ---------------------------------------------------------------- mini evolutions

TArray<FName> FLoadout::KeysOf(FName Of) const
{
	TArray<FName> Out;
	for (const FRecipe& R : Recipes) if (R.Weapon1 == Of || R.Weapon2 == Of) for (const FName E : { R.Effect, R.Effect2 }) if (R.IsKey(E) && Effect(E)) Out.AddUnique(E);
	return Out;
}

FName FLoadout::KeyFor(FName Of) const
{
	const int32 Need = FMath::Max(FMath::RoundToInt(FGameData::Get().Rule("EvolutionEffectLevel")), 1);
	for (const FName E : KeysOf(Of)) if (EffectLevel(E) >= Need) return E;
	return NAME_None;
}

/** After every change: whatever has its last level and its effect learns its trick, and whatever has lost one of them forgets it. */
void FLoadout::Evolve()
{
	const int32 Max = FMath::RoundToInt(FGameData::Get().Rule("WeaponMaxLevel"));
	for (FCarried& C : Weapons)
	{
		const FWeaponInfo* W = Weapon(C.Name);
		const bool bWas = C.bEvolved;
		C.bEvolved = W && !W->bSuper && (C.bForced || (C.Level >= Max && (bAnyEffect || !KeyFor(C.Name).IsNone())));
		if (!C.bEvolved || bWas) continue;
		C.Since = Clock;
		if (HasTrick(C.Name)) News.AddUnique(C.Name);
	}
	News.RemoveAll([this](FName N) { return !HasTrick(N); });
}

bool FLoadout::HasTrick(FName Name) const
{
	const FEvolution* E = Evolution(Name);
	if (!bEvolutions || !E) return false;
	const FCarried* C = Weapons.FindByPredicate([Name](const FCarried& X) { return X.Name == Name; });
	return C && C->bEvolved && (E->bReady || C->bForced);
}

TArray<FName> FLoadout::NeedsFor(FName Of) const
{
	TArray<FName> Out;
	for (const FCarried& C : Weapons)
	{
		if (!HasTrick(C.Name) || C.bForced || bAnyEffect) continue;
		const TArray<FName> Keys = KeysOf(C.Name);
		if (Keys.Contains(Of) && !Keys.ContainsByPredicate([this, Of](FName E) { return E != Of && EffectLevel(E) > 0; })) Out.Add(C.Name);
	}
	return Out;
}

TArray<FName> FLoadout::CanMerge(bool bNow) const
{
	TArray<FName> Out;
	const auto Half = [this](FName N) { return Weapons.FindByPredicate([N](const FCarried& X) { return X.Name == N && X.bEvolved; }); };
	for (const FRecipe& R : Recipes)
	{
		if (!R.bReady || WeaponLevel(R.Name) || KeyLevel(R) < R.EffectLevel) continue;
		const FCarried* A = Half(R.Weapon1); const FCarried* B = Half(R.Weapon2);
		if (A && B && (bNow || Clock - FMath::Max(A->Since, B->Since) >= WaitForMerge())) Out.Add(R.Name);
	}
	return Out;
}

bool FLoadout::Merge(FName Super)
{
	const FRecipe* R = Recipe(Super);
	if (!R || WeaponLevel(Super)) return false;
	// The super weapon takes the first one's slot, the other slot is free again.
	const int32 At = Weapons.IndexOfByPredicate([R](const FCarried& X) { return X.Name == R->Weapon1; });
	if (At == INDEX_NONE || !WeaponLevel(R->Weapon2)) return false;
	Weapons[At] = { Super, 1 };
	// What either of them had on top of its level stays with what they became.
	for (const FName Part : { R->Weapon1, R->Weapon2 })
	{
		FOwnPower Had;
		if (!Own.RemoveAndCopyValue(Part, Had)) continue;
		FOwnPower& Has = Own.FindOrAdd(Super);
		Has.Damage += Had.Damage; Has.Area = FMath::Max(Has.Area, Had.Area); Has.Rate += Had.Rate; Has.Count = FMath::Max(Has.Count, Had.Count);
	}
	Weapons.RemoveAll([R](const FCarried& X) { return X.Name == R->Weapon2; });
	Merged.Add(R->Weapon1); Merged.Add(R->Weapon2);
	AddUp();
	return true;
}

bool FLoadout::IsFull() const
{
	const FGameData& D = FGameData::Get();
	return Weapons.Num() >= D.Rule("WeaponSlots") + MoreWeapons && Effects.Num() >= D.Rule("EffectSlots") + MoreEffects;
}

int32 FLoadout::WeaponsBy(int32 Wave)
{
	const int32 All = FMath::RoundToInt(FGameData::Get().Rule("WeaponSlots")), Second = FMath::RoundToInt(FNonstop::Num("SecondWeaponWave")), Every = FMath::RoundToInt(FNonstop::Num("NextWeaponWaves"));
	if (Wave < Second) return 1;
	return Every < 1 ? All : FMath::Min(All, 2 + (Wave - Second) / Every);
}

bool FLoadout::IsOpen(const FRecipe& R) const
{
	const int32 Max = FMath::RoundToInt(FGameData::Get().Rule("WeaponMaxLevel"));
	return !IsOut(R.Weapon1, Max) && !IsOut(R.Weapon2, Max) && (!IsOut(R.Effect, R.EffectLevel) || (R.HasTwoKeys() && !IsOut(R.Effect2, R.EffectLevel)));
}

TArray<FOffer> FLoadout::Possible(int32 MostWeapons) const
{
	const FGameData& D = FGameData::Get();
	const int32 MostWeapon = FMath::RoundToInt(D.Rule("WeaponMaxLevel")), MostEffect = FMath::RoundToInt(D.Rule("EffectMaxLevel"));
	TArray<FOffer> Out;
	const auto Add = [&Out](FName N, bool bEffect, int32 Level) { FOffer O; O.Name = N; O.bEffect = bEffect; O.From = Level; Out.Add(O); };
	for (const FName N : WeaponOrder)
	{
		const FWeaponInfo& W = Kinds[N];
		if (W.bSuper || Merged.Contains(N) || ThrownOut.Contains(N) || (!W.bReady && N != First)) continue;
		const int32 L = WeaponLevel(N);
		if (L ? L < MostWeapon : Weapons.Num() < FMath::Min(float(MostWeapons), D.Rule("WeaponSlots") + MoreWeapons)) Add(N, false, L);
	}
	for (const FName N : EffectOrder)
	{
		if (ThrownOut.Contains(N)) continue;
		const int32 L = EffectLevel(N);
		if (L ? L < MostEffect : Effects.Num() < D.Rule("EffectSlots") + MoreEffects) Add(N, true, L);
	}
	return Out;
}

TArray<FOffer> FLoadout::Roll(FRandomStream& Dice, float ExtraLuck, bool bRareForSure, int32 MostWeapons, TConstArrayView<FName> NotThese, int32 Count) const
{
	const FGameData& D = FGameData::Get();
	struct FChance { FOffer Offer; float Weight = 1.f; };
	TArray<FChance> Pool, Spare;

	// The missing part of a super weapon you have one weapon of comes more often. Those that need the starting weapon count less, or everyone would end up with the same one.
	TSet<FName> Parts, OtherParts, Pairs;
	for (const FRecipe& R : Recipes)
	{
		if (!R.bReady || WeaponLevel(R.Name) || !IsOpen(R)) continue;
		const bool b1 = WeaponLevel(R.Weapon1) > 0, b2 = WeaponLevel(R.Weapon2) > 0;
		if (!b1 && !b2) continue;
		const bool bOther = R.Weapon1 != First && R.Weapon2 != First;
		for (const FName N : { R.Weapon1, R.Weapon2, R.Effect, R.Effect2 }) { if (N.IsNone() || (R.IsKey(N) ? KeyLevel(R) > 0 : N == R.Effect2)) continue; if (!WeaponLevel(N) && !EffectLevel(N)) Parts.Add(N); if (bOther) OtherParts.Add(N); }
		if (b1 && b2) { Pairs.Add(R.Weapon1); Pairs.Add(R.Weapon2); }
	}
	const auto Weight = [&](FName N, int32 Level)
	{
		if (Level) return D.Rule("OwnedOfferWeight") * (Pairs.Contains(N) ? D.Rule("PairOfferWeight") : 1.f);
		return !Parts.Contains(N) ? 1.f : D.Rule(OtherParts.Contains(N) ? "OtherRecipeOfferWeight" : "RecipeOfferWeight");
	};
	const int32 MostWeapon = FMath::RoundToInt(D.Rule("WeaponMaxLevel")), MostEffect = FMath::RoundToInt(D.Rule("EffectMaxLevel"));
	for (const FOffer& O : Possible(MostWeapons)) (NotThese.Contains(O.Name) ? Spare : Pool).Add({ O, Weight(O.Name, O.From) });

	const TArray<FDataRow>& Rarity = D.Table("loot").Rows;
	TArray<FOffer> Out;
	for (int32 i = 0; i < (Count > 0 ? Count : FMath::RoundToInt(D.Rule("LootChoices"))); ++i)
	{
		if (Pool.IsEmpty()) Swap(Pool, Spare);
		if (Pool.IsEmpty()) break;
		float Sum = 0.f; for (const FChance& C : Pool) Sum += C.Weight;
		float X = Dice.FRand() * Sum;
		int32 k = 0;
		while (k < Pool.Num() - 1 && (X -= Pool[k].Weight) > 0.f) ++k;
		FOffer O = Pool[k].Offer;
		Pool.RemoveAt(k);
		int32 Levels = 1;
		float Luck = Dice.FRand();
		for (int32 r = Rarity.Num() - 1; r > 0; --r)
		{
			Luck -= Rarity[r].Num("BaseChance") + Rarity[r].Num("ChancePerLuck") * (Power.Luck + ExtraLuck);
			// One of the three is rare at the very least when the chest was hard to reach.
			if (Luck < 0.f || (bRareForSure && i == 0 && r == 1)) { O.Rarity = r; Levels = Rarity[r].Int("LevelsGiven"); break; }
		}
		O.To = FMath::Min(O.From + Levels, O.bEffect ? MostEffect : MostWeapon);
		Describe(O);
		Out.Add(O);
	}
	// The sure one shouldn't always hang on the left.
	if (bRareForSure && Out.Num() > 1) Out.Swap(0, Dice.RandRange(0, Out.Num() - 1));
	return Out;
}

void FLoadout::Describe(FOffer& O) const
{
	O.Evolves = O.Key = NAME_None; O.bEvolves = false;
	O.LeadsTo = LeadsTo(O, O.bCompletes);
	LeadsToTrick(O);
}

FName FLoadout::LeadsTo(const FOffer& O, bool& bCompletes) const
{
	// Of all super weapons this is part of, show the one the player is closest to.
	const int32 Max = FMath::RoundToInt(FGameData::Get().Rule("WeaponMaxLevel"));
	FName Best; int32 Top = -1;
	bCompletes = false;
	for (const FRecipe& R : Recipes)
	{
		if (!R.bReady || WeaponLevel(R.Name) || !R.Has(O.Name) || Merged.Contains(R.Weapon1) || Merged.Contains(R.Weapon2) || !IsOpen(R)) continue;
		const int32 L1 = O.Name == R.Weapon1 ? O.To : WeaponLevel(R.Weapon1), L2 = O.Name == R.Weapon2 ? O.To : WeaponLevel(R.Weapon2), E = FMath::Max(KeyLevel(R), R.IsKey(O.Name) ? O.To : 0);
		const bool bDone = L1 >= Max && L2 >= Max && E >= R.EffectLevel;
		const int32 Score = L1 + L2 + (L1 && L2 ? 3 : 0) + (E ? 2 : 0) + (bDone ? 100 : 0);
		if (Score > Top) { Top = Score; Best = R.Name; bCompletes = bDone; }
	}
	return Best;
}

/** Which mini evolution this is a part of. For an effect that can be more than one, and then it's the weapon with the highest level. */
void FLoadout::LeadsToTrick(FOffer& O) const
{
	if (!bEvolutions) return;
	const int32 Max = FMath::RoundToInt(FGameData::Get().Rule("WeaponMaxLevel")), Need = FMath::Max(FMath::RoundToInt(FGameData::Get().Rule("EvolutionEffectLevel")), 1);
	const auto CanLearn = [this, Max](FName N) { const FEvolution* E = Evolution(N); return E && E->bReady && !HasTrick(N) && !IsOut(N, Max); };
	if (!O.bEffect)
	{
		TArray<FName> Keys = KeysOf(O.Name);
		Keys.RemoveAll([this, Need](FName K) { return IsOut(K, Need); });
		if (!CanLearn(O.Name) || Keys.IsEmpty()) return;
		const FName Has = KeyFor(O.Name);
		O.Evolves = O.Name; O.Key = Has.IsNone() ? Keys[0] : Has;
		O.bEvolves = O.To >= Max && !Has.IsNone();
		return;
	}
	int32 Top = 0;
	for (const FCarried& C : Weapons)
	{
		if (C.Level <= Top || !CanLearn(C.Name) || !KeyFor(C.Name).IsNone() || !KeysOf(C.Name).Contains(O.Name)) continue;
		Top = C.Level;
		O.Evolves = C.Name; O.Key = O.Name; O.bEvolves = C.Level >= Max && O.To >= Need;
	}
}

void FLoadout::Take(const FOffer& O)
{
	TArray<FCarried>& In = O.bEffect ? Effects : Weapons;
	if (FCarried* C = In.FindByPredicate([&](const FCarried& X) { return X.Name == O.Name; })) C->Level = O.To;
	else In.Add({ O.Name, O.To });
	AddUp();
}

void FLoadout::Give(FName Name, int32 Level)
{
	const bool bEffect = EffectKinds.Contains(Name);
	if (!bEffect && !Kinds.Contains(Name)) return;
	TArray<FCarried>& In = bEffect ? Effects : Weapons;
	const int32 Most = bEffect ? 3 : MostWeaponLevel(Name);
	const bool bForce = !bEffect && Level > Most && Evolution(Name);
	Level = FMath::Min(Level, Most);
	const int32 At = In.IndexOfByPredicate([&](const FCarried& X) { return X.Name == Name; });
	if (Level <= 0) { if (At != INDEX_NONE) In.RemoveAt(At); }
	else if (At != INDEX_NONE) In[At].Level = Level;
	else
	{
		// A full car makes room by dropping the oldest one.
		if (In.Num() >= FGameData::Get().Rule(bEffect ? "EffectSlots" : "WeaponSlots") + (bEffect ? MoreEffects : MoreWeapons)) In.RemoveAt(0);
		In.Add({ Name, Level });
	}
	if (!bEffect) for (FCarried& C : Weapons) if (C.Name == Name) C.bForced = bForce;
	AddUp();
}
