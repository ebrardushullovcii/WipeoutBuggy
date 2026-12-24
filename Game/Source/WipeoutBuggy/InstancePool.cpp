#include "InstancePool.h"
#include "Engine/StaticMesh.h"
#include "SpeedSwitches.h"
#include "ViewCull.h"

UInstancedStaticMeshComponent* FInstancePool::Make(AActor* Owner, UStaticMesh* StaticMesh, int32 CustomFloats, bool bShadow)
{
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(Owner);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(StaticMesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	C->SetCastShadow(bShadow);
	C->bReceivesDecals = false;
	C->bAffectDynamicIndirectLighting = false;
	C->bAffectDistanceFieldLighting = false;
	C->SetHasPerInstancePrevTransforms(true);
	C->NumCustomDataFloats = CustomFloats;
	C->SetUsingAbsoluteLocation(true);
	C->SetUsingAbsoluteRotation(true);
	C->SetUsingAbsoluteScale(true);
	C->SetupAttachment(Owner->GetRootComponent());
	C->RegisterComponent();
	return C;
}

void FInstancePool::Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom)
{
	if (!Mesh) return;
	const int32 i = Now.Add(At);
	if (Before.Num() <= i) Before.SetNum(i + 1);
	Before[i] = Was;
	const int32 N = Mesh->NumCustomDataFloats;
	const int32 First = Data.AddZeroed(N);
	for (int32 k = 0; k < FMath::Min(N, Custom.Num()); ++k) Data[First + k] = Custom[k];
}

void FInstancePool::End()
{
	if (!Mesh) return;
	const int32 Used = Now.Num();
	if (Used > 0)
	{
		IdleFrames = 0;
		if (!Mesh->IsVisible()) Mesh->SetVisibility(true);
	}
	else if (FViewCull::bHideEmptyPools)
	{
		if (IdleFrames < 30) ++IdleFrames;
		else if (Mesh->IsVisible()) Mesh->SetVisibility(false);
	}
	else if (!Mesh->IsVisible())
	{
		Mesh->SetVisibility(true);
	}

	const int32 Have = Mesh->GetInstanceCount();
	static const FTransform Hidden(FQuat::Identity, FVector(0, 0, -100000), FVector(0.0001));
	if (Used > Have)
	{
		TArray<FTransform> More;
		More.Init(Hidden, FMath::Max3(Used - Have, 32, Have / 2)); // the list gets rebuilt every time it grows, so big ones grow in bigger steps
		Mesh->AddInstances(More, false, true, false);
	}
	const int32 Touch = FMath::Max(Used, Shown);
	if (Touch == 0) return;
	while (Now.Num() < Touch) Now.Add(Hidden);
	Before.SetNum(Touch);
	for (int32 i = Used; i < Touch; ++i) Before[i] = Hidden;
	const int32 N = Mesh->NumCustomDataFloats;
	if (N > 0 && Used > 0) Mesh->SetCustomData(0, Used - 1, Data, false);
	const bool bMarkDirty = bRebuild && !FSpeedLab::bNoProxyRebuild;
	Mesh->BatchUpdateInstancesTransforms(0, Now, Before, true, bMarkDirty, true);
	FSpeedLab::CurInstancesUploaded += Touch;
	if (bMarkDirty) ++FSpeedLab::CurProxiesRebuilt;
	Shown = Used;
}
