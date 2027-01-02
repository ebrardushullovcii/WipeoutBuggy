// Endless with choices: how far robots get, what they score, and whether every curse asks for another crew.
//   bargains robots [games] [island, -1 for five of them] [level, -1 for all] [robot, -1 for 0 to 2]
//   bargains curses [games] [island] [level] [waves]   every curse against crews of one sort each: the lives it costs them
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
	Held Endless(int Map, int Level, int Skill, unsigned Seed, int Most = 300)
	{
		Match G; G.Tune = Rules{};
		G.Begin(Map,Level,0,Seed);
		Player P{ G, Skill, std::mt19937(Seed), Seed };
		Held H;
		while (G.State != Phase::Lost && G.Wave < Most)
		{
			if (G.State == Phase::Won) { H.Won = true; G.GoOn(); }
			P.Shop(); P.PickWaitingTalents();
			if (G.Bargaining()) { G.Take(PickBargain(G,Skill)); ++H.Bargains; }
			else if (G.Choosing()) G.Take(PickPrize(G,P,Skill));
			if (!G.Send()) { std::printf("can't send wave %d\n",G.Wave+1); std::fflush(stdout); std::abort(); }
			for (int F = 0; G.State == Phase::Running; ++F)
			{
				if (F % 15 == 14) P.Act();
				G.Advance(1./30.);
				H.Pack = std::max(H.Pack,double(G.Pack.size()));
				if (F > 30*600) { std::printf("stuck: island %d level %d robot %d seed %u wave %d\n",Map,Level,Skill,Seed,G.Wave); for (size_t I = 0; I < G.Pack.size() && I < 8; ++I) { const Unit& U = G.Pack[I]; std::printf("  %s along %.0f of %.0f, health %.0f of %.0f, age %.0f, held %.1f stuck %.1f mood %.1f down %.1f under %.1f armour %.0f\n",Visitors[U.Type].Name,U.Along,G.Roads[size_t(U.Way)].Length,U.Health,U.Max,U.Age,U.Held,U.Stuck,U.Mood(),U.Down,U.Under,U.Armour); } for (auto& T : G.Towers) std::printf("  %s%s,",Kits[T.Type].Name,T.Merge >= 0 ? "+" : ""); std::printf(" pack %zu sent %d of %d, curses %s\n",G.Pack.size(),G.Sent,G.Total(),Hexline(G.More).c_str()); std::fflush(stdout); std::abort(); }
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
	constexpr unsigned Only(std::initializer_list<int> L) { unsigned All = (1u << Kinds)-1; for (const int K : L) All &= ~(1u << K); return All; }
	struct Crew { const char* Name; unsigned Banned; };
	const Crew Crews[] = {
		{ "everything", 0 },
		{ "water", Only({ Cannon, Ice, Whirlpool, Light }) },
		{ "lightning", Only({ Zap, Volume, Light }) },
		{ "blows", Only({ Ramp, Guard, Crab, Urchin, Fan }) },
		{ "holders", Only({ Ice, Fan, Decoy, Signpost, Whirlpool, Light }) },
		{ "all sorts", Only({ Cannon, Zap, Ramp, Light, Guard, Urchin, Crab }) }
	};
	/** Plays on from a won game with one curse at its strongest and nobody can lose: the lives that would have gone in the next waves. */
	double Leaks(const Match& Won, const Player& Like, int Curse, int Waves)
	{
		Match G = Won; G.Tune.Invincible = true;
		Player P{ G, 2, Like.Dice, Like.Hero };
		G.Endless = true; G.State = Phase::Ready; G.More.Bargains = 99;
		if (Curse < Curses) G.Hex(Tide::Curse(Curse),CurseTop);
		const int Had = G.Book.Leaked;
		for (int W = 0; W < Waves; ++W)
		{
			P.Shop(); P.PickWaitingTalents(); if (G.Choosing()) for (int& I : G.Three) I = -1;
			if (!G.Send()) break;
			for (int F = 0; G.State == Phase::Running && F < 30*600; ++F) { if (F % 15 == 14) P.Act(); G.Advance(1./30.); }
		}
		return G.Book.Leaked - Had;
	}
	void Study(int Games, int Map, int Level, int Waves)
	{
		constexpr int Sorts = int(std::size(Crews));
		std::vector<double> L(size_t(Sorts*(Curses+1)*Games));
		Spread(Sorts*Games,[&](int I)
		{
			const int C = I%Sorts, R = I/Sorts; const unsigned Seed = 977u+unsigned(R);
			Match G; G.Begin(Map,Level,0,Seed); G.Banned = Crews[C].Banned; G.Tune.Invincible = true;
			Player P{ G, 2, std::mt19937(Seed), Seed };
			while (G.State != Phase::Won) { P.Shop(); P.PickWaitingTalents(); if (G.Choosing()) G.Take(PickPrize(G,P,2)); G.Send(); for (int F = 0; G.State == Phase::Running; ++F) { if (F % 15 == 14) P.Act(); G.Advance(1./30.); } }
			for (int H = 0; H <= Curses; ++H) L[size_t((H*Sorts+C)*Games+R)] = Leaks(G,P,H,Waves);
		});
		const auto Mean = [&](int H, int C) { double S = 0; for (int R = 0; R < Games; ++R) S += L[size_t((H*Sorts+C)*Games+R)]; return S/Games; };
		std::printf("lives that get through in the %d waves after the last, each curse at its strongest, %s, level %d, %d games each\n%-18s",Waves,Islands[Map].Name,Level,Games,"");
		for (const Crew& C : Crews) std::printf("%11s",C.Name);
		std::printf("\n%-18s","no curse"); for (int C = 0; C < Sorts; ++C) std::printf("%11.1f",Mean(Curses,C));
		for (int H = 0; H < Curses; ++H) { std::printf("\n%-18s",Hexes[H].Name); for (int C = 0; C < Sorts; ++C) std::printf("%+11.1f",Mean(H,C)-Mean(Curses,C)); }
		std::puts("");
	}
	int Prove()
	{
		int Bad = 0, All = 0;
		const auto Is = [&](bool b, const char* What) { ++All; if (!b) { ++Bad; std::printf("BAD  %s\n",What); } };
		Match G; G.Begin(0,1); G.Tune.Invincible = true;
		Is(!G.Steep() || G.Steep() == 1,"a usual game isn't steeper");
		G.GoOn(); Is(!G.Endless,"going on needs a win first");
		while (G.State != Phase::Won) { if (G.Choosing()) G.Take(0); if (G.State == Phase::Ready) G.Send(); G.Advance(.5); }
		const int Last = G.Last(), Had = G.Prized();
		G.GoOn();
		Is(G.Endless && G.Bargaining() && G.State == Phase::Ready,"the first bargain comes at once");
		{ Match A = G, B = G; for (int I = 0; I < 3; ++I) Is(A.More.Offered[I] == B.More.Offered[I] && A.More.Offered[I] >= 0 && A.More.Offered[I] != A.More.Offered[(I+1)%3] && A.Three[I] != A.Three[(I+1)%3],"three different ones, the same for everybody"); }
		int Deals = 0;
		for (int W = 0; W < 75; ++W)
		{
			if (G.Bargaining())
			{
				const int C = G.More.Offered[1], P = G.Three[1], R = G.More.Ranks[C], Coins = G.Coins;
				Is((G.Wave-Last) % BargainEvery == 0,"bargains come every fifth wave");
				Is(R < CurseTop,"no curse goes past its strongest");
				Is(G.Take(1) && G.More.Ranks[C] == R+1 && !G.Bargaining() && !G.Choosing(),"the curse comes with the prize");
				Is(P < Prizes ? G.Won(Prize(P)) : G.Coins > Coins,"and the prize is there"); ++Deals;
			}
			Is(G.Send(),"the next wave can come"); for (int I = 0; I < 2000 && G.State == Phase::Running; ++I) { for (auto& U : G.Pack) if (U.Age > 12) U.Health = 0; G.Advance(.25); }
			const float Was = G.Steep(); G.Wave += 30; Is(W < 25 || G.Steep() > Was,"it gets steeper"); G.Wave -= 30;
		}
		Is(Deals == 15,"fifteen bargains in 75 waves"); Is(G.Prized() > Had,"prizes add up"); Is(G.Score() >= 75*WavePoints[1],"every wave held counts");
		Match B; B.Begin(0,1); Unhex(B,Hexline(G.More)); Is(Hexline(B.More) == Hexline(G.More) && Hexline(B.More).size() == size_t(Curses),"curses survive saving");
		for (const Hexed& H : Hexes) { Is(H.Name && H.Help && H.Line[0] && H.Line[1] && H.Line[2],"every curse has its words"); for (const char* L : H.Line) Is(std::string(L).size() <= 62,L); }
		// The same seed is the same game, whoever plays it.
		const Held X = Endless(0,1,1,5), Y = Endless(0,1,1,5); Is(X.Wave == Y.Wave && X.Score == Y.Score && X.Curses == Y.Curses,"the same game twice");
		std::printf("bargains: %d checks, %d bad\n",All,Bad);
		return Bad ? 1 : 0;
	}
}
int main(int N, char** V)
{
	const auto Arg = [&](int I, int Or) { return N > I ? std::atoi(V[I]) : Or; };
	const std::string What = N > 1 ? V[1] : "check";
	if (What == "robots") Robots(Arg(2,40),Arg(3,-1),Arg(4,-1),Arg(5,-1));
	else if (What == "curses") Study(Arg(2,8),Arg(3,0),Arg(4,0),Arg(5,25));
	else return Prove();
	return 0;
}
