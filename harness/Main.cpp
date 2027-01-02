#include "SoundTape.h"
#include <memory>
#include "FrameClock.h"
#include "RaceWatch.h"
#include "Stage.h"
#include <chrono>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

int PlayJob(const std::string& Repo, const std::string& Maps, const std::string& JobFile, const std::string& Out);
int TestSaves(const std::string& Repo, const std::string& Maps, const std::string& OnlyCase);
int TestClockReset(const std::string& Repo, const std::string& Maps, bool bDisable367);
int TestMechanics(const std::string& Repo, const std::string& Maps, const std::string& OnlyCase);
int TestFirstHour(const std::string& Repo, const std::string& Maps);
int TestTrophies(const std::string& Repo, const std::string& Only);
int TestProblemZip(const std::string& Place);
int TestRaceClub(const std::string& Repo, const std::string& Maps, const std::string& Out);
int DriveRaceClub(const std::string& Repo, const std::string& Maps, const std::string& Player, int Times, const std::vector<std::string>& Setups);
int TestFlyers(const std::string& Repo, const std::string& Maps);
int TestLoot(const std::string& Repo, const std::string& Maps);
int TestChests(const std::string& Repo, const std::string& Maps, const std::vector<std::string>& Args);
int TestSpecials(const std::string& Repo, const std::string& Maps);
int TestHeights(const std::string& Repo, const std::string& Maps);
int TestSurprises(const std::string& Repo, const std::string& Maps);
int TestRisk(const std::string& Repo, const std::string& Maps, bool bIncludeKnownBugs, const std::string& OnlyCase);
int TestGaps(const std::string& Repo, const std::string& Maps, const std::string& OnlyCase);
int PlayRandom(const std::string& Repo, const std::string& Maps, const std::string& JobFile, const std::string& Out);
int PlayLongEndless(const std::string& Repo, const std::string& Maps, const std::string& OutFile, double Hours, double Fps);
int PlayLongRounds(const std::string& Repo, const std::string& Maps, const std::string& OutFile, double Hours, double Fps);
int PlayLongPrecision(const std::string& Repo, const std::string& Maps, const std::string& OutFile);
int TestFeel(const std::string& Repo, const std::string& Maps, const std::vector<std::string>& Lines);
int TestFoes(const std::string& Repo);
int TestSurround(const std::string& Repo, const std::vector<std::string>& More);
int TestBosses(const std::string& Repo, const std::vector<std::string>& More);
int TestTripKeys(const std::string& Repo);
int TestTideSound(const std::string& Repo);
int TapeTide(const std::string& Repo, const std::string& Out, const std::vector<std::string>& More);
int TestModes(const std::string& Repo, const std::string& Maps, const std::string& Only);
int TestTripMore(const std::string& Repo, const std::string& Only);
int TestTripFuzz(const std::string& Repo, const std::vector<std::string>& Args);
int TestTripSound(const std::string& Repo);
int TapeTrip(const std::string& Repo, const std::string& Out, const std::vector<std::string>& More); int TapeArms(const std::string& Repo, const std::string& Out, const std::vector<std::string>& More);
int TestLand(const std::string& Repo, int Seeds, double Seconds);
int PlayTrips(const std::string& Repo, const std::string& Who, int Seeds, double Seconds, const std::vector<std::string>& More);
int DrawTripScreens(const std::string& Repo, const std::string& Out, const std::string& Only = "");
int DrawMenuShots(const std::string& Repo, const std::string& Out, const std::string& Only);
int PlayBuilds(const std::string& Repo, const std::string& Which, int Seeds, double Seconds, const std::vector<std::string>& More);
std::string HashRaceWorld(UWorld* W);
int PlayNet(const std::string& Repo, const std::string& Maps, const std::string& Map, const std::vector<std::string>& Args);
bool RacePays(UWorld* W);
bool RacePaid(UWorld* W);

namespace
{
	double Clock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
	std::string Setting(const char* Name, const char* Without) { const char* V = std::getenv(Name); return V ? V : Without; }

