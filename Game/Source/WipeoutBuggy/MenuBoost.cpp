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
