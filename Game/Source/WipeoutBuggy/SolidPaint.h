#pragma once

#include "CoreMinimal.h"

class UInstancedStaticMeshComponent;
struct FViewCull;

/** Keep a whole draw masked if even one instance needs the lens cut or its own fade. */
struct FSolidPaint
{
	static inline bool bCrowd = false, bWeapons = false, bPuffs = false;

	void Update(UInstancedStaticMeshComponent& Mesh, TConstArrayView<FTransform> Where, TConstArrayView<float> Data, const FViewCull& View);
	bool IsActive() const { return State.IsValid(); }

private:
	struct FState;
	TSharedPtr<FState> State;
};
