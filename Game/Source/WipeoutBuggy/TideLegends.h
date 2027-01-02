#pragma once

// Legends: the late-game crown of each tower kind.
// A tower on step 6 on one side can ascend by giving up two others of its kind on the other side with step 5+.
// One legend per kind and game.
#include "TideDefense.h"

namespace Tide
{
	constexpr int LegendSacrificeCount = 2;
	constexpr int LegendSacrificeStep = Steps - 1; // step 5 on the other side

	struct LegendInfo
	{
		int Type;
		const char* Name;
		const char* Line;
		int Cost;
		float Every;
		float Radius;
		float PowerMult;
		float PaceMult;
		float ExtraReach;
	};

	extern const LegendInfo LegendTable[Kinds];

	float LegendPower(int KindIndex);
	float LegendPace(int KindIndex);
	float LegendExtraReach(int KindIndex);
}
