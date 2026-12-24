#include "FrameBlackBox.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "HAL/PlatformMemory.h"
#include "Misc/App.h"
#include "RHIStats.h"
#include "RenderTimer.h"
#include "ShaderPipelineCache.h"
#include "UObject/UObjectGlobals.h"

namespace BlackBoxLocal
{
	static double R1(double Val) { return FMath::RoundToDouble(Val * 10.0) / 10.0; }
	static double R2(double Val) { return FMath::RoundToDouble(Val * 100.0) / 100.0; }

	static float MedianOf(TArray<float>& Vals)
	{
		if (Vals.IsEmpty()) return 0.f;
		Vals.Sort();
		const int32 Mid = Vals.Num() / 2;
		return (Vals.Num() % 2 == 1) ? Vals[Mid] : 0.5f * (Vals[Mid - 1] + Vals[Mid]);
	}
}

void FFrameBlackBox::RegisterDelegates()
{
	if (!PreGcHandle.IsValid())
	{
		PreGcHandle = FCoreUObjectDelegates::GetPreGarbageCollectDelegate().AddLambda([]
		{
			GcBeganAt = FPlatformTime::Seconds();
		});
	}
	if (!PostGcHandle.IsValid())
	{
		PostGcHandle = FCoreUObjectDelegates::GetPostGarbageCollect().AddLambda([]
		{
			if (GcBeganAt > 0.0)
			{
				PendingGcMs += float((FPlatformTime::Seconds() - GcBeganAt) * 1000.0);
				GcBeganAt = 0.0;
			}
			PendingEvents |= uint16(EBlackBoxEvent::GC);
		});
	}
}

void FFrameBlackBox::UnregisterDelegates()
{
	if (PreGcHandle.IsValid())
	{
		FCoreUObjectDelegates::GetPreGarbageCollectDelegate().Remove(PreGcHandle);
		PreGcHandle.Reset();
	}
	if (PostGcHandle.IsValid())
	{
		FCoreUObjectDelegates::GetPostGarbageCollect().Remove(PostGcHandle);
		PostGcHandle.Reset();
	}
}

void FFrameBlackBox::NoteEvent(EBlackBoxEvent Event)
{
	PendingEvents |= uint16(Event);
}

void FFrameBlackBox::Reset()
{
	if (Ring.Num() != RingSize) Ring.SetNumZeroed(RingSize);
	WriteIdx = 0;
	CountInRing = 0;
	FMemory::Memzero(FastWin);
	FastWinSum = 0.0;
	FastWinPos = 0;
	FastWinCount = 0;
	MemSampleTick = 0;
	const FPlatformMemoryStats MemStats = FPlatformMemory::GetStats();
	LastMemMb = float(double(MemStats.UsedPhysical) / (1024.0 * 1024.0));
	LastShaderPending = FShaderPipelineCache::NumPrecompilesRemaining();
	LastSpikeEmitTime = -100.f;
	FMemory::Memzero(Hist);
	TotalFrames = 0;
	TotalFrameMs = 0.0;
	Under60 = Under100 = Under144 = 0;
	TotalSpikes = 0;
	WorstFrameMs = 0.f;
	WorstReason.Reset();
	WorstMoments.Reset();
	PendingEvents = 0;
	PendingGcMs = 0.f;
}

