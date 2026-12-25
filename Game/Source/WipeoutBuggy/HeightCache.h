#pragma once

#include "CoreMinimal.h"
#include "CrowdLookups.h"
#include <atomic>

class ARoundGame;
class FWalkGrid;
class UWorld;
class FRoadMap;

/**
 * One shared 1 m ground-height cache for the whole round: used by ACrowd::Ground,
 * AArsenal::Floor/FloorAndSlope, and StripFx splashes.
 *
 * - Keeps a flat 1 m base layer ({ Z, ClearTop }) over the map's playable bounds for
 *   the 98%+ of cells with open sky above a single surface, and falls back to a
 *   compact sparse map keyed by (CellX, CellY, 2 m Level) only where bridges, arches,
 *   decks, or overhangs create multiple surfaces (or outside the map box).
 * - Pre-seeded at round start from FWalkGrid::Fine.Z on proven flat/planar open cells
 *   with zero raytraces; the rest warms a few cells at a time on calm frames only.
 * - Comes switched off. F1 ("SharedHeights") switches it on live, in place of the separate
 *   caches and per-splash traces, for A/B testing in the same build.
 */
class FHeightCache
{
public:
	/**
	 * F1 "What costs speed", "SharedHeights": OFF as the game comes. Crowd, Arsenal and StripFx then use their own caches and traces.
	 * It was on before, and on Ski Lift new surfers then started inside the mountain: asked from far above the ground (Crowd's Ground(P, 1500)),
	 * the shared map answers with a lower floor than the road they belong on. `-SpeedOn=SharedHeights=1` or the F1 line switch it on.
	 */
	static inline bool bEnabled = false;

	struct FMissReasons
	{
		uint64 Unknown = 0;
		uint64 AboveClear = 0;
		uint64 BelowBase = 0;
		uint64 MultiNoLevel = 0;
		uint64 MultiHole = 0;
		uint64 OutsideBase = 0;
	};

	struct FStats
	{
		int32 BaseCells = 0;
		int32 SeededCells = 0;
		int32 TracedBaseCells = 0;
		int32 MultiCells = 0;
		int32 WarmPending = 0;
		int32 SparseCellCount = 0;
		int32 SparseHoleCount = 0;
		size_t Bytes = 0;
	};

	struct FDiffRecord
	{
		FString Category;
		FVector2f At = FVector2f::ZeroVector;
		float FromZ = 0.f;
		float OldZ = 0.f;
		float NewZ = 0.f;
		float DiffCm = 0.f;
		bool bSeeded = false;
	};

	struct FTestReport
	{
		FName MapName;
		int32 TotalSpots = 0;
		int32 SkippedSteepCliffs = 0;
		int32 Over5Cm = 0;
		int32 CrowdSpots = 0;
		int32 CrowdOver5Cm = 0;
		int32 SeededHits = 0;
		int32 TracedHits = 0;
		int32 SplashSpots = 0;
		int32 SplashOver5Cm = 0;
		float MaxDiffCm = 0.f;
		float P99DiffCm = 0.f;
		float CrowdMaxDiffCm = 0.f;
		float SplashMaxDiffCm = 0.f;
		/** Every cell the walking grid filled, against three rays from its own height, before any warming. NearTank must be 0: the grid doesn't know the hump over the garage's logs. */
		int32 SeedsChecked = 0;
		int32 SeedsOver5Cm = 0;
		int32 SeedsOver5CmOnRoads = 0;
		int32 SeedsNearTank = 0;
		float SeedWorstCm = 0.f;
		/** Airport only, filled in by -ProofTest=heights once Flight 9 stands: cells of the round's own map that are more than 50 cm above what a ray from the sky finds. Must be 0, -1 when not looked at. */
		int32 PlaneRaisedCells = -1;
		float PlaneMostCm = 0.f;
		FStats CacheStats;
		/** Real mismatches (> 5 cm) against exact uncached reference traces. */
		TArray<FDiffRecord> WorstDiffs;
		/** Spots where old flat ACrowd::Ground (FromZ+300) differed > 5 cm (typically overhang/roof hits). */
		TArray<FDiffRecord> OldCrowdDiffs;
	};

	FHeightCache() = default;
	FHeightCache(const FHeightCache&) = delete;
	FHeightCache& operator=(const FHeightCache&) = delete;
	~FHeightCache();

	/** RAII scope held by parallel worker loops (e.g. FCrowdFast::StepCrowd) to assert no concurrent writes. */
	struct FReadGuard
	{
		const FHeightCache* Cache = nullptr;
		explicit FReadGuard(const FHeightCache* InCache) : Cache(InCache)
		{
			if (Cache) Cache->ParallelReaders.fetch_add(1, std::memory_order_acquire);
		}
		~FReadGuard()
		{
			if (Cache) Cache->ParallelReaders.fetch_sub(1, std::memory_order_release);
		}
		FReadGuard(const FReadGuard&) = delete;
		FReadGuard& operator=(const FReadGuard&) = delete;
	};

