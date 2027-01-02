// Heroes: one driver without a car. Learns after every wave and has two tricks.
#include "TideCareer.h"
#include "TideMaker.h"
#include <algorithm>
#include <cmath>
#include <utility>

namespace Tide
{
	const Hero Cast[Heroes] = {
		{ "Nana Nitro", "driver-nana-nitro", "Swings her handbag at everyone close by. Towers near her hit harder.", 280, 185, 1.1f, 18, Blow, true,
			{ "Full throttle", "Every tower works at double speed for 6 seconds", 58 }, { "What's in that bag?", "Knocks down everyone on the island, hardest on the strongest", 60 } },
		{ "DJ Coconut", "driver-dj-coconut", "Throws coconuts to the beat. Towers near him work faster.", 250, 215, .55f, 20, Blow, true,
			{ "Drop the beat", "Everyone in reach has to dance", 25 }, { "Encore", "Every other tower's ability is ready again", 55 } },
		{ "Captain Crumbs", "driver-captain-crumbs", "His seagull pecks at three at a time. Finds a little XP after every wave.", 300, 220, 1, 8, Wind, true,
			{ "Snack time", "Everyone beaten in the next 10 seconds pays 1 XP more", 65 }, { "Seagull swarm", "Gulls hit everyone and bring flyers down", 60 } },
		{ "Professor Puddle", "driver-professor-puddle", "Blows bubbles that soak a whole group.", 240, 205, 1.1f, 12, Water, true,
			{ "Bubble trouble", "Puts the strongest ten in bubbles", 40 }, { "Pop quiz", "Waves roll up every road and wash off all armour", 45 } },
		{ "Pinchy", "driver-pinchy", "Pinches one at a time. Every sixth pinch hurts five times as much.", 280, 210, .5f, 25, Spine, true,
			{ "Big pinch", "One terrible pinch for the strongest", 25 }, { "Snip snap", "Twenty pinches all over the island", 50 } },
		{ "Brrnard", "driver-brrnard", "His breath slows everyone in front of him.", 240, 205, 1, 17, Cold, true,
			{ "Cold snap", "Freezes everyone in reach", 26 }, { "Snowed in", "Snowmen on every road", 42 } },
		{ "Scaredy Crow", "driver-scaredy-crow", "Startles them so much that they jump back.", 240, 200, 1.1f, 28, Blow, true,
			{ "Boo!", "Everyone in reach runs back", 35 }, { "Haunted beach", "The whole island turns round and runs", 63 } },
		{ "Auntie Gravity", "driver-auntie-gravity", "Pulls flyers down, and lets her neighbours hit them.", 270, 245, 1.4f, 13, Shock, true,
			{ "Heavy feet", "Grounds flyers, slows everyone and makes hits hurt more", 72 }, { "Zero gravity", "Lifts everyone up and lets go", 85 } },
		{ "Kevin the intern", "driver-kevin-the-intern", "Pretends to be one of the others, a different one each time.", 240, 200, 1, 9, Blow, true,
			{ "Uh, this one?", "Whatever the hero he copies would do", 45 }, { "And this?", "The other thing", 60 } }
	};

	int Match::Hire(int Which, Point P, int Seat)
	{
		if (Finished() || Which < 0 || Which >= Heroes || !std::isfinite(P.X) || !std::isfinite(P.Y) || Inland(Map,P) < 20) return -1;
		// Nobody takes the other one's driver.
		for (const auto& F : Towers) if (F.Star == Which && F.Seat != Seat) return -1;
		if (const int Old = Hired(Seat); Old >= 0) { if (Wave > 0 || State != Phase::Ready) return -1; Towers.erase(Towers.begin()+Old); }
		Structure T;
		T.Type = Kinds; T.Pos = P; T.Id = ++Ids;
		T.Seat = Seat;
		T.Star = Which; T.Level = Owns(Gift::Trophy) ? 2 : 1;
		T.Role = Which == Heroes-1 ? int(Roll()*float(Heroes-1)) % (Heroes-1) : Which;
		if (T.Role == 4) T.Prefer = Aim::Strong;
		Towers.push_back(T);
		EffectAt(Cue::Build,P,P,Kinds,.38f);
		Support();
		return int(Towers.size())-1;
	}
	Point Match::Door(const Structure* Beside) const
	{
		const Point End = Road.Nodes.back();
		// Right beside a road first: no tower fits in between, so the car always gets out.
		for (const float Near : { 105.f, 1.e6f }) for (float R = 150; R < 420; R += 25) for (int A = 0; A < 16; ++A)
		{
			// Towards the middle of the island first.
			const float Mid = std::atan2(545-End.Y,740-End.X) + float(A%2 ? (A+1)/2 : -A/2)*.39f;
			const Point P{ End.X + std::cos(Mid)*R, End.Y + std::sin(Mid)*R };
			if (Beside && DistSq(P,Beside->Pos) < 80*80) continue; // two cars need two places
			if (From(P) < Near && Ground(P) == Site::Clear && Snap(P).X == P.X) return P;
		}
		return End;
	}
	namespace
	{
		constexpr int RouteCell = 20, RouteW = 96, RouteH = 54;
		constexpr int FineCell = 10, FineW = 192, FineH = 108;
		inline Point RouteMid(int I) { return Point{ (I % RouteW + .5f) * RouteCell, (I / RouteW + .5f) * RouteCell }; }
		inline float PtDistSq(Point A, Point B) { const float X = A.X - B.X, Y = A.Y - B.Y; return X * X + Y * Y; }

