// The beach bag: what each helper does on the island.
#include "TideBag.h"
#include "TideDefense.h"
#include <algorithm>

namespace Tide
{
	const HelperInfo Bag[Helpers] = {
		{ "Picnic", "snacks", "XP for a whole wave, right now." },
		{ "Fizzy drinks", "cocktail-glass", "All towers work twice as fast for 12 seconds." },
		{ "Night bus", "norbert-a6", "A double-decker drives down every road, against the surfers." },
		{ "Ice bucket", "brain-freeze", "Everybody freezes for 4 seconds and is easier to hurt. Bosses only for a moment." },
		{ "Sandbags", "king-of-the-sandcastle", "The tank loses nothing for the next 5 lives." },
		{ "Full moon", "tsunami", "The Backwash is ready at once." }
	};
	Helper Found(unsigned Seed, int Nth)
	{
		const int First = int(Seed * 2654435761u >> 16) % Helpers;
		return Helper(Nth ? (First + 1 + int(Seed * 40503u >> 8 & 0xffff) % (Helpers-1)) % Helpers : First);
	}
	bool Match::CanHelp(Helper What) const
	{
		if (Play || More.bNoBag || Finished() || Helped >= MostHelp) return false;
		switch (What)
		{
		case Helper::Picnic: return Pay() > 0;
		case Helper::Drinks: return State == Phase::Running && Built() > 0;
		case Helper::Bus: return State == Phase::Running && !Pack.empty() && !Towers.empty();
		case Helper::Bucket: return State == Phase::Running && !Pack.empty();
		case Helper::Sand: return Bags <= 0;
		case Helper::Moon: return !More.bNoSea && Charge < SeaAt() && Surge < 0;
		}
		return false;
	}
	int Match::Lunch() const { return int(float(90 + 9*Wave)*Pay()); }
	bool Match::Help(Helper What)
	{
		if (!CanHelp(What)) return false;
		++Helped;
		switch (What)
		{
		case Helper::Picnic: Coins += Lunch(); break;
		case Helper::Drinks: for (auto& T : Towers) T.Hurry = std::max(T.Hurry,12.f); break;
		case Helper::Bus:
			// Somebody has to have sent it. Who did counts its wipeouts.
			for (int I = 0; I < int(Roads.size()); ++I) Lay(Towers.front(),Item::Bus,I,Roads[size_t(I)].Length-15,5,95,40+9.f*float(Wave),430,1000,Steps);
			break;
		case Helper::Bucket: for (auto& U : Pack) if (!U.Away()) { Hold(U,U.Boss() ? 6.f : 4.f,true); if (U.Held > 0) U.Iced = std::max(U.Iced,1); } break;
		case Helper::Sand: Bags = Sandbags; break;
		case Helper::Moon: Charge = SeaAt(); break;
		}
		return true;
	}
}
