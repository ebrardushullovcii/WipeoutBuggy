#pragma once

#include "CoreMinimal.h"

// The Crowd menu, the live ride and mid-wave snapshots share these limits.
namespace BreakingWaves
{
	inline constexpr int32 DefaultStart = 6;
	inline int32 FirstWave = DefaultStart;
	inline constexpr int32 DefaultExtra = 65;
	inline constexpr int32 DefaultEasyExtra = 15;
	inline int32 ExtraPercent = DefaultExtra;
	inline int32 EasyExtraPercent = DefaultEasyExtra;
	inline constexpr float ExposedSeconds = 3.f;
	// From wave 10 on several landings ride in one after the other, with extra
	// riders. The waves before it grow towards that: whole packs by FullWave.
	// At 0 % they stay small and far apart until 10.
	inline constexpr int32 FullWave = 9;
	inline constexpr int32 DefaultRise = 100;
	inline int32 RisePercent = DefaultRise;
	inline float Grown(int32 Wave)
	{
		return Wave >= 10 ? 1.f : FMath::Clamp((Wave - DefaultStart) * RisePercent * .01f / (FullWave - DefaultStart), 0.f, 1.f);
	}
	inline float Gap(int32 Wave) { return FMath::Lerp(25.f - FMath::Min(Wave, 10), 4.f, Grown(Wave)); }
	inline int32 Riders(int32 Wave, int32 Count)
	{
		return FMath::RoundToInt(FMath::Lerp(float(FMath::Min(Count, 5 + 2 * FMath::Max(Wave - DefaultStart, 0))), float(Count), Grown(Wave)));
	}
	// The 720 and 900 cm steering probes end on exact multiples of 45 cm.
	// Subtracting two world positions can put the same leg a few thousandths of a cm
	// either side of that boundary. Do not change every ground sample when it does.
	inline int32 LaneSamples(float Length, float Cell)
	{
		return FMath::Max(1, FMath::CeilToInt((Length - .01f) / (Cell * .45f)));
	}
	inline bool InBurst(int32 Wave, double Now, double Next)
	{
		return Wave >= FirstWave && (Wave >= 19 || Now + 1.6 * Grown(Wave) >= Next);
	}
	inline bool CanRide(FName Name, int32 Wave)
	{
		return Name == "Surfer" || Name == "SurferNoodles" || (Wave >= 10 && Name == "SurferKitchen");
	}
	// The preview can promise only an upper bound. Both the time between
	// bursts and the room to land are checked again when the group arrives.
	inline int32 Places(FName Name, int32 Wave, int32 Count, FName Difficulty)
	{
		const int32 Percent = Difficulty == "Easy" ? EasyExtraPercent : ExtraPercent;
		if (!Percent || Wave < 10 || Wave < FirstWave || !CanRide(Name, Wave)) return 0;
		return FMath::RoundToInt(Count * Percent * .01f);
	}
}
