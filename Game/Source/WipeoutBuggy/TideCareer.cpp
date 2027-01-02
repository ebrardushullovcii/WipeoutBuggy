// Jobs, shells and the workshop of the tower defense. See TideCareer.h.
#include "TideCareer.h"
#include "TideFarIslands.h"
#include "TideMilestones.h"
#include "TideMoreIslands.h"
#include <algorithm>

namespace Tide
{
	const Job Jobs[Maps][JobsEach] = {
		/* Sunscreen Bay */   { { "Not a drop", Task::Dry }, { "Joyride", Task::Ram, 100 }, { "Three's a crowd", Task::Few, 3, 1 }, { "First glue", Task::Merge, 1 } },
		/* Rubber Ring */     { { "Simple tastes", Task::Kinds, 2 }, { "Postman", Task::Crates, 12 }, { "No tide today", Task::NoSea, 0, 1 }, { "Round and round", Task::Wave, 35, 1 } },
		/* Lazy River */      { { "Before lunch", Task::Quick, 10 }, { "Day off for the driver", Task::Hands, 0, 1 }, { "Not a drop", Task::Dry, 0, 1 }, { "Money in the bank", Task::Rich, 1500 } },
		/* Cactus Crossing */ { { "Bowling alley", Task::Ram, 250, 1 }, { "Minimalist", Task::Few, 4, 1 }, { "Hit and run", Task::Topple, 1 }, { "Two of a kind", Task::Merge, 2 } },
		/* Flip-Flop */       { { "One trick pony", Task::Kinds, 1 }, { "Not a drop", Task::Dry, 0, 1 }, { "Before dinner", Task::Quick, 14, 1 }, { "Flip, flop, flip", Task::Wave, 45, 1 } },
		/* Twin Piers */      { { "Delivery service", Task::Crates, 20, 1 }, { "Skeleton crew", Task::Few, 5, 1 }, { "No tide today", Task::NoSea, 0, 1 }, { "Boss bumper", Task::Topple, 2, 1 } },
		/* Low Tide */        { { "High and dry", Task::Dry, 0, 1 }, { "Ebb and flow", Task::Kinds, 3, 1 }, { "Glue factory", Task::Merge, 3, 1 }, { "Demolition derby", Task::Ram, 300, 1 } },
		/* Slippery Slope */  { { "Small is beautiful", Task::Small, 0, 1 }, { "Ski lift", Task::Quick, 15, 1 }, { "Snow day", Task::Hands, 0, 1 }, { "Not a drop", Task::Dry, 0, 2 } },
		/* Sandcastle */      { { "Simple tastes", Task::Kinds, 2, 1 }, { "Airlift", Task::Crates, 24, 1 }, { "Four towers", Task::Few, 4, 2 }, { "Treasure chest", Task::Rich, 3000, 1 } },
		/* Rush Hour */       { { "Traffic warden", Task::Ram, 200, 1 }, { "No tide today", Task::NoSea, 0, 2 }, { "Green wave", Task::Quick, 12, 1 }, { "All day long", Task::Wave, 50, 1 } },
		/* Short Cut */       { { "Small is beautiful", Task::Small, 0, 2 }, { "Boss bumper", Task::Topple, 3, 2 }, { "Not a drop", Task::Dry, 0, 2 }, { "Glue factory", Task::Merge, 4, 1 } },
		/* Four Winds */      { { "Specialists", Task::Kinds, 3, 2 }, { "Hands off the wheel", Task::Hands, 0, 2 }, { "No tide today", Task::NoSea, 0, 2 }, { "The perfect storm", Task::Dry, 0, 3 } },
		/* Roundabout */      { ExtraJob(0, 0), ExtraJob(0, 1), ExtraJob(0, 2), ExtraJob(0, 3) },
		FAR_ISLANDS(FAR_JOBS)
		/* Surfer king's */   { { "Crown jewels", Task::Merge, 4 }, { "Tip the crown", Task::Topple, 4, 1 }, { "Court of six", Task::Few, 6, 2 }, { "Royal flush", Task::Dry, 0, 2 } }
	};
	static const char* const Hard[] = { "", " on Medium or up", " on Hard or in a Storm", " in a Storm" };
	static std::string Many(int N, const char* One, const char* More) { return N == 1 ? std::string(One) : std::to_string(N) + " " + More; }
	std::string Asks(const Job& J)
	{
		const std::string On = Hard[J.Level];
		switch (J.What)
		{
		case Task::Dry: return "Win without losing a life" + On;
		case Task::Few: return "Win with at most " + std::to_string(J.Much) + " towers at a time" + On;
		case Task::Kinds: return J.Much == 1 ? "Win with only one kind of tower" + On : "Win with at most " + std::to_string(J.Much) + " kinds of towers" + On;
		case Task::NoSea: return "Win without the Backwash" + On;
		case Task::Small: return "Win without a tower past step 4" + On;
		case Task::Quick: return "Win within " + std::to_string(J.Much) + " minutes on the island's clock" + On;
		case Task::Hands: return "Win without running anybody over with the car" + On;
		case Task::Ram: return "Win and beat " + std::to_string(J.Much) + " surfers with the car" + On;
		case Task::Crates: return "Win and open " + std::to_string(J.Much) + " crates" + On;
		case Task::Merge: return "Win and merge " + Many(J.Much,"two towers","times") + On;
		case Task::Topple: return "Finish off " + Many(J.Much,"a boss","bosses") + " with the car" + On;
		case Task::Rich: return "Have " + std::to_string(J.Much) + " XP at once" + On;
		case Task::Wave: return "Keep going after the win and hold wave " + std::to_string(J.Much) + On;
		}
		return {};
	}
	Progress Judge(const Job& J, const Match& G)
	{
		Progress P;
		const Ledger& L = G.Book;
		const bool bWon = G.State == Phase::Won || G.Endless, bOver = G.State == Phase::Lost;
		// At most so much of something, until the game is won.
		const auto Under = [&](int Has, int Most) { P.Has = Has; P.Needs = Most; P.Fails = Has > Most || bOver; P.Done = bWon && Has <= Most; };
		const auto Over = [&](int Has, int Least, bool bWin) { P.Has = std::min(Has,Least); P.Needs = Least; P.Done = Has >= Least && (bWon || !bWin); P.Fails = bOver && !P.Done; };
		switch (J.What)
		{
		case Task::Dry: Under(L.Leaked,0); break;
		case Task::Few: Under(L.Most,J.Much); break;
		case Task::Kinds: { int N = 0; for (int K = 0; K < Kinds; ++K) N += L.Used >> K & 1; Under(N,J.Much); break; }
		case Task::NoSea: Under(L.Seas,0); break;
		case Task::Small: Under(L.Tallest > 4 ? 1 : 0,0); break;
		case Task::Quick: Under(int(L.Clock),J.Much*60); break;
		case Task::Hands: Under(L.Rammed,0); break;
		case Task::Ram: Over(L.Rammed,J.Much,true); break;
		case Task::Crates: Over(L.Crates,J.Much,true); break;
		case Task::Merge: Over(L.Merged,J.Much,true); break;
		case Task::Topple: Over(L.Toppled,J.Much,false); break;
		case Task::Rich: Over(L.Richest,J.Much,false); break;
		case Task::Wave: Over(G.State == Phase::Ready || G.State == Phase::Won ? G.Wave : G.Wave-1,J.Much,false); break;
		}
		// A game with a special rule, and one that was helped, is about something else.
		if (G.Play || G.Level < J.Level) { P.Done = false; P.Fails = true; }
		return P;
	}

