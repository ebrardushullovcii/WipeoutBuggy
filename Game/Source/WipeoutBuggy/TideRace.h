#pragma once

// Races between the waves: every third wave a course of gates lights up on the roads and beaches of the island, and the driver may race through it.
// Plain C++ like all rules. Whoever drives the car, the match with Steer or the real car in Unreal, only has to say where it is.
#include "TideIslands.h"
#include "TideWeek.h" // for Medal
#include <algorithm>
#include <utility>
#include <vector>

namespace Tide
{
	/** Two posts across a road or on the beach. Everybody drives through in the order they stand in the list. */
	struct Gate
	{
		Point At;
		/** The way through it, in radians on the board. */
		float Heading = 0;
		/** The road it stands on, or -1 on the beach, and how far along. */
		int Way = -1;
		float Along = 0;
		static constexpr float Half = 52; // from the middle to a post
		Point Ahead() const;
		Point Post(int Side) const;
		/** From 0 to 1 when somebody went through on the way from A to B, in either direction, else -1. */
		float Crossed(Point A, Point B) const;
	};
	struct Course
	{
		const char* Name = "";
		std::vector<Gate> Gates;
		/** A good way to drive it on an empty island, a point every 20 units. Its length, metres uphill, how many of its units are off the road, and how often it goes over an edge. */
		std::vector<Point> Line;
		/** How high the ground is at each of those points, in units like everything else on the board. */
		std::vector<float> High;
		/** Which point of the line lies at each gate. */
		std::vector<int> Doors;
		float Length = 0, Climb = 0, Off = 0;
		int Jumps = 0;
	};
	constexpr int CoursesEach = 3;
	/** The courses of an island: an easy one, one with short cuts and a long one. Code finds them from the roads, hills and water, so a new island has some without further work. */
	const std::vector<Course>& CoursesOn(int Map);

	/** The ground as a car feels it, on squares of 20 units. Heights are metres. */
	struct Terrain
	{
		static constexpr int Cell = 20, W = 96, H = 54;
		std::vector<float> High;
		/** How much it rises to the right and down the board, metres each metre. */
		std::vector<float> East, South;
		std::vector<char> Open, Road;
		/** The middle of every bridge and the last metres before it. Between the rails a car has to stay close to it. */
		std::vector<Point> Spans;
		void Feel(int Map);
		float At(Point P) const;
		static Point Mid(int I) { return { (float(I%W)+.5f)*Cell, (float(I/W)+.5f)*Cell }; }
		static int Of(Point P);
		/** The quickest way for a car that can't climb a wall but may jump off one. Blocked are squares with a tower. Empty when there is none. */
		std::vector<Point> Way(Point From, Point To, const std::vector<char>* Blocked = nullptr) const;
	};
	const Terrain& TerrainOn(int Map);
	/** Makes the line from gate to gate, round whatever is blocked. A gate nobody can get to is taken out. False when too few are left. */
	bool Draw(Course& C, const Terrain& Ground, const std::vector<char>* Blocked = nullptr);

	/** What a course is driven for. The last three work in the next wave. */
	enum class Spoils { Sea, Purse, Gates, Hurry, Wheels, Count };
	struct Spoil { const char *Name, *Line; };
	extern const Spoil Loot[int(Spoils::Count)];

	/** How a car drives, as far as the time it needs goes: units a second at most, how fast it gets there and stops, how hard it turns, and how hard it falls. On the board nothing falls, because it drives up hills like on flat ground. */
	struct Wheels { float Top, Push, Stop, Grip, Fall = 0; };
	/** The match's own car, and the real one with this top speed in metres a second. */
	Wheels OwnWheels();
	Wheels RealWheels(float TopSpeed);
	/** Seconds a good driver needs on this line. */
	float Lap(const Course& C, const Wheels& Car);
	/** How fast a good driver is at each point of the line, from a standing start or in full flight. */
	std::vector<float> Speeds(const Course& C, const Wheels& Car, bool bStands);

