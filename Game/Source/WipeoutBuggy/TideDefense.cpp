// The match itself: money, waves, steps, winning and losing. Towers, riders and islands have files of their own.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	void Match::Begin(int Which, int Difficulty)
	{
		const Rules Settings = Tune;
		*this = Match();
		Tune = Settings;
		Map = std::clamp(Which, 0, Maps-1);
		Level = std::clamp(Difficulty, 0, Levels-1);
		for (int I = 0; I < int(Islands[Map].Roads.size()); ++I) { Roads.emplace_back(); Roads.back().Layout(Map,I); }
		Road = Roads.front();
		Life = Full = Grades[Level].Lives;
		Coins = Grades[Level].Coins;
	}
	const Set& Match::Next() const { return WaveAt(Wave + (State == Phase::Ready ? 1 : 0), Map); }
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
	bool Match::Send()
	{
		if (State != Phase::Ready || Roads.empty()) return false;
		State = Phase::Running;
		++Wave; Sent = Turn = 0; WaveAge = 0;
		Out.assign(Next().Groups.size(), 0);
		return true;
	}
	void Match::Skip(int Number)
	{
		Pack.clear(); Effects.clear(); Surge = -1;
		State = Phase::Ready; Life = Full;
		Wave = std::max(Number, 1)-1;
	}
	Site Match::Ground(Point P) const
	{
		if (Inland(Map,P) < 48 || P.Y < 177 || P.Y > 914) return Site::Beach;
		if (From(P) < 76 || Distance(P,Road.Nodes.back()) < 123) return Site::Road;
		for (const Pool& W : Islands[Map].Pools) if (Distance(P,W.At) < W.Radius + 30) return Site::Water;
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
	bool Match::Ring()
	{
		if (State != Phase::Running || Charge < 30 || Surge >= 0) return false;
		Charge = 0;
		for (auto& U : Pack) U.Washed = false;
		Surge = 0;
		for (const Trail& T : Roads) Surge = std::max(Surge, T.Length);
		EffectAt(Cue::Horn,Road.Nodes.back(),Road.Nodes.back(),0,.7f);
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
				++Out[I]; ++Sent;
			}
		}
	}
	void Match::Spawn(int Type, float Along, int Which)
	{
		const int Count = int(Roads.size());
		Unit U;
		U.Type = Type;
		U.Way = Which >= 0 ? Which % Count : Dry() >= 0 ? Dry() : Turn % Count;
		// Side by side, so that a crowd is a crowd and not one long caterpillar. Bosses keep to the middle.
		constexpr float Lanes[] = { -20, 20, 0 };
		U.Lane = U.Boss() ? 0.f : Lanes[Turn / Count % 3];
		++Turn;
		const Trail& R = Roads[U.Way];
		U.Along = std::clamp(Along,0.f,R.Length-1);
		U.Pos = R.At(U.Along) + R.Side(U.Along) * U.Lane;
		U.Health = U.Max = Visitors[Type].Health * Growth(Wave, U.Boss()) * Grades[Level].Health * Islands[Map].Health * Tune.Health;
		U.Trick = 3.f;
		Pack.push_back(U);
	}

	/** Riders who stand in each other push apart, one forward as much as the other back, so a held up crowd stays one you can count. */
	void Match::Elbow(float Dt)
	{
		constexpr float Most = 62, Edge = 34;
		Queue.clear();
		for (Unit& U : Pack) if (U.Health > 0) Queue.push_back(&U);
		std::sort(Queue.begin(), Queue.end(), [](const Unit* A, const Unit* B)
		{
			return A->Way != B->Way ? A->Way < B->Way : A->Along != B->Along ? A->Along < B->Along : A < B;
		});
		for (size_t I = 0; I < Queue.size(); ++I)
			for (size_t J = I+1; J < Queue.size() && Queue[J]->Way == Queue[I]->Way && Queue[J]->Along - Queue[I]->Along < Most; ++J)
			{
				Unit& Back = *Queue[I];
				Unit& Front = *Queue[J];
				const float Room = std::min(Most, (Width(Back.Type) + Width(Front.Type)) * .36f);
				const float A = std::max(0.f, Front.Along - Back.Along), L = Front.Lane - Back.Lane;
				const float D = std::sqrt(A*A + L*L);
				if (D >= Room) continue;
				const float Push = std::min(70.f, (Room-D)*5) * Dt;
				const float X = D < 1 ? .8f : A/D, Y = D < 1 ? (J%2 ? .6f : -.6f) : L/D;
				if (!Back.Boss()) { Back.Along = std::max(0.f, Back.Along - X*Push); Back.Lane = std::clamp(Back.Lane - Y*Push, -Edge, Edge); }
				if (!Front.Boss()) { Front.Along += X*Push; Front.Lane = std::clamp(Front.Lane + Y*Push, -Edge, Edge); }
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

	void Match::Step(float Dt)
	{
		Time += Dt;
		for (auto& FX : Effects) FX.Life -= Dt;
		Effects.erase(std::remove_if(Effects.begin(), Effects.end(), [](const Effect& E){ return E.Life <= 0; }), Effects.end());
		for (auto& T : Towers) T.Kick = std::max(0.f, T.Kick-Dt);
		if (State != Phase::Running) return;
		WaveAge += Dt;
		if (Sent < Total()) Release();
		const float Was = Surge;
		if (Surge >= 0) Surge -= 1550*Dt;
		std::vector<Young> Kids;
		for (Unit& U : Pack)
		{
			U.Age += Dt; U.Flash -= Dt; U.Wet -= Dt; U.Slow -= Dt; U.Held -= Dt; U.Hot -= Dt;
			if (U.Hot > 0) U.Health -= 9*Dt;
			if (U.Health > 0) Trick(U, Dt, Kids);
			const float Pace = PaceOf(U);
			const float Drift = U.Held > 0 ? 1 - U.Mood() : U.Slow > 0 ? .56f : 1.f;
			const float Before = U.Along;
			U.Along += Pace * Drift * Dt;
			if (!U.Washed && Was >= Before && Surge < U.Along)
			{
				U.Washed = true;
				U.Health -= 42 + 9*Wave; U.Wet = 5.f;
				U.Along = std::max(0.f, U.Along - (U.Boss() ? 45.f : 225.f));
				EffectAt(Cue::Horn,U.Pos,U.Pos,0,.38f);
			}
			const Trail& R = Roads[U.Way];
			U.Pos = R.At(U.Along) + R.Side(U.Along) * (U.Lane * std::clamp((R.Length-U.Along) / 90.f, 0.f, 1.f));
		}

		Were.clear();
		for (const Unit& U : Pack) Were.push_back(U.Along);
		for (auto& T : Towers)
		{
			T.Special -= Dt;
			T.Wait -= Dt;
			if (T.Wait <= 0) Attack(T);
		}
		for (size_t I = 0; I < Pack.size(); ++I)
			if (Unit& U = Pack[I]; U.Along < Were[I])
			{
				const float Back = (Were[I]-U.Along) * U.Mood();
				U.Along = Were[I] - Back;
				U.Shoved += Back;
			}
		Elbow(Dt);
		for (const Unit& U : Pack)
		{
			if (U.Health <= 0)
			{
				if (U.Type == Carrier) { Kids.push_back({ U.Along, U.Way }); Kids.push_back({ U.Along-68, U.Way }); }
				++Popped; Charge = std::min(30,Charge+1);
				Coins += int(std::round(Tune.Income * Visitors[U.Type].Bounty));
				EffectAt(Cue::Pop,U.Pos,U.Pos,U.Type,.39f);
			}
			else if (U.Along >= Roads[U.Way].Length)
			{
				if (!Tune.Invincible) Life = std::max(0,Life-Visitors[U.Type].Leak);
				EffectAt(Cue::Leak,U.Pos,U.Pos,U.Type,.6f);
			}
		}
		Pack.erase(std::remove_if(Pack.begin(),Pack.end(),[this](const Unit& U){ return U.Health <= 0 || U.Along >= Roads[U.Way].Length; }),Pack.end());
		for (const Young& K : Kids) Spawn(Kid,K.Along,K.Way);
		if (Life <= 0) { State = Phase::Lost; return; }
		if (!Pack.empty() || Sent < Total()) return;
		Saved = int((62 + Wave*5) * Tune.Income);
		for (auto& T : Towers)
		{
			if (T.Has(Guard)) Life = std::min(Full,Life+1+T.B/3);
			if (T.Type == Bank) Saved += int(T.Interest() * Tune.Income);
			T.Wait = T.Special = 0;
		}
		Coins += Saved;
		Surge = -1;
		State = Wave == Last() && !Endless ? Phase::Won : Phase::Ready;
	}
}
