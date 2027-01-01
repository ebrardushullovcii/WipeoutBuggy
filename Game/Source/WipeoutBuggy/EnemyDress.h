#pragma once

#include "CoreMinimal.h"
#include "InstancePool.h"

class ACrowd;
struct FSurfer;

/** One movement in the picture of bone movements that a kind of enemy shares. */
struct FOwnMove
{
	float Start = 0.f, Count = 1.f, Fps = 30.f;
	bool bLoop = false;
	float Frame(double Seconds) const;
	float Seconds() const { return FMath::Max(Count - 1.f, 0.f) / Fps; }
};

/** The gear of the tough surfers, drawn on top of them, and movements that only one sort of enemy has. Without the art it simply shows nothing. */
class FEnemyDress
{
public:
	void Setup(ACrowd& Crowd, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep);
	void Clear() { Boings.Reset(); Outfits.Reset(); }
	bool HasBoings() const { return !Boings.IsEmpty(); }

	/** How many looks the crowd's own bodies have. */
	int32 Looks() const { return FMath::Max(Kitchen.Num(), 1); }
	/** By its name in the art. None if it isn't in the game yet. */
	const FOwnMove* Move(FName Kind, FName Name) const;
	/** The movements that only this kind has. */
	TArray<FName> Names(FName Kind) const;
	/** His rings jiggle for a moment. False if they already do. */
	bool Boing(const FSurfer& S, double Now);
	void Tidy(double Now);
	/** Changes the frame he shows if his rings jiggle right now. */
	void Jiggle(const FSurfer& S, double Now, float& Frame) const;

	// ---- the gear, around the crowd's own drawing
	void Begin();
	/** With the same place, the same distance version and the same numbers as the surfer. */
	void Add(const FSurfer& S, int32 Lod, const FTransform& At, const FTransform& Was, TConstArrayView<float> Numbers);
	/** What he wears on top: 0 nothing, 1 the noodles, 2 the pot. */
	int32 Worn(const FSurfer& S) const;
	/** The far model of that, for a photo of it. */
	UStaticMesh* GearMesh(int32 Which, int32 Model) const;
	void End();
	/** Visits every gear pool (for sparse active-pool binding). */
	void ForEachPool(TFunctionRef<void(FInstancePool&)> Fn);

	/** Normal surfers somebody has dressed: who, and how far. 1 is the noodles, 2 is the pot. */
	TMap<int32, int32> Outfits;

	/** From the F1 menu. */
	static inline bool bGear = true;
	/** From the F1 menu: washed or carried off, kitchen armor stops protecting and isn't drawn. Off is how it was before, when nothing took it off. */
	static inline bool bWashOff = true;

private:
	struct FGear { FInstancePool Pools[4]; };
	void Load(FGear& G, ACrowd& Crowd, const FString& Name, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep) const;
	/** Noodles fit everybody. The pot is made for each look, because of their hats. */
	FGear Noodles;
	TArray<FGear> Kitchen;
	TMap<FName, TMap<FName, FOwnMove>> Moves;
	/** Whose rings jiggle, and since when. */
	TMap<int32, double> Boings;
};
