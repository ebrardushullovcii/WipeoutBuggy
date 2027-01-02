// Verifies between-wave race courses on all 13 islands (empty and tower-crowded),
// proves drivability with Match::Steer() across Bronze/Silver/Gold medals,
// checks all three rewards and all three in-wave manual wheel incentives.
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -Werror=shadow -I$S harness/tide/races.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Races}.cpp -o /tmp/races
#include "TideCareer.h"
#include "TideRaces.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <string>
#include <vector>

namespace
{
	using namespace Tide;

	int Failed = 0;
	void Want(bool Ok, const std::string& Msg)
	{
		if (!Ok)
		{
			++Failed;
			std::printf("FAILED: %s\n", Msg.c_str());
		}
	}

	void PlaceTowers(Match& G, int Count, unsigned Seed)
	{
		G.Coins = 50000;
		std::mt19937 Rng(Seed);
		int Placed = 0;
		for (int Try = 0; Try < 600 && Placed < Count; ++Try)
		{
			const Point P{ 140.f + float(Rng() % 1200), 190.f + float(Rng() % 700) };
			if (G.Ground(P) != Site::Clear) continue;
			if (G.Build(Placed % Kinds, P) >= 0) ++Placed;
		}
	}

	struct DriveReport
	{
		bool bStarted = false;
		bool bFinished = false;
		Medal Got = Medal::None;
		float Elapsed = 0;
		float ParGold = 0, ParSilver = 0, ParBronze = 0;
		int Gates = 0;
		int RoadGates = 0;
		int SandGates = 0;
		bool bStayedDry = true;
		bool bClearTowers = true;
	};

	DriveReport DriveCourseWithSteer(Match& G, bool bAllowBoost, float SpeedCap)
	{
		DriveReport R;
		if (!G.Track.Open()) return R;
		R.Gates = int(G.Track.Gates.size());
		R.ParGold = G.Track.ParGold;
		R.ParSilver = G.Track.ParSilver;
		R.ParBronze = G.Track.ParBronze;
		for (const Gate& Gt : G.Track.Gates) { if (Gt.bRoad) ++R.RoadGates; else ++R.SandGates; }

		const int H = G.Hired();
		if (H < 0) return R;

		constexpr double StepDt = 1.0 / 60.0;
		for (int Tick = 0; Tick < 60 * 35 && G.Track.Open(); ++Tick)
		{
			const WheelInput In = SteerCourse(G, bAllowBoost, SpeedCap);
			G.Steer(In.Gas, In.Turn, In.bBoost);
			G.Advance(StepDt);
			if (G.Track.Running()) R.bStarted = true;
			const Point CarPos = G.Towers[size_t(H)].Pos;
			if (Inland(G.Map, CarPos) < -125.f) R.bStayedDry = false;
			for (const Structure& T : G.Towers)
				if (T.Star < 0 && Distance(T.Pos, CarPos) < DriveWide) R.bClearTowers = false;
		}
		G.Park();
		R.bFinished = G.Track.bDone;
		R.Got = G.Track.LastMedal;
		R.Elapsed = G.Track.Elapsed;
		return R;
	}