		/** How far from the middle of a road over water the car still drives. Between a bridge and a rock close to it, it makes the jump. */
		inline float Edge(int Map, float In, float Usual) { return In > -22 && CustomOf(Map).What == Quirk::Rocks ? 50 : Usual; }
		inline bool RouteDry(const Match& M, Point P)
		{
			if (PtDistSq(P, M.Road.Nodes.back()) < 104.f * 104.f) return false;
			const float In = Inland(M.Map, P);
			bool bWet = In < 14;
			if (!bWet)
				for (const Pool& X : Islands[M.Map].Pools)
				{
					const float R = X.Radius + 18.f;
					if (PtDistSq(P, X.At) <= R * R + 1e-2f && Distance(P, X.At) < R) { bWet = true; break; }
				}
			for (const Pool& X : Islands[M.Map].Stands)
			{
				const float R = X.Radius + 18.f;
				if (PtDistSq(P, X.At) <= R * R + 1e-2f && Distance(P, X.At) < R) return false;
			}
			return !bWet || (In >= -110 && M.From(P) <= Edge(M.Map,In,24)); // over the bridges and out on the piers is fine
		}

		/** Everything that changes where a car can go, other than the roads and the towers: the land somebody draws, and a floe that broke. */
		int LandOf(const Match& M) { return M.Map + 100 * M.Odd.Broken + 10000 * (M.Map == Homemade ? Grounds : 0); }

		bool SameRoads(const Match& M, int& KnownMap, std::vector<float>& Known)
		{
			if (KnownMap != LandOf(M)) return false;
			size_t Pos = 0;
			for (const Trail& R : M.Roads)
				for (const Point& N : R.Nodes)
				{
					if (Pos + 2 > Known.size() || Known[Pos] != N.X || Known[Pos + 1] != N.Y) return false;
					Pos += 2;
				}
			return Pos == Known.size();
		}

		void SaveRoads(const Match& M, int& KnownMap, std::vector<float>& Known)
		{
			KnownMap = LandOf(M);
			Known.clear();
			for (const Trail& R : M.Roads)
				for (const Point& N : R.Nodes) { Known.push_back(N.X); Known.push_back(N.Y); }
		}

		bool SameTowers(const Match& M, std::vector<Point>& Cached)
		{
			size_t Pos = 0;
			for (const auto& T : M.Towers)
			{
				if (T.Star >= 0) continue;
				if (Pos >= Cached.size() || Cached[Pos].X != T.Pos.X || Cached[Pos].Y != T.Pos.Y) return false;
				++Pos;
			}
			return Pos == Cached.size();
		}

		void SaveTowers(const Match& M, std::vector<Point>& Cached)
		{
			Cached.clear();
			for (const auto& T : M.Towers) if (T.Star < 0) Cached.push_back(T.Pos);
		}

		const std::vector<char>& CachedOpen(const Match& M)
		{
			// Where land and road corridors are only changes with the roads; tower blocks only change when towers change.
			thread_local int KnownMap = -1;
			thread_local std::vector<float> Known;
			thread_local std::vector<char> Solid, OnRoad, Open;
			thread_local std::vector<Point> OpenTowers;
			bool bRebuild = false;
			if (!SameRoads(M, KnownMap, Known))
			{
				Solid.assign(RouteW * RouteH, 0);
				OnRoad.assign(RouteW * RouteH, 0);
				for (int I = 0; I < RouteW * RouteH; ++I)
				{
					const Point P = RouteMid(I);
					if (RouteDry(M, P)) { Solid[size_t(I)] = 1; OnRoad[size_t(I)] = M.From(P) < 20 ? 1 : 0; }
				}
				SaveRoads(M, KnownMap, Known);
				bRebuild = true;
			}
			if (!bRebuild && !SameTowers(M, OpenTowers)) bRebuild = true;
			if (bRebuild)
			{
				Open = Solid;
				constexpr float Outer = DriveWide + 16, Inner = DriveWide + 6, OuterSq = Outer * Outer;
				for (const auto& T : M.Towers)
				{
					if (T.Star >= 0) continue;
					const int X0 = std::max(0, int(std::floor((T.Pos.X - Outer) / RouteCell)) - 1);
					const int X1 = std::min(RouteW - 1, int(std::floor((T.Pos.X + Outer) / RouteCell)) + 1);
					const int Y0 = std::max(0, int(std::floor((T.Pos.Y - Outer) / RouteCell)) - 1);
					const int Y1 = std::min(RouteH - 1, int(std::floor((T.Pos.Y + Outer) / RouteCell)) + 1);
					for (int Y = Y0; Y <= Y1; ++Y) for (int X = X0; X <= X1; ++X)
					{
						const int I = Y * RouteW + X;
						if (!Open[size_t(I)]) continue;
						const Point P = RouteMid(I);
						const float D2 = PtDistSq(P, T.Pos);
						if (D2 >= OuterSq) continue;
						const float D = std::sqrt(D2);
						if (D < Inner || (D < Outer && !OnRoad[size_t(I)])) Open[size_t(I)] = 0;
					}
				}
				SaveTowers(M, OpenTowers);
			}
			return Open;
		}

