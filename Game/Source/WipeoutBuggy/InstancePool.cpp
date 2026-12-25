#include "InstancePool.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "LightShapes.h"
#include "Misc/App.h"
#include "Materials/MaterialInterface.h"
#include "PooledMesh.h"
#include "SpeedSwitches.h"
#include "UObject/UObjectIterator.h"
#include "ViewCull.h"

namespace
{
	/** The merged towers, the joined ones and Unreal's own shapes choose their versions elsewhere. */
	int32 OnlyModelOf(const UStaticMesh* Model)
	{
		if (FInstancePool::OnlyModel == 0 || !Model || Model->GetNumLODs() < 2) return 0;
		const FString Path = Model->GetPathName();
		return Path.StartsWith(TEXT("/Game/Art/Props/")) || Path.StartsWith(TEXT("/Game/Art/Crowd/")) || Path.StartsWith(TEXT("/Game/Art/Items/")) ? FMath::Min(FInstancePool::OnlyModel, Model->GetNumLODs()) : 0;
	}
}

void FInstancePool::SetOnlyModel(int32 Which)
{
	if (OnlyModel == Which) return;
	for (TObjectIterator<UPooledMeshComponent> It; It; ++It)
	{
		const UStaticMesh* Model = It->GetWorld() && It->GetWorld()->IsGameWorld() ? It->GetStaticMesh() : nullptr;
		const int32 Was = OnlyModelOf(Model);
		TGuardValue<int32> Next(OnlyModel, Which);
		if (const int32 Is = OnlyModelOf(Model); Is != Was) It->SetForcedLodModel(Is);
	}
	OnlyModel = Which;
}

UInstancedStaticMeshComponent* FInstancePool::Make(AActor* Owner, UStaticMesh* StaticMesh, int32 CustomFloats, bool bShadow, bool bPrevTransforms, int32 InitialCapacity, UMaterialInterface* OverrideMaterial)
{
	UPooledMeshComponent* C = NewObject<UPooledMeshComponent>(Owner, NAME_None, RF_Transient);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(FLightShapes::For(StaticMesh));
	if (OverrideMaterial) C->SetMaterial(0, OverrideMaterial);
	C->bDisableCollision = true;
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	C->SetCastShadow(bShadow);
	C->bReceivesDecals = false;
	C->bAffectDynamicIndirectLighting = false;
	C->bAffectDistanceFieldLighting = false;
	C->SetHasPerInstancePrevTransforms(bPrevTransforms);
	C->SetTracksPrevTransforms(bPrevTransforms);
	C->NumCustomDataFloats = CustomFloats;
	C->SetUsingAbsoluteLocation(true);
	C->SetUsingAbsoluteRotation(true);
	C->SetUsingAbsoluteScale(true);
	// Pre-seed hidden instances before RegisterComponent so UE creates the scene proxy,
	// allocates buffers up front, and precaches PSOs at startup instead of stalling mid-round.
	static const FTransform Hidden(FQuat::Identity, FVector(0, 0, -100000), FVector(0.0001));
	const int32 SeedCount = FMath::Max(InitialCapacity, 1);
	if (SeedCount == 1)
	{
		C->AddInstance(Hidden, false);
	}
	else
	{
		TArray<FTransform> Seed;
		Seed.Init(Hidden, SeedCount);
		C->AddInstances(Seed, false, false, false);
	}
	C->SetPooledBounds(FVector::ZeroVector, FVector::ZeroVector, 0.0, 0);
	C->ForcedLodModel = OnlyModelOf(StaticMesh);
	C->SetupAttachment(Owner->GetRootComponent());
	C->RegisterComponent();
	C->PrecachePSOs();
	if (bUnregEmpty)
	{
		C->SetVisibility(false);
		C->UnregisterComponent();
	}
	return C;
}

void FInstancePool::Begin()
{
	Now.Reset();
	Data.Reset();
	MinP = FVector(BIG_NUMBER);
	MaxP = FVector(-BIG_NUMBER);
	MaxScale = 0.0;
	if (!bEnded && Kept.Num() > KeptSeen) { Kept.SetNum(KeptSeen, EAllowShrinking::No); KeptData.SetNum(Mesh ? KeptSeen * Mesh->NumCustomDataFloats : 0, EAllowShrinking::No); } // they came too early to be seen, like before
}

