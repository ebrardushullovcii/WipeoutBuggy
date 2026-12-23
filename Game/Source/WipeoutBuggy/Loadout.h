#pragma once

#include "CoreMinimal.h"
#include "GameData.h"

/** One line of weapons.csv. */
struct FWeaponInfo
{
	FName Name, Pattern, Trigger, LongerStat;
	FString DisplayName, What;
	bool bSuper = false, bReady = false;
	float FlyerDamage = 1.f, LongerShare = 0.f, MoreDamage = 0.f;
};

/** One line of effects.csv. */
struct FEffectInfo
{
	FName Name, Stat, Stat2;
	FString DisplayName, What;
	float Level[3] = {}, Level2[3] = {};
};

/** Two weapons and an effect that become something ridiculous. */
struct FRecipe
{
	FName Name, Weapon1, Weapon2, Effect;
	int32 EffectLevel = 1;
	bool bReady = false;
	/** Some merges open with either of two effects. None for the others. */
	FName Effect2;
	/** F1: off, and only the first effect opens a merge. */
	static inline bool bSecondKeys = true;
	bool IsKey(FName Part) const { return !Part.IsNone() && (Part == Effect || (bSecondKeys && Part == Effect2)); }
	bool HasTwoKeys() const { return bSecondKeys && !Effect2.IsNone(); }
	bool Has(FName Part) const { return Part == Weapon1 || Part == Weapon2 || IsKey(Part); }
};

/** The sum of all effects the car carries. */
struct FPower
{
	int32 ExtraCount = 0, ExtraHits = 0;
	float Area = 0, FireRate = 0, Duration = 0, ExtraHitShare = 0, CritChance = 0, CritDamage = 2.5f, DamageAtTopSpeed = 0, AirDamage = 0, CrushDamage = 0, CarSize = 1;
	float Luck = 0, PickupRadius = 0, BoostSeconds = 0, BoostRefill = 0, DamageTaken = 0, ExplodeChance = 0, ExplodeHealthShare = 0, LowHealthDamage = 0;
	// What these do is in CarEffects.cpp.
	int32 TrickReload = 0;
	float HitSlow = 0, GrudgePerHit = 0, GrudgeMost = 0, TrickDamage = 0, SnackChance = 0, SnackHeal = 0, Thorns = 0;
};

/** One of the three signs. */
struct FOffer
{
	FName Name;
	bool bEffect = false;
	/** Level before, 0 when it is new, and after. */
	int32 From = 0, To = 1;
	/** 0 common, 1 rare, 2 epic. */
	int32 Rarity = 0;
	/** The super weapon this leads to, if any, and whether this very pick completes it. */
	FName LeadsTo;
	bool bCompletes = false;
};

struct FCarried { FName Name; int32 Level = 1; };

/** What the car carries: up to 6 weapons and 6 effects, and what the next chest may offer. The rules are those of data/README.md and sim/players.mjs. */
class FLoadout
{
public:
	/** Reads the tables again and starts with this weapon alone. */
	void Reset(FName Starting);

	const FWeaponInfo* Weapon(FName Name) const { return Kinds.Find(Name); }
	const FEffectInfo* Effect(FName Name) const { return EffectKinds.Find(Name); }
	const FRecipe* Recipe(FName Super) const { return Recipes.FindByPredicate([Super](const FRecipe& R) { return R.Name == Super; }); }
	const TArray<FRecipe>& AllRecipes() const { return Recipes; }
	const TArray<FName>& WeaponNames() const { return WeaponOrder; }
	const TArray<FName>& EffectNames() const { return EffectOrder; }

	/** Has it got its mini evolution? The rules for that come next. */
	bool IsEvolved(FName Name) const { return false; }
	int32 WeaponLevel(FName Name) const { return LevelIn(Weapons, Name); }
	int32 EffectLevel(FName Name) const { return LevelIn(Effects, Name); }
	static int32 MostWeaponLevel(FName Name);
	/** Level of the effect that opens a merge. With two on the car the higher one counts. */
	int32 KeyLevel(const FRecipe& R) const { return FMath::Max(EffectLevel(R.Effect), R.HasTwoKeys() ? EffectLevel(R.Effect2) : 0); }
	/** Which of the two to show: the one that is offered, or the one with the higher level. */
	FName KeyOf(const FRecipe& R, FName Offered = NAME_None) const { return R.IsKey(Offered) ? Offered : R.HasTwoKeys() && EffectLevel(R.Effect2) > EffectLevel(R.Effect) ? R.Effect2 : R.Effect; }

	/** Three things to choose from, or fewer when nearly everything is full. */
	TArray<FOffer> Roll(FRandomStream& Dice, float ExtraLuck = 0.f, bool bRareForSure = false) const;
	/** Takes an offer. Returns the super weapon it made, if any. */
	FName Take(const FOffer& O);
	/** For the F1 menu and tests. Level 0 takes it away. */
	void Give(FName Name, int32 Level);
	/** Takes everything off, and what it did with it. */
	void Clear() { Weapons.Reset(); Effects.Reset(); AddUp(); }
	bool IsFull() const;

	TArray<FCarried> Weapons, Effects;
	FPower Power;
	/** From the driver, for the whole round. */
	void SetGift(FName Stat, float Value) { GiftStat = Stat; Gift = Value; AddUp(); }
	/** Weapons that went into a super weapon don't come back this round. */
	TSet<FName> Merged;

private:
	static int32 LevelIn(const TArray<FCarried>& In, FName Name) { for (const FCarried& C : In) if (C.Name == Name) return C.Level; return 0; }
	void AddUp();
	FName LeadsTo(const FOffer& O, bool& bCompletes) const;

	TMap<FName, FWeaponInfo> Kinds;
	TMap<FName, FEffectInfo> EffectKinds;
	TArray<FName> WeaponOrder, EffectOrder;
	TArray<FRecipe> Recipes;
	FName First, GiftStat;
	float Gift = 0;
};
