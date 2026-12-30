#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	// These prices, ranges, speeds and waves belong only to the overhead game.
	const Kit Kits[Kinds] = {
		{ "Water cannon", "cannon", "Flood", "Pressure", "Soaks groups. Wet surfers take double zap damage.", 70, 213, .79f, 10 },
		{ "Freezer", "freezer", "Blizzard", "Ice beam", "Chills surfers. Freezes wet ones in place.", 65, 197, .95f, 8 },
		{ "Giant fan", "gusto", "Hurricane", "Tailwind", "Pushes a crowd back. Hits kites twice as hard.", 75, 210, 1.15f, 11 },
		{ "Lightning", "livewire", "Storm", "Overcharge", "Jumps between riders. Loves a good soaking.", 95, 230, 1.1f, 15 },
		{ "Decoy", "decoy", "Superstar", "Stuntman", "Stops a surfer with a flying handbag.", 60, 185, 1.45f, 8 },
		{ "Whirlpool", "whirlpool", "Spin cycle", "Plughole", "Yanks a group back and gets them wet.", 105, 230, 1.8f, 16 },
		{ "Ramp tower", "ramp", "Stunt show", "Kickboxer", "Flings a rider back up the beach.", 85, 200, 1.25f, 21 },
		{ "Lighthouse", "lighthouse", "Searchlight", "Lookout", "Sets surfers on fire from far away.", 110, 305, 1.5f, 27 },
		{ "Lifeguard", "lifeguard", "Patrol", "Rescue", "Stops runners and patches the tank after a wave.", 95, 194, 1.3f, 13 },
		{ "Max Volume", "max", "Big talk", "Audiobook", "Cheers on nearby towers. They hit harder.", 105, 232, 1, 0 },
		{ "Auntie Ouch", "ouch", "Playtime", "Sharp lessons", "A volley of spines goes straight through armour.", 85, 175, .43f, 8 },
		{ "Sublet", "sublet", "Property", "Always moving", "Pinches the rider with the most health.", 120, 236, 1.35f, 34 },
		{ "Tank Topps", "topps", "Team spirit", "Star signing", "A free shirt makes a surfer turn on the next one.", 105, 219, 1.45f, 24 },
		{ "Norbert", "norbert", "Scenic route", "Rush hour", "Sends a surfer a long way back up the path.", 115, 188, 2.55f, 22 },
		{ "Clamantha", "clamantha", "Savings", "Loan shark", "Pays a bonus after every wave she watches.", 125, 160, 1, 0 }
	};
	const Recipe Recipes[Merges] = {
		{ Cannon, Ice, "Slushie Machine", "slushie-machine" }, { Cannon, Fan, "Car Wash", "car-wash" },
		{ Cannon, Zap, "Eel of Fortune", "eel-of-fortune" }, { Cannon, Decoy, "Dunk Tank", "dunk-tank" },
		{ Ice, Fan, "Snow Globe", "snow-globe" }, { Ice, Zap, "Frankenfridge", "frankenfridge" },
		{ Ice, Decoy, "Free Samples", "free-samples" }, { Fan, Zap, "Bad Hair Day", "bad-hair-day" },
		{ Fan, Decoy, "Wacky Walter", "wacky-walter" }, { Zap, Decoy, "Bug Zapper", "bug-zapper" },
		{ Whirlpool, Ramp, "Flume of Doom", "flume-of-doom" }, { Light, Guard, "Speed Trap", "speed-trap" },
		{ Volume, Whirlpool, "Go With the Flow", "go-with-the-flow" }, { Volume, Ramp, "Good Coach, Bad Coach", "good-coach-bad-coach" }
	};
	const Visitor Visitors[Riders] = {
		{ "Surfer", "surfer", 36, 93, 3, 1 }, { "Nipper", "small", 24, 144, 2, 1 }, { "Breaker", "breaker", 99, 68, 5, 2 },
		{ "Kite", "flyer", 52, 121, 4, 2 }, { "Rubber", "rubber", 40, 88, 4, 1 },
		{ "Loudmouth", "leader", 65, 89, 5, 2 }, { "Worried mum", "mum", 57, 79, 5, 2 },
		{ "Carrier", "carrier", 84, 69, 7, 2 }, { "Surf van", "boss-van", 700, 56, 50, 7 },
		{ "Kite captain", "boss-kite-captain", 1150, 65, 75, 10 }, { "Surfer king", "boss-surfer-king", 2200, 49, 120, 20 }
	};
	const Set Sets[Waves] = {
		{ "First splash", Surfer, Surfer, 10, 1.08f }, { "Lost the parents", Kid, Surfer, 17, .71f },
		{ "Hard hats", Surfer, Heavy, 19, .83f }, { "Van full of kids", Kid, Surfer, 18, .68f, Van },
		{ "Kite weather", Kite, Rubber, 23, .75f }, { "Mum brought snacks", Heavy, Mum, 24, .8f },
		{ "No running!", Kid, Leader, 36, .47f }, { "The captain cuts in", Kite, Heavy, 26, .68f, Captain },
		{ "Extra baggage", Rubber, Carrier, 33, .62f }, { "Boarding school", Surfer, Leader, 44, .45f },
		{ "Last bus home", Heavy, Kite, 38, .55f, Van }, { "King of the beach", Heavy, Mum, 38, .63f, King }
	};
	const Island Islands[Maps] = {
		{ "Sunscreen Bay", "Wide bends and one very popular beach." },
		{ "Cactus Crossing", "They sprint on hot sand. Watch the last stretch." },
		{ "Slippery Slope", "Short turns. The last bend goes downhill fast." }
	};
	float Distance(Point A, Point B) { const Point D = A-B; return std::sqrt(D.X*D.X + D.Y*D.Y); }
	static float Segment(Point P, Point A, Point B)
	{
		const Point D = B-A, E = P-A;
		return Distance(P, A + D * std::clamp((D.X*E.X + D.Y*E.Y) / std::max(.01f, D.X*D.X+D.Y*D.Y), 0.f, 1.f));
	}
	void Trail::Layout(int Map)
	{
		const std::vector<Point> Corners[] = {
			{ {42,340}, {284,340}, {284,210}, {881,210}, {881,511}, {401,511}, {401,829}, {1180,829}, {1180,356}, {1370,356} },
			{ {42,734}, {300,734}, {300,235}, {631,235}, {631,829}, {1260,829}, {1260,238}, {926,238}, {926,545}, {1369,545} },
			{ {42,252}, {523,252}, {523,557}, {242,557}, {242,839}, {826,839}, {826,215}, {1258,215}, {1258,560}, {1054,560}, {1054,853}, {1370,853} }
		};
		const auto& Turns = Corners[Map];
		Length = 0; Nodes.clear(); Lengths.clear();
		const auto Add = [this](Point P)
		{
			if (!Nodes.empty()) Length += Distance(P, Nodes.back());
			Nodes.push_back(P); Lengths.push_back(Length);
		};
		Add(Turns.front());
		for (int I = 1; I+1 < int(Turns.size()); ++I)
		{
			const Point Bend = Turns[I];
			const auto Near = [Bend](Point P) { return Bend + (P-Bend) * std::min(.48f, 112.f / Distance(P,Bend)); };
			const Point A = Near(Turns[I-1]), B = Near(Turns[I+1]);
			for (int K = 0; K <= 10; ++K)
			{
				const float T = K * .1f;
				Add(A * ((1-T)*(1-T)) + Bend * (2*T*(1-T)) + B * (T*T));
			}
		}
		Add(Turns.back());
	}
	Point Trail::At(float Along) const
	{
		if (Along <= 0) return Nodes.front();
		if (Along >= Length) return Nodes.back();
		const int N = int(std::upper_bound(Lengths.begin(), Lengths.end(), Along) - Lengths.begin());
		return Nodes[N-1] + (Nodes[N]-Nodes[N-1]) * ((Along-Lengths[N-1]) / (Lengths[N]-Lengths[N-1]));
	}
	float Trail::From(Point Place) const
	{
		float D = 1.e6f;
		for (int I = 1; I < int(Nodes.size()); ++I) D = std::min(D, Segment(Place, Nodes[I-1], Nodes[I]));
		return D;
	}
	bool Structure::Has(int What) const { return Type == What || (Merge >= 0 && (Recipes[Merge].A == What || Recipes[Merge].B == What)); }
	float Structure::Reach() const
	{
		const float Radius = Merge < 0 ? Kits[Type].Reach : std::max(Kits[Recipes[Merge].A].Reach, Kits[Recipes[Merge].B].Reach) + 20;
		return Radius + A*13.f;
	}
	float Structure::Power() const { return 1.f + B*.32f + B*B*.085f; }
	float Structure::Interval() const
	{
		const int Main = Type == Volume && Merge >= 0 ? Recipes[Merge].B : Type;
		return Kits[Main].Interval / (1.f + A*.17f);
	}
	int Structure::Interest() const { return 28+A*9+B*11; }
	float Structure::Cheer() const { return 1.25f + B*.09f; }
	int Structure::Price(int Path) const
	{
		if (Path < 0 || Path > 1) return 0;
		const int Tier = Path == 0 ? A : B;
		const int Cost[] = { 40, 65, 95, 145, 200, 270 };
		return Tier >= 6 ? 0 : Cost[Tier] + (Merge >= 0 ? 20 : 0);
	}
	void Match::Begin(int Which, int Difficulty)
	{
		const Rules Settings = Tune;
		*this = Match();
		Tune = Settings;
		Map = std::clamp(Which, 0, Maps-1);
		Level = std::clamp(Difficulty, 0, Levels-1);
		Road.Layout(Map);
		Coins += (1-Level)*40;
	}
	const Set& Match::Next() const { return Sets[std::clamp(Wave - (State == Phase::Ready ? 0 : 1), 0, Waves-1)]; }
	int Match::Total() const { return Next().Count + (Next().Boss >= 0 ? 1 : 0); }
	int Match::Upcoming() const
	{
		const Set& S = Next();
		const int Index = State == Phase::Ready ? 0 : Sent;
		if (Index >= Total()) return -1;
		if (S.Boss >= 0 && Index == S.Count / 3) return S.Boss;
		return Index%3 == 2 ? S.Guest : S.Lead;
	}
	bool Match::Send()
	{
		if (State != Phase::Ready || Road.Nodes.empty()) return false;
		State = Phase::Running;
		++Wave; Sent = 0; NextAt = WaveAge = 0;
		return true;
	}
	void Match::Skip(int Number)
	{
		Pack.clear(); Effects.clear(); Surge = -1;
		State = Phase::Ready; Life = TankLife;
		Wave = std::clamp(Number, 1, Waves)-1;
	}
	Site Match::Ground(Point P) const
	{
		if (P.X < 127 || P.X > 1354 || P.Y < 177 || P.Y > 914) return Site::Beach;
		if (Road.From(P) < 76 || Distance(P,Road.Nodes.back()) < 123) return Site::Road;
		for (const auto& T : Towers) if (Distance(P,T.Pos) < 91) return Site::Occupied;
		return Site::Clear;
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
	void Match::EffectAt(Cue What, Point From, Point To, int Type, float Seconds)
	{
		Effects.push_back({ What, From, To, Type, Seconds, Seconds });
	}
	int Match::Build(int Type, Point P)
	{
		if (Finished() || Type < 0 || Type >= Kinds || Coins < Kits[Type].Cost || Ground(P) != Site::Clear) return -1;
		Coins -= Kits[Type].Cost;
		Towers.push_back({ P, Type, Kits[Type].Cost });
		EffectAt(Cue::Build,P,P,Type,.38f);
		return int(Towers.size())-1;
	}
	bool Match::Upgrade(int Index, int Path)
	{
		if (Finished() || !Valid(Index)) return false;
		Structure& T = Towers[Index];
		const int Price = T.Price(Path);
		if (!Price || Coins < Price) return false;
		Coins -= Price; T.Paid += Price;
		++(Path == 0 ? T.A : T.B);
		EffectAt(Cue::Build,T.Pos,T.Pos,T.Type,.4f);
		return true;
	}
	bool Match::Sell(int Index)
	{
		if (Finished() || !Valid(Index)) return false;
		Coins += Towers[Index].Paid * 3 / 4;
		Towers.erase(Towers.begin()+Index);
		return true;
	}
	int Match::RecipeFor(int First, int Second) const
	{
		if (!Valid(First) || !Valid(Second) || First == Second) return -1;
		const auto& L = Towers[First];
		const auto& R = Towers[Second];
		if (L.Merge >= 0 || R.Merge >= 0 || Distance(L.Pos,R.Pos) > 280 || L.A+L.B < 1 || R.A+R.B < 1) return -1;
		for (int I = 0; I < Merges; ++I)
		{
			const auto& M = Recipes[I];
			if ((M.A == L.Type && M.B == R.Type) || (M.B == L.Type && M.A == R.Type)) return I;
		}
		return -1;
	}
	int Match::Fuse(int First, int Second)
	{
		const int M = RecipeFor(First, Second);
		if (Finished() || M < 0 || Coins < 60) return -1;
		Structure& T = Towers[First];
		const Structure& R = Towers[Second];
		Coins -= 60; T.Paid += 60 + R.Paid;
		T.A = std::max(T.A,R.A); T.B = std::max(T.B,R.B); T.Merge = M; T.Type = Recipes[M].A;
		EffectAt(Cue::Merge,R.Pos,T.Pos,M,.62f);
		Towers.erase(Towers.begin()+Second);
		return First - (First > Second ? 1 : 0);
	}
	bool Match::Ring()
	{
		if (State != Phase::Running || Charge < 30 || Surge >= 0) return false;
		Charge = 0;
		for (auto& U : Pack) U.Washed = false;
		Surge = Road.Length;
		EffectAt(Cue::Horn,Road.Nodes.back(),Road.Nodes.back(),0,.7f);
		return true;
	}
	void Match::Spawn(int Type, float Along)
	{
		const float W = float(Wave-1);
		const float Growth = 1 + W*.17f + W*W*.045f;
		Unit U;
		U.Type = Type;
		U.Along = std::clamp(Along,0.f,Road.Length-1);
		U.Pos = Road.At(U.Along);
		U.Health = U.Max = Visitors[Type].Health * (U.Boss() ? (1.f + W*.065f) : Growth) *
			(.66f + .26f*Level + .045f*Map) * Tune.Health;
		U.Trick = 3.f;
		Pack.push_back(U);
	}

	void Match::Hit(Structure& T, Unit& U, int Type, float Power)
	{
		if (U.Health <= 0) return;
		const bool Wet = U.Wet > 0;
		float Safety = U.Boss() ? .2f : 1.f;
		if (U.Type == Heavy && Type != Urchin && Type != Crab) Power *= .75f;
		if (U.Type == Rubber && Type == Zap) Power *= .35f;
		if (T.B >= 3 && U.Boss()) Power *= T.B == 6 ? 1.7f : 1.27f;
		switch (Type)
		{
		case Cannon: U.Wet = 3.5f; if (T.B >= 3) U.Along -= 14 * Safety; break;
		case Ice: U.Slow = 2.f; if (Wet || T.B >= 3) U.Held = (T.B == 6 ? .85f : .38f) * Safety; break;
		case Fan: if (U.Type == Kite || U.Type == Captain) Power *= 2; U.Along -= (17 + T.B*4) * Safety; break;
		case Zap: if (Wet) Power *= T.B >= 3 ? 2.4f : 2.f; break;
		case Decoy: U.Held = (.85f + .1f*T.B) * Safety; break;
		case Whirlpool: U.Wet = 4; U.Along -= (31 + T.B*8) * Safety; break;
		case Ramp: U.Along -= (48 + T.B*11) * Safety; break;
		case Light: U.Hot = 2.5f + T.B*.45f; break;
		case Guard: U.Held = (.72f + .06f*T.A) * Safety; break;
		case Signpost: U.Along -= (110 + T.B*19) * Safety; break;
		default: break;
		}
		// Even three fans cannot pin a boss or keep a whole wave at the entrance forever.
		U.Along = std::max(0.f, U.Along);
		U.Health -= Power;
		U.Flash = .13f;
		if (U.Health <= 0) ++T.Kills;
	}

	void Match::Attack(Structure& T)
	{
		if (T.Type == Bank || (T.Type == Volume && T.Merge < 0)) return;
		Unit* Target = nullptr;
		const float Reach = T.Reach();
		for (Unit& U : Pack)
		{
			if (U.Health <= 0 || Distance(T.Pos,U.Pos) > Reach) continue;
			if (!Target || (T.Has(Crab) ? U.Health > Target->Health : U.Along > Target->Along)) Target = &U;
		}
		if (!Target) return;
		const int Main = T.Type == Volume ? Recipes[T.Merge].B : T.Type;

		float Bonus = 1;
		for (const auto& Other : Towers)
			if (&T != &Other && Other.Has(Volume) && Distance(T.Pos,Other.Pos) <= Other.Reach())
				Bonus = std::max(Bonus,Other.Cheer());
		const float Power = Tune.Damage * T.Power() * Bonus;
		// The two paths trade area and cadence for individual hits. A fusion uses both attacks.
		T.Kick = .17f; T.Wait = T.Interval();
		for (int Part = 0; Part < (T.Merge >= 0 ? 2 : 1); ++Part)
		{
			const int Type = Part ? Recipes[T.Merge].B : T.Type;
			if (Type == Volume) continue;
			const bool Group = Type == Cannon || Type == Zap || Type == Whirlpool || Type == Fan || Type == Shirt || T.A >= 3;
			const float HitPower = Kits[Type].Hit * Power * (T.Merge >= 0 ? 1.14f : 1.f);
			const Point Impact = Target->Pos;
			EffectAt(Cue::Shot,T.Pos,Impact,Type,.23f);
			Hit(T,*Target,Type,HitPower);
			if (!Group) continue;
			int Remaining = T.A == 6 ? 10 : 2 + T.A/2;
			for (Unit& U : Pack)
			{
				if (&U == Target || U.Health <= 0 || Distance(Impact,U.Pos) > 92 + 15*T.A) continue;
				Hit(T,U,Type,HitPower * (Type == Shirt || Type == Zap ? .9f : .55f));
				if (Type == Zap || Type == Shirt) EffectAt(Cue::Shot,Impact,U.Pos,Type,.15f);
				if (--Remaining == 0) break;
			}
		}
		if (T.Merge >= 0 && T.Special <= 0)
		{
			T.Special = 6.f;
			EffectAt(Cue::Merge,T.Pos,Target->Pos,T.Merge,.55f);
			for (Unit& U : Pack) if (U.Health > 0 && Distance(U.Pos,Target->Pos) <= 204)
			{
				U.Held = U.Boss() ? .28f : 1.2f;
				Hit(T,U,Main,52.f*Power);
			}
		}
	}

	void Match::Advance(double Seconds)
	{
		constexpr double Tick = 1.0 / 60.0;
		Leftover += Seconds;
		while (Leftover + 1.e-9 >= Tick)
		{
			Leftover -= Tick;
			Step(float(Tick));
		}
	}

	float Match::PaceAt(float Along) const
	{
		if (Map == 1 && Along > Road.Length*.82f) return 1.3f;
		if (Map == 2 && Along > Road.Length*.73f) return 1.5f;
		return 1.f;
	}

	void Match::Step(float Dt)
	{
		Time += Dt;
		for (auto& FX : Effects) FX.Life -= Dt;
		Effects.erase(std::remove_if(Effects.begin(), Effects.end(), [](const Effect& E){ return E.Life <= 0; }), Effects.end());
		for (auto& T : Towers) T.Kick = std::max(0.f, T.Kick-Dt);
		if (State != Phase::Running) return;
		WaveAge += Dt;
		if (Sent < Total() && WaveAge >= NextAt)
		{
			Spawn(Upcoming());
			++Sent;
			NextAt = WaveAge + Next().Gap * (Sent%7 == 0 ? 1.9f : 1.f);
		}
		const float Was = Surge;
		if (Surge >= 0) Surge -= 1550*Dt;
		std::vector<float> Kids;
		for (Unit& U : Pack)
		{
			U.Age += Dt; U.Flash -= Dt; U.Wet -= Dt; U.Slow -= Dt; U.Held -= Dt; U.Hot -= Dt;
			if (U.Hot > 0) U.Health -= 9*Dt;
			if ((U.Boss() || U.Type == Mum) && U.Health > 0 && (U.Trick -= Dt) <= 0)
			{
				U.Trick = 6.f;
				if (U.Type == Van) { Kids.push_back(U.Along-68); Kids.push_back(U.Along-136); }
				if (U.Type == Mum)
					for (auto& Friend : Pack) if (!Friend.Boss() && Friend.Health > 0 && Distance(U.Pos,Friend.Pos) < 142)
						Friend.Health = std::min(Friend.Max,Friend.Health + Friend.Max*.13f);
				if (U.Type == Captain) { U.Held = U.Slow = 0; U.Along += 110; }
				if (U.Type == King) for (auto& T : Towers) if (Distance(T.Pos,U.Pos)<290) T.Wait += .95f;
				EffectAt(Cue::Horn,U.Pos,U.Pos,U.Type,.5f);
			}
			float Pace = Visitors[U.Type].Pace * Tune.Speed * (.9f + Level*.1f) * PaceAt(U.Along);
			if (Next().Guest == Leader && U.Type != Leader)
				for (const Unit& Friend : Pack) if (Friend.Type == Leader && Friend.Health > 0 && Distance(U.Pos,Friend.Pos) < 146) { Pace *= 1.33f; break; }
			const float Drift = U.Held > 0 ? 0.f : U.Slow > 0 ? .56f : 1.f;
			const float Before = U.Along;
			U.Along += Pace * Drift * Dt;
			if (!U.Washed && Was >= Before && Surge < U.Along)
			{
				U.Washed = true;
				U.Health -= 42 + 9*Wave; U.Wet = 5.f;
				U.Along = std::max(0.f, U.Along - (U.Boss() ? 45.f : 225.f));
				EffectAt(Cue::Horn,U.Pos,U.Pos,0,.38f);
			}
			U.Pos = Road.At(U.Along);
		}

		for (auto& T : Towers)
		{
			T.Special -= Dt;
			T.Wait -= Dt;
			if (T.Wait <= 0) Attack(T);
		}
		for (const Unit& U : Pack)
		{
			if (U.Health <= 0)
			{
				if (U.Type == Carrier) { Kids.push_back(U.Along); Kids.push_back(U.Along-68); }
				++Popped; Charge = std::min(30,Charge+1);
				Coins += int(std::round(Tune.Income * Visitors[U.Type].Bounty));
				EffectAt(Cue::Pop,U.Pos,U.Pos,U.Type,.39f);
			}
			else if (U.Along >= Road.Length)
			{
				if (!Tune.Invincible) Life = std::max(0,Life-Visitors[U.Type].Leak);
				EffectAt(Cue::Leak,U.Pos,U.Pos,U.Type,.6f);
			}
		}
		Pack.erase(std::remove_if(Pack.begin(),Pack.end(),[this](const Unit& U){ return U.Health <= 0 || U.Along >= Road.Length; }),Pack.end());
		for (float At : Kids) Spawn(Kid,At);
		if (Life <= 0) { State = Phase::Lost; return; }
		if (!Pack.empty() || Sent < Total()) return;
		Saved = int((62 + Wave*5) * Tune.Income);
		for (auto& T : Towers)
		{
			if (T.Has(Guard)) Life = std::min(TankLife,Life+1+T.B/3);
			if (T.Type == Bank) Saved += int(T.Interest() * Tune.Income);
			T.Wait = T.Special = 0;
		}
		Coins += Saved;
		Surge = -1;
		State = Wave == Waves ? Phase::Won : Phase::Ready;
	}
}
