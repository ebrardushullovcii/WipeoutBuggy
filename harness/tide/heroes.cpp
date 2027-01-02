// Measures all 9 heroes and the car on Medium and Hard, parked and driven, and per hero level (1..12).
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/heroes.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/heroes
// Usage:
//   /tmp/heroes worth [runs_per_map=68] [level=1|2] [health=1.0] [mode=both|parked|driven]
//   /tmp/heroes car   [runs_per_map=68] [level=1|2] [health=1.0]
//   /tmp/heroes levels [runs=16] [level=1|2]
#include "TideCareer.h"
#include "TideDefense.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <random>
#include <string>
#include <thread>
#include <vector>

using namespace Tide;

namespace
{
	Point Spot(const Match& Game, std::mt19937& Dice, int Trials, float Reach)
	{
		std::vector<float> Need;
		for (const Trail& R : Game.Roads)
		{
			float Cover = 1;
			for (const auto& T : Game.Towers) for (float S = 0; S < R.Length; S += 60) Cover += Distance(T.Pos, R.At(S)) < T.Reach();
			Need.push_back(1 / Cover);
		}
		Point Best;
		float Top = -1;
		for (int N = 0; N < Trials; ++N)
		{
			const Point P{ 128.f + Dice() % 1225, 178.f + Dice() % 735 };
			if (Game.Ground(P) != Site::Clear) continue;
			float Score = 0;
			for (size_t I = 0; I < Need.size(); ++I)
				for (float S = 0; S < Game.Roads[I].Length; S += 30)
					if (Distance(P, Game.Roads[I].At(S)) < Reach * .95f) Score += Need[I];
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}

	enum class DriveMode { Parked, Ram, CratesOnly, RamAndCrates };

	struct Spec
	{
		int Star = -1;        // -2 = no hero, -1 = random hero (Seed % Heroes), 0..8 = specific hero
		DriveMode Drive = DriveMode::Ram;
		float RamScale = 1.f;
		int ForceLevel = 0;   // 0 = normal progression, 1..12 = pin hero level
	};

	struct Bot
	{
		Match& Game;
		std::mt19937 Dice;
		unsigned HeroSeed;
		Spec Opt;
		std::vector<int> Path;
		Point Home;

		int Main(const Structure& T)
		{
			while (Path.size() <= T.Id) Path.push_back(int(Dice() % 2));
			return Path[T.Id];
		}
		int Choose()
		{
			const int Count = int(Game.Towers.size());
			const int First[] = { Cannon, Zap, Ice, Light };
			if (Count < 4) return First[Count];
			for (int I = 0; I < 9; ++I)
			{
				const int Type = int(Dice() % Kinds);
				int Alike = 0;
				for (const auto& T : Game.Towers) Alike += T.Has(Type);
				if (Alike >= ((Type == Bank || Type == Volume) ? 1 : 2) || (Type == Bank && Game.Wave > Game.Last() / 2) || (Type == Volume && Count < 5)) continue;
				return Type;
			}
			return Cannon;
		}
		void Shop()
		{
			const int Most = 4 + Game.Wave / 4 + (Opt.Star == -2 ? 0 : 1);
			for (int I = 0; I < 90; ++I)
			{
				const int Count = int(Game.Towers.size());
				if (Opt.Star != -2 && Game.Hired() < 0)
				{
					const int Star = Opt.Star >= 0 ? Opt.Star : int(HeroSeed % Heroes);
					Home = Spot(Game, Dice, 70, Cast[Star].Reach);
					const int H = Game.Hire(Star, Home);
					if (H < 0) return;
					if (Opt.ForceLevel > 0) Game.Towers[size_t(H)].Level = Opt.ForceLevel;
					continue;
				}
				if (Count < Most)
				{
					const int Type = Choose();
					if (!Game.Afford(Kits[Type].Cost)) return;
					if (Game.Build(Type, Spot(Game, Dice, 70, Kits[Type].Reach)) < 0) return;
					continue;
				}
				if (Game.Afford(MergeCost + 400))
				{
					bool bMade = false;
					for (int A = 0; A < Count && !bMade; ++A)
						for (int B = 0; B < Count && !bMade; ++B)
							bMade = Game.RecipeFor(A, B) >= 0 && Game.Fuse(A, B) >= 0;
					if (bMade) continue;
				}
				int Best = -1, Way = 0, Low = 1 << 30;
				for (int J = 0; J < Count; ++J) for (int P = 0; P < 2; ++P)
				{
					const Structure& T = Game.Towers[J];
					const Offer O = T.Next(P);
					if (O.Locked || !O.Price) continue;
					if (T.Merge < 0 && P != Main(T) && (P ? T.A : T.B) < 3) continue;
					if (O.Price < Low) { Low = O.Price; Best = J; Way = P; }
				}
				if (Best < 0 || !Game.Afford(Game.Towers[Best].Next(Way).Price) || !Game.Upgrade(Best, Way)) return;
			}
		}
		void Act()
		{
			if (Game.Pack.size() >= 8 && Game.Charge == Game.SeaAt()) Game.Ring();
			if (const int H = Game.Hired(); H >= 0 && Opt.Drive != DriveMode::Parked)
			{
				const Structure& Car = Game.Towers[size_t(H)];
				bool bWentCrate = false;
				if (Opt.Drive == DriveMode::CratesOnly || Opt.Drive == DriveMode::RamAndCrates)
				{
					for (const Parcel& X : Game.Parcels)
						if (X.Landed())
						{
							if (!Car.bDrives || Distance(Car.Goto, X.Pos) > 40) Game.Go(X.Pos);
							bWentCrate = true;
							break;
						}
				}
				if (!bWentCrate && Opt.Drive == DriveMode::CratesOnly)
				{
					if (!Car.bDrives && Distance(Car.Pos, Home) > 40) Game.Go(Home);
				}
				if (!bWentCrate && (Opt.Drive == DriveMode::Ram || Opt.Drive == DriveMode::RamAndCrates) && !Car.bDrives)
				{
					const Unit* First = nullptr;
					for (const Unit& U : Game.Pack) if (!U.Away() && !U.Aloft() && (!First || U.Along > First->Along)) First = &U;
					if (First)
					{
						const Point To = First->Pos, From = Car.Pos;
						const float D = std::max(1.f, Distance(To, From));
						if (!Game.Go(To + (To - From) * (80 / D))) Game.Go(To);
					}
				}
			}
			for (int I = 0; I < int(Game.Towers.size()); ++I) for (int Slot = 0; Slot < 2; ++Slot)
			{
				const Structure& T = Game.Towers[I];
				if (!Game.Ability(I, Slot) || (Slot ? T.Again : T.Ready) > 0) continue;
				int Close = 0;
				for (const Unit& U : Game.Pack) if (Distance(U.Pos, T.Pos) < std::max(200.f, std::min(400.f, T.Reach()))) Close += U.Boss() ? 6 : 1;
				if (Close >= 5) Game.Use(I, Slot);
			}
		}
	};

	struct Outcome
	{
		bool Won = false;
		int WayPermille = 0;
		double HeroDealt = 0;
		double TotalDealt = 0;
		int Rammed = 0;
		int Crates = 0;
		int FinalLevel = 0;
		double LevelDealt[TopLevel + 1] = {};
		double LevelWaves[TopLevel + 1] = {};
	};

	Outcome RunOne(int Map, int Level, unsigned Seed, float Health, const Spec& Opt)
	{
		Rules Tune;
		Tune.Health = Health;
		Tune.Ram = Opt.RamScale;
		Match Game;
		Game.Tune = Tune;
		Game.Begin(Map, Level, 0, Seed);
		Bot P{ Game, std::mt19937(Seed), Seed, Opt, {}, {} };
		Outcome Out;
		while (!Game.Finished())
		{
			P.Shop();
			if (Game.Choosing())
			{
				constexpr Prize Best[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
				int At = Game.Wave / PrizeEvery % 3;
				for (const Prize B : Best) { const int I = Game.Three[0] == int(B) ? 0 : Game.Three[1] == int(B) ? 1 : Game.Three[2] == int(B) ? 2 : -1; if (I >= 0) { At = I; break; } }
				Game.Take(At);
			}
			const int H0 = Game.Hired();
			const int LvlBefore = H0 >= 0 ? Game.Towers[size_t(H0)].Level : 0;
			const double DealtBefore = H0 >= 0 ? Game.Towers[size_t(H0)].Dealt : 0.0;
			if (H0 >= 0 && Opt.ForceLevel > 0) Game.Towers[size_t(H0)].Level = Opt.ForceLevel;
			Game.Send();
			int Frames = 0;
			while (Game.State == Phase::Running && ++Frames < 30 * 400)
			{
				if (Frames % 15 == 0) P.Act();
				Game.Advance(1. / 30.);
			}
			if (const int H = Game.Hired(); H >= 0 && LvlBefore >= 1 && LvlBefore <= TopLevel)
			{
				Out.LevelDealt[LvlBefore] += (Game.Towers[size_t(H)].Dealt - DealtBefore);
				Out.LevelWaves[LvlBefore] += 1.0;
			}
		}
		Out.Won = Game.State == Phase::Won;
		Out.WayPermille = Out.Won ? 1000 : (Game.Wave - 1) * 1000 / Game.Last();
		for (const auto& T : Game.Towers)
		{
			Out.TotalDealt += T.Dealt;
			if (T.Star >= 0) { Out.HeroDealt = T.Dealt; Out.FinalLevel = T.Level; }
		}
		Out.Rammed = Game.Book.Rammed;
		Out.Crates = Game.Book.Crates;
		return Out;
	}

	struct Row
	{
		std::string Name;
		Spec Opt;
		int Won = 0;
		double Way = 0, HeroDealt = 0, TotalDealt = 0, Rammed = 0, Crates = 0, FinalLvl = 0;
	};

	void RunBatch(std::vector<Row>& Rows, int Runs, int Level, float Health)
	{
		constexpr int On[] = { 1, 4, 5 }; // Same 3 islands as play worth: Rubber Ring, Flip-Flop, Twin Piers
		const int Each = Runs * 3;
		std::vector<Outcome> Res(Rows.size() * size_t(Each));
		WaveAt(1, 0);
		std::atomic<size_t> Next{ 0 };
		std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u, std::thread::hardware_concurrency()); ++N)
			Crew.emplace_back([&]
			{
				for (size_t J; (J = Next++) < Res.size();)
				{
					const size_t Ri = J / size_t(Each);
					const int I = int(J % size_t(Each));
					Res[J] = RunOne(On[I % 3], Level, unsigned(4001 + I / 3), Health, Rows[Ri].Opt);
				}
			});
		for (auto& T : Crew) T.join();
		for (size_t Ri = 0; Ri < Rows.size(); ++Ri)
		{
			auto& R = Rows[Ri];
			for (int I = 0; I < Each; ++I)
			{
				const auto& O = Res[Ri * size_t(Each) + size_t(I)];
				R.Won += O.Won;
				R.Way += O.WayPermille / 10.0;
				R.HeroDealt += O.HeroDealt;
				R.TotalDealt += O.TotalDealt;
				R.Rammed += O.Rammed;
				R.Crates += O.Crates;
				R.FinalLvl += O.FinalLevel;
			}
			R.Way /= Each; R.HeroDealt /= Each; R.TotalDealt /= Each;
			R.Rammed /= Each; R.Crates /= Each; R.FinalLvl /= Each;
		}
	}

