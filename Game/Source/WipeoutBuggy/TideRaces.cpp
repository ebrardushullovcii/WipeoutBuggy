// Between-wave buggy courses, medal timing, next-wave powers, and in-wave manual driving bonuses.
#include "TideRaces.h"
#include "TideDefense.h"
#include <algorithm>
#include <cmath>
#include <utility>

namespace Tide
{
	const WakeInfo Wakes[int(Wake::Count)] = {
		{ "None", "", "" },
		{ "Hot engine", "faster-firing", "Towers work 15% faster as the next wave lands." },
		{ "Storm surge", "tsunami", "Early surfers arrive soaked and 20% slower." },
		{ "Loaded tanks", "critical-hits", "Towers hit 15% harder as the next wave lands." }
	};

	const char* MedalName(Medal Which)
	{
		switch (Which)
		{
		case Medal::Bronze: return "Bronze";
		case Medal::Silver: return "Silver";
		case Medal::Gold: return "Gold";
		default: return "None";
		}
	}

	const char* MedalLine(Medal Which)
	{
		switch (Which)
		{
		case Medal::Bronze: return "Made it! Barely kept the paint on.";
		case Medal::Silver: return "Tidy lap! The tyres are warm now.";
		case Medal::Gold: return "Blistering! Not a cone left standing.";
		default: return "Time up. No harm done, try next wave.";
		}
	}

	const char* PrizeLine(RacePrize Kind, Wake Power)
	{
		switch (Kind)
		{
		case RacePrize::Sea: return "Charges the Backwash";
		case RacePrize::Xp: return "Brings bonus XP";
		case RacePrize::Power:
			return Power > Wake::None && Power < Wake::Count ? Wakes[int(Power)].Name : "Wakes a power";
		default: return "";
		}
	}

	namespace
	{
		constexpr float Pi = 3.14159265f;
		constexpr float TwoPi = 6.28318530f;
		constexpr int GridCell = 20, GridW = 96, GridH = 54;

		inline float WrapAngle(float A)
		{
			while (A > Pi) A -= TwoPi;
			while (A < -Pi) A += TwoPi;
			return A;
		}

		inline float SegDist(Point P, Point A, Point B)
		{
			const Point D = B - A;
			const Point E = P - A;
			const float Den = D.X * D.X + D.Y * D.Y;
			if (Den < 1e-4f) return Distance(P, A);
			const float T = std::clamp((D.X * E.X + D.Y * E.Y) / Den, 0.f, 1.f);
			return Distance(P, A + D * T);
		}

		inline unsigned MixHash(unsigned X)
		{
			X ^= X >> 16;
			X *= 2246822519u;
			X ^= X >> 13;
			X *= 3266489917u;
			X ^= X >> 16;
			return X;
		}

		inline unsigned StepRng(unsigned& State)
		{
			State = State * 1664525u + 1013904223u;
			return State;
		}

		inline float UnitRng(unsigned& State)
		{
			return float(StepRng(State) >> 8) / 16777216.f;
		}

		inline Point CellMid(int Idx)
		{
			return { (float(Idx % GridW) + .5f) * float(GridCell), (float(Idx / GridW) + .5f) * float(GridCell) };
		}

		inline int CellOf(Point P)
		{
			const int GX = std::clamp(int(std::floor(P.X / float(GridCell))), 0, GridW - 1);
			const int GY = std::clamp(int(std::floor(P.Y / float(GridCell))), 0, GridH - 1);
			return GY * GridW + GX;
		}

		struct NavGrid
		{
			std::vector<char> Pass;
			std::vector<char> Wide;
			std::vector<char> Reach;
		};

		bool LineRolls(const Match& G, Point A, Point B)
		{
			const float Seg = Distance(A, B);
			if (Seg < 1.f) return G.Rolls(A) && G.Rolls(B);
			const Point Perp{ -(B.Y - A.Y) / Seg, (B.X - A.X) / Seg };
			const int StepsN = std::max(2, int(Seg / 14.f));
			for (int K = 1; K < StepsN; ++K)
			{
				const Point M = A + (B - A) * (float(K) / float(StepsN));
				if (!G.Rolls(M)) return false;
				// Outside narrow bridges, require +/-18 px lateral margin so cars can drift through cleanly.
				if (G.From(M) > 26.f && (!G.Rolls(M + Perp * 18.f) || !G.Rolls(M - Perp * 18.f))) return false;
			}
			return true;
		}

		bool WideLineClear(const Match& G, Point A, Point B, float HalfW)
		{
			const float Seg = Distance(A, B);
			if (Seg < 1.f) return G.Rolls(A) && G.Rolls(B);
			const Point Perp{ -(B.Y - A.Y) / Seg, (B.X - A.X) / Seg };
			const int StepsN = std::max(2, int(Seg / 16.f));
			for (int K = 1; K <= StepsN; ++K)
			{
				const Point M = A + (B - A) * (float(K) / float(StepsN));
				if (!G.Rolls(M) || !G.Rolls(M + Perp * HalfW) || !G.Rolls(M - Perp * HalfW)) return false;
			}
			return true;
		}

