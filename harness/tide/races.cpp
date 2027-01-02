// A robot at the wheel drives every race course of every island, on an empty island and between towers, and the rules around races are checked. No Unreal needed.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
using namespace Tide;

namespace
{
	int Failed = 0;
	void Want(bool bIs, const char* What, int Map = -1, int Which = -1) { if (!bIs) { ++Failed; std::printf("FAILED: %s (%s, course %d)\n",What,Map < 0 ? "-" : Islands[Map].Name,Which); } }
	constexpr double Step = 1/60.;
	/** With a robot at the wheel until this try is over. */
	void Race(Match& G, float Skill = 1)
	{
		Pilot P; Wheels Car = OwnWheels(); Car.Grip *= Skill; Car.Top *= Skill;
		for (int I = 0; I < 60*120 && G.Race.Driving(); ++I)
		{
			const Structure& T = G.Towers[size_t(G.Hired())];
			if (G.Race.Now == Derby::Stage::Racing) P.Look(G.Race.Track,G.Race.Next,T.Pos,T.Heading,T.Pace,Car,float(Step));
			if (P.bLost) { G.Back(); P.Again(G.Race.Track,G.Race.Next); continue; }
			G.Steer(P.Gas*(Skill < 1 ? Skill : 1.f),P.Turn,P.bBoost && Skill >= 1);
			G.Advance(Step);
		}
	}
	/** Towers on a third of all the places there are, so that no lawn is empty. */
	void Crowd(Match& G, unsigned Seed)
	{
		G.Coins = 1000000;
		for (int I = 0; I < 260; ++I) { Seed = Seed*1664525u + 1013904223u; const Point P{ float(60+(Seed>>8)%1380),float(130+(Seed>>20)%840) }; if (G.Ground(P) == Site::Clear) G.Build(int((Seed>>4)%Kinds),P); }
	}
	void Ready(Match& G, int Map, unsigned Seed = 77) { G.Begin(Map,1,0,Seed); G.Hire(0,G.Door()); G.Kindle(true); }
}

