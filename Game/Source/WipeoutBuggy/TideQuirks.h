#pragma once

// Some islands have a rule of their own that holds the whole game and changes how you build there: a turntable, rocks for one tower each,
// a road that pays, cables, a view that grows with the hill. No Unreal in here, so the counting tools play by the same rules.
#include "TideIslands.h"
#include <vector>

namespace Tide
{
	enum class Quirk { None, Turntable, Rocks, Gold, Cord, Lookout };
	/** An island's rule. Every one of them works on any road: what it needs beyond that stands beside it. */
	struct Custom
	{
		Quirk What = Quirk::None;
		/** All a player has to know, in ten words at most. */
		const char* Line = "";
		/** Turntable: the disc, 76 or more from every road at its rim. Cord: the sockets, and how far a cable goes from each. */
		std::vector<Pool> Where = {};
		/** Gold: what a surfer pays on the gold and before it. Lookout: how far the lowest and the highest tower see. */
		float Less = 1, Much = 1;
		/** Gold: the share of the road where it starts. */
		float From = 1;
	};
	/** The rule of an island, or one that says None. */
	const Custom& CustomOf(int Map);

	/** Nobody builds this close to the rim of a turntable, on either side. Then whoever turns never meets whoever stands. */
	constexpr float Rim = 50;
	/** From one tower to the next, as far as a cable goes. */
	constexpr float CableLong = 200;
	/** The socket itself stands here. */
	constexpr float SocketRoom = 70;
	/** Towers with more cables than this between them and the socket go out when the power does. */
	constexpr int SafeLinks = 2;

	/** What a match has to remember for it. */
	struct Oddity
	{
		/** Turntable: how far it has turned since the start and how far it still has to, in radians, and how fast it goes. */
		float Angle = 0, Owes = 0, Pace = 0;
		/** The island's event this has already answered to. */
		int Seen = 0;
		float Again = 0;
	};
	/** How high the land is there, in metres, from a grid that is made once for each island. */
	float HeightAt(int Map, Point P);
	/** Every place a tower that is built here will stand at during a game. One, unless it's on a turntable. */
	std::vector<Point> Stations(int Map, Point P);
}