	/**
	 * HARNESS_SEEDS "1 2 3" plays one race for each seed, up to HARNESS_AT_ONCE side by side, and loads the map only once for all of them.
	 * Each race is a process of its own that splits off before anything of the game has started, so it plays the same as when it's started alone.
	 * Its reports land in HARNESS_SAVED/<seed>, with what it says on stderr. The first process prints each seed that's done, and returns false.
	 */
	bool SplitOff(const std::string& Seeds, std::string& Seed)
	{
		std::istringstream Left(Seeds); std::map<pid_t, std::string> Runs; const size_t AtOnce = std::max(1, std::atoi(Setting("HARNESS_AT_ONCE", "1").c_str()));
		std::fflush(stdout); std::fflush(stderr);
		for (bool bMore = true; bMore || !Runs.empty();)
		{
			while (bMore && Runs.size() < AtOnce)
			{
				if (!(Left >> Seed)) { bMore = false; break; }
				const pid_t P = fork();
				if (P < 0) { std::perror("fork"); bMore = false; break; }
				if (P) { Runs[P] = Seed; continue; }
				mkdir(FHarnessFiles::Saved.c_str(), 0777); FHarnessFiles::Saved += Seed + "/"; mkdir(FHarnessFiles::Saved.c_str(), 0777);
				if (!std::freopen((FHarnessFiles::Saved + "stderr.txt").c_str(), "w", stderr) || !std::freopen("/dev/null", "w", stdout)) _exit(3);
				return true;
			}
			if (Runs.empty()) break;
			const pid_t P = wait(nullptr); if (P < 0) break;
			std::printf("%s\n", Runs[P].c_str()); std::fflush(stdout); Runs.erase(P);
		}
		return false;
	}

	/** The game's own tests, with its own switches, like on Unreal's command line. Their reports land in the folder HARNESS_SAVED. */
	int PlayGame(int N, char** A)
	{
		const double T0 = Clock();
		FHarnessFiles::Saved = Setting("HARNESS_SAVED", "saved") + "/";
		FStage::Wake(A[1]);
		if (!FStage::LoadMap(A[2], A[3])) { std::puts("no such map"); return 1; }
		std::string Switches;
		uint64_t Seed = 1;
		/** -RacePays: the race counts for the save in -ProfileDir, see RacePays in Rounds.cpp. */ bool bPays = false;
		for (int i = 4; i < N; ++i)
		{
			const std::string Arg = A[i];
			if (Arg == "-RacePays") { bPays = true; continue; }
			Switches += std::string(" ") + A[i];
			if (Arg.rfind("-RaceSeed=", 0) == 0) Seed = uint64_t(std::strtoull(Arg.c_str() + 10, nullptr, 10));
			else if (Arg.rfind("-Seed=", 0) == 0) Seed = uint64_t(std::strtoull(Arg.c_str() + 6, nullptr, 10));
		}
		if (const std::string Seeds = Setting("HARNESS_SEEDS", ""); !Seeds.empty())
		{
			std::string Mine; if (!SplitOff(Seeds, Mine)) return 0;
			Switches += " -RaceSeed=" + Mine; Seed = std::strtoull(Mine.c_str(), nullptr, 10);
		}
		const double T1 = Clock();
		/** HARNESS_TAPE: everything that is heard goes into this file, for sound_mix.py. */
		const std::string TapeTo = Setting("HARNESS_TAPE", ""); std::unique_ptr<FSoundTape> Tape; if (!TapeTo.empty()) { Tape = std::make_unique<FSoundTape>(A[1]); Tape->Open(TapeTo); }
		UWorld* W = FStage::Open(FString(Switches.c_str()), 1);
		const double T2 = Clock(), Last = std::atof(Setting("HARNESS_SECONDS", "100000").c_str()), Fps = std::atof(Setting("HARNESS_FPS", "0").c_str());
		const double BaseDt = Fps > 0 ? 1.0 / Fps : 2.0 * 0.008333;
		FFrameClock Frames;
		Frames.Setup(BaseDt, Setting("HARNESS_FRAMES", ""), Seed);
		if (Frames.bUnclamped && W->GetWorldSettings()) W->GetWorldSettings()->MaxUndilatedFrameTime = 1e6f;
		const int32 ChecksumEvery = std::max(0, std::atoi(Setting("HARNESS_CHECKSUM", "0").c_str()));
		std::vector<std::pair<int32, std::string>> Checksums;
		int32 StepNo = 0;
		const auto Sample = [&](int32 Step) { if (const std::string H = HashRaceWorld(W); !H.empty()) Checksums.emplace_back(Step, H); };
		if (bPays && !RacePays(W)) { std::puts("this race can't pay"); return 1; }
		if (ChecksumEvery > 0) Sample(0);
		FRaceWatch Watch; const bool bWatch = Setting("HARNESS_WATCH", "0") == "1";
		while (!FStage::bQuit && W->TimeSeconds < Last && W->RealTimeSeconds < Last * 2)
		{
			const float Dt = Frames.Next(W->TimeSeconds);
			W->Step(Dt);
			if (Tape) Tape->Step(W, Dt);
			++StepNo;
			if (bWatch) Watch.Step(W, Dt);
			if (bPays && RacePaid(W)) break;
			if (ChecksumEvery > 0 && StepNo % ChecksumEvery == 0) Sample(StepNo);
		}
		if (ChecksumEvery > 0 && (StepNo == 0 || StepNo % ChecksumEvery != 0)) Sample(StepNo);
		if (bWatch) Watch.Save(FHarnessFiles::Saved + "watch.json");
		if (!Checksums.empty())
		{
			std::ofstream F(FHarnessFiles::Saved + "checksums.json");
			F << "[";
			for (size_t i = 0; i < Checksums.size(); ++i) F << (i ? "," : "") << "[" << Checksums[i].first << ",\"" << Checksums[i].second << "\"]";
			F << "]";
		}
		std::printf("map %.2f s, level %.2f s, then %.1f s of the game in %.2f s\n", T1 - T0, T2 - T1, W->TimeSeconds, Clock() - T2);
		return FStage::QuitCode;
	}
}

