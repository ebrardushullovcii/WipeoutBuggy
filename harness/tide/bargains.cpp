// Endless with choices: how far robots get, what they score, and whether every curse asks for another crew.
//   bargains robots [games] [island, -1 for five of them] [level, -1 for all] [robot, -1 for 0 to 2]
//   bargains curses [games] [island] [level]     every curse against crews of one sort each: how many waves it costs them
//   bargains check                               the rules: deals, strength, saving and the same game twice
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/bargains.cpp
//        $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Curses,Bag}.cpp -o /tmp/bargains
#define main tide_play_unused_main
#include "play.cpp"
#undef main
#include "TideCurses.h"
#include "robots.h"
#include <numeric>

namespace
{
	struct Held { int Wave = 0, Score = 0, Bargains = 0; bool Won = false; double Minutes = 0, Pack = 0; std::string Curses; };
	/** One game: wins first, then goes on until it is over. */
	Held Endless(int Map, int Level, int Skill, unsigned Seed, unsigned Banned = 0, int Curse = -1, int Most = 300)
	{
		Match G; G.Tune = Rules{};
		G.Begin(Map,Level,0,Seed); G.Banned = Banned;
		Player P{ G, Skill, std::mt19937(Seed), Seed };
		Held H;
		while (G.State != Phase::Lost && G.Wave < Most)
		{
			if (G.State == Phase::Won) { H.Won = true; G.GoOn(); if (Curse >= 0) { G.Hex(Tide::Curse(Curse),CurseTop); } }
			P.Shop(); P.PickWaitingTalents();
			if (G.Bargaining() && Curse != -1) { G.Take(0); for (int I = 0; I < Curses; ++I) G.Hex(Tide::Curse(I),I == Curse ? CurseTop : 0); }
			else if (G.Bargaining()) { G.Take(PickBargain(G,Skill)); ++H.Bargains; }
			else if (G.Choosing()) G.Take(PickPrize(G,P,Skill));
			if (!G.Send()) { std::printf("can't send wave %d\n",G.Wave+1); std::abort(); }
			for (int F = 0; G.State == Phase::Running; ++F)
			{
				if (F % 15 == 14) P.Act();
				G.Advance(1./30.);
				H.Pack = std::max(H.Pack,double(G.Pack.size()));
				if (F > 30*600) { std::printf("stuck: island %d level %d robot %d seed %u wave %d\n",Map,Level,Skill,Seed,G.Wave); std::abort(); }
			}
		}
		H.Wave = G.State == Phase::Lost ? G.Wave-1 : G.Wave; H.Score = G.Score(); H.Minutes = G.Time/60; H.Curses = Hexline(G.More);
		return H;
	}
	template<class F> void Spread(int Count, F&& Do)
	{
		std::atomic<int> Job{ 0 }; std::vector<std::thread> Crew;
		for (unsigned T = 0; T < std::max(1u,std::thread::hardware_concurrency()); ++T) Crew.emplace_back([&]{ for (int I; (I = Job++) < Count;) Do(I); });
		for (auto& T : Crew) T.join();
	}
	int At(std::vector<int> V, double Share) { if (V.empty()) return 0; std::sort(V.begin(),V.end()); return V[size_t(Share*double(V.size()-1)+.5)]; }

	void Robots(int Games, int Map, int Level, int Skill)
	{
		const std::vector<int> Where = Map >= 0 ? std::vector<int>{ Map } : std::vector<int>{ 0, 5, 8, 11, Throne };
		std::printf("%-20s level robot  wins   last wave: 10%% middle 90%% most   score: middle 90%%   minutes  crowd\n","island");
		for (const int M : Where) for (int L = Level < 0 ? 0 : Level; L <= (Level < 0 ? Levels-1 : Level); ++L) for (int B = Skill < 0 ? 0 : Skill; B <= (Skill < 0 ? 2 : Skill); ++B)
		{
			std::vector<Held> All(static_cast<size_t>(Games));
			Spread(Games,[&](int I){ All[size_t(I)] = Endless(M,L,B,8119u+unsigned(I)); });
			std::vector<int> W, S; double Min = 0, Crowd = 0;
			for (const Held& H : All) { Crowd = std::max(Crowd,H.Pack); if (H.Won) { W.push_back(H.Wave); S.push_back(H.Score); Min += H.Minutes; } }
			std::printf("%-20s %5d %5d  %3d%%              %3d  %3d  %3d  %3d           %5d %5d     %5.0f  %5.0f\n",Islands[M].Name,L,B,int(W.size())*100/Games,At(W,.1),At(W,.5),At(W,.9),At(W,1),At(S,.5),At(S,.9),W.empty() ? 0 : Min/double(W.size()),Crowd);
			std::fflush(stdout);
		}
	}
}
int main(int N, char** V)
{
	const auto Arg = [&](int I, int Or) { return N > I ? std::atoi(V[I]) : Or; };
	const std::string What = N > 1 ? V[1] : "check";
	if (What == "robots") Robots(Arg(2,40),Arg(3,-1),Arg(4,-1),Arg(5,-1));
}
