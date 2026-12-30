// Standalone harness for the overhead mode. Build with the game's TideDefense, TideTowers, TideRiders and TideIslands.cpp, no Unreal headers needed.
#include "TideDefense.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <random>

namespace
{
	using namespace Tide;
	Point Spot(const Match& Game, std::mt19937& Dice, int Trials)
	{
		Point Best;
		int Top = -1;
		for (int N = 0; N < Trials; ++N)
		{
			const Point P{ 128.f + Dice()%1225, 178.f + Dice()%735 };
			if (Game.Ground(P) != Site::Clear) continue;
			int Score = 0;
			for (float S = 0; S < Game.Road.Length; S += 30)
				Score += Distance(P,Game.Road.At(S)) < 196 ? 1 : 0;
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}
	Match Play(int Map, int Skill, int Difficulty, unsigned Seed, float Health)
	{
		Match Game;
		Game.Tune.Health = Health;
		Game.Begin(Map, Difficulty);
		std::mt19937 Dice(Seed);
		const int Order[] = { Cannon, Zap, Ice, Fan, Light, Crab, Guard, Whirlpool };
		while (!Game.Finished())
		{
			for (int I = 0; I < 20 && Game.Coins >= 40; ++I)
			{
				const int Count = int(Game.Towers.size());
				const int Type = Count < 2 ? Order[Count] : Order[Dice()%8];
				if (Count < 2 || (Count < 9 && Game.Coins >= Kits[Type].Cost && Dice()%5 < 2))
				{
					if (Game.Build(Type,Spot(Game,Dice,Skill == 0 ? 8 : Skill == 1 ? 24 : 70)) < 0) break;
				}
				else
				{
					const int Slot = int(Dice()%Count);
					const int Path = Skill >= 1 && Dice()%3 ? 1 : int(Dice()%2);
					if (Game.Upgrade(Slot,Path) && Skill == 2 && Game.Wave >= 3 && Game.Coins > 100)
						for (int J = 0; J < Count; ++J) if (Game.Fuse(Slot,J) >= 0) break;
				}
			}
			assert(Game.Send());
			int Frames = 0;
			while (Game.State == Phase::Running)
			{
				if (Skill > 0 && Game.Pack.size() >= 8 && Game.Charge == 30) Game.Ring();
				Game.Advance(1./30.);
				assert(++Frames < 30*180);
			}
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
		assert(G.Upgrade(0,0) && G.Upgrade(1,1) && G.Fuse(1,0) == 0);
		assert(G.Towers[0].Merge == 2 && G.Towers[0].A == 1 && G.Towers[0].B == 1);
		for (int I = 0; I < 5; ++I) assert(G.Upgrade(0,0) && G.Upgrade(0,1));
		assert(!G.Upgrade(0,0) && !G.Upgrade(0,1));
		assert(G.Sell(0) && !G.Sell(0));
		while (!G.Finished()) { if (G.State == Phase::Ready) G.Send(); G.Advance(1); }
		assert(G.State == Phase::Lost && G.Life == 0);
		for (int I = 0; I < Merges; ++I)
		{
			G.Begin(0,1); G.Coins = 500;
			assert(G.Build(Recipes[I].A,{ 462,350 }) == 0 && G.Build(Recipes[I].B,{ 618,350 }) == 1);
			assert(G.Upgrade(0,0) && G.Upgrade(1,1) && G.Fuse(0,1) == 0 && G.Towers[0].Merge == I);
		}
	}
}
int main(int argc, char** argv)
{
	Check();
	const int Runs = argc > 1 ? std::max(1,std::atoi(argv[1])) : 12;
	// A second number tries every surfer with that share of the usual health, before a table changes.
	const float Health = argc > 2 ? float(std::atof(argv[2])) : 1.f;
	for (int Map = 0; Map < Tide::Maps; ++Map)
		for (int Level = 0; Level < Tide::Levels; ++Level)
			for (int Skill = 0; Skill < 3; ++Skill)
			{
				int Won = 0, Life = 0, Reached = 0, Lost[Waves+1] = {};
				for (int I = 0; I < Runs; ++I)
				{
					const auto Game = Play(Map, Skill, Level, 8119+I, Health);
					Lost[Game.State == Phase::Won ? 0 : Game.Wave]++;
					Won += Game.State == Phase::Won; Life += Game.Life; Reached += Game.Wave;
				}
				std::printf("%s  level %d  bot %d  wins %d/%d  lives %.1f  wave %.1f  lost in",Tide::Islands[Map].Name,Level,Skill,Won,Runs,Life/double(Runs),Reached/double(Runs));
				for (int W = 1; W <= Waves; ++W) if (Lost[W]) std::printf(" %d:%d",W,Lost[W]);
				std::puts("");
			}
}