bool FFrameBlackBox::RecordFrame(const FBlackBoxInput& In, float HardSlowMs, FBlackBoxMoment& OutSpike)
{
	if (!bEnabled) return false;
	if (Ring.Num() != RingSize) Reset();

	const float FrameMs = float(FApp::GetDeltaTime() * 1000.0);
	const float GameMs = FPlatformTime::ToMilliseconds(GGameThreadTime);
	const float DrawMs = FPlatformTime::ToMilliseconds(GRenderThreadTime);
	const float GpuMs = FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
	const float RhiMs = FPlatformTime::ToMilliseconds(GRHIThreadTime);
	const float SwapMs = FPlatformTime::ToMilliseconds(GSwapBufferTime);
	const float MaxPipe = FMath::Max(GameMs, FMath::Max(DrawMs, GpuMs));
	const float WaitMs = FMath::Max(SwapMs, FMath::Max(FrameMs - MaxPipe, 0.f));

	uint16 EvMask = In.Events | PendingEvents;
	const float GcMs = PendingGcMs;
	PendingEvents = 0;
	PendingGcMs = 0.f;

	if (IsAsyncLoading()) EvMask |= uint16(EBlackBoxEvent::Loading);
	const uint32 ShaderLeft = FShaderPipelineCache::NumPrecompilesRemaining();
	if (ShaderLeft > 0 || ShaderLeft != LastShaderPending) EvMask |= uint16(EBlackBoxEvent::Shader);
	LastShaderPending = ShaderLeft;
	if (In.bPaused) EvMask |= uint16(EBlackBoxEvent::Menu);

	// Amortize OS memory query (every 16 frames) so normal frames stay < 0.005 ms.
	float CurMemMb = LastMemMb;
	float MemDeltaMb = 0.f;
	if ((++MemSampleTick & 15) == 0)
	{
		const FPlatformMemoryStats MemStats = FPlatformMemory::GetStats();
		CurMemMb = float(double(MemStats.UsedPhysical) / (1024.0 * 1024.0));
		MemDeltaMb = CurMemMb - LastMemMb;
		LastMemMb = CurMemMb;
	}

	FBlackBoxFrame& Slot = Ring[WriteIdx & RingMask];
	Slot.TimeSec = In.TimeSec;
	Slot.Wave = In.Wave;
	Slot.Pos = FVector3f(In.Pos);
	Slot.FrameMs = FrameMs;
	Slot.GameMs = GameMs;
	Slot.DrawMs = DrawMs;
	Slot.GpuMs = GpuMs;
	Slot.RhiMs = RhiMs;
	Slot.WaitMs = WaitMs;
	Slot.GcMs = GcMs;
	float PartsSum = 0.f;
	for (int32 i = 0; i < FFrameCost::Num; ++i)
	{
		Slot.Parts[i] = float(FFrameCost::Last[i]);
		PartsSum += Slot.Parts[i];
	}
	Slot.UnnamedMs = FMath::Max(GameMs - PartsSum, 0.f);
	Slot.Alive = In.Alive;
	Slot.Seen = In.Seen;
	Slot.Towers = In.Towers;
	Slot.Shots = In.Shots;
	Slot.Effects = In.Effects;
	Slot.Instances = In.Instances;
	Slot.Proxies = In.Proxies;
	Slot.DrawCalls = GNumDrawCallsRHI[0];
	Slot.Tris = GNumPrimitivesDrawnRHI[0];
	Slot.ShaderPending = int32(ShaderLeft);
	Slot.MemUsedMb = CurMemMb;
	Slot.MemDeltaMb = MemDeltaMb;
	Slot.Events = EvMask;

	const FBlackBoxFrame Snapshot = Slot;
	++WriteIdx;
	if (CountInRing < RingSize) ++CountInRing;

	if (In.bPaused || !In.bSettled) return false;

	// Update round-wide FPS distribution (O(1))
	++TotalFrames;
	TotalFrameMs += FrameMs;
	if (FrameMs > 16.667f) ++Under60;
	if (FrameMs > 10.0f) ++Under100;
	if (FrameMs > 6.944f) ++Under144;
	const int32 Bucket = FMath::Clamp(FMath::FloorToInt(FrameMs * 2.f), 0, HistBuckets - 1);
	++Hist[Bucket];

	// Rolling neighbor average BEFORE checking spike (so spike doesn't inflate its own baseline)
	const float NeighborEst = FastWinCount >= 8 ? float(FastWinSum / FastWinCount) : 10.f;
	const float AdaptiveThreshold = FMath::Max(MinSpikeMs, NeighborEst * SpikeMultiplier + 4.f);
	const float TriggerMs = FMath::Min(HardSlowMs, AdaptiveThreshold);
	const bool bIsSpike = (FastWinCount >= 8 && FrameMs >= TriggerMs) || (FrameMs >= HardSlowMs);

	// Update rolling window (clamped so huge spikes don't poison the next 64 frames' baseline)
	const float ClampedForAvg = FMath::Min(FrameMs, NeighborEst * 2.5f + 5.f);
	FastWinSum -= FastWin[FastWinPos];
	FastWin[FastWinPos] = ClampedForAvg;
	FastWinSum += ClampedForAvg;
	FastWinPos = (FastWinPos + 1) % FastWinSize;
	if (FastWinCount < FastWinSize) ++FastWinCount;

	if (!bIsSpike) return false;

	// Fresh memory read right on the spike frame for accurate allocation-spike attribution
	FBlackBoxFrame Enriched = Snapshot;
	{
		const FPlatformMemoryStats MemStats = FPlatformMemory::GetStats();
		const float NowMemMb = float(double(MemStats.UsedPhysical) / (1024.0 * 1024.0));
		Enriched.MemDeltaMb = NowMemMb - LastMemMb;
		Enriched.MemUsedMb = NowMemMb;
		LastMemMb = NowMemMb;
	}

	++TotalSpikes;
	DiagnoseSpike(Enriched, OutSpike);
	TrackWorstMoment(OutSpike);

	if (Enriched.FrameMs > WorstFrameMs)
	{
		WorstFrameMs = Enriched.FrameMs;
		WorstReason = OutSpike.Reason;
	}

	// Rate-limit individual spike log lines to avoid flooding during prolonged stutters (always emit if >= 1.5x worse)
	if (In.TimeSec - LastSpikeEmitTime >= 0.45f || Enriched.FrameMs >= HardSlowMs * 2.5f)
	{
		LastSpikeEmitTime = In.TimeSec;
		return true;
	}
	return false;
}