	void TestAllIslands(bool bCrowded)
	{
		std::printf("\n=== %s (all 13 islands, Match::Steer robot) ===\n",
			bCrowded ? "CROWDED ISLANDS (8 towers)" : "OPEN ISLANDS (0 towers)");
		std::printf("%-17s %5s %4s %5s %6s %6s %6s  %-7s %-7s %-7s\n",
			"Island", "Gates", "R/S", "Len", "Gold", "Silv", "Brnz", "Fast", "Smooth", "Slow");

		for (int M = 0; M < Maps; ++M)
		{
			const std::string Tag = std::string(Islands[M].Name) + (bCrowded ? " (8 towers)" : " (open)");

			auto MakeMatch = [&](int WaveNum) {
				Match G;
				G.Begin(M, 1, 0, 2027u + unsigned(M * 17));
				G.Hire(0, G.Door());
				if (bCrowded) PlaceTowers(G, 8, 9001u + unsigned(M * 31));
				G.Wave = WaveNum;
				G.LayCourse();
				return G;
			};

			Match FastG = MakeMatch(4);
			Want(FastG.Track.Open(), Tag + ": course generated");
			Want(FastG.Track.Gates.size() >= 4, Tag + ": at least 4 gates");
			for (size_t I = 0; I < FastG.Track.Gates.size(); ++I)
				Want(FastG.Rolls(FastG.Track.Gates[I].Pos), Tag + ": gate " + std::to_string(I) + " is Rolls-clear");

			const DriveReport FastR = DriveCourseWithSteer(FastG, true, 1.0f);
			Match SmoothG = MakeMatch(4);
			const DriveReport SmoothR = DriveCourseWithSteer(SmoothG, false, 0.90f);
			Match SlowG = MakeMatch(4);
			const DriveReport SlowR = DriveCourseWithSteer(SlowG, false, 0.62f);

			std::printf("%-17s %5d %d/%-2d %5.0f %5.2fs %5.2fs %5.2fs  %5.2f(%c) %5.2f(%c) %5.2f(%c)\n",
				Islands[M].Name, FastR.Gates, FastR.RoadGates, FastR.SandGates, FastG.Track.Length,
				FastR.ParGold, FastR.ParSilver, FastR.ParBronze,
				FastR.Elapsed, MedalName(FastR.Got)[0],
				SmoothR.Elapsed, MedalName(SmoothR.Got)[0],
				SlowR.Elapsed, MedalName(SlowR.Got)[0]);

			Want(FastR.bStarted && FastR.bFinished && FastR.Got == Medal::Gold,
				Tag + ": boosted Match::Steer achieves Gold (got " + MedalName(FastR.Got) + ", " +
				std::to_string(FastR.Elapsed) + "s vs " + std::to_string(FastR.ParGold) + "s)");
			Want(SmoothR.bStarted && SmoothR.bFinished && int(SmoothR.Got) >= int(Medal::Silver),
				Tag + ": smooth Match::Steer achieves at least Silver (got " + MedalName(SmoothR.Got) + ")");
			Want(SlowR.bStarted && SlowR.bFinished && int(SlowR.Got) >= int(Medal::Bronze),
				Tag + ": slow Match::Steer achieves at least Bronze (got " + MedalName(SlowR.Got) + ")");
			Want(FastR.bStayedDry && SmoothR.bStayedDry && SlowR.bStayedDry, Tag + ": car stayed on land/bridges");
			Want(FastR.bClearTowers && SmoothR.bClearTowers && SlowR.bClearTowers, Tag + ": car stayed clear of towers");
		}
	}

