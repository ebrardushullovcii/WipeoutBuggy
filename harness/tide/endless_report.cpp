// Endless-play analysis & stress tool (waves 1..200+):
//   1. curve    : exact wave-by-wave HP, boss/non-boss scaling, armour, XP, and lap-drop audit (W=1..200)
//   2. robots   : >=200-game endless survival distributions for bots 0, 1, 2 across levels & islands
//   3. stress   : full simulation to wave 200 measuring ms/wave, us/frame, peak Pack/Things/Effects, and overflow/NaN checks
//   4. race     : multi-threaded concurrent WaveAt(>50) test (for TSan / thread-safety proof)
//
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/endless_report.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/endless_report
#if defined(__GNUC__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#endif
#define main tide_play_unused_main
#include "play.cpp"
#undef main
#if defined(__GNUC__)
#pragma GCC diagnostic pop
#endif

#include <chrono>
#include <cmath>
#include <climits>
#include <iomanip>
#include <limits>
#include <numeric>

namespace
{
	const char* LevelName(int L)
	{
		static constexpr const char* Names[Levels] = { "Easy", "Medium", "Hard", "Storm" };
		return L >= 0 && L < Levels ? Names[L] : "?";
	}

	// Play one full game with Endless enabled after winning Last(), up to MaxWave (or defeat).
	struct EndlessOutcome
	{
		bool ReachedEndless = false;
		int LastStandard = 0;
		int WaveHeld = 0;   // last completed wave (matches Task::Wave)
		int DiedOn = 0;     // wave where defeat occurred (0 if survived to MaxWave)
		int CoinsEnd = 0;
		int Popped = 0;
		int Towers = 0;
		int Merged = 0;
		double Minutes = 0.0;
	};