	/** What the match knows about races. */
	struct Derby
	{
		/** Offered: the board shows a button. Ready: three, two, one. Over: a try has ended, and there may be another one. */
		enum class Stage { Off, Offered, Ready, Racing, Over };
		static constexpr int Every = 3, Tries = 3;
		static constexpr float Counts = 3.f;
		/** Gold, silver and bronze, times what a good driver needs. After a little more than bronze the race is over. */
		static constexpr float Pars[3] = { 1.1f, 1.35f, 1.9f }, Late = 1.25f;
		Stage Now = Stage::Off;
		/** What each course is driven for this time, and how many tries are left. */
		Spoils Prize[CoursesEach] = {};
		int Left = 0;
		/** The course that was chosen, as it can be driven between today's towers. */
		int Which = -1;
		Course Track;
		float Par[3] = { 0, 0, 0 };
		/** The next gate, and the seconds since the start, or until it and below zero while Ready. */
		int Next = 0;
		float Clock = 0;
		std::vector<float> Splits, Ghost; // at each gate, in this try and in the best one
		/** The best medal and time of this break, and what the last try was. */
		Medal Best = Medal::None, Last = Medal::None;
		float Quickest = 0, Took = 0;
		/** What the last medal brought right away, for the screen. */
		int Brought = 0;
		/** What was won for the next wave, and how good the medal was: 1 to 3. */
		Spoils Power = Spoils::Count;
		int Much = 0;
		/** Somebody else moves the car and says where it is, with Match::Tow. */
		bool bTowed = false;
		Point Was;
		/** Where the driver stood before, and goes again afterwards. */
		Point Home;
		/** Who has gone through which gate in this wave, for gates that stay up. */
		std::vector<std::pair<unsigned,int>> Shocked;
		bool Lit() const { return Now != Stage::Off; }
		bool Driving() const { return Now == Stage::Ready || Now == Stage::Racing; }
		bool Waits() const { return (Now == Stage::Offered || Now == Stage::Over) && Left > 0; }
	};
	/** A reason to drive while a wave is on: a ring on the road near some towers. Who drives through it makes them hurry, and one after the other without missing any makes it better. */
	struct Cheer
	{
		static constexpr float First = 9, Stays = 14, Soon = 6, Later = 14, Reach = 190, Wide = 62;
		static constexpr int Best = 4;
		static float Lasts(int Row) { return 1.5f + .75f*float(Row < Best ? Row : Best); }
		Point Pos;
		/** How long it stays, and how long until there is another one. */
		float Left = 0, Wait = First;
		/** How many in a row, until one is missed. */
		int Row = 0;
		unsigned Dice = 1;
		bool Lit() const { return Left > 0; }
	};
	/** A good driver for a car on a course: what Match::Steer needs to hear right now. For robots, and for the car while it waits for its player. */
	struct Pilot
	{
		size_t At = 0;
		/** How fast it may be at each point of the line, for the course with this length. */
		std::vector<float> Most;
		float For = -1;
		float Gas = 0, Turn = 0;
		bool bBoost = false;
		/** It missed a gate or the whole way, and would be quicker from the last gate. */
		bool bLost = false;
		/** Seconds without getting any farther. */
		float Idle = 0;
		float Care = 1;
		int Missed = -1;
		/** Next is the gate that comes now. */
		void Look(const Course& C, int Next, Point Pos, float Heading, float Pace, const Wheels& Car, float Dt);
		/** It stands at the last gate again, and takes the next one slower than last time. */
		void Again(const Course& C, int Next) { At = size_t(C.Doors[size_t(Next > 0 ? Next-1 : 0)]); Stuck = Idle = 0; bLost = false; Care = std::max(.4f,Care*.72f); Missed = Next; }
		float Stuck = 0;
		Point Here;
	};
}
