// -MenuTest=views: the driving camera from several distances, to choose between them by looking. Each car stands in front of a crowd with six big weapons on it,
// and every view is a picture of the same moment. The last one of each car looks behind.
//   -ViewCars=Buggy+MonsterTruck+StretchLimo   -Views=8.4:4.7+9.4:5.2+10.4:5.8 (metres for the buggy; the other cars keep their share)   -ViewLevel=5, 0 is a car without weapons
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Crowd.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"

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