		void BuildNav(const Match& G, Point Origin, NavGrid& Out)
		{
			// Cache static island passability (shore, pools, stands, tank, bridges) per Map.
			thread_local int CachedMap = -1;
			thread_local std::vector<char> BasePass;
			if (CachedMap != G.Map)
			{
				BasePass.assign(size_t(GridW * GridH), 0);
				for (int I = 0; I < GridW * GridH; ++I)
				{
					const Point P = CellMid(I);
					if (P.X < 90.f || P.X > 1420.f || P.Y < 150.f || P.Y > 930.f) continue;
					if (Distance(P, G.Road.Nodes.back()) < 92.f) continue;
					bool bWet = Inland(G.Map, P) < 8.f;
					for (const Pool& W : Islands[G.Map].Pools) bWet = bWet || Distance(P, W.At) < W.Radius + 8.f;
					bool bStand = false;
					for (const Pool& W : Islands[G.Map].Stands) if (Distance(P, W.At) < W.Radius + 8.f) { bStand = true; break; }
					if (bStand) continue;
					if (bWet && (G.From(P) > 30.f || Inland(G.Map, P) < -120.f)) continue;
					BasePass[size_t(I)] = 1;
				}
				CachedMap = G.Map;
			}

			Out.Pass = BasePass;
			constexpr float ClearR = DriveWide + 14.f;
			constexpr float ClearSq = ClearR * ClearR;
			for (const Structure& T : G.Towers)
			{
				if (T.Star >= 0) continue;
				const int X0 = std::max(0, int(std::floor((T.Pos.X - ClearR) / float(GridCell))) - 1);
				const int X1 = std::min(GridW - 1, int(std::floor((T.Pos.X + ClearR) / float(GridCell))) + 1);
				const int Y0 = std::max(0, int(std::floor((T.Pos.Y - ClearR) / float(GridCell))) - 1);
				const int Y1 = std::min(GridH - 1, int(std::floor((T.Pos.Y + ClearR) / float(GridCell))) + 1);
				for (int Y = Y0; Y <= Y1; ++Y)
					for (int X = X0; X <= X1; ++X)
					{
						const int I = Y * GridW + X;
						if (!Out.Pass[size_t(I)]) continue;
						const Point P = CellMid(I);
						const float DX = P.X - T.Pos.X, DY = P.Y - T.Pos.Y;
						if (DX * DX + DY * DY < ClearSq) Out.Pass[size_t(I)] = 0;
					}
			}

			Out.Wide.assign(size_t(GridW * GridH), 0);
			Out.Reach.assign(size_t(GridW * GridH), 0);
			for (int Y = 1; Y < GridH - 1; ++Y)
				for (int X = 1; X < GridW - 1; ++X)
				{
					const int I = Y * GridW + X;
					if (!Out.Pass[size_t(I)]) continue;
					if (Out.Pass[size_t(I - 1)] && Out.Pass[size_t(I + 1)] &&
						Out.Pass[size_t(I - GridW)] && Out.Pass[size_t(I + GridW)])
						Out.Wide[size_t(I)] = 1;
				}

			int SeedCell = -1;
			float BestD = 1e18f;
			for (int I = 0; I < GridW * GridH; ++I)
			{
				if (!Out.Pass[size_t(I)]) continue;
				const float D = Distance(CellMid(I), Origin);
				if (D < BestD) { BestD = D; SeedCell = I; }
			}
			if (SeedCell < 0) return;

			thread_local std::vector<int> Q;
			Q.clear();
			Out.Reach[size_t(SeedCell)] = 1;
			Q.push_back(SeedCell);
			for (size_t Head = 0; Head < Q.size(); ++Head)
			{
				const int Cur = Q[Head];
				const int CX = Cur % GridW, CY = Cur / GridW;
				for (int DY = -1; DY <= 1; ++DY)
					for (int DX = -1; DX <= 1; ++DX)
					{
						if (!DX && !DY) continue;
						const int NX = CX + DX, NY = CY + DY;
						if (NX < 0 || NY < 0 || NX >= GridW || NY >= GridH) continue;
						const int NI = NY * GridW + NX;
						if (!Out.Pass[size_t(NI)] || Out.Reach[size_t(NI)]) continue;
						if (DX && DY && (!Out.Pass[size_t(Cur + DX)] || !Out.Pass[size_t(Cur + DY * GridW)])) continue;
						Out.Reach[size_t(NI)] = 1;
						Q.push_back(NI);
					}
			}
		}

		struct SpotCand
		{
			Point Pos;
			bool bRoad = false;
			bool bWide = false;
		};

		float PolyLength(Point From, const std::vector<Point>& Way)
		{
			float Sum = 0;
			Point Cur = From;
			for (const Point& Pt : Way)
			{
				Sum += Distance(Cur, Pt);
				Cur = Pt;
			}
			return Sum;
		}

		bool CleanLeg(const Match& G, Point From, Point To, std::vector<Point>& OutWay, float& OutLen, bool bAllowRoute)
		{
			const float Direct = Distance(From, To);
			if (Direct < 130.f) return false;
			// Fast path: straight drivable corridor (0.002 ms, zero Dijkstra needed).
			if (LineRolls(G, From, To))
			{
				OutWay.clear();
				OutWay.push_back(To);
				OutLen = Direct;
				return true;
			}
			if (!bAllowRoute) return false;
			OutWay = G.Route(From, To);
			if (OutWay.empty() || Distance(OutWay.back(), To) > 26.f) return false;
			OutLen = PolyLength(From, OutWay);
			if (OutLen > Direct * 1.42f + 45.f) return false;
			Point Cur = From;
			for (const Point& Pt : OutWay)
			{
				if (!LineRolls(G, Cur, Pt)) return false;
				Cur = Pt;
			}
			return true;
		}

