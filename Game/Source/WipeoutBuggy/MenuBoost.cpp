// The start of a boost, as a film: what decides is how it moves.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarStart.h"
#include "Crowd.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"

/**
 * -MenuTest=boost: the start of a boost on the flat road, through a crowd and in a jump, about three seconds each. With -MenuVideo it's a film.
 * -ViewCars=Buggy+Motorcycle, -BoostEngine=10 for a full garage, -BoostSize=1.8 for Giant mode.
 */
void AMenuTest::FillBoost()
{
	FString Cars = TEXT("Buggy");
	float Big = 1.f;
	FParse::Value(FCommandLine::Get(), TEXT("ViewCars="), Cars);
	FParse::Value(FCommandLine::Get(), TEXT("BoostSize="), Big);
	FParse::Value(FCommandLine::Get(), TEXT("BoostEngine="), FCarStart::Try);
	TArray<FString> Each;
	Cars.ParseIntoArray(Each, TEXT("+"));
	const TSharedRef<bool> Pressed = MakeShared<bool>(false);
	const auto Drive = [this, Pressed]
	{
		ABuggyPawn* Car = Round->Car();
		const FRoad& R = Round->Map().Roads[0];
		const FVector2f Here(Car->GetActorLocation().X, Car->GetActorLocation().Y), To = R.At(FMath::Min(R.Closest(Here) + 16.f, R.Length())) - Here;
		const float Off = FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
		const bool bAir = Car->GetState().GroundedWheels == 0;
		Car->AutoInput.Throttle = bAir ? 0.f : 1.f; Car->AutoInput.Steer = bAir ? 0.f : FMath::Clamp(Off / 25.f, -1.f, 1.f); Car->AutoInput.bBoost = *Pressed;
	};
	const auto Place = [this, Pressed](float Share, float Speed)
	{
		*Pressed = false;
		RoundClock::SendHome(*Round->Crowd());
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * Share;
		const FVector2f P = R.At(From), F = R.Forward(From);
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 60.f), FVector(F.X, F.Y, 0), Speed);
		Round->Car()->AddBoost(-1.f); Round->Car()->AddBoost(1.f);
		return From;
	};
	const auto Burns = [this] { return Round->Car()->GetState().bBoosting; };
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this, Drive] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); Always = Drive; }, nullptr, false } };
	for (const FString& Whose : Each)
	{
		const FName Car(*Whose);
		Stops.Add({ Whose + TEXT("_flat"), .8f, [this, Car, Place, Big] { if (Round->Car()->Model().Name != Car) Round->Car()->DriveThis(Car); Round->TakeCar(); Round->Car()->SetSize(Big); Place(.35f, 12.f); }, nullptr });
		const auto Boosts = [&](const TCHAR* Where, bool bMust)
		{
			for (int32 i = 1; i <= 6; ++i) Stops.Add({ Whose + Where + FString::Printf(TEXT("_%d"), i), i < 3 ? .2f : .45f, i == 1 ? TFunction<void()>([Pressed] { *Pressed = true; }) : TFunction<void()>(), i == 2 && bMust ? TFunction<bool()>(Burns) : TFunction<bool()>() });
		};
		Boosts(TEXT("_flat_boost"), true);
		Stops.Add({ Whose + TEXT("_crowd"), .8f, [this, Place]
		{
			const float From = Place(.35f, 12.f);
			for (int32 i = 0; i < 90; ++i) Round->Crowd()->Spawn(i % 3 ? "Surfer" : "SurferNoodles", 0, From + 14.f + i / 9 * 3.f, (i % 9 - 4) * 110.f, 30.f, 0.f);
		}, nullptr });
		Boosts(TEXT("_crowd_boost"), true);
		Stops.Add({ Whose + TEXT("_jump"), .4f, [this, Place] { Place(.35f, 14.f); Round->Car()->Toss(Round->Car()->GetActorForwardVector().GetSafeNormal2D() * 1400. + FVector(0, 0, 900)); }, nullptr });
		Boosts(TEXT("_jump_boost"), true);
	}
}

/**
 * -MenuTest=fire: does everything that comes out of the car stay on it? Hard left, hard right, a slalom, a wheelie and a jump, always with boost, and once from close by.
 * -ViewCars=Motorcycle+SwanBoat, or -ViewCars=all for every vehicle. With -MenuVideo it's a film. The numbers are checked in the harness, fire_stays_on_the_drawn_car.
 */
