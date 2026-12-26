#include "PooledMesh.h"
#include "Engine/StaticMesh.h"
#include "InstancePool.h"
#include "Materials/Material.h"
#include "UObject/Package.h"

bool UPooledMeshComponent::SetStaticMesh(UStaticMesh* Model)
{
	const bool bChanged = GetStaticMesh() != Model;
	if (!Super::SetStaticMesh(Model)) return false;
	if (!bChanged || NumCustomDataFloats != 9 || !Model) return true;

	// A full import (including map-specific clothes) may already have baked the far paint
	// into this mesh. Start masked either way, including when F1 changes clothes in place.
	EmptyOverrideMaterials();
	for (int32 Slot = 0; Slot < GetNumMaterials(); ++Slot)
	{
		UMaterialInterface* Far = Model->GetMaterial(Slot);
		if (!Far || Far->GetBaseMaterial()->GetFName() != "M_CrowdFar") continue;
		FString Path = Far->GetPackage()->GetName();
		if (!Path.RemoveFromEnd(TEXT("_Far"))) continue;
		UMaterialInterface* Near = LoadObject<UMaterialInterface>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (Near && Near->GetBlendMode() == BLEND_Masked) SetMaterial(Slot, Near);
		else UE_LOG(LogTemp, Warning, TEXT("Missing masked outfit %s"), *Path);
	}
	return true;
}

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