void FInstancePool::SyncMesh()
{
	CachedMesh = Mesh;
	CachedPooled = Cast<UPooledMeshComponent>(Mesh);
	bTrackPrev = !CachedPooled || CachedPooled->TracksPrevTransforms();
	bHasLast = false;
	bHasProbe = false;
	ProbeIdx = 0;
}

void FInstancePool::EnablePrevTransforms()
{
	if (!Mesh) return;
	if (CachedMesh != Mesh) SyncMesh();
	if (bTrackPrev) return;
	bTrackPrev = true;
	if (CachedPooled) CachedPooled->SetTracksPrevTransforms(true);
	Mesh->SetHasPerInstancePrevTransforms(true);
	Mesh->MarkRenderStateDirty();
	bHasLast = false;
	bHasProbe = false;
}

void FInstancePool::DisablePrevTransforms()
{
	if (!Mesh) return;
	if (CachedMesh != Mesh) SyncMesh();
	if (!bTrackPrev && Mesh->PerInstancePrevTransform.IsEmpty()) return;
	bTrackPrev = false;
	if (CachedPooled) CachedPooled->SetTracksPrevTransforms(false);
	Mesh->SetHasPerInstancePrevTransforms(false);
	Mesh->PerInstancePrevTransform.Reset();
	Mesh->MarkRenderStateDirty();
	bHasLast = false;
	bHasProbe = false;
}

bool FInstancePool::IsDormant() const
{
	if (Shown > 0 || Num() > 0) return false;
	if (!Mesh) return true;
	if (FViewCull::bHideEmptyPools) return bUnregEmpty ? (!Mesh->IsRegistered() && !Mesh->IsVisible()) : !Mesh->IsVisible();
	return Mesh->IsRegistered() && Mesh->IsVisible();
}

int32 FInstancePool::StillKept() const
{
	int32 N = 0;
	for (const FKept& K : Kept) N += K.IsStill();
	return N;
}

void FInstancePool::Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom)
{
	if (!Mesh) return;
	if (ActiveList && !bInActiveList)
	{
		bInActiveList = true;
		ActiveList->Add(this);
	}
	if (Thinks.bNow)
	{
		bEnded = false;
		Kept.Add({ At, Was, Thinks.Turns[Thinks.Who].Count, Thinks.Who });
		const int32 KeptFloats = Mesh->NumCustomDataFloats;
		if (KeptFloats > 0)
		{
			const int32 Start = KeptData.AddZeroed(KeptFloats);
			const int32 CopyCount = FMath::Min(KeptFloats, Custom.Num());
			if (CopyCount > 0) FMemory::Memcpy(KeptData.GetData() + Start, Custom.GetData(), CopyCount * sizeof(float));
		}
		return;
	}
	if (CachedMesh != Mesh) SyncMesh();
	TrackBounds(At);
	const int32 Idx = Now.Add(At);
	if (bTrackPrev)
	{
		if (Before.Num() <= Idx) Before.SetNum(Idx + 1, EAllowShrinking::No);
		Before[Idx] = Was;
	}
	const int32 N = Mesh->NumCustomDataFloats;
	if (N > 0)
	{
		const int32 CopyCount = FMath::Min(N, Custom.Num());
		const int32 First = Data.AddUninitialized(N);
		if (CopyCount > 0) FMemory::Memcpy(Data.GetData() + First, Custom.GetData(), CopyCount * sizeof(float));
		if (CopyCount < N) FMemory::Memzero(Data.GetData() + First + CopyCount, (N - CopyCount) * sizeof(float));
	}
}

void FInstancePool::Add(const FTransform& At, TConstArrayView<float> Custom)
{
	if (!Mesh) return;
	if (ActiveList && !bInActiveList)
	{
		bInActiveList = true;
		ActiveList->Add(this);
	}
	if (Thinks.bNow) { Add(At, At, Custom); return; }
	if (CachedMesh != Mesh) SyncMesh();
	if (bTrackPrev) { Add(At, At, Custom); return; }
	TrackBounds(At);
	Now.Add(At);
	const int32 N = Mesh->NumCustomDataFloats;
	if (N > 0)
	{
		const int32 CopyCount = FMath::Min(N, Custom.Num());
		const int32 First = Data.AddUninitialized(N);
		if (CopyCount > 0) FMemory::Memcpy(Data.GetData() + First, Custom.GetData(), CopyCount * sizeof(float));
		if (CopyCount < N) FMemory::Memzero(Data.GetData() + First + CopyCount, (N - CopyCount) * sizeof(float));
	}
}

