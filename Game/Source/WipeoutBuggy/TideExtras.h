#pragma once

// What a special way to play changes in a game: a journey, a puzzle, curses after the last wave, an island somebody made.
// Everything in here is neutral in a usual game, and then nothing of it changes even the last digit. Plain C++, no Unreal.
#include "TideIslands.h"

namespace Tide
{
	/** What makes a game harder for a prize. Each asks for another crew, not only for a bigger one. TideCurses.cpp says what they do. */
	enum class Curse { Union, Fog, Raincoats, Boots, Helmets, Coffee, Rent, Rings, Diva, Kites, Boxes, Hats, Strike, Stowaways, Downhill };
	/** After the last wave nobody brings children along once this many are on the island, so that it never gets slow. */
	constexpr size_t MostPack = 260;
	constexpr int Curses = 15, CurseTop = 3;

	struct Extras
	{
		/** Waves of its own instead of the island's. Empty is the usual ones. The game is won after the last. */
		std::vector<Set> Waves;
		/** How many waves later than its number a wave counts: how strong they are, and what they pay. */
		int Shift = 0;
		/** Times everybody's health, times that of bosses on top, and times all XP. */
		float Health = 1, Bosses = 1, Pay = 1;
		/** Times what the driver learns from a wave. */
		float Wits = 1;
		/** How many steps a tower can go at most. */
		int Roof = 99;
		/** Nothing is built, changed or set off any more: it runs by itself. */
		bool bFixed = false;
		/** Towers stand only here. Empty is anywhere. */
		std::vector<Point> Pads;
		/** Things this game goes without. */
		bool bNoPrizes = false, bNoCrates = false, bNoSea = false, bNoEvents = false, bNoSelling = false, bNoBag = false;
		/** How strong each curse is, 0 to CurseTop. Set them with Match::Hex. */
		unsigned char Ranks[Curses] = {};
		bool bCursed = false;
		/** After the last wave: the curse that comes with each of the three prizes on the table, or -1, and how many were taken. */
		int Offered[3] = { -1, -1, -1 };
		int Bargains = 0;
		/** One for each step of a curse in each wave that was held after the last one. */
		int Carried = 0;
		int Rank(Curse C) const { return Ranks[int(C)]; }
		int AllRanks() const { int N = 0; for (const int R : Ranks) N += R; return N; }
	};
}
