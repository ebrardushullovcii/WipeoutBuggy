#include "InstancePool.h"
#include "PhoneCpu.h"
#include "PhonePace.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "LightShapes.h"
#include "Misc/App.h"
#include "Materials/MaterialInterface.h"
#include "PooledMesh.h"
#include "SpeedSwitches.h"
#include "UObject/UObjectIterator.h"
#include "ViewCull.h"
#include "WildMoving.h"

namespace
{
	/** The merged towers, the joined ones and Unreal's own shapes choose their versions elsewhere. */
	int32 OnlyModelOf(const UStaticMesh* Model)
	{
		if (FInstancePool::OnlyModel == 0 || !Model || Model->GetNumLODs() < 2) return 0;
		const FString Path = Model->GetPathName();
		return Path.StartsWith(TEXT("/Game/Art/Props/")) || Path.StartsWith(TEXT("/Game/Art/Crowd/")) || Path.StartsWith(TEXT("/Game/Art/Items/")) || Path.StartsWith(TEXT("/Game/Art/Pieces/")) ? FMath::Min(FInstancePool::OnlyModel, Model->GetNumLODs()) : 0;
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
	C->NumCustomDataFloats = CustomFloats;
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
	C->SetWantsPrevTransforms(bPrevTransforms);
	const bool bUsePrev = bPrevTransforms && !FPhoneCpu::SkipPrevTransforms();
	C->SetHasPerInstancePrevTransforms(bUsePrev);
	C->SetTracksPrevTransforms(bUsePrev);
	C->SetUsingAbsoluteLocation(true);
	C->SetUsingAbsoluteRotation(true);
	C->SetUsingAbsoluteScale(true);
	// Pre-seed hidden instances before RegisterComponent so UE creates the scene proxy,
	// allocates buffers up front, and precaches PSOs at startup instead of stalling mid-round.
	// Scale zero marks them INSTANCE_SCENE_DATA_FLAG_HIDDEN in GPUScene so GPU culling skips them early.
	static const FTransform Hidden(FQuat::Identity, FVector(0, 0, -100000), FVector::ZeroVector);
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
	if (FViewCull::bHideEmptyPools)
	{
		C->SetVisibility(false);
		if (bUnregEmpty) C->UnregisterComponent();
	}
	return C;
}

void FInstancePool::Begin()
{
	Now.Reset();
	Data.Reset();
	StepDelta.Reset();
	bHasStepDelta = false;
	MinP = FVector(BIG_NUMBER);
	MaxP = FVector(-BIG_NUMBER);
	MaxScale = 0.0;
	if (!bEnded) KeptIn = 0; // they came too early to be seen, like before
}

void FInstancePool::SyncMesh()
{
	CachedMesh = Mesh;
	CachedPooled = Cast<UPooledMeshComponent>(Mesh);
	bTrackPrev = !CachedPooled || CachedPooled->TracksPrevTransforms();
	bHasLast = false;
	bHasLastData = false;
	bHasProbe = false;
	ProbeIdx = 0;
}

bool FInstancePool::IsFarHeld(bool bHoldFar) const
{
	return bHoldFar && FarGroup != 0 && ((GFrameCounter + uint64(FarGroup)) % 3 != 0);
}

void FInstancePool::EnablePrevTransforms()
{
	if (!Mesh) return;
	if (CachedMesh != Mesh) SyncMesh();
	if (CachedPooled) CachedPooled->SetWantsPrevTransforms(true);
	if (FPhoneCpu::SkipPrevTransforms()) return;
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
	if (CachedPooled) CachedPooled->SetWantsPrevTransforms(false);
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

void FInstancePool::Add(const FTransform& At, const FTransform& Was, TConstArrayView<float> Custom)
{
	if (!Mesh) return;
	if (FWildMoving::bOn && !bWildIgnore && !At.GetTranslation().Equals(Was.GetTranslation(), 1.0))
		if (const UStaticMesh* Model = Mesh->GetStaticMesh()) FWildMoving::Add(Model->GetBoundingBox(), Was, At);
	if (ActiveList && !bInActiveList)
	{
		bInActiveList = true;
		ActiveList->Add(this);
	}
	if (Thinks.bNow)
	{
		if (KeptIn != Thinks.Count) { Kept.Reset(); KeptWas.Reset(); KeptData.Reset(); KeptIn = Thinks.Count; }
		bEnded = false;
		Kept.Add(At);
		KeptWas.Add(Was);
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
	if (FPhonePace::IsPacing() && FarGroup == 0)
	{
		if (StepDelta.Num() <= Idx) StepDelta.SetNumZeroed(Idx + 1, EAllowShrinking::No);
		const FVector Delta = At.GetLocation() - Was.GetLocation();
		const double Sq = Delta.SizeSquared();
		if (Sq > 0.25 && Sq < 400.0 * 400.0)
		{
			StepDelta[Idx] = Delta;
			bHasStepDelta = true;
		}
		else
		{
			StepDelta[Idx] = FVector::ZeroVector;
		}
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
	if (CachedPooled)
	{
		const bool bWantPrevNow = CachedPooled->WantsPrevTransforms() && !FPhoneCpu::SkipPrevTransforms();
		if (bWantPrevNow != bTrackPrev)
		{
			bTrackPrev = bWantPrevNow;
			CachedPooled->SetTracksPrevTransforms(bWantPrevNow);
			Mesh->SetHasPerInstancePrevTransforms(bWantPrevNow);
			if (!bWantPrevNow) Mesh->PerInstancePrevTransform.Reset();
			Mesh->MarkRenderStateDirty();
			bHasLast = false;
			bHasProbe = false;
		}
	}
	bEnded = true;
	const bool bReplayedKept = Thinks.bShown && KeptIn == Thinks.Count && Kept.Num() > 0;
	bool bAnyGlided = false;
	if (bReplayedKept)
	{
		const TGuardValue<bool> Really(Thinks.bNow, false);
		const int32 NCustom = Mesh->NumCustomDataFloats;
		for (int32 KeptIdx = 0; KeptIdx < Kept.Num(); ++KeptIdx)
		{
			FVector Way = Kept[KeptIdx].GetLocation() - KeptWas[KeptIdx].GetLocation();
			Way = Thinks.Long > 0.f && Way.SizeSquared() < FMath::Square(400.) ? Way / Thinks.Long : FVector::ZeroVector;
			if (!Way.IsNearlyZero(1e-4)) bAnyGlided = true;
			FTransform At = Kept[KeptIdx], Was = Kept[KeptIdx];
			At.AddToTranslation(Way * Thinks.Since); Was.AddToTranslation(Way * Thinks.Before);
			Add(At, Was, NCustom > 0 ? MakeArrayView(KeptData.GetData() + KeptIdx * NCustom, NCustom) : TConstArrayView<float>());
		}
	}
	if (PaintChoice.IsActive() || FSolidPaint::bCrowd || FSolidPaint::bWeapons)
		PaintChoice.Update(*Mesh, Now, Data, FViewCull::Current(Mesh->GetWorld()));
	const int32 Used = Now.Num();
	const bool bPhoneInst = FPhoneCpu::Instances();
	const double EffectiveIdle = bPhoneInst ? 1.0 : IdleSeconds;
	if (Used > 0)
	{
		LastUsed = FApp::GetCurrentTime();
		if (!Mesh->IsRegistered() && Mesh->GetOwner() && !Mesh->GetOwner()->IsActorBeingDestroyed()) Mesh->RegisterComponent();
		if (!Mesh->IsVisible()) Mesh->SetVisibility(true);
	}
	else if (FViewCull::bHideEmptyPools)
	{
		if (FApp::GetCurrentTime() - LastUsed >= EffectiveIdle)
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
	static const FTransform Hidden(FQuat::Identity, FVector(0, 0, -100000), FVector::ZeroVector);
	if (Used > Have)
	{
		TArray<FTransform> More;
		More.Init(Hidden, FMath::Max3(Used - Have, 32, Have / 2)); // the list gets rebuilt every time it grows, so big ones grow in bigger steps
		Mesh->AddInstances(More, false, false, false);
	}
	const int32 Touch = FMath::Max(Used, Shown);
	if (Touch == 0)
	{
		bHasLastData = false;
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
	// (1024 on phone) skip EndOfFrameUpdates / SceneCulling / GPUScene uploads completely.
	auto SameOneTransform = [bPhoneInst](const FTransform& A, const FTransform& B)
	{
		if (!bPhoneInst)
		{
			return A.GetTranslation() == B.GetTranslation()
				&& A.GetRotation() == B.GetRotation()
				&& A.GetScale3D() == B.GetScale3D();
		}
		return A.GetTranslation().Equals(B.GetTranslation(), 0.05)
			&& A.GetRotation().Equals(B.GetRotation(), 0.0005)
			&& A.GetScale3D().Equals(B.GetScale3D(), 0.001);
	};
	const int32 StaticCheckLimit = bPoolSleep ? (bPhoneInst ? 1024 : 512) : 8;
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
	const bool bSameDataCached = bHasLastData && Data.Num() == LastData.Num()
		&& (Data.IsEmpty() || FMemory::Memcmp(Data.GetData(), LastData.GetData(), Data.Num() * sizeof(float)) == 0);
	if (bMightBeStatic && bHasLast && LastNow.Num() >= Used && (!bTrackPrev || LastBefore.Num() >= Used))
	{
		auto FirstDiffTransform = [&SameOneTransform](const TArray<FTransform>& A, const TArray<FTransform>& B, int32 Count) -> int32
		{
			for (int32 Idx = 0; Idx < Count; ++Idx)
				if (!SameOneTransform(A[Idx], B[Idx])) return Idx;
			return int32(INDEX_NONE);
		};
		const bool bSameData = bPhoneInst ? bSameDataCached : (Data.Num() == LastData.Num()
			&& (Data.IsEmpty() || FMemory::Memcmp(Data.GetData(), LastData.GetData(), Data.Num() * sizeof(float)) == 0));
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
	if (N > 0 && Used > 0)
	{
		if (!bPhoneInst || !bSameDataCached)
		{
			Mesh->SetCustomData(0, Used - 1, Data, false);
			if (bPhoneInst)
			{
				LastData.SetNumUninitialized(Data.Num(), EAllowShrinking::No);
				if (Data.Num() > 0) FMemory::Memcpy(LastData.GetData(), Data.GetData(), Data.Num() * sizeof(float));
				bHasLastData = true;
			}
		}
	}
	else if (Used == 0)
	{
		bHasLastData = false;
	}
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
	Now.SetNum(Used, EAllowShrinking::No);
	FSpeedLab::CurInstancesUploaded += Touch;
	++FSpeedLab::CurPoolsChanged;
	if (bMarkDirty) ++FSpeedLab::CurProxiesRebuilt;

	if (bAllowStatic && (!bPoolSleep || bMightBeStatic || (bPhoneInst && Used <= 64)))
	{
		LastNow.SetNumUninitialized(Used, EAllowShrinking::No);
		for (int32 Idx = 0; Idx < Used; ++Idx) LastNow[Idx] = Now[Idx];
		if (bTrackPrev)
		{
			LastBefore.SetNumUninitialized(Used, EAllowShrinking::No);
			for (int32 Idx = 0; Idx < Used; ++Idx) LastBefore[Idx] = Before[Idx];
		}
		if (!bPhoneInst || !bHasLastData)
		{
			LastData.SetNumUninitialized(Data.Num(), EAllowShrinking::No);
			if (Data.Num() > 0) FMemory::Memcpy(LastData.GetData(), Data.GetData(), Data.Num() * sizeof(float));
			bHasLastData = true;
		}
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

void FInstancePool::GlideBetween(float Share)
{
	if (Shown <= 0 || !bHasStepDelta || FarGroup != 0 || !Mesh || !Mesh->IsVisible()) return;
	const int32 Count = FMath::Min3(Shown, Now.Num(), StepDelta.Num());
	if (Count <= 0) return;
	GlideNow.SetNumUninitialized(Count, EAllowShrinking::No);
	for (int32 i = 0; i < Count; ++i)
	{
		FTransform T = Now[i];
		if (!StepDelta[i].IsZero()) T.AddToTranslation(StepDelta[i] * double(Share));
		GlideNow[i] = T;
	}
	Mesh->BatchUpdateInstancesTransforms(0, GlideNow, false, false, true);
	bHasLast = false;
	bHasProbe = false;
}
