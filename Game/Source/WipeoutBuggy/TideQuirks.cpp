// The rules some islands have of their own. See TideQuirks.h; which island has which is in TideFarIslands.cpp.
#include "TideQuirks.h"
#include "TideDefense.h"
#include "TideFarIslands.h"
#include "TideMaker.h"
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
		constexpr float Quarter = 1.5707963f, Circle = Quarter * 4;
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
			if (Map == Homemade)
			{
				// A drawn island has other hills every time.
				static std::unique_ptr<Heights> Own; static int Of = -1; static std::mutex Door;
				std::lock_guard<std::mutex> Sync(Door);
				if (!Own || Of != Grounds) { Own = std::make_unique<Heights>(Map); Of = Grounds; }
				return *Own;
			}
			const size_t I = size_t(std::clamp(Map, 0, Maps-1));
			std::call_once(Once[I], [&] { All[I] = std::make_unique<Heights>(int(I)); });
			return *All[I];
		}
	}
	using namespace TideQuirksLocal;

	Custom& DrawnCustom() { static Custom Own; return Own; }
	const Custom& CustomOf(int Map)
	{
		if (Map == Homemade) return DrawnCustom();
		static const Custom Nobody;
		static const std::vector<Custom> All = [] { std::vector<Custom> L; for (int S = 0; S < FarMaps; ++S) L.push_back(FarCustom(S)); return L; }();
		const int Slot = Map - FarFirst;
		return Slot >= 0 && Slot < FarMaps ? All[size_t(Slot)] : Nobody;
	}
	bool Hedged(int Map, Point A, Point B)
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Maze) return false;
		const auto Near = [](Point P, Point Q, Point S)
		{
			const Point D = S - Q, V = P - Q; const float T = std::clamp((D.X*V.X + D.Y*V.Y) / std::max(1.f, D.X*D.X + D.Y*D.Y), 0.f, 1.f);
			return Distance(P, Q + D*T);
		};
		const auto Turn = [](Point P, Point Q, Point S) { return (Q.X-P.X)*(S.Y-P.Y) - (Q.Y-P.Y)*(S.X-P.X); };
		for (size_t I = 0; I + 1 < C.Where.size(); I += 2)
		{
			const Point P = C.Where[I].At, Q = C.Where[I+1].At; const float R = C.Where[I].Radius;
			if ((Turn(A,B,P) > 0) != (Turn(A,B,Q) > 0) && (Turn(P,Q,A) > 0) != (Turn(P,Q,B) > 0)) return true;
			if (Near(P,A,B) < R || Near(Q,A,B) < R) return true;
		}
		return false;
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
	bool Match::Lit(Point P) const
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Beam || !Odd.bLit) return false;
		const Point D = P - C.Where[0].At; const float X = std::cos(Odd.Ray), Y = std::sin(Odd.Ray);
		return D.X*X + D.Y*Y > 0 && std::abs(D.X*Y - D.Y*X) < BeamWide * (Act.On() ? 2.2f : 1.f);
	}
	bool Match::Hidden(Point From, Point To) const { return CustomOf(Map).What == Quirk::Maze && !Act.On() && Hedged(Map, From, To); }
	int Match::Bargain(int Number) const
	{
		// Through all of them in turn, and never a neighbour of the last one.
		return CustomOf(Map).What == Quirk::Sale ? (std::max(Number,0)*4 + 3) % Kinds : -1;
	}
	bool Match::Halved(int Type) const
	{
		if (CustomOf(Map).What != Quirk::Sale) return false;
		return Act.On() || Bargain(Wave + (State == Phase::Ready ? 1 : 0)) == Type;
	}
	bool Match::Afloat(Point P) const
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Floes) return false;
		for (size_t I = size_t(Odd.Broken); I < C.Where.size(); ++I) if (Distance(P,C.Where[I].At) <= C.Where[I].Radius-40) return true;
		return false;
	}
	int Match::Breaks(int Number) const
	{
		const Custom& C = CustomOf(Map);
		if (C.What != Quirk::Floes || Number < FloeFirst || (Number-FloeFirst)%FloeEvery) return -1;
		const int I = (Number-FloeFirst)/FloeEvery;
		return I >= Odd.Broken && I < int(C.Where.size()) ? I : -1;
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
	float Match::ForkAt() const
	{
		if (CustomOf(Map).What != Quirk::Fork) return 0;
		// As far as both roads are one and the same. They never change, so it's worked out once.
		static const float At = [this]
		{
			const Trail &A = Roads[0], &B = Roads[1]; size_t I = 1;
			while (I < A.Nodes.size() && I < B.Nodes.size() && Distance(A.Nodes[I],B.Nodes[I]) < .5f) ++I;
			return A.Lengths[I-1];
		}();
		return At;
	}
	int Match::Tanks() const { return CustomOf(Map).What == Quirk::Fork ? 2 : 1; }
	int Match::Thirsty() const
	{
		if (Act.On() && Events[Map].What == Happens::Lemonade) return Act.Road;
		return Odd.Tilt > .5f ? 0 : Odd.Tilt < -.5f ? 1 : -1;
	}
	float Match::Filled(int Way) const
	{
		const float All = float(Life) / float(std::max(Full,1));
		if (CustomOf(Map).What != Quirk::Fork) return All;
		return std::clamp(All + (Way ? -Odd.Tilt : Odd.Tilt) / float(std::max(Full,1)), 0.f, 1.f);
	}
	void Match::Spill(int Way, int Takes)
	{
		if (Tune.Invincible) return;
		Life = std::max(0,Life-Takes);
		if (CustomOf(Map).What != Quirk::Fork) return;
		// What one tank no longer has comes out of the other.
		Odd.Tilt = std::clamp(Odd.Tilt + float(Way ? Takes : -Takes), -float(Life), float(Life)); Odd.Had = Life;
	}
	Site Match::OddGround(Point P) const
	{
		const Custom& C = CustomOf(Map);
		if (Odd.bTrust) return Site::Clear;
		switch (C.What)
		{
		case Quirk::Turntable: return std::abs(Distance(P,C.Where[0].At) - C.Where[0].Radius) < Rim ? Site::Occupied : Site::Clear;
		case Quirk::Junk:
			for (size_t I = 0; I < C.Where.size(); ++I) if (!(Odd.Tidy >> I & 1) && Distance(P,C.Where[I].At) < C.Where[I].Radius+30) return Site::Junk;
			return Site::Clear;
		case Quirk::Beam: return Distance(P,C.Where[0].At) < C.Where[0].Radius ? Site::Occupied : Site::Clear;
		case Quirk::Maze:
			for (size_t I = 0; I + 1 < C.Where.size(); I += 2)
			{
				const Point A = C.Where[I].At, D = C.Where[I+1].At - A, V = P - A;
				if (Distance(P, A + D*std::clamp((D.X*V.X + D.Y*V.Y) / std::max(1.f, D.X*D.X + D.Y*D.Y), 0.f, 1.f)) < C.Where[I].Radius + 34) return Site::Occupied;
			}
			return Site::Clear;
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
		if (C.What == Quirk::Junk && State == Phase::Running)
		{
			// One heap at a time, the nearest. It takes a wave, because nobody tidies up while nothing else is going on.
			int Best = -1; float Near = TidyNear;
			for (const Structure& Car : Towers) if (Car.Star >= 0) for (size_t I = 0; I < C.Where.size(); ++I) if (!(Odd.Tidy >> I & 1)) if (const float D = Distance(Car.Pos,C.Where[I].At); D < Near) { Near = D; Best = int(I); }
			if (Best < 0) return;
			Odd.Work[Best] += Dt/TidyTakes;
			if (Odd.Work[Best] >= 1) { Odd.Work[Best] = 1; Odd.Tidy |= 1u << Best; Coins += int(TidyPays*Pay()); }
			return;
		}
		if (C.What == Quirk::Fork)
		{
			// New water always goes into the emptier tank first.
			if (Life > Odd.Had) Odd.Tilt = Odd.Tilt > 0 ? std::max(0.f, Odd.Tilt - float(Life-Odd.Had)) : std::min(0.f, Odd.Tilt + float(Life-Odd.Had));
			Odd.Had = Life;
			const float At = ForkAt();
			for (Unit& U : Pack)
			{
				if (U.Along < At) { U.Way = 0; U.bTurned = false; continue; }
				if (U.bTurned || U.Away()) continue;
				U.bTurned = true; U.Way = Thirsty();
				if (U.Way < 0) { U.Way = Odd.Next; Odd.Next ^= 1; }
			}
			return;
		}
		if (C.What == Quirk::Beam)
		{
			// It looks at whoever is nearest to the tank, and turns there as fast as a lighthouse can.
			const Unit* First = nullptr; float Left = 1e9f;
			for (const Unit& U : Pack) if (!U.Away()) if (const float L = Roads[size_t(U.Way)].Length - U.Along; L < Left) { Left = L; First = &U; }
			Odd.bLit = First != nullptr;
			if (!First) return;
			const Point D = First->Pos - C.Where[0].At;
			Odd.Ray += std::clamp(float(std::remainder(std::atan2(D.Y,D.X) - Odd.Ray, Circle)), -1.6f*Dt, 1.6f*Dt);
			for (auto& T : Towers) if (T.Star < 0 && Lit(T.Pos)) T.Hurry = std::max(T.Hurry, .12f);
			return;
		}
		if (C.What != Quirk::Turntable || Odd.Owes <= 0) return;
		const Point Mid = C.Where[0].At; const float R = C.Where[0].Radius;
		const bool bRide = Act.On() && Events[Map].What == Happens::FreeRide;
		// It starts and stops softly, and a ride takes as long as the event.
		const float Want = bRide ? Circle / (Events[Map].Lasts-1) : std::clamp(Odd.Owes*2.4f, .2f, 1.5f);
		Odd.Pace += std::clamp(Want-Odd.Pace, -3*Dt, 1.2f*Dt);
		const float By = std::min(Odd.Owes, std::max(.05f,Odd.Pace)*Dt);
		Odd.Owes -= By; Odd.Angle += By;
		const bool bStops = Odd.Owes < 1e-4f;
		if (bStops) { Odd.Owes = 0; Odd.Pace = 0; }
		if (Odd.Angle > Circle) Odd.Angle -= Circle;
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
		if (bStops) Support(); // everybody has other neighbours now
		// A way across it is only good until the towers have moved.
		Odd.Again -= Dt;
		if (Odd.Again > 0 && Odd.Owes > 0) return;
		bool bAsked = false;
		for (int Seat = 0; Seat < Seats; ++Seat) if (const int H = Hired(Seat); H >= 0 && Towers[size_t(H)].bDrives)
		{
			bAsked = true;
			const Point To = Towers[size_t(H)].Goto;
			const auto& Turns = Towers[size_t(H)].Turns;
			bool bOver = bCar || Distance(To,Mid) < R+40;
			for (const Point& P : Turns) bOver = bOver || Distance(P,Mid) < R+60;
			if (bOver && !Go(To,Seat)) { Towers[size_t(H)].bDrives = false; Towers[size_t(H)].Turns.clear(); }
		}
		if (bAsked) Odd.Again = 1;
	}
	/** After every wave. */
	void Match::OddEvening()
	{
		const Custom& C = CustomOf(Map);
		if (C.What == Quirk::Turntable) Odd.Owes += Quarter;
		Odd.bLit = false;
		if (const int I = Breaks(Wave); I >= 0)
		{
			// Whoever stood on it is paid back to the last XP.
			Odd.Broken = I+1;
			for (size_t T = Towers.size(); T-- > 0;)
			{
				if (Distance(Towers[T].Pos,C.Where[size_t(I)].At) > C.Where[size_t(I)].Radius) continue;
				if (Structure& Car = Towers[T]; Car.Star >= 0) { Car.Pos = Car.Goto = Door(); Car.bDrives = false; Car.Turns.clear(); continue; } // a car can't swim
				Coins += Towers[T].Paid;
				const unsigned Id = Towers[T].Id;
				Things.erase(std::remove_if(Things.begin(), Things.end(), [Id](const Thing& X) { return X.Owner == Id; }), Things.end());
				Towers.erase(Towers.begin()+std::ptrdiff_t(T));
			}
			// The gnome can swim, and waits in your hand again.
			if (Gnome.Is == Angler::Sitting && Distance(Gnome.Pos,C.Where[size_t(I)].At) <= C.Where[size_t(I)].Radius) { Gnome = Angler(); Gnome.Is = Angler::InHand; }
			Support();
		}
	}
	bool Match::OddEvent(const Event& E)
	{
		const bool bNew = Odd.Seen != Act.Number;
		switch (E.What)
		{
		case Happens::FreeRide: if (bNew) Odd.Owes += Circle; break;
		case Happens::PowerCut:
			if (bNew)
			{
				std::vector<int> Links; Cables(&Links);
				for (size_t I = 0; I < Towers.size(); ++I) if (Towers[I].Star < 0 && !Towers[I].Steady && Links[I] > SafeLinks) Towers[I].Asleep = std::max(Towers[I].Asleep, E.Lasts);
			}
			break;
		case Happens::FleaMarket:
			// Everybody has to look at every stall, once.
			for (unsigned S = 0; S < 3; ++S) for (Unit& U : Pack)
			{
				if (U.Boss() || U.Away() || U.Is(Flies) || std::abs(U.Along - Roads[size_t(U.Way)].Length*Stalls[S]) > 26) continue;
				const unsigned Key = (S+1) << 29 ^ U.Id;
				if (std::find(Act.Done.begin(), Act.Done.end(), Key) != Act.Done.end()) continue;
				Act.Done.push_back(Key); Hold(U, 1.3f);
			}
			break;
		case Happens::BlackIce:
			// They slide along, and whoever gets slowed down falls on their nose.
			for (Unit& U : Pack)
			{
				if (U.Boss() || U.Away() || U.Is(Flies) || U.Slow <= 0 || std::find(Act.Done.begin(), Act.Done.end(), U.Id) != Act.Done.end()) continue;
				Act.Done.push_back(U.Id); Hold(U, 1.6f);
			}
			break;
		case Happens::Lemonade: case Happens::FullBeam: case Happens::Closing: case Happens::Saucer:
		case Happens::HappyHour: case Happens::LowCloud: break;
		default: return false;
		}
		Odd.Seen = Act.Number;
		return true;
	}
}