		const std::vector<char>& CachedOpen10(const Match& M)
		{
			thread_local int KnownMap10 = -1;
			thread_local std::vector<float> Known10;
			thread_local std::vector<char> Solid10, Open10;
			thread_local std::vector<Point> OpenTowers10;
			bool bRebuild = false;
			if (!SameRoads(M, KnownMap10, Known10))
			{
				Solid10.assign(size_t(FineW * FineH), 0);
				for (int I = 0; I < FineW * FineH; ++I)
				{
					const Point P{ (I % FineW + .5f) * float(FineCell), (I / FineW + .5f) * float(FineCell) };
					if (PtDistSq(P, M.Road.Nodes.back()) < 88.f * 88.f) continue;
					bool bWet = Inland(M.Map, P) < 4;
					for (const Pool& X : Islands[M.Map].Pools)
					{
						const float R = X.Radius + 4.f;
						if (!bWet && PtDistSq(P, X.At) <= R * R + 1e-2f && Distance(P, X.At) < R) bWet = true;
					}
					bool bStand = false;
					for (const Pool& X : Islands[M.Map].Stands)
					{
						const float R = X.Radius + 4.f;
						if (PtDistSq(P, X.At) <= R * R + 1e-2f && Distance(P, X.At) < R) { bStand = true; break; }
					}
					if (bStand || (bWet && (M.From(P) > 30 || Inland(M.Map, P) < -120))) continue;
					Solid10[size_t(I)] = 1;
				}
				SaveRoads(M, KnownMap10, Known10);
				bRebuild = true;
			}
			if (!bRebuild && !SameTowers(M, OpenTowers10)) bRebuild = true;
			if (bRebuild)
			{
				Open10 = Solid10;
				constexpr float ClearR = DriveWide, ClearSq = ClearR * ClearR;
				for (const auto& T : M.Towers)
				{
					if (T.Star >= 0) continue;
					const int X0 = std::max(0, int(std::floor((T.Pos.X - ClearR) / FineCell)) - 1);
					const int X1 = std::min(FineW - 1, int(std::floor((T.Pos.X + ClearR) / FineCell)) + 1);
					const int Y0 = std::max(0, int(std::floor((T.Pos.Y - ClearR) / FineCell)) - 1);
					const int Y1 = std::min(FineH - 1, int(std::floor((T.Pos.Y + ClearR) / FineCell)) + 1);
					for (int Y = Y0; Y <= Y1; ++Y) for (int X = X0; X <= X1; ++X)
					{
						const int I = Y * FineW + X;
						if (!Open10[size_t(I)]) continue;
						const Point P{ (X + .5f) * float(FineCell), (Y + .5f) * float(FineCell) };
						if (PtDistSq(P, T.Pos) < ClearSq) Open10[size_t(I)] = 0;
					}
				}
				SaveTowers(M, OpenTowers10);
			}
			return Open10;
		}

		void BuildOpen(const Match& M, std::vector<char>& Open) { Open = CachedOpen(M); }

