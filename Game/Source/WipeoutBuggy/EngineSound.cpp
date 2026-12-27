#include "EngineSound.h"

bool UEngineSound::Init(int32& SampleRate)
{
	NumChannels = 1;
	FScopeLock Lock(&VoiceGuard);
	Rate = SampleRate;
	return true;
}

void UEngineSound::Render(TArray<float>& Out, int32 Num, int32 SampleRate)
{
	const int32 At = Out.AddZeroed(Num);
	FScopeLock Lock(&VoiceGuard);
	Rate = SampleRate;
	GenerateLocked(Out.GetData() + At, Num);
}

float UEngineSound::Noise()
{
	Seed = Seed * 1664525u + 1013904223u;
	return (int32)Seed / 2147483648.f;
}

float UEngineSound::Recorded(const FCarVoice& V, float Quiet, float Gas)
{
	// All three loops run at the same number of explosions per second, so they never beat against each other.
	const float Fires = V.Fires(SmRpm);
	const float A = FMath::Clamp((SmRpm - V.From[0]) / (V.To[0] - V.From[0]), 0.f, 1.f), B = FMath::Clamp((SmRpm - V.From[1]) / (V.To[1] - V.From[1]), 0.f, 1.f);
	const float Part[3] = { FMath::Sqrt(1.f - A), FMath::Sqrt(A * (1.f - B)), FMath::Sqrt(B) };
	float X = 0.f;
	for (int32 i = 0; i < 3; ++i)
	{
		const FSoundClip& C = V.Loops[i];
		LoopAt[i] = FMath::Fmod(LoopAt[i] + Fires / V.Fires(V.LoopRpm[i]) * C.Rate / Rate, (double)C.Samples.Num());
		if (Part[i] > 0.001f) X += C.Loop(LoopAt[i]) * Part[i];
	}
	if (PassCount++ % 32 == 0) PassK = 1.f - FMath::Exp(-2.f * PI * V.LowPassNoGas * FMath::Pow(V.LowPassGas / V.LowPassNoGas, Gas) / Rate);
	PassA += (X * FMath::Lerp(V.VolumeNoGas, 1.f, Gas) - PassA) * PassK;
	PassB += (PassA - PassB) * PassK;
	float Y = PassB * Quiet;
	LoopAt[3] = FMath::Fmod(LoopAt[3] + V.Boost.Rate / Rate, (double)V.Boost.Samples.Num());
	if (SmBoost > 0.002f) Y += V.Boost.Loop(LoopAt[3]) * SmBoost;
	for (int32 i = Playing.Num() - 1; i >= 0; --i)
	{
		FPlaying& P = Playing[i];
		if (P.At >= P.Clip->Samples.Num() - 1) { Playing.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		Y += P.Clip->Loop(P.At) * P.Loud;
		P.At += P.Clip->Rate / Rate;
	}
	return Y;
}

int32 UEngineSound::OnGenerateAudio(float* Out, int32 Num)
{
	FScopeLock Lock(&VoiceGuard);
	return GenerateLocked(Out, Num);
}

int32 UEngineSound::GenerateLocked(float* Out, int32 Num)
{
	const FCarVoice* V = Voice.Get();
	const auto Begin = [&](int32 Kind, float Loud)
	{
		if (!V || V->Cues[Kind].IsEmpty()) return;
		Playing.RemoveAll([Kind](const FPlaying& P) { return P.Kind == Kind && P.At < 2000.0; }); // never the same thing twice at once
		Seed = Seed * 1664525u + 1013904223u;
		if (Playing.Num() < 8) Playing.Add({ &V->Cues[Kind][(Seed >> 16) % V->Cues[Kind].Num()], 0.0, Loud, Kind });
	};
	TPair<int32, float> Next;
	while (Cues.Dequeue(Next)) Begin(Next.Key, Next.Value);
	const bool bBoostNow = Boost.load() > 0.5f;
	if (bBoostNow && !bBoosted) Begin(FCarVoice::BoostStart, 1.f);
	bBoosted = bBoostNow;
	const float Hit = Thump.exchange(0.f);
	if (Hit > 0.f) { ThumpEnv = FMath::Max(ThumpEnv, Hit); ThumpPhase = 0.f; }
	const float Ding = Chime.exchange(0.f);
	if (Ding > 0.f) { ChimeEnv = 1.f; ChimeTime = 0.f; ChimePitch = Ding; }

	const float S = 1.f - FMath::Exp(-14.f / Rate), Down = CruiseDown.load();
	float Quiet = 1.f;
	for (int32 i = 0; i < Num; ++i)
	{
		SmRpm += (Rpm.load() - SmRpm) * S;
		SmLoad += (Load.load() - SmLoad) * S;
		SmBoost += (Boost.load() - SmBoost) * S;
		SmSkid += (Skid.load() - SmSkid) * S;
		SmWind += (Wind.load() - SmWind) * S;
		SmSplash += (Splash.load() - SmSplash) * S;

		// At steady speed the engine gets quieter and a little duller, so it can hum for hours. The first push on the gas brings it back.
		SmSteady += (Steady.load() - SmSteady) * S;
		if (i % 32 == 0) Quiet = FMath::Pow(10.f, -Down * SmSteady / 20.f);
		const float Gas = SmLoad * (1.f - FMath::Min(Down * .0875f, .9f) * SmSteady);

		// A flat four with a slightly uneven beat, softened so it can run for hours without nagging.
		const float Hz = (34.f + SmRpm * 92.f + SmBoost * 16.f) * Pitch.load();
		Phase += Hz / Rate;
		if (Phase >= 2.f) Phase -= 2.f;
		const float P = Phase * 2.f * PI;
		float Eng = FMath::Sin(P) * 0.55f + FMath::Sin(P * 2.f + 0.4f) * 0.34f + FMath::Sin(P * 0.5f) * 0.3f + FMath::Sin(P * 3.f) * (0.08f + 0.2f * Gas);
		Eng = FMath::Tanh(Eng * (1.2f + 1.8f * Gas));
		LowA += (Eng - LowA) * FMath::Min((420.f + 1500.f * Gas + 700.f * SmRpm) * 6.28f / Rate, 0.9f);
		float Mix = V ? 0.f : LowA * (0.11f + 0.10f * Gas) * Quiet;

		const float N = Noise();
		LowB += (N - LowB) * 0.24f;           // boost roar
		LowC += (N - LowC) * 0.05f;           // wind
		LowD += (N - LowD) * 0.42f;           // tyres
		LowE += (N - LowE) * 0.12f;           // splash
		Whine += (260.f + 540.f * SmBoost + 120.f * SmRpm) / Rate;
		if (Whine >= 1.f) Whine -= 1.f;
		if (!V) Mix += SmBoost * (LowB * 0.34f + FMath::Sin(Whine * 2.f * PI) * 0.035f);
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
		// The recordings are as loud as the buggy is in a round, where its engine is turned down to 0.4.
		Out[i] = V ? FMath::Clamp(FMath::Tanh(Mix * 1.15f) + Recorded(*V, Quiet, Gas) * 2.5f, -1.5f, 1.5f) * Volume : FMath::Tanh(Mix * 1.15f) * Volume;
	}
	return Num;
}