		float MeasureTurns(const std::vector<Point>& Poly)
		{
			float Sum = 0;
			Point PrevDir{ 0, 0 };
			bool bHasPrevDir = false;
			for (size_t I = 1; I < Poly.size(); ++I)
			{
				const Point D = Poly[I] - Poly[I - 1];
				const float L = Distance(Poly[I], Poly[I - 1]);
				if (L < 8.f) continue;
				const Point Dir = D * (1.f / L);
				if (bHasPrevDir)
				{
					const float Dot = std::clamp(PrevDir.X * Dir.X + PrevDir.Y * Dir.Y, -1.f, 1.f);
					Sum += std::acos(Dot);
				}
				PrevDir = Dir;
				bHasPrevDir = true;
			}
			return Sum;
		}

		Point PickAnchor(const Match& G)
		{
			const int H = G.Hired();
			if (H >= 0 && G.Rolls(G.Towers[size_t(H)].Pos)) return G.Towers[size_t(H)].Pos;
			const Point D = G.Door();
			if (G.Rolls(D)) return D;
			return G.Road.At(std::min(G.Road.Length * .5f, 300.f));
		}

		void SetPrizeForWave(Course& C, const Match& G)
		{
			const int Slot = std::max(0, G.Wave) % 3;
			if (Slot == 1)
			{
				C.Prize = RacePrize::Sea;
				C.PowerKind = Wake::None;
			}
			else if (Slot == 2 && G.Pay() > 0.f)
			{
				C.Prize = RacePrize::Xp;
				C.PowerKind = Wake::None;
			}
			else
			{
				C.Prize = RacePrize::Power;
				const int Wk = 1 + ((std::max(0, G.Wave) / 3 + G.Map) % (int(Wake::Count) - 1));
				C.PowerKind = Wake(Wk);
			}
		}

		int MedalRank(Medal M) { return int(M); }

		bool SpawnFlashGate(Course& C, const Match& G, const Structure& Car)
		{
			NavGrid Nav;
			BuildNav(G, Car.Pos, Nav);
			unsigned Seed = MixHash(unsigned(G.Map * 733 + G.Wave * 97 + C.Flash.Cleared * 31 + int(G.WaveAge * 10.f) + 19));
			Point BestPos;
			float BestAngle = Car.Heading;
			float BestScore = -1e9f;
			bool bFound = false;

			for (int Try = 0; Try < 36; ++Try)
			{
				const float Ang = Car.Heading + (UnitRng(Seed) - .5f) * 2.2f;
				const float Dist = 240.f + UnitRng(Seed) * 220.f;
				const Point P{ Car.Pos.X + std::cos(Ang) * Dist, Car.Pos.Y + std::sin(Ang) * Dist };
				if (P.X < 110.f || P.X > 1380.f || P.Y < 175.f || P.Y > 900.f) continue;
				const int CI = CellOf(P);
				if (!Nav.Reach[size_t(CI)] || !G.Rolls(P)) continue;
				if (!Nav.Wide[size_t(CI)] && G.From(P) > 26.f) continue;
				if (Distance(P, G.Road.Nodes.back()) < 130.f) continue;

				std::vector<Point> Way;
				float Len = 0;
				if (!CleanLeg(G, Car.Pos, P, Way, Len, false)) continue;
				float Score = 100.f - std::abs(Len - 330.f) * .25f + (G.From(P) < 42.f ? 25.f : 0.f);
				if (Score > BestScore)
				{
					BestScore = Score;
					BestPos = P;
					const Point FromPt = Way.size() >= 2 ? Way[Way.size() - 2] : Car.Pos;
					BestAngle = std::atan2(P.Y - FromPt.Y, P.X - FromPt.X);
					bFound = true;
				}
			}
			if (!bFound) return false;
			C.Flash.Pos = BestPos;
			C.Flash.Angle = BestAngle;
			C.Flash.Wide = 62.f;
			C.Flash.Left = 11.f;
			return true;
		}
	}

	void Course::Clear()
	{
		Gates.clear();
		Guide.clear();
		Length = ParGold = ParSilver = ParBronze = 0;
		Next = 0;
		Elapsed = 0;
		bReady = bStarted = bDone = false;
		CourseWave = -1;
		Flash = {};
		WheelStreak = 0;
		StreakLeft = 0;
		StreakBonuses = 0;
		Pits.clear();
		bHasPrev = false;
	}

	void Course::Cancel()
	{
		Gates.clear();
		Guide.clear();
		Length = ParGold = ParSilver = ParBronze = 0;
		Next = 0;
		Elapsed = 0;
		bReady = bStarted = false;
		bDone = true;
	}

