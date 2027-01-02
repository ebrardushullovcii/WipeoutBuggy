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
	using Super::BuildComponentInstanceData;
	virtual bool SetStaticMesh(UStaticMesh* Model) override;
	void SetPooledBounds(const FVector& MinPos, const FVector& MaxPos, double MaxScale, int32 ActiveCount);
	/** For somebody who fills it by hand and not through a pool, like the corn's blocks: the engine measures it again, as before. */
	void MeasureItself() { bUsePooledBounds = false; }
	void SetTracksPrevTransforms(bool bInTrack) { bTrackPrev = bInTrack; }
	bool TracksPrevTransforms() const { return bTrackPrev; }
	/** Caller's requested prev-transform preference, independent of phone FXAA suppression so TAA/F1 toggles restore cleanly. */
	void SetWantsPrevTransforms(bool bInWant) { bWantPrev = bInWant; }
	bool WantsPrevTransforms() const { return bWantPrev; }
	virtual FBoxSphereBounds CalcBounds(const FTransform& BoundTransform) const override;
	/** Gives the graphics card a box that holds all of the model's moves, see MoveBoxes.h. */
	virtual void BuildComponentInstanceData(EShaderPlatform InShaderPlatform, FInstanceUpdateComponentDesc& OutData) override;
	/** Keeps the card's choice of a lighter version where it was before the box grew, see PooledMeshProxy.cpp. */
	virtual FPrimitiveSceneProxy* CreateStaticMeshSceneProxy(Nanite::FMaterialAudit& NaniteMaterials, bool bCreateNanite) override;
	void ForgetBox() { BoxOf = nullptr; MovingReach = 0.; }
#if WITH_EDITOR
	virtual bool Modify(bool bAlwaysMarkDirty = true) override;
#endif

private:
	/** The box for all of the model's moves, or null when that is switched off. */
	const FBoxSphereBounds* FindBox();
	/** The engine asks for the box whenever something in the pool moves, so the last answer is kept. */
	FBoxSphereBounds MovingBox = FBoxSphereBounds(ForceInit);
	TWeakObjectPtr<const UStaticMesh> BoxOf;
	double MovingReach = 0.;
	FBoxSphereBounds PooledBounds = FBoxSphereBounds(FVector(0.0, 0.0, -100000.0), FVector::ZeroVector, 0.0f);
	bool bUsePooledBounds = false;
	bool bTrackPrev = true;
	bool bWantPrev = true;
};
