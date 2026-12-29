#pragma once

#include "CoreMinimal.h"

// The Crowd menu, the live ride and mid-wave snapshots share these limits.
namespace BreakingWaves
{
	inline constexpr int32 DefaultStart = 6;
	inline int32 FirstWave = DefaultStart;
	inline constexpr float ExposedSeconds = 3.f;
}
