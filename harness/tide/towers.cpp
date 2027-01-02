// Tests and measures the towers, riders and abilities of the overhead game. No Unreal needed.
//   towers              checks every tower, upgrade, merge, ability and rider
//   towers lab [seeds]  how much more a small team can take with two of each tower added, path by path and tier by tier
//   towers games [count] [level]   whole games with random line-ups, and which towers the winners had
//   towers rules [count] [level]   the same for every special rule
//   towers souvenirs [count] [level]   whole games with none, some and all of the souvenirs
//   towers days [count]   how often random line-ups win the game of the day
//   towers strength [seeds]  how strong each tower is alone, step by step, for the bars in the game: writes TideStrength.inl
//   towers merges       the same for merged pairs against the same two towers side by side
#include "TideCareer.h"
#include "TideDefense.h"
#include <random>
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include <thread>

using namespace Tide;
namespace
{
	int Failed = 0;
	void Want(bool b, const std::string& What) { if (!b) { ++Failed; std::printf("FAILED: %s\n", What.c_str()); } }

	Point Best(const Match& G, float Reach, unsigned& Dice)
	{
		Point B; float Top = -1;
		for (int I = 0; I < 90; ++I)
		{
			const auto Roll = [&Dice] { Dice = Dice*1103515245u + 12345u; return (Dice >> 9) % 100000 / 100000.f; };
			const Point P{ 128 + Roll()*1225, 178 + Roll()*735 };
			if (G.Ground(P) != Site::Clear) continue;
			float S = 0;
			for (const Trail& R : G.Roads) for (float D = 0; D < R.Length; D += 30) S += Distance(P,R.At(D)) < Reach ? 1.f : 0.f;
			if (S > Top) { Top = S; B = P; }
		}
		return B;
	}
	int Put(Match& G, int Type, int A, int B, unsigned& Dice, bool bNear = false)
	{
		Point P = Best(G,Kits[Type].Reach,Dice);
		if (bNear && !G.Towers.empty())
			for (int I = 0; I < 4000; ++I)
			{
				Dice = Dice*1103515245u + 12345u; const float X = float((Dice >> 9)%560)-280;
				Dice = Dice*1103515245u + 12345u; const float Y = float((Dice >> 9)%560)-280;
				const Point Q = G.Towers.back().Pos + Point{ X,Y };
				if (G.Ground(Q) == Site::Clear && Distance(Q,G.Towers.back().Pos) < 270) { P = Q; break; }
			}
		G.Coins = 1000000;
		const int I = G.Build(Type,P);
		if (I < 0) return I;
		// The main path last, because the side path stops at two.
		const bool bA = A >= B;
		for (int K = 0; K < (bA ? B : A); ++K) G.Upgrade(I,bA ? 1 : 0);
		for (int K = 0; K < (bA ? A : B); ++K) G.Upgrade(I,bA ? 0 : 1);
		return I;
	}
	void Drive(Match& G)
	{
		for (int I = 0; I < int(G.Towers.size()); ++I) if (G.Pack.size() > 5 || (!G.Pack.empty() && G.Pack[0].Boss())) { G.Use(I); if (G.Towers[I].Star >= 0) G.Use(I,1); }
		if (G.Pack.size() > 10) G.Ring();
	}
	void Team(Match& G, unsigned& Dice, int Tier)
	{
		Put(G,Cannon,Tier,0,Dice); Put(G,Crab,Tier,0,Dice); Put(G,Zap,Tier,0,Dice);
		if (Tier > 2) Put(G,Light,1,2,Dice);
	}
	void Spread(int Jobs, const std::function<void(int)>& Do)
	{
		std::atomic<int> Next{0};
		std::vector<std::thread> Hands;
		for (unsigned I = 0; I < std::max(1u,std::thread::hardware_concurrency()); ++I) Hands.emplace_back([&] { for (int J; (J = Next++) < Jobs;) Do(J); });
		for (auto& H : Hands) H.join();
	}

