// What a crowd around the car does in Road Trip. play surround <repo> [Name=value ...]: a car without weapons stands in the middle of 70 people, at several minutes of a trip.
// It says how close they stand, how long a full car lasts, and what it costs to boost out after three seconds.
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include <cstdio>
#include <sys/wait.h>
#include <unistd.h>

bool SetTripLine(const std::string& Name, float V);

namespace
{
	/** Way: 0 stands still, 1 boosts out after three seconds, 2 drives past the edge of the crowd at full speed. */
	void One(const std::string& Repo, float Minute, int32 Way)
	{
		FHarnessFiles::Saved = "/tmp/surround/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
		UWorld* W = FStage::Open(TEXT("-TripSeed=3"), 3); ARoadTrip* T = ARoadTrip::In(W); if (!T) return;
		TripSettings::BossPeriod = TripSettings::RowTime = TripSettings::PrizeTime = 1e9f; TripSettings::MostNew = 0.f; TripSettings::bThemes = false;
		T->NextRow = T->NextPrize = 1e9f;
		FBuggyInput& In = T->Buggy->AutoInput; T->Buggy->bAutoDrive = true; In = FBuggyInput();
		const auto Step = [&](float Seconds, const TFunction<void()>& Each) { for (int32 i = 0; i < FMath::RoundToInt(Seconds * 60.f) && !T->IsOver(); ++i) { T->Arms()->Load.Weapons.Reset(); if (T->Loot()->IsPicking()) T->Choose(0); W->Step(1.f / 60.f); if (Each) Each(); } };
		Step(1.f, nullptr);
		T->News.RoundSeconds = float(T->News.ExactSeconds = Minute * 60.);
		for (int32 i = 0; i < 70; ++i) { const float A = i * 2.4f, R = 7.f + .16f * i; T->Send(i % 10 == 9 ? "SurferNoodles" : i % 3 == 2 ? "SmallSurfer" : "Surfer", T->Ahead(R * FMath::Cos(A), R * FMath::Sin(A))); }
		T->Health = T->MaxHealth;
		double Gap = 0, On = 0, Near = 0; int32 N = 0; float Half = -1.f, Begin = T->News.RoundSeconds, First = -1.f;
		const auto Look = [&]
		{
			const float At = T->News.RoundSeconds - Begin;
			if (First < 0.f && T->Health < T->MaxHealth) First = At;
			if (Half < 0.f && T->Health < T->MaxHealth * .5f) Half = At;
			if (At < 2.5f) return;
			float Least = 1e9f; int32 Touching = 0, Close = 0;
			for (const FSurfer& S : T->Crowd()->Surfers) if (!S.bDead) { const float G = T->GapToCar(S.Pos) * .01f; Least = FMath::Min(Least, G); Touching += G < 1.f; Close += G < 5.f; }
			Gap += Least; On += Touching; Near += Close; ++N;
		};
		if (Way == 0)
		{
			Step(40.f, Look);
			std::printf("minute %4.1f  stands still: first hit %.1f s, half gone %.1f s, %s %.1f s   nearest %.1f m, closer than 1 m %.1f people, closer than 5 m %.1f\n", Minute, First, Half, T->IsOver() ? "wrecked after" : "still alive after", T->News.RoundSeconds - Begin, Gap / FMath::Max(N, 1), On / FMath::Max(N, 1), Near / FMath::Max(N, 1));
		}
		else if (Way == 1)
		{
			Step(3.f, Look);
			const float Was = T->Health, From = T->News.RoundSeconds; const FVector Here = T->Buggy->GetActorLocation(); float Out = -1.f;
			const int32 Kills = T->News.Kills; const TMap<FString, float> Old = T->News.CarBy;
			Step(5.f, [&] { In.Throttle = 1.f; In.bBoost = true; if (Out < 0.f && FVector::Dist2D(Here, T->Buggy->GetActorLocation()) > 2000.) Out = T->News.RoundSeconds - From; });
			std::printf("minute %4.1f  boosts out after 3 s: 20 m away after %.1f s, lost %.0f%% before and %.0f%% on the way, knocked out %d\n", Minute, Out, 100.f * (T->MaxHealth - Was) / T->MaxHealth, 100.f * (Was - T->Health) / T->MaxHealth, T->News.Kills - Kills);
			for (const auto& P : T->News.CarBy) { const float* O = Old.Find(P.Key); if (const float D = P.Value - (O ? *O : 0.f); D > 2.f) std::printf("              %s %.0f", ToUtf8(*P.Key).c_str(), D); }
			std::printf("   speed %.0f m/s at the end\n", T->Buggy->GetState().Velocity.Size2D() * .01);
		}
		std::fflush(stdout);
	}
}

int TestSurround(const std::string& Repo, const std::vector<std::string>& More)
{
	for (const std::string& M : More) { const size_t E = M.find('='); if (E == std::string::npos || !SetTripLine(M.substr(0, E), float(std::atof(M.c_str() + E + 1)))) { std::printf("don't know %s\n", M.c_str()); return 1; } }
	std::fflush(stdout);
	for (int32 Way = 0; Way < 2; ++Way) for (const float Minute : { .5f, 2.f, 5.f, 10.f, 15.f, 19.f }) { const pid_t P = fork(); if (!P) { One(Repo, Minute, Way); _exit(0); } wait(nullptr); }
	return 0;
}
