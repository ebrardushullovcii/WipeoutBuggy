#include "EngineSound.h"

bool UEngineSound::Init(int32& SampleRate)
{
	NumChannels = 1;
	Rate = SampleRate;
	return true;
}

float UEngineSound::Noise()
{
	Seed = Seed * 1664525u + 1013904223u;
	return (int32)Seed / 2147483648.f;
}

int32 UEngineSound::OnGenerateAudio(float* Out, int32 Num)
{
	const float Hit = Thump.exchange(0.f);
	if (Hit > 0.f) { ThumpEnv = FMath::Max(ThumpEnv, Hit); ThumpPhase = 0.f; }
	const float Ding = Chime.exchange(0.f);
	if (Ding > 0.f) { ChimeEnv = 1.f; ChimeTime = 0.f; ChimePitch = Ding; }

	const float S = 1.f - FMath::Exp(-14.f / Rate);
	for (int32 i = 0; i < Num; ++i)
	{
		SmRpm += (Rpm.load() - SmRpm) * S;
		SmLoad += (Load.load() - SmLoad) * S;
		SmBoost += (Boost.load() - SmBoost) * S;
		SmSkid += (Skid.load() - SmSkid) * S;
		SmWind += (Wind.load() - SmWind) * S;
		SmSplash += (Splash.load() - SmSplash) * S;

		// A flat four with a slightly uneven beat, softened so it can run for hours without nagging.
		const float Hz = (34.f + SmRpm * 92.f + SmBoost * 16.f) * Pitch.load();
		Phase += Hz / Rate;
		if (Phase >= 2.f) Phase -= 2.f;
		const float P = Phase * 2.f * PI;
		float Eng = FMath::Sin(P) * 0.55f + FMath::Sin(P * 2.f + 0.4f) * 0.34f + FMath::Sin(P * 0.5f) * 0.3f + FMath::Sin(P * 3.f) * (0.08f + 0.2f * SmLoad);
		Eng = FMath::Tanh(Eng * (1.2f + 1.8f * SmLoad));
		LowA += (Eng - LowA) * FMath::Min((420.f + 1500.f * SmLoad + 700.f * SmRpm) * 6.28f / Rate, 0.9f);
		float Mix = LowA * (0.11f + 0.10f * SmLoad);

		const float N = Noise();
		LowB += (N - LowB) * 0.24f;           // boost roar
		LowC += (N - LowC) * 0.05f;           // wind
		LowD += (N - LowD) * 0.42f;           // tyres
		LowE += (N - LowE) * 0.12f;           // splash
		Whine += (260.f + 540.f * SmBoost + 120.f * SmRpm) / Rate;
		if (Whine >= 1.f) Whine -= 1.f;
		Mix += SmBoost * (LowB * 0.34f + FMath::Sin(Whine * 2.f * PI) * 0.035f);
		Mix += SmWind * LowC * 0.55f;
		Mix += SmSkid * (LowD - LowB) * 0.26f;
		Mix += SmSplash * LowE * 0.5f;

		if (ThumpEnv > 0.0005f)
		{
			ThumpPhase += (46.f + 60.f * ThumpEnv) / Rate;
			Mix += (FMath::Sin(ThumpPhase * 2.f * PI) * 0.55f + LowB * 0.35f) * ThumpEnv;
			ThumpEnv *= FMath::Exp(-11.f / Rate);
		}
		if (ChimeEnv > 0.0005f)
		{
			static constexpr float Notes[4] = { 1.f, 1.25f, 1.5f, 2.f };
			ChimeTime += 1.f / Rate;
			const float F = 523.f * ChimePitch * Notes[FMath::Min((int32)(ChimeTime * 13.f), 3)];
			ChimePhase += F / Rate;
			if (ChimePhase >= 1.f) ChimePhase -= 1.f;
			Mix += (FMath::Sin(ChimePhase * 2.f * PI) + 0.3f * FMath::Sin(ChimePhase * 4.f * PI)) * 0.10f * ChimeEnv;
			ChimeEnv *= FMath::Exp(-4.5f / Rate);
		}
		Out[i] = FMath::Tanh(Mix * 1.15f) * Volume;
	}
	return Num;
}
