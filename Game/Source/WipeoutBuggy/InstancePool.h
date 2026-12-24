#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"

/** Fills an instanced mesh from scratch every frame. Slots are kept and hidden rather than removed, which is far cheaper. */
struct FInstancePool
{
	UInstancedStaticMeshComponent* Mesh = nullptr;

	void Begin() { Now.Reset(); Data.Reset(); }
	/** Before is where the same thing was last frame, so fast movers blur and sharpen correctly. */
	void Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom = {});
	void Add(const FTransform& At, TConstArrayView<float> Custom = {}) { Add(At, At, Custom); }
	void End();
	int32 Num() const { return Now.Num(); }

	/**
	 * Unreal sends moved instances to the graphics card by itself. Asking it to mark the drawing data as changed on top throws the whole
	 * group away and makes a new one, every frame. This brings that back, only to compare (F1, "What costs speed").
	 */
	static inline bool bRebuild = false;

	static UInstancedStaticMeshComponent* Make(AActor* Owner, UStaticMesh* Mesh, int32 CustomFloats, bool bShadow);

private:
	TArray<FTransform> Now, Before;
	TArray<float> Data;
	int32 Shown = 0;
	int32 IdleFrames = 30;
};
