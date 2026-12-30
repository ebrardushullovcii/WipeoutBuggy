// The match itself: money, waves, steps, winning and losing. Towers, riders and islands have files of their own.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	float Distance(Point A, Point B) { const Point D = A-B; return std::sqrt(D.X*D.X + D.Y*D.Y); }
	static float Segment(Point P, Point A, Point B)
	{
		const Point D = B-A, E = P-A;
		return Distance(P, A + D * std::clamp((D.X*E.X + D.Y*E.Y) / std::max(.01f, D.X*D.X+D.Y*D.Y), 0.f, 1.f));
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
			(.46f + .17f*Level + .03f*Map) * Tune.Health;
		U.Trick = 3.f;
		Pack.push_back(U);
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
			if (U.Health > 0) Trick(U, Dt, Kids);
			const float Pace = PaceOf(U);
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