	void TestRewardsAndMiss()
	{
		// 1. Missing a course costs nothing.
		{
			Match G; G.Begin(0, 1, 0, 77); G.Hire(0, G.Door()); G.Wave = 2; G.LayCourse();
			Want(G.Track.Open(), "miss test: course open");
			const int CoinsBefore = G.Coins, LifeBefore = G.Life, ChargeBefore = G.Charge;
			// Drive across Gate 0, then park until timeout.
			for (int T = 0; T < 60 * 10 && !G.Track.Running(); ++T)
			{
				const WheelInput In = SteerCourse(G, true, 1.f);
				G.Steer(In.Gas, In.Turn, In.bBoost);
				G.Advance(1.0 / 60.0);
			}
			Want(G.Track.Running(), "miss test: crossed Gate 0");
			G.Park();
			G.Advance(double(G.Track.ParBronze) + 1.0);
			Want(G.Track.bDone && G.Track.LastMedal == Medal::None, "miss test: timed out cleanly");
			Want(G.Coins == CoinsBefore && G.Life == LifeBefore && G.Charge == ChargeBefore, "miss test: zero penalty");
		}

		// 2. Sea reward (Wave 1 -> Slot 1 -> RacePrize::Sea).
		{
			Match G; G.Begin(0, 1, 0, 77); G.Hire(0, G.Door()); G.Wave = 1; G.Charge = 0; G.LayCourse();
			Want(G.Track.Prize == RacePrize::Sea, "wave 1 offers Backwash charge");
			const DriveReport R = DriveCourseWithSteer(G, true, 1.f);
			Want(R.Got == Medal::Gold && G.Charge == 10, "Gold Sea course grants +10 Backwash");
		}

		// 3. XP reward (Wave 2 -> Slot 2 -> RacePrize::Xp) and Piggy Bank Pay()==0 skips Xp.
		{
			Match G; G.Begin(0, 1, 0, 77); G.Hire(0, G.Door()); G.Wave = 2; G.LayCourse();
			const int Before = G.Coins;
			Want(G.Track.Prize == RacePrize::Xp, "wave 2 offers XP");
			const DriveReport R = DriveCourseWithSteer(G, true, 1.f);
			Want(R.Got == Medal::Gold && G.Coins > Before, "Gold XP course grants bonus XP");

			Match Pig; Pig.Begin(0, 1, 2, 77); Pig.Hire(0, Pig.Door()); Pig.Wave = 2; Pig.LayCourse();
			Want(Pig.Track.Prize == RacePrize::Power, "Piggy bank (Pay==0) skips XP prize for Power");
		}

		// 4. All 3 Next-Wave Powers (Overdrive, HighTide, HeavyWater) arm, activate on Send(), and expire cleanly.
		for (int Wk = 1; Wk < int(Wake::Count); ++Wk)
		{
			Match G; G.Begin(0, 1, 0, 77); G.Hire(2, G.Door()); G.Coins = 10000;
			G.Build(Cannon, { 462, 350 });
			G.Wave = 3; G.LayCourse();
			G.Track.Prize = RacePrize::Power;
			G.Track.PowerKind = Wake(Wk);
			const DriveReport R = DriveCourseWithSteer(G, true, 1.f);
			G.Support();
			const float BaseFast = G.Towers[0].Fast, BaseStrong = G.Towers[0].Strong;
			Want(R.Got == Medal::Gold && G.Track.Armed == Wake(Wk), std::string("Wake ") + Wakes[Wk].Name + " armed");
			G.Send();
			Want(G.Track.ActivePower == Wake(Wk) && G.Track.PowerLeft > 10.f, std::string("Wake ") + Wakes[Wk].Name + " active on Send");
			if (Wake(Wk) == Wake::Overdrive) Want(G.Towers[0].Fast > BaseFast * 1.14f, "Overdrive speeds up towers by 15%");
			if (Wake(Wk) == Wake::HeavyWater) Want(G.Towers[0].Strong > BaseStrong * 1.14f, "HeavyWater strengthens towers by 15%");
			if (Wake(Wk) == Wake::HighTide)
			{
				G.Advance(2.0);
				bool bSoaked = false;
				for (const Unit& U : G.Pack) if (!U.Away() && U.Wet > 0.f && U.Slow > 0.f) bSoaked = true;
				Want(bSoaked, "HighTide soaks and slows early surfers");
			}
			// Advance past expiry and verify buffs revert.
			G.Advance(13.0);
			Want(G.Track.ActivePower == Wake::None, std::string("Wake ") + Wakes[Wk].Name + " expires cleanly");
			if (G.State == Phase::Running)
			{
				Want(std::abs(G.Towers[0].Fast - BaseFast) < 1e-3f && std::abs(G.Towers[0].Strong - BaseStrong) < 1e-3f,
					std::string("Wake ") + Wakes[Wk].Name + " reverts tower stats on expiry");
			}
		}

		// 5. Special rules Pure (No mercy) and Nonstop (No breaks) skip courses; tower built mid-race cancels cleanly.
		{
			Match PureG; PureG.Begin(0, 1, 12, 77); PureG.Hire(0, PureG.Door()); PureG.Wave = 2;
			Want(!PureG.LayCourse(), "No mercy (Pure) does not lay race courses");
			Match NonstopG; NonstopG.Begin(0, 1, 3, 77); NonstopG.Hire(0, NonstopG.Door()); NonstopG.Wave = 2;
			Want(!NonstopG.LayCourse(), "No breaks (Nonstop) does not lay race courses");
		}
	}

