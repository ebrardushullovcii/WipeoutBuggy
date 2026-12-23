#include "RaceSound.h"

namespace
{
	constexpr float Turn = 2.f * PI;
	float Tone(float& Phase, float Hz, float Dt) { Phase = FMath::Frac(Phase + Hz * Dt); return FMath::Sin(Phase * Turn); }
	float Horn(float& Phase, float Hz, float Dt) { Phase = FMath::Frac(Phase + Hz * Dt); return FMath::Tanh(FMath::Sin(Phase * Turn) * 2.2f) * 0.8f; }
	/** A short tune: one note after the other. */
	float Tune(TConstArrayView<float> Notes, float Each, float Time) { return Notes[FMath::Clamp((int32)(Time / Each), 0, Notes.Num() - 1)]; }
}

bool URaceSound::Init(int32& SampleRate)
{
	NumChannels = 1;
	Rate = SampleRate;
	return true;
}

float URaceSound::White()
{
	Seed = Seed * 1664525u + 1013904223u;
	return (int32)Seed / 2147483648.f;
}

void URaceSound::Play(ERaceNoise Noise, float Volume, float Pitch)
{
	if (Volume < 0.02f) return;
	FScopeLock Lock(&Guard);
	if (Waiting.Num() > 24) return;
	FVoice& V = Waiting.AddDefaulted_GetRef();
	V.Noise = Noise; V.Volume = FMath::Min(Volume, 1.2f); V.Pitch = Pitch;
}

float URaceSound::Sample(FVoice& V, float Dt, bool& bDone)
{
	const float T = V.Time;
	const float P = V.Pitch;
	V.Time += Dt;
	const auto Until = [&](float End) { bDone = T > End; };
	const auto Fade = [T](float K) { return FMath::Exp(-T * K); };
	switch (V.Noise)
	{
	case ERaceNoise::Beep: Until(0.35f); return Horn(V.Phase, 392.f * P, Dt) * FMath::Min(T * 80.f, 1.f) * FMath::Clamp((0.3f - T) * 12.f, 0.f, 1.f) * 0.30f;
	case ERaceNoise::Go: Until(0.95f); return (Horn(V.Phase, 784.f, Dt) + Horn(V.Phase2, 587.f, Dt) * 0.6f) * FMath::Min(T * 80.f, 1.f) * FMath::Clamp((0.9f - T) * 3.f, 0.f, 1.f) * 0.22f;
	case ERaceNoise::Pickup: Until(0.45f); { static const float N[] = { 659, 880, 1109, 1319 }; return (Tone(V.Phase, Tune(N, 0.06f, T) * P, Dt) + 0.3f * Tone(V.Phase2, Tune(N, 0.06f, T) * 2.f, Dt)) * Fade(6.f) * 0.22f; }
	case ERaceNoise::Throw: Until(0.4f); V.Low += (White() - V.Low) * (0.05f + 0.25f * T); return V.Low * FMath::Sin(FMath::Min(T / 0.38f, 1.f) * PI) * 0.8f;
	case ERaceNoise::Splash:
	{
		Until(0.9f);
		V.Low += (White() - V.Low) * (0.35f * Fade(3.f) + 0.03f); V.Low2 += (V.Low - V.Low2) * 0.5f;
		return (V.Low2 * Fade(4.f) * 0.95f + Tone(V.Phase, (190.f - 130.f * FMath::Min(T * 5.f, 1.f)) * P, Dt) * Fade(14.f) * 0.5f);
	}
	case ERaceNoise::Bonk: Until(0.4f); V.Low += (White() - V.Low) * 0.2f; return (Tone(V.Phase, (150.f + 160.f * Fade(30.f)) * P, Dt) * Fade(13.f) + V.Low * Fade(40.f)) * 0.55f;
	case ERaceNoise::Slip: Until(0.9f); return Tone(V.Phase, (500.f + 900.f * T + 90.f * FMath::Sin(T * 60.f)) * P, Dt) * FMath::Sin(FMath::Min(T / 0.85f, 1.f) * PI) * 0.16f;
	case ERaceNoise::Creak: Until(0.45f); V.Low += (White() - V.Low) * 0.4f; return FMath::Tanh((Tone(V.Phase, 70.f + 40.f * FMath::Sin(T * 40.f), Dt) + V.Low * 0.4f) * 3.f) * Fade(4.f) * 0.3f;
	case ERaceNoise::Crash:
	{
		Until(1.6f);
		V.Low += (White() - V.Low) * (0.25f * Fade(5.f) + 0.02f);
		const float Planks = FMath::Frac(T * 17.f + FMath::Sin(T * 9.f)) < 0.25f ? White() * 0.35f * Fade(3.5f) : 0.f;
		return FMath::Tanh((V.Low * 2.2f * Fade(2.6f) + Tone(V.Phase, 62.f * (0.5f + 0.5f * Fade(4.f)), Dt) * Fade(4.f) + Planks) * 1.4f) * 0.75f;
	}
	case ERaceNoise::Squawk:
	{
		Until(0.75f);
		const float K = FMath::Frac(T / 0.25f);
		return FMath::Tanh((Tone(V.Phase, (1250.f - 520.f * K) * P, Dt) + 0.5f * Tone(V.Phase2, (2500.f - 1040.f * K) * P, Dt)) * 2.5f) * FMath::Sin(FMath::Min(K * 1.2f, 1.f) * PI) * 0.15f;
	}
	case ERaceNoise::Points: Until(0.22f); return Tone(V.Phase, 988.f * P, Dt) * Fade(16.f) * 0.16f;
	case ERaceNoise::Whoosh: Until(0.6f); V.Low += (White() - V.Low) * 0.09f; return V.Low * FMath::Sin(FMath::Min(T / 0.6f, 1.f) * PI) * 1.1f;
	case ERaceNoise::Scream: // a cartoon "waaah" falling away
		Until(1.1f);
		return FMath::Tanh((Tone(V.Phase, (720.f - 330.f * T + 28.f * FMath::Sin(T * 48.f)) * P, Dt) + 0.45f * Tone(V.Phase2, (1440.f - 660.f * T) * P, Dt)) * 1.8f) * FMath::Min(T * 25.f, 1.f) * FMath::Clamp((1.05f - T) * 1.6f, 0.f, 1.f) * 0.13f;
	case ERaceNoise::Win:
	{
		Until(1.9f);
		static const float N[] = { 523, 659, 784, 1047, 784, 1047, 1319, 1319, 1319 };
		return (Horn(V.Phase, Tune(N, 0.13f, T), Dt) + 0.5f * Horn(V.Phase2, Tune(N, 0.13f, T) * 0.75f, Dt)) * FMath::Clamp((1.85f - T) * 2.f, 0.f, 1.f) * 0.2f;
	}
	case ERaceNoise::Lose:
	{
		Until(1.7f);
		static const float N[] = { 392, 370, 349, 330, 330 };
		return Horn(V.Phase, Tune(N, 0.32f, T) * (1.f + 0.012f * FMath::Sin(T * 34.f)), Dt) * FMath::Clamp((1.65f - T) * 2.f, 0.f, 1.f) * 0.2f;
	}
	default: bDone = true; return 0.f;
	}
}

