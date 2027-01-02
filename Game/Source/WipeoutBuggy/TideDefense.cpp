// The match itself: money, waves, steps, winning and losing. Towers, riders and islands have files of their own.
#include "TideCareer.h"
#include <algorithm>
#include <cmath>
#include <utility>

namespace Tide
{
	void Match::Begin(int Which, int Difficulty, int Extra, unsigned Seed)
	{
		const Rules Settings = Tune;
		*this = Match();
		Tune = Settings;
		Map = std::clamp(Which, 0, Places-1);
		Level = std::clamp(Difficulty, 0, Levels-1);
		for (int I = 0; I < int(Islands[Map].Roads.size()); ++I) { Roads.emplace_back(); Roads.back().Layout(Map,I); }
		Road = Roads.front();
		Life = Full = Grades[Level].Lives;
		Coins = Grades[Level].Coins;
		// An island somebody drew always has the rules they gave it.
		Play = Map == Homemade ? Twisted : std::clamp(Extra, 0, Twisted-1);
		if (Map == Homemade) Wave = OwnFirst-1;
		Fortune += Seed*7919u;
		Bend(Seed);
		if (Has(Tune.Shop,TankBench,Gain::Lives) && !Rule().Lives) Life = Full += 3;
		if (Has(Tune.Shop,TankBench,Gain::Purse)) Coins += 60;
	}
	int Match::Ahead() const
	{
		const int Now = Wave + (State == Phase::Ready ? 1 : 0);
		for (int W = Now+1; W <= Now+4 && (W <= Last() || Endless); ++W)
		{
			const Set& S = Ordered(W);
			if (S.Boss >= 0) return W;
			float High = 0, All = 0;
			for (const auto& K : S.Coming) { const float H = float(K.Count)*Visitors[K.Type].Health; All += H; High += Visitors[K.Type].Is(Flies) ? H : 0; }
			if (High > All*.6f) return W;
		}
		return 0;
	}
	const Set& Match::Ordered(int Number) const
	{
		const std::vector<Set>& Own = Fair.Waves ? *Fair.Waves : More.Waves;
		return Own.empty() ? WaveAt(Number,Map) : Own[size_t(std::clamp(Number,1,int(Own.size()))-1)];
	}
	const Set& Match::Next() const { return State == Phase::Running && Special.Count ? Special : Ordered(Wave + (State == Phase::Ready ? 1 : 0)); }
	int Match::Dry() const
	{
		return Islands[Map].Rule == Split::Tide ? (Wave + (State == Phase::Ready ? 1 : 0)) % int(Roads.size()) : -1;
	}
	float Match::From(Point P) const
	{
		float D = 1.e6f;
		for (const Trail& T : Roads) D = std::min(D, T.From(P));
		return D;
	}
	bool Match::NearTank(Point P, float Margin) const
	{
		for (const Trail& T : Roads)
		{
			const Point D = P - T.Nodes.back();
			if (D.X*D.X + D.Y*D.Y < Margin*Margin) return true;
		}
		return false;
	}
	bool Match::Send()
	{
		if (State != Phase::Ready || Roads.empty()) return false;
		State = Phase::Running; Spend();
		if (Fair.On()) { Fair.bHurry = false; Fair.Splits.push_back(Fair.Clock); }
		++Wave; LostBefore = Book.Leaked; Sent = Turn = 0; WaveAge = 0; bActed = false; Act.Age = -1; Act.Road = -1;
		Out.assign(Next().Groups.size(), 0);
		Falls = Won(Prize::Crates) && Wave%2 == 0 ? 2 : 1;
		Due = Wave >= 2 && !Rule().Pure && !More.bNoCrates && Special.Count == 0 ? 5.f + float((Fortune >> 9) % 8) : -1;
		if (Rule().Parade && Wave%5 == 0) Coming.push_back({ Van + std::min(King-Van, Deep()/7), 1, -1 });
		if (More.bCursed) Sulk();
		return true;
	}
	void Match::Skip(int Number)
	{
		Pack.clear(); Effects.clear(); Things.clear(); Parcels.clear(); Coming.clear(); Surge = -1;
		for (auto& T : Towers) T.Riding = 0;
		State = Phase::Ready; Life = Full; Special.Count = 0; Fair.Id = 0;
		Wave = std::max(Number, 1)-1;
		Race = Derby();
	}
	void Match::Only(int Type, int Count)
	{
		if (State != Phase::Ready || Type < 0 || Type >= Riders) return;
		Special = { Visitors[Type].Name, { { Type, Count, Type >= Van ? 6.f : 1.f } }, Type, Type >= Van ? Type : -1, Count, { { Type, Count } } };
		Send();
	}
	Site Match::Ground(Point P) const
	{
		if (!std::isfinite(P.X) || !std::isfinite(P.Y)) return Site::Beach;
		if ((Inland(Map,P) < 48 || P.Y < 177 || P.Y > 914) && !Afloat(P)) return Site::Beach;
		if (From(P) < 76 || NearTank(P,123)) return Site::Road;
		for (const Pool& W : Islands[Map].Pools) if (Distance(P,W.At) < W.Radius + 30) return Site::Water;
		if (!More.Pads.empty() && std::none_of(More.Pads.begin(), More.Pads.end(), [P](Point A) { return Distance(P,A) < 1; })) return Site::Occupied;
		for (const Pool& W : Islands[Map].Stands) if (Distance(P,W.At) < W.Radius + 30) return Site::Occupied;
		for (const auto& T : Towers) if (T.Star < 0 && Distance(P,T.Pos) < (T.Merge >= 0 ? 120 : 97) - (Odd.bTrust ? 3 : 0)) return Site::Occupied; // a merged one is bigger
		if (Gnome.Is == Angler::Sitting && Distance(P,Gnome.Pos) < 70) return Site::Occupied;
		return OddGround(P);
	}
	int Match::Square(Point P) const
	{
		const auto& All = Islands[Map].Squares;
		for (size_t I = 0; I < All.size(); ++I) if (Distance(P,All[I].At) < 1) return int(I);
		return -1;
	}
	bool Match::Free(int Which) const
	{
		const auto& All = Islands[Map].Squares;
		if (Which < 0 || Which >= int(All.size())) return false;
		const Site S = Ground(All[size_t(Which)].At);
		return S == Site::Clear || S == Site::Loose;
	}
	Point Match::Snap(Point P) const
	{
		if (!std::isfinite(P.X) || !std::isfinite(P.Y)) return P;
		// Nobody can stand so close that the square is lost, because two towers need more room than this.
		for (const Point A : More.Pads) if (Distance(P,A) < 60 && Ground(A) == Site::Clear) return A;
		if (!More.Pads.empty()) return P;
		const auto& All = Islands[Map].Squares;
		for (size_t I = 0; I < All.size(); ++I) if (Distance(P,All[I].At) < 60 && Free(int(I))) return All[I].At;
		// A hair too close to the road or to a neighbour: it slides to the nearest place that works.
		if (Ground(P) != Site::Clear) for (float R = 5; R < 26; R += 5) for (int A = 0; A < 16; ++A)
		{
			const Point Q{ P.X + std::cos(A*.3927f)*R, P.Y + std::sin(A*.3927f)*R };
			if (Ground(Q) == Site::Clear) return Q;
		}
		return P;
	}
	int Match::Find(Point P) const
	{
		int Best = -1;
		float Near = 60;
		for (int I = 0; I < int(Towers.size()); ++I)
		{
			const Point Base = Towers[I].Pos;
			const float D = std::min(Distance(P,Base), Distance(P,Base-Point{0,42}));
			if (D < Near) { Near = D; Best = I; }
		}
		return Best;
	}
	void Match::EffectAt(Cue What, Point From, Point To, int Type, float Seconds, float Size)
	{
		Effects.push_back({ What, From, To, Type, Seconds, Seconds, Size });
	}
	int Match::Build(int Type, Point P)
	{
		P = Snap(P);
		if (Finished() || More.bFixed || Type < 0 || Type >= Kinds || !Allows(Type) || Crowded() || !Afford(Cost(Type)) || Ground(P) != Site::Clear) return -1;
		Coins -= Cost(Type);
		Structure T;
		T.Type = Type; T.Pos = P; T.Paid = Cost(Type); T.Prefer = Kits[Type].First; T.Id = ++Ids; T.Roof = std::min(Rule().Roof, More.Roof);
		if (const int Q = Square(P); Q >= 0) T.Under = 1u << Islands[Map].Squares[size_t(Q)].Kind;
		// The driver stays the last in the list, and makes room for whoever is built where the car stands.
		const int H = Hired(), At = H < 0 ? int(Towers.size()) : H;
		const int StartSteps = (Has(Tune.Shop,Type,Gain::Head) ? 1 : 0) + (Won(Prize::Starter) ? 1 : 0);
		if (StartSteps > 0) T.A = T.B = std::min(StartSteps, T.Roof);
		Towers.insert(Towers.begin()+At,T);
		Book.Most = std::max(Book.Most,Built()); Book.Used |= 1u << Type;
		if (H >= 0)
		{
			const Point CarPos = Towers.back().Pos;
			const Point Home = Door();
			const auto ToDoor = Route(CarPos, Home);
			if (ToDoor.empty() || Distance(ToDoor.back(), Home) > DriveWide + 24)
			{
				const auto Escape = Route(Home, CarPos);
				bool bEscaped = !Escape.empty() && Rolls(Escape.back());
				if (bEscaped) { const auto Back = Route(Escape.back(), Home); bEscaped = !Back.empty() && Distance(Back.back(), Home) <= DriveWide + 24; }
				Towers.back().Pos = bEscaped ? Escape.back() : Home;
				Towers.back().Goto = Towers.back().Pos;
				Towers.back().bDrives = false;
				Towers.back().Turns.clear();
			}
			else if (Distance(CarPos, P) < DriveWide + 22)
				Go(Towers.back().bDrives ? Towers.back().Goto : CarPos);
		}
		for (Parcel& X : Parcels)
		{
			const Point FromCar = H >= 0 ? Towers.back().Pos : Door();
			const auto Way = Route(FromCar, X.Pos);
			if (!Rolls(X.Pos) || Way.empty() || Distance(Way.back(), X.Pos) > DriveWide + 20)
			{
				if (!Way.empty() && Rolls(Way.back())) X.Pos = Way.back();
				else if (const auto Escape = Route(Door(), X.Pos); !Escape.empty() && Rolls(Escape.back())) X.Pos = Escape.back();
				else X.Pos = Door();
			}
		}
		Support();
		EffectAt(Cue::Build,P,P,Type,.38f);
		return At;
	}
	bool Match::Ring()
	{
		if (State != Phase::Running || Rule().Pure || More.bNoSea || Charge < SeaAt() || Surge >= 0) return false;
		Charge = 0; ++Book.Seas; bEchoed = false;
		for (auto& U : Pack) U.Washed = false;
		Surge = 0;
		for (const Trail& T : Roads) Surge = std::max(Surge, T.Length);
		for (const Trail& T : Roads) if (&T == &Roads.front() || Distance(T.Nodes.back(),Roads.front().Nodes.back()) > 40) EffectAt(Cue::Horn,T.Nodes.back(),T.Nodes.back(),0,.7f);
		return true;
	}
	void Match::Release()
	{
		const Set& S = Next();
		for (int I = 0; I < int(S.Groups.size()); ++I)
		{
			const Group& G = S.Groups[I];
			while (Out[I] < G.Count && WaveAge >= G.At + Out[I]*G.Gap)
			{
				Spawn(G.Type, 0, G.Road);
				++Out[I]; ++Sent; Calm = WaveAge;
			}
		}
	}
	void Match::Spawn(int Type, float Along, int Which)
	{
		const int Count = int(Roads.size());
		const int Was = Type;
		if (More.bCursed && Along <= 0) Type = Swapped(Type);
		Unit U;
		U.Type = Type;
		const bool bForked = CustomOf(Map).What == Quirk::Fork && Along < ForkAt();
		U.bTurned = !bForked;
		U.Way = bForked ? 0 : Which >= 0 ? Which % Count : Dry() >= 0 ? Dry() : Act.Road >= 0 && Events[Map].What == Happens::Ferry ? Act.Road : Turn % Count;
		// Side by side, so that a crowd is a crowd and not one long caterpillar. Bosses keep to the middle.
		constexpr float Lanes[] = { -20, 20, 0 };
		U.Lane = U.Boss() ? 0.f : Lanes[Turn / Count % 3];
		++Turn;
		const Trail& R = Roads[U.Way];
		// Whoever can't walk has to be where somebody can hit them.
		U.Along = std::clamp(Visitors[Type].Is(Stays) ? std::max(Along,Shoreline+1) : Along,0.f,R.Length-1);
		U.Pos = R.At(U.Along) + R.Side(U.Along) * U.Lane;
		U.Health = U.Max = Visitors[Type].Health * Growth(Deep() + (Fair.Trial() ? TrialSkips : 0), U.Boss()) * Grades[Level].Health * Islands[Map].Health * Tune.Health * (More.Health * Steep() * (U.Boss() ? More.Bosses : 1.f)) * (Visitors[Type].Is(Large) || U.Boss() ? Rule().Large : 1.f);
		// The easy level starts gently and still asks for more than the first few towers later on.
		if (!U.Boss()) U.Health = U.Max *= 1 + Grades[Level].Late * float(std::max(0, Deep()-8));
		// A boss is one long fight, and on a short road there is less time for it.
		if (U.Boss()) U.Health = U.Max *= std::clamp(R.Length / Islands[Map].Pace / 3200, .42f, 1.f);
		if (Type != Was) U.Health = U.Max *= std::max(1.f, Visitors[Was].Health / Visitors[Type].Health);
		U.Floats = Along <= 0 && !U.Boss();
		Meet(U);
		if (Fair.Giant() && Type == Fair.Boss && !Fair.Id && Along <= 0 && !Special.Count) Rise(U);
		if (Type == Twins && Along <= 0)
		{
			// The other one walks right beside.
			Unit Other = U;
			Meet(Other);
			Other.Lane = -U.Lane - 12; Other.Own = U.Own; Other.Pair = U.Id; U.Pair = Other.Id;
			Pack.push_back(Other);
		}
		Pack.push_back(U);
	}

