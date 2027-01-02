// Job 7 audit tool: all 24 prizes, all 17 workshop benches (51 steps), and shells economy.
// Build:
//   S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/audit_prizes_workshop.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/audit_prizes_workshop
#include "TideCareer.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <string>
#include <thread>
#include <vector>

namespace
{
	using namespace Tide;

	template<class Fn>
	void Spread(int Count, Fn&& Body)
	{
		std::atomic<int> Next{0};
		std::vector<std::thread> Crew;
		const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
		for (unsigned I = 0; I < Threads; ++I)
			Crew.emplace_back([&] { for (int J; (J = Next++) < Count;) Body(J); });
		for (auto& T : Crew) T.join();
	}

	void WarmWaves()
	{
		for (int M = 0; M < Maps; ++M)
			for (int W = 1; W <= 60; ++W)
				(void)WaveAt(W, M);
	}

	struct BotOpt
	{
		int Skill = 2;
		int ForcePrize = -2;    // -2 = normal choice, -1 = no prizes at all, 0..23 = take this prize at PrizeWave (and no others)
		int PrizeWave = 5;
		int ForceTower = -1;    // if >= 0, include this tower early in the build
		int ForcePath = -1;     // if >= 0, main path for ForceTower
		bool bSpreadApart = false;   // for Prize::Lonely (>175px apart)
		bool bCluster = false;       // for Prize::Neighbours (<=175px apart)
		bool bPitPark = false;       // for Prize::Pit (park car beside towers)
		bool bChaseCrates = false;   // for Prize::Crates / CarBench Crates
		bool bSaveReserve = false;   // for Prize::Piggy (keep ~1000 XP reserve)
		bool bWheelDrive = false;    // use Steer() with boost (for Bumper / CarBench Boost)
		bool bSpamAbilities = false; // for Prize::Applause / Ready
		bool bEagerMerge = false;    // for Prize::Glue (merge without +350 XP buffer)
		int ForceMergePair = -1;     // if >= 0, build Recipes[M].A and .B side-by-side and fuse them
		bool bDrive = true;
	};

	Point PickSpot(const Match& Game, std::mt19937& Rng, int Trials, float Reach, const BotOpt& Opt)
	{
		struct Sample { Point P; float W; };
		std::vector<Sample> Samples;
		for (const Trail& R : Game.Roads)
		{
			float Cover = 1.f;
			for (const auto& T : Game.Towers)
				if (T.Star < 0)
					for (float S = 0; S < R.Length; S += 60)
						Cover += Distance(T.Pos, R.At(S)) < T.Reach();
			const float Need = 1.f / Cover;
			for (float S = 0; S < R.Length; S += 36) Samples.push_back({ R.At(S), Need });
		}
		Point Best{};
		float Top = -1e9f;
		const auto Eval = [&](Point P, float Bonus)
		{
			if (Game.Ground(P) != Site::Clear) return;
			int NearN = 0;
			for (const auto& T : Game.Towers)
				if (T.Star < 0 && Distance(P, T.Pos) <= NextDoor) ++NearN;
			if (Opt.bSpreadApart && NearN > 0) Bonus -= 50.f;
			if (Opt.bCluster && Game.Built() > 0) Bonus += float(std::min(4, NearN)) * 8.f;
			float Score = Bonus;
			const float R2 = (Reach * .95f) * (Reach * .95f);
			for (const Sample& S : Samples)
			{
				const float DX = P.X - S.P.X, DY = P.Y - S.P.Y;
				if (DX * DX + DY * DY < R2) Score += S.W;
			}
			if (Score > Top) { Top = Score; Best = P; }
		};
		for (const Square& Q : Islands[Game.Map].Squares) Eval(Q.At, 1.5f);
		for (int N = 0; N < Trials; ++N)
			Eval({ 128.f + float(Rng() % 1225), 178.f + float(Rng() % 735) }, 0.f);
		return Best;
	}

	struct Result { bool Won = false; int Wave = 0; double Progress = 0; int CoinsLeft = 0; };