void FFrameBlackBox::DiagnoseSpike(const FBlackBoxFrame& Cur, FBlackBoxMoment& Out) const
{
	using namespace BlackBoxLocal;
	Out = FBlackBoxMoment();
	Out.Peak = Cur;

	// Gather up to 96 neighboring active frames from the last 10 seconds (excluding the current frame)
	const int32 Available = FMath::Min(CountInRing - 1, 96);
	TArray<float> NF, NG, ND, NGpu;
	NF.Reserve(Available); NG.Reserve(Available); ND.Reserve(Available); NGpu.Reserve(Available);
	double PartSums[FFrameCost::Num] = {};
	double UnnamedSum = 0.0;
	int32 NeighborCount = 0;

	for (int32 back = 2; back <= Available + 1 && back <= CountInRing; ++back)
	{
		const FBlackBoxFrame& Prev = Ring[(WriteIdx - back) & RingMask];
		if (Cur.TimeSec - Prev.TimeSec > 10.f) break;
		if ((Prev.Events & uint16(EBlackBoxEvent::Menu)) != 0) continue;
		NF.Add(Prev.FrameMs);
		NG.Add(Prev.GameMs);
		ND.Add(Prev.DrawMs);
		NGpu.Add(Prev.GpuMs);
		for (int32 p = 0; p < FFrameCost::Num; ++p) PartSums[p] += Prev.Parts[p];
		UnnamedSum += Prev.UnnamedMs;
		++NeighborCount;
	}

	Out.NeighborFrameMs = NeighborCount > 0 ? MedianOf(NF) : 8.f;
	Out.NeighborGameMs = NeighborCount > 0 ? MedianOf(NG) : 5.f;
	Out.NeighborDrawMs = NeighborCount > 0 ? MedianOf(ND) : 5.f;
	Out.NeighborGpuMs = NeighborCount > 0 ? MedianOf(NGpu) : 5.f;

	// Find the game part that jumped most relative to neighbours
	float BestDelta = -1.f;
	float BestVal = 0.f;
	FString BestPartName = TEXT("unreal_and_unnamed");
	const float AvgUnnamed = NeighborCount > 0 ? float(UnnamedSum / NeighborCount) : 0.f;
	BestDelta = Cur.UnnamedMs - AvgUnnamed;
	BestVal = Cur.UnnamedMs;
	for (int32 p = 0; p < FFrameCost::Num; ++p)
	{
		const float AvgPart = NeighborCount > 0 ? float(PartSums[p] / NeighborCount) : 0.f;
		const float Delta = Cur.Parts[p] - AvgPart;
		if (Delta > BestDelta)
		{
			BestDelta = Delta;
			BestVal = Cur.Parts[p];
			BestPartName = FFrameCost::Name(p);
		}
	}
	Out.TopPart = BestPartName;
	Out.TopPartMs = BestVal;
	Out.TopPartDeltaMs = FMath::Max(BestDelta, 0.f);

	// Attribute primary cause
	const float dGame = Cur.GameMs - Out.NeighborGameMs;
	const float dDraw = Cur.DrawMs - Out.NeighborDrawMs;
	const float dGpu = Cur.GpuMs - Out.NeighborGpuMs;
	const float dWait = Cur.WaitMs - FMath::Max(Out.NeighborFrameMs - FMath::Max(Out.NeighborGameMs, FMath::Max(Out.NeighborDrawMs, Out.NeighborGpuMs)), 0.f);

	TArray<FString> Reasons;
	if ((Cur.Events & uint16(EBlackBoxEvent::GC)) != 0 || Cur.GcMs >= 2.f)
	{
		Reasons.Add(FString::Printf(TEXT("gc (%.1f ms)"), Cur.GcMs));
	}
	if ((Cur.Events & uint16(EBlackBoxEvent::Shader)) != 0 && Cur.ShaderPending > 0)
	{
		Reasons.Add(FString::Printf(TEXT("shader_compile (%d pending)"), Cur.ShaderPending));
	}
	if ((Cur.Events & uint16(EBlackBoxEvent::Loading)) != 0)
	{
		Reasons.Add(TEXT("async_load"));
	}

	if (dGame >= dDraw && dGame >= dGpu && dGame >= 3.f)
	{
		if (BestPartName == TEXT("unreal_and_unnamed") && Cur.Proxies > 8)
			Reasons.Add(FString::Printf(TEXT("game:unreal_and_unnamed (+%.1f ms, %d proxies)"), BestDelta, Cur.Proxies));
		else
			Reasons.Add(FString::Printf(TEXT("game:%s (+%.1f ms)"), *BestPartName, FMath::Max(BestDelta, dGame)));
	}
	else if (dDraw >= dGame && dDraw >= dGpu && dDraw >= 3.f)
	{
		Reasons.Add(FString::Printf(TEXT("draw_thread (+%.1f ms, %d proxies, %d dc)"), dDraw, Cur.Proxies, Cur.DrawCalls));
	}
	else if (dGpu >= 3.f)
	{
		Reasons.Add(FString::Printf(TEXT("gpu (+%.1f ms, %dk tris, %d fx)"), dGpu, Cur.Tris / 1000, Cur.Effects));
	}
	else if (dWait >= 4.f)
	{
		Reasons.Add(FString::Printf(TEXT("wait_or_os_stall (+%.1f ms)"), dWait));
	}
	else if (Reasons.IsEmpty())
	{
		Reasons.Add(FString::Printf(TEXT("mixed (G %.1f D %.1f GPU %.1f)"), Cur.GameMs, Cur.DrawMs, Cur.GpuMs));
	}

	if (Cur.MemDeltaMb >= 8.f)
	{
		Reasons.Add(FString::Printf(TEXT("mem +%.0f MB"), Cur.MemDeltaMb));
	}
	const uint16 GameEv = Cur.Events & uint16(EBlackBoxEvent::Wave | EBlackBoxEvent::Boss | EBlackBoxEvent::Chest | EBlackBoxEvent::Merge | EBlackBoxEvent::Evolution);
	if (GameEv != 0)
	{
		Reasons.Add(TEXT("during ") + FormatEvents(GameEv));
	}

	Out.Reason = FString::Join(Reasons, TEXT(" + "));
}

