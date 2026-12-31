#pragma once

#include "CoreMinimal.h"

namespace TripSettings
{
	inline int32 Limit = 1000, BossGoal = 6, CardsGoal = 0, Seed = 0;
	inline float Density = 1.f, BossPeriod = 180.f, GoalSeconds = 1200.f, XpRate = 1.f, Speed = 1.f, Tough = 1.f, BossTough = 1.f;
	inline float Tricks = 1.f, RowTime = 26.f, PrizeTime = 48.f;
	/** Enemies and bosses: how hard their own moves hit, how long you're warned, and how long a boss rests between two moves. */
	inline float Danger = 1.f, Warning = 1.f, BossRest = 1.f;
	/** How hard the crowd hits. */
	inline float Contact = 1.f;
	/** The crowd around the car: metres they keep from it, how many jump at it at once, how hard one such jump hits, how long you see it coming, and how long a full car lasts among them at least. */
	inline float Keep = 3.f, Jumpers = 6.f, JumpHits = 1.f, JumpWarning = .5f, Surrounded = 6.f;
	/** Metres a boss keeps in front of a car that drives, so you can see him. 0 lets him follow. And how many people a second there can be at most. */
	/** How clearly a hit on the car shows: the red side of the screen, the shake and the number. 0 is off. */
	inline float HitShows = 1.f;
	/** The clock and the level stay on the screen. Otherwise they only come when something happens, like the wave in a round. */
	inline bool bClock = true;
	inline float BossAhead = 27.f, MostNew = 90.f;
	/** Seconds a boss lasts at least. */
	inline float BossLasts = 12.f;
	/** Endless: how fast it gets worse after the win. 0 leaves it as it was. */
	inline float Overtime = 1.f;
	inline bool bThemes = true, bJobs = true, bElites = true;
	/** How hard stunts hit, how often a card is one, how many cards can be rolled again or thrown out in a trip, and how many prizes a chest has at least. */
	inline float StuntPower = 1.f, StuntShare = 1.f;
	/** The shop: whether what was bought counts, what things cost, and how much a coin is worth. */
	inline bool bShop = true;
	inline float Prices = 1.f, MoneyRate = 1.f;
	/** Driving is the first weapon of a trip: how much harder the car rams than in an ordinary round, and how much of the dents it keeps. */
	inline float RamPower = 2.5f, RamDents = .35f;
	inline int32 Rolls = 2, Throws = 2, Prizes = 1;
	inline bool bPair = false, bPowers = true, bChases = true, bChallenges = true;
	// The land. Scenery is how much stands around, Belts how fast they run in m/s, Knock how much boost a tree gives.
	inline float Scenery = 1.f, Belts = 9.f, Knock = .03f, Hold = 4.f;
	/** How the land looks: each with its own map's light, clouds and water, how strong the sun is, how thick the haze, and how much is drawn on the ground besides its paint. */
	inline bool bOwnLight = true, bClouds = true, bWater = true, bClearView = true;
	inline float SunPower = 1.f, Haze = 1.f, GroundDetail = 1.f;
	inline bool bSolid = true, bSights = true;
}
