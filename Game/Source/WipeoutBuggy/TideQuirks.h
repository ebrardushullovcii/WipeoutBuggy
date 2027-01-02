#pragma once

// Some islands have a rule of their own that holds the whole game and changes how you build there: a turntable, rocks for one tower each,
// a road that pays, cables, a view that grows with the hill. No Unreal in here, so the counting tools play by the same rules.
#include "TideIslands.h"
#include <vector>

namespace Tide
{
	enum class Quirk { None, Turntable, Rocks, Gold, Cord, Lookout, Junk, Floes, Beam, Sale, Maze, Fork };
	/** An island's rule. Every one of them works on any road: what it needs beyond that stands beside it. */
	struct Custom
	{
		Quirk What = Quirk::None;
		/** All a player has to know, in ten words at most. */
		const char* Line = "";
		/** Beam: the lighthouse. Maze: the hedges, each from one circle to the next. Junk: the heaps. Floes: in the order they break off. Turntable: the disc, 76 or more from every road at its rim. Cord: the sockets, and how far a cable goes from each. */
		std::vector<Pool> Where = {};
		/** Gold: what a surfer pays on the gold and before it. Lookout: how far the lowest and the highest tower see. */
		float Less = 1, Much = 1;
		/** Gold: the share of the road where it starts. */
		float From = 1;
	};
	/** The rule of an island, or one that says None. */
	const Custom& CustomOf(int Map);
	/** The one of the island a player has drawn. TideMakerPlay.cpp fills it in. */
	Custom& DrawnCustom();

	/** Nobody builds this close to the rim of a turntable, on either side. Then whoever turns never meets whoever stands. */
	constexpr float Rim = 50;
	/** From one tower to the next, as far as a cable goes. */
	constexpr float CableLong = 200;
	/** The socket itself stands here. */
	constexpr float SocketRoom = 70;
	/** Towers with more cables than this between them and the socket go out when the power does. */
	constexpr int SafeLinks = 2;

	/** How near the driver has to be to a heap, how many seconds of a wave it takes to clear one and what lies under it. */
	constexpr float TidyNear = 105, TidyTakes = 20;
	constexpr int TidyPays = 60;
	/** The wave after which the first floe drifts away, and how many waves later each of the others. */
	constexpr int FloeFirst = 4, FloeEvery = 5;

	/** How far to the side of its middle the lighthouse's beam still reaches. */
	constexpr float BeamWide = 58;

	/** What a match has to remember for it. */
	struct Oddity
	{
		/** Turntable: how far it has turned since the start and how far it still has to, in radians, and how fast it goes. */
		float Angle = 0, Owes = 0, Pace = 0;
		/** Junk: one bit for each heap that is gone, and how far the others are, from 0 to 1. */
		unsigned Tidy = 0;
		float Work[8] = {};
		/** Floes: how many have drifted away. */
		int Broken = 0;
		/** Beam: where the light points to, in radians on the board, and whether it shines. */
		float Ray = 0;
		bool bLit = false;
		/** Fork: how much more water the first tank has than the second, the lives at that time, and who of two equals goes where next. */
		float Tilt = 0;
		int Had = 0, Next = 0;
		/** The island's event this has already answered to. */
		int Seen = 0;
		float Again = 0;
		/** A game that waited comes back: towers may stand where the cable is gone by now, or where the turntable has brought them. */
		bool bTrust = false;
	};
	/** How high the land is there, in metres, from a grid that is made once for each island. */
	float HeightAt(int Map, Point P);
	/** Maze: whether corn stands between two places. */
	bool Hedged(int Map, Point A, Point B);
	/** Flea market: where along the road the stalls stand, as shares of it. */
	constexpr float Stalls[3] = { .28f, .5f, .72f };
	/** Every place a tower that is built here will stand at during a game. One, unless it's on a turntable. */
	std::vector<Point> Stations(int Map, Point P);
}