		int ClosestOpen(const std::vector<char>& Open, Point At)
		{
			int First = -1; float CloseSq = 1e18f;
			for (int I = 0; I < RouteW * RouteH; ++I)
			{
				if (!Open[size_t(I)]) continue;
				const Point P = RouteMid(I);
				const float D2 = PtDistSq(P, At);
				if (D2 < CloseSq) { CloseSq = D2; First = I; }
			}
			return First;
		}
	}
	std::vector<Point> Match::Route(Point From, Point To) const
	{
		// A net of small squares over the board, the closest free one to either end, and a search from the start outwards.
		const auto Dry = [this](Point P) { return RouteDry(*this, P); };
		const auto Past = [this](Point P)
		{
			// No tower can close a road: there the car may pass closer. How far the road is takes long to find out, so only where a tower is that near.
			float NearSq = 1e18f;
			for (const auto& T : Towers) if (T.Star < 0) NearSq = std::min(NearSq, PtDistSq(P, T.Pos));
			constexpr float Outer = DriveWide + 16, Inner = DriveWide + 6;
			if (NearSq >= Outer * Outer) return true;
			const float Near = std::sqrt(NearSq);
			return Near >= Outer || (Near >= Inner && this->From(P) < 20);
		};
		const auto Free = [&](Point P) { return Past(P) && Dry(P); };
		const auto Search = [&](int GridCell, bool bDiagMid, const std::vector<char>& Open, auto&& Passable, float& OutLeft) -> std::vector<Point>
		{
			const int GW = 1920 / GridCell, GH = 1080 / GridCell;
			const auto MidAt = [GridCell, GW](int I) { return Point{ (I % GW + .5f) * float(GridCell), (I / GW + .5f) * float(GridCell) }; };
			const auto Sees = [&](Point A, Point B)
			{
				const int N = std::max(1, int(Distance(A, B) / 8));
				const Point Delta = B - A;
				if (N >= 2 && !Passable(A + Delta * (float(N / 2) / N))) return false;
				if (N >= 4)
				{
					if (!Passable(A + Delta * (float(N / 4) / N))) return false;
					if (!Passable(A + Delta * (float((3 * N) / 4) / N))) return false;
				}
				for (int K = 1; K <= N; ++K)
				{
					if ((N >= 2 && K == N / 2) || (N >= 4 && (K == N / 4 || K == (3 * N) / 4))) continue;
					if (!Passable(A + Delta * (float(K) / N))) return false;
				}
				return true;
			};
			const auto CanSeed = [&](Point B) { const int N = std::max(2, int(Distance(From, B) / 4)); for (int K = 1; K <= N; ++K) if (!Passable(From + (B - From) * (float(K) / N))) return false; return true; };
			thread_local std::vector<float> Cost, DistTo;
			thread_local std::vector<int> Back;
			thread_local std::vector<uint32_t> Stamp;
			thread_local uint32_t Gen = 0;
			thread_local std::vector<std::pair<float, int>> Heap;
			thread_local std::vector<Point> Net;
			const size_t TotalCells = size_t(GW * GH);
			if (Stamp.size() < TotalCells)
			{
				Cost.resize(TotalCells);
				DistTo.resize(TotalCells);
				Back.resize(TotalCells);
				Stamp.assign(TotalCells, 0);
			}
			if (++Gen == 0) { Stamp.assign(Stamp.size(), 0); Gen = 1; }
			Heap.clear();
			const float CellF = float(GridCell);
			const float InvCell = 1.f / CellF;
			int Last = -1; float Left = 1e9f;
			const float SeedRange = CellF * 2.f;
			const int SX = int(std::floor(From.X * InvCell)), SY = int(std::floor(From.Y * InvCell));
			for (int Y = std::max(0, SY - 2); Y <= std::min(GH - 1, SY + 2); ++Y)
				for (int X = std::max(0, SX - 2); X <= std::min(GW - 1, SX + 2); ++X)
				{
					const int I = Y * GW + X;
					if (!Open[size_t(I)]) continue;
					const Point M{ (X + .5f) * CellF, (Y + .5f) * CellF };
					const float D = Distance(M, From);
					if (D <= SeedRange && CanSeed(M))
					{
						const float G0 = D / CellF;
						Stamp[size_t(I)] = Gen;
						Cost[size_t(I)] = G0;
						Back[size_t(I)] = -1;
						const float ToD = Distance(M, To);
						DistTo[size_t(I)] = ToD;
						Heap.push_back({ G0 + ToD / CellF * .99f, I });
						if (ToD < Left) { Left = ToD; Last = I; }
					}
				}
			if (Heap.empty())
			{
				int First = -1; float Close = 1e9f, CloseSq = 1e18f;
				for (int I = 0; I < GW * GH; ++I)
				{
					if (!Open[size_t(I)]) continue;
					const Point M = MidAt(I);
					const float D2 = PtDistSq(M, From);
					if (D2 <= CloseSq + 1e-1f)
					{
						const float D = std::sqrt(D2);
						if (D < Close) { Close = D; CloseSq = D * D; First = I; }
					}
				}
				if (First < 0) { OutLeft = 1e9f; return {}; }
				Stamp[size_t(First)] = Gen;
				Cost[size_t(First)] = 0;
				Back[size_t(First)] = -1;
				const float ToD = Distance(MidAt(First), To);
				DistTo[size_t(First)] = ToD;
				Heap.push_back({ ToD / CellF * .99f, First });
				Last = First; Left = ToD;
			}
			std::make_heap(Heap.begin(), Heap.end(), std::greater<>());
			while (!Heap.empty())
			{
				std::pop_heap(Heap.begin(), Heap.end(), std::greater<>());
				const auto [F, I] = Heap.back(); Heap.pop_back();
				const float C = Cost[size_t(I)];
				const float ToD = DistTo[size_t(I)];
				if (F > C + ToD / CellF * .99f + 1e-3f) continue;
				if (ToD < Left) { Left = ToD; Last = I; if (Left <= CellF * .75f) break; }
				const int CX = I % GW, CY = I / GW;
				const Point MI{ (CX + .5f) * CellF, (CY + .5f) * CellF };
				for (int Y = -1; Y <= 1; ++Y)
				{
					const int B = CY + Y;
					if (B < 0 || B >= GH) continue;
					for (int X = -1; X <= 1; ++X)
					{
						const int A = CX + X;
						if ((!X && !Y) || A < 0 || A >= GW) continue;
						const int J = B * GW + A;
						if (!Open[size_t(J)]) continue;
						const Point MJ{ (A + .5f) * CellF, (B + .5f) * CellF };
						if (X && Y && (!Open[size_t(I + X)] || !Open[size_t(I + Y * GW)]) && (!bDiagMid || !Passable((MI + MJ) * .5f))) continue;
						const float N = C + (X && Y ? 1.4142136f : 1.f);
						const bool bFresh = Stamp[size_t(J)] != Gen;
						if (bFresh || N < Cost[size_t(J)])
						{
							if (bFresh)
							{
								Stamp[size_t(J)] = Gen;
								DistTo[size_t(J)] = Distance(MJ, To);
							}
							Cost[size_t(J)] = N;
							Back[size_t(J)] = I;
							Heap.push_back({ N + DistTo[size_t(J)] / CellF * .99f, J });
							std::push_heap(Heap.begin(), Heap.end(), std::greater<>());
						}
					}
				}
			}
			OutLeft = Left;
			Net.clear();
			for (int I = Last; I >= 0; I = Back[size_t(I)]) Net.push_back(MidAt(I));
			std::reverse(Net.begin(), Net.end());
			Net.push_back(Left < float(GridCell) && Passable(To) ? To : MidAt(Last));
			// Only the corners stay: from each place straight to the furthest one that can be seen.
			std::vector<Point> Way;
			Point Now = From;
			for (size_t I = 0; I < Net.size();)
			{
				size_t J = Net.size() - 1;
				while (J > I && !Sees(Now, Net[J])) --J;
				Way.push_back(Net[J]); Now = Net[J]; I = J + 1;
			}
			return Way;
		};
		float BestLeft = 1e9f;
		std::vector<Point> Way = Search(RouteCell, false, CachedOpen(*this), Free, BestLeft);
		if (Way.empty() || (Distance(Way.back(), To) > DriveWide + 12.f && (Rolls(To) || Distance(Way.back(), From) < 40.f)))
		{
			// Manual Steer() uses Rolls() clearance and continuous steps, which can enter gaps narrower than Cell=20;
			// fall back to Rolls() on a cached Cell=10 grid so a car in a narrow corridor can always route back out.
			const auto Clears = [this](Point P) { for (const auto& F : Towers) if (F.Star < 0 && PtDistSq(P, F.Pos) < DriveWide * DriveWide) return false; return true; };
			const auto CanSqueeze = [this, &Clears](Point P)
			{
				if (PtDistSq(P, Road.Nodes.back()) < 88.f * 88.f || !Clears(P)) return false;
				const float In = Inland(Map, P);
				bool bWet = In < 4;
				if (!bWet)
					for (const Pool& X : Islands[Map].Pools)
					{
						const float R = X.Radius + 4.f;
						if (PtDistSq(P, X.At) <= R * R + 1e-2f && Distance(P, X.At) < R) { bWet = true; break; }
					}
				for (const Pool& X : Islands[Map].Stands)
				{
					const float R = X.Radius + 4.f;
					if (PtDistSq(P, X.At) <= R * R + 1e-2f && Distance(P, X.At) < R) return false;
				}
				return !bWet || (In >= -120 && this->From(P) <= Edge(Map,In,30));
			};
			float AltLeft = 1e9f;
			std::vector<Point> Alt = Search(FineCell, true, CachedOpen10(*this), CanSqueeze, AltLeft);
			if (!Alt.empty() && (Way.empty() || Distance(Alt.back(), To) < Distance(Way.back(), To))) return Alt;
		}
		return Way;
	}
	bool Match::Go(Point P, int Seat)
	{
		const int I = Hired(Seat);
		if (Finished() || I < 0 || !std::isfinite(P.X) || !std::isfinite(P.Y) || (Inland(Map,P) < 20 && !(CustomOf(Map).What == Quirk::Rocks && From(P) < 30))) return false; // between rocks the bridges are all there is
		Structure& T = Towers[size_t(I)];
		T.Turns = Route(T.Pos,P);
		if (T.Turns.empty()) return false;
		T.bWheel = false;
		P = T.Turns.back();
		T.Goto = P; T.bDrives = true;
		return true;
	}
	void Match::Steer(float Gas, float Way, bool bBoost, int Seat)
	{
		const int I = Hired(Seat);
		if (I < 0) return;
		if (!std::isfinite(Gas)) Gas = 0;
		if (!std::isfinite(Way)) Way = 0;
		Structure& T = Towers[size_t(I)];
		if (!T.bWheel) { T.bWheel = true; T.bDrives = false; T.Course = T.Heading; T.Turns.clear(); if (!Rolls(T.Pos)) if (const auto Near = Route(T.Pos,T.Pos); !Near.empty()) T.Pos = Near.back(); }
		T.Gas = std::clamp(Gas,-1.f,1.f); T.Turn = std::clamp(Way,-1.f,1.f); T.bBoost = bBoost;
	}
	bool Match::Rolls(Point P) const
	{
		if (PtDistSq(P, Road.Nodes.back()) < 92.f * 92.f) return false;
		const float In = Inland(Map, P);
		bool bWet = In < 8;
		if (!bWet)
			for (const Pool& W : Islands[Map].Pools)
			{
				const float R = W.Radius + 8.f;
				if (PtDistSq(P, W.At) <= R * R + 1e-2f && Distance(P, W.At) < R) { bWet = true; break; }
			}
		for (const Pool& W : Islands[Map].Stands)
		{
			const float R = W.Radius + 8.f;
			if (PtDistSq(P, W.At) <= R * R + 1e-2f && Distance(P, W.At) < R) return false;
		}
		if (bWet && (In < -120 || this->From(P) > Edge(Map,In,30))) return false; // the bridges and piers can be driven on
		constexpr float CarR = DriveWide + 2.f, CarSq = CarR * CarR;
		for (const auto& F : Towers) if (F.Star < 0 && PtDistSq(P, F.Pos) < CarSq) return false;
		return true;
	}
	bool Match::Drop()
	{
		const int H = Hired();
		if (H < 0) return false;
		const Point From = Towers[size_t(H)].Pos;
		const auto Lucky = [this] { Fortune = Fortune*1664525u + 1013904223u; return float(Fortune >> 8) / 16777216.f; };
		thread_local std::vector<char> Open, Seen;
		thread_local std::vector<int> Visited;
		bool bBuilt = false;
		int First = -1;
		const auto Reaches = [&](Point P)
		{
			if (!bBuilt)
			{
				bBuilt = true;
				BuildOpen(*this, Open);
				First = ClosestOpen(Open, From);
				if (First >= 0)
				{
					Seen.assign(RouteW * RouteH, 0);
					Visited.clear();
					Seen[size_t(First)] = 1;
					Visited.push_back(First);
					for (size_t Q = 0; Q < Visited.size(); ++Q)
					{
						const int Cur = Visited[Q], CX = Cur % RouteW, CY = Cur / RouteW;
						for (int Y = -1; Y <= 1; ++Y) for (int X = -1; X <= 1; ++X)
						{
							const int A = CX + X, B = CY + Y, J = B * RouteW + A;
							if ((!X && !Y) || A < 0 || B < 0 || A >= RouteW || B >= RouteH || !Open[size_t(J)] || Seen[size_t(J)]) continue;
							if (X && Y && (!Open[size_t(Cur + X)] || !Open[size_t(Cur + Y * RouteW)])) continue;
							Seen[size_t(J)] = 1;
							Visited.push_back(J);
						}
					}
				}
			}
			if (First < 0) return false;
			const int X0 = std::max(0, int(std::floor((P.X - 30.f) / RouteCell)) - 1);
			const int X1 = std::min(RouteW - 1, int(std::floor((P.X + 30.f) / RouteCell)) + 1);
			const int Y0 = std::max(0, int(std::floor((P.Y - 30.f) / RouteCell)) - 1);
			const int Y1 = std::min(RouteH - 1, int(std::floor((P.Y + 30.f) / RouteCell)) + 1);
			for (int Y = Y0; Y <= Y1; ++Y) for (int X = X0; X <= X1; ++X)
			{
				const int J = Y * RouteW + X;
				if (Seen[size_t(J)] && Distance(RouteMid(J), P) <= 30.f) return true;
			}
			return false;
		};
		for (int I = 0; I < 60; ++I)
		{
			const Point P{ 110 + Lucky()*1260, 190 + Lucky()*710 };
			if ((Inland(Map,P) < 40 && !(CustomOf(Map).What == Quirk::Rocks && this->From(P) < 22)) || !Rolls(P) || Distance(P,From) < 330 || (Seats > 1 && Distance(P,Towers[size_t(Nearest(P))].Pos) < 330)) continue;
			if (!Reaches(P)) continue;
			const float L = Lucky();
			const Treat What = L < (Pay() > 0 ? .5f : 0.f) ? Treat::Coins : L < .78f ? Treat::Hurry : Treat::Sea;
			Parcels.push_back({ P,What });
			EffectAt(Cue::Parcel,P,P,int(What),.5f);
			return true;
		}
		return false;
	}
	/** Crates fall, wait and go, and open for a car that comes past. */
	void Match::Unpack(float Dt)
	{
		if (State == Phase::Running && Due >= 0 && (Due -= Dt) < 0) { Drop(); Due = --Falls > 0 ? 9.f : -1.f; }
		for (Parcel& X : Parcels)
		{
			const int H = Nearest(X.Pos);
			X.Age += Dt;
			// Between waves they wait.
			if (State == Phase::Running && X.Landed()) X.Left -= Dt;
			if (!X.Landed() || H < 0 || Distance(X.Pos,Towers[size_t(H)].Pos) > (bAnyTalent ? TalentCrateReach(Towers[size_t(H)]) : DriveWide+24)) continue;
			X.Left = 0;
			float Much = 0;
			const float Plenty = Tune.Parcels * (Has(Tune.Shop,CarBench,Gain::Crates) ? 1.5f : 1.f);
			++Book.Crates;
			if (X.What == Treat::Coins) { Much = std::round((35 + 4*Deep()) * Pay() * Plenty); Coins += int(Much); }
			else if (X.What == Treat::Hurry) { Much = 8*Plenty; for (auto& T : Towers) if (T.Star < 0) T.Hurry = std::max(T.Hurry,Much); }
			else { Much = std::round(10*Plenty); Charge = std::min(SeaAt(),Charge+int(Much)); }
			EffectAt(Cue::Opened,X.Pos,X.Pos,int(X.What),.8f,Much);
			if (bAnyTalent) TalentCrate(Towers[size_t(H)],X);
		}
		Parcels.erase(std::remove_if(Parcels.begin(),Parcels.end(),[](const Parcel& X){ return X.Left <= 0; }),Parcels.end());
	}
	void Match::Park(int Seat)
	{
		if (const int I = Hired(Seat); I >= 0) { Structure& T = Towers[size_t(I)]; T.bWheel = T.bBoost = false; T.Pace = 0; }
	}
	void Match::Drive(Structure& T, float Dt)
	{
		if (T.Asleep > 0) { T.Pace = 0; return; }
		T.Bump -= Dt;
		// The real car drives this race, or everybody waits for the start.
		if (Race.Driving() && (Race.bTowed || Race.Now == Derby::Stage::Ready)) { if (!Race.bTowed) T.Pace = 0; return; }
		if (!T.bBoost || !T.bWheel) T.Fuel = std::min(1.f,T.Fuel + Dt/((Won(Prize::Bumper) ? 4.5f : 9.f)/(Has(Tune.Shop,CarBench,Gain::Boost) ? 1.5f : 1.f)));
		if (T.bWheel)
		{
			const bool bFast = T.bBoost && T.Fuel > 0;
			if (bFast && !(Race.Power == Spoils::Wheels && State == Phase::Running)) T.Fuel = std::max(0.f,T.Fuel - Dt/2.4f);
			float Top = (bFast ? WheelBoost : WheelFast)*(1-.16f*float(T.Riding));
			if (bAnyTalent) Top *= TalentSpeed(T);
			const float Gas = bFast ? 1.f : T.Gas;
			if (Gas > .05f) T.Pace += std::clamp(Top*Gas-T.Pace,-240*Dt,(T.Pace < 0 ? 1100 : bFast ? 700 : 340)*Dt);
			else if (Gas < -.05f) T.Pace = std::max(T.Pace + 850*Gas*Dt,-150.f);
			else T.Pace -= std::clamp(T.Pace,-190*Dt,190*Dt);
			// It turns as soon as it rolls, a little less when it flies along, and slides before it follows its nose.
			T.Heading += T.Turn * 2.9f * std::clamp(T.Pace/110,-1.f,1.f) * (1-.3f*std::clamp(std::abs(T.Pace)/WheelBoost,0.f,1.f)) * Dt;
			float Off = T.Heading-T.Course;
			while (Off > 3.14159f) Off -= 6.28318f;
			while (Off < -3.14159f) Off += 6.28318f;
			T.Course += Off*std::min(1.f,5.5f*Dt);
			const float Far = T.Pace*Dt;
			bool bWent = false;
			// Along whatever stands in the way, slower the more it was head on.
			for (const float Side : { 0.f, .5f, -.5f, 1.f, -1.f, 1.45f, -1.45f })
			{
				const Point P = T.Pos + Point{ std::cos(T.Course+Side),std::sin(T.Course+Side) }*(Far*std::cos(Side));
				if (!Rolls(P)) continue;
				T.Pos = P; bWent = true;
				if (Side == 0) break;
				if (std::abs(Side) > .9f && std::abs(T.Pace) > 160 && T.Bump <= 0) { EffectAt(Cue::Ram,T.Pos,T.Pos,-1,.25f,std::abs(T.Pace)/DriveFast); T.Bump = .6f; }
				T.Pace *= 1-std::min(1.f,(std::abs(Side) > .9f ? 4.f : 1.1f)*Dt);
				T.Course += Side*std::min(1.f,8*Dt);
				break;
			}
			if (!bWent)
			{
				if (std::abs(T.Pace) > 120 && T.Bump <= 0) { EffectAt(Cue::Ram,T.Pos,T.Pos,-1,.25f,std::abs(T.Pace)/DriveFast); T.Bump = .6f; }
				T.Pace *= -.3f; T.Course = T.Heading;
				// Wedged between two towers it slips out to wherever there's most room.
				Point Slip = T.Pos; float Most = -1;
				for (int A = 0; A < 16; ++A)
				{
					const Point D{ std::cos(A*.3927f),std::sin(A*.3927f) }, P = T.Pos + D*(110*Dt);
					if (!Rolls(P)) continue;
					float Clear = 1.e6f;
					for (const auto& F : Towers) if (F.Star < 0) Clear = std::min(Clear,Distance(T.Pos+D*40,F.Pos));
					if (Clear > Most) { Most = Clear; Slip = P; }
				}
				T.Pos = Slip;
			}
			T.Goto = T.Pos;
		}
		else if (T.bDrives)
		{
			// Round each corner a little before it, and only the last place is where it stops.
			while (T.Turns.size() > 1 && Distance(T.Turns.front(),T.Pos) < 26) T.Turns.erase(T.Turns.begin());
			const Point Next = T.Turns.empty() ? T.Goto : T.Turns.front(), Way = Next - T.Pos;
			const bool Ends = T.Turns.size() < 2;
			const float Left = Distance(Next,T.Pos);
			float Off = std::atan2(Way.Y,Way.X) - T.Heading;
			while (Off > 3.14159f) Off -= 6.28318f;
			while (Off < -3.14159f) Off += 6.28318f;
			// It turns like a car that slides: quickly, and slower while it still points somewhere else.
			const float Most = 7.5f*Dt;
			T.Heading += std::clamp(Off,-Most,Most);
			float Want = DriveFast * (1-.16f*float(T.Riding)) * std::clamp(Left/(Ends ? 90.f : 60.f),Ends ? .18f : .5f,1.f) * std::max(.12f,std::cos(std::min(1.5f,std::abs(Off))));
			if (bAnyTalent) Want *= TalentSpeed(T);
			T.Pace += std::clamp(Want-T.Pace,-1500*Dt,780*Dt);
			if (Ends && Left <= std::max(5.f,T.Pace*Dt)) { T.Pos = T.Goto; T.bDrives = false; T.Pace = 0; }
			else
			{
				T.Pos = T.Pos + Point{ std::cos(T.Heading),std::sin(T.Heading) }*(T.Pace*Dt);
				// A slide may take it a little into a tower. It never goes through.
				for (const auto& F : Towers) if (F.Star < 0) if (const float D = Distance(T.Pos,F.Pos); D < DriveWide+6 && D > .01f) T.Pos = F.Pos + (T.Pos-F.Pos)*((DriveWide+6)/D);
			}
		}
		T.Under = 0;
		if (std::abs(T.Pace) < 60) for (const auto& Q : Islands[Map].Squares) if (Distance(T.Pos,Q.At) < 45) T.Under = 1u << Q.Kind;
		if (bAnyTalent) TalentStep(T,Dt);
		if (State != Phase::Running) return;
		// A suitcase with a tower in it opens as soon as the driver gets there.
		for (auto& F : Towers) if (F.bPacked && Distance(F.Pos,T.Pos) < DriveWide+52) { F.bPacked = false; F.Asleep = 0; EffectAt(Cue::Freed,F.Pos,F.Pos,F.Type,.8f); }
		// Two reasons to take the wheel and not only to click: a dazed tower wakes up when somebody roars past, and a row of surfers falls harder and harder.
		if ((T.RowFor -= Dt) <= 0) T.Row = 0;
		if (T.bWheel && Tune.bHonks && std::abs(T.Pace) >= 120) for (auto& F : Towers) if (F.Star < 0 && !F.bPacked && F.Asleep > .3f && Distance(F.Pos,T.Pos) < DriveWide+52) { F.Asleep = 0; EffectAt(Cue::Freed,F.Pos,F.Pos,F.Type,.8f); }
		if (std::abs(T.Pace) < 120) return;
		const float Fast = std::abs(T.Pace)/DriveFast;
		for (Unit& U : Pack)
		{
			if (U.Hit > 0 || U.Away() || U.Aloft() || Distance(U.Pos,T.Pos) > DriveWide + (U.Boss() ? 30 : 0)) continue;
			U.Hit = .8f; U.Shown = 1.e6f;
			Grip = 5;
			if (T.bWheel) { ++T.Row; T.RowFor = 1.8f; }
			const float RamHit = DriveHurts*Fast*Tune.Ram*(Won(Prize::Bumper) ? 2.f : 1.f)*(Has(Tune.Shop,CarBench,Gain::Ram) ? 1.5f : 1.f)*std::pow(1.16f,float(T.Level-1))*T.Strong*Tune.Damage*(1+Tune.Skittles*float(std::clamp(T.Row-2,0,4)))*(Race.Power == Spoils::Wheels ? 1+.2f*float(Race.Much) : 1.f);
			Hurt(&T,U,bAnyTalent ? TalentRamHarm(T) : Blow,RamHit);
			Grip = 1;
			if (U.Health <= 0) { ++Book.Rammed; if (U.Boss()) ++Book.Toppled; }
			U.Floats = false; // and the swim ring flies off
			Push(U,34*Fast);
			EffectAt(Cue::Ram,T.Pos,U.Pos,U.Type,.25f,Fast);
			T.Fuel = std::min(1.f,T.Fuel+.03f); // every one of them gives some boost back
			if (bAnyTalent) TalentRam(T,U,Fast,RamHit);
			if ((U.Boss() || U.Is(Large)) && !(bAnyTalent && TalentKeepSpeedOnRam(T))) T.Pace *= U.Boss() ? .25f : .6f;
		}
	}
	void Match::Teach(Structure& T, int Points)
	{
		T.Learned += Points;
		while (T.Needs() > 0 && T.Learned >= T.Needs())
		{
			T.Learned -= T.Needs(); ++T.Level;
			EffectAt(Cue::Build,T.Pos,T.Pos,Kinds,.6f);
		}
	}