	Result PlayOne(int Map, int Level, unsigned Seed, const Rules& Tune, const BotOpt& Opt)
	{
		Match G;
		G.Tune = Tune;
		G.Begin(Map, Level, 0, Seed);
		std::mt19937 Rng(Seed * 2654435761u + 13u);
		std::vector<int> Paths;
		const auto Main = [&](const Structure& T)
		{
			while (Paths.size() <= T.Id) Paths.push_back(int(Rng() % 2));
			if (Opt.ForceTower >= 0 && Opt.ForcePath >= 0 && T.Type == Opt.ForceTower) return Opt.ForcePath;
			return Paths[T.Id];
		};
		const auto Reserve = [&]() { return (Opt.bSaveReserve && G.Wave >= Opt.PrizeWave && G.Wave < G.Last() - 2) ? 1100 : 0; };

		const auto Shop = [&]()
		{
			const int Cap = 4 + G.Wave / (Opt.Skill >= 2 ? 4 : 3);
			for (int Iter = 0; Iter < 90; ++Iter)
			{
				if (G.Hired() < 0)
				{
					const int Star = int(Seed % Heroes);
					Point At = PickSpot(G, Rng, 30, Cast[Star].Reach, Opt);
					if (G.Hire(Star, At) < 0) return;
					continue;
				}
				if (Opt.Skill >= 2 && G.Coins - Reserve() >= G.Glue() + (Opt.bEagerMerge || Opt.ForceMergePair >= 0 ? 0 : 350))
				{
					bool bFused = false;
					for (int A = 0; A < int(G.Towers.size()) && !bFused; ++A)
						for (int B = A + 1; B < int(G.Towers.size()) && !bFused; ++B)
							if (const int M = G.RecipeFor(A, B); M >= 0)
							{
								if (Opt.ForceTower >= 0 && (G.Towers[size_t(A)].Type == Opt.ForceTower || G.Towers[size_t(B)].Type == Opt.ForceTower)) continue;
								if (Opt.ForceMergePair >= 0 && M != Opt.ForceMergePair) continue;
								if (G.Fuse(A, B) >= 0) bFused = true;
							}
					if (bFused) continue;
				}
				const int Built = G.Built();
				if (Built < Cap)
				{
					int K = -1;
					const int First[] = { Cannon, Zap, Ice, Light };
					if (Opt.ForceMergePair >= 0 && Built == 0) K = Recipes[Opt.ForceMergePair].A;
					else if (Opt.ForceMergePair >= 0 && Built == 1) K = Recipes[Opt.ForceMergePair].B;
					else if (Opt.ForceTower >= 0 && Built == 2) K = Opt.ForceTower;
					else if (Built < 4 && (Opt.Skill >= 2 || Built < 2)) K = First[Built];
					else
					{
						for (int Try = 0; Try < 12; ++Try)
						{
							const int C = int(Rng() % Kinds);
							int Alike = 0;
							for (const auto& T : G.Towers) Alike += T.Has(C);
							if (C == Bank && (Opt.Skill < 2 || G.Wave > G.Last() / 2 || Alike >= 1)) continue;
							if (C == Volume && (Built < 4 || Alike >= 1)) continue;
							if (Alike >= 2) continue;
							K = C; break;
						}
						if (K < 0) K = Cannon;
					}
					if (G.Coins + G.Credit() - Reserve() < G.Cost(K)) return;
					Point P{};
					if (Opt.ForceMergePair >= 0 && Built == 1 && G.Towers.size() >= 2)
					{
						// Place mate within merge distance (265px) of the first tower
						const Point MateAt = G.Towers[1].Pos;
						float BestS = -1e9f;
						for (int N = 0; N < 300; ++N)
						{
							const Point Q{ 128.f + float(Rng() % 1225), 178.f + float(Rng() % 735) };
							if (Distance(Q, MateAt) > 250 || G.Ground(Q) != Site::Clear) continue;
							float Sc = 0;
							for (const Trail& R : G.Roads) for (float S = 0; S < R.Length; S += 40) Sc += Distance(Q, R.At(S)) < Kits[K].Reach * .95f;
							if (Sc > BestS) { BestS = Sc; P = Q; }
						}
						if (BestS < 0) P = PickSpot(G, Rng, 50, Kits[K].Reach, Opt);
					}
					else
					{
						P = PickSpot(G, Rng, Opt.Skill >= 2 ? 50 : 20, Kits[K].Reach, Opt);
					}
					if (G.Build(K, P) < 0) return;
					continue;
				}
				int Best = -1, Way = 0, Low = 1 << 30;
				for (int J = 0; J < int(G.Towers.size()); ++J)
				{
					const Structure& T = G.Towers[size_t(J)];
					if (T.Star >= 0) continue;
					for (int P = 0; P < 2; ++P)
					{
						const Offer O = T.Next(P);
						if (O.Locked || !O.Price) continue;
						if (T.Merge < 0 && P != Main(T) && (P ? T.A : T.B) < 3) continue;
						int Rank = Opt.Skill >= 2 ? O.Price : O.Price + int(Rng() % 300);
						if (Opt.ForceTower >= 0 && T.Type == Opt.ForceTower) Rank -= 150;
						if (Rank < Low) { Low = Rank; Best = J; Way = P; }
					}
				}
				if (Best < 0) return;
				const int Cost = G.Towers[size_t(Best)].Next(Way).Price;
				if (G.Coins + G.Credit() - Reserve() < Cost) return;
				if (!G.Upgrade(Best, Way)) return;
			}
		};

		while (!G.Finished())
		{
			Shop();
			if (G.Choosing())
			{
				if (Opt.ForcePrize == -1)
				{
					for (int& I : G.Three) I = -1;
				}
				else if (Opt.ForcePrize >= 0)
				{
					if (G.Wave >= Opt.PrizeWave && !G.Won(Prize(Opt.ForcePrize)))
					{
						G.Three[0] = Opt.ForcePrize;
						G.Take(0);
					}
					else for (int& I : G.Three) I = -1;
				}
				else
				{
					G.Take(G.Wave / PrizeEvery % 3);
				}
			}
			if (!G.Send()) break;
			int Frames = 0;
			while (G.State == Phase::Running)
			{
				if (++Frames % 10 == 0)
				{
					if (G.Charge >= G.SeaAt() && (G.Pack.size() >= 8 || std::any_of(G.Pack.begin(), G.Pack.end(), [&](const Unit& U) { return !U.Away() && U.Along > G.Roads[size_t(U.Way)].Length * .75f; })))
						G.Ring();
					const int H = G.Hired();
					if (H >= 0 && Opt.bDrive)
					{
						Structure& Car = G.Towers[size_t(H)];
						if (Opt.bPitPark && G.Built() > 0)
						{
							// Sit right next to the centroid of the strongest towers
							Point Mid{}; int N = 0;
							for (const auto& T : G.Towers) if (T.Star < 0) { Mid = Mid + T.Pos; ++N; }
							if (N > 0)
							{
								Mid = Mid * (1.f / float(N));
								if (Distance(Car.Pos, Mid) > 70 && !Car.bDrives) G.Go(Mid);
							}
						}
						else if (Opt.bChaseCrates && !G.Parcels.empty())
						{
							const Parcel& X = G.Parcels.front();
							if (Distance(Car.Pos, X.Pos) > 28 && (!Car.bDrives || Distance(Car.Goto, X.Pos) > 25)) G.Go(X.Pos);
						}
						else if (Opt.bWheelDrive)
						{
							const Unit* First = nullptr;
							for (const Unit& U : G.Pack) if (!U.Away() && !U.Aloft() && (!First || U.Along > First->Along)) First = &U;
							if (First)
							{
								const float Ang = std::atan2(First->Pos.Y - Car.Pos.Y, First->Pos.X - Car.Pos.X);
								float Off = Ang - Car.Heading;
								while (Off > 3.14159f) Off -= 6.28318f;
								while (Off < -3.14159f) Off += 6.28318f;
								G.Steer(std::fabs(Off) > 1.8f ? .35f : 1.f, std::clamp(Off * 2.f, -1.f, 1.f), std::fabs(Off) < .5f && Car.Fuel > .15f);
							}
							else G.Park();
						}
					}
					for (int I = 0; I < int(G.Towers.size()); ++I)
						for (int Slot = 0; Slot < 2; ++Slot)
						{
							const Structure& T = G.Towers[size_t(I)];
							if (!G.Ability(I, Slot) || (Slot ? T.Again : T.Ready) > 0) continue;
							int Close = 0;
							for (const Unit& U : G.Pack)
								if (Distance(U.Pos, T.Pos) < std::max(200.f, std::min(400.f, T.Reach())))
									Close += U.Boss() ? 6 : 1;
							if (Close >= (Opt.bSpamAbilities ? 1 : 5)) G.Use(I, Slot);
						}
				}
				G.Advance(.05);
				if (Frames > 20 * 300) break;
			}
		}
		const bool bWon = G.State == Phase::Won;
		return { bWon, G.Wave, bWon ? 1.0 : double(G.Wave - 1) / double(G.Last()), G.Coins };
	}

