#pragma once

#include "CoreMinimal.h"

// The Crowd menu, the live ride and mid-wave snapshots share these limits.
namespace BreakingWaves
{
	inline constexpr int32 DefaultStart = 6;
	inline int32 FirstWave = DefaultStart;
	inline constexpr int32 DefaultExtra = 30;
	inline int32 ExtraPercent = DefaultExtra;
	inline constexpr float ExposedSeconds = 3.f;
	inline bool InBurst(int32 Wave, double Now, double Next)
	{
		return Wave >= FirstWave && (Wave >= 19 || Now + (Wave >= 10 ? 1.6 : 0.) >= Next);
	}
	inline bool CanRide(FName Name, int32 Wave)
	{
		return Name == "Surfer" || Name == "SurferNoodles" || (Wave >= 10 && Name == "SurferKitchen");
	}
}
