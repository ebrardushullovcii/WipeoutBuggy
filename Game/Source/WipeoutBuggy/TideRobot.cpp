#include "TideRobot.h"
#include "TideMaker.h"
#include "TideTalents.h"
#include <algorithm>
#include <chrono>
#include <cmath>

namespace Tide
{
	void Robot::Begin(int Map, int Level, unsigned Seed)
	{
		Game = Match(); Game.Tune.Races = 0; // nobody is there to race, and finding the courses takes a while
		Game.Begin(Map, Level, 0, Seed);
		Dice.seed(Seed); Hero = Seed; Path.clear(); Ticks = 0; bStuck = false;
	}
	/** The best of a few places: near as much road as it gets, on whichever road has the least cover so far. */
	Point Robot::Spot(int Trials, float Reach)
	{
		std::vector<float> Need;
		for (const Trail& R : Game.Roads)
		{
			float Cover = 1;
			for (const Structure& T : Game.Towers) for (float S = 0; S < R.Length; S += 60) Cover += Distance(T.Pos, R.At(S)) < T.Reach();
			Need.push_back(1 / Cover);
		}
		Point Best; float Top = -1;
		for (int N = 0; N < Trials; ++N)
		{
			const float X = 128.f + float(Dice() % 1225), Y = 178.f + float(Dice() % 735);
			const Point P{ X, Y };
			if (Game.Ground(P) != Site::Clear) continue;
			float Score = 0;
			for (size_t I = 0; I < Need.size(); ++I) for (float S = 0; S < Game.Roads[I].Length; S += 30) if (Distance(P, Game.Roads[I].At(S)) < Reach * .95f) Score += Need[I];
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}
	int Robot::Main(const Structure& T)
	{
		while (Path.size() <= T.Id) Path.push_back(int(Dice() % 2));
		return Path[T.Id];
	}
	int Robot::Choose()
	{
		const size_t Count = Game.Towers.size();
		if (Count < 2 && Game.Allows(Count ? Zap : Cannon)) return Count ? Zap : Cannon;
		for (int I = 0; I < 40; ++I)
		{
			const int Type = int(Dice() % Kinds);
			if (!Game.Allows(Type) || Type == Bank) continue;
			int Alike = 0; for (const Structure& T : Game.Towers) Alike += T.Has(Type);
			if ((Alike >= 2 && I < 20) || (Type == Volume && Count < 5)) continue;
			return Type;
		}
		for (int Type = 0; Type < Kinds; ++Type) if (Game.Allows(Type)) return Type;
		return Cannon;
	}
	void Robot::Shop()
	{
		const size_t Most = size_t(4 + Game.Wave / 3);
		for (int I = 0; I < 60; ++I)
		{
			if (Game.Hired() < 0) { const int Star = int(Hero % unsigned(Heroes)); if (Game.Hire(Star, Spot(24, Cast[Star].Reach)) < 0 && Game.Hire(Star, Game.Door()) < 0) return; continue; }
			if (Game.Towers.size() < Most && !Game.Crowded())
			{
				const int Type = Choose();
				if (!Game.Afford(Game.Cost(Type))) return;
				// On a small island the first few places may all be taken.
				bool bStands = false;
				for (int Try = 1; Try <= 4 && !bStands; ++Try) bStands = Game.Build(Type, Spot(24 * Try, Kits[Type].Reach)) >= 0;
				if (bStands) continue;
			}
			int Best = -1, Way = 0, Low = 1 << 30;
			for (int J = 0; J < int(Game.Towers.size()); ++J) for (int P = 0; P < 2; ++P)
			{
				const Structure& T = Game.Towers[size_t(J)]; const Offer O = T.Next(P);
				if (O.Locked || !O.Price || O.Tier > Game.Rule().Roof || (T.Merge < 0 && P != Main(T) && (P ? T.A : T.B) < 3)) continue;
				if (const int Rank = O.Price + int(Dice() % 300); Rank < Low) { Low = Rank; Best = J; Way = P; }
			}
			if (Best < 0 || !Game.Afford(Game.Towers[size_t(Best)].Next(Way).Price) || !Game.Upgrade(Best, Way)) return;
		}
	}
	void Robot::Act()
	{
		for (int Tier = Game.TalentWaiting(); Tier >= 0; Tier = Game.TalentWaiting()) if (!Game.PickTalent(Tier, int(Dice() % TalentChoices))) break;
		if (Game.Pack.size() >= 8 && Game.Charge >= Game.SeaAt()) Game.Ring();
		for (int I = 0; I < int(Game.Towers.size()); ++I) for (int Slot = 0; Slot < 2; ++Slot)
		{
			const Structure& T = Game.Towers[size_t(I)];
			if (!Game.Ability(I, Slot) || (Slot ? T.Again : T.Ready) > 0) continue;
			const float Near = std::max(200.f, std::min(400.f, T.Reach()));
			if (std::any_of(Game.Pack.begin(), Game.Pack.end(), [&](const Unit& U) { return Distance(U.Pos, T.Pos) < Near; })) Game.Use(I, Slot);
		}
	}
	bool Robot::Go(int Count)
	{
		for (; Count > 0 && !Game.Finished() && !bStuck; --Count)
		{
			if (Game.State == Phase::Ready)
			{
				Shop(); Act();
				if (Game.Choosing()) Game.Take(int(Dice() % 3));
				if (!Game.Send()) bStuck = true;
				Ticks = 0;
				return bStuck; // buying takes as long as many steps
			}
			if (++Ticks % 15 == 0) Act();
			// With waves that don't wait for each other, this is the only time to buy anything.
			if (Ticks % 90 == 0 && Game.Rule().Nonstop) { Shop(); if (Game.Choosing()) Game.Take(int(Dice() % 3)); }
			Game.Advance(1. / 30);
			if (Ticks > 30 * 900 * (Game.Rule().Nonstop ? 20 : 1)) bStuck = true;
		}
		return Game.Finished() || bStuck;
	}

	void Robot::Help(Match& Theirs)
	{
		if (Theirs.Finished()) return;
		std::swap(Game, Theirs);
		if (Game.Choosing()) Game.Take(int(Dice() % 3));
		if (Game.State == Phase::Ready || Game.Rule().Nonstop) Shop();
		Act();
		if (Game.State == Phase::Ready) Game.Send();
		std::swap(Game, Theirs);
	}

	void Verdict::Work(double Milliseconds)
	{
		if (Drawing != Drawings) { Drawing = Drawings; Played = Won = 0; Lost = Left = 0; bPlaying = false; }
		const auto Began = std::chrono::steady_clock::now();
		while (!Done() && std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - Began).count() < Milliseconds)
		{
			// Each of them has another driver.
			if (!bPlaying) { Now.Begin(Homemade, Installed().Get(Dial::Hard), 8119u + unsigned(Played)); bPlaying = true; }
			if (!Now.Go(8)) continue;
			bPlaying = false; ++Played;
			if (Now.Won()) { ++Won; Left += float(Now.Game.Life) / float(std::max(1, Now.Game.Full)); } else Lost += float(Now.Game.Wave);
		}
	}
	int Verdict::Grade() const
	{
		if (!Done() || Drawing < 0) return -1;
		if (Won >= Games) return Left > .9f * float(Won) ? 0 : 1;
		const float Share = float(Won) / float(Games);
		return Share >= .6f ? 2 : Share >= .3f ? 3 : Won ? 4 : 5;
	}
	const char* Verdict::GradeName(int Grade)
	{
		static const char* const All[] = { "A walk on the beach", "Easy", "Just right", "Tricky", "Nasty", "Brutal" };
		return Grade < 0 || Grade > 5 ? "" : All[Grade];
	}
	const char* Verdict::GradeLine(int Grade)
	{
		static const char* const All[] = { "All robots won and hardly lost a drop.", "All robots won. Some got wet.", "Most robots won. The others want to try again.", "Some robots won. They won't stop talking about it.", "One robot won, and it was lucky.", "No robot has won this yet. Can you?" };
		return Grade < 0 || Grade > 5 ? "" : All[Grade];
	}
}
