#include "PlantDraw.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/Material.h"
#include "StaticMeshResources.h"

namespace PlantDraw
{
	/** Lost its shadow to the switch in F1 and gets it back from there. */
	const FName Shades("PlantShades");
	/** Every group the map came with has a number, and its blocks know it, so they can be put together again. The second one holds how wide the blocks are, in metres. */
	const FName Group("PlantGroup"), Wide("PlantWide");

	/** The number of a tag, or below zero without it. */
	static int32 Read(const UInstancedStaticMeshComponent& C, FName Tag)
	{
		for (const FName& T : C.ComponentTags) if (T.GetComparisonIndex() == Tag.GetComparisonIndex()) return T.GetNumber();
		return INDEX_NONE;
	}

	/** Only plants have lighter versions for the distance, see AArtInstances::AddBatch. */
	static bool IsPlant(const UInstancedStaticMeshComponent* C) { return C && C->GetStaticMesh() && C->GetStaticMesh()->GetNumLODs() > 1; }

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
		for (int32 L = 0; L < Data->LODResources.Num(); ++L)
			for (const FStaticMeshSection& S : Data->LODResources[L].Sections)
			{
				if (L == 0) { Near.Add(S.MaterialIndex); continue; }
				if (Near.Contains(S.MaterialIndex)) continue;
				const UMaterialInterface* Now = C.GetMaterial(S.MaterialIndex);
				if (Now && Now->GetMaterial() == (bSolid ? Tree : Plant)) C.SetMaterial(S.MaterialIndex, bSolid ? Plant : Tree);
			}
	}

	/** Some of these plants in a component of their own, of this kind. */
	static UInstancedStaticMeshComponent* Copy(AArtInstances& Home, const UInstancedStaticMeshComponent& Old, UClass* Kind, const TArray<FTransform>& Where)
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(&Home, Kind, MakeUniqueObjectName(&Home, Kind, Old.GetStaticMesh()->GetFName()));
		C->ShadowCacheInvalidationBehavior = Old.ShadowCacheInvalidationBehavior;
		C->SetWorldPositionOffsetDisableDistance(Old.WorldPositionOffsetDisableDistance);
		C->SetMobility(Old.Mobility);
		C->SetStaticMesh(Old.GetStaticMesh());
		for (int32 i = 0; i < Old.OverrideMaterials.Num(); ++i) if (Old.OverrideMaterials[i]) C->SetMaterial(i, Old.OverrideMaterials[i]);
		C->BodyInstance.CopyBodyInstancePropertiesFrom(&Old.BodyInstance);
		C->SetCanEverAffectNavigation(Old.CanEverAffectNavigation());
		C->SetGenerateOverlapEvents(Old.GetGenerateOverlapEvents());
		C->SetCastShadow(Old.CastShadow);
		C->bReceivesDecals = Old.bReceivesDecals;
		C->bAffectDynamicIndirectLighting = Old.bAffectDynamicIndirectLighting;
		C->bAffectDistanceFieldLighting = Old.bAffectDistanceFieldLighting;
		C->SetCullDistances(Old.InstanceStartCullDistance, Old.InstanceEndCullDistance);
		C->SetVisibleFlag(Old.GetVisibleFlag());
		C->ComponentTags = Old.ComponentTags;
		C->SetupAttachment(Home.GetRootComponent());
		C->SetRelativeTransform(Old.GetRelativeTransform());
		Home.AddInstanceComponent(C);
		C->AddInstances(Where, false, false);
		C->RegisterComponent();
		return C;
	}

	/** Puts every group into the wanted kind of component, whole or in blocks. */
	static void Sort(AArtInstances& Home, UClass* Kind, int32 Side)
	{
		TMap<int32, TArray<UInstancedStaticMeshComponent*>> Groups;
		int32 Next = 1;
		for (UInstancedStaticMeshComponent* C : Of(Home)) Next = FMath::Max(Next, Read(*C, Group) + 1);
		for (UInstancedStaticMeshComponent* C : Of(Home))
		{
			if (Read(*C, Group) < 0) C->ComponentTags.Add(FName(Group, Next++));
			Groups.FindOrAdd(Read(*C, Group)).Add(C);
		}
		for (auto& [Id, Parts] : Groups)
		{
			const int32 Was = FMath::Max(Read(*Parts[0], Wide), 0);
			if (Parts[0]->GetClass() == Kind && Was == Side) continue;
			TMap<FIntPoint, TArray<FTransform>> Blocks;
			for (const UInstancedStaticMeshComponent* C : Parts)
				for (int32 i = 0; i < C->GetInstanceCount(); ++i)
				{
					FTransform T;
					C->GetInstanceTransform(i, T, false);
					const FVector At = T.GetLocation() / (FMath::Max(Side, 1) * 100.);
					Blocks.FindOrAdd(Side ? FIntPoint(FMath::FloorToInt(At.X), FMath::FloorToInt(At.Y)) : FIntPoint::ZeroValue).Add(T);
				}
			for (const auto& [Key, Where] : Blocks)
			{
				UInstancedStaticMeshComponent* C = Copy(Home, *Parts[0], Kind, Where);
				C->ComponentTags.RemoveAll([](const FName& T) { return T.GetComparisonIndex() == Wide.GetComparisonIndex(); });
				if (Side) C->ComponentTags.Add(FName(Wide, Side));
			}
			for (UInstancedStaticMeshComponent* C : Parts) C->DestroyComponent();
		}
	}

	static void Set(AArtInstances& Home)
	{
		Sort(Home, FPlantDraw::bQuick ? UInstancedStaticMeshComponent::StaticClass() : UHierarchicalInstancedStaticMeshComponent::StaticClass(), FPlantDraw::bQuick ? FMath::Max(FMath::RoundToInt(FPlantDraw::Block), 0) : 0);
		for (UInstancedStaticMeshComponent* C : Of(Home))
		{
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
