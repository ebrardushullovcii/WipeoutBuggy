#pragma once

#include "CoreMinimal.h"

/**
 * Real Apple Silicon / UE CPU optimizations targeted from M3 Instruments profiles.
 * Every idea has its own CLI switch and live F1 toggle (F1 > Real CPU) so the builder
 * can pack several at once and A/B measure each one individually.
 *
 * Defaults: all switches start ON. Pass -NoRealCpu to turn the whole set off, then
 * turn individual ideas on with -Real<Name>=1 (or disable individual ones with -Real<Name>=0).
 */
struct FPhoneRealCpu
{
	/** 1A: keep rising-water floaters in Chaos Dynamic bucket and check per-instance car proximity for ISM floaters. */
	static inline bool bChaosFloaters = true;
	/** 1A: keep live-toggling tower solids (Kicker KK_Col_Body, Norbert) Movable instead of Static. */
	static inline bool bChaosTowers = true;
	/** 1A: set p.Chaos.AccelerationStructureIsolateQueryOnlyObjects=1 before physics scene creation. */
	static inline bool bChaosIsolateQuery = true;
	/** 1B: sleep loose race debris faster and immediately when far from the car. */
	static inline bool bRaceLooseSleep = true;
	/** 1B: skip CCD on AI race rivals and disable Top capsule collision while upright and grounded. */
	static inline bool bRaceRivalLean = true;
	/** 2: cache FDataRow::Name, TowerSquares rows/amounts, hot FNames, and MaxAct::Hear per tick. */
	static inline bool bHotNames = true;
	/** 2: compute visual SlopeQuat via single FloorAndSlope quad instead of 4 separate Floor() calls. */
	static inline bool bFastSlope = true;
	/** 3: run end-of-frame component render updates inline on GameThread (AllowAsyncRenderThreadUpdates=0). */
	static inline bool bSyncEofUpdates = true;
	/** 3: avoid waking workers for GPUScene uploads (r.GPUScene.ParallelUpdate=0). */
	static inline bool bSerialGpuScene = true;
	/** 3: reduce TaskGraph workers (default 1 FG + 1 BG) to cut FWaitingQueue::Park idle spinning. */
	static inline bool bFewWorkers = true;
	/** Worker counts when bFewWorkers is on (1..4). Override with -RealWorkersFg=N -RealWorkersBg=N. */
	static inline int32 WorkersFg = 1;
	static inline int32 WorkersBg = 1;
	/** r.GPUScene.ParallelUpdate value when bSerialGpuScene is on (0 = serial). Override with -RealGpuSceneParallel=N. */
	static inline int32 GpuSceneParallel = 0;

	/** Parses command-line flags once (or again on map load). */
	static void Refresh();
	/** Applies Chaos / render / task CVars for the current flags. */
	static void ApplyCVars();
	/** Applies worker counts to LowLevelTasks::FScheduler (real UE only). */
	static void ApplyWorkers();

	static FORCEINLINE void EnsureReady() { if (!bReady) Refresh(); }
	static FORCEINLINE bool ChaosFloaters() { EnsureReady(); return bChaosFloaters; }
	static FORCEINLINE bool ChaosTowers() { EnsureReady(); return bChaosTowers; }
	static FORCEINLINE bool ChaosIsolateQuery() { EnsureReady(); return bChaosIsolateQuery; }
	static FORCEINLINE bool RaceLooseSleep() { EnsureReady(); return bRaceLooseSleep; }
	static FORCEINLINE bool RaceRivalLean() { EnsureReady(); return bRaceRivalLean; }
	static FORCEINLINE bool HotNames() { EnsureReady(); return bHotNames; }
	static FORCEINLINE bool FastSlope() { EnsureReady(); return bFastSlope; }
	static FORCEINLINE bool SyncEofUpdates() { EnsureReady(); return bSyncEofUpdates; }
	static FORCEINLINE bool SerialGpuScene() { EnsureReady(); return bSerialGpuScene; }
	static FORCEINLINE bool FewWorkers() { EnsureReady(); return bFewWorkers; }

private:
	static inline bool bReady = false;
};

/** Uses a cached FName when FPhoneRealCpu::HotNames() is on, or parses the literal each call when off for clean A/B measurements. */
#define WB_HOT_NAME(Literal) (FPhoneRealCpu::HotNames() ? ([]() -> FName { static const FName Cached(Literal); return Cached; }()) : FName(Literal))