	bool Course::Prepare(const Match& G, unsigned Salt)
	{
		Gates.clear();
		Guide.clear();
		Length = ParGold = ParSilver = ParBronze = 0;
		Next = 0;
		Elapsed = 0;
		bReady = bStarted = bDone = false;
		CourseWave = G.Wave;

		if (G.Finished() || G.State != Phase::Ready || G.Rule().Pure || G.Rule().Nonstop || G.Roads.empty())
			return false;

		const Point Anchor = PickAnchor(G);
		NavGrid Nav;
		BuildNav(G, Anchor, Nav);

		std::vector<SpotCand> Cands;
		Cands.reserve(256);

		// 1. Road candidates across all roads of this island (including bridges).
		for (const Trail& R : G.Roads)
		{
			const float StartS = std::min(R.Length * .25f, 160.f);
			const float EndS = std::max(StartS, R.Length - 140.f);
			for (float S = StartS; S <= EndS; S += 85.f)
			{
				const Point P = R.At(S);
				if (P.X < 100.f || P.X > 1400.f || P.Y < 165.f || P.Y > 915.f) continue;
				if (Distance(P, G.Road.Nodes.back()) < 135.f) continue;
				if (!G.Rolls(P)) continue;
				const int CI = CellOf(P);
				if (!Nav.Reach[size_t(CI)] || !Nav.Wide[size_t(CI)]) continue;
				bool bDup = false;
				for (const SpotCand& E : Cands) if (Distance(E.Pos, P) < 55.f) { bDup = true; break; }
				if (!bDup) Cands.push_back({ P, true, true });
			}
		}

		// 2. Open sand/grass candidates (wide cells away from roads).
		for (int Y = 9; Y < GridH - 7; Y += 3)
			for (int X = 6; X < GridW - 24; X += 3)
			{
				const int CI = Y * GridW + X;
				if (!Nav.Reach[size_t(CI)] || !Nav.Wide[size_t(CI)]) continue;
				const Point P = CellMid(CI);
				if (Inland(G.Map, P) < 26.f || G.From(P) < 55.f || Distance(P, G.Road.Nodes.back()) < 145.f) continue;
				if (!G.Rolls(P)) continue;
				bool bDup = false;
				for (const SpotCand& E : Cands) if (Distance(E.Pos, P) < 60.f) { bDup = true; break; }
				if (!bDup) Cands.push_back({ P, false, true });
			}

		// 3. Fallback: any reachable passable cell if the board is heavily crowded with towers.
		if (Cands.size() < 12)
		{
			for (int Y = 8; Y < GridH - 6; Y += 2)
				for (int X = 5; X < GridW - 22; X += 2)
				{
					const int CI = Y * GridW + X;
					if (!Nav.Reach[size_t(CI)]) continue;
					const Point P = CellMid(CI);
					if (Distance(P, G.Road.Nodes.back()) < 120.f || !G.Rolls(P)) continue;
					bool bDup = false;
					for (const SpotCand& E : Cands) if (Distance(E.Pos, P) < 55.f) { bDup = true; break; }
					if (!bDup) Cands.push_back({ P, G.From(P) < 35.f, Nav.Wide[size_t(CI)] != 0 });
				}
		}

		if (Cands.size() < 4) return false;

		unsigned Rng = MixHash(unsigned(G.Map * 131071 + G.Wave * 4099 + G.Level * 257 + int(G.Towers.size()) * 17) ^ Salt ^ 0x9E3779B9u);

		constexpr int TargetGates = 6;
		std::vector<SpotCand> BestChain;
		std::vector<Point> BestGuide;
		float BestLen = 0;
		float BestScore = -1e9f;

		// Build a pool of valid start gates near the car (at least 115 px away so a parked car never starts instantly).
		std::vector<int> Starts;
		for (int I = 0; I < int(Cands.size()); ++I)
		{
			const float D = Distance(Anchor, Cands[size_t(I)].Pos);
			if (D >= 115.f && D <= 460.f) Starts.push_back(I);
		}
		if (Starts.empty())
		{
			for (int I = 0; I < int(Cands.size()); ++I)
				if (Distance(Anchor, Cands[size_t(I)].Pos) >= 95.f) Starts.push_back(I);
		}
		if (Starts.empty()) return false;

		std::sort(Starts.begin(), Starts.end(), [&](int A, int B) {
			return Distance(Anchor, Cands[size_t(A)].Pos) < Distance(Anchor, Cands[size_t(B)].Pos);
		});

		const int Trials = 6;
		for (int Trial = 0; Trial < Trials; ++Trial)
		{
			const int StartPick = Starts[size_t((Trial + int(StepRng(Rng) % unsigned(std::min<size_t>(Starts.size(), 8)))) % Starts.size())];
			// StartPick is already verified reachable from Anchor via Nav.Reach.
			std::vector<SpotCand> Chain;
			Chain.push_back(Cands[size_t(StartPick)]);
			std::vector<Point> Poly;
			Poly.push_back(Chain.front().Pos);
			float ChainLen = 0;
			const float EntryD = std::max(1.f, Distance(Anchor, Chain.front().Pos));
			Point PrevDir = (Chain.front().Pos - Anchor) * (1.f / EntryD);
			bool bHasDir = true;
			int RoadCount = Chain.front().bRoad ? 1 : 0;
			int SandCount = Chain.front().bRoad ? 0 : 1;

			for (int Step = 1; Step < TargetGates; ++Step)
			{
				const Point Cur = Chain.back().Pos;
				struct Scored { int Idx; float Val; };
				std::vector<Scored> Pool;
				Pool.reserve(32);

				for (int I = 0; I < int(Cands.size()); ++I)
				{
					const SpotCand& K = Cands[size_t(I)];
					const float Direct = Distance(Cur, K.Pos);
					if (Direct < 175.f || Direct > 460.f) continue;

					bool bTooClose = false;
					for (const SpotCand& Used : Chain)
						if (Distance(Used.Pos, K.Pos) < 165.f) { bTooClose = true; break; }
					if (bTooClose) continue;

					const Point Dir = (K.Pos - Cur) * (1.f / Direct);
					float TurnBonus = 0.f;
					if (bHasDir)
					{
						const float CosA = PrevDir.X * Dir.X + PrevDir.Y * Dir.Y;
						// Avoid tight hairpins (< -0.15 -> > ~99 deg) so courses flow smoothly under Match::Steer.
						if (CosA < -0.15f) continue;
						// Sweet spot: gentle sweeping turns (cos ~ 0.45..0.90).
						TurnBonus = 30.f - std::abs(CosA - 0.68f) * 35.f;
					}

					float Sc = 40.f - std::abs(Direct - 285.f) * .12f + TurnBonus;
					if (K.bWide) Sc += 12.f;
					// Encourage mixing road and sand gates.
					if (K.bRoad && RoadCount < 2) Sc += 24.f;
					if (!K.bRoad && SandCount < 2) Sc += 24.f;
					if (K.bRoad != Chain.back().bRoad) Sc += 10.f;
					Sc += UnitRng(Rng) * 26.f;
					Pool.push_back({ I, Sc });
				}

				std::sort(Pool.begin(), Pool.end(), [](const Scored& L, const Scored& R) { return L.Val > R.Val; });

				bool bAdded = false;
				const int CheckMax = std::min(int(Pool.size()), 12);
				for (int Pass = 0; Pass < 2 && !bAdded; ++Pass)
				{
					const bool bUseRoute = (Pass == 1);
					const int Lim = bUseRoute ? std::min(CheckMax, 2) : CheckMax;
					for (int P = 0; P < Lim; ++P)
					{
						const SpotCand& Pick = Cands[size_t(Pool[size_t(P)].Idx)];
						std::vector<Point> LegWay;
						float LegLen = 0;
						if (!CleanLeg(G, Cur, Pick.Pos, LegWay, LegLen, bUseRoute)) continue;
						if (LegLen > 520.f) continue;

						Chain.push_back(Pick);
						for (const Point& Wp : LegWay)
							if (Distance(Poly.back(), Wp) > 4.f) Poly.push_back(Wp);
						if (Distance(Poly.back(), Pick.Pos) > 2.f) Poly.push_back(Pick.Pos);
						ChainLen += LegLen;
						const Point FromPt = LegWay.size() >= 2 ? LegWay[LegWay.size() - 2] : Cur;
						const float SegL = std::max(1.f, Distance(Pick.Pos, FromPt));
						PrevDir = (Pick.Pos - FromPt) * (1.f / SegL);
						bHasDir = true;
						RoadCount += Pick.bRoad ? 1 : 0;
						SandCount += Pick.bRoad ? 0 : 1;
						bAdded = true;
						break;
					}
				}
				if (!bAdded) break;
			}

			if (Chain.size() < 4) continue;
			const float Turns = MeasureTurns(Poly);
			float TotalScore = float(Chain.size()) * 100.f;
			if (RoadCount > 0 && SandCount > 0) TotalScore += 45.f;
			TotalScore += std::min(ChainLen, 1650.f) * .04f;
			TotalScore -= std::max(0.f, Turns - 4.5f) * 18.f;
			TotalScore -= Distance(Anchor, Chain.front().Pos) * .05f;
			if (TotalScore > BestScore)
			{
				BestScore = TotalScore;
				BestChain = std::move(Chain);
				BestGuide = std::move(Poly);
				BestLen = ChainLen;
			}
		}

		if (BestChain.size() < 4) return false;

		Gates.reserve(BestChain.size());
		for (size_t I = 0; I < BestChain.size(); ++I)
		{
			Gate NewGate;
			NewGate.Pos = BestChain[I].Pos;
			NewGate.bRoad = BestChain[I].bRoad;
			NewGate.Wide = 64.f;
			NewGate.bHit = false;
			if (I + 1 < BestChain.size())
			{
				const Point D = BestChain[I + 1].Pos - BestChain[I].Pos;
				NewGate.Angle = std::atan2(D.Y, D.X);
			}
			else
			{
				const Point D = BestChain[I].Pos - BestChain[I - 1].Pos;
				NewGate.Angle = std::atan2(D.Y, D.X);
			}
			Gates.push_back(NewGate);
		}
		Guide = std::move(BestGuide);
		Length = BestLen;

		// Physics-calibrated medal target times for Match::Steer (WheelFast=330, WheelBoost=540).
		float TurnRad = MeasureTurns(Guide);
		if (Gates.size() >= 2)
		{
			const Point InD = Gates[0].Pos - Anchor;
			const Point OutD = Gates[1].Pos - Gates[0].Pos;
			const float InL = Distance(Anchor, Gates[0].Pos), OutL = Distance(Gates[0].Pos, Gates[1].Pos);
			if (InL > 1.f && OutL > 1.f)
			{
				const float CosE = std::clamp((InD.X * OutD.X + InD.Y * OutD.Y) / (InL * OutL), -1.f, 1.f);
				TurnRad += std::acos(CosE) * 0.7f;
			}
		}
		ParGold = Length / 315.f + TurnRad * 0.34f + 0.65f;
		ParSilver = Length / 240.f + TurnRad * 0.45f + 1.15f;
		ParBronze = Length / 170.f + TurnRad * 0.58f + 2.30f;

		SetPrizeForWave(*this, G);
		bReady = true;
		bStarted = false;
		bDone = false;
		Next = 0;
		Elapsed = 0;
		bHasPrev = false;
		return true;
	}