void FFrameBlackBox::TrackWorstMoment(const FBlackBoxMoment& M)
{
	// Coalesce consecutive slow frames within 0.35s into one moment (keeping the worst peak).
	for (FBlackBoxMoment& Existing : WorstMoments)
	{
		if (FMath::Abs(Existing.Peak.TimeSec - M.Peak.TimeSec) <= 0.35f)
		{
			++Existing.BurstFrames;
			if (M.Peak.FrameMs > Existing.Peak.FrameMs)
			{
				const int32 Burst = Existing.BurstFrames;
				Existing = M;
				Existing.BurstFrames = Burst;
			}
			return;
		}
	}
	if (WorstMoments.Num() < MaxWorstMoments)
	{
		WorstMoments.Add(M);
		return;
	}
	int32 SmallestIdx = 0;
	for (int32 i = 1; i < WorstMoments.Num(); ++i)
	{
		if (WorstMoments[i].Peak.FrameMs < WorstMoments[SmallestIdx].Peak.FrameMs) SmallestIdx = i;
	}
	if (M.Peak.FrameMs > WorstMoments[SmallestIdx].Peak.FrameMs)
	{
		WorstMoments[SmallestIdx] = M;
	}
}

float FFrameBlackBox::PercentileMs(float Quantile) const
{
	if (TotalFrames <= 0) return 0.f;
	const int32 TargetRank = FMath::Clamp(FMath::CeilToInt(TotalFrames * Quantile), 1, TotalFrames);
	int32 Seen = 0;
	for (int32 i = 0; i < HistBuckets; ++i)
	{
		Seen += Hist[i];
		if (Seen >= TargetRank) return (i + 0.5f) * 0.5f;
	}
	return WorstFrameMs;
}