int32 URaceSound::OnGenerateAudio(float* Out, int32 Num)
{
	{
		FScopeLock Lock(&Guard);
		for (const FVoice& V : Waiting) { if (Voices.Num() > 15) Voices.RemoveAt(0); Voices.Add(V); }
		Waiting.Reset();
	}
	const float Dt = 1.f / Rate;
	const float Ease = 1.f - FMath::Exp(-9.f * Dt);
	float Vol[3], Rev[3];
	int32 Kind[3];
	for (int32 m = 0; m < 3; ++m) { Vol[m] = Motors[m].Volume.load(); Rev[m] = Motors[m].Rev.load(); Kind[m] = Motors[m].Kind.load(); }
	for (int32 i = 0; i < Num; ++i)
	{
		float Mix = 0.f;
		for (int32 v = Voices.Num() - 1; v >= 0; --v)
		{
			bool bDone = false;
			Mix += Sample(Voices[v], Dt, bDone) * Voices[v].Volume;
			if (bDone) Voices.RemoveAtSwap(v, EAllowShrinking::No);
		}
		for (int32 m = 0; m < 3; ++m)
		{
			MotorVolume[m] += (Vol[m] - MotorVolume[m]) * Ease;
			MotorRev[m] += (Rev[m] - MotorRev[m]) * Ease;
			if (MotorVolume[m] < 0.004f) continue;
			// Boards hiss and whine, flamingos putter, boats grumble.
			const float Hz = Kind[m] == 0 ? 150.f + 260.f * MotorRev[m] : Kind[m] == 1 ? 62.f + 110.f * MotorRev[m] : 30.f + 52.f * MotorRev[m];
			MotorPhase[m] = FMath::Frac(MotorPhase[m] + Hz * Dt * 0.5f);
			const float A = MotorPhase[m] * Turn;
			const float N = White();
			MotorLow[m] += (N - MotorLow[m]) * (Kind[m] == 0 ? 0.30f : 0.08f);
			float S = Kind[m] == 0 ? MotorLow[m] * 0.8f + FMath::Sin(A * 4.f) * 0.10f : Kind[m] == 1 ? FMath::Tanh((FMath::Sin(A * 2.f) + FMath::Sin(A) * 0.7f) * 2.f) * 0.35f + MotorLow[m] * 0.2f : FMath::Tanh((FMath::Sin(A * 2.f) + 0.8f * FMath::Sin(A) + 0.5f * FMath::Sin(A * 3.f)) * 2.4f) * 0.42f;
			Mix += S * MotorVolume[m] * 0.16f;
		}
		Out[i] = FMath::Tanh(Mix);
	}
	return Num;
}