	void PrintRows(const std::vector<Row>& Rows, int Each, int RefIdx)
	{
		const double RefWon = 100.0 * Rows[size_t(RefIdx)].Won / Each;
		const double RefWay = Rows[size_t(RefIdx)].Way;
		std::printf("%-26s %6s %6s %7s %7s %9s %6s %6s %5s\n",
			"Case", "Won%", "Way%", "dWon", "dWay", "HeroDmg", "Dmg%", "Ram", "Crate");
		for (const auto& R : Rows)
		{
			const double W = 100.0 * R.Won / Each;
			const double Share = R.TotalDealt > 0 ? 100.0 * R.HeroDealt / R.TotalDealt : 0.0;
			std::printf("%-26s %5.1f%% %5.1f%% %+6.1f %+6.1f %9.0f %5.1f%% %6.1f %5.1f\n",
				R.Name.c_str(), W, R.Way, W - RefWon, R.Way - RefWay, R.HeroDealt, Share, R.Rammed, R.Crates);
		}
	}

	void CmdWorth(int Runs, int Level, float Health, const std::string& Which)
	{
		const char* LvlName = Level == 1 ? "Medium" : Level == 2 ? "Hard" : Level == 0 ? "Easy" : "Storm";
		const int Each = Runs * 3;
		for (int Pass = 0; Pass < 2; ++Pass)
		{
			if (Pass == 0 && Which == "driven") continue;
			if (Pass == 1 && Which == "parked") continue;
			const bool bDrive = Pass == 1;
			std::vector<Row> Rows;
			Rows.push_back({ "no hero", { -2, DriveMode::Parked, 1.f, 0 } });
			Rows.push_back({ bDrive ? "plain (driven)" : "plain (parked)", { -1, bDrive ? DriveMode::Ram : DriveMode::Parked, 1.f, 0 } });
			for (int K = 0; K < Heroes; ++K)
				Rows.push_back({ std::string("hero ") + Cast[K].Name, { K, bDrive ? DriveMode::Ram : DriveMode::Parked, 1.f, 0 } });
			RunBatch(Rows, Runs, Level, Health);
			std::printf("\n=== HEROES WORTH (%s, %s, health=%.2f, games=%d each) ===\n",
				LvlName, bDrive ? "DRIVEN" : "PARKED", Health, Each);
			PrintRows(Rows, Each, 1);
			double Lo = 1e9, Hi = -1e9;
			std::string LoName, HiName;
			for (int K = 0; K < Heroes; ++K)
			{
				const double W = 100.0 * Rows[size_t(2 + K)].Won / Each;
				if (W < Lo) { Lo = W; LoName = Cast[K].Name; }
				if (W > Hi) { Hi = W; HiName = Cast[K].Name; }
			}
			std::printf("  Spread across 9 heroes: %.1f%% (%s) to %.1f%% (%s) -> gap = %.1f pp\n",
				Lo, LoName.c_str(), Hi, HiName.c_str(), Hi - Lo);
		}
	}

