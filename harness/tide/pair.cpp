// Two people in one game of tower defense. Checks that a game survives being sent as bytes at any moment, that orders do the same everywhere,
// that coming and going leaves a good game behind, and that bytes nobody wrote don't break anything.
//   g++ -std=c++20 -O2 -pthread -I Game/Source/WipeoutBuggy harness/tide/pair.cpp $(bash harness/tide/rules.sh) -o /tmp/pair && /tmp/pair 60 1
#include "TideTogether.h"
#include <cstdio>
#include <cstdlib>
#include <random>

using namespace Tide;

static Order Any(const Match& G, std::mt19937& R, int Seat)
{
	Order O;
	const auto Spot = [&] { for (int I = 0; I < 30; ++I) { const Point P{ 110.f+float(R()%1280), 178.f+float(R()%735) }; if (G.Ground(P) == Site::Clear) return P; } return Point{ 700,500 }; };
	const auto Tower = [&] { return G.Built() ? G.Towers[R()%size_t(G.Built())].Pos : Point{ 1,1 }; };
	switch (R()%22)
	{
	case 0: case 1: case 2: case 3: O.What = Order::Build; O.A = int(R()%Tide::Kinds); O.At = Spot(); if (G.Built() && R()%2) { const Point Q = Tower(); O.At = { Q.X+100+float(R()%80), Q.Y+float(R()%60) }; } break;
	case 4: case 5: case 6: case 7: case 8: case 9: O.What = Order::Upgrade; O.At = Tower(); O.A = int(R()%2); break;
	case 10: O.What = Order::Plan; O.At = Tower(); O.A = int(R()%2); O.B = int(R()%7); break;
	case 11: O.What = R()%6 ? Order::Aim : Order::Sell; O.At = Tower(); O.A = int(R()%4); break;
	case 12: case 13: O.What = Order::Fuse; if (G.Built() > 1) { const int A = int(R()%size_t(G.Built())); O.At = G.Towers[size_t(A)].Pos; for (int B = 0; B < G.Built(); ++B) if (G.RecipeFor(A,B) >= 0) O.To = G.Towers[size_t(B)].Pos; } break;
	case 14: O.What = Order::Use; O.At = Tower(); O.A = int(R()%2); O.B = int(R()%2); break;
	case 15: O.What = Order::Backwash; break;
	case 16: O.What = Order::Hire; O.A = int(R()%Heroes); break;
	case 17: case 18: O.What = Order::Go; O.At = !G.Parcels.empty() && R()%2 ? G.Parcels[0].Pos : Spot(); break;
	case 19: O.What = Order::Steer; O.A = (int(R()%255)-127)*256 + int(R()%2); O.B = int(R()%255)-127; break;
	case 20: O.What = Order::Park; break;
	default: O.What = Order::Ascend; O.At = Tower(); break;
	}
	(void)Seat;
	return O;
}

int main(int N, char** V)
{
	const int Games = N > 1 ? std::atoi(V[1]) : 40; const unsigned First = N > 2 ? unsigned(std::atoi(V[2])) : 1;
	int Bad = 0, Sent = 0, Refused = 0, Waves = 0, Merged = 0, Legendary = 0; size_t Most = 0, Sum = 0;
	for (int Number = 0; Number < Games; ++Number)
	{
		std::mt19937 R(First*7919+unsigned(Number));
		Match A;
		A.Tune.Income = Number%3 ? 1.f : 30.f; A.Tune.Damage = Number%2 ? 1.f : 3.f; A.Tune.Invincible = Number%5 == 0;
		A.Begin(int(R()%Maps),int(R()%Levels),Number%4 ? 0 : int(R()%Twisted),unsigned(R()));
		A.Hire(int(R()%Heroes),A.Door());
		// Somebody comes in, some while the first wave runs.
		const int Comes = int(R()%3000); int Wanted = int(R()%Heroes);
		Match B = A;
		bool bGood = true;
		for (int T = 0; T < 60*240 && bGood && !A.Finished(); ++T)
		{
			if (T == Comes) { Order O; O.What = Order::Join; O.A = Wanted; if (Obey(A,O,1) < 0 || Obey(B,O,1) < 0 || A.Seats != 2 || A.Hired(1) < 0 || A.Towers[size_t(A.Hired(1))].Star == A.Towers[size_t(A.Hired(0))].Star) { std::printf("game %d: nobody could join\n",Number); bGood = false; } }
			if (R()%40 == 0) { const int Seat = A.Seats > 1 ? int(R()%2) : 0; const Order O = Any(A,R,Seat); const int X = Obey(A,O,Seat), Y = Obey(B,O,Seat); if (X != Y) { std::printf("game %d: order %d gave %d and %d\n",Number,O.What,X,Y); bGood = false; } }
			if (A.State == Phase::Ready && R()%90 == 0)
			{
				Order O;
				if (A.Choosing()) { O.What = Order::Take; O.A = int(R()%3); Obey(A,O,0); Obey(B,O,0); }
				for (int S = 0; S < A.Seats; ++S) while (A.TalentWaiting(S) >= 0) { O.What = Order::Talent; O.A = A.TalentWaiting(S); O.B = int(R()%2); Obey(A,O,S); Obey(B,O,S); }
				O = Order(); O.What = Order::Send; if (Obey(A,O,0) != Obey(B,O,0)) bGood = false; else ++Waves;
			}
			A.Tick(); B.Tick();
			// From time to time the second game is thrown away and comes back out of bytes.
			if (R()%400 == 0)
			{
				const auto Bytes = Snapshot::Take(A); Most = std::max(Most,Bytes.size()); Sum += Bytes.size(); ++Sent;
				Match New;
				if (!Snapshot::Put(New,Bytes)) { std::printf("game %d: refused its own bytes\n",Number); bGood = false; }
				if (Snapshot::Take(New) != Bytes) { std::printf("game %d: different bytes after a round trip\n",Number); bGood = false; }
				B = New;
				// Broken ones must not get in or break anything.
				auto Broken = Bytes; for (int I = 0; I < 3; ++I) Broken[R()%Broken.size()] = uint8_t(R()); if (R()%3 == 0) Broken.resize(R()%Broken.size());
				Match Odd; if (!Snapshot::Put(Odd,Broken)) ++Refused; else for (int I = 0; I < 120; ++I) Odd.Tick();
			}
			if (T%60 == 0 && Snapshot::Sum(A) != Snapshot::Sum(B)) { std::printf("game %d: not the same any more after %d steps, wave %d\n",Number,T,A.Wave); bGood = false; }
			if (T == Comes+6000 && A.Seats > 1)
			{
				const int Goes = int(R()%2); A.Leave(Goes); B.Leave(Goes);
				if (A.Seats != 1 || A.Hired(0) < 0 || A.Hired(1) >= 0 || A.Built()+1 != int(A.Towers.size())) { std::printf("game %d: leaving left a mess\n",Number); bGood = false; }
			}
		}
		for (const auto& T : A.Towers) { Merged += T.Merge >= 0; Legendary += T.bLegend; }
		Bad += !bGood;
	}
	std::printf("%d games, %d waves, %d sent as bytes (%zu on average, %zu at most), %d broken ones refused, %d merged and %d legends at the end, %d bad\n",Games,Waves,Sent,Sent ? Sum/size_t(Sent) : 0,Most,Refused,Merged,Legendary,Bad);
	return Bad ? 1 : 0;
}
