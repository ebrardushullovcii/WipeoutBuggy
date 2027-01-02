#pragma once

// Extra islands added ahead of the Surfer king's stage (numbers 14 to 16) and their island-specific rules.
// Plain C++20, no Unreal headers, so every harness tool can compile it directly.
#include "TideCareer.h"
#include "TideDefense.h"
#include "TideEvents.h"
#include "TideIslands.h"
#include "TideShape.h"
#include <vector>

namespace Tide
{
	/** Number of extra regular islands inserted ahead of The King's Stage. */
	constexpr int ExtraMaps = 1;

	/** Island 14+ definitions (Slot 0 = Roundabout). */
	Island ExtraIsland(int Slot);
	Event ExtraEvent(int Slot);
	Relief ExtraRelief(int Slot);
	std::vector<Set> ExtraOwnWaves(int Slot);
	void ExtraBosses(int Slot, int (&Out)[3]);
	Job ExtraJob(int Slot, int Which);

	/** First and second pass of the closed ring's east exit junction along the road. */
	struct LoopSpan { float Start = 0, Exit = 0; };
	LoopSpan RingSpan(const Trail& Road);

	/** Runs island-specific event rules for the extra islands. Returns true if handled. */
	bool HandleExtraEvent(Match& G, const Event& E, float Dt, std::vector<float>& StepStart);
}