	bool Match::Shine(Structure& T)
	{
		const Hero& H = Cast[T.Role];
		const float P = H.Hit * Might(T,T), Reach = T.Reach(T);
		const auto Aimed = Pick(T,T,Reach,6);
		if (Aimed.empty()) return false;
		Unit& First = *Aimed.front();
		++T.Shots;
		const Point C = First.Pos;
		const auto Shoot = [&](Point To) { EffectAt(Cue::Shot,T.Pos,To,Kinds,.25f); };
		Shoot(C);
		switch (T.Role)
		{
		case 0: EffectAt(Cue::Blast,C,C,Kinds,.3f,85); for (Unit* U : Near(C,85)) { Hurt(&T,*U,Blow,P); Push(*U,14); } break;
		case 1: Hurt(&T,First,Blow,P*1.4f); for (Unit* U : Near(C,45)) if (U != &First) Hurt(&T,*U,Blow,P*.7f); break;
		case 2: for (size_t I = 0; I < std::min<size_t>(3,Aimed.size()); ++I) { Shoot(Aimed[I]->Pos); Aimed[I]->Shown = 1.e6f; Hurt(&T,*Aimed[I],Wind,P); } break;
		case 3: EffectAt(Cue::Blast,C,C,Kinds,.4f,80); for (Unit* U : Near(C,80)) { U->Wet = 5; U->Shown = 1.e6f; Hurt(&T,*U,Water,P*1.3f); } Hold(First,.6f); break;
		case 4: Hurt(&T,First,Spine,P*(T.Shots%6 == 0 ? 5.f : 1.3f)); break;
		case 5: EffectAt(Cue::Blast,C,C,Kinds,.3f,95); for (Unit* U : Near(C,95)) { Chill(*U,2.5f,.4f); Hurt(&T,*U,Cold,P); } break;
		case 6: EffectAt(Cue::Blast,C,C,Kinds,.3f,70); for (Unit* U : Near(C,70)) { Push(*U,55); Hurt(&T,*U,Blow,P); } break;
		default: for (Unit* U : Near(C,75)) { if (U->Is(Flies)) U->Low = 3.5f; Weaken(*U,2,.05f); Hurt(&T,*U,Shock,P*(U->Is(Flies) ? 1.8f : 1.f)); } break;
		}
		if (bAnyTalent) TalentShine(T,Aimed,P,Reach);
		return true;
	}