	/** Registers/unregisters this cache for StripFx lookups on InWorld. */
	void Bind(const UWorld* InWorld);
	void Unbind();
	static FHeightCache* For(const UWorld* InWorld);

	/** Allocates base bounds, seeds proven exact cells from InGrid, and queues priority cells for calm-frame warming. */
	void Setup(const FWalkGrid& InGrid, const FRoadMap& InMap, float InSkyTop = 7000.f, bool bInSeed = true);
	/** Drops cached heights inside RadiusCm of InCenter (e.g. Airport Flight 9), then re-seeds clean cells from InGrid if supplied. */
	void ForgetArea(const FVector2f& InCenter, float InRadiusCm, const FWalkGrid* InGrid = nullptr, const FVector2f& InTank = FVector2f::ZeroVector);
	/** Drops all cached heights and re-seeds from InGrid if supplied. */
	void ForgetAll(const FWalkGrid* InGrid = nullptr, const FVector2f& InTank = FVector2f::ZeroVector);

	/** Traces at most InMaxCells priority cells when bCalmFrame is true. */
	void WarmStep(const UWorld* InWorld, bool bCalmFrame, int32 InMaxCells);
	/**
	 * Ready-phase parallel pre-warmer: runs read-only static-scene line traces in ParallelFor
	 * batches up to InBudgetSec (e.g. 1 ms) and InMaxCellsPerFrame, committing writes on the game thread.
	 * Never called while a wave is running.
	 */
	void WarmParallel(const UWorld* InWorld, double InBudgetSec = 0.001, int32 InMaxCellsPerFrame = 512);

	/**
	 * Thread-safe, strictly read-only 1 m quad lookup for parallel workers (FCrowdFast::StepCrowd).
	 * Never traces and never mutates any member.
	 * Returns false if any corner is missing for InFromZ (caller falls back to serial).
	 */
	bool TryQuad(int32 InCellI, int32 InCellJ, float InFromZ,
		float& OutH00, float& OutH10, float& OutH01, float& OutH11) const;
	/** Thread-safe, strictly read-only height lookup at InAt (never traces, never mutates). */
	bool TryHeightReadOnly(const FVector2f& InAt, float InFromZ, bool bBed, float& OutZ) const;

	/** Bilinear 1 m cell quad lookup (same contract as AArsenal::SampleFloorQuad). */
	void SampleQuad(const UWorld* InWorld, const FVector2f& InAt, float InFromZ,
		float& OutH00, float& OutH10, float& OutH01, float& OutH11, float& OutFx, float& OutFy, bool bInUpToGround = false) const;
	/**
	 * Ground height at InAt looking down from InFromZ. Clamps to AMovingWater::SwimZ unless bBed is true.
	 * bInUpToGround is for people: whoever got into a mountain, with nothing at all below, gets the ground above and comes out again. Without it the answer there is InFromZ.
	 */
	float Height(const UWorld* InWorld, const FVector2f& InAt, float InFromZ, bool bBed = false, bool bInUpToGround = false) const;
	/** Ground height plus local 1 m quad slope (same contract as AArsenal::FloorAndSlope). */
	float HeightAndSlope(const UWorld* InWorld, const FVector2f& InAt, float InFromZ, FQuat& OutSlope, bool bBed = false) const;
	/**
	 * Bed height for StripFx::Standing; returns false when no static surface was hit under InAt.
	 * bOutUneven says that the square metre's four corners are more than UnevenCm apart (a step, a kerb, an edge). There the answer is only
	 * the average of a slope that isn't one, and whoever needs the exact spot sends a ray.
	 */
	bool TrySurface(const UWorld* InWorld, const FVector2f& InAt, float InFromZ, float& OutZ, bool* bOutUneven = nullptr) const;
	static constexpr float UnevenCm = 10.f;
	/** No ray of the map looks deeper than this. Ground below it, like the Moon's low plains, isn't in the map. */
	static constexpr float DeepestCm = -1200.f;

	struct FSeedCheck { int32 Checked = 0, Over5Cm = 0, Over5CmOnRoads = 0, NearTank = 0; float WorstCm = 0.f; };
	/** Holds every cell that still has the walking grid's height against three rays from that height. For tests, it sends three rays per cell. */
	FSeedCheck CheckSeeds(const UWorld* InWorld, const FRoadMap& InMap) const;
	/** How many single-surface cells around InCenter are more than InMoreThanCm above what a ray from the sky finds. For tests. */
	int32 CountRaised(const UWorld* InWorld, const FVector2f& InCenter, float InRadiusCm, float InMoreThanCm, float& OutMostCm) const;

	size_t MemoryBytes() const;
	FStats Stats() const;
	FMissReasons MissReasons() const;
	void ResetMissReasons() const;
	bool HasBase() const { return !Base.IsEmpty(); }

	/** Low-level 3-point median trace for one integer-metre cell (shared with accuracy tests). */
	static float TraceCellExact(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InTopZ, float InFallbackZ, bool& bOutAllHit, int32& OutHitCount, float& OutMaxHit);
	/** Compares the shared cache against direct traces across random + targeted spots (bridges, ramps, landings, ship, edges). */
	static FTestReport RunAccuracyTest(UWorld* InWorld, ARoundGame* InRound, int32 InNumRandom = 4000, int32 InSeed = 1);

private:
	struct FCell
	{
		float Z = UnknownZ;
		float ClearTop = -1e30f;
	};

