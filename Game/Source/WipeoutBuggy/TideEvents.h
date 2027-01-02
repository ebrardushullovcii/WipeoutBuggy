#pragma once

// What every island of the overhead game does by itself: a wave, a train of snow, a plane that lands on the road. No Unreal in here.
#include "TideIslands.h"

namespace Tide
{
	enum class Happens { Nothing, BigWave, Ring, Flood, Sandstorm, Plane, Ferry, KingTide, Avalanche, Castle, DamOpens, Shortcut, Winds, Roundabout, Encore, FreeRide, Whale, HappyHour, PowerCut, LowCloud, FleaMarket, BlackIce, FullBeam, Closing, Saucer, ShiftRoad, SplitRush };
	struct Event
	{
		Happens What = Happens::Nothing;
		/** Its name, what the sign says a wave ahead, and how to make use of it. */
		const char *Name = "", *Soon = "", *Tip = "";
		/** The first wave with it, and how many waves from one to the next. */
		int First = 3, Every = 4;
		/** Seconds into the wave, and how long it lasts. */
		float At = 14, Lasts = 10;
		/** Whatever comes along here hits everybody within Wide once. Without a path it runs down the first road from the tank. Tail is how long it is. */
		std::vector<Point> Path = {};
		float Fast = 400, Wide = 60, Tail = 0;
		/** It comes as a wall across the whole island, not as a ball. */
		bool bFront = false;
		/** What it takes from everybody's full health, how far back it throws them, and how long towers in its way need to wake up. */
		float Harm = 0, Back = 0, Doze = 0;
		/** While it lasts: how fast everybody walks and how far towers see. */
		float Pace = 1, Reach = 1;
	};
	extern const Event (&Events)[Places];
	Event& DrawnEvent();

	/** The one that is going on. */
	struct Happening
	{
		/** Seconds since it began, or below zero. */
		float Age = -1;
		/** How far along its path it is, and where. */
		float Gone = 0;
		Point Pos;
		/** The road the ferry or the wind has chosen, or -1. */
		int Road = -1;
		/** Counts them, so that the picture knows when a new one starts. */
		int Number = 0;
		/** Who has had it already. */
		std::vector<unsigned> Done;
		/** Riders who jump over the hole, and how far they are, from 0 to 1. */
		struct Leap { unsigned Id; float Share; };
		std::vector<Leap> Leaps;
		bool On() const { return Age >= 0; }
	};
	/** Where the short cut leaves the road and where it comes back, in units along it. */
	struct Gap { float From, To; };
	Gap ShortCut(const Trail& Road);
}
