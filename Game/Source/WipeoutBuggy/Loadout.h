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
	/** The second part of this effect in All upgrades, or empty for a single bonus. */
	FString OtherBonus(int32 AtLevel) const;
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

/** One line of weapon_evolutions.csv: the trick a weapon learns at its last level. Which effect it needs isn't there, because it's always one that opens a merge of that weapon, see FLoadout::KeysOf. */
struct FEvolution
{
	FString DisplayName, What;
	/** Damage of an evolved weapon, times that of its last level. */
	float DamageShare = 1.25f;
	bool bReady = false;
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
	/** Only in a trip: everything hits this much harder and fires this much faster right now. The trip sets it in every step. */
	float Harder = 0, Faster = 0;
};

/** What one weapon alone has on top of its level: 0.5 is 50% more. Only a trip gives these, an ordinary round never does. Rush is for a moment, the rest stays. */
struct FOwnPower
{
	float Damage = 0, Area = 0, Rate = 0, Rush = 0;
	int32 Count = 0;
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
	/** The super weapon this leads to, if any, and whether everything for it is there after this pick. Then the next chest asks. */
	FName LeadsTo;
	bool bCompletes = false;
	/** The weapon that needs this for its mini evolution, the effect that goes with it, and whether this very pick does it. */
	FName Evolves, Key;
	bool bEvolves = false;
	bool IsBig() const { return bCompletes || bEvolves; }
};

