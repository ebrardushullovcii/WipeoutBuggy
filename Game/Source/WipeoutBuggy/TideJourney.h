#pragma once

// The journey: seven islands in a row, on a map with forks. Towers stay behind. The tank's lives, the driver and the prizes travel along.
// Between two islands there's a shop, a repair, or something that happens on the way. The Surfer king waits at the end.
// The seed decides everything, so a journey can be saved as one line of text and goes on just like that. Plain C++, no Unreal.
#include "TideDefense.h"
#include "TideTalents.h"
#include <string>

namespace Tide
{
	constexpr int Stops = 7, Lanes = 3, HardSteps = 10, Offers = 3, Meetings = 20, StopRules = 19;

	/** What lies on the way to an island. */
	enum class Way { Straight, Shop, Repair, Event };
	/** What one gets for holding an island. */
	enum class Bounty { Prize, Cash, Lives, Lesson };
	/** A rule for one island: a curse, or one of the special rules, or nothing. */
	struct StopRule { const char *Name, *Art; int Hex = -1, Play = 0; const char* Line = nullptr; };
	extern const StopRule Signs[StopRules];

	struct Stop
	{
		int Map = -1, Waves = 8, Boss = Van;
		/** One of Signs, and how strong it is if it's a curse. */
		int Sign = 0, Rank = 1;
		Bounty Gets = Bounty::Cash;
		/** Which prize, or how much. */
		int Much = 0;
		Way Before = Way::Straight;
		/** One bit for each lane of the next column a road leads to. */
		int Roads = 0;
		bool On() const { return Map >= 0; }
	};

	/** What can happen to somebody on the way. */
	enum class Deed { None, Cash, Lives, Room, Lesson, Prize, Lose, Hex, Start, Calm };
	struct Outcome { Deed What = Deed::None; int Much = 0; };
	struct Reply
	{
		const char* Label;
		/** How often it goes well, out of ten. */
		int Luck;
		Outcome Good[2];
		const char* Well;
		Outcome Bad[2] = {};
		const char* Oops = "";
	};
	struct Encounter { const char *Name, *Art, *Line; Reply Answers[2]; };
	extern const Encounter Encounters[Meetings];

	/** Each step keeps what the ones before it brought. */
	struct Harder { const char *Name, *Line; };
	extern const Harder Hards[HardSteps+1];

	/** One thing in a shop. */
	struct Ware { enum What { APrize, ALesson, SomeLives, MoreRoom, EarlyStart, QuietDay }; What Kind = APrize; int Much = 0, Price = 0; };

	struct Journey
	{
		enum class Stage { Map, Visit, Island, Won, Lost };
		unsigned Seed = 1;
		/** How hard, 0 to HardSteps. */
		int Step = 0;
		Stage Now = Stage::Map;
		/** How many islands are behind, and the lane of each one that was chosen. The last one is where the tank is or goes to. */
		int Done = 0;
		std::vector<int> Path;
		int Lives = 20, Full = 20, Cash = 0;
		int Driver = 0, Level = 1, Learned = 0, Talents[TalentTiers] = { -1, -1, -1 };
		unsigned Taken = 0;
		/** For the next island only: percent more XP at the start, no rule, and curses somebody brought along. */
		int Head = 0;
		bool bCalm = false;
		unsigned char Hexes[Curses] = {};
		/** In the shop: one bit for each ware that is gone. On the way: which answer was given, or -1, and whether it went well. */
		int Gone = 0, Answered = -1;
		bool bWell = false;
		/** For the last page. */
		int Waves = 0, Popped = 0, Lost = 0;

		bool On() const { return !Path.empty() || Now != Stage::Map || Done > 0; }
		bool Over() const { return Now == Stage::Won || Now == Stage::Lost; }
		/** An island of the map. Columns count from 0. */
		Stop At(int Column, int Lane) const;
		/** The one that is played, visited or was just held. */
		Stop Here() const;
		/** F1: this happens on the way, whatever lies there. Below zero it's what the map says. Not saved. */
		int Try = -1;
		/** Lanes one can go to now, one bit each. */
		int Open() const;
		bool Go(int Lane);

		Ware Offer(int Which) const;
		bool Buy(int Which);
		/** At a repair: 0 mends the tank, 1 is an hour of driving school. */
		bool Mend(int Which);
		int Mends() const;
		/** What happens here, and what comes of an answer. */
		int Event() const;
		bool Answer(int Which);
		/** How often it goes well on this step, out of ten, and whether one has what it takes. */
		int LuckOf(int Which) const;
		bool Can(int Which) const;
		/** What the last answer really brought, for the page. Prizes by name. */
		std::vector<Outcome> Brought;
		/** On to the island. From the shop at any time, otherwise once something was chosen. */
		bool Leave();

		/** Lays out the island: its waves, its rule, and everything that travels along. */
		void Begin(Match& G) const;
		/** After its last wave, or when the tank is gone. */
		void Finish(const Match& G);
		/** What holding this one brings in cash, with so many lives left. */
		int Wage() const;

		std::string Write() const;
		bool Read(const std::string& Line);

	private:
		unsigned Dice(unsigned Salt) const;
		void Do(Outcome E, unsigned Salt);
		void Gain(int Prize);
	};
	/** Sets out with this driver. */
	Journey SetOut(unsigned Seed, int Step, int Driver);
	void TryJourney(const float* Values);
	/** Curse and special rule in words. */
	const char* LineOf(const Stop& S);
	std::string NameOf(const Stop& S);
}
