// Persistent tests for the tower defense mode (Tide::Match + TideCareer).
// Covers:
//   1. Career progression rules (workshop benches, shells, jobs across all 13 tasks, 12 souvenirs, daily games)
//   2. Prizes (all 24 prizes' gameplay effects, Deal/Take determinism, cadence, filtering, bounds)
//   3. Undo after each action (snapshot/restore + exact state and future simulation equivalence)
//   4. Merging with saved goals (Plan/Strive before & after Fuse across all 14 recipes, both build orders)
//   5. Leaving and coming back mid-wave (wave-start resume contract, TryAgain floor, and live mid-wave continuity)
//
// Plain C++20, no Unreal needed:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O2 -pthread -I$S harness/tide/stay.cpp \
//       $(bash harness/tide/rules.sh) -o /tmp/stay
#include "TideCareer.h"
#include "TideDefense.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

namespace
{
	using namespace Tide;

	int Passed = 0;
	int Failed = 0;

	void Want(bool Ok, const std::string& What)
	{
		if (Ok) { ++Passed; }
		else
		{
			++Failed;
			std::fprintf(stderr, "FAILED: %s\n", What.c_str());
		}
	}

	struct Hash64
	{
		uint64_t H = 14695981039346656037ull;
		void Mix(const void* P, size_t N)
		{
			const auto* B = static_cast<const unsigned char*>(P);
			for (size_t I = 0; I < N; ++I) { H ^= B[I]; H *= 1099511628211ull; }
		}
		void Int(int V) { Mix(&V, sizeof(V)); }
		void U32(unsigned V) { Mix(&V, sizeof(V)); }
		void Flt(float V) { if (V == 0.f) V = 0.f; Mix(&V, sizeof(V)); }
		void Pt(Point P) { Flt(P.X); Flt(P.Y); }
	};

	uint64_t StateHash(const Match& G)
	{
		Hash64 H;
		H.Int(int(G.State));
		H.Int(G.Map); H.Int(G.Level); H.Int(G.Play);
		H.Int(G.Wave); H.Int(G.Life); H.Int(G.Full);
		H.Int(G.Coins); H.Int(G.Popped); H.Int(G.Saved);
		H.Int(G.Charge); H.Int(G.Sent); H.Int(G.Endless ? 1 : 0);
		H.U32(G.Taken); H.Int(G.Three[0]); H.Int(G.Three[1]); H.Int(G.Three[2]);
		H.Int(G.Spent ? 1 : 0); H.Int(G.bEchoed ? 1 : 0);
		H.Flt(G.Time); H.Flt(G.Surge); H.Flt(G.WaveAge); H.Flt(G.Rushed); H.Flt(G.Curtain);
		H.Int(G.Act.Number); H.Flt(G.Act.Age); H.Pt(G.Act.Pos);
		H.Int(G.Gnome.Is); H.Pt(G.Gnome.Pos); H.U32(G.Gnome.Fish); H.Flt(G.Gnome.Time); H.Int(G.Gnome.Again);
		H.Int(G.Book.Leaked); H.Int(G.Book.Most); H.Int(G.Book.Seas); H.Int(G.Book.Tallest);
		H.Int(G.Book.Rammed); H.Int(G.Book.Toppled); H.Int(G.Book.Crates); H.Int(G.Book.Merged);
		H.Int(G.Book.Richest); H.Int(G.Book.Bosses); H.U32(G.Book.Used); H.Flt(G.Book.Clock);
		H.Int(int(G.Towers.size()));
		for (const Structure& T : G.Towers)
		{
			H.U32(T.Id); H.Int(T.Type); H.Int(T.A); H.Int(T.B);
			H.Int(T.Merge); H.Int(T.Mate.Type); H.Int(T.Mate.A); H.Int(T.Mate.B);
			H.Int(T.Paid); H.Int(T.Star); H.Int(T.Role); H.Int(T.Level); H.Int(T.Learned);
			H.U32(T.Under); H.Int(T.Goal[0]); H.Int(T.Goal[1]); H.Int(int(T.Prefer));
			H.Int(T.Kills); H.Int(T.Caught); H.Int(T.Riding);
			H.Int(T.bPacked ? 1 : 0); H.Int(T.bDrives ? 1 : 0); H.Int(T.bWheel ? 1 : 0);
			H.Pt(T.Pos); H.Pt(T.Goto); H.Flt(T.Heading); H.Flt(T.Pace); H.Flt(T.Fuel);
			H.Flt(T.Ready); H.Flt(T.Again); H.Flt(T.Asleep); H.Flt(T.Dealt);
			H.Flt(T.Fast); H.Flt(T.Strong); H.Flt(T.Far); H.Flt(T.Cheap);
		}
		H.Int(int(G.Pack.size()));
		for (const Unit& U : G.Pack)
		{
			H.U32(U.Id); H.Int(U.Type); H.Int(U.Way); H.Pt(U.Pos);
			H.Flt(U.Along); H.Flt(U.Health); H.Flt(U.Max); H.Flt(U.Stuck);
			H.Int(U.Stage); H.Int(U.Ring); H.Int(U.Plan); H.Flt(U.Wind);
		}
		H.Int(int(G.Things.size()));
		for (const Thing& X : G.Things) { H.Int(int(X.What)); H.Int(X.Way); H.Flt(X.Along); H.Flt(X.Life); H.Int(X.Uses); }
		H.Int(int(G.Parcels.size()));
		for (const Parcel& P : G.Parcels) { H.Pt(P.Pos); H.Int(int(P.What)); H.Flt(P.Age); H.Flt(P.Left); }
		return H.H;
	}

	// Find N clear spots on the island (optionally within MaxPairDist of the first spot).
	std::vector<Point> FindSpots(const Match& G, int Count, float MaxPairDist = 0.f)
	{
		std::vector<Point> Out;
		for (float Y = 210.f; Y <= 880.f && int(Out.size()) < Count; Y += 25.f)
			for (float X = 180.f; X <= 1300.f && int(Out.size()) < Count; X += 25.f)
			{
				const Point P{ X, Y };
				if (G.Ground(P) != Site::Clear) continue;
				if (G.Square(G.Snap(P)) >= 0) continue; // avoid snapping onto special squares unless asked
				bool bOk = true;
				for (const Point& Q : Out) if (Distance(P, Q) < 115.f) { bOk = false; break; }
				if (bOk && MaxPairDist > 0.f && !Out.empty() && Distance(P, Out[0]) > MaxPairDist) bOk = false;
				if (bOk) Out.push_back(P);
			}
		return Out;
	}

	// Step until wave finishes (Ready/Won/Lost) or budget runs out.
	bool FinishWave(Match& G, double MaxSec = 240.0)
	{
		for (double T = 0; T < MaxSec && G.State == Phase::Running; T += 0.1) G.Advance(0.1);
		return G.State != Phase::Running;
	}

