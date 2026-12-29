// -MenuTest=arrows: the arrows at the edge of the screen for bosses and chests. Everything goes by the test's own clock, so a film with -benchmark -UseFixedTimeStep looks the same with
// the old arrows (F1, Signs, "Edge arrows follow the camera").
//   -Arrows=carrier+late+tower+look+chests+horizon+x+behind+far picks scenes. Without it all of them run.
#include "MenuTest.h"

#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "DriveCamera.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "LootField.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"

void AMenuTest::FillArrows()
{
	enum EScene { Wait, Carrier, Late, Behind, Tower, Look, Chests, Horizon, HoldX, Far };
	struct FShow { int32 Scene = 0; float T = 0.f; FVector Spot = FVector::ZeroVector, Way = FVector::ForwardVector; };
	const TSharedRef<FShow> Show = MakeShared<FShow>();
	const auto Ground = [this](const FVector& P) { return FVector(P.X, P.Y, Round->Crowd()->GroundHere(FVector2f(P.X, P.Y))); };
	const auto Stick = [this](float Right) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightX, IE_Axis, Right, 1)); };
	const auto Hold = [this, Show, Ground, Stick]
	{
		Show->T += GetWorld()->GetDeltaSeconds();
		const float T = Show->T; const int32 Scene = Show->Scene;
		ABuggyPawn* Car = Round->Car();
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
		if (Scene == Chests) Car->AutoInput.Throttle = .8f;
		const bool bLookAround = Scene == Horizon || Scene == Tower || Scene == Carrier;
		Stick(Scene == Look ? .75f : bLookAround && T > 1.5f ? (T < 4.f ? .6f : -.6f) : 0.f);
		const FVector Side(-Show->Way.Y, Show->Way.X, 0.);
		for (const int32 i : Round->Crowd()->BossIndices())
		{
			if (!Round->Crowd()->Surfers.IsValidIndex(i)) continue;
			FSurfer& S = Round->Crowd()->Surfers[i];
			const bool bVan = S.Info->Name == "SurfVan";
			FVector At = Show->Spot + Show->Way * 40000.;
			if (Scene == Wait || Scene == Look) At = bVan ? Show->Spot - Show->Way * 300. + Side * 1150. : Show->Spot + Show->Way * 12500. + Side * 1500.;
			else if (Scene == HoldX && bVan) At = Show->Spot - Show->Way * 2800.;
			// Right behind, a little to and fro like somebody who walks there, and from the fifth second on really from one side to the other
			else if (Scene == Behind && bVan) At = Show->Spot - Show->Way * 4500. + Side * ((T < 5.f ? 220. : 1800.) * FMath::Sin(T * (T < 5.f ? 2.4f : 1.4f)));
			// From far away towards the car, first behind the signs at the top and then beside them
			else if (Scene == Far && bVan) { const double Away = FMath::Max(16000. - 1500. * T, 3500.); At = Show->Spot + Show->Way * Away + Side * (Away * FMath::Clamp((T - 2.) * .2, 0., .42)); }
			S.Pos = S.Was = Ground(At); S.Yaw = float(Side.Rotation().Yaw);
		}
	};
	const auto Place = [this, Show, Ground](int32 Scene)
	{
		Show->Scene = Scene; Show->T = 0.f;
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		Show->Spot = FVector(P.X, P.Y, 0.); Show->Way = FVector(-F.X, -F.Y, 0.);
		ALootField* Loot = Round->Loot();
		Loot->Clear();
		const FVector Side(-Show->Way.Y, Show->Way.X, 0.);
		if (Scene == Horizon)
		{
			// The highest place a chest can be, seen from 90 m
			FVector High(0, 0, -1e9);
			for (const FTransform& At : Loot->AllPlaces()) if (At.GetLocation().Z > High.Z) High = At.GetLocation();
			Show->Way = ((High - Show->Spot) * FVector(1, 1, 0)).GetSafeNormal();
			Show->Spot = High * FVector(1, 1, 0) - Show->Way * 9000.;
			Loot->Drop(High, true);
		}
		if (Scene == Chests) { Loot->Drop(Ground(Show->Spot + Show->Way * 3000. + Side * 1500.), false); Loot->Drop(Ground(Show->Spot + Show->Way * 3300. - Side * 1500.), false); }
		// One behind and to the side that runs out while the arrow points to it
		if (Scene == Late) Loot->Drop(Ground(Show->Spot - Show->Way * 1800. + Side * 1500.), false, 7.f);
		if (Scene == Carrier) Round->Crowd()->Spawn("SurferKitchen", 0, From - 22.f, 0.f, 30.f, 0.f).bChestCarrier = true;
		if (Scene == Tower)
		{
			// A chest right behind a tower
			if (!Round->TowerAt(0)) Round->Build(0, "WaterCannon");
			if (const ATowerActor* T = Round->TowerAt(0))
			{
				const FVector To = T->GetActorLocation() * FVector(1, 1, 0);
				Show->Way = ((To - Show->Spot) * FVector(1, 1, 0)).GetSafeNormal(); Show->Spot = To - Show->Way * 2200.;
				Loot->Drop(Ground(To + Show->Way * 1100.), false);
			}
		}
		Round->Car()->PlaceAt(Ground(Show->Spot) + FVector(0, 0, 90), Show->Way);
	};
	const auto Send = [this](const FKey& K, bool bDown) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
	FString Asked;
	FParse::Value(FCommandLine::Get(), TEXT("Arrows="), Asked);
	TArray<FString> Only;
	Asked.ParseIntoArray(Only, TEXT("+"));
	const auto Shots = [this, Place, Only](const TCHAR* What, int32 Scene, int32 Pictures, TFunction<bool()> Check = nullptr)
	{
		if (Only.Num() && !Only.Contains(What)) return false;
		for (int32 i = 1; i <= Pictures; ++i) Stops.Add({ FString::Printf(TEXT("%s_%d"), What, i), i == 1 ? 1.5f : 1.f, i == 1 ? TFunction<void()>([Place, Scene] { Place(Scene); }) : TFunction<void()>(), i == 1 ? Check : TFunction<bool()>() });
		return true;
	};
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this, Hold] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); RoundClock::SendHome(*Round->Crowd()); Always = Hold; }, nullptr, false } };
	// Without a boss first
	Shots(TEXT("carrier"), Carrier, 7);
	Shots(TEXT("late"), Late, 9, [this] { return Round->Loot()->Chests().Num() == 1; });
	Shots(TEXT("tower"), Tower, 7, [this] { return Round->TowerAt(0) != nullptr; });
	Stops.Add({ TEXT("bosses"), 8.f, [this, Place]
	{
		Place(Wait);
		RoundClock::SendHome(*Round->Crowd());
		const float From = Round->Map().Roads[0].Length() * .55f;
		for (const TCHAR* Who : { TEXT("SurfVan"), TEXT("BoardGiant") }) Round->Crowd()->Spawn(Who, 0, From + 8.f, 0.f, 30.f, 0.f);
	}, [this] { return Round->Crowd()->BossIndices().Num() == 2; } });
	Shots(TEXT("look"), Look, 12);
	Shots(TEXT("chests"), Chests, 6, [this] { return Round->Loot()->Chests().Num() == 2; });
	Shots(TEXT("horizon"), Horizon, 6);
	if (Shots(TEXT("x"), HoldX, 1)) for (int32 i = 1; i <= 2; ++i)
	{
		Stops.Add({ FString::Printf(TEXT("x_held_%d"), i), 1.2f, [Send] { Send(EKeys::X, true); }, [this] { return Round->Car()->View.IsBehind(); } });
		Stops.Add({ FString::Printf(TEXT("x_let_go_%d"), i), 1.2f, [Send] { Send(EKeys::X, false); }, [this] { return !Round->Car()->View.IsBehind(); } });
	}
	Shots(TEXT("behind"), Behind, 12);
	Shots(TEXT("far"), Far, 9);
}
