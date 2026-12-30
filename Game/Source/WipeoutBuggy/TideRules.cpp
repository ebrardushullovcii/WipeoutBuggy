// Special rules that change a whole game.
#include "TideDefense.h"
#include <algorithm>

namespace Tide
{
	static constexpr unsigned Without(std::initializer_list<int> Kept)
	{
		unsigned Bits = (1u << Kinds) - 1;
		for (int K : Kept) Bits &= ~(1u << K);
		return Bits;
	}
	const Twist Twists[Twisted] = {
		{ .Name = "Just play", .Line = "The usual rules." },
		{ .Name = "Pay cut", .Line = "Everything earns a quarter less XP.", .Pay = .75f },
		{ .Name = "Piggy bank", .Line = "You get all your XP at the start. There won't be more.", .Purse = { 3600, 7000, 13000 }, .Banned = 1u << Bank },
		{ .Name = "No breaks", .Line = "The next wave comes before you've beaten the last one.", .Nonstop = true },
		{ .Name = "Big trouble", .Line = "The big ones and the bosses take 60% more.", .Large = 1.6f },
		{ .Name = "Hot sand", .Line = "Everybody runs 35% faster.", .Pace = 1.35f },
		{ .Name = "Special delivery", .Line = "Every fifth surfer hides in a cardboard box.", .Boxes = true },
		{ .Name = "Boss parade", .Line = "Every fifth wave brings a boss along.", .Parade = true },
		{ .Name = "Small crew", .Line = "Eight towers at most. Merging makes room.", .Most = 8 },
		{ .Name = "Wind and water", .Line = "Only water cannon, freezer, fan, whirlpool and ramp.", .Banned = Without({ Cannon, Ice, Fan, Whirlpool, Ramp }) },
		{ .Name = "Locals only", .Line = "Only the locals, and a fan against the kites.", .Banned = Without({ Fan, Volume, Urchin, Crab, Shirt, Signpost, Bank }) },
		{ .Name = "Lucky dip", .Line = "Six towers, different ones every time.", .Dip = true },
		{ .Name = "No mercy", .Line = "One life. No selling, no backwash, no Clamantha.", .Lives = 1, .Banned = 1u << Bank, .Pure = true }
	};

	// Called at the start, once the island and the difficulty are set.
	void Match::Bend(unsigned Seed)
	{
		const Twist& R = Rule();
		Dice = Seed ? Seed : 77;
		Banned = R.Banned;
		if (R.Lives) Life = Full = R.Lives;
		if (R.Purse[Level]) Coins = R.Purse[Level];
		if (!R.Dip) return;
		// Always something against flyers and something for crowds, so that every draw can be won.
		for (int I = 0; I < 5; ++I) Roll();
		const auto One = [this](std::initializer_list<int> From) { return *(From.begin() + int(Roll()*float(From.size())) % int(From.size())); };
		unsigned Got = 1u << One({ Cannon, Ice, Fan, Zap });
		Got |= 1u << One({ Cannon, Zap, Light, Fan });
		for (int N = 0; N < 200; ++N)
		{
			int Has = 0;
			for (int K = 0; K < Kinds; ++K) Has += Got >> K & 1;
			if (Has >= 6) break;
			Got |= 1u << (int(Roll()*float(Kinds)) % Kinds);
		}
		Banned = ((1u << Kinds) - 1) & ~Got;
	}
}
