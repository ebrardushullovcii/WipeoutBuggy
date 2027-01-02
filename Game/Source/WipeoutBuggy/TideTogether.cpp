// Two people in one game: orders, coming and going, and the whole game as bytes.
#include "TideTogether.h"
#include <algorithm>
#include <cmath>
#include <cstring>

namespace Tide
{
	int Match::Nearest(Point P) const
	{
		int Best = -1;
		for (int I = Built(); I < int(Towers.size()); ++I) if (Best < 0 || DistSq(P,Towers[size_t(I)].Pos) < DistSq(P,Towers[size_t(Best)].Pos)) Best = I;
		return Best;
	}
	bool Match::Join(int Star)
	{
		const int First = Hired();
		if (Seats > 1 || First < 0 || Finished()) return false;
		const int Level1 = Towers[size_t(First)].Level;
		const Point Home = Door(&Towers[size_t(First)]);
		int I = -1;
		// Whoever wants the driver who is there already gets the next one.
		for (int N = 0; N < Heroes && I < 0; ++N) I = Hire((std::max(Star,0)+N) % Heroes, Home, 1);
		if (I < 0) return false;
		Seats = 2;
		// As good as the other one by now.
		Towers[size_t(I)].Level = std::max(Towers[size_t(I)].Level, Level1);
		return true;
	}
	void Match::Leave(int Seat)
	{
		if (Seats < 2) return;
		Seats = 1;
		for (Unit& U : Pack) if (U.Rides > 0 && U.Host == Seat) U.Rides = -8;
		if (const int H = Hired(Seat); H >= 0) Towers.erase(Towers.begin()+H);
		for (Structure& T : Towers) if (T.Star >= 0) T.Seat = 0;
		for (Unit& U : Pack) U.Host = 0;
		Support();
	}

	int Standing(const Match& G, Point P)
	{
		// On a turntable it has moved a little by the time the order arrives. Two towers are never this close to each other.
		int Best = -1; float Near = 40*40;
		for (size_t I = 0; I < G.Towers.size(); ++I) if (G.Towers[I].Star < 0) if (const float D = DistSq(G.Towers[I].Pos,P); D < Near) { Near = D; Best = int(I); }
		return Best;
	}
	bool Undoes(const Order& O)
	{
		switch (O.What) { case Order::Build: case Order::Upgrade: case Order::Sell: case Order::Fuse: case Order::Ascend: return true; default: return false; }
	}
	std::vector<float> Numbers(const Rules& R)
	{
		return { R.Boldness, R.Speed, R.Damage, R.Income, R.Health, R.Through, R.Slips, R.Squares, R.Ram, R.Parcels, R.Invincible ? 1.f : 0.f, float(R.Events), ForTwo, R.Rings, R.Skittles, R.bHonks ? 1.f : 0.f, R.Eager };
	}
	Rules FromNumbers(const std::vector<float>& N)
	{
		Rules R;
		R.Races = 0; // one would drive and the other one watch
		float* const Into[] = { &R.Boldness, &R.Speed, &R.Damage, &R.Income, &R.Health, &R.Through, &R.Slips, &R.Squares, &R.Ram, &R.Parcels };
		if (N.size() != std::size(Into)+7) return R;
		for (size_t I = 0; I < std::size(Into); ++I) if (std::isfinite(N[I])) *Into[I] = std::clamp(N[I],0.f,100.f);
		R.Invincible = N[10] > .5f; R.Events = N[11] > 1.5f ? 2 : N[11] > .5f ? 1 : 0;
		if (std::isfinite(N[13])) R.Rings = std::clamp(N[13],0.f,100.f);
		if (std::isfinite(N[14])) R.Skittles = std::clamp(N[14],0.f,100.f);
		R.bHonks = N[15] > .5f;
		if (std::isfinite(N[16])) R.Eager = std::clamp(N[16],0.f,100.f);
		return R;
	}