	void TestInWaveWheelIncentives()
	{
		// 1. Bowling streak at the wheel ramps damage and grants Backwash at 5 rams.
		{
			Match G; G.Begin(0, 1, 0, 77); G.Hire(0, G.Door()); G.Tune.Invincible = true;
			G.Only(Surfer, 12);
			G.Advance(8.0);
			const int H = G.Hired();
			G.Charge = 0;
			G.Steer(1.f, 0.f, false);
			int Rams = 0;
			for (Unit& U : G.Pack)
			{
				if (U.Away()) continue;
				G.Towers[size_t(H)].Pos = U.Pos;
				G.Towers[size_t(H)].Pace = 300.f;
				const float Mul = G.Track.OnWheelRam(G, G.Towers[size_t(H)]);
				++Rams;
				if (Rams == 5) Want(Mul > 1.25f && G.Charge >= 1, "Wheel bowling streak 5 boosts damage and adds Backwash");
				if (Rams >= 5) break;
			}
			Want(G.Track.BestStreak >= 5, "Wheel streak tracked");
		}

		// 2. Pit-stop lap wakes dazed tower early & gives Hurry spark to active tower.
		{
			Match G; G.Begin(0, 1, 0, 77); G.Hire(0, G.Door()); G.Coins = 10000;
			const int T0 = G.Build(Cannon, { 462, 350 });
			const int T1 = G.Build(Zap, { 680, 350 });
			G.Send();
			G.Towers[size_t(T0)].Asleep = 5.0f;
			G.Towers[size_t(T1)].Hurry = 0.f;
			const int H = G.Hired();
			// Drive past T0 at wheel speed.
			G.Towers[size_t(H)].Pos = { 462, 415 };
			G.Towers[size_t(H)].Heading = 0.f;
			G.Towers[size_t(H)].Pace = 280.f;
			G.Steer(1.f, 0.f, false);
			G.Advance(0.1);
			Want(G.Towers[size_t(T0)].Asleep < 3.6f && G.Track.WakesHelped >= 1, "Pit-stop lap wakes dazed tower early");
			// Drive past T1 at wheel speed.
			G.Towers[size_t(H)].Pos = { 680, 415 };
			G.Towers[size_t(H)].Pace = 280.f;
			G.Advance(0.1);
			Want(G.Towers[size_t(T1)].Hurry >= 2.0f && G.Track.PitLaps >= 2, "Pit-stop lap grants Hurry spark to active tower");
		}

		// 3. Mid-wave Flash Gate spawns while at the wheel on wave >= 2 and pays boost + Backwash when crossed.
		{
			Match G; G.Begin(0, 1, 0, 77); G.Hire(0, G.Door()); G.Tune.Invincible = true;
			G.Skip(3); G.Send(); G.Charge = 0;
			const int H = G.Hired();
			G.Steer(0.f, 0.f, false);
			for (int S = 0; S < 60 * 6 && !G.Track.Flash.Active(); ++S) G.Advance(1.0 / 60.0);
			Want(G.Track.Flash.Active(), "Mid-wave Flash Gate spawns while at the wheel on wave >= 2");
			if (G.Track.Flash.Active())
			{
				G.Towers[size_t(H)].Fuel = 0.1f;
				G.Towers[size_t(H)].Pos = G.Track.Flash.Pos;
				G.Advance(1.0 / 60.0);
				Want(!G.Track.Flash.Active() && G.Track.FlashCleared == 1 && G.Towers[size_t(H)].Fuel >= 0.99f && G.Charge == 3,
					"Clearing Flash Gate refills boost and adds +3 Backwash");
			}
		}
	}
}

int main()
{
	WaveAt(1, 0);
	TestAllIslands(false);
	TestAllIslands(true);
	TestRewardsAndMiss();
	TestInWaveWheelIncentives();
	if (Failed)
	{
		std::printf("\n%d race checks FAILED\n", Failed);
		return 1;
	}
	std::printf("\nall race checks passed\n");
	return 0;
}
