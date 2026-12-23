#pragma once

#include "CoreMinimal.h"
#include "Components/SynthComponent.h"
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
	/** Loudness of all of it. */
	std::atomic<float> Volume{ 1.f };
	/** Below 1 a big slow engine, above 1 a small quick one. */
	std::atomic<float> Pitch{ 1.f };

	/** Makes sound straight into a buffer, for recording a video without speakers. */
	void Render(TArray<float>& Out, int32 Num, int32 SampleRate) { Rate = SampleRate; const int32 At = Out.AddZeroed(Num); OnGenerateAudio(Out.GetData() + At, Num); }

protected:
	virtual bool Init(int32& SampleRate) override;
	virtual int32 OnGenerateAudio(float* Out, int32 Num) override;

private:
	float Noise();
	float Rate = 48000.f, Phase = 0.f, Whine = 0.f, ThumpPhase = 0.f, ThumpEnv = 0.f, ChimeEnv = 0.f, ChimePhase = 0.f, ChimePitch = 1.f, ChimeTime = 0.f;
	float SmRpm = 0.2f, SmLoad = 0.f, SmBoost = 0.f, SmSkid = 0.f, SmWind = 0.f, SmSplash = 0.f;
	float LowA = 0.f, LowB = 0.f, LowC = 0.f, LowD = 0.f, LowE = 0.f;
	uint32 Seed = 12345;
};
