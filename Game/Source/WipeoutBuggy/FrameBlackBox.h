#pragma once

#include "CoreMinimal.h"
#include "FrameCost.h"

class FJsonObject;

/** Events that can coincide with or cause a slow frame. */
enum class EBlackBoxEvent : uint16
{
	None      = 0,
	Wave      = 1 << 0,
	Boss      = 1 << 1,
	Chest     = 1 << 2,
	Merge     = 1 << 3,
	Evolution = 1 << 4,
	Loading   = 1 << 5,
	Shader    = 1 << 6,
	GC        = 1 << 7,
	Menu      = 1 << 8,
	BgGpu     = 1 << 9,
};
ENUM_CLASS_FLAGS(EBlackBoxEvent);

/** One frame in the 10-second fixed-size ring buffer. Zero heap allocations. */
struct FBlackBoxFrame
{
	float TimeSec = 0.f;
	int32 Wave = 0;
	FVector3f Pos = FVector3f::ZeroVector;

	float FrameMs = 0.f;
	float GameMs = 0.f;
	float DrawMs = 0.f;
	float GpuMs = 0.f;
	float RhiMs = 0.f;
	float WaitMs = 0.f;
	float UnnamedMs = 0.f;
	float GcMs = 0.f;
	float Parts[FFrameCost::Num] = {};

	int32 Alive = 0;
	int32 Seen = 0;
	int32 Towers = 0;
	int32 Shots = 0;
	int32 Effects = 0;
	int32 Instances = 0;
	int32 Proxies = 0;
	int32 DrawCalls = 0;
	int32 Tris = 0;
	int32 ShaderPending = 0;
	float MemUsedMb = 0.f;
	float MemDeltaMb = 0.f;
	float BgGpuPct = 0.f;
	uint16 Events = 0;
};

/** One diagnosed slow moment (for spike log lines and the round's 20 worst moments). */
struct FBlackBoxMoment
{
	FBlackBoxFrame Peak;
	float NeighborFrameMs = 0.f;
	float NeighborGameMs = 0.f;
	float NeighborDrawMs = 0.f;
	float NeighborGpuMs = 0.f;
	int32 BurstFrames = 1;
	FString Reason;
	FString TopPart;
	FString BgGpuApp;
	float TopPartMs = 0.f;
	float TopPartDeltaMs = 0.f;
};

/** Context fed once per frame from PlayLog (all O(1) reads). */
struct FBlackBoxInput
{
	float TimeSec = 0.f;
	int32 Wave = 0;
	FVector Pos = FVector::ZeroVector;
	int32 Alive = 0;
	int32 Seen = 0;
	int32 Towers = 0;
	int32 Shots = 0;
	int32 Effects = 0;
	int32 Instances = 0;
	int32 Proxies = 0;
	uint16 Events = 0;
	bool bPaused = false;
	bool bSettled = true;
};

/**
 * Always-on, ultra-lightweight (<0.05 ms/frame) 10-second ring buffer + spike diagnoser.
 * Keeps the last 10+ seconds frame-by-frame, flags frames much slower than their neighbours
 * with a likely cause, and tracks full-round FPS distribution + the 20 worst moments.
 */
class FFrameBlackBox
{
public:
	static constexpr int32 RingSize = 4096; // power of 2: >10s even at 360+ fps
	static constexpr int32 RingMask = RingSize - 1;
	static constexpr int32 MaxWorstMoments = 20;

	/** Hooks Unreal's Pre/Post GC delegates once at module startup. */
	static void RegisterDelegates();
	static void UnregisterDelegates();

	/** Records an instantaneous gameplay event (merge, evolution, wave, chest, etc.) for the next recorded frame. */
	static void NoteEvent(EBlackBoxEvent Event);

	/** Configurable sensitivity (exposed in F1 > Your rounds). */
	static inline bool bEnabled = true;
	static inline float SpikeMultiplier = 1.85f;
	static inline float MinSpikeMs = 18.f;

	void Reset();

	/**
	 * Records one frame into the 10-second ring buffer in <0.005 ms on normal frames.
	 * Returns true and fills OutSpike if this frame was far slower than its neighbours and should be written to PlayLog.
	 */
	bool RecordFrame(const FBlackBoxInput& In, float HardSlowMs, FBlackBoxMoment& OutSpike);

	/** Serializes one spike/moment to JSON (for PlayLog "spike" lines and "worst_moments" array). */
	static TSharedRef<FJsonObject> MomentToJson(const FBlackBoxMoment& M);

	/** Serializes round-wide FPS spread and the 20 worst moments into the "end" PlayLog JSON object. */
	void WriteRoundSummary(FJsonObject& Into) const;

	/** Compact human-readable status for F1 > Your rounds. */
	FString StatusText() const;

	static FString FormatEvents(uint16 Mask);

private:
	void DiagnoseSpike(const FBlackBoxFrame& Cur, FBlackBoxMoment& Out) const;
	void TrackWorstMoment(const FBlackBoxMoment& M);
	float PercentileMs(float Quantile) const;

	TArray<FBlackBoxFrame> Ring;
	int32 WriteIdx = 0;
	int32 CountInRing = 0;

	// O(1) rolling neighbor average over last 64 active frames
	static constexpr int32 FastWinSize = 64;
	float FastWin[FastWinSize] = {};
	double FastWinSum = 0.0;
	int32 FastWinPos = 0;
	int32 FastWinCount = 0;

	// Lightweight memory sampling (every 16 frames + on spikes)
	int32 MemSampleTick = 0;
	float LastMemMb = 0.f;
	uint32 LastShaderPending = 0;
	float LastSpikeEmitTime = -100.f;

	// Full-round frame-time distribution (0.5 ms buckets up to 250 ms + overflow)
	static constexpr int32 HistBuckets = 502;
	int32 Hist[HistBuckets] = {};
	int32 TotalFrames = 0;
	double TotalFrameMs = 0.0;
	int32 Under60 = 0, Under100 = 0, Under144 = 0;
	int32 TotalSpikes = 0;
	int32 BgGpuBusyFrames = 0;
	float MaxBgGpuPct = 0.f;
	FString MaxBgGpuApp;
	double NextBgGpuKick = 0.0;
	float WorstFrameMs = 0.f;
	FString WorstReason;

	TArray<FBlackBoxMoment> WorstMoments;

	// Static delegate state (written on game thread)
	static inline uint16 PendingEvents = 0;
	static inline double GcBeganAt = 0.0;
	static inline float PendingGcMs = 0.f;
	static inline FDelegateHandle PreGcHandle;
	static inline FDelegateHandle PostGcHandle;
};
