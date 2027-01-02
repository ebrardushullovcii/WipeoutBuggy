// The boss of the week and the time trials: what the date brings, and what is different in such a match.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>
#include <numeric>

namespace Tide
{
	const Colossus Colossi[Giants] = {
		{ "The night bus", "A whole busload gets off", "Keep something for big crowds. They all get off in one place." },
		{ "The flying captain", "He calls his squadron", "He never lands by himself. Fans, lightning and lighthouses reach him." },
		{ "The mother of sharks", "She dives far ahead", "Don't put everything at the start. She skips a good part of the road." },
		{ "The long board", "He slams his board down", "Towers around him fall asleep. Spread them, or keep Max Volume near." },
		{ "The iron lord", "His shell hardens", "He gets used to whatever hurt him most. Mix your towers." },
		{ "Mother goose", "She lays a whole nest", "Every egg that hatches heals her. Break them first." },
		{ "The moving company", "He packs your best towers", "Send your driver to unpack them, and don't count on one tower." },
		{ "Grandfather clock", "He turns back time", "Stop him while he winds up, or he gets his last seconds back." },
		{ "The gas giant", "A new ring of junk", "Every hit breaks one piece, so many small hits help. She eats surfers to heal." },
		{ "The king of the sea", "He borrows a trick", "First kites, then suitcases, then a harder shell. Have a bit of everything." }
	};

	float GiantNeeds[GiantTiers] = { 7000, 25000, 71000, 150000, 275000 };
	float GiantOwn[Giants] = { 1.9f, .75f, .87f, 1.5f, 1.38f, 1.2f, 1.45f, 2.3f, 1.2f, 1.95f };

	namespace
	{
		/** A giant goes round and round on one road, so only islands with one are his. */
		const std::vector<int>& OneRoad()
		{
			static const std::vector<int> All = [] { std::vector<int> Found; for (int M = 0; M < Throne; ++M) if (Islands[M].Roads.size() == 1) Found.push_back(M); return Found; }();
			return All;
		}
		int Turn(int Number, int Count, int Step, int From)
		{
			while (Count > 1 && std::gcd(Step,Count) != 1) ++Step;
			const int N = ((Number % Count) + Count) % Count;
			return (From + N*Step) % Count;
		}
		unsigned Mix(unsigned D) { D *= 2654435761u; D ^= D >> 15; D *= 2246822519u; return D ^ D >> 13; }
		void Count(Set& S)
		{
			S.Count = 0; S.Coming.clear(); S.Boss = -1;
			for (const Group& G : S.Groups)
			{
				S.Count += G.Count;
				auto Known = std::find_if(S.Coming.begin(),S.Coming.end(),[&G](const Set::Some& K) { return K.Type == G.Type; });
				if (Known == S.Coming.end()) S.Coming.push_back({ G.Type,G.Count }); else Known->Count += G.Count;
				if (G.Type >= Van) S.Boss = std::max(S.Boss,G.Type);
			}
			S.Lead = S.Boss >= 0 ? S.Boss : S.Groups.front().Type;
		}
	}

	Contest GiantOn(int Week, bool bLarge)
	{
		Contest C;
		C.What = Show::Giant; C.Number = Week; C.bLarge = bLarge;
		// Bosses and islands go through their own orders, so every boss gets to every island before anything repeats.
		const auto& Roads = OneRoad();
		const int Many = int(Roads.size()), Round = Week >= 0 ? Week/Giants : -((Giants-1-Week)/Giants);
		C.Boss = Van + Turn(Week,Giants,3,0);
		C.Map = Roads[size_t(Turn(Week + Round,Many,4,1))];
		C.Seed = Mix(unsigned(Week)*2u + 11u) | 1u;
		auto All = std::make_shared<std::vector<Set>>();
		for (int W = 1; W <= GiantWaves; ++W)
		{
			Set S = WaveAt(W,C.Map);
			// The island's own bosses have the week off.
			S.Groups.erase(std::remove_if(S.Groups.begin(),S.Groups.end(),[](const Group& G) { return G.Type > Van || (G.Type == Van && G.Count == 1); }),S.Groups.end());
			for (Group& G : S.Groups) if (G.Type == Van) G = { Carrier, G.Count*4, 1.2f, G.At };
			if (S.Groups.empty()) S.Groups.push_back({ Surfer, 10+W, .8f });
			if (W % GiantEvery == 0) { S.Groups.insert(S.Groups.begin(),{ C.Boss, 1, 1, 3 }); S.Name = Colossi[C.Boss-Van].Name; }
			else if (W == 10 || W == 20) S.Name = "The little brothers";
			Count(S);
			All->push_back(std::move(S));
		}
		C.Waves = All;
		return C;
	}

