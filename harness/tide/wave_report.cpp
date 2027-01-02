// Wave-by-wave measurement tool for all islands and difficulty levels.
// Build:
//   S=Game/Source/WipeoutBuggy
//   g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/wave_report.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/wave_report
// Usage:
//   /tmp/wave_report [games=200] [bot=4] [island=-1] [level=-1] [csv_path]
#define main tide_play_unused_main
#include "play.cpp"
#undef main

#include <cmath>
#include <fstream>
#include <iomanip>
#include <sstream>

namespace
{
	struct WaveStat
	{
		int Reached = 0;
		int LostHere = 0;
		int HitGames = 0;
		long long LeakedSum = 0;
		double FrontSum = 0.0;
		double MidSum = 0.0;
		float FrontMax = 0.0f;
	};
	struct CellResult
	{
		int Map = 0, Level = 0, Bot = 4, Runs = 0;
		int Won = 0;
		double LifeSum = 0.0, LeakedTotal = 0.0, MinutesSum = 0.0;
		double TowersSum = 0.0, MergedSum = 0.0, CratesSum = 0.0, RammedSum = 0.0;
		std::vector<WaveStat> Waves; // 1-indexed up to WavesOn(Map, Level)
	};
	const char* LevelName(int L)
	{
		static constexpr const char* Names[Levels] = { "Easy", "Medium", "Hard", "Storm" };
		return L >= 0 && L < Levels ? Names[L] : "?";
	}
}

