#pragma once

#include "CoreMinimal.h"
#include "Components/SynthComponent.h"
#include <atomic>
#include "RaceSound.generated.h"

enum class ERaceNoise : uint8 { Beep, Go, Pickup, Throw, Splash, Bonk, Slip, Creak, Crash, Squawk, Points, Whoosh, Scream, Win, Lose, Count };

/** The race's sounds, made in code like the engine: lights, items, bumps, bridges, and the seven rivals' motors. */
UCLASS()
class URaceSound : public USynthComponent
{
	GENERATED_BODY()

public:
	/** Volume 0 to 1. Pitch 1 is normal. */
	void Play(ERaceNoise Noise, float Volume = 1.f, float Pitch = 1.f);

	/** The nearest rivals: how loud, how fast they rev and what they sound like (0 board, 1 kart, 2 boat). */
	struct FMotor { std::atomic<float> Volume{ 0.f }, Rev{ 0.3f }; std::atomic<int32> Kind{ 0 }; };
	FMotor Motors[3];

	void Render(TArray<float>& Out, int32 Num, int32 SampleRate) { Rate = SampleRate; const int32 At = Out.AddZeroed(Num); OnGenerateAudio(Out.GetData() + At, Num); }

protected:
	virtual bool Init(int32& SampleRate) override;
	virtual int32 OnGenerateAudio(float* Out, int32 Num) override;

private:
	struct FVoice { ERaceNoise Noise = ERaceNoise::Beep; float Volume = 0.f, Pitch = 1.f, Time = 0.f, Phase = 0.f, Phase2 = 0.f, Low = 0.f, Low2 = 0.f; };
	float Sample(FVoice& V, float Dt, bool& bDone);
	float White();

	FCriticalSection Guard;
	TArray<FVoice> Waiting;
	TArray<FVoice> Voices;
	float Rate = 48000.f;
	uint32 Seed = 4711;
	float MotorPhase[3] = {}, MotorVolume[3] = {}, MotorRev[3] = {}, MotorLow[3] = {};
};
