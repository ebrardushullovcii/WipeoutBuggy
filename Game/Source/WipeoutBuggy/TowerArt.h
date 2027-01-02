#pragma once

#include "CoreMinimal.h"
#include "InstanceDataTypes.h"
#include "TowerSkin.h"

class AActor;
class UInstancedStaticMeshComponent;
class UStaticMesh;

/** Update cadence decision for one tower on the current frame. */
enum class ETowerStep : uint8
{
	/** Stay asleep this frame (behind camera, off-screen, or between synced far ticks). */
	Skip,
	/** Full-rate near update (emit TSR per-instance motion vectors). */
	StepNear,
	/** Synced mid/far/wake update (skip velocity smear and Frame N+1 settling pass). */
	StepSync,
};

/** Camera snapshot taken once per frame in ARoundGame::Tick for tower LOD, frustum sleeping and synced cadence. */
struct FTowerView
{
	FVector CamLoc = FVector::ZeroVector;
	FVector CamForward = FVector::ForwardVector;
	FVector CamRight = FVector::RightVector;
	FVector CamUp = FVector::UpVector;
	double TanHalfH = 1.35;
	double TanHalfV = 0.95;
	/** Screen-size LOD switch scale matching build_round.py (25 m / 65 m) for the current FOV, aspect, and r.StaticMeshLODDistanceScale. */
	double LodDistScale = 1.0;
	uint64 Frame = 0;
	bool bHasCam = false;
	bool bCameraCut = false;
	/** Synchronized time-based cadence ticks (20 Hz mid / 10 Hz far) so throttled towers don't stutter at high FPS or beat against FightBeat. */
	bool bMidTick = true;
	bool bFarTick = true;

	/** Evaluates distance, frustum visibility and synchronized (or phone screen-size staggered) update cadence for a tower. */
	ETowerStep Evaluate(const FVector& InCenter, double InRadiusCm, bool bAllowThrottle, bool bForceUpdate, bool& InOutWasCulled, double& OutDistCm, uint32 InStaggerId = 0, bool bKeepOffscreen = false) const;
};

/**
 * Shared instanced renderer for all standing towers' visual pieces.
 * Identical piece meshes within each 100 m x 100 m map cell share one UInstancedStaticMeshComponent per (Mesh, Lod, Cell),
 * keeping bounds tight for frustum/shadow culling, setting per-instance cull distances on small trim pieces,
 * updating in coalesced batches without recreating render proxies, and staying untouched when parts do not move.
 */
class FTowerArt
{
public:
	static constexpr int32 InvalidHandle = INDEX_NONE;
	/** Off gives every part a component of its own again (F1 > Speed test / wb.TowerGroups), works live. */
	static inline bool bEnabled = true;
	/** Slows down or sleeps visual updates for towers far away or behind the camera (F1 > Speed test / What costs speed), works live. */
	static inline bool bThrottleFar = true;
	/** Per-instance distance culling for tiny decorative tower pieces beyond 130-220 m (F1 > What costs speed), works live. */
	static inline bool bCullSmall = true;
	/** Splits tower ISMCs into 100 m grid cells for frustum culling & tight VSM bounds (keep true — disabling regresses +2.7–5.8 ms). */
	static inline bool bUseCells = true;
	/** Hides empty tower pools so FScene drops zero-instance proxies after upgrades, removals or LOD switches, works live. */
	static inline bool bHideEmpty = true;
	/** Promotes settled non-moving tower pools to VSM Static shadow caching (reverts to Auto on any change), works live. */
	static inline bool bStaticShadow = true;
	/** Instances standing tower base meshes through FTowerArt while keeping collision-only components hidden, works live. */
	static inline bool bInstanceBases = true;
	/** Instances tower FX beams/spots/flames cleanly and disables bogus sun shadows on glow/FX meshes, works live. */
	static inline bool bCleanTowerFx = true;
	/** True for pure light/glow/FX/decal tower meshes that should never cast sun shadows. */
	static bool IsNonShadowTowerFx(const UStaticMesh* InMesh);

	FTowerArt() = default;
	void Setup(AActor* InOwner);
	/** Removes all live instances while keeping the pooled ISMCs for reuse across round restarts. */
	void Clear();

	/** Adds one visible piece instance and returns its handle. */
	int32 Add(UStaticMesh* InMesh, int32 InLod, const FTransform& InWorldTransform, bool bInDynamic = false);
	/** Queues a piece transform update only if its transform changed meaningfully. Flushed in EndFrame(). */
	void Update(int32 InHandle, const FTransform& InWorldTransform, bool bEmitVelocity = true);
	/** Removes a piece instance cleanly (swap-removed from its ISMC) and resets InHandle to InvalidHandle. */
	void Remove(int32& InHandle);
	/** Switches an existing piece instance to another LOD pool (no-op if the mesh has 1 LOD or LOD matches). */
	void SetLod(int32& InHandle, int32 InNewLod);
	/** 1 is solid, less is see-through, see TowerFade.h. False while the graphics card isn't ready for that yet. A joined tower's parts are Skin.SetSeen's. */
	bool SetSeen(int32 InHandle, float InSeen);
	/** Gets the see-through twin of this part's group ready before anybody needs it. */
	void WarmSeen(int32 InHandle);