	int Obey(Match& G, const Order& O, int Seat)
	{
		const auto Yes = [](bool b) { return b ? 0 : -1; };
		const auto Fits = [](Point P) { return std::isfinite(P.X) && std::isfinite(P.Y) && std::abs(P.X) < 1.e5f && std::abs(P.Y) < 1.e5f; };
		if (!Fits(O.At) || !Fits(O.To)) return -1;
		const int I = Standing(G,O.At), Car = G.Hired(Seat);
		switch (O.What)
		{
		case Order::Build: return G.Build(O.A,O.At);
		case Order::Upgrade: return Yes(G.Upgrade(I,O.A));
		case Order::Plan: return Yes(G.Plan(I,O.A,O.B));
		case Order::Aim: { const int T = O.B ? Car : I; if (!G.Valid(T)) return -1; G.Towers[size_t(T)].Prefer = Tide::Aim(std::clamp(O.A,0,3)); return T; }
		case Order::Sell: return Yes(G.Sell(I));
		case Order::Fuse: return I < 0 ? -1 : G.Fuse(I,Standing(G,O.To));
		case Order::Ascend: return I < 0 ? -1 : G.Ascend(I);
		case Order::Use: return Yes(G.Use(O.B ? Car : I,O.A));
		case Order::Backwash: return Yes(G.Ring());
		case Order::Hire: { const int H = Car; return G.Hire(O.A,H >= 0 ? G.Towers[size_t(H)].Pos : G.Door(),Seat); }
		case Order::Go: return Yes(G.Go(O.At,Seat));
		case Order::Steer: G.Steer(float(O.A >> 8)/127.f,float(O.B)/127.f,(O.A & 1) != 0,Seat); return Car;
		case Order::Park: G.Park(Seat); return Car;
		case Order::Take: return Yes(G.Take(O.A));
		case Order::Talent: return Yes(G.PickTalent(O.A,O.B,Seat));
		case Order::Send:
			// The other one is still choosing what to learn.
			for (int S = 0; S < G.Seats; ++S) if (G.TalentWaiting(S) >= 0) return -1;
			return G.Choosing() ? -1 : Yes(G.Send());
		case Order::Endless: if (G.State != Phase::Won) return -1; G.GoOn(); return 0;
		case Order::Tune: G.Tune = FromNumbers(O.Numbers); if (O.Numbers.size() == 17 && std::isfinite(O.Numbers[12])) ForTwo = std::clamp(O.Numbers[12],.1f,10.f); return 0;
		case Order::Join: return Yes(G.Join(O.A));
		case Order::Leave: G.Leave(O.A); return 0;
		default: return -1;
		}
	}