	/** Riders who stand in each other push apart, one forward as much as the other back, so a held up crowd stays one you can count. */
	void Match::Elbow(float Dt)
	{
		constexpr float Most = 62, Edge = 34;
		if (Pack.size() < 2) return;
		const size_t RoadCount = Roads.size();
		thread_local std::vector<std::vector<Unit*>> ByWay;
		if (ByWay.size() < RoadCount) ByWay.resize(RoadCount);
		for (size_t W = 0; W < RoadCount; ++W) ByWay[W].clear();
		for (size_t K = Pack.size(); K-- > 0;)
		{
			Unit& U = Pack[K];
			if (U.Health > 0 && !U.Is(Stays)) ByWay[size_t(U.Way)].push_back(&U);
		}
		size_t Offset = 0;
		for (size_t W = 0; W < RoadCount; ++W)
		{
			std::vector<Unit*>& LaneQ = ByWay[W];
			const size_t N = LaneQ.size();
			if (N >= 2)
			{
				for (size_t I = 1; I < N; ++I)
				{
					Unit* Key = LaneQ[I];
					const float KeyAlong = Key->Along;
					size_t P = I;
					while (P > 0 && (LaneQ[P - 1]->Along > KeyAlong || (LaneQ[P - 1]->Along == KeyAlong && LaneQ[P - 1] > Key)))
					{
						LaneQ[P] = LaneQ[P - 1];
						--P;
					}
					LaneQ[P] = Key;
				}
				for (size_t I = 0; I < N; ++I)
				{
					Unit& Back = *LaneQ[I];
					const float BackW = Width(Back.Type);
					for (size_t J = I + 1; J < N && LaneQ[J]->Along - Back.Along < Most; ++J)
					{
						Unit& Front = *LaneQ[J];
						const float Room = std::min(Most, (BackW + Width(Front.Type)) * .36f);
						const float A = std::max(0.f, Front.Along - Back.Along), L = Front.Lane - Back.Lane;
						const float D = std::sqrt(A * A + L * L);
						if (D >= Room) continue;
						const float Push = std::min(70.f, (Room - D) * 5) * Dt;
						const float X = D < 1 ? .8f : A / D, Y = D < 1 ? ((Offset + J) % 2 ? .6f : -.6f) : L / D;
						if (!Back.Boss()) { Back.Along = std::max(0.f, Back.Along - X * Push * Back.Mood()); Back.Lane = std::clamp(Back.Lane - Y * Push, -Edge, Edge); }
						if (!Front.Boss()) { Front.Along += X * Push; Front.Lane = std::clamp(Front.Lane + Y * Push, -Edge, Edge); }
					}
				}
			}
			Offset += N;
		}
	}

