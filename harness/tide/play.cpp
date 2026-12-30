// Standalone harness for the overhead mode. Build with the game's TideDefense, TideTowers, TideRiders and TideIslands.cpp, no Unreal headers needed.
#include "TideDefense.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <string>
#include <thread>
#include <atomic>

namespace
{
	using namespace Tide;
	/** The best of a few random places: near as much road as it gets, on whichever road has the least cover so far. */
	Point Spot(const Match& Game, std::mt19937& Dice, int Trials, float Reach)
	{
		std::vector<float> Need;
		for (const Trail& R : Game.Roads)
		{
			float Cover = 1;
			for (const auto& T : Game.Towers) for (float S = 0; S < R.Length; S += 60) Cover += Distance(T.Pos,R.At(S)) < T.Reach();
			Need.push_back(1 / Cover);
		}
		Point Best;
		float Top = -1;
		for (int N = 0; N < Trials; ++N)
		{
			const Point P{ 128.f + Dice()%1225, 178.f + Dice()%735 };
			if (Game.Ground(P) != Site::Clear) continue;
			float Score = 0;
			for (size_t I = 0; I < Need.size(); ++I)
				for (float S = 0; S < Game.Roads[I].Length; S += 30) if (Distance(P,Game.Roads[I].At(S)) < Reach*.95f) Score += Need[I];
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}
	/** Three players. 0 builds anywhere and upgrades anything, 1 looks for good places, 2 also plans, merges and sinks its money into few towers. */
	Match Play(int Map, int Skill, int Difficulty, unsigned Seed, const Rules& Tune, std::vector<int>* Lives = nullptr, int Until = 0)
	{
		Match Game;
		Game.Tune = Tune;
		Game.Begin(Map, Difficulty);
		std::mt19937 Dice(Seed);
		const int Order[] = { Cannon, Zap, Ice, Light, Crab, Fan, Whirlpool, Urchin, Guard, Ramp };
		while (!Game.Finished() && (!Until || Game.Wave < Until))
		{
			const int Most = Skill == 0 ? 6 + Game.Wave/3 : Skill == 1 ? 5 + Game.Wave/3 : 4 + Game.Wave/3;
			for (int I = 0; I < 60 && Game.Coins >= 40; ++I)
			{
				const int Count = int(Game.Towers.size());
				const int Type = Count < 2 ? Order[Count] : Order[Dice()%10];
				if (Count < 2 || (Count < Most && Game.Coins >= Kits[Type].Cost && Dice()%5 < 2))
				{
					if (Game.Build(Type,Spot(Game,Dice,Skill == 0 ? 6 : Skill == 1 ? 24 : 70,Kits[Type].Reach)) < 0) break;
					continue;
				}
				int Slot = int(Dice()%Count);
				int Path = int(Dice()%2);
				if (Skill == 2 && Dice()%4)
				{
					// Finish what is already the best.
					for (int J = 0; J < Count; ++J)
						if (Game.Towers[J].Paid > Game.Towers[Slot].Paid && Game.Towers[J].Price(1) + Game.Towers[J].Price(0) > 0) Slot = J;
					Path = Game.Towers[Slot].B <= Game.Towers[Slot].A + 1 ? 1 : 0;
				}
				if (Game.Upgrade(Slot,Path) && Skill == 2 && Game.Wave >= 3 && Game.Coins > 100)
					for (int J = 0; J < int(Game.Towers.size()); ++J) if (Game.Fuse(Slot,J) >= 0) break;
			}
			const bool bSent = Game.Send();
			assert(bSent); (void)bSent;
			int Frames = 0;
			while (Game.State == Phase::Running)
			{
				if (Skill > 0 && Game.Pack.size() >= 8 && Game.Charge == 30) Game.Ring();
				Game.Advance(1./30.);
				if (++Frames > 30*400) { std::printf("stuck: island %d wave %d\n",Map,Game.Wave); std::abort(); }
			}
			if (Lives) Lives->push_back(Game.Life);
		}
		return Game;
	}
	void Check()
	{
		Match G;
		G.Begin(0,1);
		const int Wallet = G.Coins;
		assert(G.Build(Cannon,G.Road.At(230)) == -1 && G.Coins == Wallet);
		assert(G.Build(Cannon,{ 462,350 }) == 0 && G.Build(Zap,{ 618,350 }) == 1);
		assert(G.Build(Ice,{ 462,350 }) < 0 && G.Fuse(0,1) < 0);
		assert(G.Send() && !G.Send());
		G.Advance(1.0);
		assert(G.Pack.size() == 1 && G.Pack[0].Along > 80);
		Match Copy = G;
		G.Advance(5.);
		for (int I=0; I<300; ++I) Copy.Advance(1./60.);
		assert(Copy.Pack.size() == G.Pack.size() && Copy.Coins == G.Coins && Copy.Pack[0].Along == G.Pack[0].Along);
		G.Coins = 10000;
		for (int I = 0; I < MergeNeeds; ++I) assert(G.Upgrade(0,0) && G.Upgrade(1,1));
		assert(G.Fuse(1,0) == 0);
		assert(G.Towers[0].Merge == 2 && G.Towers[0].A == MergeNeeds && G.Towers[0].Mate.B == MergeNeeds);
		for (int I = MergeNeeds; I < Steps; ++I) assert(G.Upgrade(0,0) && G.Upgrade(0,1));
		assert(!G.Upgrade(0,0) && !G.Upgrade(0,1));
		assert(G.Sell(0) && !G.Sell(0));
		while (!G.Finished()) { if (G.State == Phase::Ready) G.Send(); G.Advance(1); }
		assert(G.State == Phase::Lost && G.Life == 0);
		for (int I = 0; I < Merges; ++I)
		{
			G.Begin(0,1); G.Coins = 5000;
			assert(G.Build(Recipes[I].A,{ 462,350 }) == 0 && G.Build(Recipes[I].B,{ 618,350 }) == 1);
			for (int J = 0; J < MergeNeeds; ++J) assert(G.Upgrade(0,0) && G.Upgrade(1,1));
			assert(G.Fuse(0,1) == 0 && G.Towers[0].Merge == I);
		}
	}
}
// play [games] [health] [damage] [income] [island]      wins of every island, level and bot
// play waves                                            how strong each wave is, beside the XP earned until then
// play spots                                            how much room each island has
// play scene <island> <level> <wave> <seconds> <seed> [lanes]   where everybody stands then, for harness/tide/draw.py
int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	if (Mode == "spots")
	{
		for (int M = 0; M < Maps; ++M)
		{
			Match G; G.Begin(M,1);
			float Long = 0, Short = 1.e9f;
			for (const Trail& R : G.Roads) { Long = std::max(Long,R.Length); Short = std::min(Short,R.Length); }
			int Open = 0; float Best = 0;
			for (float X = 130; X < 1354; X += 12) for (float Y = 180; Y < 914; Y += 12) if (G.Ground({X,Y}) == Site::Clear)
			{
				++Open; float C = 0;
				for (const Trail& R : G.Roads) for (float S = 0; S < R.Length; S += 10) C += Distance({X,Y},R.At(S)) < 213 ? 10 : 0;
				Best = std::max(Best,C);
			}
			// Fill it up greedily to count how many towers really fit.
			int Fit = 0;
			for (float Y = 180; Y < 914; Y += 6) for (float X = 130; X < 1354; X += 6) if (G.Ground({X,Y}) == Site::Clear) { G.Towers.emplace_back(); G.Towers.back().Pos = { X, Y }; ++Fit; }
			std::printf("%-16s roads %d  length %4.0f-%4.0f  seconds %4.1f  open %4.1f%%  fit %2d  best cannon sees %4.0f\n",Islands[M].Name,int(G.Roads.size()),Short,Long,Short/93/Islands[M].Pace,Open*144/9000.f,Fit,Best);
		}
		return 0;
	}
	if (Mode == "waves")
	{
		int Earned = Grades[1].Coins;
		for (int W = 1; W <= Written + 20; ++W)
		{
			const Set& S = WaveAt(W);
			float Raw = 0, All = 0, Bosses = 0, Ends = 0; int Pay = 62 + W*5;
			for (const Group& G : S.Groups)
			{
				const float H = Visitors[G.Type].Health * G.Count;
				Raw += H; All += H * Growth(W,G.Type >= Van);
				if (G.Type >= Van) Bosses += H * Growth(W,true);
				Pay += Visitors[G.Type].Bounty * G.Count;
				Ends = std::max(Ends,G.At + G.Gap*(G.Count-1));
			}
			std::printf("%2d %-26s riders %3d  over %4.1fs  health %7.0f  bosses %6.0f  per second %6.0f  had %5d XP  health per XP %5.2f\n",W,S.Name,S.Count,Ends,All,Bosses,All/(Ends+15),Earned,All/Earned);
			Earned += Pay;
		}
		return 0;
	}
	if (Mode == "scene")
	{
		const int M = std::atoi(argv[2]), L = std::atoi(argv[3]), W = std::atoi(argv[4]);
		Rules Safe; Safe.Invincible = true;
		const float Lanes = argc > 7 ? float(std::atof(argv[7])) : 1.f;
		Match G = Play(M,2,L,unsigned(std::atoi(argv[6])),Safe,nullptr,W-1);
		if (G.State == Phase::Won) G.State = Phase::Ready;
		G.Send(); G.Advance(std::atof(argv[5]));
		for (const Trail& R : G.Roads) { std::printf("road"); for (Point P : R.Nodes) std::printf(" %.1f %.1f",P.X,P.Y); std::puts(""); }
		for (const Pool& P : Islands[M].Pools) std::printf("pool %.1f %.1f %.1f\n",P.At.X,P.At.Y,P.Radius);
		for (const Strip& S : Islands[M].Land) std::printf("land %.1f %.1f %.1f %.1f %.1f\n",S.A.X,S.A.Y,S.B.X,S.B.Y,S.Radius);
		for (const auto& T : G.Towers) std::printf("tower %.1f %.1f %s %d %d %s\n",T.Pos.X,T.Pos.Y,Kits[T.Type].Art,T.A,T.B,T.Merge < 0 ? "-" : Recipes[T.Merge].Art);
		for (auto& U : G.Pack) U.Pos = U.Pos + G.Roads[U.Way].Side(U.Along) * (U.Lane * (Lanes-1));
		for (const auto& U : G.Pack) std::printf("rider %.1f %.1f %s %.3f %.0f\n",U.Pos.X,U.Pos.Y,Visitors[U.Type].Art,U.Health/U.Max,Width(U.Type));
		const Look& K = Islands[M].Paint;
		std::printf("look %u %u %u %u %u %d\nname %s\n",K.Sea,K.Shore,K.Sand,K.Lawn,K.Dirt,int(K.Grows),Islands[M].Name);
		return 0;
	}
	Check();
	const int Runs = argc > 1 ? std::max(1,std::atoi(argv[1])) : 12;
	Rules Tune;
	if (argc > 2) Tune.Health = float(std::atof(argv[2]));
	if (argc > 3) Tune.Damage = float(std::atof(argv[3]));
	if (argc > 4) Tune.Income = float(std::atof(argv[4]));
	const int Only = argc > 5 ? std::atoi(argv[5]) : -1;
	struct Cell { int Map, Level, Skill; std::vector<Match> Games; };
	std::vector<Cell> Cells;
	for (int M = 0; M < Maps; ++M) if (Only < 0 || Only == M)
		for (int L = 0; L < Levels; ++L) for (int S = 0; S < 3; ++S) Cells.push_back({ M, L, S, std::vector<Match>(Runs) });
	WaveAt(Written + 100);
	std::atomic<int> Job{0};
	std::vector<std::thread> Crew;
	for (unsigned N = 0; N < std::max(1u,std::thread::hardware_concurrency()); ++N) Crew.emplace_back([&]
	{
		for (int J; (J = Job++) < int(Cells.size())*Runs;) { Cell& C = Cells[J/Runs]; C.Games[J%Runs] = Play(C.Map,C.Skill,C.Level,8119+J%Runs,Tune); }
	});
	for (auto& T : Crew) T.join();
	for (const Cell& C : Cells)
	{
		int Won = 0, Life = 0; std::vector<int> Lost(Written+2);
		double Minutes = 0;
		for (const Match& G : C.Games) { if (G.State == Phase::Won) ++Won; else ++Lost[G.Wave]; Life += G.Life; Minutes += G.Time/60; }
		std::printf("%-16s level %d  bot %d  wins %3d%%  lives %4.1f  minutes %4.1f  lost in",Islands[C.Map].Name,C.Level,C.Skill,Won*100/Runs,Life/double(Runs),Minutes/Runs);
		for (int W = 1; W <= Written; ++W) if (Lost[W]) std::printf(" %d:%d",W,Lost[W]);
		std::puts("");
	}
}