	namespace
	{
		struct Writer
		{
			static constexpr bool bReads = false;
			std::vector<uint8_t> B;
			void Word(uint32_t V) { for (int I = 0; I < 4; ++I) B.push_back(uint8_t(V >> I*8)); }
			void Is(float& V) { uint32_t W; std::memcpy(&W,&V,4); if (V == 0) W = 0; /* minus zero */ Word(W); }
			void Is(int& V) { Word(uint32_t(V)); }
			void Is(unsigned& V) { Word(V); }
			void Is(bool& V) { B.push_back(V ? 1 : 0); }
			void Is(unsigned char& V) { B.push_back(V); }
			void Is(double& V) { uint64_t W; std::memcpy(&W,&V,8); Word(uint32_t(W)); Word(uint32_t(W >> 32)); }
			bool bBad = false;
		};
		struct Reader
		{
			static constexpr bool bReads = true;
			const std::vector<uint8_t>& B;
			size_t At = 0;
			bool bBad = false;
			uint8_t Byte() { if (At >= B.size()) { bBad = true; return 0; } return B[At++]; }
			uint32_t Word() { uint32_t V = 0; for (int I = 0; I < 4; ++I) V |= uint32_t(Byte()) << I*8; return V; }
			void Is(float& V) { const uint32_t W = Word(); std::memcpy(&V,&W,4); if (!(std::abs(V) < 1.e12f)) { V = 0; bBad = true; } }
			void Is(int& V) { V = int(Word()); }
			void Is(unsigned& V) { V = Word(); }
			void Is(bool& V) { V = Byte() != 0; }
			void Is(unsigned char& V) { V = Byte(); }
			void Is(double& V) { const uint64_t Low = Word(), All = Low | uint64_t(Word()) << 32; std::memcpy(&V,&All,8); if (!std::isfinite(V)) { V = 0; bBad = true; } }
		};
		template<class S> void Is(S& X, Point& P) { X.Is(P.X); X.Is(P.Y); if (S::bReads && (std::abs(P.X) > 1.e5f || std::abs(P.Y) > 1.e5f)) { P = {}; X.bBad = true; } }
		template<class S, class... T> void All(S& X, T&... V) { (X.Is(V),...); }
		/** A number that stands for one of a few things. */
		template<class S, class E> void Pick(S& X, E& V, int Count, int From = 0) { int N = int(V); X.Is(N); if (N < From || N >= Count) { N = From; X.bBad = true; } V = E(N); }
		template<class S, class T, class F> void Many(S& X, std::vector<T>& V, int Most, F Each)
		{
			int N = int(V.size()); X.Is(N);
			if (N < 0 || N > Most) { X.bBad = true; N = 0; }
			if constexpr (S::bReads) V.assign(size_t(N),T());
			for (T& One : V) { if (X.bBad) return; Each(One); }
		}
		template<class S> void Walk(S& X, Arm& W) { Pick(X,W.Type,Kinds+1,-1); Pick(X,W.A,Steps+1); Pick(X,W.B,Steps+1); All(X,W.Wait,W.Ramp,W.Rush,W.Shots,W.Focus); }
		template<class S> void Walk(S& X, Structure& T)
		{
			Walk(X,static_cast<Arm&>(T)); Walk(X,T.Mate); Is(X,T.Pos);
			Pick(X,T.Merge,Merges,-1); Pick(X,T.Prefer,4);
			All(X,T.Paid,T.Roof,T.bLegend,T.Id,T.bPacked,T.Riding,T.Kick,T.Special,T.Ready,T.Asleep,T.Hurry,T.Loud,T.Stored,T.Kills,T.Caught);
			Pick(X,T.Star,Heroes,-1); Pick(X,T.Role,Heroes,-1); Pick(X,T.Seat,2); All(X,T.Level,T.Learned);
			Many(X,T.Turns,4000,[&X](Point& P) { Is(X,P); });
			Is(X,T.Goto);
			All(X,T.Heading,T.Pace,T.bDrives,T.bWheel,T.bBoost,T.Gas,T.Turn,T.Fuel,T.Course,T.Bump,T.Again,T.TalentClock,T.TalentCool,T.Row,T.RowFor);
			for (int& N : T.Talent) Pick(X,N,2,-1);
			All(X,T.Dealt,T.Fast,T.Strong,T.Far,T.Cheap,T.bTip,T.Sight,T.High,T.Steady,T.Under,T.Goal[0],T.Goal[1],T.Spare);
		}
		template<class S> void Walk(S& X, Unit& U, int Ways)
		{
			Is(X,U.Pos); Pick(X,U.Type,Tide::Riders); Pick(X,U.Way,Ways);
			All(X,U.Lane,U.Washed,U.Ashore,U.Floats,U.Far,U.Own,U.Stuck,U.Along,U.Health,U.Max,U.Wet,U.Slow,U.Held,U.Hot,U.Flash,U.Age,U.Trick,U.Id,U.Pair,U.Burner);
			All(X,U.Armour,U.SlowBy,U.Burn,U.Weak,U.WeakBy,U.Shown,U.Low,U.Tired,U.Spur,U.Tilt,U.bHooked,U.Down,U.Under,U.Soft,U.Side,U.SideHit,U.Beat,U.Lost);
			All(X,U.Stage,U.Ring,U.Purse,U.Throws,U.Hit,U.Iced,U.Boxed,U.Worn,U.Team,U.Struck,U.SideFull,U.Linked,U.bTurned,U.bMet);
			Pick(X,U.Plan,Moves); All(X,U.Wind,U.WindFull,U.MarkWide,U.MarkAlong); Is(X,U.Mark); All(X,U.Grit,U.GritFull,U.Did);
			Is(X,U.Stray); All(X,U.Rides,U.Shakes); Pick(X,U.Host,2);
		}
	}

	template<class S> static void WalkRules(S& X, Rules& R)
	{
		All(X,R.Boldness,R.Speed,R.Damage,R.Income,R.Health,R.Through,R.Slips,R.Squares,R.Ram,R.Parcels,R.Invincible,R.Gifts);
		unsigned Low = unsigned(R.Shop), High = unsigned(R.Shop >> 32); All(X,Low,High,R.Events,R.Races,R.Rings,R.Skittles,R.bHonks,R.Eager); R.Shop = Low | static_cast<unsigned long long>(High) << 32;
	}