	/** Counts what a rider lost to towers in this step, so that no spot on the road can hold anybody for ever. */
	void Match::Settle(Unit& U, float From, float Dt)
	{
		if (!U.Ashore) { U.Far = U.Along; U.Ashore = U.Along >= Shoreline; return; }
		U.Along = std::max(U.Along, Shoreline);
		// After the last wave nobody can be kept on the road for ever, or a game would never end: in the end they only go forwards. A Stuck of 10 is the mark of it.
		const bool bMarch = Endless && (U.Age > 120 || WaveAge > 240);
		if (bMarch && U.Stuck > 9.5f) U.Along = std::max(U.Along, U.Far); else if (bMarch) U.Far = U.Along;
		const float Free = Walk(U), Went = U.Along - From;
		if (Free > 0) U.Stuck += std::max(0.f, Dt - Went/Free);
		// Ground they have walked before counts less, or somebody could be sent back and forth for ever.
		const float New = std::max(0.f, U.Along - std::max(From, U.Far));
		U.Far = std::max(U.Far, U.Along);
		if (U.Floats && U.Far >= Roads[U.Way].Length*std::max(Tune.Slips, More.Rank(Curse::Rings) ? .3f + .13f*float(More.Rank(Curse::Rings)) : 0.f)) U.Floats = false;
		U.Stuck = std::clamp(U.Stuck - New/100 - std::max(0.f, Went-New)/250, 0.f, 9.f);
		if (bMarch) U.Stuck = 10;
	}

