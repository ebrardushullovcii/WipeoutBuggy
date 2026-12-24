#pragma once

#include "CoreMinimal.h"
#include "InstanceDataTypes.h"

class AActor;
class UInstancedStaticMeshComponent;
class UStaticMesh;

/** Camera snapshot taken once per frame in ARoundGame::Tick for tower LOD and distance throttling. */
struct FTowerView
{
	FVector CamLoc = FVector::ZeroVector;
	FVector CamForward = FVector::ForwardVector;
	uint64 Frame = 0;
	bool bHasCam = false;
};

/**
 * Shared instanced renderer for all standing towers' visual pieces.
 * Identical piece meshes across every tower share one UInstancedStaticMeshComponent per (Mesh, Lod),
 * updated in coalesced batches per pool without recreating render proxies and untouched when parts do not move.
 */
class FTowerArt
{
public:
	static constexpr int32 InvalidHandle = INDEX_NONE;
	/** Off gives every part a component of its own again (F1 > Speed test), works live. */
	static inline bool bEnabled = true;
	/** Slows down animation updates for towers far away or behind the camera (F1 > Speed test), works live. */
	static inline bool bThrottleFar = true;

	FTowerArt() = default;
	void Setup(AActor* InOwner);
	/** Removes all live instances while keeping the pooled ISMCs for reuse across round restarts. */
	void Clear();

	/** Adds one visible piece instance and returns its handle. */
	int32 Add(UStaticMesh* InMesh, int32 InLod, const FTransform& InWorldTransform, bool bInDynamic = false);
	/** Queues a piece transform update only if its transform changed meaningfully. Flushed in EndFrame(). */
	void Update(int32 InHandle, const FTransform& InWorldTransform, bool bAllowPrev = true);
	/** Removes a piece instance cleanly (swap-removed from its ISMC) and resets InHandle to InvalidHandle. */
	void Remove(int32& InHandle);
	/** Switches an existing piece instance to another LOD pool (no-op if the mesh has 1 LOD or LOD matches). */
	void SetLod(int32& InHandle, int32 InNewLod);

	/** Call once per frame after all towers animate: flushes coalesced transform batches and settles velocity vectors. */
	void EndFrame();

	/** Distance thresholds matching build_round.py's 60 m / 150 m tower LODs, with hysteresis in cm. */
	static int32 PickLod(double InDistCm, int32 InCurrentLod);

private:
	struct FPoolKey
	{
		TWeakObjectPtr<UStaticMesh> Mesh;
		int32 Lod = 0;

		bool operator==(const FPoolKey& Other) const { return Mesh == Other.Mesh && Lod == Other.Lod; }
		friend uint32 GetTypeHash(const FPoolKey& Key) { return HashCombineFast(GetTypeHash(Key.Mesh), GetTypeHash(Key.Lod)); }
	};

	struct FPool
	{
		TWeakObjectPtr<UStaticMesh> Mesh;
		TWeakObjectPtr<UInstancedStaticMeshComponent> Comp;
		int32 Lod = 0;
		int32 NumLods = 1;
		bool bHasPrev = false;
		bool bInDirtyList = false;
		TArray<int32> DirtySlots;
	};

	struct FSlot
	{
		int32 Pool = INDEX_NONE;
		FPrimitiveInstanceId InstanceId;
		FTransform LastTf = FTransform::Identity;
		FTransform PrevTf = FTransform::Identity;
		uint64 MovedFrame = 0;
		bool bAlive = false;
		bool bDirty = false;
		bool bSettling = false;
		bool bEverDynamic = false;
	};

	int32 FindOrCreatePool(UStaticMesh* InMesh, int32 InLod);
	void EnsureComponent(FPool& InPool);
	void EnablePrevTransforms(FPool& InPool);

	TWeakObjectPtr<AActor> Owner;
	TMap<FPoolKey, int32> PoolMap;
	TArray<FPool> Pools;
	TArray<FSlot> Slots;
	TArray<int32> FreeSlots;
	TArray<int32> DirtyPools;
	TArray<int32> Settling;
	TArray<TPair<int32, int32>> FlushItems;
	TArray<FTransform> TmpNow, TmpPrev;
};