	Contest TrialOn(int Number)
	{
		Contest C;
		C.What = Show::Trial; C.Number = Number;
		C.Map = Turn(Number,Throne,5,3);
		C.Driver = Turn(Number,Heroes,4,1);
		C.Seed = Mix(unsigned(Number)*2u + 7u) | 1u;
		// Eight kinds of towers: one against crowds, one against flyers, one against the strong, and five more.
		unsigned D = C.Seed, Got = 0;
		const auto Next = [&D](int Many) { D = D*1664525u + 1013904223u; return int((D >> 12) % unsigned(Many)); };
		constexpr int Crowds[] = { Cannon, Zap, Whirlpool, Ramp }, High[] = { Fan, Light, Zap }, Strong[] = { Crab, Urchin, Ice, Cannon };
		Got |= 1u << Crowds[Next(4)]; Got |= 1u << High[Next(3)]; Got |= 1u << Strong[Next(4)];
		const auto Has = [&Got] { int N = 0; for (int K = 0; K < Kinds; ++K) N += Got >> K & 1; return N; };
		// The bank takes too long to pay off against the clock.
		while (Has() < TrialKinds) if (const int K = Next(Kinds); K != Bank) Got |= 1u << K;
		C.Banned = ((1u << Kinds)-1) & ~Got;
		auto All = std::make_shared<std::vector<Set>>();
		for (int W = 1; W <= TrialWaves; ++W)
		{
			Set S = WaveAt(W+TrialSkips,C.Map);
			for (Group& G : S.Groups) { G.Gap *= .75f; G.At *= .75f; }
			Count(S);
			All->push_back(std::move(S));
		}
		C.Waves = All;
		return C;
	}

	static float Lasts(const Set& S) { float T = 0; for (const Group& G : S.Groups) T = std::max(T,G.At + float(G.Count-1)*G.Gap); return T; }
	float Quickest(const Contest& C)
	{
		if (!C.Waves) return 0;
		float T = 0;
		for (const Set& S : *C.Waves) T += Lasts(S);
		// The last ones still have to be beaten, about half way up the road.
		Trail R; R.Layout(C.Map,0);
		return T + R.Length*.5f / (80*Islands[C.Map].Pace);
	}
	float MedalTime(const Contest& C, Medal M)
	{
		const float T = Quickest(C);
		return M == Medal::Gold ? std::ceil(T*1.25f) : M == Medal::Silver ? std::ceil(T*1.6f) : 1.e6f;
	}
	Medal MedalFor(const Contest& C, float Seconds) { return Seconds <= 0 ? Medal::None : Seconds <= MedalTime(C,Medal::Gold) ? Medal::Gold : Seconds <= MedalTime(C,Medal::Silver) ? Medal::Silver : Medal::Bronze; }

	// ---------------------------------------------------------------- in the match