	void Course::OnWaveStart(Match& G)
	{
		// Any unstarted or unfinished between-wave course clears at zero cost.
		Gates.clear();
		Guide.clear();
		Length = ParGold = ParSilver = ParBronze = 0;
		Next = 0;
		Elapsed = 0;
		bReady = bStarted = bDone = false;

		// Reset per-wave manual wheel bonuses.
		Flash = {};
		Flash.Cool = 3.5f;
		WheelStreak = 0;
		StreakLeft = 0;
		StreakBonuses = 0;
		Pits.clear();
		bHasPrev = false;

		// Wake any armed next-wave power!
		if (Armed != Wake::None && ArmedTime > 0.f)
		{
			ActivePower = Armed;
			PowerLeft = ArmedTime;
			Armed = Wake::None;
			ArmedTime = 0;
			G.Support();
		}
		else
		{
			ActivePower = Wake::None;
			PowerLeft = 0;
		}
	}

	void Course::OnWaveEnd(Match& G)
	{
		const bool bHadPower = ActivePower != Wake::None;
		ActivePower = Wake::None;
		PowerLeft = 0;
		Flash = {};
		WheelStreak = 0;
		StreakLeft = 0;
		Pits.clear();
		bHasPrev = false;
		if (bHadPower) G.Support();

		// Lay out a new course between waves once the player has a driver and finished at least wave 1.
		if (G.State == Phase::Ready && G.Wave >= 1 && G.Hired() >= 0 && !G.Rule().Pure && !G.Rule().Nonstop)
			Prepare(G);
	}