	void Match::Advance(double Seconds)
	{
		if (!std::isfinite(Seconds) || Seconds <= 0) return;
		constexpr double Tick = 1.0 / 60.0;
		Leftover += Seconds;
		while (Leftover + 1.e-9 >= Tick)
		{
			Leftover -= Tick;
			Step(float(Tick));
		}
	}

	void Match::Step(float Dt)
	{
		Time += Dt;
		for (auto& FX : Effects) FX.Life -= Dt;
		if (State == Phase::Running) Book.Clock += Dt;
		Book.Richest = std::max(Book.Richest,Coins);
		Effects.erase(std::remove_if(Effects.begin(), Effects.end(), [](const Effect& E){ return E.Life <= 0; }), Effects.end());
		for (auto& T : Towers) T.Kick = std::max(0.f, T.Kick-Dt);
		for (Unit& U : Pack) U.Hit -= Dt;
		for (auto& T : Towers) if (T.Star >= 0) Drive(T,Dt);
		if (Race.Driving()) Clock(Dt);
		Unpack(Dt);
		Fish(Dt);
		OddStep(Dt);
		if (State != Phase::Running) return;
		WaveAge += Dt; if (Fair.On()) Fair.Clock += Dt;
		if (!bActed && Stirs(Wave) && Events[Map].At <= 0) Stir(); // before the first one is there
		if (Sent < Total()) Release();
		const float Was = Surge;
		if (Surge >= 0) Surge -= 1550*Dt;
		if (Was >= 0 && Surge < 0 && Won(Prize::Echo) && !bEchoed)
		{
			bEchoed = true;
			for (auto& U : Pack) U.Washed = false;
			for (const Trail& T : Roads) Surge = std::max(Surge, T.Length);
			for (const Trail& T : Roads) if (&T == &Roads.front() || Distance(T.Nodes.back(),Roads.front().Nodes.back()) > 40) EffectAt(Cue::Horn,T.Nodes.back(),T.Nodes.back(),0,.7f);
		}
		Rushed -= Dt; Curtain -= Dt; Feast -= Dt;
		if ((Regroup -= Dt) <= 0) { Regroup = .2f; Mingle(); Support(); }
		Start.clear();
		for (const Unit& U : Pack) Start.push_back(U.Along);
		for (Unit& U : Pack)
		{
			Live(U,Dt);
			const float Before = U.Along;
			U.Along = std::max(0.f, U.Along + Stride(U)*Dt);
			if (U.Ashore && !U.Washed && Was >= Before && Surge < U.Along)
			{
				U.Washed = true;
				U.Wet = 5.f; U.Shown = 1.e6f;
				const float WasGrip = Grip; Grip = 4;
				Hurt(nullptr,U,Water,42.f + 9*Deep());
				Grip = WasGrip;
				U.Along = std::max(0.f, U.Along - (U.Boss() ? 45.f : 225.f));
				EffectAt(Cue::Horn,U.Pos,U.Pos,0,.38f);
			}
			const Trail& R = Roads[U.Way];
			const float LaneShift = U.Lane * std::clamp((R.Length-U.Along) / 90.f, 0.f, 1.f);
			U.Pos = LaneShift != 0.f ? R.At(U.Along) + R.Side(U.Along) * LaneShift + U.Stray : R.At(U.Along) + U.Stray;
			if (U.Rides > 0) if (const int H = Hired(); H >= 0) U.Pos = Towers[size_t(H)].Pos;
		}
		if (Race.Power == Spoils::Gates || Race.Power == Spoils::Hurry) Toll();
		Root(Dt);
		Happen(Dt);

		Were.clear();
		for (const Unit& U : Pack) Were.push_back(U.Along);
		for (auto& T : Towers) Work(T,Dt);
		StepThings(Dt);
		Things.erase(std::remove_if(Things.begin(),Things.end(),[](const Thing& X){ return X.Life <= 0 || X.Uses <= 0; }),Things.end());
		for (size_t I = 0; I < Pack.size(); ++I)
			if (Unit& U = Pack[I]; U.Along < Were[I])
			{
				const float Back = (Were[I]-U.Along) * U.Mood();
				U.Along = Were[I] - Back;
			}
		Elbow(Dt);
		for (size_t I = 0; I < Pack.size(); ++I) Settle(Pack[I],Start[I],Dt);
		for (Unit& U : Pack)
		{
			if (U.Health <= 0) { const int Had = Coins; if (Fall(U)) { EffectAt(Cue::Pop,U.Pos,U.Pos,U.Type,.39f,float(Coins-Had)); U.Lost = 2; } } // and what it really paid
			else if (U.Along >= Roads[U.Way].Length && !Gulp(U) && !Rescue(U))
			{
				// Every hit on a boss counts: he takes only as many lives as he has health left.
				const int Takes = U.Boss() ? std::max(1,int(std::ceil(float(Visitors[U.Type].Leak) * U.Health / U.Max))) : Visitors[U.Type].Leak;
				const int Caught = std::min(Bags,Takes);
				Bags -= Caught;
				Spill(U.Way,Takes-Caught);
				Book.Leaked += Takes;
				EffectAt(Cue::Leak,U.Pos,U.Pos,U.Type,.6f,float(Takes));
				U.Lost = 2;
			}
		}
		Pack.erase(std::remove_if(Pack.begin(),Pack.end(),[](const Unit& U){ return U.Lost >= 2; }),Pack.end());
		const auto Young = std::move(Coming);
		Coming.clear();
		for (const Late& K : Young) if (!Endless || Pack.size() < MostPack) Spawn(K.Type,std::max(1.f,K.Along),K.Way);
		if (Life <= 0 && Owns(Gift::Ring) && !Spent && !Rule().Pure)
		{
			// The life ring: once a game the sea comes back by itself.
			Spent = true; Life = 1; Charge = SeaAt(); Surge = -1;
			Ring();
		}
		if (Life <= 0) { State = Phase::Lost; return; }
		if (Sent < Total()) return;
		// Without breaks the next wave comes while the last one is still walking.
		const float Then = Follows();
		const bool bKeep = Then >= 0 || (Rule().Nonstop && Special.Count == 0 && (Wave < Last() || Endless));
		const bool bOn = bKeep && WaveAge > Calm + (Then >= 0 ? Then : 5.f);
		if (!Pack.empty() && !bOn) return;
		Saved = int((62 + Deep()*5) * Pay());
		if (Owns(Gift::HotDog)) Saved += int(5 * Pay());
		if (Won(Prize::Piggy) && Pay() > 0 && Coins > 0) Saved += std::min(120, Coins*15/100);
		if (Won(Prize::Breath) && Book.Leaked == LostBefore) Life = std::min(Full, Life+1);
		Saved += Evening();
		OddEvening();
		if (More.bCursed) Saved -= std::min(Saved + std::max(0,Coins), Rent());
		Coins += Saved;
		Book.Richest = std::max(Book.Richest, Coins);
		if (Endless && More.bCursed && Wave > Last() && Special.Count == 0) More.Carried += More.AllRanks();
		Special.Count = 0;
		if (Pack.empty()) Surge = -1;
		if (Act.On()) { Act.Age = -1; Act.Leaps.clear(); Support(); }
		State = Wave >= Last() && !Endless ? Phase::Won : Phase::Ready;
		Deal();
		Kindle();
		if (bKeep) Send();
	}
}