	void AuditPrizes(int Games, int Level, float HealthScale, int From = 0, int To = Prizes - 1)
	{
		WarmWaves();
		constexpr int On[] = { 1, 4, 5 }; // Rubber Ring, Flip-Flop, Twin Piers (matching play.cpp worth)
		const int Total = Games;
		Rules Tune;
		Tune.Health = HealthScale;

		auto EvalPrize = [&](int P, int Wave, const BotOpt& BaseOpt) -> std::pair<double, double>
		{
			std::vector<Result> Res(static_cast<size_t>(Total));
			Spread(Total, [&](int J)
			{
				BotOpt Opt = BaseOpt;
				Opt.ForcePrize = P;
				Opt.PrizeWave = Wave;
				Res[size_t(J)] = PlayOne(On[J % 3], Level, unsigned(J / 3) * 7919u + 101u, Tune, Opt);
			});
			int W = 0; double Prog = 0;
			for (const auto& X : Res) { W += X.Won; Prog += X.Progress; }
			return { 100.0 * W / Total, 100.0 * Prog / Total };
		};

		BotOpt PlainOpt; PlainOpt.Skill = 2; PlainOpt.bChaseCrates = true;
		const auto [BaseW, BaseP] = EvalPrize(-1, 5, PlainOpt);
		std::printf("\n=== PRIZES [%d..%d] (L%d, Health=%.2f, %d games each across 3 islands, wave 5 pick) ===\n", From, To, Level, HealthScale, Total);
		std::printf("Baseline (no prize): won %5.1f%%  progress %5.1f%%\n\n", BaseW, BaseP);
		std::printf("%-3s %-18s | Normal: won%%  (delta)  prog%% (delta) | Aware: won%%  (delta) | Late(w15): won%% (delta)\n", "#", "Prize");
		std::fflush(stdout);

		for (int P = From; P <= To && P < Prizes; ++P)
		{
			const auto [W5, P5] = EvalPrize(P, 5, PlainOpt);
			BotOpt AwareOpt = PlainOpt;
			bool bHasAware = false;
			switch (Prize(P))
			{
			case Prize::Bumper: AwareOpt.bWheelDrive = true; AwareOpt.bChaseCrates = false; bHasAware = true; break;
			case Prize::Lonely: AwareOpt.bSpreadApart = true; bHasAware = true; break;
			case Prize::Neighbours: AwareOpt.bCluster = true; bHasAware = true; break;
			case Prize::Pit: AwareOpt.bPitPark = true; AwareOpt.bChaseCrates = false; bHasAware = true; break;
			case Prize::Piggy: AwareOpt.bSaveReserve = true; bHasAware = true; break;
			case Prize::Applause: AwareOpt.bSpamAbilities = true; bHasAware = true; break;
			case Prize::Glue: AwareOpt.bEagerMerge = true; bHasAware = true; break;
			default: break;
			}
			double AwareW = W5, AwareDelta = W5 - BaseW;
			if (bHasAware)
			{
				const auto [ABaseW, ABaseP] = EvalPrize(-1, 5, AwareOpt);
				const auto [AW, AP] = EvalPrize(P, 5, AwareOpt);
				(void)ABaseP; (void)AP;
				AwareW = AW;
				AwareDelta = AW - ABaseW;
			}
			const bool bTiming = (Prize(P) == Prize::Tips || Prize(P) == Prize::Lives || Prize(P) == Prize::Crates ||
				Prize(P) == Prize::Glue || Prize(P) == Prize::Sale || Prize(P) == Prize::Starter ||
				Prize(P) == Prize::Piggy || Prize(P) == Prize::Breath || Prize(P) == Prize::Wanted || Prize(P) == Prize::Heavy);
			if (bTiming)
			{
				const auto [W15, P15] = EvalPrize(P, 15, PlainOpt);
				(void)P15;
				std::printf("%2d  %-18s | %5.1f%% (%+5.1f)  %5.1f%% (%+5.1f) | %5.1f%% (%+5.1f)%s | %5.1f%% (%+5.1f)\n",
					P, Rewards[P].Name, W5, W5 - BaseW, P5, P5 - BaseP, AwareW, AwareDelta, bHasAware ? "*" : " ", W15, W15 - BaseW);
			}
			else
			{
				std::printf("%2d  %-18s | %5.1f%% (%+5.1f)  %5.1f%% (%+5.1f) | %5.1f%% (%+5.1f)%s |        -\n",
					P, Rewards[P].Name, W5, W5 - BaseW, P5, P5 - BaseP, AwareW, AwareDelta, bHasAware ? "*" : " ");
			}
			std::fflush(stdout);
		}
	}

