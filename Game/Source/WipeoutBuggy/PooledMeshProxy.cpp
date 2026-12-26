#include "PooledMesh.h"
#include "Engine/InstancedStaticMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "MeshBatch.h"
#include "PSOPrecacheComponent.h"

/**
 * The card picks the lighter versions of a model by the length of the same box it hides it with. With a box for all moves, twice as long,
 * every model would only get lighter at twice the distance. So the sizes at which the card changes versions grow with the box.
 *
 * Only what goes to the card changes. Unreal's own choice, of which versions a pool needs at all, keeps the box at rest.
 */
class FPooledMeshProxy final : public FInstancedStaticMeshSceneProxy
{
public:
	FPooledMeshProxy(UInstancedStaticMeshComponent* Pool, ERHIFeatureLevel::Type Level, float InLonger) : FInstancedStaticMeshSceneProxy(Pool, Level), Longer(InLonger) {}

	virtual bool GetMeshElement(int32 LODIndex, int32 BatchIndex, int32 ElementIndex, uint8 InDepthPriorityGroup, bool bUseSelectionOutline, bool bAllowPreCulledIndices, FMeshBatch& OutMeshBatch) const override
	{
		return FInstancedStaticMeshSceneProxy::GetMeshElement(LODIndex, BatchIndex, ElementIndex, InDepthPriorityGroup, bUseSelectionOutline, bAllowPreCulledIndices, OutMeshBatch) && Grow(OutMeshBatch);
	}
	virtual bool GetShadowMeshElement(int32 LODIndex, int32 BatchIndex, uint8 InDepthPriorityGroup, FMeshBatch& OutMeshBatch, bool bDitheredLODTransition) const override
	{
		return FInstancedStaticMeshSceneProxy::GetShadowMeshElement(LODIndex, BatchIndex, InDepthPriorityGroup, OutMeshBatch, bDitheredLODTransition) && Grow(OutMeshBatch);
	}
	virtual bool GetWireframeMeshElement(int32 LODIndex, int32 BatchIndex, const FMaterialRenderProxy* WireframeRenderProxy, uint8 InDepthPriorityGroup, bool bAllowPreCulledIndices, FMeshBatch& OutMeshBatch) const override
	{
		return FInstancedStaticMeshSceneProxy::GetWireframeMeshElement(LODIndex, BatchIndex, WireframeRenderProxy, InDepthPriorityGroup, bAllowPreCulledIndices, OutMeshBatch) && Grow(OutMeshBatch);
	}

private:
	bool Grow(FMeshBatch& Batch) const
	{
		// Unreal packs these sizes and stops at 8. Two neighbouring versions share the same number, so they still meet without a gap there.
		Batch.Elements[0].MinScreenSize *= Longer;
		Batch.Elements[0].MaxScreenSize *= Longer;
		return true;
	}

	/** How many times as long as at rest the box is. */
	float Longer = 1.f;
};

FPrimitiveSceneProxy* UPooledMeshComponent::CreateStaticMeshSceneProxy(Nanite::FMaterialAudit& NaniteMaterials, bool bCreateNanite)
{
	const UWorld* World = GetWorld();
	const FBoxSphereBounds* Moving = !bCreateNanite && World && GetUsedMaterialPropertyDesc(GetFeatureLevelShaderPlatform(World->GetFeatureLevel())).bAnyMaterialHasWorldPositionOffset ? FindBox() : nullptr;
	const double Rest = Moving ? GetStaticMesh()->GetBounds().BoxExtent.Length() : 0.;
	if (Rest <= 0.) return Super::CreateStaticMeshSceneProxy(NaniteMaterials, bCreateNanite);

	// From here on the same as Unreal's own, with our proxy
	if (CheckPSOPrecachingAndBoostPriority() && GetPSOPrecacheProxyCreationStrategy() == EPSOPrecacheProxyCreationStrategy::DelayUntilPSOPrecached) return nullptr;
	GetOrCreateInstanceDataSceneProxy();
	return ::new FPooledMeshProxy(this, World->GetFeatureLevel(), float(Moving->BoxExtent.Length() / Rest));
}
