#pragma once

#include "CoreMinimal.h"

class ACrowd;

/** Per-surfer scratch and lock-free parallel helpers for ACrowd::Advance and ACrowd::Draw. */
struct FCrowdFast
{
	/** Switchable at runtime in F1 ("What costs speed") and -SpeedCompare=CrowdFast. */
	static inline bool bEnabled = true;

	struct FSepItem
	{
		float X, Y, HalfRoom;
		int32 Id;
		uint8 Flags; // bit 0: active collidable, bit 1: flies, bit 2: boss, bit 3: wants separation
	};

	struct FDrawPrep
	{
		FTransform Tf, Was;
		float Data[9];
		int32 Model = 0, Lod = 0;
		bool bSkip = true;
		bool bFront = true;
		bool bFixup = false;
		bool bSpecialJob = false;
	};

	/** Diagnostic counters: how many surfers entered StepCrowd vs fell back to serial Move() (and specifically height misses). */
	static inline uint64 StatStepCount = 0;
	static inline uint64 StatSurferSteps = 0;
	static inline uint64 StatSerialSteps = 0;
	static inline uint64 StatHeightMisses = 0;
	/** Only for tests: nobody else reads these numbers, so nothing is counted until somebody has set them to zero. */
	static inline bool bCounts = false;
	static void ResetStats() { bCounts = true; StatStepCount = 0; StatSurferSteps = 0; StatSerialSteps = 0; StatHeightMisses = 0; }

	static void StepCrowd(ACrowd& Crowd, float Dt, float Personal, float TankRing, bool bHasCar, const FVector& CarAt, bool bHasChains, bool bHasNorbert, TArray<FSepItem>& Scratch, TArray<FVector2f>& OutAway, TArray<uint8>& OutSerial);
	static void DrawCrowd(ACrowd& Crowd, float Dt, TArray<FDrawPrep>& Scratch);
};
