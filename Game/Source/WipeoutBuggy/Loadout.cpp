#include "Loadout.h"
#include "Finds.h"

void FLoadout::Reset(FName Starting)
{
	const FGameData& D = FGameData::Get();
	Kinds.Reset(); EffectKinds.Reset(); WeaponOrder.Reset(); EffectOrder.Reset(); Recipes.Reset(); Merged.Reset();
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
	for (const TPair<FName, float>& B : AFinds::Blessings) Add(B.Key, B.Value);
	for (const FCarried& C : Effects)
	{
		const FEffectInfo* E = Effect(C.Name);
		if (!E) continue;
		const int32 i = FMath::Clamp(C.Level - 1, 0, 2);
		Add(E->Stat, E->Level[i]);
		if (E->Stat2 != "None" && !E->Stat2.IsNone()) Add(E->Stat2, E->Level2[i]);
	}
}

bool FLoadout::IsFull() const
{
	const FGameData& D = FGameData::Get();
	return Weapons.Num() >= D.Rule("WeaponSlots") && Effects.Num() >= D.Rule("EffectSlots");
}

TArray<FOffer> FLoadout::Roll(FRandomStream& Dice, float ExtraLuck, bool bRareForSure) const
{
	const FGameData& D = FGameData::Get();
	struct FChance { FOffer Offer; float Weight = 1.f; };
	TArray<FChance> Pool;

	// The missing part of a super weapon you have one weapon of comes more often. Those that need the starting weapon count less, or everyone would end up with the same one.
	TSet<FName> Parts, OtherParts, Pairs;
	for (const FRecipe& R : Recipes)
	{
		if (!R.bReady || WeaponLevel(R.Name)) continue;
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
	const auto Offer = [&](FName N, bool bEffect, int32 Level) { FChance C; C.Offer.Name = N; C.Offer.bEffect = bEffect; C.Offer.From = Level; C.Weight = Weight(N, Level); Pool.Add(C); };
	const int32 MostWeapon = FMath::RoundToInt(D.Rule("WeaponMaxLevel")), MostEffect = FMath::RoundToInt(D.Rule("EffectMaxLevel"));
	for (const FName N : WeaponOrder)
	{
		const FWeaponInfo& W = Kinds[N];
		if (W.bSuper || Merged.Contains(N) || (!W.bReady && N != First)) continue;
		const int32 L = WeaponLevel(N);
		if (L ? L < MostWeapon : Weapons.Num() < D.Rule("WeaponSlots")) Offer(N, false, L);
	}
	for (const FName N : EffectOrder)
	{
		const int32 L = EffectLevel(N);
		if (L ? L < MostEffect : Effects.Num() < D.Rule("EffectSlots")) Offer(N, true, L);
	}

	const TArray<FDataRow>& Rarity = D.Table("loot").Rows;
	TArray<FOffer> Out;
	for (int32 i = 0; i < FMath::RoundToInt(D.Rule("LootChoices")) && Pool.Num(); ++i)
	{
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
		O.LeadsTo = LeadsTo(O, O.bCompletes);
		Out.Add(O);
	}
	// The sure one shouldn't always hang on the left.
	if (bRareForSure && Out.Num() > 1) Out.Swap(0, Dice.RandRange(0, Out.Num() - 1));
	return Out;
}

FName FLoadout::LeadsTo(const FOffer& O, bool& bCompletes) const
{
	// Of all super weapons this is part of, show the one the player is closest to.
	const int32 Max = FMath::RoundToInt(FGameData::Get().Rule("WeaponMaxLevel"));
	FName Best; int32 Top = -1;
	bCompletes = false;
	for (const FRecipe& R : Recipes)
	{
		if (!R.bReady || WeaponLevel(R.Name) || !R.Has(O.Name) || Merged.Contains(R.Weapon1) || Merged.Contains(R.Weapon2)) continue;
		const int32 L1 = O.Name == R.Weapon1 ? O.To : WeaponLevel(R.Weapon1), L2 = O.Name == R.Weapon2 ? O.To : WeaponLevel(R.Weapon2), E = FMath::Max(KeyLevel(R), R.IsKey(O.Name) ? O.To : 0);
		const bool bDone = L1 >= Max && L2 >= Max && E >= R.EffectLevel;
		const int32 Score = L1 + L2 + (L1 && L2 ? 3 : 0) + (E ? 2 : 0) + (bDone ? 100 : 0);
		if (Score > Top) { Top = Score; Best = R.Name; bCompletes = bDone; }
	}
	return Best;
}

FName FLoadout::Take(const FOffer& O)
{
	TArray<FCarried>& In = O.bEffect ? Effects : Weapons;
	if (FCarried* C = In.FindByPredicate([&](const FCarried& X) { return X.Name == O.Name; })) C->Level = O.To;
	else In.Add({ O.Name, O.To });
	const int32 Max = FMath::RoundToInt(FGameData::Get().Rule("WeaponMaxLevel"));
	FName Made;
	for (const FRecipe& R : Recipes)
	{
		if (!R.bReady || WeaponLevel(R.Name) || WeaponLevel(R.Weapon1) < Max || WeaponLevel(R.Weapon2) < Max || KeyLevel(R) < R.EffectLevel) continue;
		// The super weapon takes the first one's slot, the other slot is free again.
		const int32 At = Weapons.IndexOfByPredicate([&](const FCarried& X) { return X.Name == R.Weapon1; });
		Weapons[At] = { R.Name, 1 };
		Weapons.RemoveAll([&](const FCarried& X) { return X.Name == R.Weapon2; });
		Merged.Add(R.Weapon1); Merged.Add(R.Weapon2);
		Made = R.Name;
		break;
	}
	AddUp();
	return Made;
}

void FLoadout::Give(FName Name, int32 Level)
{
	const bool bEffect = EffectKinds.Contains(Name);
	if (!bEffect && !Kinds.Contains(Name)) return;
	TArray<FCarried>& In = bEffect ? Effects : Weapons;
	Level = FMath::Min(Level, bEffect ? 3 : MostWeaponLevel(Name));
	const int32 At = In.IndexOfByPredicate([&](const FCarried& X) { return X.Name == Name; });
	if (Level <= 0) { if (At != INDEX_NONE) In.RemoveAt(At); }
	else if (At != INDEX_NONE) In[At].Level = Level;
	else
	{
		// A full car makes room by dropping the oldest one.
		if (In.Num() >= FGameData::Get().Rule(bEffect ? "EffectSlots" : "WeaponSlots")) In.RemoveAt(0);
		In.Add({ Name, Level });
	}
	AddUp();
}
