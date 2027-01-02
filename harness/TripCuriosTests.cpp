// The 20 visible-moment souvenirs in TripCurios.cpp: table & set links, challenges, every moment firing, stacking, and TripSave survival.
// play tripmore <repo> curios
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "RoadTrip.h"
#include "TripCurios.h"
#include "TripLadders.h"
#include "TripSave.h"
#include "TripSets.h"
#include <cstdio>

static FTripMore Curios("curios", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	const TArray<FName>& All = TripCurios::Names();
	Say(All.Num() == 20, "there are 20 new souvenirs");

	// 1. Every souvenir is in data/trip_cards.csv, belongs to a set, and starts locked behind a challenge.
	bool bTablesOk = true;
	for (const FName N : All)
	{
		const FTripPart* P = TripCards::Find(N);
		FTripGoal How;
		const bool bPart = P && P->Kind == ETripCard::Souvenir && !P->Title.IsEmpty() && !P->What.IsEmpty();
		const bool bSet = FTripSets::Of(N).Num() > 0;
		const bool bLocked = !Book.IsOpen("Card", N) && Book.HowToOpen("Card", N, How) && !How.What.IsEmpty();
		if (!bPart || !bSet || !bLocked)
		{
			bTablesOk = false;
			std::printf("      bad curio %s: part=%d set=%d locked=%d\n", Str(N.ToString()).c_str(), bPart, bSet, bLocked);
		}
	}
	Say(bTablesOk, "all 20 are in trip_cards.csv, in trip_sets.csv, and locked behind a challenge");

	// 2. Every souvenir fires visibly in play and produces a measurable effect.
	Book.OpenAll();
	ARoadTrip* T = Say.Open(11);
	if (!T) { Say(false, "a trip opens"); return; }
	Say.Drive(T, 0.5f);
	for (const FName N : All) T->Meta.Give(*T, N, 1);

	// Sets integration: giving all 20 souvenirs raises set counts across all 8 sets.
	T->Meta.Sets.Recount(*T, T->Meta);
	bool bSetsMoved = true;
	for (const FTripSet& S : FTripSets::All()) bSetsMoved &= T->Meta.Sets.Has(S.Name) >= 2;
	Say(bSetsMoved, "all 8 sets gain members from the 20 new souvenirs");

	// Put surfers nearby and drive through every maneuver.
	const auto SpawnCrowd = [&](int32 Count)
	{
		for (int32 k = 0; k < Count; ++k)
		{
			const float Ang = k * UE_TWO_PI / float(FMath::Max(Count, 1));
			const float Dist = 4.f + float(k % 7) * 1.8f;
			T->Send("Surfer", T->Ahead(Dist * FMath::Cos(Ang), Dist * FMath::Sin(Ang)), 30.f);
		}
	};
	SpawnCrowd(40);
	T->DropXp(T->Car()->GetActorLocation() + FVector(900., 0., 50.), 10.f);
	T->HurtCar(T->CarMax() * .35f);
	const float HpBeforePicnic = T->CarHealth();
	bool bSawSlow = false, bSawTurbo = false;

	for (int32 i = 0; i < 24 * 60; ++i)
	{
		if (T->IsPicking()) T->Choose(0);
		if (i % 120 == 0) SpawnCrowd(18);
		FTripMoves M;
		M.At = T->Car()->GetActorLocation();
		M.C = FVector2f(M.At.X, M.At.Y);
		M.Way = FVector2f(1.f, 0.f);
		// Alternate: parked beside a sight (first 3s), then fast driving, braking, boosting, drifting, jumping, flipping, doughnuts.
		if (i < 180)
		{
			T->StopHeld = 1.f;
			M.Speed = 0.5f; M.Pace = 0.03f;
		}
		else
		{
			T->StopHeld = 0.f;
			M.Speed = (i % 360 < 260) ? 16.f : 1.f;
			M.Pace = M.Speed / 16.f;
		}
		M.bBoost = (i >= 240 && i < 280);
		TripCurios::bPretendBrake = (i == 320);
		M.Shaves = (i % 12 == 0) ? 1 : 0;
		M.Stars = (i % 10 == 0) ? 2 : 0;
		M.Kills = (i % 8 == 0) ? 3 : 0;
		M.Rams = (i >= 400 && i < 420 && i % 2 == 0) ? 1 : 0;
		M.Circles = (i == 460) ? 1 : 0;
		M.Levels = (i == 500) ? 1 : 0;
		M.Hurt = (i == 540) ? .05f : 0.f;
		M.Drift = (i == 580) ? 1.1f : 0.f;
		M.bAir = (i >= 620 && i < 690);
		if (i == 690) { M.bLanded = M.bClean = true; M.Air = 1.0f; M.Flips = 1; }

		// If CrystalBall omen appeared, drive into it on the next tick.
		if (i == 1100)
		{
			FJsonObject Peek;
			TheTripCurios().Keep(Peek);
			double Ox = 0., Oy = 0., Ol = 0.;
			if (Peek.TryGetNumberField(TEXT("curioOmenLeft"), Ol) && Ol > 0. && Peek.TryGetNumberField(TEXT("curioOmenX"), Ox) && Peek.TryGetNumberField(TEXT("curioOmenY"), Oy))
			{
				M.C = FVector2f(float(Ox), float(Oy));
				M.At = FVector(Ox, Oy, T->FloorAt(M.C) + 40.f);
			}
		}

		PretendTripMoves = &M;
		Say.World->Step(1.f / 60.f);
		PretendTripMoves = nullptr;
		TripCurios::bPretendBrake = false;

		if (T->Moment.SlowLeft > 0.f) bSawSlow = true;
		if (T->Meta.Sum("FireRate") > 0.2f) bSawTurbo = true;
		if (i == 179) Say(T->CarHealth() > HpBeforePicnic + 1.f, "PicnicBox heals while standing beside a sight");
		if (i >= 180) T->HealCar(T->CarMax());
	}
	// Also test BossDown for Pinata.
	TheTripCurios().BossDown(*T, "SurfVan");

	int32 Fired = 0;
	for (const FName N : All)
	{
		const int32 Times = TripCurios::Went.FindRef(N);
		if (Times > 0) ++Fired;
		else std::printf("      did not fire: %s\n", Str(N.ToString()).c_str());
	}
	Say(Fired == All.Num(), "all 20 souvenirs fire in play (" + std::to_string(Fired) + " of 20)");
	Say(bSawSlow, "DashCam triggers a slow second");
	Say(bSawTurbo, "NitroSticker afterburner boosts FireRate");

	// 3. Stacking: giving a 2nd and 3rd copy of NitroSticker scales FireRate sensibly and stays capped.
	FJsonObject StateForStack;
	StateForStack.SetNumberField(TEXT("curioTurbo"), 2.5);
	TheTripCurios().Resume(*T, StateForStack);
	T->Meta.Refresh(*T);
	const float OneTurbo = T->Meta.Sum("FireRate");
	T->Meta.Give(*T, "NitroSticker", 1);
	T->Meta.Refresh(*T);
	const float TwoTurbo = T->Meta.Sum("FireRate");
	T->Meta.Give(*T, "NitroSticker", 1);
	T->Meta.Refresh(*T);
	const float ThreeTurbo = T->Meta.Sum("FireRate");
	Say(OneTurbo >= .24f && TwoTurbo > OneTurbo && ThreeTurbo > TwoTurbo && ThreeTurbo <= .65f, "stacking scales sensibly and stays capped");

	// 4. Save and resume: lasting curio state survives leaving and continuing a trip via FTripSave.
	FJsonObject Saved;
	Saved.SetNumberField(TEXT("curioShaves"), 3);
	Saved.SetNumberField(TEXT("curioStars"), 17);
	Saved.SetNumberField(TEXT("curioKills"), 29);
	Saved.SetNumberField(TEXT("curioPinata"), 95);
	Saved.SetNumberField(TEXT("curioTurbo"), 2.25);
	Saved.SetNumberField(TEXT("curioOmenX"), 1200.);
	Saved.SetNumberField(TEXT("curioOmenY"), -800.);
	Saved.SetNumberField(TEXT("curioOmenLeft"), 3.5);
	TheTripCurios().Resume(*T, Saved);
	FTripSave::Forget();
	Say(FTripSave::Keep(*T) && FTripSave::Has(), "trip with active curio state saves cleanly");
	FTripSave::GoOnNext();
	ARoadTrip* R = Say.Open(12);
	FJsonObject Out;
	TheTripCurios().Keep(Out);
	double Shaves = 0., Stars = 0., Kills = 0., Turbo = 0., OmenL = 0., OmenX = 0.;
	const bool bKept = R != nullptr
		&& Out.TryGetNumberField(TEXT("curioShaves"), Shaves) && int32(Shaves) == 3
		&& Out.TryGetNumberField(TEXT("curioStars"), Stars) && int32(Stars) == 17
		&& Out.TryGetNumberField(TEXT("curioKills"), Kills) && int32(Kills) == 29
		&& Out.TryGetNumberField(TEXT("curioTurbo"), Turbo) && FMath::IsNearlyEqual(float(Turbo), 2.25f, .01f)
		&& Out.TryGetNumberField(TEXT("curioOmenLeft"), OmenL) && FMath::IsNearlyEqual(float(OmenL), 3.5f, .01f)
		&& Out.TryGetNumberField(TEXT("curioOmenX"), OmenX) && FMath::IsNearlyEqual(float(OmenX), 1200.f, 1.f);
	Say(bKept, "lasting curio state survives leaving and continuing a trip");
	FTripSave::Forget();

	// 5. Leave resets everything cleanly so nothing leaks to the next trip or normal round.
	TheTripCurios().Leave();
	FJsonObject Empty;
	TheTripCurios().Keep(Empty);
	Say(Empty.Values.Num() == 0 && TripCurios::Went.Num() == 0, "Leave clears all curio state cleanly");
});