	struct Walker
	{
		template<class S, class M> static void Go(S& X, M& G, std::vector<Late>& Coming)
		{
			const int Ways = int(G.Roads.size());
			Many(X,G.Towers,400,[&X](Structure& T) { Walk(X,T); });
			Many(X,G.Pack,2000,[&X,Ways](Unit& U) { Walk(X,U,Ways); });
			Many(X,G.Things,2000,[&X,Ways](Thing& T) { Pick(X,T.What,int(Item::Swell)+1); Is(X,T.Pos); Pick(X,T.Way,Ways); All(X,T.Along,T.Life,T.Total,T.Size,T.Hit,T.Pace,T.Beat,T.Uses,T.Rank,T.Owner,T.Id); });
			Many(X,G.Parcels,100,[&X](Parcel& P) { Is(X,P.Pos); Pick(X,P.What,int(Treat::Count)); All(X,P.Age,P.Left); });
			Many(X,Coming,2000,[&X,Ways](Late& L) { Pick(X,L.Type,Riders); X.Is(L.Along); Pick(X,L.Way,Ways,-1); });
			WalkRules(X,G.Tune);
			Extras& E = G.More;
			All(X,E.Shift,E.Health,E.Bosses,E.Pay,E.bNoPrizes,E.bNoCrates,E.bNoSea,E.bNoEvents,E.bNoSelling,E.bNoBag,E.bCursed,E.Bargains,E.Carried);
			for (unsigned char& R : E.Ranks) { X.Is(R); if (R > CurseTop) { R = 0; X.bBad = true; } }
			for (int& C : E.Offered) Pick(X,C,Curses,-1);
			Oddity& O = G.Odd;
			All(X,O.Angle,O.Owes,O.Pace,O.Tidy); for (float& W : O.Work) X.Is(W);
			All(X,O.Broken,O.Ray,O.bLit,O.Seen,O.Again,O.bTrust,O.Tilt,O.Had); Pick(X,O.Next,2); // a road goes by this number
			if (O.Broken < 0 || O.Broken > 8 || std::abs(O.Angle) > 1000 || std::abs(O.Owes) > 1000) X.bBad = true;
			Cheer& H = G.Hoop;
			Is(X,H.Pos); All(X,H.Left,H.Wait,H.Row,H.Dice);
			Ledger& B = G.Book;
			All(X,B.Leaked,B.Most,B.Seas,B.Tallest,B.Rammed,B.Toppled,B.Crates,B.Merged,B.Richest,B.Bosses,B.Used,B.Clock);
			Pick(X,G.State,int(Phase::Lost)+1);
			All(X,G.Endless,G.Full,G.Wave,G.Life,G.Coins,G.Popped,G.Saved,G.Charge,G.Sent,G.Time,G.Surge,G.WaveAge,G.Rushed,G.Curtain,G.Banned,G.Taken,G.bEchoed,G.bTumbling,G.LostBefore,G.Helped,G.Bags,G.Spent,G.Legends);
			Pick(X,G.Seats,3,1);
			if (G.Wave < 0 || G.Wave > 100000 || E.Shift < 0 || E.Shift > 1000) X.bBad = true;
			for (int& T : G.Three) Pick(X,T,Prizes+1,-1);
			Happening& A = G.Act;
			All(X,A.Age,A.Gone); Is(X,A.Pos); Pick(X,A.Road,Ways,-1); X.Is(A.Number);
			Many(X,A.Done,5000,[&X](unsigned& N) { X.Is(N); });
			Many(X,A.Leaps,2000,[&X](Happening::Leap& L) { All(X,L.Id,L.Share); });
			Angler& N = G.Gnome;
			Pick(X,N.Is,Angler::Sitting+1); Is(X,N.Pos); All(X,N.Fish,N.Time,N.Again);
		}
	};
	static_assert(Kinds < 100 && Riders < 100);

	namespace
	{
		// Most of a game is zeros, so they are only counted.
		std::vector<uint8_t> Squeeze(const std::vector<uint8_t>& In)
		{
			std::vector<uint8_t> Out;
			for (size_t I = 0; I < In.size();)
			{
				if (In[I]) { Out.push_back(In[I++]); continue; }
				size_t N = 0;
				while (I < In.size() && !In[I] && N < 255) { ++N; ++I; }
				Out.push_back(0); Out.push_back(uint8_t(N));
			}
			return Out;
		}
		std::vector<uint8_t> Unsqueeze(const std::vector<uint8_t>& In)
		{
			std::vector<uint8_t> Out;
			for (size_t I = 0; I < In.size() && Out.size() < (1u << 22); ++I)
				if (In[I]) Out.push_back(In[I]); else if (++I < In.size()) Out.insert(Out.end(),In[I],0);
			return Out;
		}
	}