	static constexpr float UnknownZ = 1e30f;
	static constexpr float MultiZ = -1e30f;
	static constexpr float LevelStepCm = 200.f;
	static constexpr float LevelMarginCm = 120.f;
	static constexpr float WalkGridHeadroomCm = 160.f;
	static constexpr float MinBelowBaseCm = 150.f;
	/** Around the water tank nothing is taken from the walking grid. The hump over the garage's logs ends 21.9 m from the tank's middle. */
	static constexpr float TankRingCm = 2300.f;

	static int32 LevelOf(float InZ) { return FMath::FloorToInt(InZ / LevelStepCm); }
	static float TopOfLevel(int32 InLevel) { return float(InLevel + 1) * LevelStepCm + LevelMarginCm; }
	/** Exclusive upper bound on FromZ guaranteed to have TopOfLevel(LevelOf(FromZ)) <= InTopZ (zero dead zone, zero next-level bleed). */
	static float MaxProvenFromZ(float InTopZ) { return InTopZ - LevelMarginCm; }

	static uint64 PackSparseKey(int32 InCellX, int32 InCellY, int32 InLevel)
	{
		const uint64 UX = uint64(uint32(InCellX + 0x400000)) & 0xFFFFFFULL;
		const uint64 UY = uint64(uint32(InCellY + 0x400000)) & 0xFFFFFFULL;
		const uint64 UL = uint64(uint32(InLevel + 0x8000)) & 0xFFFFULL;
		return (UL << 48) | (UX << 24) | UY;
	}
	static void UnpackSparseXY(uint64 InKey, int32& OutCellX, int32& OutCellY)
	{
		OutCellX = int32((InKey >> 24) & 0xFFFFFFULL) - 0x400000;
		OutCellY = int32(InKey & 0xFFFFFFULL) - 0x400000;
	}

	int32 BaseIndex(int32 InCellX, int32 InCellY) const
	{
		const int32 RelX = InCellX - BaseMinX;
		const int32 RelY = InCellY - BaseMinY;
		if (uint32(RelX) >= uint32(BaseW) || uint32(RelY) >= uint32(BaseH)) return INDEX_NONE;
		return RelY * BaseW + RelX;
	}

	bool TryCellReadOnly(int32 InCellX, int32 InCellY, float InFromZ, int32 InLevel, float& OutZ) const;
	void AssertNoParallelReaders() const;

	bool TrySeedCell(const FWalkGrid& InGrid, int32 InCellX, int32 InCellY, const FVector2f& InTank, float& OutSeedZ) const;
	void SeedRegion(const FWalkGrid& InGrid, const FVector2f& InTank, int32 InMinX, int32 InMaxX, int32 InMinY, int32 InMaxY);
	void BuildWarmQueue(const FWalkGrid& InGrid, const FRoadMap& InMap);

	float SampleCell(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InFromZ, bool* bOutHit = nullptr, bool* bOutSeeded = nullptr, bool bInUpToGround = false) const;
	float SampleSparse(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InFromZ, int32 InLevel, float InTopZ, bool* bOutHit) const;
	void StoreSparseLevels(int32 InCellX, int32 InCellY, int32 InLevel, float InTopZ, float InMidZ, float InMaxHit) const;
	/** bOldSeeded: the old value came from the walking grid, so it's measured from its own height before it's kept. */
	void PromoteToMulti(const UWorld* InWorld, int32 InCellX, int32 InCellY, float InOldZ, float InOldClearTop, bool bOldSeeded, int32 InNewLevel, float InNewTopZ, float InNewMidZ, float InNewMaxHit, bool bNewAllHit) const;

	const UWorld* BoundWorld = nullptr;
	int32 BaseMinX = 0;
	int32 BaseMinY = 0;
	int32 BaseW = 0;
	int32 BaseH = 0;
	float SkyTop = 7000.f;
	mutable TArray<FCell> Base;
	mutable TArray<uint8> BaseSeeded; // 1 when Base[i] came from WalkGrid seed (for stats/tests)
	/** Compact per-cell multi-level storage for bridges/overhangs/out-of-bounds (~16 B/entry instead of 16 KB blocks). */
	mutable TMap<uint64, float> SparseCells;
	mutable TMap<uint64, FGroundHeights::FHoles> SparseHoles;
	mutable std::atomic<int32> ParallelReaders{ 0 };
	mutable std::atomic<uint64> MissUnknown{ 0 };
	mutable std::atomic<uint64> MissAboveClear{ 0 };
	mutable std::atomic<uint64> MissBelowBase{ 0 };
	mutable std::atomic<uint64> MissMultiNoLevel{ 0 };
	mutable std::atomic<uint64> MissMultiHole{ 0 };
	mutable std::atomic<uint64> MissOutsideBase{ 0 };

	TArray<int32> WarmQueue;
	int32 WarmCursor = 0;
};