FString FFrameBlackBox::FormatEvents(uint16 Mask)
{
	if (Mask == 0) return TEXT("");
	TArray<FString> Names;
	if (Mask & uint16(EBlackBoxEvent::Wave)) Names.Add(TEXT("wave"));
	if (Mask & uint16(EBlackBoxEvent::Boss)) Names.Add(TEXT("boss"));
	if (Mask & uint16(EBlackBoxEvent::Chest)) Names.Add(TEXT("chest"));
	if (Mask & uint16(EBlackBoxEvent::Merge)) Names.Add(TEXT("merge"));
	if (Mask & uint16(EBlackBoxEvent::Evolution)) Names.Add(TEXT("evolution"));
	if (Mask & uint16(EBlackBoxEvent::Loading)) Names.Add(TEXT("loading"));
	if (Mask & uint16(EBlackBoxEvent::Shader)) Names.Add(TEXT("shader"));
	if (Mask & uint16(EBlackBoxEvent::GC)) Names.Add(TEXT("gc"));
	if (Mask & uint16(EBlackBoxEvent::Menu)) Names.Add(TEXT("menu"));
	return FString::Join(Names, TEXT(","));
}

TSharedRef<FJsonObject> FFrameBlackBox::MomentToJson(const FBlackBoxMoment& M)
{
	using namespace BlackBoxLocal;
	const FBlackBoxFrame& F = M.Peak;
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("t"), R2(F.TimeSec));
	O->SetNumberField(TEXT("wave"), F.Wave);
	O->SetNumberField(TEXT("x"), R1(F.Pos.X / 100.f));
	O->SetNumberField(TEXT("y"), R1(-F.Pos.Y / 100.f));
	O->SetStringField(TEXT("reason"), M.Reason);
	O->SetNumberField(TEXT("burst_frames"), M.BurstFrames);

	O->SetNumberField(TEXT("ms"), R1(F.FrameMs));
	O->SetNumberField(TEXT("neighbor_ms"), R1(M.NeighborFrameMs));
	O->SetNumberField(TEXT("game_ms"), R1(F.GameMs));
	O->SetNumberField(TEXT("draw_ms"), R1(F.DrawMs));
	O->SetNumberField(TEXT("gpu_ms"), R1(F.GpuMs));
	O->SetNumberField(TEXT("rhi_ms"), R1(F.RhiMs));
	O->SetNumberField(TEXT("wait_ms"), R1(F.WaitMs));
	O->SetNumberField(TEXT("unnamed_ms"), R1(F.UnnamedMs));
	if (F.GcMs > 0.f) O->SetNumberField(TEXT("gc_ms"), R1(F.GcMs));
	O->SetStringField(TEXT("top_part"), M.TopPart);
	O->SetNumberField(TEXT("top_part_ms"), R2(M.TopPartMs));

	// Top 5 non-trivial FFrameCost parts on this frame
	TArray<TPair<FString, float>> Parts;
	Parts.Add({ TEXT("unreal_and_unnamed"), F.UnnamedMs });
	for (int32 i = 0; i < FFrameCost::Num; ++i)
	{
		if (F.Parts[i] >= 0.05f) Parts.Add({ FFrameCost::Name(i), F.Parts[i] });
	}
	Parts.Sort([](const TPair<FString, float>& A, const TPair<FString, float>& B) { return A.Value > B.Value; });
	const TSharedPtr<FJsonObject> PartsObj = MakeShared<FJsonObject>();
	for (int32 i = 0; i < FMath::Min(Parts.Num(), 6); ++i) PartsObj->SetNumberField(Parts[i].Key, R2(Parts[i].Value));
	O->SetObjectField(TEXT("parts_ms"), PartsObj);

	const TSharedPtr<FJsonObject> Cnt = MakeShared<FJsonObject>();
	Cnt->SetNumberField(TEXT("surfers_alive"), F.Alive);
	Cnt->SetNumberField(TEXT("surfers_seen"), F.Seen);
	Cnt->SetNumberField(TEXT("towers"), F.Towers);
	Cnt->SetNumberField(TEXT("shots"), F.Shots);
	Cnt->SetNumberField(TEXT("effects"), F.Effects);
	Cnt->SetNumberField(TEXT("instances"), F.Instances);
	Cnt->SetNumberField(TEXT("proxies"), F.Proxies);
	Cnt->SetNumberField(TEXT("draw_calls"), F.DrawCalls);
	Cnt->SetNumberField(TEXT("tris"), F.Tris);
	Cnt->SetNumberField(TEXT("mem_mb"), R1(F.MemUsedMb));
	if (FMath::Abs(F.MemDeltaMb) >= 0.5f) Cnt->SetNumberField(TEXT("mem_delta_mb"), R1(F.MemDeltaMb));
	O->SetObjectField(TEXT("counts"), Cnt);

	if (F.Events != 0) O->SetStringField(TEXT("events"), FormatEvents(F.Events));
	return O;
}