struct FCarried
{
	FName Name;
	int32 Level = 1;
	/** At its last level, and with the right effect on the car. This is what merges ask for, also while the trick itself isn't in the game yet. */
	bool bEvolved = false;
	/** F1: evolved whatever it needs. */
	bool bForced = false;
	/** When it evolved, on FLoadout::Clock. */
	double Since = 0;
};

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

	// ---- mini evolutions, see docs/weapon-evolutions.md
	/** Does it do its new trick? */
	/** It has learned its trick. */
	bool HasTrick(FName Name) const;
	/** It fights with its trick right now. */
	bool IsEvolved(FName Name) const { return !Plain.Contains(Name) && HasTrick(Name); }
	/** Road Trip: these fight as before their trick, because a boss can't be rolled up, wrapped or led around. Empty in rounds. */
	TSet<FName> Plain;
	/** Null for super weapons, and for a weapon without a line in the table. */
	static const FEvolution* Evolution(FName Of) { return Evolutions.Find(Of); }
	static float EvolvedDamage(FName Of) { const FEvolution* E = Evolution(Of); return DamageShare > 0.f ? DamageShare : E ? E->DamageShare : 1.f; }
	/** Every effect that opens a merge of this weapon. */
	TArray<FName> KeysOf(FName Of) const;
	/** The one of them that is on the car, or none. */
	FName KeyFor(FName Of) const;
	/** Weapons that lose their trick when this effect goes. */
	TArray<FName> NeedsFor(FName Of) const;
	/** Weapons that have just learned their trick. Whoever shows it empties the list. */
	TArray<FName> News;
	/** Seconds that stop with the game. The arsenal sets it. */
	double Clock = 0;

	// ---- merging. It never happens by itself, only when the player says yes at a chest.
	/** The merges a chest can ask about now. bNow: without waiting until the player has seen the second trick for a while. */
	TArray<FName> CanMerge(bool bNow = false) const;
	/** Two weapons become one, and a slot is free again. */
	bool Merge(FName Super);

	/** F1: no tricks at all, or tricks without the right effect. */
	static inline bool bEvolutions = true, bAnyEffect = false;
	/** F1: damage of all evolved weapons, and the wait before a merge. Below 0 is what the tables say. */
	static inline float DamageShare = -1.f, MergeWait = -1.f;
	static float WaitForMerge() { return MergeWait >= 0.f ? MergeWait : FGameData::Get().Rule("MergeWaitSeconds"); }
	/** How long a merge rests after "keep both" before a chest asks again. 0 asks at every chest. */
	static inline float MergeRest = -1.f;
	static float AskAgainAfter() { return MergeRest >= 0.f ? MergeRest : FGameData::Get().Rule("MergeAskAgainSeconds"); }

	int32 WeaponLevel(FName Name) const { return LevelIn(Weapons, Name); }
	int32 EffectLevel(FName Name) const { return LevelIn(Effects, Name); }
	static int32 MostWeaponLevel(FName Name);
	/** Three or more weapons and none near its last level, although the levels together would have finished one. */
	bool IsSpreadThin() const;
	/** Level of the effect that opens a merge. With two on the car the higher one counts. */
	int32 KeyLevel(const FRecipe& R) const { return FMath::Max(EffectLevel(R.Effect), R.HasTwoKeys() ? EffectLevel(R.Effect2) : 0); }
	/** Which of the two to show: the one that is offered, or the one with the higher level. */
	FName KeyOf(const FRecipe& R, FName Offered = NAME_None) const { return R.IsKey(Offered) ? Offered : R.HasTwoKeys() && (EffectLevel(R.Effect2) > EffectLevel(R.Effect) || IsOut(R.Effect, R.EffectLevel)) ? R.Effect2 : R.Effect; }
	/** Either of two effects would still do, so a card shows both. */
	bool EitherKey(const FRecipe& R) const { return R.HasTwoKeys() && !IsOut(R.Effect, R.EffectLevel) && !IsOut(R.Effect2, R.EffectLevel); }

	// ---- throwing one thing out for the rest of the round
	/** Never offered again until the round starts over. What the car already has of it stays on the car, at its level. */
	TSet<FName> ThrownOut;
	/** It won't get to this level any more, because it was thrown out before it did. */
	bool IsOut(FName Name, int32 Needed = 1) const { return ThrownOut.Contains(Name) && FMath::Max(WeaponLevel(Name), EffectLevel(Name)) < Needed; }
	/** Everything for this merge can still be found. */
	bool IsOpen(const FRecipe& R) const;

	/** So many different weapons the car can have in this wave. They open one after the other, so the first ones count and the round grows. */
	static int32 WeaponsBy(int32 Wave);
	/** Three things to choose from, or fewer when nearly everything is full. No new weapon when the car already has MostWeapons.
	 *  NotThese only come when there is nothing else left, for a second roll that should bring something new. Count: so many, or 0 for the usual three. */
	TArray<FOffer> Roll(FRandomStream& Dice, float ExtraLuck = 0.f, bool bRareForSure = false, int32 MostWeapons = MAX_int32, TConstArrayView<FName> NotThese = {}, int32 Count = 0) const;
	/** What this offer leads to: its merge and its trick. After something was thrown out, that can be something else. */
	void Describe(FOffer& O) const;
	/** Everything a chest could offer now, without a level or a rarity yet. */
	TArray<FOffer> Possible(int32 MostWeapons = MAX_int32) const;
	/** Places on top of the usual six. Only a trip has any, from the shop between trips. */
	int32 MoreWeapons = 0, MoreEffects = 0;
	/** Takes an offer. A weapon that has everything for its trick now is in News. */
	void Take(const FOffer& O);
	/** For the F1 menu and tests. Level 0 takes it away, and one more than the last level of a weapon is its mini evolution, with or without the effect. */
	void Give(FName Name, int32 Level);
	/** After a rule has changed in the F1 menu. */
	void Recount() { AddUp(); }
	/** Reads what the effects do again, after the numbers in data have changed. */
	void TakeNumbers();
	/** Takes everything off, and what it did with it. */
	void Clear() { Weapons.Reset(); Effects.Reset(); AddUp(); }
	bool IsFull() const;

	TArray<FCarried> Weapons, Effects;
	FPower Power;
	/** Empty in an ordinary round. */
	TMap<FName, FOwnPower> Own;
	/** From the driver, for the whole round. */
	void SetGift(FName Stat, float Value) { GiftStat = Stat; Gift = Value; AddUp(); }
	/** Weapons that went into a super weapon don't come back this round. */
	TSet<FName> Merged;

private:
	static int32 LevelIn(const TArray<FCarried>& In, FName Name) { for (const FCarried& C : In) if (C.Name == Name) return C.Level; return 0; }
	void AddUp();
	void Evolve();
	void LeadsToTrick(FOffer& O) const;
	FName LeadsTo(const FOffer& O, bool& bCompletes) const;

	TMap<FName, FWeaponInfo> Kinds;
	TMap<FName, FEffectInfo> EffectKinds;
	TArray<FName> WeaponOrder, EffectOrder;
	TArray<FRecipe> Recipes;
	static inline TMap<FName, FEvolution> Evolutions;
	FName First, GiftStat;
	float Gift = 0;
};
