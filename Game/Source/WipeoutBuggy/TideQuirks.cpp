// The rules some islands have of their own. See TideQuirks.h; which island has which is in TideFarIslands.cpp.
#include "TideQuirks.h"
#include "TideDefense.h"
#include "TideFarIslands.h"
#include "TideShape.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <memory>
#include <mutex>

namespace Tide
{
	namespace TideQuirksLocal
	{
		constexpr float Quarter = 1.5707963f, Full = Quarter * 4;
		inline Point Round(Point P, Point Mid, float By)
		{
			const Point D = P - Mid; const float C = std::cos(By), S = std::sin(By);
			return { Mid.X + D.X*C - D.Y*S, Mid.Y + D.X*S + D.Y*C };
		}
		/** Heights on a grid, and the lowest and highest place a tower can stand at. */
		struct Heights
		{
			static constexpr int Cell = 24, W = 62, H = 42;
			std::vector<float> Up;
			float Low = 0, High = 1;
			explicit Heights(int Map) : Up(size_t(W*H))
			{
				Shape S; S.Lay(Map);
				const auto From = [&S](Point P) { float D = 1e6f; for (const Trail& R : S.Roads) D = std::min(D, R.From(P)); return D; };
				Low = 1e9f; High = -1e9f;
				for (int I = 0; I < W*H; ++I)
				{
					const Point P{ float(I%W*Cell), float(I/W*Cell) };
					const float Z = Inland(Map,P) > -60 ? S.Land(P) : 0;
					Up[size_t(I)] = Z;
					if (Inland(Map,P) >= 48 && P.Y >= 177 && P.Y <= 914 && From(P) >= 76) { Low = std::min(Low,Z); High = std::max(High,Z); }
				}
				if (High < Low + 1) High = Low + 1;
			}
			float At(Point P) const
			{
				const float X = std::clamp(P.X/Cell, 0.f, W-1.001f), Y = std::clamp(P.Y/Cell, 0.f, H-1.001f);
				const int I = int(X), J = int(Y); const float U = X-float(I), V = Y-float(J);
				const auto Z = [&](int A, int B) { return Up[size_t(B*W+A)]; };
				return (Z(I,J)*(1-U) + Z(I+1,J)*U)*(1-V) + (Z(I,J+1)*(1-U) + Z(I+1,J+1)*U)*V;
			}
		};
		const Heights& HeightsOf(int Map)
		{
			static std::array<std::unique_ptr<Heights>, Maps> All;
			static std::array<std::once_flag, Maps> Once;
			const size_t I = size_t(std::clamp(Map, 0, Maps-1));
			std::call_once(Once[I], [&] { All[I] = std::make_unique<Heights>(int(I)); });
			return *All[I];
		}
	}
	using namespace TideQuirksLocal;

