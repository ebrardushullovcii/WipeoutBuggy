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
#include "TripCurios2.h"
#include "TripLadders.h"
#include "TripSettings.h"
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
		const bool bCrystalBall = SouvName == "CrystalBall";
		const bool bWateringCan = SouvName == "WateringCan";
		const bool bFortuneCookie = SouvName == "FortuneCookie";
		const bool bIsCurio1 = !SouvName.IsNone() && TripCurios::Names().Contains(SouvName);
		const bool bIsCurio2 = !SouvName.IsNone() && TripCurios2::Names().Contains(SouvName);

		const auto CurioScale = [](int32 N, float Step, float Cap) { return N <= 0 ? 0.f : FMath::Min(1.f + Step * float(N - 1), Cap); };

		float PrevHealth = T->Health;
		double TotalHealed = 0.0, TotalLost = 0.0, SouvHealed = 0.0;
		int32 Triggers = 0, CrystalHits = 0;

		float PrevSauce = T->Meta.Stunts.NextSauce;
		float PrevTicket = T->Meta.Stunts.Ticket;
		float PrevCushion = T->Meta.Stunts.Cushion;
		float PrevGlobe = T->Meta.Stunts.Globe;
		float PrevVacuum = T->Meta.Stunts.Vacuum;

		while (T->News.RoundSeconds < Seconds && !T->IsOver() && !T->bWonTrip && W->RealTimeSeconds < Seconds * 4.0)
		{
			const float Dt = 1.f / 60.f;
			const float Before = T->News.RoundSeconds;
			const float HealthPre = T->Health;
			const float MaxPre = T->MaxHealth;
			const int32 RankPre = T->Rank;
			const int32 SparesPre = T->Meta.Souvenir("SecondSpare");
			const int32 C1Pre = bIsCurio1 ? TripCurios::Went.FindRef(SouvName) : 0;
			const int32 C2Pre = bIsCurio2 ? TripCurios2::Went.FindRef(SouvName) : 0;
			const float CrystalDealtPre = bCrystalBall ? T->Arms()->Dealt.FindRef("CrystalBall") : 0.f;

			Bot.Drive(*T, Dt);
			W->Step(Dt);

			const float D = T->News.RoundSeconds - Before;
			if (D <= 0.f) continue;

			const float HNow = T->Health;
			if (HNow > PrevHealth) TotalHealed += double(HNow - PrevHealth);
			else if (HNow < PrevHealth) TotalLost += double(PrevHealth - HNow);
			PrevHealth = HNow;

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
			if (bDuctTape && HealthPre < MaxPre)
			{
				const int32 N = T->Meta.Souvenir("DuctTape");
				SouvHealed += double(FMath::Min(MaxPre - HealthPre, .3f * float(N) * D));
			}
			if (bIsCurio1)
			{
				const int32 N = T->Meta.Souvenir(SouvName);
				const int32 C1Now = TripCurios::Went.FindRef(SouvName);
				if (bPicnicBox)
				{
					const FBuggyState& CS = T->Car()->GetState();
					const float Spd = float(CS.Velocity.Size2D()) * .01f;
					if (CS.GroundedWheels > 0 && Spd < 3.5f && HNow > HealthPre && T->Rank == RankPre)
						SouvHealed += double(HNow - HealthPre);
					else if (C1Now > C1Pre)
						SouvHealed += double(FMath::Min(MaxPre - HealthPre, MaxPre * FMath::Min(.04f * CurioScale(N, .4f, 2.f), .08f)));
				}
				else if (C1Now > C1Pre)
				{
					float Share = 0.f;
					if (SouvName == "Pinata") Share = FMath::Min(.03f * CurioScale(N, .4f, 2.f), .06f);
					else if (SouvName == "BeachUmbrella") Share = FMath::Min(.015f * CurioScale(N, .4f, 2.f), .035f);
					else if (SouvName == "RubberChicken") Share = FMath::Min(.025f * CurioScale(N, .4f, 2.f), .05f);
					else if (SouvName == "Kazoo") Share = FMath::Min(.02f * CurioScale(N, .4f, 2.f), .04f);
					else if (SouvName == "DiscoKeychain") Share = FMath::Min(.04f * CurioScale(N, .4f, 2.f), .08f);
					else if (SouvName == "SqueakyHorn") Share = FMath::Min(.03f * CurioScale(N, .4f, 2.5f), .06f);
					if (Share > 0.f) SouvHealed += double(FMath::Min(FMath::Max(MaxPre - HealthPre, 0.f), MaxPre * Share));
				}
			}
			if (bWateringCan && TripCurios2::Went.FindRef("WateringCan") > C2Pre && HNow > HealthPre && T->Rank == RankPre)
			{
				const int32 N = T->Meta.Souvenir("WateringCan");
				const float Cap = MaxPre * .045f * FMath::Min(1.f + .5f * float(N - 1), 3.f);
				SouvHealed += double(FMath::Min(HNow - HealthPre, Cap));
			}
			if (bFortuneCookie && TripCurios2::Went.FindRef("FortuneCookie") > C2Pre && HNow > HealthPre)
			{
				const float LevelGain = T->Rank > RankPre ? MaxPre * TripSettings::LevelHeal : 0.f;
				const float Extra = (HNow - HealthPre) - LevelGain;
				if (Extra > 0.f) SouvHealed += double(Extra);
			}
			if (bCrystalBall && T->Arms()->Dealt.FindRef("CrystalBall") > CrystalDealtPre + .01f)
			{
				++CrystalHits;
			}
		}

		int32 CurioWent = 0, CurioBad = 0;
		if (!SouvName.IsNone() && TripCurios::Names().Contains(SouvName))
		{
			CurioWent = TripCurios::Went.FindRef(SouvName);
			Triggers = bCrystalBall ? CrystalHits : CurioWent;
		}
		else if (!SouvName.IsNone() && TripCurios2::Names().Contains(SouvName))
		{
			CurioWent = TripCurios2::Went.FindRef(SouvName);
			CurioBad = TripCurios2::Bad.FindRef(SouvName);
			Triggers = CurioWent;
		}

		double TotalDealt = 0.0;
		for (const auto& P : T->Arms()->Dealt) TotalDealt += double(P.Value);
		const double DirectDealt = SouvName.IsNone() ? 0.0 : double(T->Arms()->Dealt.FindRef(SouvName));
		const double RanksDealt = double(T->Arms()->Dealt.FindRef("Ranks"));
		const double NoneDealt = double(T->Arms()->Dealt.FindRef(NAME_None));
		const double BurnDealt = double(T->Arms()->Dealt.FindRef("Burning"));
		const double SelfHurt = SouvName.IsNone() ? 0.0 : double(T->News.CarBy.FindRef(SouvName.ToString()));
		const double Sec = FMath::Max(double(T->News.RoundSeconds), 0.1);
		const int32 FinalCopies = SouvName.IsNone() ? 0 : T->Meta.Souvenir(SouvName);

		std::printf(
			"{\"souvenir\":\"%s\",\"copies\":%d,\"finalCopies\":%d,\"seed\":%d,\"won\":%s,\"wrecked\":%s,\"seconds\":%.1f,\"level\":%d,\"kills\":%d,\"bosses\":%d,\"peak\":%d,\"totalDealt\":%.1f,\"directDealt\":%.1f,\"ranksDealt\":%.1f,\"noneDealt\":%.1f,\"burnDealt\":%.1f,\"triggers\":%d,\"curioWent\":%d,\"curioBad\":%d,\"healedTotal\":%.1f,\"souvHealed\":%.1f,\"lostTotal\":%.1f,\"selfHurt\":%.1f}\n",
			SouvStr.c_str(), Copies, FinalCopies, Seed,
			T->bWonTrip ? "true" : "false", T->IsOver() ? "true" : "false",
			Sec, T->Rank, T->News.Kills, T->BossCount, T->News.Peak,
			TotalDealt, DirectDealt, RanksDealt, NoneDealt, BurnDealt,
			Triggers, CurioWent, CurioBad,
			TotalHealed, SouvHealed, TotalLost, SelfHurt);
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

	// Default smoke test for `play tripmore .. souvenirs`: verify every souvenir in data/trip_cards.csv stacks cleanly and GoldenTicket grants its Rolls.
	FTripBook::Get().Forget();
	TArray<FName> All;
	for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Souvenir) All.Add(P.Name);
	Say(All.Num() >= 65, "found " + std::to_string(All.Num()) + " souvenirs in data/trip_cards.csv");

	ARoadTrip* T = Say.Open(7);
	if (!T) { Say(false, "a trip opens"); return; }

	const int32 RollsBefore = T->Meta.RollsLeft();
	T->Meta.Give(*T, "SpareKey", 1);
	const int32 AfterSpare = T->Meta.RollsLeft();
	T->Meta.Give(*T, "GoldenTicket", 3);
	const int32 AfterTicket = T->Meta.RollsLeft();
	Say(AfterSpare == RollsBefore + 2, "SpareKey adds 2 rolls (" + std::to_string(AfterSpare - RollsBefore) + ")");
	Say(AfterTicket == AfterSpare + 3, "GoldenTicket adds 1 roll per copy (" + std::to_string(AfterTicket - AfterSpare) + " for 3 copies)");

	// Verify SnowGlobe actually freezes nearby surfers (sets FrozenUntil so Water set +25% applies and surfers freeze instead of cheering).
	T->Meta.Souvenirs.Reset();
	T->Meta.Give(*T, "SnowGlobe", 1);
	T->Meta.Stunts.Globe = 0.05f;
	Say.Drive(T, 3.f); // let crowd spawn around the car
	T->Meta.Stunts.Globe = 0.01f;
	Say.Drive(T, 0.2f);
	int32 SnowNear = 0, SnowFrozen = 0;
	const double SnowNow = T->Crowd()->Clock();
	const FVector SnowAt = T->Car()->GetActorLocation();
	for (FSurfer* S : T->Crowd()->Gather(FVector2f(SnowAt.X, SnowAt.Y), 1650.f))
	{
		if (S->bDead || S->Info->bBoss) continue;
		++SnowNear;
		if (SnowNow < S->FrozenUntil) ++SnowFrozen;
	}
	Say(SnowNear > 0 && SnowFrozen > 0, "SnowGlobe sets FrozenUntil on nearby surfers (" + std::to_string(SnowFrozen) + "/" + std::to_string(SnowNear) + ")");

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
