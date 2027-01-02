#pragma once

#include "CoreMinimal.h"

/**
 * Moves Unreal's background workers, audio decoding, and streaming onto Apple Silicon's Efficiency (E) cores on iOS
 * using pthread QoS (QOS_CLASS_UTILITY / QOS_CLASS_BACKGROUND).
 *
 * Three groups are independently switchable at startup (and live in F1 > Phone sleep) so the Mac measurement
 * agent can test each one in isolation from a single build:
 *   -PhoneCoresWorkers=0|1      (and -PhoneFgWorkers=1|2)  TaskGraph bg workers, bg pool QoS, foreground worker count
 *   -PhoneCoresSound=0|1        (and -PhoneCoresAudioThread=0|1)  AudioThread.UseBackgroundThreadPool (decoding only, never mixing)
 *   -PhoneCoresStreaming=0|1    r.Streaming.UseBackgroundThreadPool, scan cadence, GIOThreadPool Utility QoS
 *   -PhoneCoresLoadBoost=0|1    (or -NoPhoneCoresLoadBoost) keep workers/IO at normal priority during boot, map load, settle, and FlushAsyncLoading
 *
 * Complete no-op on PC, Mac editor, and the Linux harness.
 */
struct FPhoneCores
{
	/** Group A: TaskGraph background workers + GBackgroundPriorityThreadPool E-core QoS. */
	static inline bool bWorkers = true;
	/** Group B: Route audio decoding (not mixing!) onto GBackgroundPriorityThreadPool. */
	static inline bool bSound = true;
	/** Group C: Route texture streaming & GIOThreadPool onto E-core Utility QoS. */
	static inline bool bStreaming = true;
	/** Keep background workers and IO pool at normal priority during boot, map loads, settle, and FlushAsyncLoading to prevent OodleLZ priority inversion. */
	static inline bool bLoadBoost = true;
	/** 0 = Utility (prefers E-cores, safe for audio decode/IO), 1 = Background (strictly E-cores for bg pool). */
	static inline int32 BgPoolQosMode = 0;
	/** Off by default so AudioThread command submission stays at Normal priority (zero crackle risk); enable with -PhoneCoresAudioThread=1 or F1. */
	static inline bool bAudioThreadUtility = false;
	/** Desired foreground worker count on iOS (1 or 2). Applied at startup if -PhoneFgWorkers= is passed. */
	static inline int32 ForegroundWorkers = 1;

	/** Re-applies QoS classes and runtime CVars for the enabled groups (safe from game thread). */
	static void Apply();
	/** Restores default QoS and runtime CVars when toggled off. */
	static void Restore();
	/** True while workers/IO are temporarily boosted to normal priority for loading. */
	static bool IsLoadingBoosted();
	/** Human-readable status for F1 > Phone sleep. */
	static FString Summary();
};
