// Tests and measures the towers, riders and abilities of the overhead game. No Unreal needed.
//   towers              checks every tower, upgrade, merge, ability and rider
//   towers lab [seeds]  how much more a small team can take with two of each tower added, path by path and tier by tier
//   towers merges       the same for merged pairs against the same two towers side by side
#include "TideDefense.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include <thread>

using namespace Tide;
namespace
{
	int Failed = 0;
	void Want(bool b, const std::string& What) { if (!b) { ++Failed; std::printf("FAILED: %s\n", What.c_str()); } }

	Point Best(const Match& G, float Reach, unsigned& Dice)
	{
		Point B; float Top = -1;
		for (int I = 0; I < 90; ++I)
		{
			const auto Roll = [&Dice] { Dice = Dice*1103515245u + 12345u; return (Dice >> 9) % 100000 / 100000.f; };
			const Point P{ 128 + Roll()*1225, 178 + Roll()*735 };
			if (G.Ground(P) != Site::Clear) continue;
			float S = 0;
			for (const Trail& R : G.Roads) for (float D = 0; D < R.Length; D += 30) S += Distance(P,R.At(D)) < Reach ? 1.f : 0.f;
			if (S > Top) { Top = S; B = P; }
		}
		return B;
	}
	int Put(Match& G, int Type, int A, int B, unsigned& Dice, bool bNear = false)
	{
		Point P = Best(G,Kits[Type].Reach,Dice);
		if (bNear && !G.Towers.empty())
			for (int I = 0; I < 4000; ++I)
			{
				Dice = Dice*1103515245u + 12345u; const float X = float((Dice >> 9)%560)-280;
				Dice = Dice*1103515245u + 12345u; const float Y = float((Dice >> 9)%560)-280;
				const Point Q = G.Towers.back().Pos + Point{ X,Y };
				if (G.Ground(Q) == Site::Clear && Distance(Q,G.Towers.back().Pos) < 270) { P = Q; break; }
			}
		G.Coins = 1000000;
		const int I = G.Build(Type,P);
		if (I < 0) return I;
		// The main path last, because the side path stops at two.
		const bool bA = A >= B;
		for (int K = 0; K < (bA ? B : A); ++K) G.Upgrade(I,bA ? 1 : 0);
		for (int K = 0; K < (bA ? A : B); ++K) G.Upgrade(I,bA ? 0 : 1);
		return I;
	}
	void Drive(Match& G)
	{
		for (int I = 0; I < int(G.Towers.size()); ++I) if (G.Pack.size() > 5 || (!G.Pack.empty() && G.Pack[0].Boss())) G.Use(I);
		if (G.Pack.size() > 10) G.Ring();
	}
	/** Waves until the tank is empty, without buying anything. */
	float Last(Match& G, int From)
	{
		G.Endless = true;
		G.Skip(From);
		while (!G.Finished() && G.Wave < 90)
		{
			G.Coins = 0;
			G.Send();
			for (int F = 0; G.State == Phase::Running; ++F)
			{
				G.Advance(1/20.);
				if (F%10 == 0) Drive(G);
				if (F > 20*600) { std::printf("stuck in wave %d with %s and %s at %.0f, side %.1f\n",G.Wave,G.Pack.empty() ? "nobody" : Visitors[G.Pack[0].Type].Name,Kits[G.Towers.back().Type].Name,G.Pack.empty() ? 0.f : G.Pack[0].Along,G.Pack.empty() ? 0.f : G.Pack[0].Side); std::fflush(stdout); std::_Exit(1); }
			}
		}
		return float(G.Wave);
	}
	void Team(Match& G, unsigned& Dice, int Tier)
	{
		Put(G,Cannon,Tier,0,Dice); Put(G,Crab,Tier,0,Dice); Put(G,Zap,Tier,0,Dice);
		if (Tier > 2) Put(G,Light,1,2,Dice);
	}
	void Spread(int Jobs, const std::function<void(int)>& Do)
	{
		std::atomic<int> Next{0};
		std::vector<std::thread> Hands;
		for (unsigned I = 0; I < std::max(1u,std::thread::hardware_concurrency()); ++I) Hands.emplace_back([&] { for (int J; (J = Next++) < Jobs;) Do(J); });
		for (auto& H : Hands) H.join();
	}

