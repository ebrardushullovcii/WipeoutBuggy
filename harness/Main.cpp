#include "Dom/JsonObject.h"
#include "FrameClock.h"
#include "Serialization/JsonSerializer.h"
#include "Stage.h"
#include <chrono>
#include <cstdio>
#include <filesystem>
#include <map>
#include <sys/wait.h>
#include <unistd.h>

int PlayJob(const std::string& Repo, const std::string& Maps, const std::string& JobFile, const std::string& Out);
int TestSaves(const std::string& Repo, const std::string& Maps);
int TestClockReset(const std::string& Repo, const std::string& Maps, bool bDisable367);
int TestMechanics(const std::string& Repo, const std::string& Maps);
int PlayRandom(const std::string& Repo, const std::string& Maps, const std::string& JobFile, const std::string& Out);

namespace
{
	double Clock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
	std::string Setting(const char* Name, const char* Without) { const char* V = std::getenv(Name); return V ? V : Without; }

	/** The game's own tests, with its own switches, like on Unreal's command line. Their reports land in the folder HARNESS_SAVED. */
	int PlayGame(int N, char** A)
	{
		const double T0 = Clock();
		FHarnessFiles::Saved = Setting("HARNESS_SAVED", "saved") + "/";
		FStage::Wake(A[1]);
		if (!FStage::LoadMap(A[2], A[3])) { std::puts("no such map"); return 1; }
		std::string Switches;
		uint64_t Seed = 1;
		for (int i = 4; i < N; ++i)
		{
			Switches += std::string(" ") + A[i];
			const std::string Arg = A[i];
			if (Arg.rfind("-RaceSeed=", 0) == 0) Seed = uint64_t(std::strtoull(Arg.c_str() + 10, nullptr, 10));
			else if (Arg.rfind("-Seed=", 0) == 0) Seed = uint64_t(std::strtoull(Arg.c_str() + 6, nullptr, 10));
		}
		const double T1 = Clock();
		UWorld* W = FStage::Open(FString(Switches.c_str()), 1);
		const double T2 = Clock(), Last = std::atof(Setting("HARNESS_SECONDS", "100000").c_str()), Fps = std::atof(Setting("HARNESS_FPS", "0").c_str());
		const double BaseDt = Fps > 0 ? 1.0 / Fps : 2.0 * 0.008333;
		FFrameClock Frames;
		Frames.Setup(BaseDt, Setting("HARNESS_FRAMES", ""), Seed);
		if (Frames.bUnclamped && W->GetWorldSettings()) W->GetWorldSettings()->MaxUndilatedFrameTime = 1e6f;
		while (!FStage::bQuit && W->TimeSeconds < Last && W->RealTimeSeconds < Last * 2) W->Step(Frames.Next(W->TimeSeconds));
		std::printf("map %.2f s, level %.2f s, then %.1f s of the game in %.2f s\n", T1 - T0, T2 - T1, W->TimeSeconds, Clock() - T2);
		return FStage::QuitCode;
	}