	/** Which game it is, and what only the game itself may touch. */
	struct Snapshot::Inside
	{
		template<class S> static void Go(S& X, Match& G)
		{
			Walker::Go(X,G,G.Coming);
			All(X,G.Calm,G.Leftover,G.Turn,G.bActed,G.Ids,G.Dice,G.Regroup,G.Grip,G.Fortune,G.Due,G.Falls,G.Luck,G.Feast,G.bAnyTalent);
			Many(X,G.Out,1000,[&X](int& N) { X.Is(N); });
			// Out counts who has come of each group, so it has to fit this wave.
			if (G.State == Phase::Running && G.Out.size() != G.Next().Groups.size()) X.bBad = true;
			if (G.Turn < 0) X.bBad = true;
			for (const Structure& T : G.Towers) if ((T.Star >= 0) != (T.Type == Kinds) || (T.Star >= 0 && T.Role < 0) || (T.Merge >= 0 && (T.Type < 0 || T.Mate.Type < 0 || T.Mate.Type >= Kinds)) || T.Type < 0) X.bBad = true;
		}
	};
	static constexpr uint8_t Version = 2;

	std::vector<uint8_t> Snapshot::Take(const Match& G)
	{
		Writer X;
		Match& Same = const_cast<Match&>(G); // only read from
		X.B.push_back(Version);
		int Map = G.Map, Level = G.Level, Play = G.Play; All(X,Map,Level,Play);
		// F1 can send one kind of surfer only.
		int Kind = G.Special.Count ? G.Special.Lead : -1, Count = G.Special.Count; All(X,Kind,Count);
		Inside::Go(X,Same);
		return Squeeze(X.B);
	}
	bool Snapshot::Put(Match& G, const std::vector<uint8_t>& Bytes)
	{
		const std::vector<uint8_t> Open = Unsqueeze(Bytes);
		Reader X{ Open };
		int Map = 0, Level = 0, Play = 0, Kind = -1, Count = 0;
		if (X.Byte() != Version) return false;
		All(X,Map,Level,Play,Kind,Count);
		if (X.bBad || Map < 0 || Map >= Maps || Level < 0 || Level >= Levels || Play < 0 || Play >= Twisted || Kind < -1 || Kind >= Riders || Count < 0 || Count > 10000) return false;
		Match New;
		New.Begin(Map,Level,Play);
		if (Kind >= 0) New.Special = { Visitors[Kind].Name, { { Kind, Count, Kind >= Van ? 6.f : 1.f } }, Kind, Kind >= Van ? Kind : -1, Count, { { Kind, Count } } };
		Inside::Go(X,New);
		if (X.bBad || X.At != Open.size()) return false;
		New.Effects = std::move(G.Effects);
		G = std::move(New);
		return true;
	}
	uint32_t Snapshot::Sum(const Match& G)
	{
		Writer X;
		Inside::Go(X,const_cast<Match&>(G));
		uint32_t H = 2166136261u;
		for (const uint8_t B : X.B) H = (H ^ B) * 16777619u;
		return H;
	}
	void Snapshot::Foresee(const Match& G, Structure& Car, int Seat, const std::vector<Order>& Hands)
	{
		const int H = G.Hired(Seat);
		if (H < 0 || Hands.empty()) return;
		Match Alone = G;
		Alone.Pack.clear(); Alone.Effects.clear(); Alone.Things.clear();
		for (const Order& O : Hands) { Obey(Alone,O,Seat); Structure& T = Alone.Towers[size_t(H)]; T.Asleep -= 1.f/60; Alone.Drive(T,1.f/60); }
		const Structure& T = Alone.Towers[size_t(H)];
		Car.Pos = T.Pos; Car.Heading = T.Heading; Car.Course = T.Course; Car.Pace = T.Pace; Car.Fuel = T.Fuel; Car.Gas = T.Gas; Car.Turn = T.Turn; Car.bBoost = T.bBoost;
	}
}
