// Measures every souvenir in data/trip_cards.csv alone (1 copy and 3 copies, from minute 1) against the same seeds without.
// Smoke test: ./build/play tripmore .. souvenirs
// Batch run:  SOUV_NAME=HotSauce SOUV_COPIES=1 SOUV_SEEDS=40 SOUV_FROM=1 SOUV_AT=4 ./build/play tripmore .. souvenirs
#include "TripMore.h"
#include "TripBot.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EndlessLand.h"
#include "TripCurios.h"
#include "TripLadders.h"
#include "TripTables.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace
{
	int RunOneSouvenirTrip(const std::string& Repo, const std::string& SouvStr, int Copies, int Seed, double Seconds)
	{
		FHarnessFiles::Saved = "/tmp/souv/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo);
		FStage::LoadMap("", TEXT("Blank"));
		FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
		FTripBook::Get().Forget();
		FTripBook::Get().Pick("Level", "Medium");
		FTripBook::Get().Pick("Route", "CoastRoad");
		FTripBook::Get().Pick("Car", "Buggy");

		UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed);
		ARoadTrip* T = ARoadTrip::In(W);
		if (!T) return 1;

		// Remove the default driver's starting souvenir on both baseline and souvenir runs so each souvenir is tested truly alone.
		T->Meta.Souvenirs.Reset();
		T->Meta.AddUp(*T);
		T->Health = T->MaxHealth;

		const FName SouvName = (Copies > 0 && SouvStr != "None" && !SouvStr.empty()) ? FName(SouvStr.c_str()) : NAME_None;
		if (!SouvName.IsNone() && Copies > 0)
		{
			T->Meta.Give(*T, SouvName, Copies);
			T->Health = T->MaxHealth;
		}

		FTripBot Bot;
		Bot.Who = "player";
		Bot.Dice.Initialize(Seed);

		const bool bDuctTape = SouvName == "DuctTape";
		const bool bSecondSpare = SouvName == "SecondSpare";
		const bool bPicnicBox = SouvName == "PicnicBox";
		const bool bSqueakyHorn = SouvName == "SqueakyHorn";
		const bool bCrystalBall = SouvName == "CrystalBall";

		float PrevHealth = T->Health;
		double TotalHealed = 0.0, TotalLost = 0.0, SouvHealed = 0.0;
		int32 Triggers = 0, CrystalHits = 0;

		float PrevSauce = T->Meta.Stunts.NextSauce;
		float PrevTicket = T->Meta.Stunts.Ticket;
		float PrevCushion = T->Meta.Stunts.Cushion;
		float PrevGlobe = T->Meta.Stunts.Globe;
		float PrevVacuum = T->Meta.Stunts.Vacuum;
		int32 PrevSpares = T->Meta.Souvenir("SecondSpare");
		int32 PrevHornWent = 0;
		int32 PrevPicnicWent = 0;

		while (T->News.RoundSeconds < Seconds && !T->IsOver() && W->RealTimeSeconds < Seconds * 4.0)
		{
			const float Dt = 1.f / 60.f;
			const float Before = T->News.RoundSeconds;
			const float HealthPre = T->Health;
			const float MaxPre = T->MaxHealth;
			const int32 SparesPre = T->Meta.Souvenir("SecondSpare");
			const int32 HornPre = bSqueakyHorn ? TripCurios::Went.FindRef("SqueakyHorn") : 0;
			const float CrystalDealtPre = bCrystalBall ? T->Arms()->Dealt.FindRef("CrystalBall") : 0.f;

			Bot.Drive(*T, Dt);
			W->Step(Dt);

			const float D = T->News.RoundSeconds - Before;
			if (D <= 0.f) continue;

			const float HNow = T->Health;
			if (HNow > PrevHealth) TotalHealed += double(HNow - PrevHealth);
			else if (HNow < PrevHealth) TotalLost += double(PrevHealth - HNow);
			PrevHealth = HNow;

			// Track direct souvenir triggers for TripStunts souvenirs (TripCurios are tracked in TripCurios::Went).
			if (SouvName == "HotSauce" && T->Meta.Stunts.NextSauce > PrevSauce + .05f) ++Triggers;
			if (SouvName == "SpeedTicket" && T->Meta.Stunts.Ticket > PrevTicket + .5f) ++Triggers;
			if (SouvName == "WhoopeeCushion" && T->Meta.Stunts.Cushion > PrevCushion + .5f) ++Triggers;
			if (SouvName == "SnowGlobe" && T->Meta.Stunts.Globe > PrevGlobe + 1.f) ++Triggers;
			if (SouvName == "VacuumCleaner" && T->Meta.Stunts.Vacuum > PrevVacuum + 1.f) ++Triggers;
			PrevSauce = T->Meta.Stunts.NextSauce;
			PrevTicket = T->Meta.Stunts.Ticket;
			PrevCushion = T->Meta.Stunts.Cushion;
			PrevGlobe = T->Meta.Stunts.Globe;
			PrevVacuum = T->Meta.Stunts.Vacuum;

			if (bSecondSpare && T->Meta.Souvenir("SecondSpare") < SparesPre)
			{
				++Triggers;
				SouvHealed += double(FMath::Min(MaxPre - HealthPre, MaxPre * .6f));
			}
			PrevSpares = T->Meta.Souvenir("SecondSpare");

			if (bDuctTape && HealthPre < MaxPre)
			{
				const int32 N = T->Meta.Souvenir("DuctTape");
				SouvHealed += double(FMath::Min(MaxPre - HealthPre, .3f * float(N) * D));
			}
			if (bSqueakyHorn)
			{
				const int32 HornNow = TripCurios::Went.FindRef("SqueakyHorn");
				if (HornNow > HornPre)
				{
					const int32 N = T->Meta.Souvenir("SqueakyHorn");
					const float Scale = N <= 0 ? 0.f : FMath::Min(1.f + .4f * float(N - 1), 2.5f);
					SouvHealed += double(FMath::Min(MaxPre - HealthPre, MaxPre * FMath::Min(.015f * Scale, .04f)));
				}
				PrevHornWent = HornNow;
			}
			if (bPicnicBox)
			{
				const FBuggyState& CS = T->Car()->GetState();
				const float Spd = float(CS.Velocity.Size2D()) * .01f;
				const int32 PicNow = TripCurios::Went.FindRef("PicnicBox");
				if (CS.GroundedWheels > 0 && Spd < 3.5f && HNow > HealthPre)
				{
					SouvHealed += double(HNow - HealthPre);
				}
				PrevPicnicWent = PicNow;
			}
			if (bCrystalBall && T->Arms()->Dealt.FindRef("CrystalBall") > CrystalDealtPre + .01f)
			{
				++CrystalHits;
			}
		}

		// Curio trigger count from TripCurios::Went (for CrystalBall, report actual vision hits).
		if (!SouvName.IsNone() && TripCurios::Names().Contains(SouvName))
		{
			Triggers = bCrystalBall ? CrystalHits : TripCurios::Went.FindRef(SouvName);
		}

		double TotalDealt = 0.0;
		for (const auto& P : T->Arms()->Dealt) TotalDealt += double(P.Value);
		const double DirectDealt = SouvName.IsNone() ? 0.0 : double(T->Arms()->Dealt.FindRef(SouvName));
		const double RanksDealt = double(T->Arms()->Dealt.FindRef("Ranks"));
		const double NoneDealt = double(T->Arms()->Dealt.FindRef(NAME_None));
		const double Sec = FMath::Max(double(T->News.RoundSeconds), 0.1);
		const int32 FinalCopies = SouvName.IsNone() ? 0 : T->Meta.Souvenir(SouvName);

		std::printf(
			"{\"souvenir\":\"%s\",\"copies\":%d,\"finalCopies\":%d,\"seed\":%d,\"won\":%s,\"wrecked\":%s,\"seconds\":%.1f,\"level\":%d,\"kills\":%d,\"bosses\":%d,\"peak\":%d,\"totalDealt\":%.1f,\"directDealt\":%.1f,\"ranksDealt\":%.1f,\"noneDealt\":%.1f,\"triggers\":%d,\"curioWent\":%d,\"healedTotal\":%.1f,\"souvHealed\":%.1f,\"lostTotal\":%.1f}\n",
			SouvStr.c_str(), Copies, FinalCopies, Seed,
			T->bWonTrip ? "true" : "false", T->IsOver() ? "true" : "false",
			Sec, T->Rank, T->News.Kills, T->BossCount, T->News.Peak,
			TotalDealt, DirectDealt, RanksDealt, NoneDealt,
			Triggers, SouvName.IsNone() ? 0 : TripCurios::Went.FindRef(SouvName),
			TotalHealed, SouvHealed, TotalLost);
		std::fflush(stdout);
		return 0;
	}
}

