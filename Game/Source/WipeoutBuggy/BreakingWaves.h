#pragma once

#include "CoreMinimal.h"

// The Crowd menu, the live ride and mid-wave snapshots share these limits.
namespace BreakingWaves
{
	inline constexpr int32 DefaultStart = 24;
	inline int32 FirstWave = DefaultStart;
	inline constexpr double ExposedSeconds = 4.;
	inline constexpr float MaxRecovery = 6.f;
}
