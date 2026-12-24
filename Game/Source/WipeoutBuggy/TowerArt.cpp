#include "TowerArt.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"

void FTowerArt::Setup(AActor* InOwner)
{
	if (Owner.Get() == InOwner) return;
	Clear();
	PoolMap.Reset();
	Pools.Reset();
	Owner = InOwner;
}

void FTowerArt::Clear()
{
	DirtyPools.Reset();
	Settling.Reset();
	Slots.Reset();
	FreeSlots.Reset();
	for (FPool& Pool : Pools)
	{
		Pool.DirtySlots.Reset();
		Pool.bInDirtyList = false;
		if (UInstancedStaticMeshComponent* Comp = Pool.Comp.Get())
		{
			if (Comp->GetInstanceCount() > 0) Comp->ClearInstances();
		}
	}
}

int32 FTowerArt::PickLod(double InDistCm, int32 InCurrentLod)
{
	if (InCurrentLod <= 0)
	{
		if (InDistCm > 15400.0) return 2;
		if (InDistCm > 6200.0) return 1;
		return 0;
	}
	if (InCurrentLod == 1)
	{
		if (InDistCm > 15400.0) return 2;
		if (InDistCm < 5800.0) return 0;
		return 1;
	}
	if (InDistCm < 5800.0) return 0;
	if (InDistCm < 14600.0) return 1;
	return 2;
}

int32 FTowerArt::FindOrCreatePool(UStaticMesh* InMesh, int32 InLod)
{
	if (!InMesh) return INDEX_NONE;
	const int32 NumLods = FMath::Max(InMesh->GetNumLODs(), 1);
	const int32 ClampedLod = NumLods > 1 ? FMath::Clamp(InLod, 0, NumLods - 1) : 0;
	const FPoolKey Key{ InMesh, ClampedLod };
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

	UInstancedStaticMeshComponent* Comp = NewObject<UInstancedStaticMeshComponent>(OwnerPtr);
	Comp->SetMobility(EComponentMobility::Movable);
	Comp->SetStaticMesh(MeshPtr);
	Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Comp->SetGenerateOverlapEvents(false);
	Comp->SetCanEverAffectNavigation(false);
	Comp->SetCastShadow(true);
	if (InPool.bHasPrev) Comp->SetHasPerInstancePrevTransforms(true);
	if (InPool.NumLods > 1) Comp->ForcedLodModel = InPool.Lod + 1;
	Comp->SetUsingAbsoluteLocation(true);
	Comp->SetUsingAbsoluteRotation(true);
	Comp->SetUsingAbsoluteScale(true);
	Comp->SetupAttachment(OwnerPtr->GetRootComponent());
	Comp->SetWorldTransform(FTransform::Identity);
	Comp->RegisterComponent();
	InPool.Comp = Comp;
}

void FTowerArt::EnablePrevTransforms(FPool& InPool)
{
	if (InPool.bHasPrev) return;
	InPool.bHasPrev = true;
	if (UInstancedStaticMeshComponent* Comp = InPool.Comp.Get())
	{
		Comp->SetHasPerInstancePrevTransforms(true);
		Comp->MarkRenderStateDirty();
	}
}

int32 FTowerArt::Add(UStaticMesh* InMesh, int32 InLod, const FTransform& InWorldTransform, bool bInDynamic)
{
	const int32 PoolIdx = FindOrCreatePool(InMesh, InLod);
	if (PoolIdx == INDEX_NONE) return InvalidHandle;
	FPool& Pool = Pools[PoolIdx];
	if (bInDynamic && !Pool.bHasPrev) EnablePrevTransforms(Pool);
	UInstancedStaticMeshComponent* Comp = Pool.Comp.Get();
	if (!Comp) return InvalidHandle;

	const FPrimitiveInstanceId NewId = Comp->AddInstanceById(InWorldTransform, false);
	if (!NewId.IsValid()) return InvalidHandle;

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
	return SlotIdx;
}

void FTowerArt::Update(int32 InHandle, const FTransform& InWorldTransform, bool bAllowPrev)
{
	if (!Slots.IsValidIndex(InHandle)) return;
	FSlot& Slot = Slots[InHandle];
	if (!Slot.bAlive || !Pools.IsValidIndex(Slot.Pool)) return;

	if (Slot.LastTf.GetTranslation().Equals(InWorldTransform.GetTranslation(), 0.02)
		&& Slot.LastTf.GetRotation().Equals(InWorldTransform.GetRotation(), 0.0005)
		&& Slot.LastTf.GetScale3D().Equals(InWorldTransform.GetScale3D(), 0.0005))
	{
		return;
	}

	FPool& Pool = Pools[Slot.Pool];
	if (bAllowPrev)
	{
		Slot.bEverDynamic = true;
		if (!Pool.bHasPrev) EnablePrevTransforms(Pool);
	}
	if (!Slot.bDirty)
	{
		Slot.PrevTf = Slot.LastTf;
		Slot.bDirty = true;
		Pool.DirtySlots.Add(InHandle);
		if (!Pool.bInDirtyList)
		{
			Pool.bInDirtyList = true;
			DirtyPools.Add(Slot.Pool);
		}
	}
	Slot.LastTf = InWorldTransform;
	Slot.MovedFrame = GFrameCounter;
	if (Pool.bHasPrev && !Slot.bSettling)
	{
		Slot.bSettling = true;
		Settling.Add(InHandle);
	}
}

void FTowerArt::Remove(int32& InHandle)
{
	const int32 SlotIdx = InHandle;
	InHandle = InvalidHandle;
	if (!Slots.IsValidIndex(SlotIdx)) return;
	FSlot& Slot = Slots[SlotIdx];
	if (!Slot.bAlive) return;

	if (Pools.IsValidIndex(Slot.Pool))
	{
		if (UInstancedStaticMeshComponent* Comp = Pools[Slot.Pool].Comp.Get())
		{
			if (Comp->IsValidId(Slot.InstanceId))
			{
				Comp->RemoveInstancesById(MakeArrayView(&Slot.InstanceId, 1), false);
			}
		}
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
	const bool bDyn = Slot.bEverDynamic;
	Remove(InHandle);
	if (MeshPtr) InHandle = Add(MeshPtr, TargetLod, SavedTf, bDyn);
}

void FTowerArt::EndFrame()
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_TowerArt_EndFrame);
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
		if (!Pools.IsValidIndex(Slot.Pool) || !Pools[Slot.Pool].bHasPrev)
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
}