	void Check()
	{
		// Every path, step by step, with the ability at the end.
		for (int K = 0; K < Kinds; ++K) for (int P = 0; P < 2; ++P)
		{
			Match G; G.Begin(0,1); G.Coins = 100000;
			const std::string Who = std::string(Kits[K].Name) + (P ? " B" : " A");
			Want(G.Build(K,{ 462,350 }) == 0, Who + " builds");
			Want(G.Upgrade(0,1-P) && G.Upgrade(0,1-P), Who + " takes two on the side");
			for (int I = 0; I < Steps; ++I)
			{
				const Offer O = G.Towers[0].Next(P);
				Want(O.Tier == I && O.Price > 0 && *O.Name && *O.Line, Who + " offers its next step");
				Want(G.Upgrade(0,P), Who + " upgrades");
			}
			Want(!G.Upgrade(0,P) && !G.Upgrade(0,1-P) && G.Towers[0].Next(1-P).Locked, Who + " stops at six and two");
			G.Skip(9); G.Send();
			for (int S = 0; S < 500 && G.State == Phase::Running; ++S)
			{
				G.Advance(.1);
				if (S == 90 && G.Ability(0)) { Want(G.Use(0), Who + " uses its ability"); Want(!G.Use(0), Who + " has to wait for it"); }
				for (const auto& U : G.Pack) Want(U.Along >= 0 && std::isfinite(U.Health) && std::isfinite(U.Along), Who + " keeps riders on the road");
			}
			if (K != Volume && !(K == Bank && P == 0)) Want(G.Towers[0].Dealt > 100, Who + " hurts somebody");
		}
		for (int M = 0; M < Merges; ++M)
		{
			Match G; G.Begin(0,1); G.Coins = 100000;
			const std::string Who = Recipes[M].Name;
			G.Build(Recipes[M].B,{ 462,350 }); G.Build(Recipes[M].A,{ 618,350 });
			Want(G.Fuse(0,1) < 0, Who + " needs upgrades first");
			for (int I = 0; I < 3; ++I) { G.Upgrade(0,1); G.Upgrade(1,0); }
			Want(G.Fuse(0,1) == 0 && G.Towers.size() == 1 && G.Towers[0].Merge == M, Who + " merges");
			Want(G.Towers[0].Type == Recipes[M].A && G.Towers[0].A == 3 && G.Towers[0].Mate.B == 3, Who + " keeps both halves");
			Want(G.Upgrade(0,0) && G.Towers[0].A == 4 && G.Upgrade(0,1) && G.Towers[0].Mate.B == 4, Who + " upgrades either half");
			G.Skip(9); G.Send(); G.Advance(25);
			Want(G.Towers[0].Dealt > 100, Who + " hurts somebody");
		}
		// Every rider alone against a mixed team. Nobody may get stuck or be impossible.
		for (int R = 0; R < Riders; ++R) if (R != Castle && R != Egg)
		{
			Match G; G.Begin(0,1); unsigned Dice = 5;
			Team(G,Dice,4); Put(G,Fan,2,3,Dice); Put(G,Urchin,0,4,Dice);
			G.Skip(10); G.Only(R,R >= Van ? 1 : 8);
			int S = 0;
			for (; S < 3000 && G.State == Phase::Running; ++S) { G.Advance(.1); if (S%5 == 0) Drive(G); }
			Want(G.State == Phase::Ready, std::string(Visitors[R].Name) + " can be beaten");
			std::printf("  %-18s %5.1f s   lives lost %2d   beaten %d\n",Visitors[R].Name,S*.1,G.Full-G.Life,G.Popped);
		}
		std::puts(Failed ? "some checks failed" : "all checks passed");
	}

