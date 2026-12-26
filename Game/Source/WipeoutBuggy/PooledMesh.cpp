#include "PooledMesh.h"
#include "Engine/StaticMesh.h"
#include "InstancePool.h"
#include "InstancedStaticMesh/ISMInstanceUpdateChangeSet.h"
#include "InstanceData/InstanceUpdateChangeSet.h"
#include "MoveBoxes.h"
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
	// Unreal's own check of the whole pool gets room for the furthest move too. BoundsScale was a guess at that.
	const double Pad = FMath::Max(MeshReach * FMath::Max((double)BoundsScale, 1.0), MovingReach) * FMath::Max(MaxScale, 0.01);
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

void UPooledMeshComponent::BuildComponentInstanceData(EShaderPlatform InShaderPlatform, FInstanceUpdateComponentDesc& OutData)
{
	Super::BuildComponentInstanceData(InShaderPlatform, OutData);
	if (!OutData.PrimitiveMaterialDesc.bAnyMaterialHasWorldPositionOffset) return;
	if (const FBoxSphereBounds* Moving = FindBox()) OutData.StaticMeshBounds = *Moving;
}

const FBoxSphereBounds* UPooledMeshComponent::FindBox()
{
	if (!FMoveBoxes::bOn || !GetStaticMesh()) return nullptr;
	if (const UStaticMesh* Model = GetStaticMesh(); BoxOf != Model)
	{
		MovingBox = FMoveBoxes::For(Model);
		BoxOf = Model;
		// The whole pool can be culled before the instance test. Keep the fallback there too.
		MovingReach = MovingBox.Origin.Size() + MovingBox.SphereRadius;
	}
	return &MovingBox;
}

#if WITH_EDITOR
bool UPooledMeshComponent::Modify(bool bAlwaysMarkDirty)
{
	if (FInstancePool::bFastBounds) return false;
	return Super::Modify(bAlwaysMarkDirty);
}
#endif
