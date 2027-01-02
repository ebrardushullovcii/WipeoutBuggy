// Special rules that change a whole game.
#include "TideDefense.h"
#include <algorithm>
#include <numeric>

namespace Tide
{
	static constexpr unsigned Without(std::initializer_list<int> Kept)
	{
		unsigned Bits = (1u << Kinds) - 1;
		for (int K : Kept) Bits &= ~(1u << K);
		return Bits;
	}
	static Twist EveryTwist[Twisted+1] = {
		{ .Name = "Just play", .Line = "The usual rules." },
		{ .Name = "Pay cut", .Line = "Everything earns a fifth less XP.", .Pay = .8f },
		{ .Name = "Piggy bank", .Line = "You get all your XP at the start. There won't be more.", .Purse = { 3400, 6000, 10700, 16000 }, .Banned = 1u << Bank },
		{ .Name = "No breaks", .Line = "The next wave comes before you've beaten the last one.", .Nonstop = true },
		{ .Name = "Big trouble", .Line = "Big ones and bosses have 45% more health.", .Large = 1.45f },
		{ .Name = "Hot sand", .Line = "Everybody runs 30% faster.", .Pace = 1.3f },
		{ .Name = "Special delivery", .Line = "Every fifth surfer hides in a cardboard box.", .Boxes = true },
		{ .Name = "Boss parade", .Line = "Every fifth wave brings a boss along.", .Parade = true },
		{ .Name = "Small crew", .Line = "Six towers at most. Merging makes room.", .Most = 6 },
		{ .Name = "Wind and water", .Line = "Only water cannon, freezer, fan, whirlpool and ramp.", .Banned = Without({ Cannon, Ice, Fan, Whirlpool, Ramp }) },
		{ .Name = "Locals only", .Line = "Only the locals, and a fan against the kites.", .Banned = Without({ Fan, Volume, Urchin, Crab, Shirt, Signpost, Bank }) },
		{ .Name = "Lucky dip", .Line = "Six towers, different ones every time.", .Dip = true },
		{ .Name = "No mercy", .Line = "One life. No selling, Backwash, prizes, crates or Clamantha.", .Lives = 1, .Banned = 1u << Bank, .Pure = true },
		{ .Name = "House rules", .Line = "Whoever drew this island made them." }
	};
	const Twist (&Twists)[Twisted+1] = EveryTwist;
	Twist& DrawnRule() { return EveryTwist[Twisted]; }