	void AuditWorkshop(int Games, int Level, float HealthScale, int From = 0, int To = Benches - 1, bool bSummary = true)
	{
		WarmWaves();
		constexpr int On[] = { 1, 4, 5 };
		std::printf("\n=== WORKSHOP BENCHES [%d..%d] (L%d, Health=%.2f, %d games each) ===\n", From, To, Level, HealthScale, Games);
		std::printf("%-14s | Steps (2, 4, 8)              | Base%%   S1%%(+d)    S2%%(+d)    S3%%(+d)  | Total  /shell\n", "Bench");
		std::fflush(stdout);

		const char* GNames[] = { "Cheap", "Far", "Strong", "Fast", "Ready", "Head", "Ram", "Boost", "Lives", "Purse", "Sea", "Crates" };
		for (int B = From; B <= To && B < Benches; ++B)
		{
			const char* BName = B == CarBench ? "Driver's car" : B == TankBench ? "Water tank" : Kits[B].Name;
			BotOpt Opt; Opt.Skill = 2;
			if (B < Kinds) { Opt.ForceTower = B; Opt.bChaseCrates = true; }
			else if (B == CarBench) { Opt.bWheelDrive = true; Opt.bChaseCrates = true; }
			else { Opt.bChaseCrates = true; }

			double W[4] = {};
			for (int Step = 0; Step <= BenchSteps; ++Step)
			{
				Rules Tune;
				Tune.Health = HealthScale;
				Tune.Shop = With(0ull, B, Step);
				std::vector<Result> Res(static_cast<size_t>(Games));
				Spread(Games, [&](int J)
				{
					Res[size_t(J)] = PlayOne(On[J % 3], Level, unsigned(J / 3) * 7919u + 307u, Tune, Opt);
				});
				int Won = 0;
				for (const auto& X : Res) Won += X.Won;
				W[Step] = 100.0 * Won / Games;
			}
			char SDesc[64];
			std::snprintf(SDesc, sizeof(SDesc), "%s, %s, %s",
				GNames[int(Bench[B][0])], GNames[int(Bench[B][1])], GNames[int(Bench[B][2])]);
			std::printf("%-14s | %-28s | %5.1f%%  %5.1f(%+4.1f) %5.1f(%+4.1f) %5.1f(%+4.1f) | %+5.1f  %+4.2f\n",
				BName, SDesc, W[0], W[1], W[1] - W[0], W[2], W[2] - W[1], W[3], W[3] - W[2],
				W[3] - W[0], (W[3] - W[0]) / 14.0);
			std::fflush(stdout);
		}

		if (!bSummary) return;
		// Full workshop vs empty across all 13 islands on Hard & Storm
		std::printf("\n=== FULL WORKSHOP IMPACT ACROSS ALL %d ISLANDS (%d games each, bot 1 & bot 2) ===\n", Maps, Games);
		for (int L : { 2, 3 })
		{
			for (int Skill : { 1, 2 })
			{
				for (int Full : { 0, 1 })
				{
					Rules Tune;
					if (Full) Tune.Shop = Everything;
					std::vector<Result> Res(static_cast<size_t>(Games));
					Spread(Games, [&](int J)
					{
						BotOpt Opt; Opt.Skill = Skill; Opt.bWheelDrive = (Skill >= 2);
						Res[size_t(J)] = PlayOne(J % Maps, L, unsigned(J) * 7919u + 1u, Tune, Opt);
					});
					int Won = 0; double Prog = 0;
					for (const auto& X : Res) { Won += X.Won; Prog += X.Progress; }
					std::printf("  L%d bot %d shop=%s : won %5.1f%% (%3d/%d)  prog %5.1f%%\n",
						L, Skill, Full ? "FULL " : "EMPTY", 100.0 * Won / Games, Won, Games, 100.0 * Prog / Games);
					std::fflush(stdout);
				}
			}
		}
	}

