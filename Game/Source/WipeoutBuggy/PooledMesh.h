#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "PooledMesh.generated.h"

/**
 * Instanced mesh used by dynamic per-frame pools.
 * Computes tight world bounds in O(1) from tracked active instances instead of scanning all
 * (including hidden) instance matrices inside Super::CalcBounds, and skips editor Modify() overhead.
 */
UCLASS()
class UPooledMeshComponent : public UInstancedStaticMeshComponent
{
	GENERATED_BODY()

public:
	virtual bool SetStaticMesh(UStaticMesh* Model) override;
	void SetPooledBounds(const FVector& MinPos, const FVector& MaxPos, double MaxScale, int32 ActiveCount);
	/** For somebody who fills it by hand and not through a pool, like the corn's blocks: the engine measures it again, as before. */
	void MeasureItself() { bUsePooledBounds = false; }
	void SetTracksPrevTransforms(bool bInTrack) { bTrackPrev = bInTrack; }
	bool TracksPrevTransforms() const { return bTrackPrev; }
	virtual FBoxSphereBounds CalcBounds(const FTransform& BoundTransform) const override;
#if WITH_EDITOR
	virtual bool Modify(bool bAlwaysMarkDirty = true) override;
#endif

private:
	FBoxSphereBounds PooledBounds = FBoxSphereBounds(FVector(0.0, 0.0, -100000.0), FVector::ZeroVector, 0.0f);
	bool bUsePooledBounds = false;
	bool bTrackPrev = true;
};