	const Souvenir Shelf[Souvenirs] = {
		{ "Lucky clover", "lucky", "Start with 30 XP more.", 2 },
		{ "Rubber duck", "duck", "Two more lives.", 5 },
		{ "Wet socks", "wet-socks", "Wet surfers stay wet much longer.", 9 },
		{ "Hot dog", "snacks", "5 XP more after every wave.", 14 },
		{ "Surf trophy", "show-off", "Your hero arrives at level 2.", 19 },
		{ "Stopwatch", "faster-firing", "Towers put out of action are back sooner.", 25 },
		{ "Singing fish", "loud-speakers", "The Backwash starts half full.", 32 },
		{ "Flying tire", "air-time", "Every tower reaches a little farther.", 40 },
		{ "Stuck hourglass", "longer-lasting", "Abilities are ready a little sooner.", 49 },
		{ "Royal sandcastle", "king-of-the-sandcastle", "Everybody is a little slower.", 60 },
		{ "Box of flip-flops", "flip-flop-launcher", "Every tower hits a little harder.", 74 },
		{ "Life ring", "last-stand", "Once a game the sea comes back by itself to save the tank.", 90 }
	};
	const Reward Rewards[Prizes] = {
		{ "Long reach", "bigger-area", "Every tower reaches 10% farther." },
		{ "Overtime", "faster-firing", "Every tower works 10% faster." },
		{ "Heavy water", "critical-hits", "Every tower hits 12% harder." },
		{ "Snow plough", "part-armor", "Your car hits twice as hard, and boost fills twice as fast." },
		{ "Tip jar", "xp-star", "12% more XP for everything." },
		{ "Spare tank", "big-tank", "Six more lives." },
		{ "Cold feet", "frost-exhaust", "Slows last half as long again and slow 12% more." },
		{ "Spring tide", "tsunami", "The Backwash is ready after 20 surfers instead of 30." },
		{ "Air mail", "chest", "Every second wave brings two crates instead of one." },
		{ "Giant slayer", "giant-mode", "Every tower hits bosses and big ones 25% harder." },
		{ "Super glue", "magnetic-personality", "Merging costs half as much." },
		{ "Summer sale", "magnet", "Every upgrade costs 10% less." },
		{ "Domino day", "chain-reaction", "Whoever is washed out knocks over those beside them." },
		{ "Lone wolf", "last-stand", "Towers that stand alone hit 35% harder." },
		{ "Good neighbours", "more-at-once", "Towers hit 8% harder for each tower next door, up to 32%." },
		{ "Starter kit", "garage-bolt", "New towers come with the first step of both paths." },
		{ "Savings jar", "golden-duck", "After every wave you earn 15% on saved XP, up to 120 XP." },
		{ "Second wind", "life-ring-8", "Every wave that loses no life brings one back." },
		{ "Last straw", "hot-potato", "Surfers under an eighth of their health fold on the next hit." },
		{ "Thin ice", "ice-crack", "Slowed surfers take 20% more damage." },
		{ "Pit crew", "repair", "Towers near your car work 30% faster." },
		{ "Applause", "loud-speakers", "Every ability makes all towers twice as fast for 7 seconds." },
		{ "Second helping", "personal-wave", "The Backwash comes back a second time." },
		{ "Wanted poster", "enemy-boss", "Every boss pays 300 XP more." }
	};
	bool Match::Deal(bool bGift)
	{
		if (More.bNoPrizes && !bGift) return false;
		if (Endless && Wave >= Last() && !bGift) return DealBargain();
		// A drawn island may begin later, and only the waves that were played count.
		const int Played = Map == Homemade ? std::max(0, Wave - (OwnFirst-1)) : Wave;
		if (Choosing() || Rule().Pure || Finished() || (!bGift && Prized() >= Played/PrizeEvery)) return false;
		const auto Bad = [this](int I)
		{
			return (Taken >> I & 1) != 0
				|| ((Prize(I) == Prize::Tips || Prize(I) == Prize::Piggy || Prize(I) == Prize::Wanted) && Pay() <= 0)
				|| ((Prize(I) == Prize::Lives || Prize(I) == Prize::Breath) && Rule().Lives == 1);
		};
		int Open = 0;
		for (int I = 0; I < Prizes; ++I) Open += !Bad(I);
		if (Open < 3) return false;
		unsigned D = Luck*2654435761u + unsigned(Prized()+1)*40503u;
		for (int N = 0; N < 3;)
		{
			D = D*1664525u + 1013904223u;
			const int I = int((D >> 10) % unsigned(Prizes));
			bool bBad = Bad(I);
			for (int J = 0; J < N; ++J) bBad |= Three[J] == I;
			if (!bBad) Three[N++] = I;
		}
		return true;
	}
	bool Match::Take(int Which)
	{
		if (!Choosing() || Which < 0 || Which > 2) return false;
		const Prize P = Prize(Three[Which]);
		if (Bargaining()) { Hex(Curse(More.Offered[Which])); ++More.Bargains; More.bNoBag = true; for (int& I : More.Offered) I = -1; }
		if (int(P) >= Prizes) { Coins += int(BagOfXp * std::max(.2f,Pay())); for (int& I : Three) I = -1; return true; }
		Taken |= 1u << int(P);
		for (int& I : Three) I = -1;
		if (P == Prize::Lives) { Full += 6; Life += 6; }
		if (P == Prize::Sea) Charge = std::min(Charge, SeaAt());
		Support();
		return true;
	}
	unsigned Earned(int Stars)
	{
		unsigned Bits = 0;
		for (int I = 0; I < Souvenirs; ++I) if (Stars >= Shelf[I].Stars) Bits |= 1u << I;
		return Bits;
	}
	Dare Daily(int Day)
	{
		// Islands and rules each go through their own order, so that neither comes twice in a row.
		constexpr int Round = 5000 * (Throne > 0 ? Throne : 1) * (Twisted-1); // whole turns of both, so that the days before the first follow on as well
		const int D = ((Day % Round) + Round) % Round;
		int Step = 5;
		while (Throne > 1 && std::gcd(Step, Throne) != 1) ++Step;
		const int Pick = Throne > 0 ? (2 + Step * (D % Throne)) % Throne : 0;
		const int Rules = Twisted-1;
		return { Pick, D%7 == 6 ? 2 : D%7 < 2 ? 0 : 1, 1 + (D*5 + D/Throne) % Rules, unsigned(D)*2654435761u + 1 };
	}
	int Match::Blind() const
	{
		if (Towers.empty()) return -1;
		bool bHigh = false, bSight = false;
		for (const auto& T : Towers) for (const Arm* W : { static_cast<const Arm*>(&T), &T.Mate })
		{
			if (W->Type < 0 || W->Type == Bank || W->Type == Volume) continue;
			bHigh |= Kits[W->Type].Air || T.High;
			// A lighthouse sees through boxes and shows them to its neighbours, and whoever steps on an urchin is found.
			bSight |= T.Sight || W->Type == Light || W->Type == Urchin;
		}
		for (const Group& G : Next().Groups)
		{
			if (!bHigh && Visitors[G.Type].Is(Flies)) return G.Type;
			if (!bHigh && More.Rank(Curse::Kites)) return Kite;
			if (!bSight && (Visitors[G.Type].Is(Hides) || ((Rule().Boxes || More.Rank(Curse::Boxes)) && !Visitors[G.Type].Is(Chief | Stays))))
				return Visitors[G.Type].Is(Hides) ? G.Type : Sneak;
		}
		return -1;
	}

	// Called at the start, once the island and the difficulty are set.
	void Match::Bend(unsigned Seed)
	{
		const Twist& R = Rule();
		Luck = Seed ? Seed : 77;
		Dice = Luck * 2654435761u; Dice ^= Dice >> 16; Dice *= 2246822519u; Dice ^= Dice >> 13;
		Banned = R.Banned;
		if (R.Lives) Life = Full = R.Lives;
		if (R.Coins >= 0) Coins = R.Coins;
		if (R.Purse[Level]) Coins = R.Purse[Level] * WavesOn(Map,Level) / Grades[Level].Waves;
		if (Owns(Gift::Clover)) Coins += 30;
		if (Owns(Gift::Duck) && !R.Lives) Life = Full += 2;
		if (Owns(Gift::Fish)) Charge = 15;
		if (!R.Dip) return;
		// Always something against flyers and something for crowds, so that every draw can be won.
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
