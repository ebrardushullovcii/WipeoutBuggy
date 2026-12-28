// -MenuTest=views: the driving camera from several distances, to choose between them by looking. Each car stands in front of a crowd with six big weapons on it,
// and every view is a picture of the same moment. The last one of each car looks behind.
//   -ViewCars=Buggy+MonsterTruck+StretchLimo   -Views=8.4:4.7+9.4:5.2+10.4:5.8 (metres for the buggy; the other cars keep their share)   -ViewLevel=5, 0 is a car without weapons
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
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
#include "SeeCar.h"

void AMenuTest::FillViews()
{
	FString Cars = TEXT("Buggy"), Views = TEXT("8.4:4.7+9.4:5.2+10.4:5.8");
	int32 Level = 5;
	FParse::Value(FCommandLine::Get(), TEXT("ViewCars="), Cars);
	FParse::Value(FCommandLine::Get(), TEXT("Views="), Views);
	FParse::Value(FCommandLine::Get(), TEXT("ViewLevel="), Level);
	TArray<FString> Each, Names;
	Cars.ParseIntoArray(Names, TEXT("+")); Views.ParseIntoArray(Each, TEXT("+"));
	// The way a player sees it when the crowd comes up the road, and with as many again behind the car.
	const auto Place = [this]
	{
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		RoundClock::SendHome(*Round->Crowd());
		Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(-F.X, -F.Y, 0));
		for (int32 i = 0; i < 60; ++i) Round->Crowd()->Spawn("Surfer", 0, From - 22.f - i / 6 * 2.f, (i % 6 - 2.5f) * 130.f, 30.f, 0.f);
		for (int32 i = 0; i < 24; ++i) Round->Crowd()->Spawn("Surfer", 0, From + 9.f + i / 4 * 2.5f, (i % 4 - 1.5f) * 160.f, 30.f, 0.f);
	};
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); }, nullptr, false } };
	for (const FString& Whose : Names)
	{
		const FName Car(*Whose);
		Stops.Add({ Whose + TEXT("_ready"), 1.6f, [this, Car, Level, Place]
		{
			if (Round->Car()->Model().Name != Car) Round->Car()->DriveThis(Car);
			Round->Arms()->Load.Clear();
			if (Level > 0) for (const FName W : { FName("SharkPack"), FName("BeachBall"), FName("RubberDuckArmy"), FName("LightningLink"), FName("CoconutMortar"), FName("BubbleBlower") }) Round->Arms()->Load.Give(W, Level);
			Round->Arms()->Refresh();
			Place();
		}, nullptr, false });
		for (const FString& One : Each)
		{
			FString Far, High;
			if (!One.Split(TEXT(":"), &Far, &High)) continue;
			Stops.Add({ Whose + TEXT("_") + Far.Replace(TEXT("."), TEXT("-")), .25f, [Far, High]
			{
				FDriveCamera::TestFar = FCString::Atof(*Far) / UBuggyTuning::Plain().CamDistance;
				FDriveCamera::TestHigh = FCString::Atof(*High) / UBuggyTuning::Plain().CamHeight;
			}, [this, Car] { return Round->Car()->Model().Name == Car; } });
		}
		Stops.Add({ Whose + TEXT("_behind"), .3f, [] { FDriveCamera::bHoldBehind = true; }, [this] { return Round->Car()->View.IsBehind(); } });
		Stops.Add({ Whose + TEXT("_over"), .1f, [] { FDriveCamera::bHoldBehind = false; FDriveCamera::TestFar = FDriveCamera::TestHigh = 1.f; }, [this] { return !Round->Car()->View.IsBehind(); }, false });
	}
}

/**
 * -MenuTest=crowded: a hundred surfers all around the car, with the rule that keeps the car in the picture and without it, and looking behind. -Around=100 -ViewCars=Buggy+Motorcycle+StretchLimo
 */
void AMenuTest::FillCrowded()
{
	FString Cars = TEXT("Buggy+Motorcycle");
	int32 Around = 100;
	FParse::Value(FCommandLine::Get(), TEXT("ViewCars="), Cars);
	FParse::Value(FCommandLine::Get(), TEXT("Around="), Around);
	TArray<FString> Each;
	Cars.ParseIntoArray(Each, TEXT("+"));
	const auto Place = [this, Around]
	{
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		RoundClock::SendHome(*Round->Crowd());
		Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(-F.X, -F.Y, 0));
		// Rows of ten across the road, from ten metres ahead of the car to nine behind it, with room for the car itself. Every second row holds up noodles.
		for (int32 i = 0, Row = 0; i < Around; ++Row)
		{
			const float Along = -10.f + Row * 19.f / FMath::Max(Around / 10 - 1, 1);
			for (int32 k = 0; k < 10 && i < Around; ++k, ++i)
			{
				const float Side = (k - 4.5f) * 105.f;
				if (FMath::Abs(Along) < 2.6f && FMath::Abs(Side) < 190.f) continue;
				Round->Crowd()->Spawn(Row % 2 ? "SurferNoodles" : "Surfer", 0, From + Along, Side, 30.f, 0.f);
			}
		}
	};
	const auto Shown = [this] { UE_LOG(LogTemp, Display, TEXT("MENU: %d surfers in the way, the camera has lifted by %.0f%%"), FSeeCar::Now, Round->Car()->View.LiftedForCrowd() * 100.f); };
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); }, nullptr, false } };
	for (const FString& Whose : Each)
	{
		const FName Car(*Whose);
		Stops.Append(TArray<FStop>{
			{ Whose + TEXT("_before"), 1.3f, [this, Car, Place] { if (Round->Car()->Model().Name != Car) Round->Car()->DriveThis(Car); Round->Arms()->Load.Clear(); Round->Arms()->Refresh(); FSeeCar::bOn = false; Place(); }, [] { return FSeeCar::Now == 0; } },
			{ Whose + TEXT("_after"), 1.3f, [Place] { FSeeCar::bOn = true; Place(); }, [Shown] { Shown(); return FSeeCar::Now > 0; } },
			{ Whose + TEXT("_behind"), .6f, [] { FDriveCamera::bHoldBehind = true; }, [Shown, this] { Shown(); return Round->Car()->View.IsBehind(); } },
			{ Whose + TEXT("_over"), .2f, [] { FDriveCamera::bHoldBehind = false; }, nullptr, false } });
	}
}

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