	/** Jobs and the workshop: what lasts between games. */
	void Career()
	{
		for (int B = 0; B < Benches; ++B)
		{
			Work W = 0;
			for (int N = 1; N <= BenchSteps; ++N) { W = With(W,B,N); Want(Bought(W,B) == N, "bench " + std::to_string(B) + " remembers its steps"); }
			Want(Spent(W) == BenchCost[0]+BenchCost[1]+BenchCost[2], "bench " + std::to_string(B) + " costs what it says");
			for (const Gain G : Bench[B]) Want(*Gives(G) != 0, "every step says what it gives");
		}
		Match Plain, Rich; Rich.Tune.Shop = Everything;
		Plain.Begin(0,1); Rich.Begin(0,1);
		Want(Rich.Full > Plain.Full && Rich.Coins > Plain.Coins, "a full workshop gives lives and XP");
		int Cheaper = 0;
		for (int K = 0; K < Kinds; ++K) { Want(Rich.Cost(K) <= Plain.Cost(K) && Rich.Cost(K) > 0, "no tower gets dearer"); Cheaper += Rich.Cost(K) < Plain.Cost(K); }
		Want(Cheaper > 0, "some tower gets cheaper");
		{
			Match S1, S2; S1.Tune.Shop = With(0ull,Bank,1); S2.Tune.Shop = With(0ull,Bank,2);
			S1.Begin(0,1); S2.Begin(0,1); S1.Coins = S2.Coins = 10000;
			const int I1 = S1.Build(Bank,{ 500,360 }), I2 = S2.Build(Bank,{ 500,360 });
			Want(I1 >= 0 && I2 >= 0 && S2.Towers[size_t(I2)].Price(0) < S1.Towers[size_t(I1)].Price(0), "Bank second Cheap discounts upgrades");
		}
		for (int I = 0; I < Maps; ++I) for (const Job& J : Jobs[I])
		{
			const std::string Who = std::string(Islands[I].Name) + ", " + J.Name;
			Match G; G.Begin(I,std::max(J.Level,1));
			Want(!Asks(J).empty() && Asks(J).size() < 90, Who + " says what it asks for");
			const Progress P = Judge(J,G);
			Want(!P.Done && !P.Fails && P.Needs >= 0, Who + " is open at the start");
			if (J.Level) { Match E; E.Begin(I,J.Level-1); Want(Judge(J,E).Fails, Who + " can't be done on an easier level"); }
		}
	}
	/** Every island's waves, up to the last one of Storm, and the king's own. */
	void Waves()
	{
		Match Early; Early.Begin(0,1);
		Early.Wave = 5; Want(Early.Ahead() == 10, "the first boss is announced");
		Early.Wave = 25; Want(Early.Ahead() == 29, "the big kite wave is announced");
		Early.Wave = 29; Want(Early.Ahead() == 0, "nothing is announced after the last wave");
		for (int I = 0; I <= Throne; ++I) for (int N = 1; N <= WavesOn(I,Levels-1)+25; ++N)
		{
			const Set& S = WaveAt(N,I);
			const std::string Who = "island " + std::to_string(I) + ", wave " + std::to_string(N);
			Want(*S.Name && S.Count > 0 && S.Count <= 260 && !S.Groups.empty(), Who + " brings somebody");
			for (const Group& G : S.Groups) Want(G.Type >= 0 && G.Type < Riders && G.Count > 0 && G.Gap > .2f, Who + " knows who comes");
			if (I < Throne && N%10 == 0 && N <= Written) Want(S.Boss >= Van, Who + " has a boss");
		}
		Want(WaveAt(WavesOn(Throne,0),Throne).Boss == King, "the king comes last on his own island");
	}
	/** Gnorman sits down once, throws every kind of boss back into the sea, and then needs a rest. On every island there is a corner for him to hide in. */
	void Angling()
	{
		for (int I = 0; I < Maps; ++I) { Match G; G.Begin(I,1); const Point P = G.Nook(); Want(G.Ground(P) == Site::Clear && G.From(P) > 100, std::string(Islands[I].Name) + " has a corner for Gnorman"); }
		for (int K = Van; K <= King; ++K)
		{
			const std::string Who = std::string("Gnorman and ") + Visitors[K].Name;
			Match G; G.Begin(0,0); G.Tune.Invincible = true;
			// Beside the road, as far along as there is room.
			Point Seat; bool bSits = false;
			for (float S = G.Road.Length*.5f; S > 300 && !bSits; S -= 20) for (float Off : { 90.f, -90.f }) if (!bSits && G.Ground(Seat = G.Road.At(S) + G.Road.Side(S)*Off) == Site::Clear) bSits = G.Seat(Seat);
			Want(bSits && !G.Seat(G.Nook()) && G.Ground(Seat) == Site::Occupied, Who + ": he sits down once");
			G.Skip(19); G.Only(K,1); G.Send();
			float Top = 0; bool bCaught = false, bBack = false;
			for (int S = 0; S < 4000 && G.State == Phase::Running && !bBack; ++S)
			{
				G.Advance(.05);
				for (const Unit& U : G.Pack) if (U.Type == K)
				{
					if (G.Gnome.Time >= 0 && !bCaught) { bCaught = true; Top = U.Health; }
					if (bCaught && !U.bHooked && G.Gnome.Time > Angler::Lands) { bBack = true; Want(U.Along < 120 && U.Health < Top*.7f && U.Health > 0, Who + ": back at the start with a third less"); }
				}
			}
			Want(bCaught && bBack, Who + ": hooked and thrown back");
			for (int S = 0; S < 400; ++S) G.Advance(.05);
			Want(G.Gnome.Time < 0 && G.Gnome.Again > G.Wave, Who + ": then he rests");
		}
	}
	void Check()
	{
		Career(); Waves(); Angling();
		// Every path, step by step, with the ability at the end.
		for (int K = 0; K < Kinds; ++K) for (int P = 0; P < 2; ++P)
		{
			Match G; G.Begin(0,1); G.Coins = 100000;
			const std::string Who = std::string(Kits[K].Name) + (P ? " B" : " A");
			Want(G.Build(K,{ 462,350 }) == 0, Who + " builds");
			Want(G.Upgrade(0,1-P) && G.Upgrade(0,1-P), Who + " takes two on the side");
			for (int I = 0; I < Steps; ++I)
			{
				const Offer O = G.Towers[0].Next(P);
				Want(O.Tier == I && O.Price > 0 && *O.Name && *O.Line, Who + " offers its next step");
				Want(G.Upgrade(0,P), Who + " upgrades");
			}
			Want(!G.Upgrade(0,P) && !G.Upgrade(0,1-P) && G.Towers[0].Next(1-P).Locked, Who + " stops at six and two");
			G.Skip(9); G.Send();
			for (int S = 0; S < 500 && G.State == Phase::Running; ++S)
			{
				G.Advance(.1);
				if (S == 90 && G.Ability(0)) { Want(G.Use(0), Who + " uses its ability"); Want(!G.Use(0), Who + " has to wait for it"); }
				for (const auto& U : G.Pack) Want(U.Along >= 0 && std::isfinite(U.Health) && std::isfinite(U.Along), Who + " keeps riders on the road");
			}
			if (K != Volume && !(K == Bank && P == 0)) Want(G.Towers[0].Dealt > 100, Who + " hurts somebody");
		}
		for (int M = 0; M < Merges; ++M)
		{
			Match G; G.Begin(0,1); G.Coins = 100000;
			const std::string Who = Recipes[M].Name;
			G.Build(Recipes[M].B,{ 462,350 }); G.Build(Recipes[M].A,{ 618,350 });
			Want(G.Fuse(0,1) < 0, Who + " needs upgrades first");
			for (int I = 0; I < 3; ++I) { G.Upgrade(0,1); G.Upgrade(1,0); }
			Want(G.Fuse(0,1) == 0 && G.Towers.size() == 1 && G.Towers[0].Merge == M, Who + " merges");
			Want(G.Towers[0].Type == Recipes[M].A && G.Towers[0].A == 3 && G.Towers[0].Mate.B == 3, Who + " keeps both halves");
			Want(G.Upgrade(0,0) && G.Towers[0].A == 4 && G.Upgrade(0,1) && G.Towers[0].Mate.B == 4, Who + " upgrades either half");
			G.Skip(9); G.Send(); G.Advance(25);
			Want(G.Towers[0].Dealt > 100, Who + " hurts somebody");
		}
		for (int H = 0; H < Heroes; ++H)
		{
			const std::string Who = Cast[H].Name;
			Match G; G.Begin(0,1); G.Coins = 9000;
			Want(G.Hire((H+1)%Heroes,{ 600,300 }) == 0 && G.Hire(H,{ 462,350 }) == 0 && G.Towers.size() == 1 && G.Towers[0].Star == H, Who + " takes the wheel from another");
			Want(!G.Upgrade(0,0) && !G.Ability(0) && !G.Sell(0) && G.Coins == 9000, Who + " is free, and can't be bought better or sold");
			G.Build(Cannon,{ 618,350 }); G.Build(Zap,{ 735,350 }); for (int I = 0; I < 5; ++I) { G.Upgrade(0,0); G.Upgrade(1,0); }
			const int D = G.Hired();
			Want(D == G.Built() && D > 0, Who + " is last in the list");
			G.Life = G.Full = 100000;
			for (int W = 0; W < 24; ++W) { G.Send(); for (int S = 0; S < 4000 && G.State == Phase::Running; ++S) { G.Advance(.1); if (S == 60) { G.Use(D); G.Use(D,1); } } }
			Want(G.Hire(0,{ 600,300 }) < 0, Who + " stays once the game runs");
			Want(G.Towers[D].Level > SecondTrick && G.Ability(D) && G.Ability(D,1), Who + " learns both tricks");
			Want(G.Towers[D].Dealt > 1000, Who + " hurts somebody");
			G.Skip(9); G.Send(); G.Advance(8); G.Towers[D].Ready = G.Towers[D].Again = 0;
			Want(G.Use(D) && !G.Use(D) && G.Use(D,1) && !G.Use(D,1), Who + " uses both tricks");
		}
		// The driver drives: on every island, there and round what stands in the way, and through the crowd.
		for (int M = 0; M < Maps; ++M)
		{
			Match G; G.Begin(M,1); G.Coins = 9000;
			Want(G.Ground(G.Door()) == Site::Clear, std::string(Islands[M].Name) + " has room for the car");
			G.Hire(0,G.Door());
			unsigned Dice = 7; for (int K = 0; K < 6; ++K) Put(G,Cannon,0,0,Dice);
			int Came = 0, Asked = 0, Near = 0; bool Dry = true, Apart = true;
			for (int N = 0; N < 40; ++N)
			{
				const Point To{ 150.f + float(N*397%1200), 200.f + float(N*211%700) };
				if (!G.Go(To)) continue;
				++Asked;
				const Point Aim = G.Towers.back().Goto;
				Near += Distance(Aim,To) < 130;
				for (int S = 0; S < 200 && G.Towers.back().bDrives; ++S)
				{
					G.Advance(.05);
					Dry &= Inland(M,G.Towers.back().Pos) > -40;
					for (const auto& T : G.Towers) if (T.Star < 0) Apart &= Distance(T.Pos,G.Towers.back().Pos) > DriveWide;
				}
				Came += Distance(Aim,G.Towers.back().Pos) < 8;
			}
			Want(Asked > 8 && Came >= Asked-1, std::string(Islands[M].Name) + ": the car gets there, " + std::to_string(Came) + " of " + std::to_string(Asked));
			Want(Near*10 >= Asked*7, std::string(Islands[M].Name) + ": the car can go nearly anywhere, " + std::to_string(Near) + " of " + std::to_string(Asked));
			Want(Dry, std::string(Islands[M].Name) + ": the car stays out of the sea");
			Want(Apart, std::string(Islands[M].Name) + ": the car drives round the towers");
		}
		// At the wheel: whatever the player does, the car stays on land and out of the towers, and it can always get away again.
		for (int M = 0; M < Maps; ++M)
		{
			Match G; G.Begin(M,1); G.Coins = 9000; G.Hire(0,G.Door());
			unsigned Dice = 7; for (int K = 0; K < 6; ++K) Put(G,Cannon,0,0,Dice);
			bool Dry = true, Apart = true; float Longest = 0, Still = 0, Far = 0;
			std::mt19937 Luck(unsigned(5+M));
			float Gas = 1, Way = 0;
			for (int S = 0; S < 6000; ++S)
			{
				if (S%25 == 0) { Gas = Luck()%5 ? 1.f : -1.f; Way = float(int(Luck()%3)-1); }
				const Point Was = G.Towers.back().Pos;
				G.Steer(Still > 1.5f ? -1.f : Gas,Way,Luck()%4 == 0); G.Advance(.05);
				const Point Is = G.Towers.back().Pos;
				Far += Distance(Was,Is);
				Still = Distance(Was,Is) < .3f ? Still+.05f : 0; Longest = std::max(Longest,Still);
				Dry &= Inland(M,Is) > 0 || G.From(Is) < 32; // or on a pier
				for (const auto& T : G.Towers) if (T.Star < 0) Apart &= Distance(T.Pos,Is) > DriveWide;
			}
			Want(Dry && Apart, std::string(Islands[M].Name) + ": at the wheel nobody ends in the sea or in a tower");
			Want(Longest < 6 && Far > 15000, std::string(Islands[M].Name) + ": at the wheel nobody gets stuck, " + std::to_string(int(Far)) + " far, longest " + std::to_string(Longest));
			G.Park(); Want(!G.Towers.back().bWheel && G.Go({ 740,545 }), "and it drives by itself again");
		}
		{
			Match G; G.Begin(0,1); G.Hire(0,G.Door()); G.Only(Surfer,20); G.Advance(9);
			const Point First = G.Pack.empty() ? Point{} : G.Pack.front().Pos;
			const int Popped = G.Popped; float Before = 0; for (const Unit& U : G.Pack) Before += U.Health;
			G.Towers[0].Pos = First + Point{ -160,0 }; G.Towers[0].Heading = 0; G.Go(First + Point{ 160,0 }); G.Advance(1);
			float After = 0; for (const Unit& U : G.Pack) After += U.Health;
			Want(After < Before || G.Popped > Popped, "the car hurts whoever it runs into");
			Want(!G.Go({ 5,5 }), "and nobody drives into the sea");
		}
		// Between-wave buggy races: generated on all 13 islands, drivable with Match::Steer, rewards pay and missing costs nothing.
		for (int M = 0; M < Maps; ++M)
		{
			Match G; G.Begin(M,1,0,300u+unsigned(M)); G.Hire(0,G.Door()); G.Wave = 1; G.Charge = 0;
			Want(G.LayCourse() && G.Track.Gates.size() >= 4, std::string(Islands[M].Name) + ": lays a race course");
			for (int S = 0; S < 60*20 && G.Track.Open(); ++S)
			{
				const WheelInput In = SteerCourse(G,true,1.f);
				G.Steer(In.Gas,In.Turn,In.bBoost); G.Advance(1./60.);
			}
			G.Park();
			Want(G.Track.bDone && G.Track.LastMedal != Medal::None, std::string(Islands[M].Name) + ": race drivable with Match::Steer");
			Want(G.Charge > 0, std::string(Islands[M].Name) + ": Sea race charges Backwash");
		}
		{
			Match G; G.Begin(0,1,0,77); G.Hire(0,G.Door()); G.Wave = 2; G.LayCourse();
			const int C0 = G.Coins, L0 = G.Life, S0 = G.Charge;
			for (int S = 0; S < 60*6 && !G.Track.Running(); ++S) { const WheelInput In = SteerCourse(G,true,1.f); G.Steer(In.Gas,In.Turn,In.bBoost); G.Advance(1./60.); }
			G.Park(); G.Advance(double(G.Track.ParBronze) + 1.0);
			Want(G.Track.bDone && G.Track.LastMedal == Medal::None && G.Coins == C0 && G.Life == L0 && G.Charge == S0, "missing a race costs nothing");
			Match P; P.Begin(0,1,12,77); P.Hire(0,P.Door()); P.Wave = 2;
			Want(!P.LayCourse(), "No mercy skips between-wave races");
		}
		for (int R = 0; R < Twisted; ++R)
		{
			Match G; G.Begin(5,1,R,1234); G.Coins += 5000;
			int Free = 0; for (int K = 0; K < Kinds; ++K) Free += G.Allows(K);
			Want(Free >= 5, std::string(Twists[R].Name) + " leaves enough towers");
			for (int K = 0; K < Kinds; ++K) if (!G.Allows(K)) { Want(G.Build(K,{ 700,545 }) < 0, std::string(Twists[R].Name) + " keeps the others out"); break; }
			unsigned Dice = 3; for (int K = 0; K < Kinds; ++K) if (G.Allows(K)) Put(G,K,4,0,Dice);
			if (Twists[R].Most) Want(G.Built() <= Twists[R].Most, "a small crew stays small");
			Want(G.Sell(0) != Twists[R].Pure, std::string(Twists[R].Name) + " sells as it should");
			G.Coins = 0;
			for (int I = 0; I < 6 && !G.Finished(); ++I) { G.Send(); for (int S = 0; S < 4000 && G.State == Phase::Running; ++S) G.Advance(.1); }
			Want(G.Finished() || G.Wave >= 6, std::string(Twists[R].Name) + " goes on");
			Want((G.Coins > 0) == !Twists[R].Purse[1], std::string(Twists[R].Name) + " pays as it should");
		}
		// Souvenirs, the game of the day, and what the game says before and after a wave.
		Want(Earned(0) == 0 && Earned(1000) == (1u << Souvenirs)-1, "stars earn souvenirs");
		{
			Match P, G; G.Tune.Gifts = ~0u; P.Begin(0,1); G.Begin(0,1);
			Want(G.Coins > P.Coins && G.Life == P.Life+2 && G.Charge == 15, "souvenirs help at the start");
			G.Coins = 1000;
			Want(G.Hire(0,{ 462,350 }) == 0 && G.Towers[0].Level == 2 && G.Towers[0].Strong > 1, "souvenirs help heroes and towers");
			for (auto* M : { &P, &G }) { M->Skip(20); M->Life = 1; M->Only(Surfer,3); for (int S = 0; S < 400 && M->State == Phase::Running && !M->Spent; ++S) M->Advance(.1); }
			Want(P.State == Phase::Lost, "without the life ring the game is lost");
			Want(G.Spent || G.State == Phase::Ready, "the life ring saves the tank once");
		}
		for (int D = 0; D < 400; ++D)
		{
			const Dare X = Daily(D), Y = Daily(D+1);
			Want(X.Map != Y.Map && X.Play != Y.Play && X.Play > 0 && X.Play < Twisted && X.Map >= 0 && X.Map < Maps, "every day is another game");
		}
		for (int K = 0; K < Kinds; ++K) for (int R : { int(Kite), int(Sneak) })
		{
			// Whoever is called out of reach has to be, and nobody else.
			if (K == Bank || K == Volume) continue;
			Match G; G.Begin(0,1); G.Coins = 9000; G.Build(K,{ 462,350 });
			G.Skip(10); G.Only(R,8);
			const bool bBlind = G.Blind() == R;
			for (int S = 0; S < 900 && G.State == Phase::Running; ++S) { G.Life = 20; G.Advance(.1); }
			if (bBlind != (G.Towers[0].Dealt <= 0)) { Want(false,std::string(Kits[K].Name) + (bBlind ? " can hit " : " can't hit ") + Visitors[R].Name); }
		}
		{
			// A Lifeguard helicopter carrying a hidden surfer back to the start ruins its cardboard box so towers can hit it.
			Match G; G.Begin(0,1); G.Coins = 20000;
			const int A = G.Build(Guard,{ 462,350 }), B = G.Build(Zap,{ 618,350 });
			for (int I = 0; I < Steps; ++I) G.Upgrade(A,1);
			for (int I = 0; I < 3; ++I) G.Upgrade(B,0);
			G.Skip(11); G.Only(Sneak,1);
			for (int S = 0; S < 1200 && G.State == Phase::Running; ++S) G.Advance(.1);
			Want(G.State == Phase::Ready && G.Popped == 1 && G.Life == G.Full, "rescue reveals hidden surfers instead of looping them unseen");
		}
		{
			// Stationary Stays units (Sandcastle) must not participate in Elbow, and Mood()==0 surfers must not be pushed backward.
			const auto Make = [](const Match& M, int Type, unsigned Id, float Along)
			{
				Unit U; U.Type = Type; U.Id = Id; U.Way = 0; U.Along = Along; U.Health = U.Max = 100;
				U.Trick = 5.f; U.Own = 1.f; U.Pos = M.Roads[0].At(Along); U.Ashore = true; return U;
			};
			Match G; G.Begin(8,2,0,1); G.Tune.Invincible = true; G.Send(); G.Sent = G.Total();
			G.Pack = { Make(G,Castle,1,300), Make(G,Heavy,2,295) };
			G.Advance(.05);
			Want(G.Pack[0].Along == 300.f && G.Pack[1].Along > 295.f, "stationary sandcastles do not elbow surfers backward");
			Match H; H.Begin(8,2,0,1); H.Tune.Invincible = true; H.Send(); H.Sent = H.Total();
			H.Pack = { Make(H,Van,1,300), Make(H,Heavy,2,295) };
			H.Pack[1].Stuck = 9.f; H.Pack[1].Held = 1.f;
			H.Advance(.05);
			Want(H.Pack[1].Along >= 295.f, "stuck surfers are not pushed backward by Elbow");
		}
		{
			// Special delivery boxes ordinary surfers from wave 1, so Blind() must warn when no tower sees into boxes.
			Match G; G.Begin(0,1,6,1); G.Coins = 9000; unsigned Dice = 7;
			Want(G.Build(Cannon,Best(G,Kits[Cannon].Reach,Dice)) >= 0 && G.Blind() == Sneak, "Special delivery warns when no tower sees into boxes");
			Want(G.Build(Light,Best(G,Kits[Light].Reach,Dice)) >= 0 && G.Blind() < 0, "Special delivery warning clears once a Lighthouse is built");
		}
		{
			// No breaks must keep chaining even when a wave clears quickly, and must not wipe tower sleep/ramp mid-fight on overlap.
			Match G; G.Begin(0,1,3,1); G.Coins = 9000; unsigned Dice = 9;
			Want(G.Build(Cannon,Best(G,Kits[Cannon].Reach,Dice)) >= 0, "No breaks test tower built");
			G.Send(); G.Sent = G.Total();
			G.Advance(.05);
			Want(G.State == Phase::Running && G.Wave == 2, "No breaks chains immediately when a wave clears quickly");
			Match H; H.Begin(0,1,3,1); H.Coins = 9000;
			Want(H.Build(Cannon,Best(H,Kits[Cannon].Reach,Dice)) >= 0, "No breaks overlap test tower built");
			H.Send(); H.Sent = H.Total(); H.WaveAge = 6.f;
			Unit U; U.Type = Heavy; U.Id = 1; U.Way = 0; U.Along = 200; U.Health = U.Max = 1000; U.Trick = 5; U.Own = 1; U.Pos = H.Roads[0].At(200); U.Ashore = true;
			H.Pack = { U };
			H.Towers[0].Asleep = 3.f; H.Towers[0].Ramp = 4.f;
			H.Advance(.05);
			Want(H.Wave == 2 && H.Towers[0].Asleep > 2.f && H.Towers[0].Ramp > 3.f, "No breaks preserves tower sleep and ramp when waves overlap");
		}
		{
			// Winning-wave payout must update Book.Richest immediately (single 60Hz frame, as FTideBoard stops calling Advance on Phase::Won).
			Match G; G.Begin(2,0,0,1); G.Skip(G.Last()); G.Send(); G.Sent = G.Total(); G.Coins = 1450; G.Book.Richest = 1450;
			G.Advance(1./60.);
			Want(G.State == Phase::Won && G.Coins >= 1500 && Judge(Jobs[2][3], G).Done, "winning wave payout counts toward Rich island jobs");
		}
		// Every rider alone against a mixed team. Nobody may get stuck or be impossible.
		for (int R = 0; R < Riders; ++R) if (R != Castle && R != Egg)
		{
			Match G; G.Begin(0,1); unsigned Dice = 5;
			Team(G,Dice,4); Put(G,Fan,2,3,Dice); Put(G,Urchin,0,4,Dice);
			G.Skip(10); G.Only(R,R >= Van ? 1 : 8);
			int S = 0;
			for (; S < 3000 && G.State == Phase::Running; ++S) { G.Advance(.1); if (S%5 == 0) Drive(G); }
			Want(G.State == Phase::Ready, std::string(Visitors[R].Name) + " can be beaten");
			std::printf("  %-18s %5.1f s   lives lost %2d   beaten %d\n",Visitors[R].Name,S*.1,G.Full-G.Life,G.Popped);
		}
		// Goals: the cheaper side first, never on credit, and only one side past two.
		{
			Match G; G.Begin(0,0); G.Coins = 10000;
			const int T = G.Build(Cannon,{ 500, 360 });
			Want(G.Plan(T,0,4) && G.Plan(T,1,2), "goals can be set");
			G.Coins = 0; Want(G.Strive() < 0, "a goal waits for XP");
			G.Coins = 10000; int Many = 0; while (G.Strive() >= 0 && Many < 20) ++Many;
			Want(Many == 6 && G.Towers[size_t(T)].A == 4 && G.Towers[size_t(T)].B == 2, "goals are reached and then stop");
			Want(!G.Plan(T,1,3), "only one side goes past two");
		}
		// Every prize can be taken and does something, and the same game always offers the same three.
		for (int P = 0; P < Prizes; ++P)
		{
			Match G; G.Begin(0,1); G.Coins = 10000;
			const int T = G.Build(Cannon,{ 500, 360 }); G.Hire(0,G.Door());
			G.Skip(6); G.Send(); G.Advance(.5);
			const auto Sum = [&] { const auto& S = G.Towers[size_t(T)]; return S.Fast*3.1f + S.Strong*5.3f + S.Far*7.7f + S.Cheap*11.9f + float(G.Full) + float(G.SeaAt()) + float(G.Glue()) + G.Pay(); };
			const float Was = Sum();
			G.Three[0] = P; G.Three[1] = (P+1)%Prizes; G.Three[2] = (P+2)%Prizes;
			Want(G.Take(0) && G.Won(Prize(P)) && !G.Choosing(), std::string(Rewards[P].Name) + " can be taken");
			const Prize Quiet = Prize(P);
			if (P < 12 && Quiet != Prize::Bumper && Quiet != Prize::Frost && Quiet != Prize::Crates && Quiet != Prize::Bosses) Want(Sum() != Was, std::string(Rewards[P].Name) + " changes something");
		}
		{
			Match A, B; A.Begin(3,1,0,99); B.Begin(3,1,0,99); A.Skip(6); B.Skip(6);
			Want(A.Deal() && B.Deal() && std::equal(A.Three,A.Three+3,B.Three), "the same game offers the same prizes");
			A.Take(1); Want(!A.Deal(), "one prize for five waves");
		}
		// What the prizes that change the game do.
		{
			const auto With = [](Prize P) { Match G; G.Begin(0,1); G.Coins = 10000; G.Taken = 1u << int(P); return G; };
			Match L = With(Prize::Lonely); const int One = L.Build(Cannon,{ 500,360 }); const float Alone = L.Towers[size_t(One)].Strong; L.Build(Cannon,{ 618,350 });
			Want(Alone > 1.3f && L.Towers[size_t(One)].Strong < 1.1f, "a lone wolf stands alone");
			Match N = With(Prize::Neighbours); N.Build(Cannon,{ 500,360 }); N.Build(Cannon,{ 618,350 }); Want(N.Towers[0].Strong > 1.04f && N.Towers[0].Strong < 1.06f, "a neighbour helps");
			Match S = With(Prize::Starter); S.Build(Cannon,{ 500,360 }); Want(S.Towers[0].A == 1 && S.Towers[0].B == 1, "the starter kit is in the box");
			Match B = With(Prize::Breath); B.Life = 5; B.Only(Surfer,1); B.Pack.clear(); B.Advance(2); for (auto& U : B.Pack) U.Health = 0; B.Advance(1); Want(B.Life == 6, "a clean wave brings a life back");
			Match E = With(Prize::Echo); E.Charge = 30; E.Only(Surfer,20); E.Advance(6); E.Ring(); int Waves = 0; float Was = E.Surge; for (int I = 0; I < 200; ++I) { E.Advance(.05); Waves += E.Surge > Was; Was = E.Surge; } Want(Waves == 1, "the Backwash comes twice");
		}
		// Crates fall where the driver can get to, wait for the car and give what is in them.
		for (int I = 0; I < Maps; ++I)
		{
			Match G; G.Begin(I,1); G.Hire(0,G.Door());
			for (int N = 0; N < 12; ++N)
			{
				Want(G.Drop(), std::string(Islands[I].Name) + " has room for a crate");
				if (G.Parcels.empty()) continue;
				const Parcel X = G.Parcels.back();
				const int Had = G.Coins, Sea = G.Charge = 0;
				Want(G.Go(X.Pos), "the driver goes for the crate");
				for (int S = 0; S < 300 && !G.Parcels.empty(); ++S) G.Advance(.1);
				Want(G.Parcels.empty(), std::string(Islands[I].Name) + ": the driver opens the crate");
				Want(X.What == Treat::Coins ? G.Coins > Had : X.What == Treat::Sea ? G.Charge > Sea : true, "there is something in the crate");
			}
		}
		// The special squares: each can be built on, takes a tower from close by, and does what its sign says.
		for (int I = 0; I < Maps; ++I)
		{
			Match G; G.Begin(I,0);
			for (int Q = 0; Q < int(Islands[I].Squares.size()); ++Q)
			{
				const Square& Is = Islands[I].Squares[size_t(Q)];
				const std::string Who = std::string(Islands[I].Name) + ", square " + std::to_string(Q);
				Want(G.Free(Q), Who + " is open ground");
				G.Coins = 10000;
				const int T = G.Build(Cannon,{ Is.At.X+30, Is.At.Y-30 });
				Want(T >= 0 && G.Towers[size_t(T)].Pos.X == Is.At.X && G.Towers[size_t(T)].On(Is.Kind), Who + " takes the tower");
				if (T >= 0 && Is.Kind == ForFar) Want(G.Towers[size_t(T)].Reach() > Kits[Cannon].Reach*1.2f, Who + " gives range");
				Want(!G.Free(Q), Who + " is taken");
			}
		}
		// What stands on the islands leaves the roads, the squares and the good places free, and the driver gets to every place a tower can have.
		for (int I = 0; I < Maps; ++I)
		{
			Match G; G.Begin(I,1);
			const std::string Who = Islands[I].Name;
			for (const Pool& S : Islands[I].Stands)
			{
				const std::string It = Who + ", what stands at " + std::to_string(int(S.At.X)) + " " + std::to_string(int(S.At.Y));
				Want(G.From(S.At) > S.Radius+32, It + " is beside the road");
				for (const Square& Q : Islands[I].Squares) Want(Distance(S.At,Q.At) >= S.Radius+30, It + " leaves the squares free");
			}
			float Open = 0, All = 0; // how much road the best place for the first tower sees, with and without them
			int Places = 0, Far = 0;
			for (float Y = 80; Y < 1000; Y += 30) for (float X = 80; X < 1840; X += 30)
			{
				const Point P{ X, Y }; const Site Is = G.Ground(P);
				if (Is != Site::Clear && Is != Site::Occupied) continue;
				float Worth = 0;
				for (const Trail& R : G.Roads) for (float Share = .12f; Share < .85f; Share += .01f) if (Distance(R.At(R.Length*Share),P) < Kits[Cannon].Reach) Worth += Share > .3f && Share < .7f ? 1.3f : 1.f;
				All = std::max(All,Worth);
				if (Is != Site::Clear) continue;
				Open = std::max(Open,Worth); ++Places;
				const auto Way = G.Route(G.Door(),P);
				Far += Way.empty() || Distance(Way.back(),P) > 45;
			}
			Want(Open >= All*.95f, Who + " keeps its best place for the first tower");
			Want(Places > 150, Who + " has room for towers");
			Want(!Far, Who + ": the driver gets to all places but " + std::to_string(Far));
		}
		std::puts(Failed ? "some checks failed" : "all checks passed");
	}