	void Match::Enter(const Contest& C)
	{
		Fair = C;
		if (!Fair.On()) return;
		Banned |= Fair.Banned;
		if (Fair.Giant()) Life = Full = GiantLives;
		if (Fair.Trial()) { Life = Full = TrialLives; Coins = TrialCoins; }
	}
	const Set& Match::Bill(int Number) const
	{
		return Fair.Waves && !Fair.Waves->empty() ? (*Fair.Waves)[size_t(std::clamp(Number,1,int(Fair.Waves->size()))-1)] : WaveAt(Number,Map);
	}
	float Match::Follows() const
	{
		if (Wave >= Last() || Special.Count) return -1;
		if (Fair.Trial()) return Fair.bHurry ? 0.f : -1.f;
		// While the giant is there the others keep coming, until the next tier would be due.
		return Fair.Giant() && Fair.Id && (Wave+1) % GiantEvery ? 9.f : -1.f;
	}
	bool Match::CanHurry() const { return Fair.Trial() && State == Phase::Running && Sent >= Total() && Wave < Last() && !Fair.bHurry && !Special.Count; }
	bool Match::Hurry()
	{
		if (!CanHurry()) return false;
		Fair.bHurry = true;
		return true;
	}
	float Match::TrialTime() const { return Fair.Clock + float(Book.Leaked*TrialFine); }

