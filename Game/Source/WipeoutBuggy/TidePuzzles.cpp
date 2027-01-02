// Puzzles: how one is laid out, read back and played. What is in them stands in TidePuzzleList.cpp.
#include "TidePuzzles.h"
#include <algorithm>

namespace Tide
{
	int StepsCost(int Type, int A, int B)
	{
		// Asked of a real tower, so that it can't drift away from what the player pays.
		static const auto All = []
		{
			std::vector<std::vector<int>> Sums(size_t(Kinds*2),std::vector<int>(size_t(Steps+1),0));
			for (int K = 0; K < Kinds; ++K) for (int Way = 0; Way < 2; ++Way)
			{
				Structure T; T.Type = K;
				for (int N = 0; N < Steps; ++N) { Sums[size_t(K*2+Way)][size_t(N+1)] = Sums[size_t(K*2+Way)][size_t(N)] + T.Next(Way).Price; ++(Way ? T.B : T.A); }
			}
			return Sums;
		}();
		if (Type < 0 || Type >= Kinds) return 0;
		return Kits[Type].Cost + All[size_t(Type*2)][size_t(std::clamp(A,0,Steps))] + All[size_t(Type*2+1)][size_t(std::clamp(B,0,Steps))];
	}
	int Post::Cost() const { return StepsCost(Type,A,B) + (Merge >= 0 ? StepsCost(MateType,MateA,MateB) + MergeCost : 0); }
	int CostOf(const Answer& A) { int Sum = 0; for (const Post& P : A) Sum += P.Cost(); return Sum; }

	void Lay(Match& G, const Puzzle& P, unsigned Seed)
	{
		G.Tune = Rules{};
		G.Begin(P.Map,1,0,Seed);
		Extras& E = G.More;
		E.bNoPrizes = E.bNoCrates = E.bNoSea = E.bNoEvents = E.bNoBag = true;
		E.Pay = 0; E.Roof = P.Roof; E.Health = P.Health; E.Shift = P.Shift; E.Pads = P.Pads;
		for (const auto& W : P.Waves) { Set S{ P.Name, W }; CloseWave(S); E.Waves.push_back(std::move(S)); }
		for (const auto& [C, Rank] : P.Hexes) G.Hex(C,Rank);
		G.Banned = ((1u << Kinds)-1) & ~P.Kinds;
		G.Coins = P.Purse; G.Life = G.Full = 1;
	}
	Answer Built(const Match& G, const Puzzle& P)
	{
		Answer A;
		for (size_t I = 0; I < P.Pads.size(); ++I)
			for (const Structure& T : G.Towers) if (T.Star < 0 && Distance(T.Pos,P.Pads[I]) < 1)
				A.push_back({ int(I), T.Type, T.A, T.B, T.Merge, T.Merge >= 0 ? T.Mate.Type : -1, T.Mate.A, T.Mate.B, int(T.Prefer) });
		return A;
	}
	void Raise(Match& G, const Puzzle& P, const Answer& A, unsigned Seed)
	{
		Lay(G,P,Seed);
		Stand(G,P,A);
	}
	void Stand(Match& G, const Puzzle& P, const Answer& A)
	{
		for (const Post& O : A)
		{
			G.Coins = 1000000;
			const int I = O.Pad >= 0 && O.Pad < int(P.Pads.size()) ? G.Build(O.Type,P.Pads[size_t(O.Pad)]) : -1;
			if (I < 0) continue;
			Structure& T = G.Towers[size_t(I)];
			T.A = O.A; T.B = O.B; T.Paid = O.Cost();
			if (O.Merge >= 0) { T.Merge = O.Merge; T.Mate.Type = O.MateType; T.Mate.A = O.MateA; T.Mate.B = O.MateB; T.Special = 2; }
			else if (T.B >= 6 && (T.Type == Cannon || T.Type == Zap)) T.Prefer = Aim::Strong;
			if (O.Look >= 0) T.Prefer = Aim(O.Look);
		}
		G.Coins = P.Purse - CostOf(A);
		G.Effects.clear();
		G.Support();
	}
	int StarsFor(const Puzzle& P, int Left) { return Left >= P.Three ? 3 : Left >= P.Two ? 2 : 1; }
}
