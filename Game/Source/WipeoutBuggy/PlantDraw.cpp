#include "PlantDraw.h"
#include "TreeFade.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/Material.h"
#include "OnePaint.h"
#include "StaticMeshResources.h"

namespace PlantDraw
{
	/** Lost its shadow to the switch in F1 and gets it back from there. */
	const FName Shades("PlantShades");

	static bool IsPlant(const UInstancedStaticMeshComponent* C) { return FPlantDraw::IsPlant(C); }

	static TArray<UInstancedStaticMeshComponent*> Of(AArtInstances& Home)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(&Home);
		return TArray<UInstancedStaticMeshComponent*>(All.FilterByPredicate(&IsPlant));
	}

	/** Trees dissolve right in front of the camera, which makes them see-through and slow to draw at any distance. Their lighter versions never get that close, so they take the solid look that is the same otherwise. */
	static void SolidFarAway(UInstancedStaticMeshComponent& C, bool bSolid)
	{
		static const FSoftObjectPath TreePath(TEXT("/Game/Art/Materials/M_Plant_Tree.M_Plant_Tree")), PlantPath(TEXT("/Game/Art/Materials/M_Plant.M_Plant"));
		UMaterialInterface* Tree = Cast<UMaterialInterface>(TreePath.TryLoad());
		UMaterialInterface* Plant = Cast<UMaterialInterface>(PlantPath.TryLoad());
		const FStaticMeshRenderData* Data = C.GetStaticMesh()->GetRenderData();
		if (!Tree || !Plant || !Data) return;
		TSet<int32> Near;
		static const int32 LastFading = FTreeFade::IsThere() ? 1 : 0;
		for (int32 L = 0; L < Data->LODResources.Num(); ++L)
			for (const FStaticMeshSection& S : Data->LODResources[L].Sections)
			{
				// Keep LOD0 and LOD1 on M_Plant_Tree so medium bushes between camera and car stay faded; far LOD2+ stays solid M_Plant.
				// Without the fading only LOD0 needs it, and solid is cheaper.
				if (L <= LastFading) { Near.Add(S.MaterialIndex); continue; }
				if (Near.Contains(S.MaterialIndex)) continue;
				const UMaterialInterface* Now = C.GetMaterial(S.MaterialIndex);
				if (Now && Now->GetMaterial() == (bSolid ? Tree : Plant)) C.SetMaterial(S.MaterialIndex, bSolid ? Plant : Tree);
			}
	}

	/** The same plants in the other kind of component. */
	static UInstancedStaticMeshComponent* Swap(AArtInstances& Home, UInstancedStaticMeshComponent& Old, UClass* Kind)
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(&Home, Kind, MakeUniqueObjectName(&Home, Kind, Old.GetStaticMesh()->GetFName()));
		C->ShadowCacheInvalidationBehavior = Old.ShadowCacheInvalidationBehavior;
		C->SetWorldPositionOffsetDisableDistance(Old.WorldPositionOffsetDisableDistance);
		C->SetMobility(Old.Mobility);
		C->SetStaticMesh(Old.GetStaticMesh());
		for (int32 i = 0; i < Old.OverrideMaterials.Num(); ++i) if (Old.OverrideMaterials[i]) C->SetMaterial(i, Old.OverrideMaterials[i]);
		C->BodyInstance.CopyBodyInstancePropertiesFrom(&Old.BodyInstance);
		if (Old.GetCollisionEnabled() == ECollisionEnabled::NoCollision) C->bDisableCollision = true;
		C->SetCanEverAffectNavigation(false);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(Old.CastShadow);
		C->bReceivesDecals = Old.bReceivesDecals;
		C->bAffectDynamicIndirectLighting = Old.bAffectDynamicIndirectLighting;
		C->bAffectDistanceFieldLighting = Old.bAffectDistanceFieldLighting;
		C->SetCullDistances(Old.InstanceStartCullDistance, Old.InstanceEndCullDistance);
		C->SetVisibleFlag(Old.GetVisibleFlag());
		C->ComponentTags = Old.ComponentTags;
		C->SetupAttachment(Home.GetRootComponent());
		C->SetRelativeTransform(Old.GetRelativeTransform());
		TArray<FTransform> Where;
		Where.SetNum(Old.GetInstanceCount());
		for (int32 i = 0; i < Where.Num(); ++i) Old.GetInstanceTransform(i, Where[i], false);
		Home.Swapped(&Old, C);
		FOnePaint::Swapped(&Old, C);
		Old.DestroyComponent();
		Home.AddInstanceComponent(C);
		C->AddInstances(Where, false, false);
		C->RegisterComponent();
		return C;
	}

	static void Set(AArtInstances& Home)
	{
		UClass* Kind = FPlantDraw::bQuick ? UInstancedStaticMeshComponent::StaticClass() : UHierarchicalInstancedStaticMeshComponent::StaticClass();
		for (UInstancedStaticMeshComponent* C : Of(Home))
		{
			if (C->GetClass() != Kind) C = Swap(Home, *C, Kind);
			SolidFarAway(*C, FPlantDraw::bQuick);
			// The plain kind measures a plant by the corners of its box and the other one by its ball. With this both change at the same distance.
			const FBoxSphereBounds Size = C->GetStaticMesh()->GetBounds();
			const float Same = FPlantDraw::bQuick ? float(Size.SphereRadius / FMath::Max(Size.BoxExtent.Length(), 1.)) : 1.f;
			C->SetLODDistanceScale(Same * FPlantDraw::Detail);
			if (!FPlantDraw::bShadows && C->CastShadow) { C->ComponentTags.Add(Shades); C->SetCastShadow(false); }
			else if (FPlantDraw::bShadows && C->ComponentTags.Remove(Shades)) C->SetCastShadow(true);
		}
	}
}

bool FPlantDraw::IsPlant(const UInstancedStaticMeshComponent* Group)
{
	const UStaticMesh* Mesh = Group ? Group->GetStaticMesh() : nullptr;
	if (!Mesh) return false;
	if (Mesh->GetNumLODs() > 1) return true;
	// One paint's twin of a plant: the same path under /Game/Art/One.
	const FString Path = Mesh->GetPathName();
	return Path.StartsWith(TEXT("/Game/Art/One/")) && Path.Contains(TEXT("/Plants/"));
}

void FPlantDraw::Start(AArtInstances& Home) { PlantDraw::Set(Home); }

void FPlantDraw::Apply(UWorld* World)
{
	if (World) for (TActorIterator<AArtInstances> It(World); It; ++It) { PlantDraw::Set(**It); It->SetWind(It->Wind); }
}

FIntPoint FPlantDraw::Count(const UWorld* World)
{
	FIntPoint N(0, 0);
	if (World) for (TActorIterator<AArtInstances> It(World); It; ++It)
		for (const UInstancedStaticMeshComponent* C : PlantDraw::Of(**It)) { N.X += C->GetInstanceCount(); ++N.Y; }
	return N;
}
