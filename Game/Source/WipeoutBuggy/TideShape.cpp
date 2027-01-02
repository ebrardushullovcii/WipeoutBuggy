// The overhead game's islands from the side: hills, terraces, bridges.
#include "TideShape.h"
#include "TideFarIslands.h"
#include "TideMoreIslands.h"
#include <algorithm>
#include <cmath>
#include <utility>

namespace Tide
{
	// Low in front and high at the back, so nothing hides the road from the player. harness/tide/shape.cpp draws them and measures what is hidden.
	static Relief EveryRelief[Places] = {
		// Sunscreen Bay
		{ { { 0, 9, 14, 26, 15, 14, 5, 5, 15, 18 } },
			{ { { 130, 170 }, 17 }, { { 330, 85 }, 25 }, { { 560, 70 }, 32 }, { { 760, 60 }, 35 }, { { 1000, 75 }, 32 }, { { 1180, 110 }, 27 }, { { 1330, 170 }, 24 }, { { 1060, 330 }, 21 }, { { 150, 600 }, 10 }, { { 130, 800 }, 6 }, { { 1330, 640 }, 11 }, { { 1340, 860 }, 5 } } },
		// Rubber Ring: once round the foot of the hill, once round its shoulder, and the tank on the top
		{ { { 0, 2, 3, 4, 5, 6, 8, 10, 12, 13, 13.5f, 14, 14.5f, 15, 15, 15.5f, 16, 17, 18, 19, 20, 21 } },
			{ { { 740, 110 }, 17 }, { { 430, 130 }, 15 }, { { 1050, 130 }, 14 }, { { 200, 330 }, 11 }, { { 1310, 330 }, 8 }, { { 120, 540 }, 5 }, { { 740, 940 }, 2.5f }, { { 1380, 600 }, 4 }, { { 1120, 560 }, 11 }, { { 850, 540 }, 21 } } },
		// Lazy River: soft fields, and the river deep between them
		{ { { 0, 3, 4, 7, 10, 12, 11, 8, 4, 3.5f, 5, 9, 12, 14, 13, 10, 8, 8 } },
			{ { { 170, 300 }, 13 }, { { 430, 150 }, 18 }, { { 640, 160 }, 21 }, { { 780, 150 }, 23 }, { { 960, 130 }, 21 }, { { 1240, 190 }, 19 }, { { 1330, 380 }, 15 }, { { 440, 420 }, 11 }, { { 760, 330 }, 15 }, { { 470, 800 }, 4 }, { { 760, 680 }, 5 }, { { 1070, 760 }, 5 }, { { 1340, 850 }, 6 }, { { 150, 700 }, 5 } }, 4 },
		// Cactus Crossing: a dry river between mesas, and the last stretch falls into a bowl
		{ { { 0, 3, 6, 10, 14, 15, 12, 8, 4, 3, 4, 8, 14, 18, 17, 12, 7, 4 } },
			{ { { 150, 420 }, 20 }, { { 180, 240 }, 26 }, { { 400, 130 }, 32 }, { { 600, 120 }, 34 }, { { 790, 180 }, 30 }, { { 960, 140 }, 34 }, { { 1180, 170 }, 30 }, { { 500, 400 }, 21 }, { { 500, 560 }, 14 }, { { 540, 790 }, 7 }, { { 820, 560 }, 11 }, { { 830, 400 }, 22 }, { { 1350, 420 }, 20 }, { { 1340, 830 }, 6 }, { { 1000, 690 }, 7 }, { { 180, 860 }, 5 } }, 7 },
		// Flip-Flop: a saddle between two round hills, with the crossing in the middle
		{ { { 0, 2, 5, 8, 10, 12, 16, 17, 14, 10, 7, 8, 10, 13, 17, 17, 14, 12, 12 } },
			{ { { 420, 130 }, 21 }, { { 200, 200 }, 21 }, { { 1100, 130 }, 22 }, { { 1310, 200 }, 20 }, { { 1100, 480 }, 15 }, { { 1100, 620 }, 11 }, { { 740, 330 }, 13 }, { { 740, 740 }, 5 }, { { 420, 420 }, 14 }, { { 1100, 920 }, 4 }, { { 400, 910 }, 3 } } },
		// Twin Piers: two quays with a town on terraces behind them
		{ { { 2.2f, 2.6f, 5, 8, 11, 12, 11, 9, 8 }, { 2.2f, 2.4f, 3, 4, 4, 3.5f, 4, 6, 8 } },
			{ { { 420, 180 }, 13 }, { { 600, 130 }, 20 }, { { 800, 120 }, 23 }, { { 1000, 130 }, 22 }, { { 1180, 200 }, 19 }, { { 1340, 360 }, 16 }, { { 1340, 760 }, 7 }, { { 740, 545 }, 7 }, { { 560, 900 }, 2.5f }, { { 1040, 560 }, 9 } }, 8, true },
		// Low Tide: two long ridges that cross
		{ { { 0, 6, 10, 9, 6, 4, 5, 8, 11 }, { 0, 3, 5, 7, 10, 14, 16, 14, 11 } },
			{ { { 160, 180 }, 14 }, { { 430, 150 }, 19 }, { { 680, 200 }, 21 }, { { 900, 150 }, 25 }, { { 1150, 140 }, 23 }, { { 1340, 300 }, 18 }, { { 700, 360 }, 15 }, { { 680, 780 }, 4 }, { { 1000, 650 }, 8 }, { { 1000, 430 }, 14 }, { { 1350, 620 }, 12 }, { { 300, 940 }, 2.5f }, { { 1000, 920 }, 3 } } },
		// Slippery Slope: round the mountain and down its front
		{ { { 0, 6, 11, 14, 15, 14, 12, 9, 7, 7, 9, 13, 19, 27, 29, 19, 9, 4 } },
			{ { { 170, 170 }, 13 }, { { 430, 120 }, 20 }, { { 660, 110 }, 24 }, { { 900, 140 }, 31 }, { { 1060, 130 }, 38 }, { { 1230, 170 }, 40 }, { { 1000, 300 }, 30 }, { { 560, 320 }, 15.5f }, { { 450, 610 }, 10 }, { { 180, 480 }, 11 }, { { 1090, 640 }, 15 }, { { 170, 740 }, 6 }, { { 700, 900 }, 4 }, { { 1330, 760 }, 12 }, { { 1180, 480 }, 23 } }, 5 },
		// Sandcastle: a ring of dunes round a deep moat, and the court in the middle
		{ { { 0, 5, 10, 13, 12, 9, 7, 5, 3, 3, 4, 7, 9, 10, 10, 10 } },
			{ { { 160, 190 }, 10 }, { { 450, 115 }, 17 }, { { 740, 105 }, 21 }, { { 1040, 120 }, 18 }, { { 1330, 240 }, 13 }, { { 1380, 560 }, 8 }, { { 740, 950 }, 2.5f }, { { 180, 480 }, 9 }, { { 720, 480 }, 12 }, { { 900, 470 }, 13 }, { { 740, 610 }, 9 }, { { 560, 310 }, 12 }, { { 960, 310 }, 11 }, { { 740, 760 }, 4 } } },
		// Rush Hour: two valleys that run down from the dam
		{ { { 0, 9, 14, 12, 8, 5, 3, 3.5f, 5 }, { 0, 10, 15, 18, 18, 14, 11, 10, 7, 4, 4, 5 } },
			{ { { 180, 140 }, 17 }, { { 400, 140 }, 21 }, { { 620, 150 }, 23 }, { { 860, 130 }, 25 }, { { 1080, 150 }, 24 }, { { 1280, 140 }, 20 }, { { 540, 370 }, 21 }, { { 560, 620 }, 10 }, { { 120, 440 }, 14 }, { { 900, 420 }, 18 }, { { 1230, 480 }, 15 }, { { 1300, 700 }, 9 }, { { 940, 710 }, 7 }, { { 400, 690 }, 7 }, { { 1000, 940 }, 3 } } },
		// Short Cut: a crescent of cheese with holes in it
		{ { { 0, 4, 9, 14, 15, 11, 8, 6, 6 } },
			{ { { 200, 400 }, 9 }, { { 420, 290 }, 17 }, { { 620, 180 }, 23 }, { { 830, 160 }, 25 }, { { 1030, 260 }, 21 }, { { 1120, 450 }, 14 }, { { 560, 540 }, 8 }, { { 780, 500 }, 11 }, { { 300, 720 }, 3 }, { { 960, 830 }, 4 }, { { 1250, 560 }, 11 } } },
		// Four Winds: four arms wind up to one summit
		{ { { 0, 6, 12, 16, 19, 22 }, { 0, 7, 12, 14, 18, 22 }, { 0, 4, 6, 10, 16, 22 }, { 0, 4, 9, 14, 18, 22 } },
			{ { { 180, 180 }, 15 }, { { 430, 130 }, 24 }, { { 700, 130 }, 28 }, { { 960, 150 }, 26 }, { { 1220, 130 }, 19 }, { { 900, 360 }, 21 }, { { 1290, 480 }, 12 }, { { 560, 640 }, 12 }, { { 620, 820 }, 5 }, { { 200, 560 }, 10 }, { { 1000, 700 }, 11 }, { { 480, 400 }, 17 }, { { 1300, 660 }, 7 } } },
		ExtraRelief(0),
		FAR_ISLANDS(FarRelief)
		// The King's Stage: everybody meets at the foot of the hill and passes his stage at the top
		{ { { 0, 3, 4, 5, 7, 10, 12, 13, 15, 17, 18, 17, 17, 18, 20, 21 }, { 0, 3, 4, 5, 7, 10, 12, 13, 15, 17, 18, 17, 17, 18, 20, 21 }, { 0, 4, 7, 10, 12, 13, 15, 17, 18, 17, 17, 18, 20, 21 } },
			{ { { 740, 215 }, 20 }, { { 620, 200 }, 21 }, { { 880, 190 }, 20 }, { { 740, 110 }, 21 }, { { 480, 120 }, 23 }, { { 1000, 130 }, 22 }, { { 240, 210 }, 22 }, { { 1240, 220 }, 20 }, { { 1340, 440 }, 14 }, { { 160, 440 }, 15 }, { { 400, 640 }, 9 }, { { 530, 640 }, 9 }, { { 610, 590 }, 10 }, { { 1000, 690 }, 7 }, { { 900, 440 }, 16 }, { { 480, 930 }, 2.5f }, { { 1000, 930 }, 2.5f } } },
		{ { { 0, 4, 8 } }, { { { 740, 110 }, 16 } } } // the island a player draws
	};
	const Relief (&Reliefs)[Places] = EveryRelief;
	Relief& DrawnRelief() { return EveryRelief[Homemade]; }

