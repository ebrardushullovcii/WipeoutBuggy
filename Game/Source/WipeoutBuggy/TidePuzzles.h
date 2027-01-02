#pragma once

// Puzzles: a few places to build, a few kinds of towers, a purse, and one to three waves. Nobody may reach the tank. Everything is built before it starts,
// and then it runs by itself. harness/tide/puzzles.cpp plays every possible crew, so each one is known to have an answer. Plain C++, no Unreal.
#include "TideDefense.h"
#include <string>

namespace Tide
{
	/** One tower of an answer, as it stands when everything has been bought. Look is whom it aims at first, if the player chose that. */
	struct Post { int Pad = 0, Type = 0, A = 0, B = 0, Merge = -1, MateType = -1, MateA = 0, MateB = 0, Look = -1; int Cost() const; };
	using Answer = std::vector<Post>;
	struct Puzzle
	{
		const char *Name, *Ask, *Hint;
		int Map;
		/** How many steps each tower can go. */
		int Roof;
		/** One bit for each kind of tower there is. */
		unsigned Kinds;
		int Purse;
		/** What has to be left over for three stars and for two. */
		int Three, Two;
		float Health;
		/** How deep into a usual game these waves are, for armour and bosses. */
		int Shift;
		std::vector<Point> Pads;
		std::vector<std::vector<Group>> Waves;
		/** A curse that lies on it, or none. */
		std::vector<std::pair<Curse, int>> Hexes = {};
		/** One way to do it, for the F1 menu and the tests. */
		Answer Best = {};
	};
	extern const std::vector<Puzzle> Puzzles;

	/** What a tower with these steps costs in all. */
	int StepsCost(int Type, int A, int B);
	int CostOf(const Answer& A);
	/** An empty board with this puzzle on it. */
	void Lay(Match& G, const Puzzle& P, unsigned Seed = 77);
	/** What the player has built there, pad by pad. */
	Answer Built(const Match& G, const Puzzle& P);
	/** Lays it again with exactly these towers, so that the same answer always plays the same way, whatever was tried before. */
	void Raise(Match& G, const Puzzle& P, const Answer& A, unsigned Seed = 77);
	/** The towers alone, on a board that is laid already. */
	void Stand(Match& G, const Puzzle& P, const Answer& A);
	int StarsFor(const Puzzle& P, int Left);
}
