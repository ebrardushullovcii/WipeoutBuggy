#pragma once

#include "CoreMinimal.h"

/**
 * Moves Unreal's background workers, thread pools, audio command/decode workers, and streaming helpers
 * onto Apple Silicon's Efficiency (E) cores on iOS using pthread QoS (QOS_CLASS_UTILITY / QOS_CLASS_BACKGROUND).
 *
 * Unreal's FRunnableThreadApple only sets SCHED_RR + sched_priority and never sets Darwin QoS, leaving
 * background workers on Performance (P) cores (~7-8x the energy per task). Combined with
 * TaskGraph.UseDynamicPrioritization=0 in IOSEngine.ini, clearing SCHED_RR back to SCHED_OTHER and
 * setting QoS keeps background threads on E-cores without touching the installed engine.
 *
 * Complete no-op on PC, Mac editor, and the Linux harness.
 */
struct FPhoneCores
{
	/** 0 = Utility (prefers E-cores, safe for audio/IO), 1 = Background (strictly E-cores for bg pool). */
	static inline int32 BgPoolQosMode = 0;
	/** Also move Unreal's AudioThread (command dispatch, not CoreAudio's real-time IO thread) to Utility QoS. */
	static inline bool bAudioThreadUtility = true;
	/** Also move GIOThreadPool (asset streaming & decompression) to Utility QoS. */
	static inline bool bIoPoolUtility = true;

	/** Re-applies QoS classes to Unreal's background threads (safe to call from game thread, e.g. at boot or F1). */
	static void Apply();
	/** Restores default QoS when toggled off in F1. */
	static void Restore();
	/** Human-readable status for F1 > Phone sleep. */
	static FString Summary();
};