	EndlessOutcome PlayEndless(int Map, int Skill, int Level, unsigned Seed, const Rules& Tune, int MaxWave)
	{
		Match Game;
		Game.Tune = Tune;
		Game.Begin(Map, Level);
		Player P{ Game, Skill, std::mt19937(Seed), Seed };
		EndlessOutcome Out;
		Out.LastStandard = Game.Last();
		while (Game.State != Phase::Lost && Game.Wave < MaxWave)
		{
			if (Game.State == Phase::Won)
			{
				Out.ReachedEndless = true;
				Game.Endless = true;
				Game.State = Phase::Ready;
			}
			P.Shop();
			if (Game.Choosing())
			{
				constexpr Prize Best[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
				int At = Game.Wave / PrizeEvery % 3;
				if (Skill == 2)
				{
					for (const Prize B : Best)
					{
						const int I = Game.Three[0] == int(B) ? 0 : Game.Three[1] == int(B) ? 1 : Game.Three[2] == int(B) ? 2 : -1;
						if (I >= 0) { At = I; break; }
					}
				}
				Game.Take(At);
			}
			const bool bSent = Game.Send();
			assert(bSent); (void)bSent;
			int Frames = 0;
			while (Game.State == Phase::Running)
			{
				if (++Frames % 15 == 0) P.Act();
				Game.Advance(1.0 / 30.0);
				if (Frames > 30 * 600)
				{
					std::printf("STUCK endless: map %d level %d bot %d seed %u wave %d pack %zu\n",
						Map, Level, Skill, Seed, Game.Wave, Game.Pack.size());
					std::fflush(stdout);
					break;
				}
			}
			if (Game.State == Phase::Running) break;
		}
		if (Game.State == Phase::Won) Out.ReachedEndless = true;
		Out.WaveHeld = (Game.State == Phase::Lost) ? std::max(0, Game.Wave - 1) : Game.Wave;
		Out.DiedOn = (Game.State == Phase::Lost) ? Game.Wave : 0;
		Out.CoinsEnd = Game.Coins;
		Out.Popped = Game.Popped;
		Out.Towers = Game.Built();
		Out.Merged = Game.Book.Merged;
		Out.Minutes = Game.Time / 60.0;
		return Out;
	}

	void RunCurve(int Map, int Level, int MaxWave)
	{
		Match G;
		G.Begin(Map, Level);
		const float RoadBossScale = std::clamp(G.Road.Length / Islands[Map].Pace / 3200.f, .42f, 1.f);
		double CumXP = double(Grades[Level].Coins);
		double PrevHP = 0.0;

		std::printf("=== DIFFICULTY CURVE: %s (%s, waves 1..%d, standard last=%d) ===\n",
			Islands[Map].Name, LevelName(Level), MaxWave, WavesOn(Map, Level));
		std::printf("%4s %-26s %4s %4s %5s %10s %10s %10s %9s %9s %6s %7s %8s %6s\n",
			"Wave", "Name", "Rdr", "Boss", "Dur", "TotalHP", "BossHP", "NonBossHP", "MaxNormHP", "MaxBossHP", "MaxArm", "CumXP", "HP/XP", "Ratio");

		int FirstNonBossBeatsBoss = -1;
		for (int W = 1; W <= MaxWave; ++W)
		{
			const Set& S = WaveAt(W, Map);
			double TotalHP = 0, BossHP = 0, NonBossHP = 0;
			double MaxNorm = 0, MaxBoss = 0, MaxArm = 0;
			int BossCnt = 0;
			float Ends = 0;
			double WavePay = 62.0 + W * 5.0;
			const float LateMult = 1.f + Grades[Level].Late * float(std::max(0, W - 8));
			for (const Group& Gr : S.Groups)
			{
				const Visitor& V = Visitors[Gr.Type];
				const bool bBoss = V.Is(Chief);
				double UnitHP = double(V.Health) * double(Growth(W, bBoss)) * double(Grades[Level].Health) * double(Islands[Map].Health);
				if (!bBoss) UnitHP *= double(LateMult);
				else UnitHP *= double(RoadBossScale);
				const double GroupHP = UnitHP * double(Gr.Count);
				TotalHP += GroupHP;
				if (bBoss) { BossHP += GroupHP; BossCnt += Gr.Count; MaxBoss = std::max(MaxBoss, UnitHP); }
				else { NonBossHP += GroupHP; MaxNorm = std::max(MaxNorm, UnitHP); }
				MaxArm = std::max(MaxArm, double(V.Armour) * (1.0 + double(W) * 0.05));
				WavePay += double(V.Bounty) * double(Gr.Count);
				Ends = std::max(Ends, Gr.At + Gr.Gap * float(std::max(0, Gr.Count - 1)));
			}
			const double Ratio = PrevHP > 0.0 ? TotalHP / PrevHP : 1.0;
			if (FirstNonBossBeatsBoss < 0 && MaxBoss > 0 && MaxNorm > MaxBoss) FirstNonBossBeatsBoss = W;

			const bool bPrint = (W <= 55) || (W % 10 == 0) || (W % 10 == 1) || (W % 20 == 1) || (Ratio < 0.55) || (Ratio > 2.2) || (W >= MaxWave - 5);
			if (bPrint)
			{
				std::printf("%4d %-26s %4d %4d %4.1fs %10.0f %10.0f %10.0f %9.0f %9.0f %6.1f %7.0f %8.2f %5.2fx%s\n",
					W, S.Name, S.Count, BossCnt, Ends, TotalHP, BossHP, NonBossHP, MaxNorm, MaxBoss, MaxArm, CumXP, TotalHP / CumXP, Ratio,
					Ratio < 0.55 ? "  <-- DROP" : Ratio > 2.2 ? "  <-- SPIKE" : "");
			}
			CumXP += WavePay;
			PrevHP = TotalHP;
		}
		// Compare canonical Pans (170 HP) vs Surfer King (2200 HP) across W=1..MaxWave.
		int PansOverKing = -1;
		for (int W = 1; W <= MaxWave; ++W)
		{
			const double PansHP = 170.0 * double(Growth(W, false)) * (1.0 + double(Grades[Level].Late) * double(std::max(0, W - 8)));
			const double KingHP = 2200.0 * double(Growth(W, true)) * double(RoadBossScale);
			if (PansHP > KingHP) { PansOverKing = W; break; }
		}
		std::printf("Summary: First wave with a non-boss > boss in same wave: %d | First wave Pans HP > Surfer King HP: %d (at W=200: Pans=%.0f, King=%.0f, GoudaRing=%d)\n",
			FirstNonBossBeatsBoss, PansOverKing,
			170.0 * double(Growth(200, false)) * double(Grades[Level].Health) * double(Islands[Map].Health) * (1.0 + double(Grades[Level].Late) * 192.0),
			2200.0 * double(Growth(200, true)) * double(Grades[Level].Health) * double(Islands[Map].Health) * double(RoadBossScale),
			24 + 200 / 2);
	}

	void RunRobots(int Runs, int MapArg, int LevelArg, int MaxWave, int BotArg = -1, unsigned SeedBase = 8119u, const char* RawCsv = nullptr)
	{
		Rules Tune;
		const bool bShop = std::getenv("TIDE_SHOP") != nullptr;
		if (bShop) { Tune.Shop = Everything; Tune.Gifts = (1u << Souvenirs) - 1; }
		const std::vector<int> MapsToRun = MapArg >= 0 ? std::vector<int>{ MapArg } : std::vector<int>{ 0, 5, 8, 11, Throne };
		const std::vector<int> LevelsToRun = LevelArg >= 0 ? std::vector<int>{ LevelArg } : std::vector<int>{ 0, 1, 2, 3 };
		const std::vector<int> BotsToRun = BotArg >= 0 ? std::vector<int>{ BotArg } : std::vector<int>{ 0, 1, 2 };

		std::FILE* Csv = RawCsv && RawCsv[0] ? std::fopen(RawCsv, "a") : nullptr;
		std::printf("=== ENDLESS SURVIVAL (%d games each, maxWave=%d, shop=%s, seedBase=%u) ===\n", Runs, MaxWave, bShop ? "FULL" : "none", SeedBase);
		std::printf("%-16s %-6s Bot  WinStd%%   All:p10/med/mean/p90/max   EndlOnly:p10/med/p90/max   TopKillWaves\n", "Island", "Level");
		std::fflush(stdout);

		const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
		for (int M : MapsToRun)
			for (int L : LevelsToRun)
				for (int B : BotsToRun)
				{
					std::vector<EndlessOutcome> Outs(static_cast<size_t>(Runs));
					std::atomic<int> Job{ 0 };
					std::vector<std::thread> Crew;
					for (unsigned T = 0; T < Threads; ++T)
					{
						Crew.emplace_back([&]
						{
							for (int R; (R = Job++) < Runs;)
								Outs[size_t(R)] = PlayEndless(M, B, L, SeedBase + unsigned(R), Tune, MaxWave);
						});
					}
					for (auto& Th : Crew) Th.join();

					std::vector<int> AllW, EndW;
					std::map<int, int> Died;
					int Reached = 0;
					for (int R = 0; R < Runs; ++R)
					{
						const auto& O = Outs[size_t(R)];
						if (Csv) std::fprintf(Csv, "%d,%s,%d,%s,%d,%u,%d,%d,%d,%d\n",
							M, Islands[M].Name, L, LevelName(L), B, SeedBase + unsigned(R), bShop ? 1 : 0, O.ReachedEndless ? 1 : 0, O.WaveHeld, O.DiedOn);
						AllW.push_back(O.WaveHeld);
						if (O.ReachedEndless) { ++Reached; EndW.push_back(O.WaveHeld); }
						if (O.DiedOn > 0) ++Died[O.DiedOn];
					}
					if (Csv) std::fflush(Csv);
					std::sort(AllW.begin(), AllW.end());
					std::sort(EndW.begin(), EndW.end());
					const auto Pct = [](const std::vector<int>& V, double P) -> int
					{
						if (V.empty()) return 0;
						return V[std::min(V.size() - 1, size_t(P * double(V.size() - 1)))];
					};
					const double MeanAll = std::accumulate(AllW.begin(), AllW.end(), 0.0) / double(AllW.size());
					std::vector<std::pair<int, int>> Top;
					for (const auto& KV : Died) Top.push_back({ KV.second, KV.first });
					std::sort(Top.rbegin(), Top.rend());
					std::printf("%-16s %-6s  %d   %5.1f%%    %3d/%3d/%5.1f/%3d/%3d",
						Islands[M].Name, LevelName(L), B, 100.0 * double(Reached) / double(Runs),
						Pct(AllW, 0.10), Pct(AllW, 0.50), MeanAll, Pct(AllW, 0.90), AllW.back());
					if (!EndW.empty())
						std::printf("       %3d/%3d/%3d/%3d         ", Pct(EndW, 0.10), Pct(EndW, 0.50), Pct(EndW, 0.90), EndW.back());
					else
						std::printf("         -/-/-/-               ");
					for (size_t I = 0; I < std::min<size_t>(4, Top.size()); ++I)
						std::printf("%sW%d:%d", I ? " " : "", Top[I].second, Top[I].first);
					std::puts("");
					std::fflush(stdout);
				}
		if (Csv) std::fclose(Csv);
	}

	void RunStress(int Map, int Level, int MaxWave, bool bWithTowers)
	{
		Match Game;
		Game.Tune.Invincible = true;
		Game.Begin(Map, Level);
		Game.Endless = true;
		Player P{ Game, 2, std::mt19937(8119), 8119 };

		std::printf("=== STRESS TO WAVE %d: %s (%s, %s, Invincible=true) ===\n",
			MaxWave, Islands[Map].Name, LevelName(Level), bWithTowers ? "Bot 2 full defense" : "No towers (max crowd)");
		std::printf("%4s  %7s %6s %8s %8s  %5s %5s %5s %5s  %9s %10s %10s %10s  %s\n",
			"Wave", "WaveMs", "Frames", "us/Frm", "MaxUs", "PkMax", "ThMax", "FxMax", "CmMax", "Coins", "Ids", "MaxHP", "MaxDealt", "Alerts");

		int AlertCount = 0;
		double TotalMs = 0.0;
		for (int W = 1; W <= MaxWave; ++W)
		{
			if (bWithTowers)
			{
				P.Shop();
				if (Game.Choosing()) Game.Take(0);
			}
			const bool bSent = Game.Send();
			assert(bSent); (void)bSent;

			const auto T0 = std::chrono::steady_clock::now();
			int Frames = 0;
			size_t PkMax = 0, ThMax = 0, FxMax = 0, CmMax = 0;
			double MaxStepUs = 0.0;
			float MaxHP = 0.f;
			bool bBadNum = false, bStuck = false;

			while (Game.State == Phase::Running)
			{
				const auto F0 = std::chrono::steady_clock::now();
				if (bWithTowers && ++Frames % 15 == 0) P.Act();
				else if (!bWithTowers) ++Frames;
				Game.Advance(1.0 / 30.0);
				const double StepUs = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - F0).count();
				MaxStepUs = std::max(MaxStepUs, StepUs);
				PkMax = std::max(PkMax, Game.Pack.size());
				ThMax = std::max(ThMax, Game.Things.size());
				FxMax = std::max(FxMax, Game.Effects.size());
				for (const Unit& U : Game.Pack)
				{
					MaxHP = std::max(MaxHP, U.Max);
					if (!std::isfinite(U.Health) || !std::isfinite(U.Max) || !std::isfinite(U.Along) || !std::isfinite(U.Armour) || U.Along < 0.f)
						bBadNum = true;
				}
				if (Frames > 30 * 400) { bStuck = true; break; }
			}
			const double WaveMs = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - T0).count();
			TotalMs += WaveMs;

			double MaxDealt = 0.0;
			for (const Structure& T : Game.Towers)
			{
				MaxDealt = std::max(MaxDealt, double(T.Dealt));
				if (!std::isfinite(T.Dealt)) bBadNum = true;
			}
			if (!std::isfinite(Game.Time) || Game.Coins < 0 || Game.Popped < 0 || Game.Saved < 0) bBadNum = true;
			if (bBadNum || bStuck) ++AlertCount;

			const bool bPrint = (W == 1 || W == 10 || W == 20 || W == 30 || W == 40 || W == 50 || W == 51 ||
				W % 20 == 0 || W % 20 == 1 || W == MaxWave || bBadNum || bStuck || WaveMs > 250.0);
			if (bPrint)
			{
				std::printf("%4d  %7.1f %6d %8.1f %8.1f  %5zu %5zu %5zu %5zu  %9d %10d %10.0f %10.0f  %s%s\n",
					W, WaveMs, Frames, Frames ? (WaveMs * 1000.0 / double(Frames)) : 0.0, MaxStepUs,
					PkMax, ThMax, FxMax, CmMax, Game.Coins, Game.Popped, MaxHP, MaxDealt,
					bBadNum ? "BAD_NUM " : "", bStuck ? "STUCK_400s" : "");
			}
			if (bStuck)
			{
				// Recover cleanly so we can see if subsequent waves also stall.
				Game.Pack.clear();
				Game.State = Phase::Ready;
			}
		}
		std::printf("Stress complete: %d waves in %.2f s, alerts=%d, final Time=%.1f s, final Coins=%d, Popped=%d, Towers=%d\n",
			MaxWave, TotalMs / 1000.0, AlertCount, Game.Time, Game.Coins, Game.Popped, Game.Built());
	}

	void RunRace(int Threads, int MaxWave)
	{
		std::vector<std::thread> Crew;
		std::atomic<long long> TotalCount{ 0 };
		for (int T = 0; T < Threads; ++T)
		{
			Crew.emplace_back([&, T]
			{
				long long Local = 0;
				for (int W = 51; W <= MaxWave; ++W)
					for (int M = 0; M < Maps; ++M)
					{
						const int WaveN = 51 + ((W - 51 + T * 7) % std::max(1, MaxWave - 50));
						const Set& S = WaveAt(WaveN, (M + T) % Maps);
						Local += S.Count;
					}
				TotalCount += Local;
			});
		}
		for (auto& Th : Crew) Th.join();
		std::printf("Race test finished (%d threads, waves 51..%d): checksum=%lld\n", Threads, MaxWave, TotalCount.load());
	}

	void RunChecks()
	{
		// Check 1: Whirlpool B4 Drain on a Wave 175 Storm Pots-and-pans still wearing its swim ring (Floats=true).
		// At Wave 175 Storm, Pans Max HP is ~1.07M -> 28% HP is ~300k > 1e6 * 0.25 (250k).
		// With fixed 1e6f Hurt(), Hurt() fails to kill the unit and skips Kills / ForXp / Domino / Iced before line 332 zeroes Health.
		{
			Match G;
			G.Begin(0, 3);
			G.Coins = 100000;
			// Place Whirlpool near the early road (first 15% where Floats is still true).
			Point Spot = G.Road.At(140);
			int Built = -1;
			for (float Dy = 85; Dy <= 140 && Built < 0; Dy += 10)
				for (float Sign : { 1.f, -1.f })
					if (Built < 0) Built = G.Build(Whirlpool, { Spot.X, Spot.Y + Sign * Dy });
			assert(Built >= 0);
			for (int I = 0; I < 4; ++I) assert(G.Upgrade(Built, 1)); // Whirlpool B4 (Drain at <= 30% HP)
			G.Skip(175);
			G.Only(Pans, 1);
			// Walk until ashore, still wearing Floats, inside Whirlpool reach.
			for (int F = 0; F < 200; ++F)
			{
				G.Advance(1.0 / 30.0);
				if (!G.Pack.empty() && G.Pack[0].Ashore && G.Pack[0].Floats && Distance(G.Pack[0].Pos, G.Towers[size_t(Built)].Pos) < G.Towers[size_t(Built)].Reach() - 10.f)
					break;
			}
			assert(!G.Pack.empty());
			Unit& U = G.Pack[0];
			assert(U.Floats);
			const float MaxHP = U.Max;
			const float PreHP = MaxHP * 0.28f;
			U.Health = PreHP;
			const int KillsBefore = G.Towers[size_t(Built)].Kills;
			const double DealtBefore = double(G.Towers[size_t(Built)].Dealt);
			// Advance until Whirlpool fires and drains U.
			for (int F = 0; F < 120 && !G.Pack.empty(); ++F) G.Advance(1.0 / 30.0);
			const int KillsAfter = G.Towers[size_t(Built)].Kills;
			const double DealtGain = double(G.Towers[size_t(Built)].Dealt) - DealtBefore;
			std::printf("Check 1 (Whirlpool B4 Drain, W175 Storm Floats Pans): MaxHP=%.0f PreHP=%.0f KillsDelta=%d DealtGain=%.0f %s\n",
				MaxHP, PreHP, KillsAfter - KillsBefore, DealtGain,
				(KillsAfter - KillsBefore == 1 && DealtGain >= double(PreHP) - 1.0) ? "PASS" : "FAIL");
		}
		// Check 2: Structure::Dealt precision at Wave-200 magnitude (~2.2e9).
		{
			Structure T;
			T.Dealt = 2206846720.0;
			const double Before = double(T.Dealt);
			for (int I = 0; I < 1000; ++I) T.Dealt += 50.f; // 50,000 damage across 1,000 normal hits
			const double Gain = double(T.Dealt) - Before;
			std::printf("Check 2 (Structure::Dealt precision at 2.2e9, +1000x50): expected=50000 got=%.0f (sizeof(Dealt)=%zu) %s\n",
				Gain, sizeof(T.Dealt), std::fabs(Gain - 50000.0) < 0.5 ? "PASS" : "FAIL");
		}
		// Check 3: Match::Deal() under Piggy bank (Pay() == 0 bans 3 of 24 prizes -> 21 eligible).
		// Taking 19 prizes (Wave 95 endless) leaves only 2 eligible prizes; Deal() must return false instead of looping forever.
		{
			Match G;
			G.Begin(0, 0, 2); // Play=2: Piggy bank (Pay() == 0)
			int TakenCnt = 0;
			while (TakenCnt < Prizes && G.Deal(true)) { assert(G.Take(0)); ++TakenCnt; }
			std::printf("Check 3 (Match::Deal under Piggy bank endless): dealt=%d (expected 19) %s\n",
				TakenCnt, TakenCnt == 19 ? "PASS" : "FAIL");
		}
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "curve";
	if (Mode == "curve")
	{
		const int M = argc > 2 ? std::atoi(argv[2]) : 0;
		const int L = argc > 3 ? std::atoi(argv[3]) : 3;
		const int MaxW = argc > 4 ? std::atoi(argv[4]) : 200;
		RunCurve(M, L, MaxW);
		return 0;
	}
	if (Mode == "robots")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 200;
		const int M = argc > 3 ? std::atoi(argv[3]) : -1;
		const int L = argc > 4 ? std::atoi(argv[4]) : -1;
		const int MaxW = argc > 5 ? std::atoi(argv[5]) : 200;
		const int Bot = argc > 6 ? std::atoi(argv[6]) : -1;
		const unsigned SeedBase = argc > 7 ? unsigned(std::strtoul(argv[7], nullptr, 10)) : 8119u;
		const char* RawCsv = argc > 8 ? argv[8] : nullptr;
		RunRobots(Runs, M, L, MaxW, Bot, SeedBase, RawCsv);
		return 0;
	}
	if (Mode == "stress")
	{
		const int M = argc > 2 ? std::atoi(argv[2]) : 0;
		const int L = argc > 3 ? std::atoi(argv[3]) : 3;
		const int MaxW = argc > 4 ? std::atoi(argv[4]) : 200;
		const bool bTow = argc > 5 ? std::atoi(argv[5]) != 0 : true;
		RunStress(M, L, MaxW, bTow);
		return 0;
	}
	if (Mode == "race")
	{
		const int Th = argc > 2 ? std::atoi(argv[2]) : 8;
		const int MaxW = argc > 3 ? std::atoi(argv[3]) : 200;
		RunRace(Th, MaxW);
		return 0;
	}
	if (Mode == "checks")
	{
		RunChecks();
		return 0;
	}
	std::puts("Usage: endless_report <curve|robots|stress|race|checks> ...");
	return 1;
}
