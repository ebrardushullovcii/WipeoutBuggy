#include "InstancePool.h"
#include "Engine/StaticMesh.h"

UInstancedStaticMeshComponent* FInstancePool::Make(AActor* Owner, UStaticMesh* StaticMesh, int32 CustomFloats, bool bShadow)
{
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(Owner);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(StaticMesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	C->SetCastShadow(bShadow);
	C->SetHasPerInstancePrevTransforms(true);
	C->NumCustomDataFloats = CustomFloats;
	C->SetUsingAbsoluteLocation(true);
	C->SetUsingAbsoluteRotation(true);
	C->SetUsingAbsoluteScale(true);
	C->SetupAttachment(Owner->GetRootComponent());
	C->RegisterComponent();
	return C;
}

void FInstancePool::Begin()
{
	Now.Reset(); Data.Reset();
	if (!bEnded) KeptIn = 0; // they came too early to be seen, like before
}

void FInstancePool::Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom)
{
	if (!Mesh) return;
	if (Thinks.bNow)
	{
		if (KeptIn != Thinks.Count) { Kept.Reset(); KeptWas.Reset(); KeptData.Reset(); KeptIn = Thinks.Count; }
		bEnded = false;
		Kept.Add(At); KeptWas.Add(Was);
		const int32 Start = KeptData.AddZeroed(Mesh->NumCustomDataFloats);
		for (int32 k = 0; k < FMath::Min(Mesh->NumCustomDataFloats, Custom.Num()); ++k) KeptData[Start + k] = Custom[k];
		return;
	}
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
	bEnded = true;
	if (Thinks.bShown && KeptIn == Thinks.Count)
	{
		const TGuardValue<bool> Really(Thinks.bNow, false);
		for (int32 i = 0; i < Kept.Num(); ++i)
		{
			FVector Way = Kept[i].GetLocation() - KeptWas[i].GetLocation();
			Way = Thinks.Long > 0.f && Way.SizeSquared() < FMath::Square(400.) ? Way / Thinks.Long : FVector::ZeroVector;
			FTransform At = Kept[i], Was = Kept[i];
			At.AddToTranslation(Way * Thinks.Since); Was.AddToTranslation(Way * Thinks.Before);
			Add(At, Was, MakeArrayView(KeptData.GetData() + i * Mesh->NumCustomDataFloats, Mesh->NumCustomDataFloats));
		}
	}
	const int32 Used = Now.Num();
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
	Mesh->BatchUpdateInstancesTransforms(0, Now, Before, true, true, true);
	Shown = Used;
}
