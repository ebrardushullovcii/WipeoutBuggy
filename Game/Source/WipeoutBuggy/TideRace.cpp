// The rules of the races between the waves: when there is one, the clock, the medals and what they bring.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Spoil Loot[int(Spoils::Count)] = {
		{ "High tide","Fills part of the Backwash. Gold fills a third of it" },
		{ "Prize money","Pays XP right away" },
		{ "Toll gates","The gates stay up for the next wave and zap whoever walks through" },
		{ "Cheering towers","Every tower works faster when the next wave starts" },
		{ "Full tank","In the next wave the boost never runs out and the car hits harder" } };

	Wheels OwnWheels() { return { WheelFast*1.1f,340,700,700 }; }
	Wheels RealWheels(float TopSpeed) { return { TopSpeed*100/12,105,70,95 }; }

	float Lap(const std::vector<Point>& Line, const Wheels& Car)
	{
		const size_t N = Line.size();
		if (N < 3) return 0;
		// As fast as each bend allows, then no faster than the car gets there and can still brake for the next one.
		std::vector<float> V(N,Car.Top);
		for (size_t I = 3; I+3 < N; ++I)
		{
			const Point A = Line[I]-Line[I-3], B = Line[I+3]-Line[I];
			float Off = std::atan2(B.Y,B.X)-std::atan2(A.Y,A.X);
			while (Off > 3.14159f) Off -= 6.28318f;
			while (Off < -3.14159f) Off += 6.28318f;
			const float Curve = std::abs(Off)/std::max(Distance(Line[I+3],Line[I-3])*.5f,1.f);
			V[I] = std::min(Car.Top,std::sqrt(Car.Grip/std::max(Curve,1.e-5f)));
		}
		V[0] = 0;
		float Time = 0;
		for (size_t I = N-1; I-- > 1;) V[I] = std::min(V[I],std::sqrt(V[I+1]*V[I+1] + 2*Car.Stop*Distance(Line[I],Line[I+1])));
		for (size_t I = 1; I < N; ++I)
		{
			const float D = Distance(Line[I],Line[I-1]);
			V[I] = std::min(V[I],std::sqrt(V[I-1]*V[I-1] + 2*Car.Push*D));
			Time += 2*D/std::max(V[I]+V[I-1],1.f);
		}
		return Time;
	}

	void Pilot::Look(const Course& C, int Next, Point Pos, float Heading, float Pace, const Wheels& Car, float Dt)
	{
		const auto& L = C.Line;
		if (L.size() < 2) return;
		// It never looks for the line far away from where it was, because some courses cross themselves.
		float Near = 1.e9f; size_t Is = At;
		for (size_t I = At; I < std::min(At+14,L.size()); ++I) if (const float D = Distance(L[I],Pos); D < Near) { Near = D; Is = I; }
		At = Is;
		const auto Ahead = [&](float Far) { size_t I = At; for (float D = 0; I+1 < L.size() && D < Far; ++I) D += Distance(L[I],L[I+1]); return I; };
		const auto Off = [&](Point P) { float D = std::atan2(P.Y-Pos.Y,P.X-Pos.X)-Heading; while (D > 3.14159f) D -= 6.28318f; while (D < -3.14159f) D += 6.28318f; return D; };
		const float Fast = std::abs(Pace);
		const size_t Gates = C.Gates.size(), Which = size_t(std::clamp(Next,0,int(Gates)-1));
		const Gate& G = C.Gates[Which];
		const size_t Door = size_t(C.Doors[Which]);
		if (At > Door) At = Door; // missed it, so back to it
		const Point Gap = G.At-Pos;
		const float Left = std::sqrt(Gap.X*Gap.X+Gap.Y*Gap.Y), Past = -(Gap.X*G.Ahead().X+Gap.Y*G.Ahead().Y);
		bLost = (At == Door && Past > 50 && Left < 260) || Near > 190; // drove past it, or rolled down a hill
		size_t To = Ahead(40 + Fast*.2f);
		Point Aim = L[To];
		// Through the middle of the next gate before it thinks of what comes behind it.
		if (To >= Door) { const Point Out = Door+2 < L.size() ? L[Door+2]-L[Door] : G.Ahead()*40; Aim = Left > 60 ? G.At : G.At+Out*1.f; }
		const float Side = Off(Aim);
		Turn = std::clamp(Side*3.2f,-1.f,1.f);
		// Slow enough for the sharpest bend it could still brake for.
		float Most = Car.Top*2;
		for (size_t I = At+3; I+3 < L.size() && Distance(L[I],Pos) < Fast*Fast/(2*Car.Stop)+80 && I < At+40; ++I)
		{
			const Point A = L[I]-L[I-3], B = L[I+3]-L[I];
			float Bend = std::atan2(B.Y,B.X)-std::atan2(A.Y,A.X);
			while (Bend > 3.14159f) Bend -= 6.28318f;
			while (Bend < -3.14159f) Bend += 6.28318f;
			const float Curve = std::abs(Bend)/std::max(Distance(L[I+3],L[I-3])*.5f,1.f), V = std::sqrt(Car.Grip/std::max(Curve,1.e-5f));
			Most = std::min(Most,std::sqrt(V*V + 2*Car.Stop*std::max(0.f,Distance(L[I],Pos)-20)));
		}
		// And slow enough to still get round to where it looks.
		if (const float Bow = std::abs(std::sin(Side)); Bow > .08f) Most = std::min(Most,std::max(Car.Top*.22f,std::sqrt(Car.Grip*(To >= Door ? std::max(Left,60.f) : Distance(Aim,Pos))/(2*Bow))));
		if (Left < 130 && std::abs(Side) > .45f) Most = std::min(Most,Car.Top*.24f);
		if (Left < 95 && std::abs(Side) > .8f) Turn = 0; // away first, or it goes round and round the gate
		if (std::abs(Side) > .8f) Most = std::min(Most,Car.Top*.35f);
		Gas = Fast < Most*.96f ? 1.f : Fast > Most*1.12f ? -1.f : .2f;
		bBoost = std::abs(Side) < .16f && Most > Car.Top*1.3f;
		// Against a tower it backs off and tries again.
		if (Stuck < 0) { if ((Stuck += Dt) >= 0) { Stuck = 0; Here = Pos; } }
		else if (Distance(Here,Pos) > 16) { Here = Pos; Stuck = 0; }
		else if ((Stuck += Dt) > 1.1f) Stuck = -.9f;
		if (Stuck < 0) { Gas = -1; Turn = -Turn; bBoost = false; }
	}

	bool Match::Races() const { return !Rule().Pure && !Rule().Nonstop && Hired() >= 0 && Tune.Races > 0; }
	void Match::Kindle(bool bNow)
	{
		// After every third wave, and never after the last one. What's on this week goes without, so that everybody plays the same. The prizes come from luck of their own, so nothing else in the game changes with them.
		Race = Derby();
		if (State != Phase::Ready || Hired() < 0 || (!bNow && (Fair.On() || !Races() || Wave < 1 || Wave%Tune.Races != 0))) return;
		if (CoursesOn(Map).empty()) return;
		Race.Now = Derby::Stage::Offered; Race.Left = Derby::Tries;
		unsigned D = Luck*2654435761u + unsigned(Wave)*40503u;
		int All[int(Spoils::Count)], N = 0;
		for (int I = 0; I < int(Spoils::Count); ++I) if (Spoils(I) != Spoils::Purse || Pay() > 0) All[N++] = I;
		for (int K = 0; K < CoursesEach; ++K)
		{
			D = D*1664525u + 1013904223u;
			const int I = K + int((D >> 8)%unsigned(N-K));
			std::swap(All[K],All[I]); Race.Prize[K] = Spoils(All[K]);
		}
	}
	bool Match::LineUp(int Which, const Wheels* Car)
	{
		const auto& All = CoursesOn(Map);
		const int H = Hired();
		if (State != Phase::Ready || H < 0 || !Race.Waits() || Which < 0 || Which >= int(All.size())) return false;
		// One course a break: a better medal on it counts, a second prize doesn't.
		if (Race.Best != Medal::None && Which != Race.Which) return false;
		if (Which != Race.Which) { Race.Ghost.clear(); Race.Quickest = 0; }
		Race.Which = Which; Race.Track = All[size_t(Which)];
		// Round the towers that stand there today. On grass they make the bends. The real car is a third as wide as the one on the board.
		const float Gap = Car ? 52.f : DriveWide+21;
		const Terrain& Ground = TerrainOn(Map);
		std::vector<char> Shut(size_t(Terrain::W*Terrain::H),0);
		bool bAny = false;
		for (const auto& T : Towers) if (T.Star < 0) for (int I = 0; I < Terrain::W*Terrain::H; ++I) if (Distance(Terrain::Mid(I),T.Pos) < Gap) { Shut[size_t(I)] = 1; bAny = true; }
		Course& C = Race.Track;
		if (bAny)
		{
			bool bHit = false;
			for (const Point& P : C.Line) bHit |= Shut[size_t(Terrain::Of(P))] != 0;
			if (bHit && !Draw(C,Ground,&Shut)) return false;
		}
		const float Good = Lap(C.Line,Car ? *Car : OwnWheels());
		for (int I = 0; I < 3; ++I) Race.Par[I] = Good*Derby::Pars[I]*Tune.Parole;
		if (Race.Now == Derby::Stage::Offered) Race.Home = Towers[size_t(H)].bDrives ? Towers[size_t(H)].Goto : Towers[size_t(H)].Pos;
		--Race.Left;
		Race.Now = Derby::Stage::Ready; Race.Clock = -Derby::Counts; Race.Next = 1;
		Race.Splits.assign(1,0.f); Race.Took = 0; Race.Last = Medal::None; Race.Brought = 0;
		Structure& T = Towers[size_t(H)];
		const Point Way = C.Line.size() > 3 ? C.Line[3]-C.Line[0] : C.Gates.front().Ahead();
		T.Pos = T.Goto = Race.Was = C.Gates.front().At - C.Gates.front().Ahead()*26;
		T.Heading = T.Course = std::atan2(Way.Y,Way.X); T.Pace = 0; T.Fuel = 1; T.bDrives = false; T.Turns.clear();
		return true;
	}
	void Match::Tow(Point At, float Heading, float Pace)
	{
		const int H = Hired();
		if (H < 0 || !std::isfinite(At.X+At.Y+Heading+Pace)) return;
		Structure& T = Towers[size_t(H)];
		T.Pos = T.Goto = At; T.Heading = T.Course = Heading; T.Pace = Pace; T.bDrives = false;
	}
	void Match::GoHome()
	{
		// The best spot on the island was worth some thought, so a race doesn't cost it.
		Park();
		if (const int H = Hired(); H >= 0 && !Go(Race.Home)) Towers[size_t(H)].Pos = Towers[size_t(H)].Goto = Race.Home;
	}
	void Match::Quit()
	{
		if (!Race.Driving()) return;
		Race.Now = Derby::Stage::Over; Race.Took = 0; Race.Last = Medal::None; Race.bTowed = false;
		GoHome();
	}
	void Match::Clock(float Dt)
	{
		const int H = Hired();
		if (H < 0) { Race.Now = Derby::Stage::Off; return; }
		Structure& T = Towers[size_t(H)];
		const Point From = Race.Was;
		Race.Was = T.Pos;
		const float Before = Race.Clock;
		Race.Clock += Dt;
		if (Race.Now == Derby::Stage::Ready) { if (Race.Clock >= 0) { Race.Now = Derby::Stage::Racing; EffectAt(Cue::Horn,T.Pos,T.Pos,0,.5f); } return; }
		const auto& G = Race.Track.Gates;
		if (const float Share = G[size_t(Race.Next)].Crossed(From,T.Pos); Share >= 0)
		{
			// To the hundredth, and not only to the step.
			const float At = Before + Share*Dt;
			Race.Splits.push_back(At);
			if (++Race.Next >= int(G.size())) { Finish(At); return; }
			EffectAt(Cue::Opened,G[size_t(Race.Next-1)].At,G[size_t(Race.Next-1)].At,-1,.5f);
		}
		if (Race.Clock > Race.Par[2]*Derby::Late) Finish(0);
	}
	void Match::Finish(float Took)
	{
		Race.Now = Derby::Stage::Over; Race.Took = Took; Race.bTowed = false;
		const Medal M = Took <= 0 ? Medal::None : Took <= Race.Par[0] ? Medal::Gold : Took <= Race.Par[1] ? Medal::Silver : Took <= Race.Par[2] ? Medal::Bronze : Medal::None;
		Race.Last = M;
		if (Took > 0 && (Race.Quickest <= 0 || Took < Race.Quickest)) { Race.Quickest = Took; Race.Ghost = Race.Splits; }
		if (M > Race.Best)
		{
			// Only what a better medal adds.
			const Spoils P = Race.Prize[Race.Which];
			const int Is = int(M), Had = int(Race.Best);
			if (P == Spoils::Sea) { const int Was = Charge; Charge = std::min(std::max(SeaAt(),Charge),Charge + SeaAt()*(Is-Had)/9); Race.Brought = Charge-Was; }
			else if (P == Spoils::Purse) { Race.Brought = int(float(Is-Had)*(6 + .6f*float(Wave))*Pay()); Coins += Race.Brought; Book.Richest = std::max(Book.Richest,Coins); }
			else { Race.Power = P; Race.Much = Is; }
			Race.Best = M;
			EffectAt(Cue::Merge,Race.Was,Race.Was,Kinds,.8f);
		}
		if (Race.Best == Medal::Gold) Race.Left = 0;
		GoHome();
	}
	void Match::Spend()
	{
		// The wave has begun, so nobody races any more, and what was won for it starts to work.
		Race.Now = Derby::Stage::Off; Race.Left = 0; Race.bTowed = false; Race.Shocked.clear();
		Hoop = Cheer(); Hoop.Dice = Luck*2246822519u + unsigned(Wave)*3266489917u + 1;
		if (Race.Power == Spoils::Wheels) if (const int H = Hired(); H >= 0) Towers[size_t(H)].Fuel = 1;
	}
	void Match::Toll()
	{
		if (Race.Power == Spoils::Hurry)
		{
			// Once the first of them are on the island, or nobody would be there to shoot at.
			for (const Unit& U : Pack) if (U.Ashore && U.Along > Shoreline+120)
			{
				for (auto& T : Towers) if (T.Star < 0) { T.Hurry = std::max(T.Hurry,2.f+3.f*float(Race.Much)); EffectAt(Cue::Build,T.Pos,T.Pos,T.Type,.5f); }
				Race.Power = Spoils::Count;
				break;
			}
			return;
		}
		const auto& G = Race.Track.Gates;
		for (size_t I = 0; I < Pack.size() && I < Start.size(); ++I)
		{
			Unit& U = Pack[I];
			if (!U.Ashore || U.Health <= 0 || U.Under > 0) continue;
			for (size_t K = 0; K < G.size(); ++K) if (G[K].Way == U.Way && Start[I] < G[K].Along && U.Along >= G[K].Along)
			{
				const std::pair<unsigned,int> Is{ U.Id,int(K) };
				if (std::find(Race.Shocked.begin(),Race.Shocked.end(),Is) != Race.Shocked.end()) continue; // once for each
				Race.Shocked.push_back(Is);
				U.Shown = std::max(U.Shown,2.f); U.Floats = false;
				Hurt(nullptr,U,Shock,(4.f + 1.2f*float(Wave))*float(Race.Much)*Tune.Damage,true);
				EffectAt(Cue::Ram,U.Pos,U.Pos,U.Type,.2f,.5f);
			}
		}
	}
	void Match::Root(float Dt)
	{
		const int H = Hired();
		if (H < 0 || Tune.Rings <= 0) { Hoop.Left = 0; return; }
		const Point Car = Towers[size_t(H)].Pos;
		if (Hoop.Lit())
		{
			if (Distance(Car,Hoop.Pos) <= Cheer::Wide)
			{
				++Hoop.Row; Hoop.Left = 0; Hoop.Wait = Cheer::Soon/Tune.Rings;
				Towers[size_t(H)].Fuel = std::min(1.f,Towers[size_t(H)].Fuel + .4f);
				const float For = Cheer::Lasts(Hoop.Row);
				for (auto& T : Towers) if (T.Star < 0 && Distance(T.Pos,Hoop.Pos) <= Cheer::Reach) T.Hurry = std::max(T.Hurry,For);
				EffectAt(Cue::Cheered,Hoop.Pos,Hoop.Pos,Hoop.Row,.7f,For);
			}
			else if ((Hoop.Left -= Dt) <= 0) { Hoop.Left = 0; Hoop.Row = 0; Hoop.Wait = Cheer::Later/Tune.Rings; }
			return;
		}
		if ((Hoop.Wait -= Dt) > 0) return;
		// On the road, not where the car stands already, and the more towers hear it, the better.
		const auto Roll = [this] { return (Hoop.Dice = Hoop.Dice*1664525u + 1013904223u) >> 8; };
		int Most = 0;
		for (int Try = 0; Try < 12; ++Try)
		{
			const Trail& R = Roads[Roll()%Roads.size()];
			const float Room = R.Length-Shoreline-340;
			if (Room <= 0) continue;
			const Point P = R.At(Shoreline+160+Room*float(Roll()%1000)*.001f);
			if (Distance(P,Car) < 230 || Distance(P,Hoop.Pos) < 200) continue;
			int N = 0;
			for (const auto& T : Towers) N += T.Star < 0 && Distance(T.Pos,P) <= Cheer::Reach;
			if (N > Most && !Route(Car,P).empty()) { Most = N; Hoop.Pos = P; }
		}
		if (Most > 0) Hoop.Left = Cheer::Stays; else Hoop.Wait = 2;
	}
}
