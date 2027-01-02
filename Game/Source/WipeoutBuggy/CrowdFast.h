#pragma once

#include "CoreMinimal.h"
#include "CrowdLookups.h"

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
		uint8 Flags; // See CrowdSpacing in CrowdFast.cpp.
	};

	/** Between fight steps a worker can build both grids and sum the pushes from ordinary neighbours.
	 * It owns only numbers. Attack decisions, bosses and movement still use the live step. */
	struct FSpacing
	{
		TArray<FSepItem> Items;
		FCrowdCells<300> Cells;
		FCrowdCells<1200, 256, 4> WideCells;
		TArray<FVector2f> Sums;
		TArray<uint8> Redo;
		float MaxHalfRoom = 0.f;
		bool bUsedGrids = false;

		void Calculate();
		bool TakeGrids(ACrowd& Crowd);
		bool CheckNeighbours(const ACrowd& Crowd, const TArray<FSepItem>& Live);
	};
	static inline bool bPrepareSpacing = false;
	static inline uint64 StatJobs = 0, StatPreparedSteps = 0, StatReusedPushes = 0;
	static void PrepareSpacing(ACrowd& Crowd, float Personal);

	struct FDrawPrep
	{
		FTransform Tf, Was;
		float Data[9];
		float Keep = 1.f;
		float LiftZ = 0.f;
		int32 Model = 0, Lod = 0;
		bool bSkip = true;
		bool bFront = true;
		bool bFixup = false;
		bool bSpecialJob = false;
		bool bHeldBlob = false;
	};

	/** Diagnostic counters: how many surfers entered StepCrowd vs fell back to serial Move() (and specifically height misses). */
	static inline uint64 StatStepCount = 0;
	static inline uint64 StatSurferSteps = 0;
	static inline uint64 StatSerialSteps = 0;
	static inline uint64 StatHeightMisses = 0;
	/** Only for tests: nobody else reads these numbers, so nothing is counted until somebody has set them to zero. */
	static inline bool bCounts = false;
	static void ResetStats() { bCounts = true; StatJobs = StatPreparedSteps = StatReusedPushes = 0; StatStepCount = 0; StatSurferSteps = 0; StatSerialSteps = 0; StatHeightMisses = 0; }

	static void StepCrowd(ACrowd& Crowd, float Dt, float Personal, float TankRing, bool bHasCar, const FVector& CarAt, bool bHasChains, bool bHasNorbert, TArray<FSepItem>& Scratch, TArray<FVector2f>& OutAway, TArray<uint8>& OutSerial, FSpacing* Prepared);
	static void DrawCrowd(ACrowd& Crowd, float Dt, TArray<FDrawPrep>& Scratch);
};