	using enum Gain;
	const Gain Bench[Benches][BenchSteps] = {
		/* Cannon */    { Cheap, Strong, Head }, /* Ice */      { Far, Fast, Ready }, /* Fan */   { Cheap, Far, Head }, /* Zap */ { Strong, Cheap, Ready }, /* Decoy */ { Cheap, Strong, Head },
		/* Whirlpool */ { Far, Strong, Ready },  /* Ramp */     { Cheap, Fast, Head }, /* Light */ { Strong, Far, Head }, /* Guard */ { Cheap, Far, Head }, /* Volume */ { Cheap, Far, Head },
		/* Urchin */    { Strong, Cheap, Head }, /* Crab */     { Cheap, Strong, Head }, /* Shirt */ { Far, Fast, Head }, /* Signpost */ { Cheap, Strong, Ready }, /* Bank */ { Cheap, Cheap, Head },
		/* the car */   { Ram, Boost, Crates },
		/* the tank */  { Lives, Purse, Sea }
	};
	const char* Gives(Gain G)
	{
		switch (G)
		{
		case Cheap: return "Costs 10% less to build and upgrade";
		case Far: return "Reaches 8% farther";
		case Strong: return "Hits 8% harder";
		case Fast: return "Works 8% faster";
		case Ready: return "Its abilities are ready every wave and a third sooner";
		case Head: return "Comes with the first step of both paths";
		case Ram: return "The car hits half as hard again";
		case Boost: return "The boost fills up half as fast again";
		case Crates: return "What is in the crates is worth half as much again";
		case Lives: return "Three more lives";
		case Purse: return "Start with 60 XP more";
		case Sea: return "The Backwash is ready 4 surfers sooner";
		}
		return "";
	}
	int Match::SeaAt() const
	{
		const int Base = (Won(Prize::Sea) ? 20 : 30) - (Has(Tune.Shop,TankBench,Sea) ? 4 : 0) + 8*More.Rank(Curse::Strike);
		return Tune.Extras ? KeepsakeSeaAt(*this, Base) : Base;
	}
	int Match::Glue() const
	{
		const int Base = Won(Prize::Glue) ? MergeCost/2 : MergeCost;
		return Tune.Extras ? KeepsakeGlueCost(*this, Base) : Base;
	}
	int Match::Cost(int Type) const
	{
		int C = Kits[Type].Cost;
		for (int N = Times(Tune.Shop,Type,Cheap); N > 0; --N) C = C*9/10;
		if (Halved(Type)) C /= 2;
		C = (C+2)/5*5;
		return Tune.Extras ? KeepsakeBuildCost(*this, C) : C;
	}
	int Spent(Work W)
	{
		int N = 0;
		for (int B = 0; B < Benches; ++B) for (int I = 0; I < Bought(W,B); ++I) N += BenchCost[I];
		return N;
	}
}