	void Course::OnTowerBuilt(const Match& G)
	{
		if (!bReady || bDone || Gates.empty()) return;
		bool bBlocked = false;
		for (size_t I = size_t(Next); I < Gates.size(); ++I)
			if (!G.Rolls(Gates[I].Pos)) { bBlocked = true; break; }
		if (!bBlocked)
		{
			for (const Point& Wp : Guide)
				if (!G.Rolls(Wp)) { bBlocked = true; break; }
		}
		if (!bBlocked) return;
		if (!bStarted)
			Prepare(G, unsigned(G.Towers.size()) * 977u);
		else
			Cancel();
	}

	void Course::ApplySupport(Match& G) const
	{
		if (ActivePower == Wake::None || PowerLeft <= 0.f) return;
		for (Structure& T : G.Towers)
		{
			if (T.Star >= 0) continue;
			if (ActivePower == Wake::Overdrive) T.Fast *= 1.15f;
			else if (ActivePower == Wake::HeavyWater) T.Strong *= 1.15f;
		}
	}

	float Course::OnWheelRam(Match& G, Structure& Car)
	{
		if (!Car.bWheel || G.State != Phase::Running) return 1.f;
		++WheelStreak;
		StreakLeft = 1.8f;
		BestStreak = std::max(BestStreak, WheelStreak);
		if (WheelStreak % 5 == 0 && StreakBonuses < 4)
		{
			++StreakBonuses;
			Car.Fuel = std::min(1.f, Car.Fuel + .12f);
			if (!G.Rule().Pure) G.Charge = std::min(G.SeaAt(), G.Charge + 1);
		}
		if (WheelStreak < 3) return 1.f;
		return 1.f + std::min(0.40f, float(WheelStreak - 2) * 0.10f);
	}

