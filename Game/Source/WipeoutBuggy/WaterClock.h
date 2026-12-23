#pragma once

#include "CoreMinimal.h"

/** One line of map_events.csv: the wave in which a map's water comes up, how high, and when. Heights in metres, seconds on the round's clock. */
struct FWaterRise
{
	FName Name, Map;
	int32 Wave = 0;
	float High = 0.f, Low = 0.f;
	/** Seconds after the wave before it was beaten. Nobody comes ashore before Ready. */
	float RiseStart = 2.f, RiseSeconds = 12.f, Ready = 14.f;
	/** Seconds after its own wave was beaten. */
	float FallStart = 3.f, FallSeconds = 10.f;
	/** In endless: the first of every so many waves. Zero for never. */
	int32 EndlessEvery = 5;
	FName RiseSound, FallSound;
	float RiseSoundAt = 0.f, FallSoundAt = 0.f;

	/** Whether the water is up in this wave. A list with fewer waves never gets there. */
	bool IsUp(int32 WaveNumber, int32 WaveCount, bool bEndless) const
	{
		if (Wave <= 0 || WaveNumber < 1) return false;
		if (bEndless && WaveNumber > WaveCount) return EndlessEvery > 0 && (WaveNumber - WaveCount - 1) % EndlessEvery == 0;
		return WaveNumber == Wave && WaveCount >= Wave;
	}
};

/** Where the water stands, second by second. It knows nothing about the game, so it can be checked on its own. */
struct FWaterClock
{
	float Level = 0.f, From = 0.f;
	bool bUp = false;
	/** Seconds since it last turned, and what that was a frame ago. */
	float Seconds = 1000.f, Was = 1000.f;
	double Clock = 0.;

	/** At rest, without any way there. */
	void Rest(float At, bool bNowUp = false) { Level = From = At; bUp = bNowUp; Seconds = Was = 1000.f; }

	/** From wherever it is now, up or down. Turning round halfway is fine. */
	void Turn(bool bNowUp, double Now) { bUp = bNowUp; From = Level; Clock = Now; Seconds = Was = -.0001f; }

	/** Now is the round's clock. Call it once a frame. While that clock stands still, the water does too. */
	void Move(const FWaterRise& R, double Now, float Speed)
	{
		Was = Seconds;
		Seconds += FMath::Max((float)(Now - Clock), 0.f) * Speed;
		Clock = Now;
		const float Start = bUp ? R.RiseStart : R.FallStart, Long = bUp ? R.RiseSeconds : R.FallSeconds;
		const float T = FMath::Clamp((Seconds - Start) / FMath::Max(Long, .1f), 0.f, 1.f);
		// Slowly at first and slowly at the end, like a real tide.
		Level = FMath::Lerp(From, bUp ? R.High : R.Low, T * T * (3.f - 2.f * T));
	}

	/** True in the one frame in which the clock passes this second. */
	bool Passes(float Second) const { return Was < Second && Seconds >= Second; }
	bool IsMoving(const FWaterRise& R) const { return Seconds < (bUp ? R.RiseStart + R.RiseSeconds : R.FallStart + R.FallSeconds); }
};