	const int Where[] = { 0, 4, 5 };
	// Five kinds of trouble, each on its own.
	struct Trouble { const char* Name; int Type, Count; float Gap; };
	const Trouble Troubles[] = { { "crowd", Surfer, 45, .45f }, { "fast", Kid, 50, .3f }, { "armour", Pans, 12, 1.4f }, { "air", Kite, 24, .6f }, { "boss", Van, 1, 1 } };
	constexpr int Kinds5 = 5;
	/** How much health a trouble may have before a team loses more than a few lives to it. */
	float Strength(Match G, const Trouble& X)
	{
		float Low = -6, High = 12;
		for (int I = 0; I < 8; ++I)
		{
			const float Mid = (Low+High)/2;
			Match M = G;
			M.Tune.Health = std::pow(2.f,Mid);
			M.Skip(15);
			M.Special = { X.Name, { { X.Type, X.Count, X.Gap } }, X.Type, -1, X.Count, { { X.Type, X.Count } } };
			M.Send();
			for (auto& T : M.Towers) T.Ready = 0;
			for (int F = 0; M.State == Phase::Running && M.Life > M.Full-6; ++F)
			{
				M.Advance(1/20.);
				if (F%10 == 0) for (int J = 0; J < int(M.Towers.size()); ++J) if (M.Pack.size() > 5 || (!M.Pack.empty() && M.Pack[0].Boss())) M.Use(J);
				if (F > 20*300) { std::printf("stuck with %s against %s, %.0f\n",Kits[M.Towers.back().Type].Name,X.Name,M.Pack.empty() ? 0.f : M.Pack[0].Along); std::fflush(stdout); std::_Exit(1); }
			}
			(M.Life > M.Full-6 ? Low : High) = Mid;
		}
		return (Low+High)/2;
	}
	void Lab(int Seeds, int Maps3)
	{
		const int Tiers7[] = { 0, 2, 3, 4, 5, 6 };
		constexpr int Cols = 6;
		const auto Start = [](Match& G, int M, int I, int T, unsigned& D) { G.Begin(M,1); D = 100+I; const int R = std::max(0,T-1); Put(G,Cannon,0,R,D); Put(G,Zap,0,R,D,true); Put(G,Crab,R,0,D,true); };
		std::vector<float> Base(Cols*Kinds5), Cell(Kinds*2*Cols*Kinds5);
		Spread(int(Base.size()),[&](int J) { for (int M = 0; M < Maps3; ++M) for (int I = 0; I < Seeds; ++I) { Match G; unsigned D; Start(G,Where[M],I,Tiers7[J/Kinds5],D); Base[J] += Strength(G,Troubles[J%Kinds5])/float(Maps3*Seeds); } });
		Spread(int(Cell.size()),[&](int J)
		{
			const int X = J%Kinds5, C = J/Kinds5%Cols, P = J/Kinds5/Cols%2, K = J/Kinds5/Cols/2, T = Tiers7[C], Side = std::min(2,T/2);
			for (int M = 0; M < Maps3; ++M) for (int I = 0; I < Seeds; ++I)
			{
				Match G; unsigned D; Start(G,Where[M],I,T,D);
				for (int N = 0; N < 2; ++N) Put(G,K,P ? Side : T,P ? T : Side,D,K == Volume || (P && (K == Fan || K == Light)));
				Cell[J] += Strength(G,Troubles[X])/float(Maps3*Seeds);
			}
		});
		std::puts("How many times more health a small team can take with two of these added.");
		for (int C = 0; C < Cols; ++C)
		{
			std::printf("\nTier %d                  ",Tiers7[C]); for (const auto& X : Troubles) std::printf("%8s",X.Name); std::puts("    mean");
			for (int K = 0; K < Kinds; ++K) for (int P = 0; P < 2; ++P)
			{
				if (P && !Tiers7[C]) continue;
				std::printf("%-14s %-9.9s",Kits[K].Name,Tiers7[C] ? P ? Kits[K].Right : Kits[K].Left : "");
				float Sum = 0;
				for (int X = 0; X < Kinds5; ++X) { const float V = Cell[size_t((K*2+P)*Cols+C)*Kinds5+X]-Base[C*Kinds5+X]; Sum += V/Kinds5; std::printf("%8.1f",std::pow(2.f,V)); }
				std::printf("%8.2f\n",std::pow(2.f,Sum));
			}
		}
	}
	void MergeLab(int Seeds)
	{
		struct Row { float Apart = 0, Together = 0; };
		std::vector<Row> R(Merges*2);
		Spread(int(R.size()),[&](int J)
		{
			const int M = J/2, T = J%2 ? 5 : 3;
			for (int W : Where) for (int I = 0; I < Seeds; ++I) for (int F = 0; F < 2; ++F)
			{
				Match G; G.Begin(W,1); unsigned D = 100+I;
				Team(G,D,T-1);
				const int X = Put(G,Recipes[M].A,T,0,D), Y = Put(G,Recipes[M].B,T,0,D,true);
				if (F) { G.Coins = 5000; if (G.Fuse(X,Y) < 0) std::printf("no merge\n"); }
				(F ? R[J].Together : R[J].Apart) += Last(G,4);
			}
		});
		for (int J = 0; J < int(R.size()); ++J) std::printf("%-24s tier %d   apart %5.1f   merged %5.1f   %+5.1f\n",Recipes[J/2].Name,J%2 ? 5 : 3,R[J].Apart/(3.f*Seeds),R[J].Together/(3.f*Seeds),(R[J].Together-R[J].Apart)/(3.f*Seeds));
	}
}
int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	const int Seeds = argc > 2 ? std::max(1,std::atoi(argv[2])) : 2;
	if (Mode == "lab") Lab(Seeds,argc > 3 ? 1 : 2);
	else if (Mode == "merges") MergeLab(Seeds);
	else Check();
	return Failed ? 1 : 0;
}
