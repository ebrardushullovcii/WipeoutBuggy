// -MenuTest=fire -FireTrails: the burning line behind the car, which the usual camera leaves behind it. So it looks back. With short taps from a standstill, at full boost, in a hard turn, over a jump and as a giant.
//   -FireLevel=2 is the weapon's level.
#include "MenuTest.h"

#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "DriveCamera.h"
#include "Loadout.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"

void AMenuTest::FillTrail()
{
	struct FRide { const TCHAR* What; const TCHAR* Car; float Steer, Speed, Big, Boost; };
	static const FRide Rides[] = { { TEXT("taps"), TEXT("Motorcycle"), 0.f, 0.f, 1.f, .5f }, { TEXT("full"), TEXT("Motorcycle"), 0.f, 18.f, 1.f, 9.f }, { TEXT("turn"), TEXT("Motorcycle"), 1.f, 14.f, 1.f, 9.f },
		{ TEXT("buggy"), TEXT("Buggy"), 0.f, 18.f, 1.f, 9.f }, { TEXT("giant"), TEXT("Buggy"), .5f, 16.f, 1.8f, 9.f } };
	int32 Level = 2;
	FParse::Value(FCommandLine::Get(), TEXT("FireLevel="), Level);
	const TSharedRef<int32> Now = MakeShared<int32>(0);
	const TSharedRef<float> Clock = MakeShared<float>(0.f);
	const auto Drive = [this, Now, Clock]
	{
		*Clock += GetWorld()->GetDeltaSeconds();
		const FRide& R = Rides[*Now];
		ABuggyPawn* Car = Round->Car();
		Car->AddBoost(1.f);
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
		// From a standstill with short taps, half a second each
		const bool bPush = R.Boost > 1.f || FMath::Fmod(*Clock, 1.f) < .5f;
		Car->AutoInput.Steer = R.Steer; Car->AutoInput.Throttle = R.Boost > 1.f ? 1.f : 0.f; Car->AutoInput.bBoost = bPush;
	};
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this, Drive] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); RoundClock::SendHome(*Round->Crowd()); Always = Drive; }, nullptr, false } };
	for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Rides)); ++i)
	{
		const FString What = Rides[i].What;
		Stops.Add({ What + TEXT("_starts"), .2f, [this, Now, Clock, i, Level]
		{
			*Now = i; *Clock = 0.f;
			const FRide& Ride = Rides[i];
			ABuggyPawn* Car = Round->Car();
			if (Car->Model().Name != FName(Ride.Car)) Car->DriveThis(FName(Ride.Car));
			Car->SetSize(Ride.Big);
			Round->Arms()->Load.Clear(); Round->Arms()->Start("FireTrail"); Round->Arms()->Load.Give("FireTrail", Level); Round->Arms()->Refresh();
			const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .35f;
			const FVector2f P = R.At(From), F = R.Forward(From);
			Car->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 60.f), FVector(F.X, F.Y, 0), Ride.Speed);
			FDriveCamera::bHoldBehind = true;
		}, nullptr, false });
		for (int32 k = 1; k <= 3; ++k) Stops.Add({ What + FString::Printf(TEXT("_%d"), k), .8f, nullptr, nullptr });
		// And from the usual camera, turned round by the car's own turn
		Stops.Add({ What + TEXT("_ahead"), .5f, [] { FDriveCamera::bHoldBehind = false; }, nullptr });
	}
}
