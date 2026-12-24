#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"

/** Surfers and towers don't think in every picture, see FightBeat.h. What they add to a pool while they think stays until they think again, and glides on the way it went. */
struct FPoolThinks
{
	uint32 Count = 1;
	bool bNow = false, bShown = false;
	/** Seconds of that step, since it, and since it in the picture before. */
	float Long = 0.f, Since = 0.f, Before = 0.f;
};

/** Fills an instanced mesh from scratch every frame. Slots are kept and hidden rather than removed, which is far cheaper. */
struct FInstancePool
{
	UInstancedStaticMeshComponent* Mesh = nullptr;

	void Begin();
	/** Before is where the same thing was last frame, so fast movers blur and sharpen correctly. */
	void Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom = {});
	void Add(const FTransform& At, TConstArrayView<float> Custom = {}) { Add(At, At, Custom); }
	void End();
	int32 Num() const { return Now.Num() + (KeptIn == Thinks.Count ? Kept.Num() : 0); }

	static inline FPoolThinks Thinks;

	static UInstancedStaticMeshComponent* Make(AActor* Owner, UStaticMesh* Mesh, int32 CustomFloats, bool bShadow);

private:
	TArray<FTransform> Now, Before, Kept, KeptWas;
	TArray<float> Data, KeptData;
	uint32 KeptIn = 0;
	bool bEnded = true;
	int32 Shown = 0;
};
