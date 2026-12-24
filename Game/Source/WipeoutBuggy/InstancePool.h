#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"

class UPooledMeshComponent;

/** Fills an instanced mesh from scratch every frame. Slots are kept and hidden rather than removed, which is far cheaper. */
struct FInstancePool
{
	UInstancedStaticMeshComponent* Mesh = nullptr;

	void Begin()
	{
		Now.Reset();
		Data.Reset();
		MinP = FVector(BIG_NUMBER);
		MaxP = FVector(-BIG_NUMBER);
		MaxScale = 0.0;
	}
	/** Before is where the same thing was last frame, so fast movers blur and sharpen correctly. */
	void Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom = {});
	void Add(const FTransform& At, TConstArrayView<float> Custom = {});
	void End();
	int32 Num() const { return Now.Num(); }
	/** True when empty and already settled into its desired visibility state so sparse lists can skip polling it. */
	bool IsDormant() const;

	/**
	 * Unreal sends moved instances to the graphics card by itself. Asking it to mark the drawing data as changed on top throws the whole
	 * group away and makes a new one, every frame. This brings that back, only to compare (F1, "What costs speed").
	 */
	static inline bool bRebuild = false;
	/** O(1) tight bounds, editor Modify() skip, and unchanged small static pool upload skip (F1, "What costs speed"). */
	static inline bool bFastBounds = true;

	static UInstancedStaticMeshComponent* Make(AActor* Owner, UStaticMesh* StaticMesh, int32 CustomFloats, bool bShadow, bool bPrevTransforms = true, int32 InitialCapacity = 1);

private:
	void SyncMesh();
	FORCEINLINE void TrackBounds(const FTransform& At)
	{
		const FVector Loc = At.GetLocation();
		MinP = MinP.ComponentMin(Loc);
		MaxP = MaxP.ComponentMax(Loc);
		const FVector AbsScale = At.GetScale3D().GetAbs();
		const double BigScale = FMath::Max3(AbsScale.X, AbsScale.Y, AbsScale.Z);
		if (BigScale > MaxScale) MaxScale = BigScale;
	}

	TArray<FTransform> Now, Before, LastNow, LastBefore;
	TArray<float> Data, LastData;
	FVector MinP = FVector(BIG_NUMBER), MaxP = FVector(-BIG_NUMBER);
	double MaxScale = 0.0;
	UInstancedStaticMeshComponent* CachedMesh = nullptr;
	UPooledMeshComponent* CachedPooled = nullptr;
	int32 Shown = 0;
	int32 IdleFrames = 30;
	bool bTrackPrev = true;
	bool bHasLast = false;
};