int main()
{
	float Least = 9, Most = 0; int Driven = 0, Walled = 0, Medals[4] = {};
	for (int M = 0; M < Maps; ++M)
	{
		const auto& All = CoursesOn(M);
		Want(All.size() == CoursesEach,"three courses",M);
		for (int K = 0; K < int(All.size()); ++K) for (int Full = 0; Full < 2; ++Full)
		{
			Match G; Ready(G,M);
			if (Full) Crowd(G,unsigned(M*31+K));
			const Wheels Real = RealWheels(26); // it's narrower, and the one the game uses
			if (!G.LineUp(K)) { bool bAny = false; for (int J = 0; J < CoursesEach; ++J) bAny |= G.LineUp(J) || G.LineUp(J,&Real); Want(Full,"a race that can begin",M,K); Walled += !bAny; continue; } // towers may wall one in, and very rarely all three
			Want(G.Race.Track.Gates.size() >= (Full ? 3u : All[size_t(K)].Gates.size()),"enough gates",M,K);
			Race(G);
			const float Ratio = G.Race.Took/(G.Race.Par[0]/Derby::Pars[0]);
			++Medals[int(G.Race.Last)]; ++Driven;
			std::printf("%-16s %-20s %s %2d towers  %2d gates %4.0f  %5.2f s, gold %5.2f  x%.2f  %s\n",Islands[M].Name,G.Race.Track.Name,Full ? "full " : "empty",G.Built(),int(G.Race.Track.Gates.size()),G.Race.Track.Length,G.Race.Took,G.Race.Par[0],Ratio,G.Race.Last == Medal::Gold ? "gold" : G.Race.Last == Medal::Silver ? "silver" : G.Race.Last == Medal::Bronze ? "bronze" : "NO MEDAL");
			Want(G.Race.Last != Medal::None,Full ? "driven in time between towers" : "driven in time",M,K);
			if (G.Race.Took > 0) { Least = std::min(Least,Ratio); Most = std::max(Most,Ratio); }
		}
	}
	std::printf("%d races, %.2f to %.2f of the time a good driver needs: %d gold, %d silver, %d bronze\n",Driven,Least,Most,Medals[3],Medals[2],Medals[1]);

	Want(Walled <= Maps*CoursesEach/40,"a way between the towers");

	// What the rules promise.
	{
		Match G; Ready(G,0); const int Coins = G.Coins, Charge = G.Charge, Life = G.Life;
		Want(G.LineUp(0),"begin");
		for (int I = 0; I < 60*200 && G.Race.Driving(); ++I) { G.Steer(0,0,false); G.Advance(Step); }
		Want(!G.Race.Driving() && G.Race.Last == Medal::None,"a car that stands still ends its race by itself");
		Want(G.Coins == Coins && G.Charge == Charge && G.Life == Life && G.Race.Power == Spoils::Count,"losing costs nothing");
		Want(G.Race.Left == Derby::Tries-1 && G.LineUp(1),"another try, and another course");
		G.Quit(); Want(!G.Race.Driving() && G.State == Phase::Ready,"giving up");
		Want(G.LineUp(2) && G.Send() && !G.Race.Lit() && G.State == Phase::Running,"the next wave comes even during a race, and ends it");
		G.Advance(1);
	}
	{
		// Every prize does something, and only once.
		bool Seen[int(Spoils::Count)] = {};
		for (unsigned S = 1; S < 40; ++S) for (int K = 0; K < CoursesEach; ++K)
		{
			Match G; Ready(G,0,S); const Spoils P = G.Race.Prize[K]; if (Seen[int(P)]) continue;
			Seen[int(P)] = true;
			const int Coins = G.Coins, Charge = G.Charge;
			G.LineUp(K); Race(G);
			if (P == Spoils::Sea) Want(G.Charge > Charge,"the Backwash fills");
			else if (P == Spoils::Purse) Want(G.Coins > Coins,"XP");
			else Want(G.Race.Power == P && G.Race.Much > 0,"something for the next wave");
			const int Now = G.Coins+G.Charge;
			if (G.LineUp(K)) { Race(G,.8f); Want(G.Race.Best != Medal::Gold || G.Coins+G.Charge >= Now,"no worse after another try"); }
			Want(!G.LineUp((K+1)%CoursesEach),"one course a break");
		}
		for (bool b : Seen) Want(b,"every prize is given");
	}
	{
		Match G; G.Begin(0,1,0,5); G.Hire(0,G.Door()); G.Tune.Invincible = true;
		for (int W = 1; W <= 9; ++W) { G.Send(); for (int I = 0; I < 60*400 && G.State == Phase::Running; ++I) { G.Pack.clear(); G.Advance(.1); } Want(G.Race.Lit() == (W%3 == 0),"a race after every third wave"); while (G.Choosing()) G.Take(0); }
	}
	{
		// The driver's spot was worth some thought, so a race gives it back.
		Match G; Ready(G,2);
		Point Spot{}; for (float X = 300; X < 1200 && Spot.X == 0; X += 40) if (const Point P{ X,540 }; Distance(P,G.Towers[size_t(G.Hired())].Pos) > 200 && G.Go(P)) Spot = G.Towers[size_t(G.Hired())].Goto;
		for (int I = 0; I < 60*30; ++I) G.Advance(Step);
		Spot = G.Towers[size_t(G.Hired())].Pos;
		Want(G.LineUp(0),"a race from that spot"); Race(G);
		for (int I = 0; I < 60*60; ++I) G.Advance(Step);
		Want(Distance(G.Towers[size_t(G.Hired())].Pos,Spot) < 60,"home again after a race");
	}
	{
		// Rings on the road: driving through one makes the towers around it hurry, and a missed one costs nothing.
		Match G; Ready(G,0); Crowd(G,5); G.Tune.Invincible = true; G.Send();
		int Lit = 0, Hit = 0; bool bHurry = false;
		for (int I = 0; I < 60*120 && G.State == Phase::Running; ++I)
		{
			const bool bWas = G.Hoop.Lit();
			if (bWas && !Hit) { Structure& T = G.Towers[size_t(G.Hired())]; T.Pos = T.Goto = G.Hoop.Pos; }
			G.Advance(Step);
			Lit += !bWas && G.Hoop.Lit();
			if (bWas && !G.Hoop.Lit() && G.Hoop.Row > 0) { ++Hit; for (const auto& T : G.Towers) bHurry |= T.Star < 0 && T.Hurry > 1; }
			G.Pack.resize(std::min<size_t>(G.Pack.size(),1));
		}
		Want(Lit > 0 && Hit > 0 && bHurry,"a ring makes the towers hurry");
		Match H; Ready(H,0); H.Send(); H.Tune.Rings = 0; H.Hoop.Left = 5; H.Advance(Step); Want(!H.Hoop.Lit(),"no rings when they're switched off");
	}
	{
		// At the wheel: roaring past a dazed tower wakes it, and every surfer in a row gets hit harder than the one before. A click alone does neither.
		for (const bool bWheel : { true, false })
		{
			Match G; Ready(G,0); Crowd(G,5); G.Tune.Invincible = true; G.Tune.Rings = 0; G.Send(); G.Advance(Step);
			Structure& Car = G.Towers[size_t(G.Hired())];
			Structure* Dazed = nullptr;
			for (auto& T : G.Towers) if (T.Star < 0) for (int A = 0; A < 16 && !Dazed; ++A) { const Point P = T.Pos + Point{ std::cos(A*.3927f),std::sin(A*.3927f) }*(DriveWide+45); if (G.Rolls(P)) { Dazed = &T; Car.Pos = Car.Goto = P; } }
			if (!Dazed) { Want(false,"a tower the car can drive past"); continue; }
			Dazed->Asleep = 20; Car.bWheel = bWheel; Car.Pace = 200; Car.bDrives = false;
			G.Advance(Step);
			Want((Dazed->Asleep <= 0) == bWheel,bWheel ? "driving past a dazed tower wakes it" : "clicking past a dazed tower lets it sleep");
		}
		Match G; Ready(G,0); G.Tune.Invincible = true; G.Tune.Rings = 0; G.Send();
		for (int I = 0; I < 60*60 && (G.Pack.empty() || G.Pack[0].Along < 200); ++I) G.Advance(Step);
		double Harm[5] = {};
		for (int N = 0; N < 5 && !G.Pack.empty(); ++N)
		{
			// Again and again the same one in the same place, so that nothing else makes a difference.
			Structure& Car = G.Towers[size_t(G.Hired())];
			G.Pack.resize(1); Unit& U = G.Pack[0];
			U.Hit = U.Held = U.Slow = U.Weak = 0; U.Health = 10000; U.Armour = 0; U.Along = 200; U.Pos = G.Roads[size_t(U.Way)].At(200);
			Car.Pos = Car.Goto = U.Pos; Car.bWheel = true; Car.Pace = 200; Car.Fuel = 1; Car.Asleep = 0;
			G.Advance(Step);
			Harm[N] = 10000-double(G.Pack[0].Health);
		}
		if (!(Harm[4] > Harm[0]*1.15)) std::printf("%.0f %.0f %.0f %.0f %.0f\n",Harm[0],Harm[1],Harm[2],Harm[3],Harm[4]);
		Want(Harm[0] > 0 && Harm[4] > Harm[0]*1.15,"the fifth surfer in a row gets hit harder than the first");
	}
	std::printf(Failed ? "%d FAILED\n" : "All right\n",Failed);
	return Failed != 0;
}