void AMenuTest::FillFire()
{
	if (FParse::Param(FCommandLine::Get(), TEXT("FireTrails"))) { FillTrail(); return; }
	FString Cars = TEXT("Motorcycle");
	float Big = 1.f;
	FParse::Value(FCommandLine::Get(), TEXT("ViewCars="), Cars);
	FParse::Value(FCommandLine::Get(), TEXT("BoostSize="), Big);
	TArray<FName> Each;
	if (Cars == TEXT("all")) { Each = FCarModel::Ready(); Each.AddUnique("ShoppingCart"); }
	else { TArray<FString> Names; Cars.ParseIntoArray(Names, TEXT("+")); for (const FString& N : Names) Each.Add(FName(*N)); }
	const TSharedRef<int32> Scene = MakeShared<int32>(0);
	const TSharedRef<float> Clock = MakeShared<float>(0.f);
	const auto Drive = [this, Scene, Clock]
	{
		ABuggyPawn* Car = Round->Car();
		*Clock += GetWorld()->GetDeltaSeconds();
		Car->AddBoost(1.f);
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
		Car->AutoInput.Throttle = *Scene == 4 ? 0.f : 1.f; Car->AutoInput.bBoost = *Scene != 5 || *Clock > 1.8f; // after a rest it kicks again, and that starts blue
		Car->AutoInput.Steer = *Scene == 0 ? -1.f : *Scene == 1 ? 1.f : *Scene == 2 ? (FMath::Fmod(*Clock, 1.4f) < .7f ? 1.f : -1.f) : *Scene == 4 ? .5f : 0.f;
	};
	const auto Place = [this, Scene, Clock](int32 Which)
	{
		*Scene = Which; *Clock = 0.f;
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .35f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 60.f), FVector(F.X, F.Y, 0), 12.f);
		Round->Car()->SetStunt(Which == 3 ? 45.f : 0.f, 0.f);
		if (Which == 4) Round->Car()->Toss(FVector(F.X, F.Y, 0) * 1400. + FVector(0, 0, 1000));
	};
	const auto Stays = [this]
	{
		const ABuggyPawn* Car = Round->Car();
		const FCarModel& M = Car->Model();
		double Off = 0.;
		const FTransform Pipes = Car->Drawn(M.ExhaustPart);
		for (int32 k = 0; k < M.JetCount(); ++k)
		{
			if (!Car->LastJet(k).bBurns) return false;
			Off = FMath::Max(Off, FVector::Dist(Pipes.TransformPosition(M.PipeAt(k)), Car->LastJet(k).At));
		}
		UE_LOG(LogTemp, Display, TEXT("MENU: %s leans %.0f degrees, its jets are %.1f cm off"), *M.Name.ToString(), FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Car->Drawn().GetUnitAxis(EAxis::Z) | Car->GetActorUpVector(), -1., 1.))), Off);
		return Off < 5.;
	};
	static const TCHAR* const Names[] = { TEXT("left"), TEXT("right"), TEXT("slalom"), TEXT("wheelie"), TEXT("jump") };
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this, Drive] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); RoundClock::SendHome(*Round->Crowd()); Always = Drive; }, nullptr, false } };
	for (const FName Car : Each)
	{
		const FString Whose = Car.ToString();
		Stops.Add({ Whose, .3f, [this, Car, Big] { if (Round->Car()->Model().Name != Car) Round->Car()->DriveThis(Car); Round->Car()->SetSize(Big); FDriveCamera::TestFar = FDriveCamera::TestHigh = 1.f; }, nullptr, false });
		for (int32 i = 0; i < 5; ++i)
		{
			Stops.Add({ Whose + TEXT("_") + Names[i], .9f, [Place, i] { Place(i); }, Stays });
			Stops.Add({ Whose + TEXT("_") + Names[i] + TEXT("_2"), .5f, nullptr, Stays });
		}
		Stops.Add({ Whose + TEXT("_blue_start"), 2.05f, [Place] { FDriveCamera::TestFar = FDriveCamera::TestHigh = .7f; Place(5); }, Stays });
		// From close by, where a few centimeters show.
		for (int32 i = 0; i < 2; ++i) Stops.Add({ Whose + (i ? TEXT("_close_right") : TEXT("_close_left")), .9f, [Place, i] { FDriveCamera::TestFar = FDriveCamera::TestHigh = .45f; Place(i); }, Stays });
		// The Fire Trail burns where the rear tires touch the ground, also in a turn and in a wheelie.
		for (int32 i = 0; i < 2; ++i) Stops.Add({ Whose + (i ? TEXT("_trail_wheelie") : TEXT("_trail_left")), 1.2f, [this, Place, i]
		{
			FLoadout& L = Round->Arms()->Load;
			L.Clear(); L.Give("FireTrail", 2); Round->Arms()->Refresh();
			FDriveCamera::TestFar = FDriveCamera::TestHigh = .6f; Place(i * 3);
		}, Stays });
		Stops.Add({ Whose + TEXT("_done"), .2f, [this] { Round->Arms()->Load.Clear(); Round->Arms()->Refresh(); }, nullptr, false });
	}
}
