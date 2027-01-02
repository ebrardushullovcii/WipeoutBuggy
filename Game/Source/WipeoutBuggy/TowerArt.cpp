#include "TowerArt.h"
#include "PhoneCpu.h"
#include "PhoneUnseen.h"
#include "TowerFade.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"
#include "InstancePool.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#include "PooledMesh.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "SpeedSwitches.h"

namespace
{
	FAutoConsoleVariableRef CVarTowerGroups(
		TEXT("wb.TowerGroups"),
		FTowerArt::bEnabled,
		TEXT("Draw standing tower pieces in shared instanced groups (1 = on, 0 = individual components)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerSkins(
		TEXT("wb.TowerSkins"),
		FTowerSkin::bEnabled,
		TEXT("Draw a finished tower as one mesh whose parts the graphics card moves (1 = on, 0 = part by part)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerSkinLodScale(
		TEXT("wb.TowerSkinLodScale"),
		FTowerSkin::Reach,
		TEXT("How far away joined towers get their lighter versions (1 = from 25, 65, 120 and 200 m on, 0.5 = from half as far)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerSkinLast(
		TEXT("wb.TowerSkinLast"),
		FTowerSkin::Lightest,
		TEXT("The lightest version that joined towers use, 0 to 4 (4 = all, 3 = without the one from 200 m on)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerShadowVersion(
		TEXT("wb.TowerShadowVersion"),
		FTowerShadows::Version,
		TEXT("Joined towers that show a finer version than this one throw its shadow, 0 to 4 (0 = always their own)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarMergedLightShadows(
		TEXT("wb.MergedLightShadows"),
		FTowerShadows::bLightMerged,
		TEXT("Merged towers up close throw the shadow of their lighter version (1 = on, 0 = their own)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerThrottle(
		TEXT("wb.TowerThrottle"),
		FTowerArt::bThrottleFar,
		TEXT("Throttle and sleep visual updates for towers far away or off-screen (1 = on, 0 = full rate)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerCells(
		TEXT("wb.TowerCells"),
		FTowerArt::bUseCells,
		TEXT("Split shared tower ISMCs into 100 m x 100 m grid cells (0 = one shared pool per mesh/LOD, 1 = cell grid)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerHideEmpty(
		TEXT("wb.TowerHideEmpty"),
		FTowerArt::bHideEmpty,
		TEXT("Hide empty tower ISMCs so FScene drops zero-instance proxies (1 = hide empty, 0 = keep visible)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerStaticShadow(
		TEXT("wb.TowerStaticShadow"),
		FTowerArt::bStaticShadow,
		TEXT("Cache VSM shadows as Static on settled non-moving tower pools (1 = on, 0 = Movable Auto)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerBaseInst(
		TEXT("wb.TowerBaseInst"),
		FTowerArt::bInstanceBases,
		TEXT("Instance standing tower base visuals through FTowerArt (1 = instanced, 0 = per-tower component)."),
		ECVF_Default);

	FAutoConsoleVariableRef CVarTowerFxClean(
		TEXT("wb.TowerFxClean"),
		FTowerArt::bCleanTowerFx,
		TEXT("Pool tower light beams/spots/flames and skip bogus sun shadows on FX/glow tower meshes (1 = on, 0 = legacy)."),
		ECVF_Default);
}

bool FTowerArt::EffectiveUseCells()
{
	return bUseCells && !FPhoneCpu::ShareTowerCells();
}

bool FTowerArt::IsNonShadowTowerFx(const UStaticMesh* InMesh)
{
	if (!InMesh) return false;
	const FString MeshName = InMesh->GetName();
	return MeshName.Contains(TEXT("_FX_")) || MeshName.Contains(TEXT("_Glow")) || MeshName.Contains(TEXT("_Shadow"))
		|| MeshName.Contains(TEXT("_Mark")) || MeshName.Contains(TEXT("_Splat"));
}

ETowerStep FTowerView::Evaluate(const FVector& InCenter, double InRadiusCm, bool bAllowThrottle, bool bForceUpdate, bool& InOutWasCulled, double& OutDistCm, uint32 InStaggerId, bool bKeepOffscreen) const
{
	if (!bHasCam)
	{
		OutDistCm = 0.0;
		InOutWasCulled = false;
		return ETowerStep::StepNear;
	}
	const FVector Delta = InCenter - CamLoc;
	OutDistCm = Delta.Size();
	if (!bAllowThrottle)
	{
		InOutWasCulled = false;
		return ETowerStep::StepNear;
	}

	const double Fwd = FVector::DotProduct(Delta, CamForward);
	const double Right = FMath::Abs(FVector::DotProduct(Delta, CamRight));
	const double Up = FMath::Abs(FVector::DotProduct(Delta, CamUp));
	const bool bBehind = Fwd < -InRadiusCm;
	const bool bOutside = bBehind || (Right > Fwd * TanHalfH + InRadiusCm) || (Up > Fwd * TanHalfV + InRadiusCm);
	const bool bStagger = FPhoneUnseen::DistantRate();

	if (bCameraCut)
	{
		InOutWasCulled = false;
		return ETowerStep::StepSync;
	}

	const bool bPhoneInst = FPhoneCpu::Instances();
	if (bForceUpdate)
	{
		InOutWasCulled = false;
		const double NearCut = bPhoneInst ? 3500.0 : 7500.0;
		return (!bOutside && OutDistCm <= NearCut) ? ETowerStep::StepNear : ETowerStep::StepSync;
	}

	if (bOutside)
	{
		// Far behind or outside the generous frustum: pause visual updates completely until re-entry,
		// unless bKeepOffscreen signals an active road effect that may still be visible (stepped at 10 Hz, never 60 Hz).
		// On phones r.Shadow.DistanceScale=0.4 (~25 m), so off-screen towers > 25 m cast no shadow.
		const double BehindCut = bPhoneInst ? -1200.0 : -3000.0;
		const double OutCut = bPhoneInst ? 2500.0 : 5000.0;
		if (!bKeepOffscreen && (Fwd < BehindCut || OutDistCm > OutCut))
		{
			InOutWasCulled = true;
			return ETowerStep::Skip;
		}
		// Close off-screen towers (or towers with active road shows) step at 10 Hz.
		const bool bDoShadowStep = bStagger ? FPhoneUnseen::IsTurn(InStaggerId, Frame, 6) : bFarTick;
		if (!bDoShadowStep)
		{
			if (!bKeepOffscreen) InOutWasCulled = true;
			return ETowerStep::Skip;
		}
		InOutWasCulled = false;
		return ETowerStep::StepSync;
	}

	// Re-entered the generous frustum (still off the monitor edge): snap immediately with zero fake velocity.
	if (InOutWasCulled)
	{
		InOutWasCulled = false;
		return ETowerStep::StepSync;
	}

	if (bStagger)
	{
		// Phone: staggered 60 / 30 / 15 / 10 Hz updates based on projected tower screen height so load stays even.
		const double TowerFrac = 800.0 / FMath::Max(OutDistCm * FMath::Max(TanHalfV, 0.2), 1.0);
		const double NearFrac = bPhoneInst ? 0.25 : 0.18;
		if (TowerFrac >= NearFrac) return ETowerStep::StepNear;
		const int32 Stride = TowerFrac >= 0.10 ? 2 : TowerFrac >= 0.06 ? 4 : 6;
		return FPhoneUnseen::IsTurn(InStaggerId, Frame, Stride) ? ETowerStep::StepSync : ETowerStep::Skip;
	}

	const double NearCut = bPhoneInst ? 3500.0 : 7500.0;
	const double MidCut = bPhoneInst ? 7500.0 : 15000.0;
	if (OutDistCm <= NearCut) return ETowerStep::StepNear;
	if (OutDistCm <= MidCut) return bMidTick ? ETowerStep::StepSync : ETowerStep::Skip;
	return bFarTick ? ETowerStep::StepSync : ETowerStep::Skip;
}

void FTowerArt::Setup(AActor* InOwner)
{
	if (Owner.Get() == InOwner) return;
	Clear();
	PoolMap.Reset();
	Pools.Reset();
	Owner = InOwner;
	Skin.Setup(InOwner);
}

void FTowerArt::Clear()
{
	Skin.Clear();
	DirtyPools.Reset();
	Settling.Reset();
	PendingStaticPools.Reset();
	Slots.Reset();
	FreeSlots.Reset();
	for (FPool& Pool : Pools)
	{
		Pool.DirtySlots.Reset();
		Pool.bInDirtyList = false;
		Pool.bInStaticPending = false;
		MarkPoolMutated(Pool);
		if (UInstancedStaticMeshComponent* Comp = Pool.Comp.Get())
		{
			if (Comp->GetInstanceCount() > 0) Comp->ClearInstances();
		}
		SyncPoolVisibility(Pool);
	}
}

int32 FTowerArt::PickLod(double InDistCm, int32 InCurrentLod, double InLodDistScale)
{
	const double LodScale = FMath::Max(InLodDistScale, 0.1);
	const double Lod1Up = 2500.0 * LodScale * 1.04;
	const double Lod1Down = 2500.0 * LodScale * 0.96;
	const double Lod2Up = 6500.0 * LodScale * 1.04;
	const double Lod2Down = 6500.0 * LodScale * 0.96;
	if (InCurrentLod <= 0)
	{
		if (InDistCm > Lod2Up) return 2;
		if (InDistCm > Lod1Up) return 1;
		return 0;
	}
	if (InCurrentLod == 1)
	{
		if (InDistCm > Lod2Up) return 2;
		if (InDistCm < Lod1Down) return 0;
		return 1;
	}
	if (InDistCm < Lod1Down) return 0;
	if (InDistCm < Lod2Down) return 1;
	return 2;
}

int32 FTowerArt::FindOrCreatePool(UStaticMesh* InMesh, int32 InLod, int32 InCellX, int32 InCellY, bool bInThin)
{
	if (!InMesh) return INDEX_NONE;
	const int32 NumLods = FMath::Max(InMesh->GetNumLODs(), 1);
	const int32 ClampedLod = NumLods > 1 ? FMath::Clamp(InLod, 0, NumLods - 1) : 0;
	const FPoolKey Key{ InMesh, ClampedLod, InCellX, InCellY, bInThin };
	if (const int32* FoundIdx = PoolMap.Find(Key))
	{
		EnsureComponent(Pools[*FoundIdx]);
		return *FoundIdx;
	}
	const int32 PoolIdx = Pools.AddDefaulted();
	FPool& NewPool = Pools[PoolIdx];
	NewPool.Mesh = InMesh;
	NewPool.Lod = ClampedLod;
	NewPool.NumLods = NumLods;
	NewPool.CellX = InCellX;
	NewPool.CellY = InCellY;
	NewPool.bThin = bInThin;
	NewPool.bHasPrev = bInThin && !FPhoneCpu::SkipPrevTransforms();
	PoolMap.Add(Key, PoolIdx);
	EnsureComponent(NewPool);
	return PoolIdx;
}

void FTowerArt::EnsureComponent(FPool& InPool)
{
	if (InPool.Comp.IsValid()) return;
	AActor* OwnerPtr = Owner.Get();
	UStaticMesh* MeshPtr = InPool.Mesh.Get();
	if (!OwnerPtr || !MeshPtr || !OwnerPtr->GetRootComponent()) return;
	const UWorld* WorldPtr = OwnerPtr->GetWorld();
	if (!WorldPtr || WorldPtr->bIsTearingDown) return;

	bool bCastShadow = !(bCleanTowerFx && IsNonShadowTowerFx(MeshPtr));
	if (bCastShadow)
	{
		const TArray<FStaticMaterial>& StaticMats = MeshPtr->GetStaticMaterials();
		if (StaticMats.Num() > 0)
		{
			bool bAllTranslucent = true;
			for (const FStaticMaterial& MatSlot : StaticMats)
			{
				const UMaterialInterface* Mat = MatSlot.MaterialInterface;
				if (!Mat || (Mat->GetBlendMode() != BLEND_Translucent && Mat->GetBlendMode() != BLEND_Additive && Mat->GetBlendMode() != BLEND_Modulate))
				{
					bAllTranslucent = false;
					break;
				}
			}
			if (bAllTranslucent) bCastShadow = false;
		}
	}

	UInstancedStaticMeshComponent* Comp = NewObject<UPooledMeshComponent>(OwnerPtr, NAME_None, RF_Transient);
	Comp->bDisableCollision = true;
	Comp->SetMobility(EComponentMobility::Movable);
	Comp->SetStaticMesh(MeshPtr);
	Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Comp->SetGenerateOverlapEvents(false);
	Comp->SetCanEverAffectNavigation(false);
	Comp->SetCastShadow(bCastShadow);
	Comp->SetCastFarShadow(false);
	Comp->bCastContactShadow = false;
	Comp->bReceivesDecals = false;
	Comp->bAffectDistanceFieldLighting = false;
	Comp->bAffectDynamicIndirectLighting = false;

	if (InPool.bHasPrev) Comp->SetHasPerInstancePrevTransforms(true);
	if (InPool.NumLods > 1) Comp->ForcedLodModel = InPool.Lod + 1;
	if (InPool.bThin)
	{
		Comp->NumCustomDataFloats = 1;
		for (int32 Idx = 0; Idx < Comp->GetNumMaterials(); ++Idx)
		{
			UMaterialInterface* Paint = Comp->GetMaterial(Idx);
			if (!Paint) continue;
			TStrongObjectPtr<UMaterialInstanceDynamic>& Thin = ThinPaints.FindOrAdd(Paint);
			if (!Thin.IsValid()) Thin.Reset(FTowerFade::Thin(Paint));
			if (Thin.IsValid()) Comp->SetMaterial(Idx, Thin.Get()); // what has no such paint stays as it is
		}
	}
	Comp->SetUsingAbsoluteLocation(true);
	Comp->SetUsingAbsoluteRotation(true);
	Comp->SetUsingAbsoluteScale(true);
	Comp->SetupAttachment(OwnerPtr->GetRootComponent());
	Comp->SetWorldTransform(FTransform::Identity);
	Comp->RegisterComponent();
	if (InPool.bThin) Comp->PrecachePSOs();
	InPool.Comp = Comp;
	InPool.bShadowCachedStatic = false;
	InPool.LastMutatedAt = FApp::GetCurrentTime();
	ApplyCullDistances(InPool);
}

void FTowerArt::SyncPoolVisibility(FPool& InPool)
{
	UInstancedStaticMeshComponent* Comp = InPool.Comp.Get();
	if (!Comp) return;
	const bool bHasInst = Comp->GetInstanceCount() > 0;
	const bool bWantVisible = bHasInst || !bHideEmpty;
	if (bWantVisible)
	{
		if (!Comp->IsRegistered() && Comp->GetOwner() && !Comp->GetOwner()->IsActorBeingDestroyed()) Comp->RegisterComponent();
		if (!Comp->IsVisible()) Comp->SetVisibility(true);
	}
	else
	{
		if (Comp->IsVisible()) Comp->SetVisibility(false);
		if (FInstancePool::bUnregEmpty && Comp->IsRegistered()) Comp->UnregisterComponent();
	}
}

void FTowerArt::MarkPoolMutated(FPool& InPool)
{
	InPool.LastMutatedAt = FApp::GetCurrentTime();
	if (InPool.bShadowCachedStatic)
	{
		InPool.bShadowCachedStatic = false;
		if (UInstancedStaticMeshComponent* Comp = InPool.Comp.Get())
		{
			Comp->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Auto;
			if (Comp->Mobility != EComponentMobility::Movable) Comp->SetMobility(EComponentMobility::Movable);
			else Comp->MarkRenderStateDirty();
		}
	}
}

void FTowerArt::QueueStaticShadowCheck(int32 InPoolIdx)
{
	if (!bStaticShadow || !Pools.IsValidIndex(InPoolIdx)) return;
	FPool& TargetPool = Pools[InPoolIdx];
	if (TargetPool.bHasPrev || TargetPool.bShadowCachedStatic || TargetPool.bInStaticPending) return;
	TargetPool.bInStaticPending = true;
	PendingStaticPools.Add(InPoolIdx);
}

void FTowerArt::ApplyCullDistances(FPool& InPool)
{
	UInstancedStaticMeshComponent* Comp = InPool.Comp.Get();
	const UStaticMesh* MeshPtr = InPool.Mesh.Get();
	if (!Comp || !MeshPtr) return;
	if (!bCullSmall)
	{
		Comp->SetCullDistances(0, 0);
		return;
	}
	// Restore Unreal's small-piece distance culling per instance when grouped in an ISMC (never affects close/mid views < 130 m).
	const double RadiusCm = MeshPtr->GetBounds().SphereRadius;
	const FString MeshName = MeshPtr->GetName();
	const bool bScaledFx = MeshName.Contains(TEXT("Beam")) || MeshName.Contains(TEXT("Focus")) || MeshName.Contains(TEXT("Spot")) || MeshName.Contains(TEXT("Flame")) || MeshName.Contains(TEXT("Flash"));
	if (RadiusCm > 0.0 && RadiusCm < 85.0 && !bScaledFx)
	{
		const int32 EndCull = FMath::Clamp(FMath::RoundToInt(RadiusCm * 250.0), 13000, 22000);
		const int32 StartCull = (EndCull * 85) / 100;
		Comp->SetCullDistances(StartCull, EndCull);
	}
	else Comp->SetCullDistances(0, 0);
}

void FTowerArt::RefreshCullDistances()
{
	for (FPool& Pool : Pools) ApplyCullDistances(Pool);
}

void FTowerArt::RefreshEmptyVisibility()
{
	for (FPool& Pool : Pools) SyncPoolVisibility(Pool);
}

void FTowerArt::RefreshStaticShadows()
{
	// In seconds, not pictures: a quarter of a second of quiet, whatever the picture rate.
	const double TimeNow = FApp::GetCurrentTime();
	PendingStaticPools.Reset();
	for (int32 PoolIdx = 0; PoolIdx < Pools.Num(); ++PoolIdx)
	{
		FPool& Pool = Pools[PoolIdx];
		Pool.bInStaticPending = false;
		UInstancedStaticMeshComponent* Comp = Pool.Comp.Get();
		if (!Comp) continue;
		if (!bStaticShadow || Pool.bHasPrev || Comp->GetInstanceCount() == 0 || !Comp->CastShadow)
		{
			if (Pool.bShadowCachedStatic)
			{
				Pool.bShadowCachedStatic = false;
				Comp->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Auto;
				if (Comp->Mobility != EComponentMobility::Movable) Comp->SetMobility(EComponentMobility::Movable);
				else Comp->MarkRenderStateDirty();
			}
		}
		else if (!Pool.bShadowCachedStatic && TimeNow > Pool.LastMutatedAt + 0.25)
		{
			Pool.bShadowCachedStatic = true;
			Comp->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Static;
			if (Comp->Mobility != EComponentMobility::Static) Comp->SetMobility(EComponentMobility::Static);
			else Comp->MarkRenderStateDirty();
		}
		else if (!Pool.bShadowCachedStatic)
		{
			QueueStaticShadowCheck(PoolIdx);
		}
	}
}

void FTowerArt::RefreshCleanTowerFx()
{
	for (FPool& Pool : Pools)
	{
		UInstancedStaticMeshComponent* Comp = Pool.Comp.Get();
		const UStaticMesh* MeshPtr = Pool.Mesh.Get();
		if (!Comp || !MeshPtr || !IsNonShadowTowerFx(MeshPtr)) continue;
		bool bWantShadow = !bCleanTowerFx;
		if (bWantShadow)
		{
			const TArray<FStaticMaterial>& StaticMats = MeshPtr->GetStaticMaterials();
			if (StaticMats.Num() > 0)
			{
				bool bAllTrans = true;
				for (const FStaticMaterial& MatSlot : StaticMats)
				{
					const UMaterialInterface* Mat = MatSlot.MaterialInterface;
					if (!Mat || (Mat->GetBlendMode() != BLEND_Translucent && Mat->GetBlendMode() != BLEND_Additive && Mat->GetBlendMode() != BLEND_Modulate))
					{
						bAllTrans = false;
						break;
					}
				}
				if (bAllTrans) bWantShadow = false;
			}
		}
		if (Comp->CastShadow != bWantShadow) Comp->SetCastShadow(bWantShadow);
	}
}

void FTowerArt::RebuildPools()
{
	EndFrame();
	for (int32 SlotIdx = 0; SlotIdx < Slots.Num(); ++SlotIdx)
	{
		FSlot& SlotItem = Slots[SlotIdx];
		if (!SlotItem.bAlive || !Pools.IsValidIndex(SlotItem.Pool) || Pools[SlotItem.Pool].bThin) continue;
		const int32 OldPoolIdx = SlotItem.Pool;
		const FVector LocNow = SlotItem.LastTf.GetTranslation();
		const int32 WantCellX = CellCoord(LocNow.X);
		const int32 WantCellY = CellCoord(LocNow.Y);
		if (Pools[OldPoolIdx].CellX == WantCellX && Pools[OldPoolIdx].CellY == WantCellY) continue;

		UStaticMesh* MeshAsset = Pools[OldPoolIdx].Mesh.Get();
		const int32 LodCopy = Pools[OldPoolIdx].Lod;
		const int32 NewPoolIdx = FindOrCreatePool(MeshAsset, LodCopy, WantCellX, WantCellY);
		if (NewPoolIdx == INDEX_NONE || NewPoolIdx == OldPoolIdx) continue;

		FPool& DestPool = Pools[NewPoolIdx];
		if (SlotItem.bEverDynamic && !DestPool.bHasPrev) EnablePrevTransforms(DestPool);
		UInstancedStaticMeshComponent* NewComp = DestPool.Comp.Get();
		if (!NewComp) continue;
		if (!NewComp->IsRegistered() && NewComp->GetOwner() && !NewComp->GetOwner()->IsActorBeingDestroyed()) NewComp->RegisterComponent();

		MarkPoolMutated(Pools[OldPoolIdx]);
		if (UInstancedStaticMeshComponent* OldComp = Pools[OldPoolIdx].Comp.Get())
		{
			if (OldComp->IsValidId(SlotItem.InstanceId)) OldComp->RemoveInstancesById(MakeArrayView(&SlotItem.InstanceId, 1), false);
		}
		SyncPoolVisibility(Pools[OldPoolIdx]);

		MarkPoolMutated(DestPool);
		SlotItem.Pool = NewPoolIdx;
		SlotItem.InstanceId = NewComp->AddInstanceById(SlotItem.LastTf, false);
		SlotItem.PrevTf = SlotItem.LastTf;
		SlotItem.bDirty = false;
		SlotItem.bSettling = false;
		SyncPoolVisibility(DestPool);
	}
	RefreshEmptyVisibility();
	RefreshStaticShadows();
}

void FTowerArt::EnablePrevTransforms(FPool& InPool)
{
	if (InPool.bHasPrev || FPhoneCpu::SkipPrevTransforms()) return;
	InPool.bHasPrev = true;
	if (InPool.bShadowCachedStatic)
	{
		InPool.bShadowCachedStatic = false;
		if (UInstancedStaticMeshComponent* Comp = InPool.Comp.Get())
		{
			Comp->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Auto;
		}
	}
	if (UInstancedStaticMeshComponent* Comp = InPool.Comp.Get())
	{
		// Per-instance prev transforms require Movable mobility (UE InstancedStaticMesh check).
		if (Comp->Mobility != EComponentMobility::Movable) Comp->SetMobility(EComponentMobility::Movable);
		Comp->SetHasPerInstancePrevTransforms(true);
		Comp->MarkRenderStateDirty();
	}
}

int32 FTowerArt::Add(UStaticMesh* InMesh, int32 InLod, const FTransform& InWorldTransform, bool bInDynamic)
{
	const FVector Pos = InWorldTransform.GetTranslation();
	const bool bMapWideFx = bCleanTowerFx && IsNonShadowTowerFx(InMesh);
	const int32 PoolIdx = FindOrCreatePool(InMesh, InLod, bMapWideFx ? 0 : CellCoord(Pos.X), bMapWideFx ? 0 : CellCoord(Pos.Y));
	if (PoolIdx == INDEX_NONE) return InvalidHandle;
	FPool& Pool = Pools[PoolIdx];
	if (bInDynamic && !Pool.bHasPrev) EnablePrevTransforms(Pool);
	UInstancedStaticMeshComponent* Comp = Pool.Comp.Get();
	if (!Comp) return InvalidHandle;
	MarkPoolMutated(Pool);
	if (!Comp->IsRegistered() && Comp->GetOwner() && !Comp->GetOwner()->IsActorBeingDestroyed()) Comp->RegisterComponent();

	const FPrimitiveInstanceId NewId = Comp->AddInstanceById(InWorldTransform, false);
	if (!NewId.IsValid()) return InvalidHandle;
	QueueStaticShadowCheck(PoolIdx);
	SyncPoolVisibility(Pool);

	const int32 SlotIdx = FreeSlots.Num() ? FreeSlots.Pop(EAllowShrinking::No) : Slots.AddDefaulted();
	FSlot& Slot = Slots[SlotIdx];
	Slot.Pool = PoolIdx;
	Slot.InstanceId = NewId;
	Slot.LastTf = InWorldTransform;
	Slot.PrevTf = InWorldTransform;
	Slot.MovedFrame = GFrameCounter;
	Slot.bAlive = true;
	Slot.bDirty = false;
	Slot.bSettling = false;
	Slot.bEverDynamic = bInDynamic;
	Slot.Seen = 1.f;
	return SlotIdx;
}

void FTowerArt::Update(int32 InHandle, const FTransform& InWorldTransform, bool bEmitVelocity)
{
	if (FTowerSkin::IsSkin(InHandle)) { Skin.Update(InHandle, InWorldTransform, bEmitVelocity); return; }
	if (!Slots.IsValidIndex(InHandle)) return;
	FSlot& Slot = Slots[InHandle];
	if (!Slot.bAlive || !Pools.IsValidIndex(Slot.Pool)) return;

	const bool bPhoneInst = FPhoneCpu::Instances();
	if (Slot.LastTf.GetTranslation().Equals(InWorldTransform.GetTranslation(), bPhoneInst ? 0.1 : 0.02)
		&& Slot.LastTf.GetRotation().Equals(InWorldTransform.GetRotation(), bPhoneInst ? 0.0015 : 0.0005)
		&& Slot.LastTf.GetScale3D().Equals(InWorldTransform.GetScale3D(), bPhoneInst ? 0.002 : 0.0005))
	{
		return;
	}

	if (EffectiveUseCells())
	{
		const FVector NewPos = InWorldTransform.GetTranslation();
		const int32 OldPoolIdx = Slot.Pool;
		const bool bSkipFxCells = Pools[OldPoolIdx].bThin || bCleanTowerFx && IsNonShadowTowerFx(Pools[OldPoolIdx].Mesh.Get());
		const double MinX = double(Pools[OldPoolIdx].CellX) * CellSizeCm - CellHysteresisCm;
		const double MaxX = double(Pools[OldPoolIdx].CellX + 1) * CellSizeCm + CellHysteresisCm;
		const double MinY = double(Pools[OldPoolIdx].CellY) * CellSizeCm - CellHysteresisCm;
		const double MaxY = double(Pools[OldPoolIdx].CellY + 1) * CellSizeCm + CellHysteresisCm;
		if (!bSkipFxCells && (NewPos.X < MinX || NewPos.X > MaxX || NewPos.Y < MinY || NewPos.Y > MaxY))
		{
			// Moving tower (e.g. HermitCrab walking onto a road) crossed a 100 m cell boundary: migrate slot in-place.
			UStaticMesh* MeshPtr = Pools[OldPoolIdx].Mesh.Get();
			const int32 LodCopy = Pools[OldPoolIdx].Lod;
			const int32 NewPoolIdx = FindOrCreatePool(MeshPtr, LodCopy, CellCoord(NewPos.X), CellCoord(NewPos.Y));
			if (NewPoolIdx != INDEX_NONE && NewPoolIdx != OldPoolIdx)
			{
				FPool& DestPool = Pools[NewPoolIdx];
				if (bEmitVelocity && !DestPool.bHasPrev) EnablePrevTransforms(DestPool);
				if (UInstancedStaticMeshComponent* NewComp = DestPool.Comp.Get())
				{
					if (!NewComp->IsRegistered() && NewComp->GetOwner() && !NewComp->GetOwner()->IsActorBeingDestroyed()) NewComp->RegisterComponent();
					MarkPoolMutated(Pools[OldPoolIdx]);
					if (UInstancedStaticMeshComponent* OldComp = Pools[OldPoolIdx].Comp.Get())
					{
						if (OldComp->IsValidId(Slot.InstanceId)) OldComp->RemoveInstancesById(MakeArrayView(&Slot.InstanceId, 1), false);
					}
					QueueStaticShadowCheck(OldPoolIdx);
					SyncPoolVisibility(Pools[OldPoolIdx]);
					MarkPoolMutated(DestPool);
					QueueStaticShadowCheck(NewPoolIdx);
					Slot.Pool = NewPoolIdx;
					Slot.InstanceId = NewComp->AddInstanceById(InWorldTransform, false);
					Slot.LastTf = InWorldTransform;
					Slot.PrevTf = InWorldTransform;
					Slot.MovedFrame = GFrameCounter;
					Slot.bDirty = false;
					Slot.bSettling = false;
					SyncPoolVisibility(DestPool);
					return;
				}
			}
		}
	}

	FPool& Pool = Pools[Slot.Pool];
	const bool bDoVel = bEmitVelocity && !FPhoneCpu::SkipPrevTransforms();
	if (bEmitVelocity) Slot.bEverDynamic = true;
	if (bDoVel && !Pool.bHasPrev) EnablePrevTransforms(Pool);
	if (!Slot.bDirty)
	{
		Slot.PrevTf = bDoVel ? Slot.LastTf : InWorldTransform;
		Slot.bDirty = true;
		Pool.DirtySlots.Add(InHandle);
		if (!Pool.bInDirtyList)
		{
			Pool.bInDirtyList = true;
			DirtyPools.Add(Slot.Pool);
		}
	}
	else if (!bDoVel)
	{
		Slot.PrevTf = InWorldTransform;
	}
	Slot.LastTf = InWorldTransform;
	Slot.MovedFrame = GFrameCounter;
	if (Pool.bHasPrev && bDoVel && !Slot.bSettling)
	{
		Slot.bSettling = true;
		Settling.Add(InHandle);
	}
}

void FTowerArt::Remove(int32& InHandle)
{
	const int32 SlotIdx = InHandle;
	InHandle = InvalidHandle;
	if (FTowerSkin::IsSkin(SlotIdx)) { Skin.Hide(SlotIdx); return; }
	if (!Slots.IsValidIndex(SlotIdx)) return;
	FSlot& Slot = Slots[SlotIdx];
	if (!Slot.bAlive) return;

	if (Pools.IsValidIndex(Slot.Pool))
	{
		FPool& OldPoolRef = Pools[Slot.Pool];
		MarkPoolMutated(OldPoolRef);
		if (UInstancedStaticMeshComponent* Comp = OldPoolRef.Comp.Get())
		{
			if (Comp->IsValidId(Slot.InstanceId))
			{
				Comp->RemoveInstancesById(MakeArrayView(&Slot.InstanceId, 1), false);
			}
		}
		QueueStaticShadowCheck(Slot.Pool);
		SyncPoolVisibility(OldPoolRef);
	}
	Slot.bAlive = false;
	Slot.bDirty = false;
	Slot.bSettling = false;
	Slot.bEverDynamic = false;
	Slot.Pool = INDEX_NONE;
	Slot.InstanceId = FPrimitiveInstanceId();
	FreeSlots.Add(SlotIdx);
}

void FTowerArt::SetLod(int32& InHandle, int32 InNewLod)
{
	if (!Slots.IsValidIndex(InHandle)) return;
	const FSlot& Slot = Slots[InHandle];
	if (!Slot.bAlive || !Pools.IsValidIndex(Slot.Pool)) return;
	const FPool& OldPool = Pools[Slot.Pool];
	if (OldPool.NumLods <= 1) return;
	const int32 TargetLod = FMath::Clamp(InNewLod, 0, OldPool.NumLods - 1);
	if (TargetLod == OldPool.Lod) return;

	UStaticMesh* MeshPtr = OldPool.Mesh.Get();
	const FTransform SavedTf = Slot.LastTf;
	const float SavedSeen = Slot.Seen;
	Remove(InHandle);
	if (MeshPtr) InHandle = Add(MeshPtr, TargetLod, SavedTf, false);
	if (SavedSeen < 1.f) SetSeen(InHandle, SavedSeen);
}

bool FTowerArt::MoveSlot(int32 InSlot, int32 InPoolIdx)
{
	FSlot& Slot = Slots[InSlot];
	if (InPoolIdx == Slot.Pool) return true;
	FPool& To = Pools[InPoolIdx];
	if (Slot.bEverDynamic && !To.bHasPrev) EnablePrevTransforms(To);
	UInstancedStaticMeshComponent* NewComp = To.Comp.Get();
	if (!NewComp) return false;
	if (!NewComp->IsRegistered() && NewComp->GetOwner() && !NewComp->GetOwner()->IsActorBeingDestroyed()) NewComp->RegisterComponent();
	const FPrimitiveInstanceId NewId = NewComp->AddInstanceById(Slot.LastTf, false);
	if (!NewId.IsValid()) return false;
	FPool& From = Pools[Slot.Pool];
	MarkPoolMutated(From);
	if (UInstancedStaticMeshComponent* OldComp = From.Comp.Get()) if (OldComp->IsValidId(Slot.InstanceId)) OldComp->RemoveInstancesById(MakeArrayView(&Slot.InstanceId, 1), false);
	QueueStaticShadowCheck(Slot.Pool);
	SyncPoolVisibility(From);
	MarkPoolMutated(To);
	QueueStaticShadowCheck(InPoolIdx);
	SyncPoolVisibility(To);
	Slot.Pool = InPoolIdx;
	Slot.InstanceId = NewId;
	Slot.PrevTf = Slot.LastTf;
	Slot.bDirty = Slot.bSettling = false;
	return true;
}

bool FTowerArt::SetSeen(int32 InHandle, float InSeen)
{
	if (FTowerSkin::IsSkin(InHandle) || !Slots.IsValidIndex(InHandle)) return true;
	if (!Slots[InHandle].bAlive || !Pools.IsValidIndex(Slots[InHandle].Pool) || Slots[InHandle].Seen == InSeen) return true;
	const int32 Was = Slots[InHandle].Pool;
	const bool bThin = InSeen < 1.f;
	if (Pools[Was].bThin != bThin)
	{
		UStaticMesh* MeshPtr = Pools[Was].Mesh.Get();
		const FVector At = Slots[InHandle].LastTf.GetTranslation();
		const bool bOneCell = bThin || (bCleanTowerFx && IsNonShadowTowerFx(MeshPtr));
		const int32 Want = FindOrCreatePool(MeshPtr, Pools[Was].Lod, bOneCell ? 0 : CellCoord(At.X), bOneCell ? 0 : CellCoord(At.Y), bThin);
		if (Want == INDEX_NONE) return false;
		if (bThin && (!Pools[Want].Comp.IsValid() || Pools[Want].Comp->IsPSOPrecaching())) return false;
		if (!MoveSlot(InHandle, Want)) return false;
	}
	FSlot& Slot = Slots[InHandle];
	Slot.Seen = InSeen;
	if (bThin) if (UInstancedStaticMeshComponent* Comp = Pools[Slot.Pool].Comp.Get()) Comp->SetCustomDataValueById(Slot.InstanceId, 0, InSeen);
	return true;
}

void FTowerArt::WarmSeen(int32 InHandle)
{
	if (FTowerSkin::IsSkin(InHandle) || !Slots.IsValidIndex(InHandle) || !Slots[InHandle].bAlive || !Pools.IsValidIndex(Slots[InHandle].Pool)) return;
	const FPool& Pool = Pools[Slots[InHandle].Pool];
	UStaticMesh* MeshPtr = Pool.Mesh.Get();
	const int32 Lod = Pool.Lod;
	if (!Pool.bThin) if (const int32 Twin = FindOrCreatePool(MeshPtr, Lod, 0, 0, true); Twin != INDEX_NONE) SyncPoolVisibility(Pools[Twin]);
}

void FTowerArt::EndFrame()
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_TowerArt_EndFrame);
	Skin.EndFrame();
	for (const int32 PoolIdx : DirtyPools)
	{
		if (!Pools.IsValidIndex(PoolIdx)) continue;
		FPool& Pool = Pools[PoolIdx];
		Pool.bInDirtyList = false;
		UInstancedStaticMeshComponent* Comp = Pool.Comp.Get();
		FlushItems.Reset();
		for (const int32 SlotIdx : Pool.DirtySlots)
		{
			if (!Slots.IsValidIndex(SlotIdx)) continue;
			FSlot& Slot = Slots[SlotIdx];
			if (!Slot.bAlive || !Slot.bDirty || Slot.Pool != PoolIdx) continue;
			Slot.bDirty = false;
			if (!Comp || !Comp->IsValidId(Slot.InstanceId)) continue;
			const int32 InstIdx = Comp->GetInstanceIndexForId(Slot.InstanceId);
			if (InstIdx != INDEX_NONE) FlushItems.Add({ InstIdx, SlotIdx });
		}
		Pool.DirtySlots.Reset();
		if (!Comp || FlushItems.IsEmpty()) continue;
		if (Pool.bHasPrev && FPhoneCpu::SkipPrevTransforms())
		{
			Pool.bHasPrev = false;
			Comp->SetHasPerInstancePrevTransforms(false);
			Comp->PerInstancePrevTransform.Reset();
			Comp->MarkRenderStateDirty();
		}
		MarkPoolMutated(Pool);
		if (FlushItems.Num() > 1)
		{
			FlushItems.Sort([](const TPair<int32, int32>& Left, const TPair<int32, int32>& Right) { return Left.Key < Right.Key; });
		}

		int32 RunStart = 0;
		while (RunStart < FlushItems.Num())
		{
			int32 RunEnd = RunStart + 1;
			while (RunEnd < FlushItems.Num() && FlushItems[RunEnd].Key == FlushItems[RunEnd - 1].Key + 1) ++RunEnd;
			const int32 RunLen = RunEnd - RunStart;
			TmpNow.SetNumUninitialized(RunLen, EAllowShrinking::No);
			if (Pool.bHasPrev)
			{
				TmpPrev.SetNumUninitialized(RunLen, EAllowShrinking::No);
				for (int32 Offset = 0; Offset < RunLen; ++Offset)
				{
					const FSlot& Slot = Slots[FlushItems[RunStart + Offset].Value];
					TmpNow[Offset] = Slot.LastTf;
					TmpPrev[Offset] = Slot.PrevTf;
				}
				Comp->BatchUpdateInstancesTransforms(FlushItems[RunStart].Key, TmpNow, TmpPrev, false, false, true);
			}
			else
			{
				for (int32 Offset = 0; Offset < RunLen; ++Offset)
				{
					TmpNow[Offset] = Slots[FlushItems[RunStart + Offset].Value].LastTf;
				}
				Comp->BatchUpdateInstancesTransforms(FlushItems[RunStart].Key, MakeArrayView(TmpNow), false, false, true);
			}
			RunStart = RunEnd;
		}
		++FSpeedLab::CurPoolsChanged;
		QueueStaticShadowCheck(PoolIdx);
	}
	DirtyPools.Reset();

	const uint64 NowFrame = GFrameCounter;
	for (int32 Idx = Settling.Num() - 1; Idx >= 0; --Idx)
	{
		const int32 SlotIdx = Settling[Idx];
		if (!Slots.IsValidIndex(SlotIdx) || !Slots[SlotIdx].bAlive)
		{
			Settling.RemoveAtSwap(Idx, EAllowShrinking::No);
			continue;
		}
		FSlot& Slot = Slots[SlotIdx];
		if (!Slot.bSettling || !Pools.IsValidIndex(Slot.Pool) || !Pools[Slot.Pool].bHasPrev)
		{
			Slot.bSettling = false;
			Settling.RemoveAtSwap(Idx, EAllowShrinking::No);
			continue;
		}
		if (Slot.MovedFrame >= NowFrame) continue;

		if (UInstancedStaticMeshComponent* Comp = Pools[Slot.Pool].Comp.Get())
		{
			if (Comp->IsValidId(Slot.InstanceId))
			{
				Comp->SetPreviousTransformById(Slot.InstanceId, Slot.LastTf, false);
			}
		}
		Slot.PrevTf = Slot.LastTf;
		Slot.bSettling = false;
		Settling.RemoveAtSwap(Idx, EAllowShrinking::No);
	}

	if (bStaticShadow && !FPhoneCpu::SkipVsmWork() && PendingStaticPools.Num() > 0 && (NowFrame % 15) == 0)
	{
		const double TimeNow = FApp::GetCurrentTime();
		for (int32 PendingIdx = PendingStaticPools.Num() - 1; PendingIdx >= 0; --PendingIdx)
		{
			const int32 PoolIdx = PendingStaticPools[PendingIdx];
			if (!Pools.IsValidIndex(PoolIdx))
			{
				PendingStaticPools.RemoveAtSwap(PendingIdx, EAllowShrinking::No);
				continue;
			}
			FPool& Pool = Pools[PoolIdx];
			UInstancedStaticMeshComponent* Comp = Pool.Comp.Get();
			if (Pool.bHasPrev || Pool.bShadowCachedStatic || !Comp || !Comp->CastShadow || Comp->GetInstanceCount() == 0)
			{
				Pool.bInStaticPending = false;
				PendingStaticPools.RemoveAtSwap(PendingIdx, EAllowShrinking::No);
				continue;
			}
			if (TimeNow <= Pool.LastMutatedAt + 0.75) continue; // three quarters of a second of quiet, whatever the picture rate
			Pool.bShadowCachedStatic = true;
			Pool.bInStaticPending = false;
			Comp->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Static;
			if (Comp->Mobility != EComponentMobility::Static) Comp->SetMobility(EComponentMobility::Static);
			else Comp->MarkRenderStateDirty();
			PendingStaticPools.RemoveAtSwap(PendingIdx, EAllowShrinking::No);
		}
	}
}

void FTowerArt::Count(int32& OutParts, int32& OutGroups) const
{
	OutParts = OutGroups = 0;
	TArray<int32> InPool;
	InPool.SetNumZeroed(Pools.Num());
	for (const FSlot& S : Slots)
	{
		if (!S.bAlive || !InPool.IsValidIndex(S.Pool)) continue;
		++OutParts;
		if (!InPool[S.Pool]++) ++OutGroups;
	}
}
