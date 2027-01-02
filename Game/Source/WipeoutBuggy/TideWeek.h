#pragma once

// What is on this week: the boss of the week, a giant with five tiers, and the time trial. The date alone decides, so it's the same for everybody.
// Plain C++ without Unreal. TideDefense.h includes it, because a match carries one of them.
#include "TideIslands.h"
#include <memory>
#include <vector>

namespace Tide
{
	/** What kind of event a match belongs to. */
	enum class Show { Nothing, Giant, Trial };

	/** A boss of the week. Name is what he's called as a giant, Trick what every burst ring sets off, Answer what helps. */
	struct Colossus { const char *Name, *Trick, *Answer; };
	constexpr int Giants = 10, GiantTiers = 5, GiantEvery = 6, GiantWaves = GiantTiers*GiantEvery, GiantRings = 3, GiantLives = 40;
	/** In the order of the bosses, the surf van first. */
	extern const Colossus Colossi[Giants];
	/** Health of each tier, and how much of it each boss has. harness/tide/weekly.cpp finds the second. */
	extern float GiantNeeds[GiantTiers], GiantOwn[Giants];
	/** Lives that come back, and XP, for every tier that is beaten. */
	constexpr int GiantHeals = 5;
	constexpr int GiantPays(int Tier) { return 150 + 100*Tier; }
	/** Shells for each tier, the first time in its week, and for each in extra large. */
	constexpr int GiantShells[GiantTiers] = { 1, 1, 2, 2, 3 };

	constexpr int TrialWaves = 15, TrialLives = 30, TrialCoins = 700, TrialKinds = 8, TrialFine = 3;
	/** Trials begin with this many waves already behind them. */
	constexpr int TrialSkips = 5;

	/** Days count from a Monday, as in Daily. */
	constexpr int WeekOf(int Day) { return Day >= 0 ? Day/7 : -((6-Day)/7); }
	constexpr int DayIn(int Day) { return Day - WeekOf(Day)*7; }
	/** Two trials a week: from Monday to Thursday, and from Friday to Sunday. */
	constexpr int TrialOf(int Day) { return WeekOf(Day)*2 + (DayIn(Day) >= 4 ? 1 : 0); }
	/** Days until the next one, today included. */
	constexpr int GiantDays(int Day) { return 7 - DayIn(Day); }
	constexpr int TrialDays(int Day) { return DayIn(Day) >= 4 ? 7 - DayIn(Day) : 4 - DayIn(Day); }

	/** Everything a match needs to know about its event, and how far it has got. Nothing of it does anything in a usual game. */
	struct Contest
	{
		Show What = Show::Nothing;
		/** The week, or the number of the trial. */
		int Number = 0;
		int Map = 0;
		unsigned Seed = 1, Banned = 0;
		/** In extra large: more health, more tricks, more thirst. */
		bool bLarge = false;
		/** Who drives in a trial. */
		int Driver = -1;
		std::shared_ptr<const std::vector<Set>> Waves;

		// The giant.
		int Boss = -1;
		/** Tiers beaten so far, who of the riders he is right now or 0, and how often he has drunk from the tank in this tier. */
		int Beaten = 0;
		unsigned Id = 0;
		int Laps = 0;
		/** The least health he had left in the tier that is on or comes next, from 1 to 0. */
		float Left = 1;
		/** What his shell has got used to, and what hurt him since the last ring. */
		int Used = 0;
		float Took[7] = {};
		/** His health in the last seconds, twice a second, for whoever can turn back time. */
		float Was[10] = {};
		int Ticks = 0;
		float Tick = 0;
		/** Seconds since he last drank, or since a ring burst, for the picture. Large numbers mean long ago. */
		float Drank = 1.e6f, Burst = 1.e6f;
		/** How many lives he took the last time. */
		int Sip = 0;

		// The clock, which only runs during a wave.
		float Clock = 0;
		/** What it said when each wave began. */
		std::vector<float> Splits;
		/** The player wants the next wave now. */
		bool bHurry = false;

		bool On() const { return What != Show::Nothing; }
		bool Giant() const { return What == Show::Giant; }
		bool Trial() const { return What == Show::Trial; }
		/** The tier that is on or comes next, from 1. */
		int Tier() const { return Beaten < GiantTiers ? Beaten+1 : GiantTiers; }
	};
	Contest GiantOn(int Week, bool bLarge = false);
	Contest TrialOn(int Number);
	/** Seconds the trial would take if every wave followed at once and nobody stood in the way. The medals are measured against it. */
	float Quickest(const Contest& C);
	enum class Medal { None, Bronze, Silver, Gold };
	/** The slowest time in seconds that still gets this medal. Bronze is for everybody who holds out. */
	float MedalTime(const Contest& C, Medal M);
	Medal MedalFor(const Contest& C, float Seconds);
	constexpr int TrialShells[4] = { 0, 1, 2, 3 };
	/** One number for how far somebody got with a giant: whole tiers, and after the point how much of the next one is gone. */
	inline float GiantMark(const Contest& C) { return C.Beaten >= GiantTiers ? float(GiantTiers) : float(C.Beaten) + (1-C.Left)*.999f; }
}