	float ToPool(int Map, Point P)
	{
		float D = 1e6f;
		for (const Pool& W : Islands[Map].Pools) D = std::min(D, (Distance(P, W.At) - W.Radius) * Shape::Metre);
		return D;
	}

	void Shape::Lay(int Map)
	{
		const Relief& R = Reliefs[Map];
		Roads.clear(); Climb.clear(); Bridge.clear(); Pegs.clear();
		Steps = R.Steps;
		for (int I = 0; I < int(Islands[Map].Roads.size()); ++I) { Roads.emplace_back(); Roads.back().Layout(Map, I); }
		for (size_t W = 0; W < Roads.size(); ++W)
		{
			const Trail& Road = Roads[W]; const auto& Turns = Islands[Map].Roads[W]; const auto& High = R.Corners[W];
			// Where along the road each corner is
			std::vector<float> Where;
			for (const Point& T : Turns)
			{
				float Best = 1e9f, At = 0;
				for (float A = Where.empty() ? 0.f : Where.back(); A <= Road.Length; A += 4) if (const float D = Distance(Road.At(A), T); D < Best) { Best = D; At = A; }
				Where.push_back(At);
			}
			Where.back() = Road.Length;
			std::vector<float> Up; std::vector<char> Over;
			for (float A = 0; A <= Road.Length + 1 / Metre; A += 1 / Metre)
			{
				size_t I = 0; while (I + 2 < Where.size() && Where[I+1] < A) ++I;
				const float T = std::clamp((A - Where[I]) / std::max(Where[I+1] - Where[I], 1.f), 0.f, 1.f);
				Up.push_back(High[std::min(I, High.size()-1)] * (1-T) + High[std::min(I+1, High.size()-1)] * T);
				const Point P = Road.At(A); const float In = Inland(Map, P) * Metre;
				Over.push_back((In < -1 && A * Metre > 30) || (In < 0 && R.bPiers) || ToPool(Map, P) < .6f);
			}
			Climb.push_back(std::move(Up)); Bridge.push_back(std::move(Over));
		}
		// No kinks: every metre is the middle of the thirteen around it. Where roads meet or cross, both get the same height first, again and again until it holds.
		struct Pair { size_t W, I, V, J; };
		std::vector<Pair> Meet;
		// Looking for a place on a road takes its time, and there are millions of pairs.
		std::vector<std::vector<Point>> At(Roads.size());
		for (size_t W = 0; W < Roads.size(); ++W) for (size_t I = 0; I < Climb[W].size(); ++I) At[W].push_back(Roads[W].At(I / Metre));
		for (size_t W = 0; W < Roads.size(); ++W) for (size_t V = W; V < Roads.size(); ++V)
			for (size_t I = 0; I < Climb[W].size(); ++I) for (size_t J = V == W ? I + 30 : 0; J < Climb[V].size(); ++J)
				if (Distance(At[W][I], At[V][J]) * Metre < 2.5f) Meet.push_back({ W, I, V, J });
		for (int Turn = 0; Turn < (Meet.empty() ? 1 : 12); ++Turn)
		{
			for (const Pair& M : Meet) Climb[M.W][M.I] = Climb[M.V][M.J] = (Climb[M.W][M.I] + Climb[M.V][M.J]) * .5f;
			const int Near = Meet.empty() ? 6 : 3;
			for (auto& C : Climb)
			{
				const auto Raw = C; const int N = int(C.size());
				for (int I = 0; I < N; ++I) { float Sum = 0; for (int K = -Near; K <= Near; ++K) Sum += Raw[size_t(std::clamp(I+K, 0, N-1))]; C[size_t(I)] = Sum / float(2*Near+1); }
			}
		}
		for (size_t W = 0; W < Roads.size(); ++W)
			for (size_t I = 0; I < Climb[W].size(); I += 3) if (!Bridge[W][I]) Pegs.push_back({ Roads[W].At(I / Metre), Climb[W][I] });
		Pegs.insert(Pegs.end(), R.Tops.begin(), R.Tops.end());
	}
	float Shape::ClimbAt(int Road, float Metres) const
	{
		const auto& C = Climb[size_t(Road)];
		const float A = std::clamp(Metres, 0.f, float(C.size()-1)); const size_t I = std::min(size_t(A), C.size()-2);
		return C[I] + (C[I+1] - C[I]) * (A - float(I));
	}
	bool Shape::BridgeAt(int Road, float Metres) const
	{
		const auto& B = Bridge[size_t(Road)];
		return B[std::min(size_t(std::max(Metres, 0.f)), B.size()-1)] != 0;
	}
	float Shape::Way(Point P) const
	{
		float Sum = 0, All = 0;
		for (size_t W = 0; W < Roads.size(); ++W)
		{
			const Trail& R = Roads[W];
			for (size_t I = 1; I < R.Nodes.size(); ++I)
			{
				const Point A = R.Nodes[I-1], D = R.Nodes[I] - A, E = P - A;
				const float L = std::max(D.X*D.X + D.Y*D.Y, .01f), T = std::clamp((D.X*E.X + D.Y*E.Y) / L, 0.f, 1.f);
				const float X = (E.X - D.X*T) * Metre, Y = (E.Y - D.Y*T) * Metre, Far = X*X + Y*Y + .3f;
				if (Far > 400 && All > 0) continue;
				const float Near = 1 / (Far*Far*Far*Far);
				Sum += Near * ClimbAt(int(W), (R.Lengths[I-1] + std::sqrt(L) * T) * Metre); All += Near;
			}
		}
		return All > 0 ? Sum / All : 0;
	}
	float Shape::Land(Point P) const
	{
		double Sum = 0, All = 0;
		for (const Hill& H : Pegs)
		{
			const double X = H.At.X - P.X, Y = H.At.Y - P.Y, D = (X*X + Y*Y + 60) * 1e-4, Near = Steps == 6 ? 1 / (D*D*D*D*D*D) : std::pow(D, -double(Steps));
			Sum += Near * H.High; All += Near;
		}
		return All > 0 ? float(Sum / All) : 0;
	}
}