	/** Plays a batch of races on one track: loads the track once, then forks one clean child per seed before FStage::Open(). */
	int PlayRaceBatch(const std::string& Repo, const std::string& Maps, const std::string& JobFile, const std::string& Out)
	{
		std::string Raw; if (!FHarnessFiles::Read(JobFile, Raw)) { std::fprintf(stderr, "no such race job: %s\n", JobFile.c_str()); return 2; }
		TSharedPtr<FJsonObject> Job;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(FromUtf8(Raw.data(), Raw.size()))), Job) || !Job) { std::fprintf(stderr, "the race job isn't valid JSON\n"); return 2; }
		FString Track, Switches, DataDir;
		Job->TryGetStringField(TEXT("race"), Track);
		Job->TryGetStringField(TEXT("switches"), Switches);
		Job->TryGetStringField(TEXT("data_dir"), DataDir);
		double Last = 900.0, Fps = std::atof(Setting("HARNESS_FPS", "0").c_str()), WorkersD = 1.0;
		Job->TryGetNumberField(TEXT("seconds"), Last);
		Job->TryGetNumberField(TEXT("fps"), Fps);
		Job->TryGetNumberField(TEXT("workers"), WorkersD);
		const size_t Many = std::max(1, int32(WorkersD));
		std::vector<int32> Seeds;
		if (const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr; Job->TryGetArrayField(TEXT("seeds"), Arr) && Arr)
			for (const auto& X : *Arr) Seeds.push_back(int32(X->AsNumber()));
		FStage::Wake(Repo);
		if (!FStage::LoadMap(Maps, Track)) { std::fprintf(stderr, "no such map: %s\n", ToUtf8(*Track).c_str()); return 2; }
		std::fflush(stdout); std::fflush(stderr);
		const std::string BaseSwitches = ToUtf8(*Switches) + (DataDir.IsEmpty() ? "" : " -DataDir=" + ToUtf8(*DataDir));
		const double BaseDt = Fps > 0 ? 1.0 / Fps : 2.0 * 0.008333;
		const std::string FramesEnv = Setting("HARNESS_FRAMES", "");
		std::map<pid_t, int32> Runs; size_t Next = 0; int Bad = 0;
		while (Next < Seeds.size() || !Runs.empty())
		{
			while (Next < Seeds.size() && Runs.size() < Many)
			{
				const int32 Seed = Seeds[Next++];
				const pid_t P = fork();
				if (P < 0) { std::perror("fork"); return 3; }
				if (!P)
				{
					FHarnessFiles::Saved = Out + "/work-" + std::to_string(Seed) + "/";
					std::error_code E; std::filesystem::remove_all(FHarnessFiles::Saved, E);
					std::filesystem::create_directories(FHarnessFiles::Saved, E);
					const std::string Cmd = " " + BaseSwitches + " -RaceSeed=" + std::to_string(Seed) + " -RaceTag=race";
					UWorld* W = FStage::Open(FString(Cmd.c_str()), 1);
					FFrameClock Frames;
					Frames.Setup(BaseDt, FramesEnv, uint64_t(Seed));
					if (Frames.bUnclamped && W->GetWorldSettings()) W->GetWorldSettings()->MaxUndilatedFrameTime = 1e6f;
					while (!FStage::bQuit && W->TimeSeconds < Last && W->RealTimeSeconds < Last * 2) W->Step(Frames.Next(W->TimeSeconds));
					std::fflush(stdout); std::fflush(stderr);
					_exit(FStage::QuitCode);
				}
				Runs[P] = Seed;
			}
			int Status = 0; const pid_t P = wait(&Status); if (P <= 0) break;
			const int32 Seed = Runs[P]; Runs.erase(P);
			const int Code = WIFEXITED(Status) ? WEXITSTATUS(Status) : -1;
			if (Code != 0) ++Bad;
			std::printf("%d %d\n", Seed, Code); std::fflush(stdout);
		}
		return Bad ? 1 : 0;
	}
}

int main(int N, char** A)
{
	GLogLevel = ELogVerbosity::Type(std::atoi(Setting("HARNESS_LOG", N == 6 ? "2" : "4").c_str()));
	if (N == 6 && std::string(A[1]) == "job") return PlayJob(A[2], A[3], A[4], A[5]);
	if (N == 6 && std::string(A[1]) == "race") return PlayRaceBatch(A[2], A[3], A[4], A[5]);
	if (N == 6 && std::string(A[1]) == "random") return PlayRandom(A[2], A[3], A[4], A[5]);
	if (N == 6 && std::string(A[1]) == "above") { FStage::Wake(A[2]); return FStage::LoadMap(A[3], A[4]) && FStage::Above(A[5], 4) ? 0 : 1; }
	if (N == 4 && std::string(A[1]) == "saves") return TestSaves(A[2], A[3]);
	if (N == 4 && std::string(A[1]) == "mechanics") return TestMechanics(A[2], A[3]);
	if ((N == 4 || N == 5) && std::string(A[1]) == "clock-reset") return TestClockReset(A[2], A[3], N == 5 && std::string(A[4]) == "--no-367");
	if (N >= 4) return PlayGame(N, A);
	std::puts("play job <repo> <maps folder> <job file> <out folder>       what harness.py uses\nplay race <repo> <maps folder> <job file> <out folder>      batch race seeds on one track\nplay random <repo> <maps folder> <job file> <out folder>    seeded random player\nplay above <repo> <maps folder> <map> <file>                 the map from above, for pictures\nplay saves <repo> <maps folder>                              run save-file tests\nplay mechanics <repo> <maps folder>                          run car-trick, item and endless tests\nplay <repo> <maps folder> <map> [the game's own switches]   for example -RoundTest=mixed -Seed=3");
	return 1;
}