void FInstancePool::End()
{
	if (!Mesh) return;
	if (CachedMesh != Mesh) SyncMesh();
	bEnded = true;
	if (!Thinks.bShown) { Kept.Reset(); KeptData.Reset(); }
	int32 Stay = 0;
	bool bAnyGlided = false;
	{
		const TGuardValue<bool> Really(Thinks.bNow, false);
		const int32 NCustom = Mesh->NumCustomDataFloats;
		for (int32 i = 0; i < Kept.Num(); ++i)
		{
			if (!Kept[i].IsStill()) continue;
			if (Stay != i)
			{
				Kept[Stay] = Kept[i];
				if (NCustom > 0) FMemory::Memcpy(KeptData.GetData() + Stay * NCustom, KeptData.GetData() + i * NCustom, NCustom * sizeof(float));
			}
			const FKept& K = Kept[Stay];
			const FPoolThinks::FTurn& Turn = Thinks.Turns[K.Who];
			FVector Way = K.At.GetLocation() - K.Was.GetLocation();
			Way = Turn.Long > 0.f && Way.SizeSquared() < FMath::Square(400.) ? Way / Turn.Long : FVector::ZeroVector;
			if (!Way.IsNearlyZero(1e-4)) bAnyGlided = true;
			FTransform At = K.At, Was = K.At;
			At.AddToTranslation(Way * Turn.Since); Was.AddToTranslation(Way * Turn.Before);
			Add(At, Was, NCustom > 0 ? MakeArrayView(KeptData.GetData() + Stay * NCustom, NCustom) : TConstArrayView<float>());
			++Stay;
		}
		Kept.SetNum(Stay, EAllowShrinking::No); KeptData.SetNum(Stay * NCustom, EAllowShrinking::No);
	}
	KeptSeen = Stay;
	const bool bReplayedKept = Stay > 0;
	const int32 Used = Now.Num();
	if (Used > 0)
	{
		LastUsed = FApp::GetCurrentTime();
		if (!Mesh->IsRegistered() && Mesh->GetOwner() && !Mesh->GetOwner()->IsActorBeingDestroyed()) Mesh->RegisterComponent();
		if (!Mesh->IsVisible()) Mesh->SetVisibility(true);
	}
	else if (FViewCull::bHideEmptyPools)
	{
		if (FApp::GetCurrentTime() - LastUsed >= IdleSeconds)
		{
			if (Mesh->IsVisible()) Mesh->SetVisibility(false);
			if (bUnregEmpty && Mesh->IsRegistered()) Mesh->UnregisterComponent();
		}
	}
	else
	{
		if (!Mesh->IsRegistered() && Mesh->GetOwner() && !Mesh->GetOwner()->IsActorBeingDestroyed()) Mesh->RegisterComponent();
		if (!Mesh->IsVisible()) Mesh->SetVisibility(true);
	}

	const int32 Have = Mesh->GetInstanceCount();
	static const FTransform Hidden(FQuat::Identity, FVector(0, 0, -100000), FVector(0.0001));
	if (Used > Have)
	{
		TArray<FTransform> More;
		More.Init(Hidden, FMath::Max3(Used - Have, 32, Have / 2)); // the list gets rebuilt every time it grows, so big ones grow in bigger steps
		Mesh->AddInstances(More, false, false, false);
	}
	const int32 Touch = FMath::Max(Used, Shown);
	if (Touch == 0)
	{
		if (Kept.IsEmpty())
		{
			Now.Reset();
			Data.Reset();
			MinP = FVector(BIG_NUMBER);
			MaxP = FVector(-BIG_NUMBER);
			MaxScale = 0.0;
		}
		return;
	}

	// Skip redundant CPU + render-thread uploads for stationary pools whose transforms, prev transforms and custom data are identical to last frame.
	// With bPoolSleep, probe one rotating index in O(1) so moving pools pay ~5 ns and zero copies, while stationary pools up to 512 instances
	// (including non-gliding FightBeat replays) skip EndOfFrameUpdates / SceneCulling / GPUScene uploads completely.
	auto SameOneTransform = [](const FTransform& A, const FTransform& B)
	{
		return A.GetTranslation() == B.GetTranslation()
			&& A.GetRotation() == B.GetRotation()
			&& A.GetScale3D() == B.GetScale3D();
	};
	const int32 StaticCheckLimit = bPoolSleep ? 512 : 8;
	const bool bAllowStatic = bFastBounds && Used > 0 && Used <= StaticCheckLimit && (!bReplayedKept || (bPoolSleep && !bAnyGlided));
	bool bMightBeStatic = bAllowStatic && Used == Shown;
	if (bMightBeStatic && bPoolSleep)
	{
		if (!bHasProbe)
		{
			bMightBeStatic = false;
			bHasLast = false;
		}
		else
		{
			const int32 CheckIdx = FMath::Clamp(ProbeIdx, 0, Used - 1);
			if (!SameOneTransform(Now[CheckIdx], ProbeTransform))
			{
				bMightBeStatic = false;
				bHasLast = false;
			}
		}
	}
	if (bMightBeStatic && bHasLast && LastNow.Num() >= Used && (!bTrackPrev || LastBefore.Num() >= Used))
	{
		auto FirstDiffTransform = [&SameOneTransform](const TArray<FTransform>& A, const TArray<FTransform>& B, int32 Count) -> int32
		{
			for (int32 Idx = 0; Idx < Count; ++Idx)
				if (!SameOneTransform(A[Idx], B[Idx])) return Idx;
			return int32(INDEX_NONE);
		};
		const bool bSameData = Data.Num() == LastData.Num()
			&& (Data.IsEmpty() || FMemory::Memcmp(Data.GetData(), LastData.GetData(), Data.Num() * sizeof(float)) == 0);
		const int32 DiffNow = bSameData ? FirstDiffTransform(Now, LastNow, Used) : 0;
		const int32 DiffPrev = (DiffNow == INDEX_NONE && bTrackPrev) ? FirstDiffTransform(Before, LastBefore, Used) : INDEX_NONE;
		if (bSameData && DiffNow == INDEX_NONE && DiffPrev == INDEX_NONE)
		{
			return;
		}
		if (bPoolSleep && DiffNow != INDEX_NONE) ProbeIdx = DiffNow;
	}

	if (CachedPooled) CachedPooled->SetPooledBounds(MinP, MaxP, MaxScale, Used);
	while (Now.Num() < Touch) Now.Add(Hidden);
	const int32 N = Mesh->NumCustomDataFloats;
	if (N > 0 && Used > 0) Mesh->SetCustomData(0, Used - 1, Data, false);
	const bool bMarkDirty = bRebuild && !FSpeedLab::bNoProxyRebuild;
	if (bTrackPrev)
	{
		Before.SetNum(Touch, EAllowShrinking::No);
		for (int32 i = Used; i < Touch; ++i) Before[i] = Hidden;
		Mesh->BatchUpdateInstancesTransforms(0, Now, Before, !bFastBounds, bMarkDirty, true);
	}
	else
	{
		Mesh->BatchUpdateInstancesTransforms(0, Now, !bFastBounds, bMarkDirty, true);
	}
	FSpeedLab::CurInstancesUploaded += Touch;
	++FSpeedLab::CurPoolsChanged;
	if (bMarkDirty) ++FSpeedLab::CurProxiesRebuilt;

	if (bAllowStatic && (!bPoolSleep || bMightBeStatic))
	{
		LastNow.SetNumUninitialized(Used, EAllowShrinking::No);
		for (int32 Idx = 0; Idx < Used; ++Idx) LastNow[Idx] = Now[Idx];
		if (bTrackPrev)
		{
			LastBefore.SetNumUninitialized(Used, EAllowShrinking::No);
			for (int32 Idx = 0; Idx < Used; ++Idx) LastBefore[Idx] = Before[Idx];
		}
		LastData.SetNumUninitialized(Data.Num(), EAllowShrinking::No);
		if (Data.Num() > 0) FMemory::Memcpy(LastData.GetData(), Data.GetData(), Data.Num() * sizeof(float));
		bHasLast = true;
	}
	else
	{
		bHasLast = false;
	}
	if (bAllowStatic && bPoolSleep)
	{
		ProbeIdx = FMath::Clamp(ProbeIdx, 0, Used - 1);
		ProbeTransform = Now[ProbeIdx];
		bHasProbe = true;
	}
	else
	{
		bHasProbe = false;
	}
	Shown = Used;
}
