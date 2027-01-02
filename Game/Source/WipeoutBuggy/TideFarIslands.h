#pragma once

// The islands between the Roundabout and the king's, each with a rule of its own (TideQuirks.h). No Unreal in here.
#include "TideCareer.h"
#include "TideEvents.h"
#include "TideIslands.h"
#include "TideMoreIslands.h"
#include "TideQuirks.h"
#include "TideShape.h"
#include <vector>

namespace Tide
{
	constexpr int FarMaps = 11, FarFirst = 12 + ExtraMaps;
	static_assert(FarFirst + FarMaps == Throne, "Maps in TideIslands.h has to count every island");
	/** One row for each of them in every table of islands. */
#define FAR_ISLANDS(Row) Row(0), Row(1), Row(2), Row(3), Row(4), Row(5), Row(6), Row(7), Row(8), Row(9), Row(10),
#define FAR_JOBS(Slot) { FarJob(Slot, 0), FarJob(Slot, 1), FarJob(Slot, 2), FarJob(Slot, 3) }

	enum class Far { Carousel, Stones, GoldMile, Cord, Lookout, Spring, Iceberg, Beacon, Bargain, Maze, Twins };
	Island FarIsland(int Slot);
	Event FarEvent(int Slot);
	Relief FarRelief(int Slot);
	Custom FarCustom(int Slot);
	std::vector<Set> FarWaves(int Slot);
	void FarBosses(int Slot, int (&Out)[3]);
	Job FarJob(int Slot, int Which);
}
