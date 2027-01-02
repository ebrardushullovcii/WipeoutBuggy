// How Road Trip's boss fights go. play bosses <repo> [driver] [seeds] [Name=value ...]: a car as strong as usual at that minute meets every boss, each in the minute he can come first, and the king at the end.
// It says how long the fight took, how much of it the boss was in the picture, how often the car rammed him while he was open, and what it cost the car. The car is repaired, so every fight ends.
#include "Stage.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBot.h"
#include "TripPerson.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include <cstdio>
#include <sys/wait.h>
#include <unistd.h>

bool SetTripLine(const std::string& Name, float V);

namespace
{
	void One(const std::string& Repo, const std::string& Who, int32 Boss, int32 Seed)
	{
		FHarnessFiles::Saved = "/tmp/bosses/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
		UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed); ARoadTrip* T = ARoadTrip::In(W); if (!T) return;
		FTripBot Bot; Bot.Who = FName(FString(Who.c_str())); Bot.Dice.Initialize(Seed);
		const bool bPerson = FTripPerson::IsPerson(Bot.Who); FTripPerson Person; if (bPerson) Person.Reset(Bot.Who, Seed);
		const FTripBossInfo Info = T->Enemies().Bosses[Boss]; const bool bKing = Info.Land == "Last";
		const int32 Turn = bKing ? 5 : FMath::Clamp((Boss + Seed) % 5, Info.From, 4); static const int32 Levels[] = { 13, 22, 28, 32, 36, 40 };
		const float Period = TripSettings::BossPeriod; TripSettings::BossPeriod = 1e9f;
		const auto Step = [&](float Dt) { if (bPerson) Person.Drive(*T, Dt); else Bot.Drive(*T, Dt); W->Step(Dt); T->HealCar(T->MaxHealth); };
		for (int32 i = 0; i < 120; ++i) Step(1.f / 60.f);
		for (int32 i = 0; i < 40 * 60 * 6 && T->Rank < Levels[Turn]; ++i) { if (!T->Loot()->IsPicking()) T->GiveLevel(); Step(1.f / 60.f); }
		TripSettings::BossPeriod = Period; const float Begin = T->BossTime(Turn); TripSettings::BossPeriod = 1e9f;
		T->News.RoundSeconds = float(T->News.ExactSeconds = Begin); T->BossCount = Turn; T->NextRow = T->NextPrize = Begin + 5.f;
		for (int32 i = 0; i < 20 * 60; ++i) Step(1.f / 60.f); // the crowd of that minute
		T->CallBoss(Info.Name); const int32 Id = T->BossId; const float From = T->News.RoundSeconds;
		double Seen = 0, Time = 0, Near = 0, Gone = 0, LongGone = 0; float Lost = 0.f, ByRam = 0.f, Full = 0.f; int32 Rams = 0; bool bKneels = false; TMap<FName, int32> Acts; TMap<FName, double> Out; FName Last; const TMap<FString, float> Old = T->News.CarBy;
		while (T->News.RoundSeconds - From < 240.f && !T->IsOver())
		{
			const FSurfer* S = T->Crowd()->Find(Id); if (!S) break;
			for (const FTripBoss& B : T->Enemies().BossesHere()) if (B.Id == Id) { Rams = B.Rams; ByRam = B.ByRam; bKneels = B.bKneels; if (B.Act != Last) { Last = B.Act; if (!Last.IsNone()) ++Acts.FindOrAdd(Last); } }
			Full = S->MaxHealth; const float Before = T->News.RoundSeconds;
			const FVector To = S->Pos - T->Car()->GetActorLocation();
			if (bPerson) Person.Drive(*T, 1.f / 60.f); else Bot.Drive(*T, 1.f / 60.f); const float Had = T->Health; W->Step(1.f / 60.f); Lost += FMath::Max(Had - T->Health, 0.f); T->HealCar(T->MaxHealth);
			const float D = T->News.RoundSeconds - Before; Time += D; Near += D * To.Size2D() * .01; if (!S->bUnder && InPicture(*T, S->Pos)) { Seen += D; Gone = 0.; } else { Gone += D; LongGone = FMath::Max(LongGone, Gone); FName K = "between"; for (const FTripBoss& B : T->Enemies().BossesHere()) if (B.Id == Id) { if (B.Open > 0.f) K = "open"; else if (!B.Act.IsNone()) K = B.Act; } Out.FindOrAdd(K) += D; }
		}
		const bool bDown = !T->Crowd()->Find(Id); FString What; for (const auto& A : Acts) What += FString::Printf(TEXT(" %s %d"), *A.Key.ToString(), A.Value);
		What += TEXT(" | out of it:"); for (const auto& A : Out) if (A.Value > 1.) What += FString::Printf(TEXT(" %s %.0f s"), *A.Key.ToString(), A.Value);
		FString By; for (const auto& P : T->News.CarBy) { const float* O = Old.Find(P.Key); if (const float D = (P.Value - (O ? *O : 0.f)) / T->MaxHealth * 100.f; D > 15.f) By += FString::Printf(TEXT(" %s %.0f%%"), *P.Key, D); }
		std::printf("%-14s boss %d  %s %3.0f s  in the picture %3.0f%%, never gone longer than %.1f s  %4.0f m away  rammed %d times for %2.0f%%  cost %3.0f%% of a car %s|%s  |%s\n", ToUtf8(*Info.Name.ToString()).c_str(), Turn + 1, bDown ? "down after" : "STILL HERE", T->News.RoundSeconds - From, 100. * Seen / FMath::Max(Time, .01), LongGone, Near / FMath::Max(Time, .01), Rams, 100.f * ByRam / FMath::Max(Full, 1.f), 100.f * Lost / T->MaxHealth, bKneels ? "knelt " : "", ToUtf8(*What).c_str(), ToUtf8(*By).c_str());
		std::fflush(stdout);
	}
}

int TestBosses(const std::string& Repo, const std::vector<std::string>& More)
{
	std::string Who = "player"; int32 Seeds = 1, Plain = 0;
	for (const std::string& M : More) { const size_t E = M.find('='); if (E == std::string::npos) { if (Plain++) Seeds = std::atoi(M.c_str()); else Who = M; } else if (!SetTripLine(M.substr(0, E), float(std::atof(M.c_str() + E + 1)))) { std::printf("don't know %s\n", M.c_str()); return 1; } }
	std::fflush(stdout); int32 Live = 0;
	for (int32 Boss = 0; Boss < 10; ++Boss) for (int32 S = 1; S <= Seeds; ++S) { if (Live >= 4) { wait(nullptr); --Live; } const pid_t P = fork(); if (!P) { One(Repo, Who, Boss, S); _exit(0); } ++Live; }
	while (wait(nullptr) > 0) {} return 0;
}