	void CmdCar(int Runs, int Level, float Health)
	{
		const char* LvlName = Level == 1 ? "Medium" : Level == 2 ? "Hard" : Level == 0 ? "Easy" : "Storm";
		const int Each = Runs * 3;
		std::vector<Row> Rows = {
			{ "no hero (no car)",         { -2, DriveMode::Parked,       1.f, 0 } },
			{ "parked hero",              { -1, DriveMode::Parked,       1.f, 0 } },
			{ "driven (ram=0, move only)",{ -1, DriveMode::Ram,          0.f, 0 } },
			{ "driven (crates only)",     { -1, DriveMode::CratesOnly,   1.f, 0 } },
			{ "driven (ram only, play)",  { -1, DriveMode::Ram,          1.f, 0 } },
			{ "driven (ram + crates)",    { -1, DriveMode::RamAndCrates, 1.f, 0 } },
		};
		RunBatch(Rows, Runs, Level, Health);
		std::printf("\n=== CAR WORTH (%s, health=%.2f, games=%d each) ===\n", LvlName, Health, Each);
		PrintRows(Rows, Each, 1);
	}

	void CmdLevels(int Runs, int Level)
	{
		const char* LvlName = Level == 1 ? "Medium" : Level == 2 ? "Hard" : Level == 0 ? "Easy" : "Storm";
		constexpr int On[] = { 1, 4, 5 };
		const int Each = Runs * 3;
		for (int Pass = 0; Pass < 2; ++Pass)
		{
			const bool bDrive = Pass == 1;
			std::printf("\n=== HERO DAMAGE PER WAVE BY HERO LEVEL (%s, %s, %d games/hero) ===\n",
				LvlName, bDrive ? "DRIVEN" : "PARKED", Each);
			std::printf("%-18s", "Hero");
			for (int L = 1; L <= TopLevel; ++L) std::printf("   L%02d", L);
			std::puts("    Total");
			WaveAt(1, 0);
			for (int K = 0; K < Heroes; ++K)
			{
				std::vector<Outcome> Res(static_cast<size_t>(Each));
				std::atomic<int> Next{ 0 };
				std::vector<std::thread> Crew;
				for (unsigned N = 0; N < std::max(1u, std::thread::hardware_concurrency()); ++N)
					Crew.emplace_back([&]
					{
						for (int I; (I = Next++) < Each;)
							Res[size_t(I)] = RunOne(On[I % 3], Level, unsigned(4001 + I / 3), 1.f, { K, bDrive ? DriveMode::Ram : DriveMode::Parked, 1.f, 0 });
					});
				for (auto& T : Crew) T.join();
				double Dmg[TopLevel + 1] = {}, Wv[TopLevel + 1] = {}, Tot = 0;
				for (const auto& O : Res)
				{
					Tot += O.HeroDealt / Each;
					for (int L = 1; L <= TopLevel; ++L) { Dmg[L] += O.LevelDealt[L]; Wv[L] += O.LevelWaves[L]; }
				}
				std::printf("%-18s", Cast[K].Name);
				for (int L = 1; L <= TopLevel; ++L)
				{
					if (Wv[L] > 0) std::printf(" %5.0f", Dmg[L] / Wv[L]);
					else std::printf("     -");
				}
				std::printf(" %8.0f\n", Tot);
			}
		}
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "worth";
	if (Mode == "worth")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 68;
		const int Level = argc > 3 ? std::atoi(argv[3]) : 1;
		const float Health = argc > 4 ? float(std::atof(argv[4])) : 1.f;
		const std::string Which = argc > 5 ? argv[5] : "both";
		CmdWorth(Runs, Level, Health, Which);
	}
	else if (Mode == "car")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 68;
		const int Level = argc > 3 ? std::atoi(argv[3]) : 1;
		const float Health = argc > 4 ? float(std::atof(argv[4])) : 1.f;
		CmdCar(Runs, Level, Health);
	}
	else if (Mode == "levels")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 16;
		const int Level = argc > 3 ? std::atoi(argv[3]) : 1;
		CmdLevels(Runs, Level);
	}
	else
	{
		std::puts("Usage: heroes worth [runs=68] [level=1|2] [health=1.0] [both|parked|driven] | heroes car [runs=68] [level=1|2] [health=1.0] | heroes levels [runs=16] [level=1|2]");
	}
	return 0;
}