	const Custom& CustomOf(int Map)
	{
		static const Custom Nobody;
		static const std::vector<Custom> All = [] { std::vector<Custom> L; for (int S = 0; S < FarMaps; ++S) L.push_back(FarCustom(S)); return L; }();
		const int Slot = Map - FarFirst;
		return Slot >= 0 && Slot < FarMaps ? All[size_t(Slot)] : Nobody;
	}
	float HeightAt(int Map, Point P) { return HeightsOf(Map).At(P); }
	std::vector<Point> Stations(int Map, Point P)
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Turntable || Distance(P,C.Where[0].At) > C.Where[0].Radius) return { P };
		return { P, Round(P,C.Where[0].At,Quarter), Round(P,C.Where[0].At,Quarter*2), Round(P,C.Where[0].At,Quarter*3) };
	}

	float Match::View(Point P) const
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Lookout) return 1;
		const Heights& H = HeightsOf(Map);
		const float G = C.Less + (C.Much-C.Less)*std::clamp((H.At(P)-H.Low)/(H.High-H.Low), 0.f, 1.f);
		// In the clouds nobody up there sees more than the ones at the bottom.
		return Act.On() && Events[Map].What == Happens::LowCloud ? std::min(G, C.Less) : G;
	}
	float Match::Worth(int Way, float Along) const
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Gold) return 1;
		if (Act.On() && Events[Map].What == Happens::HappyHour) return C.Much;
		return Along >= Roads[size_t(Way)].Length*C.From ? C.Much : C.Less;
	}
	bool Match::Plugged(Point P) const
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Cord) return true;
		for (const Pool& S : C.Where) if (Distance(P,S.At) <= S.Radius) return true;
		for (const auto& T : Towers) if (T.Star < 0 && Distance(P,T.Pos) <= CableLong) return true;
		return false;
	}
	std::vector<int> Match::Cables(std::vector<int>* Links) const
	{
		// From the sockets outwards, always the shortest cable first. Whoever has lost its chain takes power from nowhere, and still works.
		const Custom& C = CustomOf(Map);
		std::vector<int> From(Towers.size(), -1000), Many(Towers.size(), 1000);
		if (C.What == Quirk::Cord)
		{
			for (;;)
			{
				int Best = -1, By = -1000; float Near = 1e9f;
				for (size_t I = 0; I < Towers.size(); ++I)
				{
					if (Towers[I].Star >= 0 || From[I] != -1000) continue;
					for (size_t S = 0; S < C.Where.size(); ++S) if (const float D = Distance(Towers[I].Pos,C.Where[S].At); D <= C.Where[S].Radius+1 && D*.7f < Near) { Near = D*.7f; Best = int(I); By = -1-int(S); }
					for (size_t J = 0; J < Towers.size(); ++J) if (Towers[J].Star < 0 && From[J] != -1000) if (const float D = Distance(Towers[I].Pos,Towers[J].Pos); D <= CableLong+1 && D < Near) { Near = D; Best = int(I); By = int(J); }
				}
				if (Best < 0) break;
				From[size_t(Best)] = By; Many[size_t(Best)] = By < 0 ? 1 : Many[size_t(By)]+1;
			}
		}
		if (Links) *Links = std::move(Many);
		return From;
	}
	Site Match::OddGround(Point P) const
	{
		const Custom& C = CustomOf(Map);
		switch (C.What)
		{
		case Quirk::Turntable: return std::abs(Distance(P,C.Where[0].At) - C.Where[0].Radius) < Rim ? Site::Occupied : Site::Clear;
		case Quirk::Cord:
			for (const Pool& S : C.Where) if (Distance(P,S.At) < SocketRoom) return Site::Occupied;
			return Plugged(P) ? Site::Clear : Site::Loose;
		default: return Site::Clear;
		}
	}
	/** Every step, between waves too. */
	void Match::OddStep(float Dt)
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Turntable || Odd.Owes <= 0) return;
		const Point Mid = C.Where[0].At; const float R = C.Where[0].Radius;
		const bool bRide = Act.On() && Events[Map].What == Happens::FreeRide;
		// It starts and stops softly, and a ride takes as long as the event.
		const float Want = bRide ? Full / (Events[Map].Lasts-1) : std::clamp(Odd.Owes*2.4f, .2f, 1.5f);
		Odd.Pace += std::clamp(Want-Odd.Pace, -3*Dt, 1.2f*Dt);
		const float By = std::min(Odd.Owes, std::max(.05f,Odd.Pace)*Dt);
		Odd.Owes -= By; Odd.Angle += By;
		if (Odd.Owes < 1e-4f) { Odd.Owes = 0; Odd.Pace = 0; }
		if (Odd.Angle > Full) Odd.Angle -= Full;
		bool bCar = false;
		for (auto& T : Towers)
		{
			if (Distance(T.Pos,Mid) >= (T.Star >= 0 ? R-20 : R)) continue;
			if (T.Star < 0) { T.Pos = Round(T.Pos,Mid,By); continue; }
			bCar = true;
			if (T.bDrives) continue;
			T.Pos = Round(T.Pos,Mid,By); T.Heading += By; T.Course += By; T.Goto = T.Pos;
		}
		for (Parcel& X : Parcels) if (Distance(X.Pos,Mid) < R) X.Pos = Round(X.Pos,Mid,By);
		if (Gnome.Is == Angler::Sitting && Distance(Gnome.Pos,Mid) < R) Gnome.Pos = Round(Gnome.Pos,Mid,By);
		// A way across it is only good until the towers have moved.
		Odd.Again -= Dt;
		if (const int H = Hired(); H >= 0 && Towers[size_t(H)].bDrives && (Odd.Again <= 0 || Odd.Owes <= 0))
		{
			Odd.Again = 1;
			const Point To = Towers[size_t(H)].Goto;
			const auto& Turns = Towers[size_t(H)].Turns;
			bool bOver = bCar || Distance(To,Mid) < R+40;
			for (const Point& P : Turns) bOver = bOver || Distance(P,Mid) < R+60;
			if (bOver && !Go(To)) { Towers[size_t(H)].bDrives = false; Towers[size_t(H)].Turns.clear(); }
		}
	}
	/** After every wave. */
	void Match::OddEvening()
	{
		if (CustomOf(Map).What == Quirk::Turntable) Odd.Owes += Quarter;
	}
	bool Match::OddEvent(const Event& E)
	{
		const bool bNew = Odd.Seen != Act.Number;
		switch (E.What)
		{
		case Happens::FreeRide: if (bNew) Odd.Owes += Full; break;
		case Happens::PowerCut:
			if (bNew)
			{
				std::vector<int> Links; Cables(&Links);
				for (size_t I = 0; I < Towers.size(); ++I) if (Towers[I].Star < 0 && !Towers[I].Steady && Links[I] > SafeLinks) Towers[I].Asleep = std::max(Towers[I].Asleep, E.Lasts);
			}
			break;
		case Happens::HappyHour: case Happens::LowCloud: break;
		default: return false;
		}
		Odd.Seen = Act.Number;
		return true;
	}
}