	void AuditEconomy()
	{
		const int TotalCost = Spent(Everything);
		const int Step1All = Benches * BenchCost[0];
		const int Step12All = Benches * (BenchCost[0] + BenchCost[1]);
		const int MaxStars = Maps * Levels * 3 * ShellsStar;
		const int MaxJobs = Maps * JobsEach * ShellsJob;
		const int MaxMedals = Maps * (Twisted - 1) * ShellsMedal;
		const int MaxFinite = MaxStars + MaxJobs + MaxMedals;
		std::printf("\n=== WORKSHOP SHELLS ECONOMY ===\n");
		std::printf("Benches: %d, steps each: %d, costs: {%d, %d, %d} = %d/bench\n",
			Benches, BenchSteps, BenchCost[0], BenchCost[1], BenchCost[2], BenchCost[0] + BenchCost[1] + BenchCost[2]);
		std::printf("Total to buy Step 1 on all: %d shells\n", Step1All);
		std::printf("Total to buy Step 1+2 on all: %d shells\n", Step12All);
		std::printf("Total to buy EVERYTHING: %d shells\n", TotalCost);
		std::printf("Shells available (non-daily):\n");
		std::printf("  Stars:  %d islands x %d levels x 3 stars x %d = %d shells (Easy+Med+Hard = %d, Storm = %d)\n",
			Maps, Levels, ShellsStar, MaxStars, Maps * 3 * 3 * ShellsStar, Maps * 3 * ShellsStar);
		std::printf("  Jobs:   %d islands x %d jobs x %d = %d shells\n", Maps, JobsEach, ShellsJob, MaxJobs);
		std::printf("  Medals: %d islands x %d rules x %d = %d shells\n", Maps, Twisted - 1, ShellsMedal, MaxMedals);
		std::printf("  Daily:  %d shell per unique day won (unbounded)\n", ShellsDay);
		std::printf("  Total finite shells: %d (workshop costs %.1f%% of all finite shells)\n", MaxFinite, 100.0 * TotalCost / MaxFinite);
		std::printf("Games to buy everything (%d shells):\n", TotalCost);
		std::printf("  Stars only (no jobs/medals/dailies): IMPOSSIBLE (max %d shells, %d short; L0-L2 max %d)\n",
			MaxStars, TotalCost - MaxStars, Maps * 3 * 3 * ShellsStar);
		std::printf("  L0-L2 stars + all 52 jobs (no Storm/medals/dailies): max %d+%d = %d shells (%d short -> need Storm/medals/dailies)\n",
			Maps * 3 * 3 * ShellsStar, MaxJobs, Maps * 3 * 3 * ShellsStar + MaxJobs, TotalCost - (Maps * 3 * 3 * ShellsStar + MaxJobs));
		std::printf("  Theoretical minimum (all 52 jobs = 104 + 45 3-star wins across L0-L3 = 135): 45 won games (239 shells)\n");
		std::printf("  No-Storm completionist (39 L0-L2 3-star = 117 + ~44 jobs = 88 + ~17 fresh dailies = 34): ~66-85 won games\n");
		std::printf("  Typical player (~2.5 stars/run on L0-L2 = 98 + ~30 jobs = 60 + ~40 dailies w/ medals = 80): ~90-115 won games\n");
		std::printf("  Minimum to max ONE 5-tower team + car + tank (respec is free): 7*14 = 98 shells (~25-35 won games)\n");
	}
	void AuditMerged(int Games, int Level, float HealthScale)
	{
		WarmWaves();
		constexpr int On[] = { 1, 4, 5 };
		std::printf("\n=== MERGED MATE WORKSHOP AUDIT (L%d, Health=%.2f, %d games each) ===\n", Level, HealthScale, Games);
		const int Pair = 0; // Slushie Machine = Cannon + Ice
		for (int ShopMode : { 0, 1 })
		{
			Rules Tune;
			Tune.Health = HealthScale;
			if (ShopMode) Tune.Shop = With(0ull, Ice, BenchSteps);
			std::vector<Result> Res(static_cast<size_t>(Games));
			Spread(Games, [&](int J)
			{
				BotOpt Opt; Opt.Skill = 2; Opt.bWheelDrive = true; Opt.ForceMergePair = Pair;
				Res[size_t(J)] = PlayOne(On[J % 3], Level, unsigned(J / 3) * 7919u + 503u, Tune, Opt);
			});
			int Won = 0; double Prog = 0;
			for (const auto& X : Res) { Won += X.Won; Prog += X.Progress; }
			std::printf("  Slushie Machine (Cannon+Ice) Ice-bench=%s : won %5.1f%% (%3d/%d)  prog %5.1f%%\n",
				ShopMode ? "FULL " : "EMPTY", 100.0 * Won / Games, Won, Games, 100.0 * Prog / Games);
		}
		// Also measure Prize::Starter when Workshop Head is already bought on all 8 Head benches
		Work AllHead = 0ull;
		for (int B = 0; B < Kinds; ++B) if (Bench[B][2] == Gain::Head) AllHead = With(AllHead, B, BenchSteps);
		std::printf("\n=== STARTER KIT WITH HEAD WORKSHOP ALREADY BOUGHT (%d games each) ===\n", Games);
		for (int P : { -1, int(Prize::Starter) })
		{
			Rules Tune; Tune.Health = HealthScale; Tune.Shop = AllHead;
			std::vector<Result> Res(static_cast<size_t>(Games));
			Spread(Games, [&](int J)
			{
				BotOpt Opt; Opt.Skill = 2; Opt.bWheelDrive = true; Opt.ForcePrize = P; Opt.PrizeWave = 5;
				Res[size_t(J)] = PlayOne(On[J % 3], Level, unsigned(J / 3) * 7919u + 701u, Tune, Opt);
			});
			int Won = 0; double Prog = 0;
			for (const auto& X : Res) { Won += X.Won; Prog += X.Progress; }
			std::printf("  AllHead shop + %-12s : won %5.1f%% (%3d/%d)  prog %5.1f%%\n",
				P < 0 ? "no prize" : "Starter kit", 100.0 * Won / Games, Won, Games, 100.0 * Prog / Games);
		}
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "all";
	const int Games = argc > 2 ? std::max(1, std::atoi(argv[2])) : 210;
	if (Mode == "economy") AuditEconomy();
	else if (Mode == "prizes") AuditPrizes(Games, argc > 3 ? std::atoi(argv[3]) : 2, argc > 4 ? float(std::atof(argv[4])) : 1.35f, argc > 5 ? std::atoi(argv[5]) : 0, argc > 6 ? std::atoi(argv[6]) : Prizes - 1);
	else if (Mode == "workshop") AuditWorkshop(Games, argc > 3 ? std::atoi(argv[3]) : 2, argc > 4 ? float(std::atof(argv[4])) : 1.35f, argc > 5 ? std::atoi(argv[5]) : 0, argc > 6 ? std::atoi(argv[6]) : Benches - 1, argc <= 7 || std::atoi(argv[7]) != 0);
	else if (Mode == "merged") AuditMerged(Games, argc > 3 ? std::atoi(argv[3]) : 2, argc > 4 ? float(std::atof(argv[4])) : 1.35f);
	else
	{
		AuditEconomy();
		AuditPrizes(Games, 2, 1.35f);
		AuditWorkshop(Games, 2, 1.35f);
		AuditMerged(Games, 2, 1.35f);
	}
	return 0;
}