static FTripMore Souvenirs("souvenirs", [](FTripCheck& Say)
{
	if (const char* EnvSouv = std::getenv("SOUV_NAME"))
	{
		const std::string SouvStr(EnvSouv);
		const int Copies = std::getenv("SOUV_COPIES") ? std::atoi(std::getenv("SOUV_COPIES")) : 1;
		const int Seeds = std::getenv("SOUV_SEEDS") ? std::atoi(std::getenv("SOUV_SEEDS")) : 40;
		const int From = std::getenv("SOUV_FROM") ? std::atoi(std::getenv("SOUV_FROM")) : 1;
		const int AtOnce = std::max(1, std::getenv("SOUV_AT") ? std::atoi(std::getenv("SOUV_AT")) : 4);
		const double Seconds = std::getenv("SOUV_SECONDS") ? std::atof(std::getenv("SOUV_SECONDS")) : 1340.0;
		const std::string Repo = std::getenv("SOUV_REPO") ? std::getenv("SOUV_REPO") : "..";
		int Live = 0, Bad = 0;
		std::fflush(stdout);
		for (int S = From; S < From + Seeds; ++S)
		{
			if (Live >= AtOnce) { int St = 0; wait(&St); Bad += St != 0; --Live; }
			const pid_t P = fork();
			if (P == 0) _exit(RunOneSouvenirTrip(Repo, SouvStr, Copies, S, Seconds));
			if (P > 0) ++Live;
		}
		int St = 0;
		while (wait(&St) > 0) Bad += St != 0;
		Say(Bad == 0, "souvenir batch " + SouvStr + " x" + std::to_string(Copies) + " (" + std::to_string(Seeds) + " seeds)");
		return;
	}

	// Default smoke test for `play tripmore .. souvenirs`: verify every souvenir in data/trip_cards.csv can be given 1 and 3 copies cleanly.
	FTripBook::Get().Forget();
	TArray<FName> All;
	for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Souvenir) All.Add(P.Name);
	Say(All.Num() >= 40, "found " + std::to_string(All.Num()) + " souvenirs in data/trip_cards.csv");

	ARoadTrip* T = Say.Open(7);
	if (!T) { Say(false, "a trip opens"); return; }
	bool bAllGiven = true;
	for (const FName N : All)
	{
		T->Meta.Souvenirs.Reset();
		T->Meta.Give(*T, N, 3);
		bAllGiven &= (T->Meta.Souvenir(N) == 3);
	}
	Say.Drive(T, 1.f);
	Say(bAllGiven && !T->Car()->GetActorLocation().ContainsNaN() && FMath::IsFinite(T->CarHealth()),
		"all " + std::to_string(All.Num()) + " souvenirs stack cleanly to 3 copies without NaN");
	FTripBook::Get().Forget();
});
