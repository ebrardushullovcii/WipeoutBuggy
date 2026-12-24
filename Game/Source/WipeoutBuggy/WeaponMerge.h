#pragma once

#include "WeaponCarPart.h"

/** One row of data/merge_effect_stats.csv. */
struct FMergeLine { FName Name, Merge, Stat; float Value = 0; };

/**
 * What all merged weapons share: their round effect from docs/merge-effects.md, with its numbers from data/merge_effect_stats.csv and its lines in the F1 menu.
 * A merge works without its effect as well. Turning one off in the table (the On row) or in the F1 menu leaves the weapon itself as it is.
 */
class FMergeNumbers
{
public:
	/** Reads the table again, like all others at the start of a round. What the F1 menu has changed stays. */
	static void Read();
	/** False too if the table or its On row is missing. */
	static bool On(FName Merge);
	static float Get(FName Merge, FName Stat);

	static const TArray<FMergeLine>& Lines();
	/** From the F1 menu. The name is that of the row. */
	static float Value(FName Row);
	static void Change(FName Row, float To);
	static inline bool bAll = true;
	/** Goes up when somebody asks for all effects right now. */
	static inline int32 Asked = 0;

private:
	static void RebuildCache();
	static inline TArray<FMergeLine> File;
	static inline TMap<FName, float> Mine;
	static inline TMap<FName, int32> NameIndex;
	static inline TMap<TPair<FName, FName>, int32> PairIndex;
	static inline TArray<float> Effective;
	static inline uint64 LastReadFrame = MAX_uint64;
	static inline bool bRead = false;
};

/** Tells the F1 menu that a merge's effect is built, and what it's called. One line at the end of the weapon's file. */
class FMergeEffect
{
public:
	FMergeEffect(const TCHAR* InMerge, const TCHAR* InText) : Merge(InMerge), Text(InText) { All().Add(this); }
	static TArray<FMergeEffect*>& All() { static TArray<FMergeEffect*> List; return List; }
	const TCHAR* Merge;
	const TCHAR* Text;
};

/** A place away from the car where the car's weapons fire as well. The Ghost army sets it, and the arsenal has to ask for it. */
struct FSecondPlace
{
	static inline TOptional<FTransform> Now;
	static inline float DamageShare = 1.f;
};

/** Until when nothing can hurt the car, on the arsenal's clock. The Fire tornado sets it, and the round has to ask for it in HurtCar(). */
struct FCarSafe { static inline double Until = -1.0; };

/** For sounds that climb with every step, like the glasses of the smoothie: set the step before Say(), counted from 1. The sound board asks for it and plays that version. */
struct FSoundStep { static inline TMap<FName, int32> Now; };

/** The base for merged weapons. */
class FMergeAct : public FCarPartAct
{
public:
	virtual void Clear() override { FMergeNumbers::Read(); }

protected:
	bool EffectOn() const { return Level() > 0 && FMergeNumbers::On(Weapon); }
	/** A number of the round effect. Metres stay metres, so use Far() for lengths. */
	float Effect(const TCHAR* Stat) const { return FMergeNumbers::Get(Weapon, FName(Stat)); }
	float Effect(FName Stat) const { return FMergeNumbers::Get(Weapon, Stat); }
	float Far(const TCHAR* Stat) const { return Effect(Stat) * 100.f; }
	float Far(FName Stat) const { return Effect(Stat) * 100.f; }
	/** True once after somebody pressed "start now" in the F1 menu. */
	bool AskedFor() { const bool bNew = LastAsked != FMergeNumbers::Asked; LastAsked = FMergeNumbers::Asked; return bNew && EffectOn(); }
	/** Only while there is something to fight. */
	bool Fighting() const;
	FVector TankAt() const;
	/** Dizzy on the spot. Bosses only blink, as they do with every stop. */
	void Daze(FSurfer& S, float Seconds) const;
	FVector OnFloor(const FVector2f& At, float FromZ) const { return FVector(At.X, At.Y, Floor(At, FromZ)); }

private:
	int32 LastAsked = FMergeNumbers::Asked;
};