int main(int N, char** A)
{
	GLogLevel = ELogVerbosity::Type(std::atoi(Setting("HARNESS_LOG", N == 6 ? "2" : "4").c_str()));
	if (N == 6 && std::string(A[1]) == "job") return PlayJob(A[2], A[3], A[4], A[5]);
	if (N == 6 && std::string(A[1]) == "random") return PlayRandom(A[2], A[3], A[4], A[5]);
	if (N == 6 && std::string(A[1]) == "above") { FStage::Wake(A[2]); return FStage::LoadMap(A[3], A[4]) && FStage::Above(A[5], 4) ? 0 : 1; }
	if ((N == 4 || (N == 5 && std::string(A[4]).rfind("--case=", 0) == 0)) && std::string(A[1]) == "saves") return TestSaves(A[2], A[3], N == 5 ? std::string(A[4]).substr(7) : std::string());
	if ((N == 4 || (N == 5 && std::string(A[4]).rfind("--case=", 0) == 0)) && std::string(A[1]) == "mechanics") return TestMechanics(A[2], A[3], N == 5 ? std::string(A[4]).substr(7) : std::string());
	if (N == 4 && std::string(A[1]) == "flyers") return TestFlyers(A[2], A[3]);
	if (N == 4 && std::string(A[1]) == "loot") return TestLoot(A[2], A[3]);
	if (N >= 4 && std::string(A[1]) == "chests") return TestChests(A[2], A[3], std::vector<std::string>(A + 4, A + N));
	if (N == 4 && std::string(A[1]) == "specials") return TestSpecials(A[2], A[3]);
	if (N == 4 && std::string(A[1]) == "heights") return TestHeights(A[2], A[3]);
	if (N == 4 && std::string(A[1]) == "surprises") return TestSurprises(A[2], A[3]);
	if (N == 5 && std::string(A[1]) == "raceclub") return TestRaceClub(A[2], A[3], A[4]);
	if (N >= 7 && std::string(A[1]) == "raceclubdrives") return DriveRaceClub(A[2], A[3], A[4], std::atoi(A[5]), std::vector<std::string>(A + 6, A + N));
	if (N == 3 && std::string(A[1]) == "problemzip") return TestProblemZip(A[2]);
	if ((N == 3 || (N == 4 && std::string(A[3]).rfind("--case=", 0) == 0)) && std::string(A[1]) == "trophies") return TestTrophies(A[2], N == 4 ? std::string(A[3]).substr(7) : std::string());
	if (N == 4 && std::string(A[1]) == "firsthour") return TestFirstHour(A[2], A[3]);
	if (N >= 4 && std::string(A[1]) == "risk")
	{
		bool bAll = false;
		std::string Only;
		for (int i = 4; i < N; ++i)
		{
			const std::string Arg = A[i];
			if (Arg == "--all") bAll = true;
			else if (Arg.rfind("--case=", 0) == 0) Only = Arg.substr(7);
		}
		return TestRisk(A[2], A[3], bAll, Only);
	}
	if ((N == 4 || (N == 5 && std::string(A[4]).rfind("--case=", 0) == 0)) && std::string(A[1]) == "gaps") return TestGaps(A[2], A[3], N == 5 ? std::string(A[4]).substr(7) : std::string());
	if ((N == 4 || N == 5) && std::string(A[1]) == "clock-reset") return TestClockReset(A[2], A[3], N == 5 && std::string(A[4]) == "--no-367");
	if (N >= 5 && std::string(A[1]) == "long-endless") return PlayLongEndless(A[2], A[3], A[4], N >= 6 ? std::atof(A[5]) : 30.0, N >= 7 ? std::atof(A[6]) : 60.0);
	if (N >= 5 && std::string(A[1]) == "long-rounds") return PlayLongRounds(A[2], A[3], A[4], N >= 6 ? std::atof(A[5]) : 30.0, N >= 7 ? std::atof(A[6]) : 60.0);
	if (N == 5 && std::string(A[1]) == "long-precision") return PlayLongPrecision(A[2], A[3], A[4]);
	if (N >= 5 && std::string(A[1]) == "net") return PlayNet(A[2], A[3], A[4], std::vector<std::string>(A + 5, A + N));
	if (N >= 4 && std::string(A[1]) == "tripscreens") return DrawTripScreens(A[2], A[3], N > 4 ? A[4] : "");
	if (N >= 4 && std::string(A[1]) == "menushots") return DrawMenuShots(A[2], A[3], N > 4 ? A[4] : "");
	if (N >= 5 && std::string(A[1]) == "builds") return PlayBuilds(A[2], A[3], std::atoi(A[4]), N > 5 ? std::atof(A[5]) : 720., std::vector<std::string>(A + std::min(6, N), A + N));
	if (N >= 3 && std::string(A[1]) == "surround") return TestSurround(A[2], std::vector<std::string>(A + 3, A + N));
	if (N >= 3 && std::string(A[1]) == "bosses") return TestBosses(A[2], std::vector<std::string>(A + 3, A + N));
	if (N >= 4 && std::string(A[1]) == "feel") return TestFeel(A[2], A[3], std::vector<std::string>(A + 4, A + N));
	if (N == 3 && std::string(A[1]) == "foes") return TestFoes(A[2]);
	if (N == 3 && std::string(A[1]) == "tripkeys") return TestTripKeys(A[2]);
	if (N == 3 && std::string(A[1]) == "tidesound") return TestTideSound(A[2]);
	if (N >= 4 && std::string(A[1]) == "tidetape") return TapeTide(A[2], A[3], std::vector<std::string>(A + 4, A + N));
	if (N >= 4 && std::string(A[1]) == "modes") return TestModes(A[2], A[3], N > 4 ? A[4] : "");
	if (N >= 3 && std::string(A[1]) == "tripmore") return TestTripMore(A[2], N > 3 ? A[3] : "");
	if (N >= 3 && std::string(A[1]) == "tripfuzz") return TestTripFuzz(A[2], std::vector<std::string>(A + 3, A + N));
	if (N == 3 && std::string(A[1]) == "tripsound") return TestTripSound(A[2]);
	if (N >= 4 && std::string(A[1]) == "triptape") return TapeTrip(A[2], A[3], std::vector<std::string>(A + 4, A + N));
	if (N >= 4 && std::string(A[1]) == "armtape") return TapeArms(A[2], A[3], std::vector<std::string>(A + 4, A + N));
	if (N >= 3 && std::string(A[1]) == "land") return TestLand(A[2], N > 3 ? std::atoi(A[3]) : 8, N > 4 ? std::atof(A[4]) : 120);
	if (N >= 6 && std::string(A[1]) == "trips") return PlayTrips(A[2], A[3], std::atoi(A[4]), std::atof(A[5]), std::vector<std::string>(A + 6, A + N));
	if (N >= 4) return PlayGame(N, A);
	std::puts("play job <repo> <maps folder> <job file> <out folder>       what harness.py uses\nplay random <repo> <maps folder> <job file> <out folder>    seeded random player\nplay above <repo> <maps folder> <map> <file>                 the map from above, for pictures\nplay saves <repo> <maps folder> [--case=<name>]              run save-file tests\nplay mechanics <repo> <maps folder> [--case=<name>]          run car-trick, item, map and endless tests\nplay firsthour <repo> <maps folder>                          run the gentler first hour's tests\nplay risk <repo> <maps folder> [--all] [--case=<name>]       run high-risk gameplay tests\nplay gaps <repo> <maps folder> [--case=<name>]               run tests of what nothing else tests\nplay long-endless <repo> <maps> <out.jsonl> [hours] [fps]    run continuous endless-mode soak test\nplay long-rounds <repo> <maps> <out.jsonl> [hours] [fps]     run single-process multi-map & race soak test\nplay long-precision <repo> <maps> <out.jsonl>                check float-clock drift and freeze rates\nplay land <repo> [seeds] [seconds]                           is Road Trip's land safe to drive on\nplay foes <repo>                                             sends everything you fight in Road Trip once\nplay surround <repo> [Name=value]                            what a crowd around a car costs it in Road Trip\nplay tripkeys <repo>                                         presses the keys in Road Trip, its pause and its cards\nplay tripmore <repo> [piece]                                 what there is to do between two trips in Road Trip\nplay tripfuzz <repo> [trips] [first_seed] | --seed=N | --regress  fuzzes Road Trip across every route\nplay trips <repo> <bot> <seeds> <seconds> [Name=value]       Road Trip, one line for each run\nplay <repo> <maps folder> <map> [the game's own switches]   for example -RoundTest=mixed -Seed=3");
	return 1;
}