	bool Match::Encore(Structure& T, int Slot)
	{
		const float M = Might(T,T), Reach = T.Reach(T);
		const auto All = Near(T.Pos,Anywhere), In = Near(T.Pos,Reach);
		Unit* Top = nullptr;
		for (Unit* U : All) if (!Top || (U->Boss() != Top->Boss() ? U->Boss() : U->Health > Top->Health)) Top = U;
		const auto Pin = [](Unit& U, float Seconds) { U.Held = std::max(U.Held, U.Boss() ? Seconds*.25f : Seconds); };
		const auto Everywhere = [&](Item What, float Lasts, float Size, float Hit, float Pace, int Uses, int Count)
		{
			for (int R = 0; R < int(Roads.size()); ++R) for (int I = 0; I < Count; ++I)
				Lay(T,What,R,Pace > 0 ? Roads[R].Length-20-float(I)*150 : Roads[R].Length*(float(I)+.6f)/float(Count),Lasts,Size,Hit,Pace,Uses,6);
		};
		EffectAt(Cue::Horn,T.Pos,T.Pos,Kinds,.8f,Slot ? 600.f : Reach);
		const float WasGrip = Grip; Grip = 3;
		switch (T.Role*2 + Slot)
		{
		case 0: for (auto& F : Towers) F.Hurry = std::max(F.Hurry,6.f); break;
		case 1: for (Unit* U : All) { Hurt(&T,*U,Blow,(U == Top ? 110.f : 28.f)*M); Pin(*U,2); } break;
		case 2: for (Unit* U : In) { Pin(*U,4); Weaken(*U,4,.35f); } break;
		case 3: for (auto& F : Towers) if (F.Star < 0) F.Ready = 0; break;
		case 4: Feast = 10; break;
		case 5: for (Unit* U : All) { if (U->Is(Flies)) U->Low = 6; U->Shown = 1.e6f; Hurt(&T,*U,Wind,18*M); } break;
		case 6:
		{
			auto Rich = All;
			std::sort(Rich.begin(),Rich.end(),[](const Unit* L, const Unit* R) { return L->Health > R->Health; });
			for (size_t I = 0; I < std::min<size_t>(10,Rich.size()); ++I) { Rich[I]->Wet = 8; Pin(*Rich[I],5); EffectAt(Cue::Blast,Rich[I]->Pos,Rich[I]->Pos,Kinds,.6f,45); }
			break;
		}
		case 7: for (Unit* U : All) U->Armour = 0; Everywhere(Item::Wave,12,90,30*M,520,1000,3); break;
		case 8: if (Top) { EffectAt(Cue::Blast,Top->Pos,Top->Pos,Kinds,.5f,60); Hurt(&T,*Top,Spine,150*M); } break;
		case 9:
		{
			auto Alive = All;
			for (int I = 0; I < 20 && !Alive.empty(); ++I)
			{
				const size_t Idx = size_t(Roll()*float(Alive.size())) % Alive.size();
				Unit& U = *Alive[Idx];
				EffectAt(Cue::Shot,T.Pos,U.Pos,Kinds,.4f);
				Hurt(&T,U,Spine,45*M);
				if (U.Away()) { Alive[Idx] = Alive.back(); Alive.pop_back(); }
			}
			break;
		}
		case 10: for (Unit* U : In) { Pin(*U,3.5f); Hurt(&T,*U,Cold,26*M); } break;
		case 11: Everywhere(Item::Snowman,12,44,28*M,0,5,6); break;
		case 12: for (Unit* U : In) { Push(*U,420,true); Hurt(&T,*U,Blow,16*M); } break;
		case 13: Curtain = 6; break;
		case 14: for (Unit* U : All) { if (U->Is(Flies)) U->Low = 7; Chill(*U,7,.25f); Weaken(*U,7,.14f); } break;
		case 15: for (Unit* U : All) { if (!U->Boss() && !U->Is(Stays)) Pin(*U,1.5f); Hurt(&T,*U,Blow,(U->Is(Large) ? 34.f : 18.f)*M); } break;
		default: break;
		}
		Grip = WasGrip;
		(Slot ? T.Again : T.Ready) = Slot ? Cast[T.Role].Second.Cool : Cast[T.Role].First.Cool;
		if (bAnyTalent) TalentEncore(T,Slot,M,Reach,All,In,Top);
		return true;
	}
}
