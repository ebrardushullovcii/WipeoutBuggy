#pragma once

#include "CoreMinimal.h"
#include "PhoneUnseen.h"

/**
 * Lock-free side cache for distant surfers whose poses, turning quaternions, and animation frames
 * are refreshed at 30 / 15 / 10 Hz in staggered turns on phones (Item 4).
 *
 * Threading model:
 * - Worker threads in FCrowdFast::DrawCrowd ONLY read entries strictly older than GFrameCounter.
 * - The game thread writes updated entries after workers join (or in ACrowd::Draw).
 * - Because reads require UpdatedFrame < GFrameCounter and off-turn reuses never overwrite the cache,
 *   ACrowd::DrawBothWays gets identical results on both passes of the same frame.
 */
struct FPhonePoseCache
{
	static constexpr int32 TableSize = 2048;
	static constexpr int32 TableMask = TableSize - 1;

	struct FEntry
	{
		int32 Id = -1;
		uint32 WorldHash = 0;
		uint32 Epoch = 0;
		uint64 UpdatedFrame = 0;
		FQuat FinalRot = FQuat::Identity;
		float FrameA = 0.f;
		float FrameB = 0.f;
		float BlendVal = 1.f;
		float Face = 0.f;
		float Keep = 1.f;
		float LiftZ = 0.f;
		int32 Lod = 0;
		uint8 bValid = 0;
	};

	static inline uint32 CurrentEpoch = 1;

	static FORCEINLINE void Reset()
	{
		++CurrentEpoch;
		if (CurrentEpoch == 0) CurrentEpoch = 1;
	}

	static FEntry* Table()
	{
		static FEntry Slots[TableSize];
		return Slots;
	}

	static FORCEINLINE uint32 HashWorld(const void* WorldPtr)
	{
		const uint64 P = reinterpret_cast<uint64>(WorldPtr);
		return uint32((P >> 4) ^ (P >> 24));
	}

	/** Squared-distance screen-size stride without sqrt (1=60Hz, 2=30Hz, 4=15Hz, 6=10Hz). */
	static FORCEINLINE int32 SurferStride(double DistSq, float SurferSize, double TanV)
	{
		const double S = (90.0 * double(SurferSize)) / FMath::Max(TanV, 0.2);
		const double D1 = S / 0.045;
		if (DistSq <= D1 * D1) return 1;
		const double D2 = S / 0.024;
		if (DistSq <= D2 * D2) return 2;
		const double D4 = S / 0.014;
		if (DistSq <= D4 * D4) return 4;
		return 6;
	}

	/** Read-only lookup safe from ParallelFor workers. Only returns entries from a strictly earlier frame. */
	static FORCEINLINE const FEntry* TryReuse(int32 SurferId, uint32 WorldHash, uint64 Frame, int32 Stride)
	{
		if (Stride <= 1 || FPhoneUnseen::IsTurn(uint32(SurferId), Frame, Stride)) return nullptr;
		const FEntry& E = Table()[uint32(SurferId) & TableMask];
		if (!E.bValid || E.Epoch != CurrentEpoch || E.Id != SurferId || E.WorldHash != WorldHash) return nullptr;
		if (E.UpdatedFrame >= Frame || (Frame - E.UpdatedFrame) > uint64(Stride + 2)) return nullptr;
		return &E;
	}

	/** Game-thread-only write for freshly evaluated distant surfers. */
	static FORCEINLINE void Store(int32 SurferId, uint32 WorldHash, uint64 Frame, const FQuat& FinalRot, float FrameA, float FrameB, float BlendVal, float Face, float Keep, int32 Lod, float LiftZ = 0.f)
	{
		FEntry& E = Table()[uint32(SurferId) & TableMask];
		E.Id = SurferId;
		E.WorldHash = WorldHash;
		E.Epoch = CurrentEpoch;
		E.UpdatedFrame = Frame;
		E.FinalRot = FinalRot;
		E.FrameA = FrameA;
		E.FrameB = FrameB;
		E.BlendVal = BlendVal;
		E.Face = Face;
		E.Keep = Keep;
		E.LiftZ = LiftZ;
		E.Lod = Lod;
		E.bValid = 1;
	}
};