	const int Where[] = { 0, 4, 5 };
	// Five kinds of trouble, each on its own.
	struct Trouble { const char* Name; int Type, Count; float Gap; };
	const Trouble Troubles[] = { { "crowd", Surfer, 45, .45f }, { "fast", Kid, 50, .3f }, { "armour", Pans, 12, 1.4f }, { "air", Kite, 24, .6f }, { "boss", Van, 1, 1 } };
	constexpr int Kinds5 = 5;
	/** How much health a trouble may have before a team loses more than a few lives to it. */
	float Strength(Match G, const Trouble& X)
	{
		float Low = -6, High = 12;
		for (int I = 0; I < 8; ++I)
		{
			const float Mid = (Low+High)/2;
			Match M = G;
			M.Tune.Health = std::pow(2.f,Mid);
			M.Skip(15);
			M.Special = { X.Name, { { X.Type, X.Count, X.Gap } }, X.Type, -1, X.Count, { { X.Type, X.Count } } };
			M.Send();
			for (auto& T : M.Towers) T.Ready = 0;
			for (int F = 0; M.State == Phase::Running && M.Life > M.Full-6; ++F)
			{
				M.Advance(1/20.);
				if (F%10 == 0) for (int J = 0; J < int(M.Towers.size()); ++J) if (M.Pack.size() > 5 || (!M.Pack.empty() && M.Pack[0].Boss())) M.Use(J);
				if (F > 20*300) { std::printf("stuck with %s against %s, %.0f\n",Kits[M.Towers.back().Type].Name,X.Name,M.Pack.empty() ? 0.f : M.Pack[0].Along); std::fflush(stdout); std::_Exit(1); }
			}
			(M.Life > M.Full-6 ? Low : High) = Mid;
		}
		return (Low+High)/2;
	}
	void Lab(int Seeds, int Maps3)
	{
		const int Tiers7[] = { 0, 2, 3, 4, 5, 6 };
		constexpr int Cols = 6;
		const auto Start = [](Match& G, int M, int I, int T, unsigned& D) { G.Begin(M,1); D = 100+I; const int R = std::max(0,T-1); Put(G,Cannon,0,R,D); Put(G,Zap,0,R,D,true); Put(G,Crab,R,0,D,true); };
		std::vector<float> Base(Cols*Kinds5), Cell(Kinds*2*Cols*Kinds5);
		Spread(int(Base.size()),[&](int J) { for (int M = 0; M < Maps3; ++M) for (int I = 0; I < Seeds; ++I) { Match G; unsigned D; Start(G,Where[M],I,Tiers7[J/Kinds5],D); Base[J] += Strength(G,Troubles[J%Kinds5])/float(Maps3*Seeds); } });
		Spread(int(Cell.size()),[&](int J)
		{
			const int X = J%Kinds5, C = J/Kinds5%Cols, P = J/Kinds5/Cols%2, K = J/Kinds5/Cols/2, T = Tiers7[C], Side = std::min(2,T/2);
			for (int M = 0; M < Maps3; ++M) for (int I = 0; I < Seeds; ++I)
			{
				Match G; unsigned D; Start(G,Where[M],I,T,D);
				for (int N = 0; N < 2; ++N) Put(G,K,P ? Side : T,P ? T : Side,D,K == Volume || (P && (K == Fan || K == Light)));
				Cell[J] += Strength(G,Troubles[X])/float(Maps3*Seeds);
			}
		});
		std::puts("How many times more health a small team can take with two of these added.");
		for (int C = 0; C < Cols; ++C)
		{
			std::printf("\nTier %d                  ",Tiers7[C]); for (const auto& X : Troubles) std::printf("%8s",X.Name); std::puts("    mean");
			for (int K = 0; K < Kinds; ++K) for (int P = 0; P < 2; ++P)
			{
				if (P && !Tiers7[C]) continue;
				std::printf("%-14s %-9.9s",Kits[K].Name,Tiers7[C] ? P ? Kits[K].Right : Kits[K].Left : "");
				float Sum = 0;
				for (int X = 0; X < Kinds5; ++X) { const float V = Cell[size_t((K*2+P)*Cols+C)*Kinds5+X]-Base[C*Kinds5+X]; Sum += V/Kinds5; std::printf("%8.1f",std::pow(2.f,V)); }
				std::printf("%8.2f\n",std::pow(2.f,Sum));
			}
		}
	}
	/** What one tower adds to a small team that never changes, in health the riders may have. The bars in the game show it on a scale of ten, each step twice as strong. */
	void Bars(int Seeds)
	{
		struct Scene { const char* Name; int Trouble; }; const Scene Scenes[] = { { "crowds", 0 }, { "strong", 4 }, { "flyers", 3 } };
		constexpr int S3 = 3, Cols = Steps+1;
		std::vector<float> Base(S3), Cell(Kinds*2*Cols*S3);
		const auto Start = [](Match& G, int M, int I, unsigned& D) { G.Begin(M,1); D = 100+I; Put(G,Cannon,1,1,D); Put(G,Crab,1,1,D,true); Put(G,Zap,1,1,D,true); };
		const auto Each = [&](const std::function<void(Match&,unsigned&)>& Add, int X) { float V = 0; for (int M : { 0, 4 }) for (int I = 0; I < Seeds; ++I) { Match G; unsigned D; Start(G,M,I,D); Add(G,D); V += Strength(G,Troubles[Scenes[X].Trouble])/float(2*Seeds); } return V; };
		Spread(S3,[&](int X) { Base[X] = Each([](Match&, unsigned&) {},X); });
		Spread(int(Cell.size()),[&](int J)
		{
			const int X = J%S3, T = J/S3%Cols, P = J/S3/Cols%2, K = J/S3/Cols/2;
			if (T == 0 && P) return;
			Cell[J] = std::pow(2.f,Each([&](Match& G, unsigned& D) { Put(G,K,P ? 0 : T,P ? T : 0,D,K == Volume || K == Fan || K == Light); },X)-Base[X])-1;
		});
		std::puts("// How much one tower adds against crowds, the strong and flyers, in percent of a small team. Written by harness/tide/towers.cpp, don't edit.");
		for (int K = 0; K < Kinds; ++K)
		{
			std::printf("{ // %s\n",Kits[K].Name);
			for (int P = 0; P < 2; ++P)
			{
				std::printf("\t{");
				for (int T = 0; T < Cols; ++T) { std::printf(" {"); for (int X = 0; X < S3; ++X) std::printf(" %d%s",int(std::lround(100*std::max(0.f,Cell[size_t(((K*2+(T ? P : 0))*Cols+T)*S3+X)]))),X < 2 ? "," : " }"); std::printf(T < Steps ? "," : " }"); }
				std::puts(P ? "" : ",");
			}
			std::puts("},");
		}
	}
	void MergeLab(int Seeds)
	{
		std::vector<float> R(Merges*2*Kinds5*2);
		Spread(int(R.size()),[&](int J)
		{
			const int F = J%2, X = J/2%Kinds5, T = J/2/Kinds5%2 ? 6 : 4, M = J/2/Kinds5/2;
			for (int W = 0; W < 2; ++W) for (int I = 0; I < Seeds; ++I)
			{
				Match G; G.Begin(Where[W],1); unsigned D = 100+I;
				Put(G,Cannon,0,T-1,D); Put(G,Zap,0,T-1,D,true); Put(G,Crab,T-1,0,D,true);
				const int A = Put(G,Recipes[M].A,T,2,D), B = Put(G,Recipes[M].B,T,2,D,true);
				if (F && G.Fuse(A,B) < 0) std::printf("no merge\n");
				R[J] += Strength(G,Troubles[X])/(2.f*Seeds);
			}
		});
		std::printf("How much more health a team can take once the pair has merged.\n%-32s","");
		for (const auto& X : Troubles) std::printf("%8s",X.Name);
		std::puts("    mean");
		for (int M = 0; M < Merges; ++M) for (int T = 0; T < 2; ++T)
		{
			std::printf("%-24s tier %d ",Recipes[M].Name,T ? 6 : 4);
			float Sum = 0;
			for (int X = 0; X < Kinds5; ++X) { const float V = R[size_t(((M*2+T)*Kinds5+X)*2+1)]-R[size_t(((M*2+T)*Kinds5+X)*2)]; Sum += V/Kinds5; std::printf("%8.2f",std::pow(2.f,V)); }
			std::printf("%8.2f\n",std::pow(2.f,Sum));
		}
	}
}
namespace
{
	/** A player who sticks to a few towers: five kinds, one main path each, finished one after the other. */
	struct Fan5
	{
		std::vector<std::pair<int,int>> Kit;
		unsigned Dice;
		unsigned Roll() { Dice = Dice*1103515245u + 12345u; return Dice >> 9; }
		std::vector<int> Plan;
		void Shop(Match& G)
		{
			for (int Guard5 = 0; Guard5 < 80; ++Guard5)
			{
				int Low = -1, LowTier = 99;
				for (int I = 0; I < int(G.Towers.size()); ++I)
				{
					const auto& T = G.Towers[I];
					if (T.Star >= 0) continue;
					if (T.Merge >= 0) { for (int P = 0; P < 2; ++P) if (const int C = T.Price(P); C && T.Next(P).Tier < LowTier) { Low = I*2+P; LowTier = T.Next(P).Tier; } continue; }
					const int Main = Plan[size_t(T.Id)], Now = Main ? T.B : T.A, Side = Main ? T.A : T.B;
					if (Now >= 3 && Side < 2 && T.Price(1-Main) && Side < LowTier) { Low = I*2+1-Main; LowTier = Side; }
					else if (T.Price(Main) && Now < LowTier) { Low = I*2+Main; LowTier = Now; }
				}
				const int Count = int(G.Towers.size());
				const bool bMore = !G.Crowded() && (Count < 2 || (Count < 4+G.Wave/3 && Count < 16 && LowTier >= std::min(5,1+Count/3)));
				if (bMore || Low < 0)
				{
					if (G.Crowded() || Count >= 18) { if (Low < 0) return; }
					const auto K = Count < 2 ? Kit[size_t(Count)] : Kit[Roll()%Kit.size()];
					if (K.first == Bank && std::count_if(G.Towers.begin(),G.Towers.end(),[](const Structure& T) { return T.Type == Bank; }) >= 3) { if (Low < 0) return; }
					else
					{
						if (!G.Afford(Kits[K.first].Cost)) return;
						const bool bHelp = K.first == Volume || (K.second && (K.first == Fan || K.first == Light));
						Point P = Best(G,Kits[K.first].Reach,Dice);
						if (bHelp && Count) for (int I = 0; I < 60; ++I) { const Point Q = G.Towers[Roll()%unsigned(Count)].Pos + Point{ float(Roll()%320)-160,float(Roll()%320)-160 }; if (G.Ground(Q) == Site::Clear) { P = Q; break; } }
						const int I = G.Build(K.first,P);
						if (I < 0) return;
						Plan.resize(std::max(Plan.size(),size_t(G.Towers[I].Id)+1)); Plan[G.Towers[I].Id] = K.second;
						continue;
					}
				}
				if (!G.Afford(G.Towers[Low/2].Price(Low%2)) || !G.Upgrade(Low/2,Low%2)) return;
				if (G.Wave > 12 && G.Afford(MergeCost*2)) for (int J = 0; J < int(G.Towers.size()); ++J) if (G.Fuse(Low/2,J) >= 0) break;
			}
		}
	};
	/** Random line-ups through whole games: which towers do the winners have? */
	void Games(int Count, int Level, int Rule, unsigned Gifts = 0, int Day = -1)
	{
		struct Tally { int Games = 0, Won = 0; double Waves = 0; };
		std::vector<Tally> Path(Kinds*2), Merge(Merges), Lead(Heroes+1);
		std::vector<int> Won(Count), Wave(Count), Who(Count);
		std::vector<std::vector<int>> Had(Count);
		std::vector<std::vector<std::pair<int,int>>> Kit(Count);
		Spread(Count,[&](int J)
		{
			Match G; G.Tune.Gifts = Gifts;
			if (Day >= 0) { const Dare D = Daily(Day); G.Begin(D.Map,D.Level,D.Play,D.Seed); }
			else G.Begin(J%Maps,Level,Rule,unsigned(J)*7919u+1);
			Fan5 P{ {}, unsigned(J)*2654435761u+9, {} };
			std::vector<std::pair<int,int>> All;
			for (int K = 0; K < Kinds; ++K) if (G.Allows(K)) { All.push_back({ K,0 }); All.push_back({ K,1 }); }
			while (P.Kit.size() < 5 && !All.empty())
			{
				const auto K = All[P.Roll()%All.size()];
				// Start with something that shoots, and have something that reaches flyers.
				if (P.Kit.size() < 2 && (K.first == Bank || K.first == Volume || K.first == Decoy || K.first == Signpost)) continue;
				if (P.Kit.empty() && !Kits[K.first].Air) continue;
				P.Kit.push_back(K);
				All.erase(std::remove_if(All.begin(),All.end(),[&](auto X) { return X.first == K.first; }),All.end());
			}
			const int Star = int(P.Roll()%(Heroes+1));
			Who[J] = Star;
			while (!G.Finished())
			{
				if (Star < Heroes && G.Hired() < 0) { const int I = G.Hire(Star,Best(G,Cast[Star].Reach,P.Dice)); if (I >= 0) P.Plan.resize(std::max(P.Plan.size(),size_t(G.Towers[I].Id)+1)); }
				P.Shop(G);
				G.Send();
				int LastWave = G.Wave, Since = 0;
				for (int F = 0; G.State == Phase::Running; ++F, ++Since)
				{
					G.Advance(1/20.);
					if (G.Wave != LastWave) { LastWave = G.Wave; Since = 0; }
					if (F%10 == 0) Drive(G);
					if (Rule == 3 && F%60 == 0) P.Shop(G);
					if (Since > 20*900) { std::printf("stuck in game %d, wave %d\n",J,G.Wave); std::fflush(stdout); std::_Exit(1); }
				}
			}
			Won[J] = G.State == Phase::Won; Wave[J] = G.Wave; Kit[J] = P.Kit;
			for (const auto& T : G.Towers) if (T.Merge >= 0) Had[J].push_back(T.Merge);
		});
		int Total = 0; double Waves = 0;
		for (int J = 0; J < Count; ++J)
		{
			Total += Won[J]; Waves += Wave[J];
			{ auto& T = Lead[Who[J]]; ++T.Games; T.Won += Won[J]; T.Waves += Wave[J]; }
			for (auto K : Kit[J]) { auto& T = Path[K.first*2+K.second]; ++T.Games; T.Won += Won[J]; T.Waves += Wave[J]; }
			std::sort(Had[J].begin(),Had[J].end()); Had[J].erase(std::unique(Had[J].begin(),Had[J].end()),Had[J].end());
			for (int M : Had[J]) { auto& T = Merge[M]; ++T.Games; T.Won += Won[J]; T.Waves += Wave[J]; }
		}
		if (Day >= 0) std::printf("day %d, %s, ",Day,Islands[Daily(Day).Map].Name);
		std::printf("%s, level %d: %d of %d won, wave %.1f on average\n",Twists[Rule].Name,Level,Total,Count,Waves/Count);
		if (Rule || Gifts) return;
		for (int K = 0; K < Kinds*2; ++K) std::printf("%-14s %-15s games %4d   won %3.0f%%   wave %5.1f\n",Kits[K/2].Name,K%2 ? Kits[K/2].Right : Kits[K/2].Left,Path[K].Games,100.*Path[K].Won/std::max(1,Path[K].Games),Path[K].Waves/std::max(1,Path[K].Games));
		for (int H = 0; H <= Heroes; ++H) std::printf("%-30s games %4d   won %3.0f%%   wave %5.1f\n",H < Heroes ? Cast[H].Name : "No hero",Lead[H].Games,100.*Lead[H].Won/std::max(1,Lead[H].Games),Lead[H].Waves/std::max(1,Lead[H].Games));
		for (int M = 0; M < Merges; ++M) std::printf("%-30s games %4d   won %3.0f%%   wave %5.1f\n",Recipes[M].Name,Merge[M].Games,100.*Merge[M].Won/std::max(1,Merge[M].Games),Merge[M].Waves/std::max(1,Merge[M].Games));
	}
}
int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "";
	const int Seeds = argc > 2 ? std::max(1,std::atoi(argv[2])) : 2;
	if (Mode == "lab") Lab(Seeds,argc > 3 ? 1 : 2);
	else if (Mode == "strength") Bars(Seeds);
	else if (Mode == "merges") MergeLab(Seeds);
	else if (Mode == "games") Games(argc > 2 ? Seeds : 400,argc > 3 ? std::atoi(argv[3]) : 1,0);
	else if (Mode == "rules") for (int R = 0; R < Twisted; ++R) Games(argc > 2 ? Seeds : 120,argc > 3 ? std::atoi(argv[3]) : 1,R);
	else if (Mode == "souvenirs") for (int Stars : { 0, 25, 60, 90 }) Games(argc > 2 ? Seeds : 400,argc > 3 ? std::atoi(argv[3]) : 2,0,Stars ? Earned(Stars) : 1u << 31);
	else if (Mode == "days") for (int D = 0; D < (argc > 2 ? Seeds : 30); ++D) { const Dare X = Daily(D); Games(48,X.Level,X.Play,0,D); }
	else Check();
	return Failed ? 1 : 0;
}