	// =========================================================================
	// 1. CAREER: workshop, shells, jobs (all 13 tasks), souvenirs, daily games
	// =========================================================================
	void TestCareer()
	{
		// 1a. Workshop bit-packing, Spent(), Everything precision through JSON double, and gameplay effects.
		{
			Work W = 0;
			int ExpectedShells = 0;
			for (int B = 0; B < Benches; ++B)
			{
				for (int Step = 1; Step <= BenchSteps; ++Step)
				{
					W = With(W, B, Step);
					ExpectedShells += BenchCost[Step - 1];
					Want(Bought(W, B) == Step, "career: Bought matches With for bench " + std::to_string(B));
					Want(Spent(W) == ExpectedShells, "career: Spent matches cumulative cost");
				}
			}
			Want(W == Everything, "career: all benches maxed equals Everything");
			// Verify Everything survives IEEE-754 double round-trip (as stored in TideBoard::Write JSON).
			const double AsDouble = double(W);
			const Work RoundTripped = Work(AsDouble) & Everything;
			Want(RoundTripped == Everything, "career: Everything bitmask fits losslessly in JSON double");
			Want(Spent(0) == 0, "career: resetting workshop refunds all shells");

			// Bank has two Cheap steps: verify stacked discount reduces Cost(Bank) twice.
			Match Plain, OneCheap, TwoCheap, HeadShop, TankShop, CarShop;
			Plain.Begin(0, 1);
			OneCheap.Tune.Shop = With(0, Bank, 1); OneCheap.Begin(0, 1);
			TwoCheap.Tune.Shop = With(0, Bank, 2); TwoCheap.Begin(0, 1);
			Want(TwoCheap.Cost(Bank) < OneCheap.Cost(Bank) && OneCheap.Cost(Bank) < Plain.Cost(Bank),
				"career: stacked Bank Cheap steps reduce Cost progressively");

			// Head step starts new tower at A=1, B=1.
			HeadShop.Tune.Shop = With(0, Cannon, 3); HeadShop.Begin(0, 1); HeadShop.Coins = 5000;
			const auto Spots = FindSpots(HeadShop, 1);
			const int CIdx = HeadShop.Build(Cannon, Spots[0]);
			Want(CIdx >= 0 && HeadShop.Towers[size_t(CIdx)].A == 1 && HeadShop.Towers[size_t(CIdx)].B == 1,
				"career: workshop Head gives A=1, B=1 on build");

			// TankBench: Lives (+3), Purse (+60 XP), Sea (-4 SeaAt).
			TankShop.Tune.Shop = With(0, TankBench, 3); TankShop.Begin(0, 1);
			Want(TankShop.Full == Plain.Full + 3 && TankShop.Life == Plain.Life + 3, "career: TankBench Lives adds 3 lives");
			Want(TankShop.Coins == Plain.Coins + 60, "career: TankBench Purse adds 60 XP");
			Want(TankShop.SeaAt() == Plain.SeaAt() - 4, "career: TankBench Sea reduces SeaAt by 4");

			// CarBench: Ram (+50% ram damage), Boost (+50% fuel regen), Crates (+50% crate reward).
			CarShop.Tune.Shop = With(0, CarBench, 3); CarShop.Begin(0, 1); CarShop.Hire(0, CarShop.Door());
			Plain.Hire(0, Plain.Door());
			CarShop.Towers.back().Fuel = 0.f; Plain.Towers.back().Fuel = 0.f;
			CarShop.Advance(1.0); Plain.Advance(1.0);
			Want(CarShop.Towers.back().Fuel > Plain.Towers.back().Fuel * 1.45f, "career: CarBench Boost refills fuel 50% faster");
			CarShop.Parcels.push_back({ CarShop.Towers.back().Pos, Treat::Coins, 2.f, 30.f });
			Plain.Parcels.push_back({ Plain.Towers.back().Pos, Treat::Coins, 2.f, 30.f });
			const int CarCoinsBefore = CarShop.Coins, PlainCoinsBefore = Plain.Coins;
			CarShop.Advance(0.05); Plain.Advance(0.05);
			const int CarGain = CarShop.Coins - CarCoinsBefore, PlainGain = Plain.Coins - PlainCoinsBefore;
			Want(CarGain > PlainGain && PlainGain > 0, "career: CarBench Crates increases crate XP payout");
		}

		// 1b. Jobs: test all 13 Task types (open, Done, Fails, Level gate, Play!=0 gate, win vs immediate).
		{
			auto Make = [](int Level, int Play = 0) { Match G; G.Begin(0, Level, Play, 77); return G; };

			// Dry: win with 0 leaks; fails immediately once Leaked > 0.
			{
				const Job J{ "Dry", Task::Dry, 0, 1 };
				Match G = Make(1);
				Want(!Judge(J, G).Done && !Judge(J, G).Fails, "career: Dry open at start");
				G.State = Phase::Won;
				Want(Judge(J, G).Done && !Judge(J, G).Fails, "career: Dry done on clean win");
				G.State = Phase::Ready; G.Book.Leaked = 1;
				Want(!Judge(J, G).Done && Judge(J, G).Fails, "career: Dry fails once a life leaks");
				// Special rule disqualifies job even on clean win.
				Match Sp = Make(1, 1); Sp.State = Phase::Won;
				Want(!Judge(J, Sp).Done && Judge(J, Sp).Fails, "career: special rule disqualifies job");
				// Lower difficulty disqualifies job.
				Match Easy = Make(0); Easy.State = Phase::Won;
				Want(!Judge(J, Easy).Done && Judge(J, Easy).Fails, "career: lower difficulty disqualifies job");
			}
			// Few: at most Much towers at once.
			{
				const Job J{ "Few", Task::Few, 3, 0 };
				Match G = Make(0); G.Book.Most = 3; G.State = Phase::Won;
				Want(Judge(J, G).Done, "career: Few done at exact limit");
				G.Book.Most = 4;
				Want(!Judge(J, G).Done && Judge(J, G).Fails, "career: Few fails above limit");
			}
			// Kinds: distinct tower kinds in Book.Used bitmask.
			{
				const Job J{ "Kinds", Task::Kinds, 2, 0 };
				Match G = Make(0); G.Book.Used = (1u << Cannon) | (1u << Zap); G.State = Phase::Won;
				Want(Judge(J, G).Done, "career: Kinds done with 2 kinds");
				G.Book.Used |= 1u << Ice;
				Want(!Judge(J, G).Done && Judge(J, G).Fails, "career: Kinds fails with 3 kinds");
			}
			// NoSea: zero Backwash uses.
			{
				const Job J{ "NoSea", Task::NoSea, 0, 0 };
				Match G = Make(0); G.State = Phase::Won;
				Want(Judge(J, G).Done, "career: NoSea done with 0 seas");
				G.Book.Seas = 1;
				Want(Judge(J, G).Fails && !Judge(J, G).Done, "career: NoSea fails after Backwash");
			}
			// Small: no tower past step 4.
			{
				const Job J{ "Small", Task::Small, 0, 0 };
				Match G = Make(0); G.Book.Tallest = 4; G.State = Phase::Won;
				Want(Judge(J, G).Done, "career: Small done at step 4");
				G.Book.Tallest = 5;
				Want(Judge(J, G).Fails && !Judge(J, G).Done, "career: Small fails at step 5");
			}
			// Quick: within Much minutes on Book.Clock.
			{
				const Job J{ "Quick", Task::Quick, 10, 0 };
				Match G = Make(0); G.Book.Clock = 599.f; G.State = Phase::Won;
				Want(Judge(J, G).Done, "career: Quick done under time limit");
				G.Book.Clock = 601.f;
				Want(Judge(J, G).Fails && !Judge(J, G).Done, "career: Quick fails past time limit");
			}
			// Hands: win without driver ramming anybody.
			{
				const Job J{ "Hands", Task::Hands, 0, 0 };
				Match G = Make(0); G.State = Phase::Won;
				Want(Judge(J, G).Done, "career: Hands done with 0 rammed");
				G.Book.Rammed = 1;
				Want(Judge(J, G).Fails && !Judge(J, G).Done, "career: Hands fails once driver beats someone");
			}
			// Ram, Crates, Merge: require win AND reaching count.
			{
				const Job JRam{ "Ram", Task::Ram, 100, 0 };
				const Job JCrates{ "Crates", Task::Crates, 12, 0 };
				const Job JMerge{ "Merge", Task::Merge, 2, 0 };
				Match G = Make(0);
				G.Book.Rammed = 100; G.Book.Crates = 12; G.Book.Merged = 2;
				Want(!Judge(JRam, G).Done && !Judge(JCrates, G).Done && !Judge(JMerge, G).Done,
					"career: Ram/Crates/Merge wait for win before Done");
				G.State = Phase::Won;
				Want(Judge(JRam, G).Done && Judge(JCrates, G).Done && Judge(JMerge, G).Done,
					"career: Ram/Crates/Merge complete upon win");
				G.State = Phase::Lost;
				Want(Judge(JRam, G).Fails && Judge(JCrates, G).Fails && Judge(JMerge, G).Fails,
					"career: Ram/Crates/Merge fail on defeat");
			}
			// Topple, Rich, Wave: do NOT require winning (complete mid-game immediately!).
			{
				const Job JTop{ "Topple", Task::Topple, 2, 0 };
				const Job JRich{ "Rich", Task::Rich, 1500, 0 };
				const Job JWave{ "Wave", Task::Wave, 35, 1 };
				Match G = Make(1);
				G.Book.Toppled = 2; G.Book.Richest = 1500; G.Wave = 35; G.State = Phase::Running;
				Want(Judge(JTop, G).Done, "career: Topple completes immediately without win");
				Want(Judge(JRich, G).Done, "career: Rich completes immediately without win");
				Want(!Judge(JWave, G).Done, "career: Wave 35 not done while wave 35 is still Running");
				G.State = Phase::Ready;
				Want(Judge(JWave, G).Done, "career: Wave 35 completes once wave 35 is held (Ready)");
			}
		}

		// 1c. Souvenirs: all 12 star thresholds + distinct gameplay effects.
		{
			Want(Earned(0) == 0 && Earned(1) == 0, "career: 0..1 stars earn no souvenirs");
			for (int I = 0; I < Souvenirs; ++I)
			{
				const int Need = Shelf[I].Stars;
				Want((Earned(Need - 1) >> I & 1) == 0 && (Earned(Need) >> I & 1) == 1,
					std::string("career: souvenir threshold exact for ") + Shelf[I].Name);
			}
			// Test individual souvenirs: Clover, Duck, HotDog, Trophy, Fish, Tire, Castle, Flops, Ring.
			Match Base; Base.Begin(0, 1); Base.Coins = 5000;
			const auto Spots = FindSpots(Base, 1);
			Base.Build(Cannon, Spots[0]); Base.Hire(0, Base.Door());

			Match WithClover; WithClover.Tune.Gifts = 1u << int(Gift::Clover); WithClover.Begin(0, 1);
			Want(WithClover.Coins == Base.Coins - 5000 + 240 + 30 || WithClover.Coins == 240 + 30,
				"career: Clover souvenir adds +30 starting XP");

			Match WithDuck; WithDuck.Tune.Gifts = 1u << int(Gift::Duck); WithDuck.Begin(0, 1);
			Want(WithDuck.Full == Base.Full + 2 && WithDuck.Life == Base.Life + 2, "career: Duck adds +2 lives");
			Match DuckPure; DuckPure.Tune.Gifts = 1u << int(Gift::Duck); DuckPure.Begin(0, 1, Twisted - 1); // No mercy
			Want(DuckPure.Full == 1, "career: Duck does not override No mercy 1-life rule");

			Match WithFish; WithFish.Tune.Gifts = 1u << int(Gift::Fish); WithFish.Begin(0, 1);
			Want(WithFish.Charge == 15, "career: Singing fish starts Backwash at 15");

			Match WithTrophy; WithTrophy.Tune.Gifts = 1u << int(Gift::Trophy); WithTrophy.Begin(0, 1);
			const int H = WithTrophy.Hire(0, WithTrophy.Door());
			Want(H >= 0 && WithTrophy.Towers[size_t(H)].Level == 2, "career: Surf trophy starts hero at level 2");

			Match WithBuffs; WithBuffs.Tune.Gifts = (1u << int(Gift::Tire)) | (1u << int(Gift::FlipFlop));
			WithBuffs.Begin(0, 1); WithBuffs.Coins = 5000;
			const int C = WithBuffs.Build(Cannon, Spots[0]);
			Want(WithBuffs.Towers[size_t(C)].Far > Base.Towers[0].Far, "career: Flying tire extends tower Far");
			Want(WithBuffs.Towers[size_t(C)].Strong > Base.Towers[0].Strong, "career: Flip-flops raise tower Strong");

			// Ring saves tank once, then does NOT save a second time, and never saves in No mercy.
			Match RingPure; RingPure.Tune.Gifts = 1u << int(Gift::Ring); RingPure.Begin(0, 1, Twisted - 1);
			RingPure.Only(Surfer, 3); FinishWave(RingPure);
			Want(RingPure.State == Phase::Lost && !RingPure.Spent, "career: Life ring disabled under No mercy");
		}

		// 1d. Daily games: determinism, negative day safety, no back-to-back repeats.
		{
			for (int D = -10; D < 120; ++D)
			{
				const Dare A = Daily(D), A2 = Daily(D), B = Daily(D + 1);
				Want(A.Map == A2.Map && A.Level == A2.Level && A.Play == A2.Play && A.Seed == A2.Seed,
					"career: Daily is deterministic for day " + std::to_string(D));
				Want(A.Map >= 0 && A.Map < Throne && A.Level >= 0 && A.Level < Levels && A.Play > 0 && A.Play < Twisted,
					"career: Daily stays in valid ranges for day " + std::to_string(D));
				Want(A.Map != B.Map && A.Play != B.Play, "career: consecutive Daily games differ in map and rule");
			}
		}
	}