	void Course::Tick(Match& G, float Dt)
	{
		const int H = G.Hired();
		if (H < 0) { bHasPrev = false; return; }
		Structure& Car = G.Towers[size_t(H)];
		const Point FromPos = bHasPrev ? PrevCar : Car.Pos;
		PrevCar = Car.Pos;
		bHasPrev = true;

		// 1. Active next-wave power during Phase::Running.
		if (G.State == Phase::Running)
		{
			if (ActivePower != Wake::None && PowerLeft > 0.f)
			{
				PowerLeft -= Dt;
				if (ActivePower == Wake::HighTide)
				{
					for (Unit& U : G.Pack)
					{
						if (U.Away()) continue;
						U.Wet = std::max(U.Wet, 3.f);
						if (U.Slow < 1.f || U.SlowBy < .2f) { U.Slow = std::max(U.Slow, 1.f); U.SlowBy = std::max(U.SlowBy, .2f); }
					}
				}
				if (PowerLeft <= 0.f)
				{
					ActivePower = Wake::None;
					PowerLeft = 0.f;
					G.Support();
				}
			}

			// In-wave manual wheel incentives (strictly inactive unless Car.bWheel!).
			if (StreakLeft > 0.f)
			{
				StreakLeft -= Dt;
				if (StreakLeft <= 0.f) { StreakLeft = 0.f; WheelStreak = 0; }
			}
			for (PitMark& Pm : Pits) Pm.Cool = std::max(0.f, Pm.Cool - Dt);
			Pits.erase(std::remove_if(Pits.begin(), Pits.end(), [](const PitMark& Pm) { return Pm.Cool <= 0.f; }), Pits.end());

			if (!Car.bWheel) return;

			// (a) Pit-stop lap: buzzing past towers at speed wakes dazed ones early or gives a brief Hurry spark.
			if (std::abs(Car.Pace) >= 140.f)
			{
				for (Structure& F : G.Towers)
				{
					if (F.Star >= 0) continue;
					if (SegDist(F.Pos, FromPos, Car.Pos) > DriveWide + 44.f) continue;
					bool bCooling = false;
					for (const PitMark& Pm : Pits) if (Pm.Id == F.Id) { bCooling = true; break; }
					if (bCooling) continue;

					if (F.Asleep > 0.f)
					{
						F.Asleep = std::max(0.f, F.Asleep - 1.5f);
						Pits.push_back({ F.Id, 6.f });
						++PitLaps;
						++WakesHelped;
						G.Effects.push_back({ Cue::Freed, F.Pos, F.Pos, F.Type, .45f, .45f, 0.f });
					}
					else
					{
						F.Hurry = std::max(F.Hurry, 2.5f);
						Pits.push_back({ F.Id, 12.f });
						++PitLaps;
						G.Effects.push_back({ Cue::Gate, F.Pos, F.Pos, 0, .4f, .4f, 0.f });
					}
				}
			}

			// (b) Mid-wave drift gate: lights up when driving at the wheel on wave >= 2.
			if (!G.Rule().Pure && G.Wave >= 2 && Flash.Cleared < 2)
			{
				if (!Flash.Active())
				{
					Flash.Cool -= Dt;
					if (Flash.Cool <= 0.f)
					{
						if (!SpawnFlashGate(*this, G, Car)) Flash.Cool = 3.f;
					}
				}
				else
				{
					Flash.Left -= Dt;
					if (SegDist(Flash.Pos, FromPos, Car.Pos) <= Flash.Wide)
					{
						const Point HitAt = Flash.Pos;
						Flash.Left = 0.f;
						Flash.Cool = 10.f;
						++Flash.Cleared;
						++FlashCleared;
						Car.Fuel = 1.f;
						int Paid = 3;
						if (G.Charge < G.SeaAt()) G.Charge = std::min(G.SeaAt(), G.Charge + 3);
						else if (G.Pay() > 0.f) { Paid = int(std::lround(12.f * G.Pay())); G.Coins += Paid; }
						G.Effects.push_back({ Cue::Gate, HitAt, HitAt, 9, .55f, .55f, float(Paid) });
					}
					else if (Flash.Left <= 0.f)
					{
						Flash.Left = 0.f;
						Flash.Cool = 12.f;
					}
				}
			}
			return;
		}

		// 2. Between-wave course progress during Phase::Ready.
		if (G.State != Phase::Ready || !bReady || bDone || Gates.empty()) return;

		if (!bStarted)
		{
			// Crossing Gate 0 while moving (manual wheel or click-to-drive) starts the timer.
			if ((Car.bWheel || Car.bDrives) && std::abs(Car.Pace) > 20.f &&
				SegDist(Gates[0].Pos, FromPos, Car.Pos) <= Gates[0].Wide)
			{
				bStarted = true;
				Gates[0].bHit = true;
				Next = 1;
				Elapsed = 0.f;
				Car.Fuel = 1.f; // Every course starts with a full boost tank.
				G.Effects.push_back({ Cue::Gate, Gates[0].Pos, Gates[0].Pos, 0, .5f, .5f, 0.f });
			}
			return;
		}

		Elapsed += Dt;
		if (Elapsed > ParBronze)
		{
			// Missing a course costs nothing.
			bStarted = false;
			bDone = true;
			LastMedal = Medal::None;
			LastBonus = 0;
			LastPrize = Prize;
			LastWake = PowerKind;
			return;
		}

		while (Next < int(Gates.size()) && SegDist(Gates[size_t(Next)].Pos, FromPos, Car.Pos) <= Gates[size_t(Next)].Wide)
		{
			const Gate& Hit = Gates[size_t(Next)];
			Gates[size_t(Next)].bHit = true;
			G.Effects.push_back({ Cue::Gate, Hit.Pos, Hit.Pos, Next, .45f, .45f, float(Next) });
			++Next;
		}

		if (Next >= int(Gates.size()))
		{
			const Medal Earned = Elapsed <= ParGold ? Medal::Gold : Elapsed <= ParSilver ? Medal::Silver : Medal::Bronze;
			bStarted = false;
			bDone = true;
			LastMedal = Earned;
			LastPrize = Prize;
			LastWake = PowerKind;
			++Won;
			if (Earned == Medal::Gold) ++Golds;
			else if (Earned == Medal::Silver) ++Silvers;
			else ++Bronzes;
			if (MedalRank(Earned) > MedalRank(BestMedal)) BestMedal = Earned;

			int Payout = 0;
			if (Prize == RacePrize::Sea)
			{
				Payout = Earned == Medal::Gold ? 10 : Earned == Medal::Silver ? 7 : 4;
				G.Charge = std::min(G.SeaAt(), G.Charge + Payout);
			}
			else if (Prize == RacePrize::Xp)
			{
				const float Mult = Earned == Medal::Gold ? 2.0f : Earned == Medal::Silver ? 1.45f : 1.0f;
				Payout = std::max(1, int(std::lround(float(10 + G.Wave) * G.Pay() * Mult)));
				G.Coins += Payout;
				G.Book.Richest = std::max(G.Book.Richest, G.Coins);
			}
			else if (Prize == RacePrize::Power && PowerKind != Wake::None)
			{
				Payout = Earned == Medal::Gold ? 12 : Earned == Medal::Silver ? 9 : 6;
				Armed = PowerKind;
				ArmedTime = float(Payout);
			}
			LastBonus = Payout;
			G.Effects.push_back({ Cue::Medal, Car.Pos, Car.Pos, int(Earned), 1.0f, 1.0f, float(Payout) });
		}
	}

