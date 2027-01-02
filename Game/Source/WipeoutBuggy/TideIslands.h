#pragma once

// The islands of the overhead game: their roads, water, looks and waves. No Unreal in here, so the counting tool can use it too.
#include <cmath>
#include <cstdint>
#include <vector>

namespace Tide
{
	struct Point
	{
		float X = 0, Y = 0;
		Point operator+(Point B) const { return { X+B.X, Y+B.Y }; }
		Point operator-(Point B) const { return { X-B.X, Y-B.Y }; }
		Point operator*(float V) const { return { X*V, Y*V }; }
	};
	inline float DistSq(Point A, Point B) { const float X = A.X - B.X, Y = A.Y - B.Y; return X * X + Y * Y; }
	inline float Distance(Point A, Point B) { const Point D = A - B; return std::sqrt(D.X * D.X + D.Y * D.Y); }

	/** One road with rounded bends. The last point is the tank. */
	struct Trail
	{
		static constexpr int Buckets = 128;
		std::vector<Point> Nodes;
		std::vector<float> Lengths;
		std::vector<Point> SegDelta;
		std::vector<float> SegLenSq;
		std::vector<Point> Spots;
		float Length = 0;
		float BucketStep = 0;
		uint16_t Bucket[Buckets + 1] = {};
		void Layout(int Map, int Road = 0);
		void Lay(const std::vector<Point>& Corners);
		Point At(float Along) const;
		/** Sideways from the middle of the road, one unit long. */
		Point Side(float Along) const;
		float From(Point Place) const;
	};

	/** Water or rock nobody can build on, as a circle. */
	struct Pool { Point At; float Radius; };
	/** Land from A to B, as wide as twice the radius and round at both ends. An island is all of its strips together. */
	struct Strip { Point A, B; float Radius; };
	/** From this share of the road on, everybody goes this much faster. */
	struct Stretch { float From = 1, Pace = 1; };
	/** Turns: rider after rider takes the next road. Tide: the whole wave takes one road, the next wave the next. */
	enum class Split { Turns, Tide };
	enum class Tier { Easy, Medium, Hard, Expert };
	enum class Plant { Palm, Cactus, Fir };
	struct Look { unsigned Sea, Shore, Sand, Lawn, Dirt; Plant Grows; };
	/** A place that gives the tower on it something extra. Kind is one of the signs in TideDefense.h. */
	struct Square { Point At; int Kind; };
	struct Island
	{
		const char *Name, *Line;
		Tier Hardness;
		/** Wins on other islands before this one opens. 0 is open from the start. */
		int Opens;
		Look Paint;
		std::vector<std::vector<Point>> Roads;
		std::vector<Pool> Pools = {};
		Split Rule = Split::Turns;
		Stretch Fast = {};
		/** Of every rider here, so that a short road can still be won. */
		float Health = 1, Pace = 1;
		/** Empty is the usual island, a rounded rectangle from 79,118 to 1402,970. Roads that leave the land are bridges. */
		std::vector<Strip> Land = {};
		std::vector<Square> Squares = {};
		/** Something big stands there, and nobody builds or drives on it. */
		std::vector<Pool> Stands = {};
	};
	constexpr int Maps = 24;
	/** The island a player has drawn comes right after the last one, and TideMaker.cpp fills its place in each table. Nothing that loops over Maps knows about it. */
	constexpr int Homemade = Maps, Places = Maps + 1;
	extern const Island (&Islands)[Places];
	/** How many waves that one has in all, and the wave it starts with. */
	extern int OwnWaves, OwnFirst;
	Island& Drawn();
	/** How far a place is inside the island's shore, negative in the sea. */
	float Inland(int Map, Point P);
	float InlandOf(const std::vector<Strip>& Land, Point P);

	/** In a wave: whichever boss the island has for it. */
	constexpr int Local = -2;
	/** Riders of one kind, one after another. At is seconds after the wave starts. Road -1 lets the island decide. */
	struct Group { int Type, Count; float Gap; float At = 0; int Road = -1; };
	struct Set
	{
		const char* Name;
		std::vector<Group> Groups;
		/** Who stands on the board's announcement: the boss, or else the first group. */
		int Lead = 0, Boss = -1;
		int Count = 0;
		/** Each kind once with how many come, in the order they first appear. */
		struct Some { int Type, Count; };
		std::vector<Some> Coming = {};
	};
	/** Easy, Medium, Hard and Storm, which opens on an island won on Hard. After the last wave a player may go on for as long as they last. */
	struct Grade { int Waves, Lives, Coins; float Health, Pace, Late = 0; };
	constexpr int Levels = 4;
	constexpr Grade Grades[Levels] = { { 20, 30, 280, .35f, .9f, .05f }, { 30, 20, 240, .62f, 1.f, .046f }, { 40, 20, 200, .75f, 1.1f, .031f }, { 50, 15, 200, .83f, 1.15f, .037f } };
	constexpr int Written = 50;
	/** The Surfer king's own island always comes last and has its own thirty waves, on every level. */
	constexpr int Throne = Maps - 1;
	/** Wins on other islands until he asks for a fight. It stays the same however many islands there are. */
	constexpr int ThroneAfter = 13;
	constexpr bool IsThrone(int Map) { return Map == Throne; }
	inline int WavesOn(int Map, int Level) { return Map == Homemade ? OwnWaves : IsThrone(Map) ? 30 : Grades[Level].Waves; }
	/** Wave 1 is the first. Past the written ones a formula makes them, the same ones every time. Bosses are the island's own. */
	const Set& WaveAt(int Number, int Map);
	/** Number is the wave's, as everywhere. The first two are for TideMaker.cpp, which has the third. */
	Set PlainWave(int Number);
	void CloseWave(Set& S);
	const Set& DrawnWave(int Number);
	/** How much more health riders have in this wave than in the first. */
	float Growth(int Number, bool bBoss);
}