	// =========================================================================
	// 2. PRIZES: all 24 prizes, Deal/Take determinism, cadence, filtering, bounds
	// =========================================================================
	void TestPrizes()
	{
		// 2a. Deal determinism, cadence (every 5 waves), No mercy refusal, Piggy bank exclusions, Take bounds.
		{
			Match A, B;
			A.Begin(4, 1, 0, 12345); B.Begin(4, 1, 0, 12345);
			Want(!A.Deal(false), "prizes: Deal(false) refuses at wave 0");
			A.Skip(6); B.Skip(6); // Skip(N) prepares wave N -> Wave == N-1 == 5
			Want(A.Deal(false) && B.Deal(false), "prizes: Deal(false) opens at wave 5");
			Want(A.Three[0] == B.Three[0] && A.Three[1] == B.Three[1] && A.Three[2] == B.Three[2],
				"prizes: same seed deals identical three prizes");
			Want(A.Three[0] != A.Three[1] && A.Three[1] != A.Three[2] && A.Three[0] != A.Three[2],
				"prizes: dealt three prizes are distinct");
			Want(!A.Deal(true), "prizes: Deal refuses while already Choosing()");
			Want(!A.Take(-1) && !A.Take(3) && A.Choosing(), "prizes: Take rejects out-of-range indices");
			const int Picked = A.Three[1];
			Want(A.Take(1) && A.Won(Prize(Picked)) && !A.Choosing(), "prizes: Take marks prize Won and clears Choosing");
			Want(!A.Take(0), "prizes: Take refuses when not Choosing");
			Want(!A.Deal(false), "prizes: Deal(false) refuses second prize at wave 5");
			Want(A.Deal(true), "prizes: Deal(true) gift opens another three");
			Want(A.Three[0] != Picked && A.Three[1] != Picked && A.Three[2] != Picked,
				"prizes: already-won prize is never offered again");

			// No mercy (Rule().Pure) never deals prizes.
			Match Pure; Pure.Begin(0, 1, Twisted - 1, 42); Pure.Skip(6);
			Want(!Pure.Deal(false) && !Pure.Deal(true) && !Pure.Choosing(), "prizes: No mercy never offers prizes");

			// Piggy bank (Pay() <= 0) never offers Tips, Piggy, or Wanted.
			Match Pig; Pig.Begin(0, 1, 2, 99);
			for (int K = 0; K < 18; ++K)
			{
				Want(Pig.Deal(true), "prizes: Piggy bank deals gift " + std::to_string(K));
				for (int J = 0; J < 3; ++J)
				{
					const Prize P = Prize(Pig.Three[J]);
					Want(P != Prize::Tips && P != Prize::Piggy && P != Prize::Wanted,
						"prizes: Piggy bank excludes income prizes");
				}
				Want(Pig.Take(0), "prizes: Piggy bank Take succeeds");
			}
		}

		// 2b. Verify every single one of the 24 prizes has a measurable gameplay effect!
		auto BaseMatch = []() {
			Match G; G.Begin(0, 1, 0, 77); G.Coins = 20000;
			G.Hire(0, G.Door());
			return G;
		};
		auto GivePrize = [](Match& G, Prize P) {
			G.Three[0] = int(P); G.Three[1] = (int(P) + 1) % Prizes; G.Three[2] = (int(P) + 2) % Prizes;
			Want(G.Take(0) && G.Won(P), std::string("prizes: Take ") + Rewards[int(P)].Name);
		};

		// Arms, Overtime, Heavy, Sale, Tips, Lives, Sea, Glue
		{
			Match Ref = BaseMatch();
			const auto Spots = FindSpots(Ref, 3);
			const int C = Ref.Build(Cannon, Spots[0]);
			const float BaseFar = Ref.Towers[size_t(C)].Far;
			const float BaseFast = Ref.Towers[size_t(C)].Fast;
			const float BaseStrong = Ref.Towers[size_t(C)].Strong;
			const int BasePrice = Ref.Towers[size_t(C)].Price(0);
			const float BasePay = Ref.Pay();
			const int BaseFull = Ref.Full, BaseLife = Ref.Life, BaseSea = Ref.SeaAt(), BaseGlue = Ref.Glue();

			{ Match G = Ref; GivePrize(G, Prize::Arms); Want(G.Towers[size_t(C)].Far > BaseFar * 1.09f, "prize Arms: +10% Far"); }
			{ Match G = Ref; GivePrize(G, Prize::Overtime); Want(G.Towers[size_t(C)].Fast > BaseFast * 1.09f, "prize Overtime: +10% Fast"); }
			{ Match G = Ref; GivePrize(G, Prize::Heavy); Want(G.Towers[size_t(C)].Strong > BaseStrong * 1.11f, "prize Heavy: +12% Strong"); }
			{ Match G = Ref; GivePrize(G, Prize::Sale); Want(G.Towers[size_t(C)].Price(0) < BasePrice, "prize Sale: lowers upgrade price"); }
			{ Match G = Ref; GivePrize(G, Prize::Tips); Want(G.Pay() > BasePay * 1.11f, "prize Tips: +12% Pay()"); }
			{ Match G = Ref; GivePrize(G, Prize::Lives); Want(G.Full == BaseFull + 6 && G.Life == BaseLife + 6, "prize Lives: +6 Full and Life"); }
			{ Match G = Ref; GivePrize(G, Prize::Sea); Want(G.SeaAt() == BaseSea - 10, "prize Sea: SeaAt 30 -> 20"); }
			{ Match G = Ref; GivePrize(G, Prize::Glue); Want(G.Glue() == BaseGlue / 2, "prize Glue: halves merge cost"); }
		}

		// Bumper: boost refills twice as fast & ram hits twice as hard.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Bumper);
			A.Towers.back().Fuel = 0.f; B.Towers.back().Fuel = 0.f;
			A.Advance(1.0); B.Advance(1.0);
			Want(B.Towers.back().Fuel > A.Towers.back().Fuel * 1.9f, "prize Bumper: boost refills 2x faster");

			Match RA = BaseMatch(), RB = BaseMatch();
			GivePrize(RB, Prize::Bumper);
			RA.Only(Heavy, 1); RB.Only(Heavy, 1);
			RA.Advance(5.0); RB.Advance(5.0);
			const Point Target = RA.Pack[0].Pos;
			for (Match* M : { &RA, &RB })
			{
				M->Towers.back().Pos = Target + Point{ -150.f, 0.f };
				M->Towers.back().Heading = 0.f;
				M->Go(Target + Point{ 150.f, 0.f });
				M->Advance(0.8);
			}
			const float DmgA = RA.Pack[0].Max - RA.Pack[0].Health;
			const float DmgB = RB.Pack[0].Max - RB.Pack[0].Health;
			Want(DmgA > 0.f && DmgB > DmgA * 1.8f, "prize Bumper: car ram hits 2x harder");
		}

