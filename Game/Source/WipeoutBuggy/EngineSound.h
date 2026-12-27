#pragma once

#include "CoreMinimal.h"
#include "CarVoice.h"
#include "Components/SynthComponent.h"
#include "Containers/SpscQueue.h"
#include <atomic>
#include "EngineSound.generated.h"

/** All of the car's sounds, made from scratch in code: engine, boost, tyres, wind, thumps and a trick chime. */
UCLASS()
class UEngineSound : public USynthComponent
{
	GENERATED_BODY()

public:
	std::atomic<float> Rpm{ 0.2f };
	std::atomic<float> Load{ 0.f };
	std::atomic<float> Boost{ 0.f };
	std::atomic<float> Skid{ 0.f };
	std::atomic<float> Wind{ 0.f };
	std::atomic<float> Splash{ 0.f };
	std::atomic<float> Thump{ 0.f };
	std::atomic<float> Chime{ 0.f };
	/** 1 when the car has held its speed for a while. Then the engine steps back, and tires, wind and boost stay. */
	std::atomic<float> Steady{ 0.f };
	/** How far, in decibels. From the F1 menu. */
	static inline std::atomic<float> CruiseDown{ 4.f };
	/** Loudness of all of it. */
	std::atomic<float> Volume{ 1.f };
	/** Below 1 a big slow engine, above 1 a small quick one. */
	std::atomic<float> Pitch{ 1.f };

	/** Plays a car's recorded engine instead of the one made here. Tyres, wind, water and the chime stay. Null goes back. */
	void UseVoice(TSharedPtr<const FCarVoice, ESPMode::ThreadSafe> To) { FScopeLock Lock(&VoiceGuard); Voice = MoveTemp(To); Playing.Reset(); }
	bool HasVoice() const { return Voice.IsValid(); }
	void Cue(FCarVoice::ECue What, float Loud) { Cues.Enqueue(TPair<int32, float>(What, Loud)); }

	/** Makes sound straight into a buffer, for recording a video without speakers. */
	void Render(TArray<float>& Out, int32 Num, int32 SampleRate);

protected:
	virtual bool Init(int32& SampleRate) override;
	virtual int32 OnGenerateAudio(float* Out, int32 Num) override;

private:
	int32 GenerateLocked(float* Out, int32 Num);
	float Noise();
	float Recorded(const FCarVoice& V, float Quiet, float Gas);
	FCriticalSection VoiceGuard;
	TSharedPtr<const FCarVoice, ESPMode::ThreadSafe> Voice;
	TSpscQueue<TPair<int32, float>> Cues;
	struct FPlaying { const FSoundClip* Clip; double At; float Loud; int32 Kind; };
	TArray<FPlaying> Playing;
	double LoopAt[4] = {};
	float PassA = 0.f, PassB = 0.f, PassK = 0.2f;
	int32 PassCount = 0;
	bool bBoosted = false;
	float Rate = 48000.f, Phase = 0.f, Whine = 0.f, ThumpPhase = 0.f, ThumpEnv = 0.f, ChimeEnv = 0.f, ChimePhase = 0.f, ChimePitch = 1.f, ChimeTime = 0.f;
	float SmRpm = 0.2f, SmLoad = 0.f, SmBoost = 0.f, SmSkid = 0.f, SmWind = 0.f, SmSplash = 0.f, SmSteady = 0.f;
	float LowA = 0.f, LowB = 0.f, LowC = 0.f, LowD = 0.f, LowE = 0.f;
	uint32 Seed = 12345;
};