int main(int argc, char** argv)
{
	const int Runs = argc > 1 ? std::max(1, std::atoi(argv[1])) : 200;
	const int Bot = argc > 2 ? std::atoi(argv[2]) : 4;
	const int OnlyMap = argc > 3 ? std::atoi(argv[3]) : -1;
	const int OnlyLevel = argc > 4 ? std::atoi(argv[4]) : -1;
	const std::string CsvPath = argc > 5 ? argv[5] : "";

	WaveAt(1, 0);
	Rules Tune;
	if (std::getenv("TIDE_SHOP")) { Tune.Shop = Everything; Tune.Gifts = (1u << Souvenirs) - 1; }

	struct JobSpec { int Map, Level; };
	std::vector<JobSpec> Specs;
	for (int M = 0; M < Maps; ++M) if (OnlyMap < 0 || OnlyMap == M)
		for (int L = 0; L < Levels; ++L) if (OnlyLevel < 0 || OnlyLevel == L)
			Specs.push_back({ M, L });

	std::vector<CellResult> Results(Specs.size());
	for (size_t I = 0; I < Specs.size(); ++I)
	{
		Results[I].Map = Specs[I].Map;
		Results[I].Level = Specs[I].Level;
		Results[I].Bot = Bot;
		Results[I].Runs = Runs;
		Results[I].Waves.resize(size_t(WavesOn(Specs[I].Map, Specs[I].Level) + 1));
	}

	struct OneRun
	{
		bool Won = false;
		int Life = 0, Leaked = 0, Merged = 0, Crates = 0, Rammed = 0, EndWave = 0;
		double Minutes = 0.0;
		int Towers = 0;
		std::vector<Went> Ways;
	};
	std::vector<OneRun> AllRuns(Specs.size() * size_t(Runs));
	std::atomic<int> NextJob{ 0 };
	std::vector<std::thread> Crew;
	const unsigned Threads = std::max(1u, std::thread::hardware_concurrency());
	for (unsigned T = 0; T < Threads; ++T)
	{
		Crew.emplace_back([&]
		{
			for (int J; (J = NextJob++) < int(AllRuns.size());)
			{
				const size_t CIdx = size_t(J / Runs);
				const int RIdx = J % Runs;
				const JobSpec& Sp = Specs[CIdx];
				std::vector<Went> Ways;
				Ways.reserve(size_t(WavesOn(Sp.Map, Sp.Level)));
				const Match G = Play(Sp.Map, Bot, Sp.Level, unsigned(8119 + RIdx), Tune, &Ways);
				OneRun& Out = AllRuns[size_t(J)];
				Out.Won = (G.State == Phase::Won);
				Out.Life = G.Life;
				Out.Leaked = G.Book.Leaked;
				Out.Merged = G.Book.Merged;
				Out.Crates = G.Book.Crates;
				Out.Rammed = G.Book.Rammed;
				Out.EndWave = G.Wave;
				Out.Minutes = G.Time / 60.0;
				Out.Towers = G.Built();
				Out.Ways = std::move(Ways);
			}
		});
	}
	for (auto& Th : Crew) Th.join();

	for (size_t CIdx = 0; CIdx < Specs.size(); ++CIdx)
	{
		CellResult& Res = Results[CIdx];
		const int LastW = WavesOn(Res.Map, Res.Level);
		for (int RIdx = 0; RIdx < Runs; ++RIdx)
		{
			const OneRun& R = AllRuns[CIdx * size_t(Runs) + size_t(RIdx)];
			Res.Won += R.Won ? 1 : 0;
			Res.LifeSum += R.Life;
			Res.LeakedTotal += R.Leaked;
			Res.MinutesSum += R.Minutes;
			Res.TowersSum += R.Towers;
			Res.MergedSum += R.Merged;
			Res.CratesSum += R.Crates;
			Res.RammedSum += R.Rammed;
			for (const Went& W : R.Ways)
			{
				if (W.Wave < 1 || W.Wave > LastW) continue;
				WaveStat& S = Res.Waves[size_t(W.Wave)];
				++S.Reached;
				S.LeakedSum += W.Leaked;
				if (W.Leaked > 0) ++S.HitGames;
				S.FrontSum += W.Front;
				S.MidSum += W.Middle;
				S.FrontMax = std::max(S.FrontMax, W.Front);
			}
			if (!R.Won && R.EndWave >= 1 && R.EndWave <= LastW)
				++Res.Waves[size_t(R.EndWave)].LostHere;
		}
	}

	std::printf("=== SUMMARY (bot %d, %d games per island/level) ===\n", Bot, Runs);
	std::printf("%-16s %-6s  %6s  %6s  %6s  %6s  %6s  %5s  %5s  %5s  %-22s  %s\n",
		"Island", "Level", "Win%", "Lives", "Leaked", "AvgFr%", "AvgMd%", "Twrs", "Fuse", "Crate", "DeadliestWave", "QuietWaves(0 leak,Fr<35%)");
	for (const CellResult& Res : Results)
	{
		const int LastW = WavesOn(Res.Map, Res.Level);
		double FrAvg = 0.0, MdAvg = 0.0;
		int WaveCnt = 0;
		int DeadW = 0;
		double DeadScore = -1.0;
		std::vector<int> Quiet;
		for (int W = 1; W <= LastW; ++W)
		{
			const WaveStat& S = Res.Waves[size_t(W)];
			if (!S.Reached) continue;
			const double Fr = S.FrontSum / double(S.Reached);
			const double Md = S.MidSum / double(S.Reached);
			const double Lk = double(S.LeakedSum) / double(S.Reached);
			FrAvg += Fr; MdAvg += Md; ++WaveCnt;
			const double DScore = double(S.LostHere) * 100.0 + Lk * 10.0;
			if (DScore > DeadScore && (S.LostHere > 0 || S.LeakedSum > 0)) { DeadScore = DScore; DeadW = W; }
			if (S.LeakedSum == 0 && Fr < 0.35) Quiet.push_back(W);
		}
		std::ostringstream DeadStr;
		if (DeadW > 0)
		{
			const WaveStat& S = Res.Waves[size_t(DeadW)];
			DeadStr << "W" << DeadW << " (" << S.LostHere << "L, " << std::fixed << std::setprecision(2) << (double(S.LeakedSum) / double(S.Reached)) << "/g)";
		}
		else DeadStr << "none";

		std::ostringstream QStr;
		for (size_t I = 0; I < Quiet.size(); ++I)
		{
			if (I > 0) QStr << ",";
			QStr << Quiet[I];
		}
		std::printf("%-16s %-6s  %5.1f%%  %6.2f  %6.2f  %5.1f%%  %5.1f%%  %5.1f  %5.1f  %5.1f  %-22s  %s\n",
			Islands[Res.Map].Name, LevelName(Res.Level),
			100.0 * double(Res.Won) / double(Runs),
			Res.LifeSum / double(Runs),
			Res.LeakedTotal / double(Runs),
			WaveCnt ? 100.0 * FrAvg / double(WaveCnt) : 0.0,
			WaveCnt ? 100.0 * MdAvg / double(WaveCnt) : 0.0,
			Res.TowersSum / double(Runs),
			Res.MergedSum / double(Runs),
			Res.CratesSum / double(Runs),
			DeadStr.str().c_str(),
			QStr.str().c_str());
	}

	// Optional full CSV output for exact wave-by-wave tables and analysis.
	if (!CsvPath.empty())
	{
		std::ofstream Out(CsvPath);
		Out << "map_id,island,level_id,level,bot,runs,won,wave,wave_name,is_boss,reached,lost_here,hit_games,leaked_sum,leaked_per_reached,front_mean,front_max,middle_mean\n";
		for (const CellResult& Res : Results)
		{
			const int LastW = WavesOn(Res.Map, Res.Level);
			for (int W = 1; W <= LastW; ++W)
			{
				const WaveStat& S = Res.Waves[size_t(W)];
				const Set& WSet = WaveAt(W, Res.Map);
				const double R = std::max(1, S.Reached);
				Out << Res.Map << ",\"" << Islands[Res.Map].Name << "\"," << Res.Level << "," << LevelName(Res.Level)
					<< "," << Res.Bot << "," << Res.Runs << "," << Res.Won << "," << W << ",\"" << WSet.Name << "\","
					<< (WSet.Boss >= 0 ? 1 : 0) << "," << S.Reached << "," << S.LostHere << "," << S.HitGames << ","
					<< S.LeakedSum << "," << std::fixed << std::setprecision(4) << (double(S.LeakedSum) / R) << ","
					<< (S.FrontSum / R) << "," << S.FrontMax << "," << (S.MidSum / R) << "\n";
			}
		}
		std::printf("Wrote CSV: %s\n", CsvPath.c_str());
	}
	return 0;
}