void FFrameBlackBox::WriteRoundSummary(FJsonObject& Into) const
{
	using namespace BlackBoxLocal;
	if (TotalFrames <= 0) return;

	const float AvgMs = float(TotalFrameMs / TotalFrames);
	const float P50Ms = PercentileMs(0.50f);
	const float P95Ms = PercentileMs(0.95f);
	const float Low1Ms = PercentileMs(0.99f);
	const float Low01Ms = PercentileMs(0.999f);

	const TSharedPtr<FJsonObject> Spread = MakeShared<FJsonObject>();
	Spread->SetNumberField(TEXT("frames"), TotalFrames);
	Spread->SetNumberField(TEXT("spikes"), TotalSpikes);
	Spread->SetNumberField(TEXT("avg_fps"), AvgMs > 0.f ? R1(1000.0 / AvgMs) : 0.0);
	Spread->SetNumberField(TEXT("avg_ms"), R2(AvgMs));
	Spread->SetNumberField(TEXT("p50_ms"), R2(P50Ms));
	Spread->SetNumberField(TEXT("p95_ms"), R2(P95Ms));
	Spread->SetNumberField(TEXT("low_1_fps"), Low1Ms > 0.f ? R1(1000.0 / Low1Ms) : 0.0);
	Spread->SetNumberField(TEXT("low_1_ms"), R2(Low1Ms));
	Spread->SetNumberField(TEXT("low_0_1_fps"), Low01Ms > 0.f ? R1(1000.0 / Low01Ms) : 0.0);
	Spread->SetNumberField(TEXT("low_0_1_ms"), R2(Low01Ms));
	Spread->SetNumberField(TEXT("worst_ms"), R1(WorstFrameMs));
	Spread->SetNumberField(TEXT("pct_under_60_fps"), R2(100.0 * Under60 / TotalFrames));
	Spread->SetNumberField(TEXT("pct_under_100_fps"), R2(100.0 * Under100 / TotalFrames));
	Spread->SetNumberField(TEXT("pct_under_144_fps"), R2(100.0 * Under144 / TotalFrames));

	// Compact 10-band frame-time distribution
	static constexpr float Edges[10] = { 4.f, 7.f, 10.f, 14.f, 17.f, 25.f, 40.f, 70.f, 120.f, 1e9f };
	static const TCHAR* const BandNames[10] = { TEXT("0_4ms"), TEXT("4_7ms"), TEXT("7_10ms"), TEXT("10_14ms"), TEXT("14_17ms"), TEXT("17_25ms"), TEXT("25_40ms"), TEXT("40_70ms"), TEXT("70_120ms"), TEXT("120ms_plus") };
	int32 Bands[10] = {};
	for (int32 i = 0; i < HistBuckets; ++i)
	{
		if (Hist[i] <= 0) continue;
		const float BucketMs = i * 0.5f;
		for (int32 b = 0; b < 10; ++b)
		{
			if (BucketMs < Edges[b]) { Bands[b] += Hist[i]; break; }
		}
	}
	const TSharedPtr<FJsonObject> BandsObj = MakeShared<FJsonObject>();
	for (int32 b = 0; b < 10; ++b) BandsObj->SetNumberField(BandNames[b], Bands[b]);
	Spread->SetObjectField(TEXT("bands"), BandsObj);
	Into.SetObjectField(TEXT("fps_spread"), Spread);

	// 20 worst moments sorted worst-first
	TArray<FBlackBoxMoment> Sorted = WorstMoments;
	Sorted.Sort([](const FBlackBoxMoment& A, const FBlackBoxMoment& B) { return A.Peak.FrameMs > B.Peak.FrameMs; });
	TArray<TSharedPtr<FJsonValue>> WorstArr;
	WorstArr.Reserve(Sorted.Num());
	for (const FBlackBoxMoment& M : Sorted) WorstArr.Add(MakeShared<FJsonValueObject>(MomentToJson(M)));
	Into.SetArrayField(TEXT("worst_20_moments"), WorstArr);
}

FString FFrameBlackBox::StatusText() const
{
	if (!bEnabled) return TEXT("off");
	if (TotalFrames <= 0) return TEXT("waiting for active wave");
	const float AvgMs = float(TotalFrameMs / TotalFrames);
	const float Low1Ms = PercentileMs(0.99f);
	return FString::Printf(TEXT("avg %.0f fps, 1%% %.0f fps | %d spikes, worst %.0f ms (%s)"),
		AvgMs > 0.f ? 1000.f / AvgMs : 0.f,
		Low1Ms > 0.f ? 1000.f / Low1Ms : 0.f,
		TotalSpikes, WorstFrameMs, WorstReason.IsEmpty() ? TEXT("none") : *WorstReason.Left(42));
}
