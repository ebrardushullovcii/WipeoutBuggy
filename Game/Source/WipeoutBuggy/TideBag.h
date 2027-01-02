#pragma once

// The beach bag: small helpers that are won by playing and used up in a fight. Three for each game, and never in the game of the day or with a special rule.
// Plain C++ like the other rules, so the harness can count with it.

namespace Tide
{
	enum class Helper { Picnic, Drinks, Bus, Bucket, Sand, Moon };
	constexpr int Helpers = 6, MostHelp = 3, MostInBag = 9, Sandbags = 5;
	struct HelperInfo { const char *Name, *Art, *Line; };
	extern const HelperInfo Bag[Helpers];
	/** What a won game puts into the bag: the same for the same game, and a different one for the second. */
	Helper Found(unsigned Seed, int Nth);
}