	/** Call once per frame after all towers animate: flushes coalesced transform batches and settles velocity vectors. */
	void EndFrame();
	/** Re-applies small-piece per-instance cull distances to all existing pools after bCullSmall toggles live. */
	void RefreshCullDistances();
	/** Migrates all live instances between cell-split pools and map-wide shared pools after bUseCells toggles live. */
	void RebuildPools();
	/** Syncs empty pool visibility across all existing pools after bHideEmpty toggles live. */
	void RefreshEmptyVisibility();
	/** How many parts the shared groups hold right now, and how many groups have any. Each such group is drawn on its own. For FTowerCount. */
	void Count(int32& OutParts, int32& OutGroups) const;
	/** Syncs VSM static shadow caching across all existing pools after bStaticShadow toggles live. */
	void RefreshStaticShadows();
	/** Syncs shadow flags on FX/glow tower pools after bCleanTowerFx toggles live. */
	void RefreshCleanTowerFx();

	/** Whole towers as one mesh. Its handles go through the same calls as those of single parts. */
	FTowerSkin Skin;

	/** Distance thresholds matching build_round.py's 25 m / 65 m per-part screen-size LODs, scaled by view FOV/aspect/CVar with hysteresis. */
	static int32 PickLod(double InDistCm, int32 InCurrentLod, double InLodDistScale = 1.0);

	/** Build camera only. Leave every instance and its driving visibility intact. */
	template<class F> void VisitMeshes(const F& Visit) const
	{
		for (const FPool& P : Pools) if (auto* C = P.Comp.Get()) Visit(C);
		Skin.VisitMeshes(Visit);
	}

private:
	static constexpr double CellSizeCm = 10000.0;
	static constexpr double CellHysteresisCm = 1000.0;

	static bool EffectiveUseCells();
	static int32 CellCoord(double InCoordCm) { return EffectiveUseCells() ? FMath::FloorToInt(InCoordCm / CellSizeCm) : 0; }

	struct FPoolKey
	{
		TWeakObjectPtr<UStaticMesh> Mesh;
		int32 Lod = 0;
		int32 CellX = 0;
		int32 CellY = 0;
		bool bThin = false;

		bool operator==(const FPoolKey& Other) const
		{
			return Mesh == Other.Mesh && Lod == Other.Lod && CellX == Other.CellX && CellY == Other.CellY && bThin == Other.bThin;
		}
		friend uint32 GetTypeHash(const FPoolKey& Key)
		{
			const uint32 H0 = HashCombineFast(GetTypeHash(Key.Mesh), GetTypeHash(Key.Lod));
			const uint32 H1 = HashCombineFast(GetTypeHash(Key.CellX), GetTypeHash(Key.CellY));
			return HashCombineFast(HashCombineFast(H0, H1), uint32(Key.bThin));
		}
	};

	struct FPool
	{
		TWeakObjectPtr<UStaticMesh> Mesh;
		TWeakObjectPtr<UInstancedStaticMeshComponent> Comp;
		int32 Lod = 0;
		int32 NumLods = 1;
		int32 CellX = 0;
		int32 CellY = 0;
		/** Wears the see-through paints. One such group for the whole map, because hardly anything is ever in it. */
		bool bThin = false;
		bool bHasPrev = false;
		bool bInDirtyList = false;
		bool bShadowCachedStatic = false;
		/** When a part of it last changed, in the app's seconds. */
		double LastMutatedAt = 0.0;
		bool bInStaticPending = false;
		TArray<int32> DirtySlots;
	};

	struct FSlot
	{
		int32 Pool = INDEX_NONE;
		FPrimitiveInstanceId InstanceId;
		FTransform LastTf = FTransform::Identity;
		FTransform PrevTf = FTransform::Identity;
		uint64 MovedFrame = 0;
		float Seen = 1.f;
		bool bAlive = false;
		bool bDirty = false;
		bool bSettling = false;
		bool bEverDynamic = false;
	};

	int32 FindOrCreatePool(UStaticMesh* InMesh, int32 InLod, int32 InCellX, int32 InCellY, bool bInThin = false);
	/** Moves a part into another group where it stands. */
	bool MoveSlot(int32 InSlot, int32 InPoolIdx);
	void EnsureComponent(FPool& InPool);
	void ApplyCullDistances(FPool& InPool);
	void EnablePrevTransforms(FPool& InPool);
	void SyncPoolVisibility(FPool& InPool);
	void MarkPoolMutated(FPool& InPool);
	void QueueStaticShadowCheck(int32 InPoolIdx);

	TWeakObjectPtr<AActor> Owner;
	TMap<FPoolKey, int32> PoolMap;
	TArray<FPool> Pools;
	TArray<FSlot> Slots;
	TArray<int32> FreeSlots;
	TArray<int32> DirtyPools;
	TArray<int32> Settling;
	TArray<int32> PendingStaticPools;
	TArray<TPair<int32, int32>> FlushItems;
	TArray<FTransform> TmpNow, TmpPrev;
	TMap<TWeakObjectPtr<UMaterialInterface>, TStrongObjectPtr<UMaterialInstanceDynamic>> ThinPaints;
};