	WheelInput SteerCourse(const Match& G, bool bAllowBoost, float SpeedCap)
	{
		WheelInput Out;
		const int H = G.Hired();
		if (H < 0 || !G.Track.Open()) return Out;
		const Structure& Car = G.Towers[size_t(H)];
		const int GoalIdx = std::clamp(G.Track.Next, 0, int(G.Track.Gates.size()) - 1);
		const Point GatePos = G.Track.Gates[size_t(GoalIdx)].Pos;
		const float DistGate = Distance(Car.Pos, GatePos);

		// Pure-pursuit target: if direct line to gate is obstructed (water/tower/river), always follow Route().
		Point Aim = GatePos;
		const bool bDirect = LineRolls(G, Car.Pos, GatePos);
		if (!bDirect)
		{
			const std::vector<Point> Way = G.Route(Car.Pos, GatePos);
			const float Look = std::clamp(std::abs(Car.Pace) * 0.22f, 38.f, 82.f);
			Point Cur = Car.Pos;
			bool bPicked = false;
			for (const Point& Wp : Way)
			{
				const float D = Distance(Car.Pos, Wp);
				if (D >= Look)
				{
					const float Seg = std::max(1.f, Distance(Cur, Wp));
					const float Need = std::max(0.f, Look - Distance(Car.Pos, Cur));
					Aim = Cur + (Wp - Cur) * std::clamp(Need / Seg, 0.f, 1.f);
					bPicked = true;
					break;
				}
				Cur = Wp;
			}
			if (!bPicked && !Way.empty()) Aim = Way.back();
		}

		const Point Delta = Aim - Car.Pos;
		const float WantHeading = std::atan2(Delta.Y, Delta.X);
		const float Err = WrapAngle(WantHeading - Car.Heading);
		const float AbsErr = std::abs(Err);

		const Point Fwd{ std::cos(Car.Heading), std::sin(Car.Heading) };
		const Point Vel{ std::cos(Car.Course), std::sin(Car.Course) };
		const Point Side{ -Vel.Y, Vel.X };
		const bool bNoseBlocked = !G.Rolls(Car.Pos + Fwd * 18.f);
		const bool bDriftSafe = G.Rolls(Car.Pos + Vel * 36.f) && G.Rolls(Car.Pos + Vel * 72.f);
		const bool bNarrow = !G.Rolls(Car.Pos + Vel * 45.f + Side * 22.f) || !G.Rolls(Car.Pos + Vel * 45.f - Side * 22.f);
		const float DriftErr = std::abs(WrapAngle(Car.Heading - Car.Course));

		// Detect nearby towers ahead so we thread tight tower slaloms cleanly instead of bouncing off them.
		bool bTightTower = false;
		for (const Structure& F : G.Towers)
		{
			if (F.Star >= 0) continue;
			const float D = Distance(Car.Pos, F.Pos);
			if (D < DriveWide + 70.f)
			{
				const Point ToT = F.Pos - Car.Pos;
				if (ToT.X * Vel.X + ToT.Y * Vel.Y > 0.f) { bTightTower = true; break; }
			}
		}

		// Back out cleanly only if genuinely stalled nose-first against a shore or tower.
		if (bNoseBlocked && std::abs(Car.Pace) < 45.f)
		{
			Out.Gas = -0.8f;
			Out.Turn = Err >= 0.f ? -1.f : 1.f;
			Out.bBoost = false;
			return Out;
		}

		Out.Turn = std::clamp(Err * 3.0f, -1.f, 1.f);

		// Check upcoming turn angle at the current gate so we settle cleanly into corners.
		float NextTurn = 0.f;
		if (GoalIdx + 1 < int(G.Track.Gates.size()) && DistGate < 170.f)
		{
			const Point OutDir = G.Track.Gates[size_t(GoalIdx + 1)].Pos - GatePos;
			NextTurn = std::abs(WrapAngle(std::atan2(OutDir.Y, OutDir.X) - WantHeading));
		}

		const float Cap = std::clamp(std::isfinite(SpeedCap) ? SpeedCap : 1.f, 0.25f, 1.f);
		if (Car.Pace > 340.f && (AbsErr > 0.30f || !bDriftSafe || bTightTower || bNarrow || (DistGate < 155.f && NextTurn > 0.60f)))
			Out.Gas = -0.40f;
		else if (AbsErr > 1.25f)
			Out.Gas = 0.35f * Cap;
		else if (AbsErr > 0.65f || !bDriftSafe)
			Out.Gas = 0.56f * Cap;
		else if (bNarrow || bTightTower || (!bDirect && DistGate < 140.f))
			Out.Gas = 0.72f * Cap;
		else if (DistGate < 130.f && NextTurn > 0.85f)
			Out.Gas = 0.75f * Cap;
		else
			Out.Gas = 1.0f * Cap;

		// Boost only on aligned, wide-open straightaways clear of towers and narrow bridge edges.
		const bool bRunway = bDirect && bDriftSafe && !bTightTower && !bNarrow && DriftErr < 0.09f &&
			DistGate > 225.f && NextTurn < 0.50f && Car.Pace < 450.f &&
			WideLineClear(G, Car.Pos, Car.Pos + Fwd * 235.f, 24.f) &&
			WideLineClear(G, Car.Pos, Car.Pos + Vel * 235.f, 24.f);
		Out.bBoost = bAllowBoost && bRunway && AbsErr < 0.12f && Car.Fuel > 0.05f;
		return Out;
	}
}
