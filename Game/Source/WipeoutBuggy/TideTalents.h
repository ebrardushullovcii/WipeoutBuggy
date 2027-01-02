#pragma once

// Hero talents: at levels 3, 6 and 9 every hero picks one of two talents that change how they play.
#include "TideDefense.h"

namespace Tide
{
	constexpr int TalentTiers = 3, TalentChoices = 2;
	constexpr int TalentLevels[TalentTiers] = { 3, 6, 9 };

	struct TalentInfo
	{
		const char *Name, *Art, *Line;
	};

	extern const TalentInfo Talents[Heroes][TalentTiers][TalentChoices];

	inline int TalentTierLevel(int Tier) { return Tier >= 0 && Tier < TalentTiers ? TalentLevels[Tier] : 0; }
	const TalentInfo& TalentOf(int Hero, int Tier, int Choice);
}
