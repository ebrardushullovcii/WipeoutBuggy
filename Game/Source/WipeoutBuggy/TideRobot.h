#pragma once

// Robots that try an island out while it is being made, a little in every picture. Plain C++, no Unreal in here.
#include "TideDefense.h"
#include <random>
#include <vector>

namespace Tide
{
	/** Plays about as well as somebody in their second week: good places, one path for each tower, and it buys what it can. */
	struct Robot
	{
		Match Game;
		void Begin(int Map, int Level, unsigned Seed);
		/** Plays on for so many steps of a thirtieth of a second. True when the game is over. */
		bool Go(int Steps);
		/** Plays somebody else's game for a moment: it only buys, uses abilities and starts the next wave. */
		void Help(Match& Theirs);
		bool Won() const { return Game.State == Phase::Won; }

	private:
		Point Spot(int Trials, float Reach);
		int Choose();
		int Main(const Structure& T);
		void Shop();
		void Act();
		std::mt19937 Dice;
		unsigned Hero = 0;
		std::vector<int> Path;
		int Ticks = 0;
		bool bStuck = false;
	};

	/** What several robots say about the island that is installed. */
	struct Verdict
	{
		int Games = 6, Played = 0, Won = 0, Drawing = -1;
		/** All waves in which somebody lost and all shares of lives the winners had left, added up. */
		float Lost = 0, Left = 0;
		int LostIn() const { return Played > Won ? int(Lost / float(Played - Won) + .5f) : 0; }
		bool Done() const { return Played >= Games; }
		/** Begins again when another island is there. */
		void Work(double Milliseconds);
		void Restart() { Drawing = -1; }
		/** From 0, nobody can lose, to 5, no robot has won it. -1 while nobody knows. */
		int Grade() const;
		static const char* GradeName(int Grade);
		static const char* GradeLine(int Grade);

	private:
		Robot Now;
		bool bPlaying = false;
	};
}
