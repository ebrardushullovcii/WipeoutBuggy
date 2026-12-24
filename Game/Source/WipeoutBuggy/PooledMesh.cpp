#include "PooledMesh.h"
#include "Engine/StaticMesh.h"
#include "InstancePool.h"

void UPooledMeshComponent::SetPooledBounds(const FVector& MinPos, const FVector& MaxPos, double MaxScale, int32 ActiveCount)
{
	bUsePooledBounds = true;
	if (ActiveCount <= 0)
	{
		PooledBounds = FBoxSphereBounds(FVector(0.0, 0.0, -100000.0), FVector::ZeroVector, 0.0f);
		return;
	}
	const UStaticMesh* StaticMeshAsset = GetStaticMesh();
	const double MeshReach = StaticMeshAsset
		? (StaticMeshAsset->GetBounds().Origin.Size() + StaticMeshAsset->GetBounds().SphereRadius)
		: 100.0;
	const double Pad = MeshReach * FMath::Max(MaxScale, 0.01) * FMath::Max((double)BoundsScale, 1.0);
	const FVector PadVec(Pad);
	PooledBounds = FBoxSphereBounds(FBox(MinPos - PadVec, MaxPos + PadVec));
}

FBoxSphereBounds UPooledMeshComponent::CalcBounds(const FTransform& BoundTransform) const
{
	if (bUsePooledBounds && FInstancePool::bFastBounds)
	{
		if (BoundTransform.Equals(FTransform::Identity, 1e-4)) return PooledBounds;
		return PooledBounds.TransformBy(BoundTransform);
	}
	return Super::CalcBounds(BoundTransform);
}

#if WITH_EDITOR
bool UPooledMeshComponent::Modify(bool bAlwaysMarkDirty)
{
	if (FInstancePool::bFastBounds) return false;
	return Super::Modify(bAlwaysMarkDirty);
}
#endif