	void Match::Rise(Unit& U)
	{
		const int Tier = Fair.Tier();
		U.Titan = Tier;
		Fair.Id = U.Id; Fair.Laps = 0; Fair.Left = 1; Fair.Used = 0; Fair.Ticks = 0; Fair.Tick = 0; Fair.Drank = Fair.Burst = 1.e6f;
		for (float& T : Fair.Took) T = 0;
		// All ten are about as hard to beat, so the boss's own health doesn't count. Each tier asks for what a good crew has by then.
		U.Health = U.Max = GiantNeeds[Tier-1] * GiantOwn[U.Type-Van] * Islands[Map].Health * Tune.Health * Tune.Giant * (Fair.bLarge ? 1.6f : 1.f);
		U.Armour = Visitors[U.Type].Armour * (1 + float(Tier)*.25f);
		if (U.Type == Gouda) U.Ring = 20 + 8*Tier;
	}
	float Match::Thick(Unit& U, int What, float Power)
	{
		if (Fair.Used && (What & Fair.Used)) Power *= .4f;
		for (int B = 0; B < 7; ++B) if (What >> B & 1) Fair.Took[B] += Power;
		return Power;
	}
	/** One of his rings has burst. */
	void Match::Burst(Unit& U)
	{
		const int Tier = U.Titan, Ring = U.Stage;
		const auto Call = [&](int Type, int Count, float Gap) { for (int I = 0; I < Count; ++I) Coming.push_back({ Type, U.Along - 30 - float(I)*Gap, U.Way }); };
		const auto Pack_ = [&](int Count)
		{
			for (; Count > 0; --Count)
			{
				Structure* Best = nullptr;
				for (auto& T : Towers) if (T.Star < 0 && !T.bPacked && !T.Steady && !T.Has(Decoy) && (!Best || T.Paid > Best->Paid)) Best = &T;
				if (!Best) return;
				Best->Asleep = 9; Best->bPacked = true;
				EffectAt(Cue::Doze,U.Pos,Best->Pos,U.Type,.8f);
			}
		};
		const auto Harden = [&]
		{
			int Most = 0;
			for (int B = 1; B < 7; ++B) if (Fair.Took[B] > Fair.Took[Most]) Most = B;
			Fair.Used = 1 << Most;
			for (float& T : Fair.Took) T = 0;
		};
		if (U.Plan) Break(U,false);
		Fair.Burst = 0;
		switch (U.Type)
		{
		case Van: Call(Surfer,6+3*Tier,22); Call(Kid,4+2*Tier,26); break;
		case Captain: Call(Kite,3+2*Tier,34); break;
		case Shark:
		{
			const float To = std::min(Roads[size_t(U.Way)].Length-90, U.Along + Roads[size_t(U.Way)].Length*.12f);
			Brace(U,Dive,Roads[size_t(U.Way)].At(To),To);
			Call(Roller,1+Tier,40);
			break;
		}
		case Giant: Daze(U,270,2.5f+.4f*float(Tier),99); Call(Heavy,1+Tier,50); break;
		case Thermidor: Harden(); Call(Pans,Tier,55); break;
		case Brenda: for (int I = 0; I < 3+Tier; ++I) Coming.push_back({ Egg, U.Along - 50 - float(I)*36, U.Way }); break;
		case Baggage: Pack_(1 + Tier/2); Call(Carrier,1+Tier/2,60); break;
		case Klaus: Call(Balloon,1+Tier/2,60); Brace(U,Midnight,U.Pos); break;
		case Gouda: U.Ring = 20 + 8*Tier; Call(Rubber,4+2*Tier,28); break;
		case King:
			if (Ring == 1) Call(Kite,4+2*Tier,34);
			else if (Ring == 2) Pack_(1 + Tier/2);
			else { Harden(); Call(Leader,2,60); Call(Kid,6+2*Tier,26); }
			break;
		default: break;
		}
	}
	/** Twice a second, as long as he's there. */
	void Match::Loom(Unit& U, float Dt)
	{
		Fair.Drank += Dt; Fair.Burst += Dt;
		Fair.Left = std::min(Fair.Left,std::max(0.f,U.Health/U.Max));
		if ((Fair.Tick -= Dt) > 0) return;
		Fair.Tick = .5f;
		Fair.Was[Fair.Ticks++ % 10] = U.Health;
	}
	/** Something of his goes his way: time turned back, an egg that hatches, a surfer eaten. */
	void Match::Mend(Unit* U, float Share)
	{
		if (!Fair.Id) return;
		if (!U) for (Unit& F : Pack) if (F.Id == Fair.Id) U = &F;
		if (!U || U->Health <= 0) return;
		const float Had = U->Health;
		if (Share > 0) U->Health += U->Max*Share;
		else if (Fair.Ticks >= 10) U->Health = std::max(U->Health,Fair.Was[Fair.Ticks % 10]); // five seconds ago
		// A ring that has burst stays burst.
		U->Health = std::min(U->Health,U->Max*(1 - .25f*float(U->Stage)));
		U->Health = std::max(U->Health,Had);
		if (U->Health > Had) EffectAt(Cue::Horn,U->Pos,U->Pos,U->Type,.5f);
	}
	int Match::Thirst(const Unit& U) const { return int(std::ceil((3 + 2*float(U.Titan) + 2*float(Fair.Laps)) * Tune.Thirst * (Fair.bLarge ? 1.4f : 1.f) * (.4f + .6f*U.Health/U.Max))); }
	/** At the tank he drinks, and then he comes round again. */
	bool Match::Gulp(Unit& U)
	{
		if (!U.Titan) return false;
		const int Takes = Thirst(U);
		if (!Tune.Invincible) Life = std::max(0,Life-Takes);
		Book.Leaked += Takes;
		++Fair.Laps; Fair.Drank = 0; Fair.Sip = Takes;
		EffectAt(Cue::Leak,U.Pos,U.Pos,U.Type,.9f,float(Takes));
		U.Along = U.Far = U.Stuck = U.Held = U.Slow = U.Soft = 0; U.Stray = {}; U.Ashore = false; U.Plan = NoMove; U.Wind = 0; U.Trick = 4; U.Washed = true;
		U.Pos = Roads[size_t(U.Way)].At(0);
		return true;
	}
	/** Beaten. He leaves something behind, and the next tier is a few waves away. */
	void Match::Bow(Unit& U)
	{
		if (!U.Titan || U.Id != Fair.Id) return;
		Coins += int(float(GiantPays(U.Titan)) * Pay());
		Life = std::min(Full,Life+GiantHeals);
		++Fair.Beaten; Fair.Id = 0; Fair.Left = Fair.Beaten < GiantTiers ? 1.f : 0.f; Fair.Used = 0;
	}
}
