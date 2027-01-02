#pragma once

// Curses: what comes with a prize once a game goes on after the last wave. The journey uses them too. Plain C++, no Unreal.
#include "TideDefense.h"
#include <string>

namespace Tide
{
	struct Hexed { const char *Name, *Art; /** What it does at each of its three strengths. */ const char* Line[CurseTop]; /** What to build against it. */ const char* Help; };
	extern const Hexed Hexes[Curses];
	/** I, II or III. */
	const char* Roman(int Rank);
	/** Everything that is cursed in this game, for saving: one digit each. */
	std::string Hexline(const Extras& E);
	void Unhex(Match& G, const std::string& Line);
	/** After the last wave, one bargain every so many waves. */
	constexpr int BargainEvery = 5;
	/** How much steeper it gets with each wave after the last, by level, so that the end comes between wave 60 and 120. */
	struct Slope { float First, Then; };
	extern const Slope Slopes[Levels];
	/** What one wave held after the last counts on each level. */
	extern const int WavePoints[Levels];
	/** And for every step of a curse that was carried through a wave. */
	constexpr int CursePoints = 4;
}