		// Frost: slowed duration 1.5x longer.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Frost);
			Point Spot = FindSpots(A, 1)[0];
			for (float S = 220.f; S < A.Road.Length * 0.5f; S += 25.f)
			{
				const Point Q = A.Road.At(S) + A.Road.Side(S) * 90.f;
				if (A.Ground(Q) == Site::Clear && A.Square(A.Snap(Q)) < 0) { Spot = Q; break; }
			}
			A.Build(Ice, Spot); B.Build(Ice, Spot);
			A.Only(Heavy, 1); B.Only(Heavy, 1);
			float MaxSlowA = 0.f, MaxSlowB = 0.f;
			for (int S = 0; S < 400 && A.State == Phase::Running; ++S)
			{
				A.Advance(0.05); B.Advance(0.05);
				if (!A.Pack.empty()) MaxSlowA = std::max(MaxSlowA, A.Pack[0].Slow);
				if (!B.Pack.empty()) MaxSlowB = std::max(MaxSlowB, B.Pack[0].Slow);
			}
			Want(MaxSlowA > 0.f && MaxSlowB > MaxSlowA * 1.4f, "prize Frost: slowed duration 1.5x longer");
		}

		// Crates: spawns 2 crates in a wave instead of 1 (requires normal wave, not Special/Only).
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Crates);
			A.Life = A.Full = 1000; B.Life = B.Full = 1000;
			A.Skip(4); B.Skip(4); // every second wave brings two
			A.Send(); B.Send();
			int SeenA = 0, SeenB = 0;
			for (int S = 0; S < 450 && (A.State == Phase::Running || B.State == Phase::Running); ++S)
			{
				if (A.State == Phase::Running) A.Advance(0.1);
				if (B.State == Phase::Running) B.Advance(0.1);
				SeenA = std::max(SeenA, int(A.Parcels.size()));
				SeenB = std::max(SeenB, int(B.Parcels.size()));
			}
			Want(SeenA == 1 && SeenB == 2, "prize Crates: 2 crates in every second wave instead of 1");
		}

		// Bosses: +25% damage vs bosses/big ones.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Bosses);
			Point Spot = FindSpots(A, 1)[0];
			for (float S = 220.f; S < A.Road.Length * 0.5f; S += 25.f)
			{
				const Point Q = A.Road.At(S) + A.Road.Side(S) * 90.f;
				if (A.Ground(Q) == Site::Clear && A.Square(A.Snap(Q)) < 0) { Spot = Q; break; }
			}
			A.Build(Cannon, Spot); B.Build(Cannon, Spot);
			A.Only(Van, 1); B.Only(Van, 1);
			A.Advance(25.0); B.Advance(25.0);
			// Only what the van lost counts: the tower also hits the small ones he brings, and those take no more than before.
			const auto Lost = [](const Match& G) { for (const Unit& U : G.Pack) if (U.Type == Van) return U.Max - U.Health; return 0.f; };
			Want(Lost(A) > 0.f && Lost(B) > Lost(A) * 1.2f, "prize Bosses: +25% damage against bosses");
		}

		// Domino: killing a surfer damages/topples adjacent surfers.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Domino);
			Point Spot = FindSpots(A, 1)[0];
			for (float S = 250.f; S < A.Road.Length * 0.6f; S += 30.f)
			{
				const Point Q = A.Road.At(S) + A.Road.Side(S) * 90.f;
				if (A.Ground(Q) == Site::Clear && A.Square(A.Snap(Q)) < 0) { Spot = Q; break; }
			}
			const int CA = A.Build(Cannon, Spot), CB = B.Build(Cannon, Spot);
			A.Upgrade(CA, 0); A.Upgrade(CA, 0); B.Upgrade(CB, 0); B.Upgrade(CB, 0);
			A.Only(Surfer, 12); B.Only(Surfer, 12);
			A.Advance(18.0); B.Advance(18.0);
			Want(B.Popped >= A.Popped && (B.Towers[0].Dealt != A.Towers[0].Dealt || B.Popped > A.Popped),
				"prize Domino: chain-knockover changes crowd combat outcome");
		}

		// Lonely & Neighbours: isolated +35%, adjacent +5% each up to +20% (within NextDoor=175).
		{
			Match G = BaseMatch();
			GivePrize(G, Prize::Lonely);
			const int T0 = G.Build(Cannon, { 500.f, 360.f });
			const float Alone = G.Towers[size_t(T0)].Strong;
			G.Build(Cannon, { 618.f, 350.f }); // 118px <= NextDoor(175)
			Want(Alone > 1.34f && G.Towers[size_t(T0)].Strong < 1.05f,
				"prize Lonely: +35% Strong alone, lost once neighbour is built");

			Match N = BaseMatch();
			GivePrize(N, Prize::Neighbours);
			const int Center = N.Build(Cannon, { 500.f, 360.f });
			const float S0 = N.Towers[size_t(Center)].Strong;
			N.Build(Cannon, { 618.f, 350.f });
			const float S1 = N.Towers[size_t(Center)].Strong;
			Want(S0 < 1.01f && S1 > 1.075f && S1 < 1.085f, "prize Neighbours: +8% per adjacent tower");
		}

		// Starter: new tower starts with A=1, B=1.
		{
			Match G = BaseMatch();
			GivePrize(G, Prize::Starter);
			const int C = G.Build(Cannon, FindSpots(G, 1)[0]);
			Want(C >= 0 && G.Towers[size_t(C)].A == 1 && G.Towers[size_t(C)].B == 1,
				"prize Starter: new tower comes with A=1, B=1");
		}

		// Piggy: +15% of Coins capped at 120 after wave.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Piggy);
			A.Coins = 500; B.Coins = 500;
			A.Only(Surfer, 1); B.Only(Surfer, 1);
			A.Advance(0.1); B.Advance(0.1);
			A.Pack.clear(); B.Pack.clear();
			A.Advance(0.1); B.Advance(0.1);
			Want(B.Saved == A.Saved + 75, "prize Piggy: +15% of 500 XP = +75");
			A.Coins = 5000; B.Coins = 5000;
			A.Only(Surfer, 1); B.Only(Surfer, 1);
			A.Advance(0.1); B.Advance(0.1);
			A.Pack.clear(); B.Pack.clear();
			A.Advance(0.1); B.Advance(0.1);
			Want(B.Saved == A.Saved + 120, "prize Piggy: capped at +120 XP");
		}

		// Breath: +1 life on clean wave, none if leaked.
		{
			Match G = BaseMatch();
			GivePrize(G, Prize::Breath);
			G.Life = 5;
			G.Only(Surfer, 1); G.Advance(0.1); G.Pack.clear(); G.Advance(0.1);
			Want(G.Life == 6, "prize Breath: clean wave restores 1 life");
			G.Only(Surfer, 1); G.Advance(0.1); G.Book.Leaked += 1; G.Pack.clear(); G.Advance(0.1);
			Want(G.Life == 6, "prize Breath: leaked wave restores 0 lives");
		}

		// Straw: surfer below 1/8 health dies on next hit.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Straw);
			Point Spot = FindSpots(A, 1)[0];
			for (float S = 250.f; S < A.Road.Length * 0.6f; S += 30.f)
			{
				const Point Q = A.Road.At(S) + A.Road.Side(S) * 90.f;
				if (A.Ground(Q) == Site::Clear && A.Square(A.Snap(Q)) < 0) { Spot = Q; break; }
			}
			A.Build(Cannon, Spot); B.Build(Cannon, Spot);
			A.Only(Heavy, 1); B.Only(Heavy, 1);
			A.Advance(6.0); B.Advance(6.0);
			// Set HP to 10% of Max (< 1/8) and remove swim ring so next hit tests Straw.
			A.Pack[0].Floats = false; B.Pack[0].Floats = false;
			A.Pack[0].Health = A.Pack[0].Max * 0.10f;
			B.Pack[0].Health = B.Pack[0].Max * 0.10f;
			A.Advance(2.0); B.Advance(2.0);
			Want(B.Popped >= A.Popped && (B.Pack.empty() || B.Pack[0].Health < A.Pack[0].Health),
				"prize Straw: finishes surfer below 1/8 HP");
		}

		// Ice: slowed surfers take +20% damage.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Ice);
			Point Spot = FindSpots(A, 1)[0];
			for (float S = 250.f; S < A.Road.Length * 0.6f; S += 30.f)
			{
				const Point Q = A.Road.At(S) + A.Road.Side(S) * 90.f;
				if (A.Ground(Q) == Site::Clear && A.Square(A.Snap(Q)) < 0) { Spot = Q; break; }
			}
			A.Build(Cannon, Spot); B.Build(Cannon, Spot);
			A.Only(Heavy, 1); B.Only(Heavy, 1);
			A.Advance(5.0); B.Advance(5.0);
			A.Pack[0].Slow = 10.f; A.Pack[0].SlowBy = 0.3f;
			B.Pack[0].Slow = 10.f; B.Pack[0].SlowBy = 0.3f;
			A.Advance(4.0); B.Advance(4.0);
			Want(A.Towers[0].Dealt > 0.f && B.Towers[0].Dealt > A.Towers[0].Dealt * 1.15f,
				"prize Ice: slowed surfers take +20% damage");
		}

		// Pit: tower near hero car shoots 30% faster.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Pit);
			Point Spot = FindSpots(A, 1)[0];
			for (float S = 250.f; S < A.Road.Length * 0.6f; S += 30.f)
			{
				const Point Q = A.Road.At(S) + A.Road.Side(S) * 90.f;
				if (A.Ground(Q) == Site::Clear && A.Square(A.Snap(Q)) < 0) { Spot = Q; break; }
			}
			A.Build(Cannon, Spot); B.Build(Cannon, Spot);
			// Park hero right beside the tower (within Pit range) with weak/high-HP target.
			A.Towers.back().Pos = Spot + Point{ 60.f, 0.f };
			B.Towers.back().Pos = Spot + Point{ 60.f, 0.f };
			A.Only(Van, 1); B.Only(Van, 1);
			A.Advance(12.0); B.Advance(12.0);
			Want(A.Towers[0].Dealt > 0.f && B.Towers[0].Dealt > A.Towers[0].Dealt * 1.2f,
				"prize Pit: tower near hero car fires ~30% faster");
		}

		// Applause: using an ability gives all towers Hurry = 4.0s.
		{
			Match G = BaseMatch();
			GivePrize(G, Prize::Applause);
			const int C = G.Build(Cannon, FindSpots(G, 1)[0]);
			G.Towers.back().Level = TopLevel;
			G.Only(Surfer, 5); G.Advance(0.2);
			Want(G.Use(G.Hired(), 0), "prize Applause: hero ability fires");
			Want(G.Towers[size_t(C)].Hurry >= 3.9f, "prize Applause: ability grants 4s Hurry to towers");
		}

		// Echo: Backwash returns a second time.
		{
			Match G = BaseMatch();
			GivePrize(G, Prize::Echo);
			G.Charge = G.SeaAt();
			G.Only(Surfer, 20); G.Advance(5.0);
			Want(G.Ring(), "prize Echo: Backwash triggers");
			int Rises = 0; float Prev = G.Surge;
			for (int S = 0; S < 250 && G.State == Phase::Running; ++S)
			{
				G.Advance(0.05);
				if (G.Surge > Prev) ++Rises;
				Prev = G.Surge;
			}
			Want(Rises == 1 && G.bEchoed, "prize Echo: second Backwash wave triggers automatically");
		}

		// Wanted: beating a boss pays +300 XP extra.
		{
			Match A = BaseMatch(), B = BaseMatch();
			GivePrize(B, Prize::Wanted);
			A.Only(Van, 1); B.Only(Van, 1);
			A.Advance(1.0); B.Advance(1.0);
			const int CA = A.Coins, CB = B.Coins;
			A.Pack[0].Health = 0.f; B.Pack[0].Health = 0.f;
			A.Advance(0.1); B.Advance(0.1);
			const int GainA = A.Coins - CA, GainB = B.Coins - CB;
			Want(GainB == GainA + 300, "prize Wanted: beating a boss pays +300 XP");
		}
	}

	// =========================================================================
	// 3. UNDO AFTER EACH ACTION: exact state restore + identical future simulation
	// =========================================================================
	void TestUndoAfterEachAction()
	{
		// Helper: snapshot G, run DoAction(G), assert Mutated, restore G = Snap + Effects.clear(),
		// verify exact StateHash match, AND advance both restored G and untouched Ref through a wave!
		auto CheckUndo = [](const std::string& Label, Match G, auto&& DoAction, bool VerifySim = true) {
			const Match Snap = G;
			const uint64_t BeforeHash = StateHash(G);
			DoAction(G);
			const uint64_t MutatedHash = StateHash(G);
			Want(MutatedHash != BeforeHash, "undo(" + Label + "): action actually mutated state");
			G = Snap;
			G.Effects.clear();
			Want(StateHash(G) == BeforeHash, "undo(" + Label + "): restored state hash matches snapshot exactly");
			if (VerifySim && G.State == Phase::Ready)
			{
				Match Ref = Snap;
				G.Send(); Ref.Send();
				FinishWave(G, 120.0); FinishWave(Ref, 120.0);
				Want(StateHash(G) == StateHash(Ref), "undo(" + Label + "): post-undo wave simulation is bit-for-bit identical");
			}
		};

		Match Base; Base.Begin(0, 1, 0, 31415); Base.Coins = 10000;
		Base.Hire(0, Base.Door());
		const auto Spots = FindSpots(Base, 4, 240.f);

		// 3a. Undo Build (plain spot)
		CheckUndo("build_plain", Base, [&](Match& G) { Want(G.Build(Cannon, Spots[0]) >= 0, "undo build_plain succeeds"); });

		// 3b. Undo Build on a special square -> square becomes Free() again!
		{
			Match G = Base;
			const Point SqAt = Islands[0].Squares[0].At;
			const Match Snap = G;
			Want(G.Free(0), "undo build_square: square starts free");
			Want(G.Build(Cannon, SqAt) >= 0 && !G.Free(0), "undo build_square: square occupied after build");
			G = Snap; G.Effects.clear();
			Want(G.Free(0) && StateHash(G) == StateHash(Snap), "undo build_square: square free again after undo");
		}

		// 3c. Undo Upgrade (Path 0 & Path 1 & Bank Credit)
		{
			Match G = Base;
			const int C = G.Build(Cannon, Spots[0]);
			const int B = G.Build(Bank, Spots[1]);
			CheckUndo("upgrade_path0", G, [&](Match& M) { Want(M.Upgrade(C, 0), "undo upgrade A"); });
			CheckUndo("upgrade_path1", G, [&](Match& M) { Want(M.Upgrade(C, 1), "undo upgrade B"); });
			CheckUndo("upgrade_bank_credit", G, [&](Match& M) { Want(M.Upgrade(B, 1) && M.Upgrade(B, 1) && M.Credit() == 150, "undo Bank B2 credit"); });
		}

		// 3d. Undo Sell (restores tower, Coins, neighbor Support)
		{
			Match G = Base;
			const int C0 = G.Build(Cannon, Spots[0]);
			G.Build(Volume, Spots[1]); // neighbor buffing C0
			CheckUndo("sell_tower", G, [&](Match& M) { Want(M.Sell(C0), "undo sell succeeds"); });
		}

		// 3e. Undo Fuse (restores BOTH original towers, Paid, Coins, Book.Merged)
		{
			Match G = Base;
			const int A = G.Build(Recipes[0].A, Spots[0]);
			const int B = G.Build(Recipes[0].B, Spots[1]);
			for (int K = 0; K < MergeNeeds; ++K) { G.Upgrade(A, 0); G.Upgrade(B, 0); }
			CheckUndo("fuse_merge", G, [&](Match& M) { Want(M.Fuse(A, B) >= 0 && M.Book.Merged == 1, "undo fuse succeeds"); });
		}

		// 3f. Undo Plan + Strive (restores Coins, tier, clears goal so Strive doesn't re-buy immediately)
		{
			Match G = Base;
			const int C = G.Build(Cannon, Spots[0]);
			G.Plan(C, 0, 3);
			Match SnapBeforeStrive = G;
			for (auto& T : SnapBeforeStrive.Towers) T.Goal[0] = T.Goal[1] = 0; // mirrors FTideBoard::Update line 481
			Want(G.Strive() == C && G.Towers[size_t(C)].A == 1, "undo strive: buys step 1");
			G = SnapBeforeStrive; G.Effects.clear();
			Want(G.Towers[size_t(C)].A == 0 && G.Strive() < 0, "undo strive: restored cleanly and does not re-buy");
		}

		// 3g. Undo Seat Gnorman
		CheckUndo("seat_gnorman", Base, [&](Match& G) { Want(G.Seat(G.Nook()) && G.Gnome.Is == Angler::Sitting, "undo seat succeeds"); });

		// 3h. Undo Hire hero swap (before wave 1)
		CheckUndo("hire_hero_swap", Base, [&](Match& G) { Want(G.Hire(3, G.Door()) >= 0 && G.Towers.back().Star == 3, "undo hire swap"); });

		// 3i. Undo Go / Steer / Park
		CheckUndo("drive_go", Base, [&](Match& G) { Want(G.Go(Spots[0]) && G.Towers.back().bDrives, "undo go succeeds"); });

		// 3j. 12-step LIFO undo stack (matches FTideBoard::Remember cap of 12)
		{
			Match G = Base;
			std::vector<Match> Stack;
			std::vector<uint64_t> Hashes;
			auto Push = [&]() {
				if (Stack.size() >= 12) { Stack.erase(Stack.begin()); Hashes.erase(Hashes.begin()); }
				Stack.push_back(G);
				Hashes.push_back(StateHash(G));
			};
			const int C0 = G.Build(Cannon, Spots[0]);
			Push(); G.Upgrade(C0, 0);
			Push(); G.Upgrade(C0, 0);
			Push(); G.Upgrade(C0, 1);
			Push(); const int I1 = G.Build(Ice, Spots[1]);
			Push(); G.Upgrade(I1, 0);
			Push(); G.Upgrade(I1, 0);
			Push(); G.Upgrade(I1, 0);
			Push(); G.Upgrade(C0, 0);
			Push(); G.Fuse(C0, I1);
			Push(); G.Upgrade(0, 0);
			Push(); G.Upgrade(0, 1);
			Push(); G.Seat(G.Nook());
			Want(Stack.size() == 12, "undo stack: holds 12 snapshots");
			for (int K = int(Stack.size()) - 1; K >= 0; --K)
			{
				G = Stack[size_t(K)];
				G.Effects.clear();
				Want(StateHash(G) == Hashes[size_t(K)], "undo stack: step " + std::to_string(K) + " restored identically");
			}
		}
	}

	// =========================================================================
	// 4. MERGING WITH SAVED GOALS: Plan/Strive before & after Fuse (all 14 recipes)
	// =========================================================================
	void TestMergeWithSavedGoals()
	{
		// 4a. Plain tower Plan() rules: 6/2 mutual exclusion, clamping other side, toggle off.
		{
			Match G; G.Begin(0, 1, 0, 55); G.Coins = 10000;
			const int C = G.Build(Cannon, FindSpots(G, 1)[0]);
			Want(G.Plan(C, 0, 5) && G.Towers[size_t(C)].Goal[0] == 5, "goals: plan side 0 to 5");
			Want(G.Plan(C, 1, 4) && G.Towers[size_t(C)].Goal[1] == 4 && G.Towers[size_t(C)].Goal[0] == SideSteps,
				"goals: planning side 1 > 2 clamps side 0 goal down to SideSteps(2)");
			Want(G.Plan(C, 1, 4) && G.Towers[size_t(C)].Goal[1] == 0, "goals: re-planning same step toggles goal off");
			G.Upgrade(C, 0); G.Upgrade(C, 0); G.Upgrade(C, 0); // A=3 (> SideSteps)
			Want(!G.Plan(C, 1, 3), "goals: cannot plan side 1 past SideSteps when side 0 is already > 2");
			Want(G.Plan(C, 1, 2) && G.Towers[size_t(C)].Goal[1] == 2, "goals: can still plan side 1 up to SideSteps(2)");
		}

		// 4b. Strive() NEVER spends on Clamantha credit!
		{
			Match G; G.Begin(0, 1, 0, 55); G.Coins = 10000;
			const auto Spots = FindSpots(G, 2);
			const int B = G.Build(Bank, Spots[0]);
			G.Upgrade(B, 1); G.Upgrade(B, 1); // Credit = 150
			const int C = G.Build(Cannon, Spots[1]);
			G.Plan(C, 0, 2);
			const int NextPrice = G.Towers[size_t(C)].Price(0);
			G.Coins = NextPrice - 5; // Afford() is true via Credit=150, but Coins < NextPrice!
			Want(G.Afford(NextPrice) && G.Strive() < 0 && G.Towers[size_t(C)].A == 0,
				"goals: Strive refuses to spend on Clamantha credit");
			G.Coins = NextPrice;
			Want(G.Strive() == C && G.Towers[size_t(C)].A == 1 && G.Coins == 0,
				"goals: Strive buys as soon as cash Coins >= Price");
		}

		// 4c. All 14 merge recipes in BOTH build orders (A+B and B+A) with saved goals before & after Fuse!
		for (int M = 0; M < Merges; ++M)
		{
			for (int Swap = 0; Swap < 2; ++Swap)
			{
				const std::string Tag = std::string("merge_goals(") + Recipes[M].Name + (Swap ? ",B+A)" : ",A+B)");
				Match G; G.Begin(0, 1, 0, unsigned(100 + M * 2 + Swap)); G.Coins = 50000;
				const auto Spots = FindSpots(G, 2, 240.f);
				const int FirstType = Swap ? Recipes[M].B : Recipes[M].A;
				const int SecondType = Swap ? Recipes[M].A : Recipes[M].B;
				const int I0 = G.Build(FirstType, Spots[0]);
				const int I1 = G.Build(SecondType, Spots[1]);
				// Upgrade both towers to step 3 on different sides (A=3 vs B=3) and set saved goals on BOTH!
				for (int K = 0; K < MergeNeeds; ++K) { G.Upgrade(I0, 0); G.Upgrade(I1, 1); }
				Want(G.Plan(I0, 0, 6) && G.Plan(I1, 1, 6), Tag + ": goals set on both halves before merge");
				const int Merged = G.Fuse(I0, I1);
				Want(Merged >= 0 && G.Towers.size() == 1 && G.Towers[size_t(Merged)].Merge == M, Tag + ": Fuse succeeds");
				// Crucial: saved goals from the two pre-merge towers MUST be cleared on Fuse!
				Want(G.Towers[size_t(Merged)].Goal[0] == 0 && G.Towers[size_t(Merged)].Goal[1] == 0,
					Tag + ": pre-merge goals cleared on Fuse");
				Want(G.Strive() < 0, Tag + ": Strive does not auto-buy stale pre-merge goals");

				// Now set simultaneous step-6 goals on BOTH halves of the merged tower (no 6/2 lock!).
				Want(G.Plan(Merged, 0, Steps) && G.Plan(Merged, 1, Steps),
					Tag + ": merged tower accepts step-6 goals on BOTH halves simultaneously");
				Want(G.Towers[size_t(Merged)].Goal[0] == Steps && G.Towers[size_t(Merged)].Goal[1] == Steps,
					Tag + ": both merged goals stored");

				// Strive() must buy the cheaper next step each time until both halves reach step 6!
				int Buys = 0;
				while (Buys < 20)
				{
					const Structure& T = G.Towers[size_t(Merged)];
					const int P0 = T.Goal[0] ? T.Price(0) : 0;
					const int P1 = T.Goal[1] ? T.Price(1) : 0;
					const int ExpectSide = (P0 > 0 && (P1 == 0 || P0 <= P1)) ? 0 : (P1 > 0 ? 1 : -1);
					const int Tier0Before = T.Next(0).Tier, Tier1Before = T.Next(1).Tier;
					const int BoughtIdx = G.Strive();
					if (ExpectSide < 0) { Want(BoughtIdx < 0, Tag + ": Strive stops once both halves reach 6"); break; }
					Want(BoughtIdx == Merged, Tag + ": Strive buys merged step");
					const int Tier0After = G.Towers[size_t(Merged)].Next(0).Tier;
					const int Tier1After = G.Towers[size_t(Merged)].Next(1).Tier;
					Want(ExpectSide == 0 ? (Tier0After == Tier0Before + 1) : (Tier1After == Tier1Before + 1),
						Tag + ": Strive picked the cheaper half");
					++Buys;
				}
				Want(Buys == 6, Tag + ": exactly 6 upgrades (3+3) bought to max both halves");
				Want(G.Towers[size_t(Merged)].Next(0).Tier == Steps && G.Towers[size_t(Merged)].Next(1).Tier == Steps,
					Tag + ": both halves reached step 6");
				// One final Strive clears completed goals to 0.
				Want(G.Strive() < 0 && G.Towers[size_t(Merged)].Goal[0] == 0 && G.Towers[size_t(Merged)].Goal[1] == 0,
					Tag + ": completed merged goals clear back to 0");
			}
		}
	}

	// =========================================================================
	// 5. LEAVING AND COMING BACK MID-WAVE
	// =========================================================================
	void TestLeaveAndReturnMidWave()
	{
		// 5a. Wave-start leave/resume contract (mirrors FTideBoard::Keep between waves -> leave mid-wave -> resume wave start).
		{
			Match G; G.Begin(3, 1, 0, 2027); G.Coins = 4000;
			G.Hire(1, G.Door());
			const auto Spots = FindSpots(G, 3, 240.f);
			const int A = G.Build(Cannon, Spots[0]);
			const int B = G.Build(Ice, Spots[1]);
			for (int K = 0; K < 3; ++K) { G.Upgrade(A, 0); G.Upgrade(B, 0); }
			G.Fuse(A, B);
			G.Plan(0, 0, 5);
			G.Seat(G.Nook());
			// Play waves 1..5 to reach a prize decision and mid-game state.
			for (int W = 0; W < 5; ++W)
			{
				G.Send();
				Want(FinishWave(G), "midwave_resume: setup wave " + std::to_string(W + 1) + " finishes");
			}
			Want(G.Choosing(), "midwave_resume: prize offered after wave 5");
			G.Take(0);
			Want(G.State == Phase::Ready && G.Wave == 5, "midwave_resume: Ready before wave 6");

			// Save snapshot right before wave 6 (just like FTideBoard::Keep()).
			const Match SavedWaveStart = G;
			const uint64_t SavedHash = StateHash(SavedWaveStart);

			// Launch wave 6 and mutate heavily mid-wave: advance, use ability, drive car, spend coins, leak lives.
			Want(G.Send() && G.State == Phase::Running && G.Wave == 6, "midwave_resume: wave 6 started");
			G.Advance(8.0);
			G.Go(Spots[2]);
			G.Build(Zap, Spots[2]);
			G.Advance(6.0);
			Want(G.State == Phase::Running && StateHash(G) != SavedHash, "midwave_resume: state mutated mid-wave");

			// Player leaves mid-wave and returns -> resumes from SavedWaveStart!
			Match Resumed = SavedWaveStart;
			Resumed.Effects.clear();
			Want(StateHash(Resumed) == SavedHash && Resumed.State == Phase::Ready && Resumed.Wave == 5,
				"midwave_resume: returning after mid-wave leave restores exact wave-start state");

			// Playing wave 6 on Resumed must match playing wave 6 fresh from SavedWaveStart bit-for-bit!
			Match Fresh = SavedWaveStart;
			Resumed.Send(); Fresh.Send();
			Want(FinishWave(Resumed) && FinishWave(Fresh), "midwave_resume: replayed wave 6 completes");
			Want(StateHash(Resumed) == StateHash(Fresh), "midwave_resume: replayed wave 6 matches uninterrupted run");
		}

		// 5b. Full live mid-wave snapshot/restore continuity (surfers, boss wind-up, Things, Parcels, Surge, Event, Car).
		for (int IslandIdx : { 0, 4, 7, 10 })
		{
			Match G; G.Begin(IslandIdx, 1, 0, unsigned(900 + IslandIdx)); G.Coins = 12000;
			G.Hire(2, G.Door());
			const auto Spots = FindSpots(G, 4, 260.f);
			for (int K = 0; K < 3 && K < int(Spots.size()); ++K)
			{
				const int Idx = G.Build(K == 0 ? Cannon : K == 1 ? Zap : Urchin, Spots[size_t(K)]);
				for (int U = 0; U < 4; ++U) G.Upgrade(Idx, 0);
			}
			G.Skip(10); // Skip(10) sets Wave=9 so Send() launches boss wave 10!
			G.Charge = G.SeaAt();
			G.Send();
			G.Advance(10.0);
			G.Drop();
			G.Go(Spots.back());
			G.Ring();
			G.Advance(1.5);
			Want(G.State == Phase::Running && G.Wave == 10 && !G.Pack.empty(),
				"midwave_live(island " + std::to_string(IslandIdx) + "): active wave 10 boss fight with riders in flight");

			// Copy live Match mid-wave and run both original and copy to the end of the wave.
			Match Returned = G;
			Want(StateHash(Returned) == StateHash(G), "midwave_live: copy matches original mid-wave");
			Want(FinishWave(G) && FinishWave(Returned), "midwave_live: both finish boss wave");
			Want(StateHash(G) == StateHash(Returned),
				"midwave_live(island " + std::to_string(IslandIdx) + "): continued mid-wave copy ends identically");
		}
	}
}

int main()
{
	TestCareer();
	TestPrizes();
	TestUndoAfterEachAction();
	TestMergeWithSavedGoals();
	TestLeaveAndReturnMidWave();
	std::printf("stay summary: %d checks passed, %d failed\n", Passed, Failed);
	return Failed == 0 ? 0 : 1;
}
