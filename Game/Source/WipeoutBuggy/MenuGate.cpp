// -MenuTest=gate: drives to the gate of the race before and after a win. The sign has to come only after the win and only between waves, its key has to save the round and lead to the race,
// and no arrow at the screen's edge may lie on it.
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "InputCoreTypes.h"
#include "MapGate.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Profile.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundScreens.h"

void AMenuTest::FillGate()
{
	const TSharedRef<FVector> Home = MakeShared<FVector>(FVector::ZeroVector);
	const auto Gate = [this] { return UMapGate::Get(GetWorld()); };
	// From the side where the round started, rolling towards the gate. And back there, with nothing left of the last visit.
	const auto ToGate = [this, Home, Gate]
	{
		if (!Gate() || !Round->Car()) return;
		const FVector Way = (Gate()->Middle - *Home).GetSafeNormal2D();
		Round->Car()->PlaceAt(Gate()->Middle - Way * 1500., Way, 6.f);
	};
	// The same, but with the tank a little to the left behind the car. The arrow home then comes to the bottom, left of the car, where the sign's end is.
	const auto TankBehind = [this, Gate]
	{
		if (!Gate() || !Round->Car()) return;
		const FVector Tank(Round->Map().Tank.X, Round->Map().Tank.Y, Gate()->Middle.Z);
		const FVector Way = (Gate()->Middle - Tank).GetSafeNormal2D().RotateAngleAxis(-8., FVector::UpVector);
		Round->Car()->PlaceAt(Gate()->Middle - Way * 1500., Way, 6.f);
	};
	const auto Away = [this, Home, Gate] { if (Round->Car()) Round->Car()->PlaceAt(*Home, FVector::ForwardVector, 0.f); if (Gate()) Gate()->Left = 0.f; };
	const auto Race = [this] { return SMenuScreens::RaceAtGate(Round->MapName()); };
	const auto Plays = [this] { return !Menu->IsOpen() && Round->IsEndless(); };
	const auto IsShown = [Gate] { return Gate() && Gate()->Offers() && Gate()->Sign() >= 1.f; };
	const auto IsHidden = [Gate] { return Gate() && !Gate()->Offers() && Gate()->Sign() <= 0.f; };
	const auto Press1 = [this] { Press(SMenuScreens::RaceKey(false)); };
	Stops = {
		{ TEXT("start"), 1.5f, [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this, Home] { if (Round->Car()) *Home = Round->Car()->GetActorLocation(); return !Menu->IsOpen(); }, false },
		{ TEXT("before_the_win"), 2.f, ToGate, [this, IsHidden] { return !Menu->IsOpen() && IsHidden(); } },
		{ TEXT("won"), 25.f, [this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; }, false, true },
		{ TEXT("stay"), 25.f, [this, Away] { while (Me().NewDrivers().Num()) Me().Met(Me().NewDrivers()[0]); Menu->Stay(); Away(); }, [Plays, Gate] { return Plays() && Gate() && Gate()->IsOpen() && (!Gate()->Moves() || Gate()->Share >= 1.f); }, false, true },
		{ TEXT("sign"), 25.f, ToGate, [this, Plays, IsShown] { return Plays() && IsShown() && Menu->KeepsRound(); }, true, true },
		{ TEXT("switched_off"), 1.f, [this] { UMapGate::bOffers = false; Press(SMenuScreens::RaceKey(false)); }, [Plays, IsHidden] { return Plays() && IsHidden(); }, false },
		{ TEXT("in_a_wave"), 2.f, [this, ToGate, Press1] { UMapGate::bOffers = true; Round->StartWave(); ToGate(); Press1(); }, [this, Plays, IsHidden, Gate] { return Plays() && Round->GetPhase() == ERoundPhase::Fighting && Gate()->Left > 0.f && IsHidden(); } },
		{ TEXT("wave_over"), 25.f, [this, Away] { Round->SkipQueue(); Round->Crowd()->Clear(); Away(); }, [this, Plays, IsHidden] { return Plays() && Round->GetPhase() == ERoundPhase::Ready && IsHidden(); }, false, true },
		// With four stars asked for, one win on easy isn't enough. Where a race arrives, the map is open already, and so is its race.
		{ TEXT("locked"), 25.f, [ToGate] { UProfile::RaceStars = 4; ToGate(); }, [this, IsShown, Race] { return IsShown() && Menu->OfferRace().bOpen == Menu->WhyClosed(Race()).IsEmpty(); }, true, true },
		{ TEXT("locked_key"), .8f, [this, Press1] { if (!Menu->OfferRace().bOpen) Press1(); }, Plays, false },
		{ TEXT("key"), 2.5f, [this, ToGate, Press1] { UProfile::RaceStars = 0; ToGate(); Then(Press1); },
			[this, Race, Plays] { return Menu->WhyClosed(Race()).IsEmpty() ? Menu->IsOpen() && Menu->Racing == Race() && FRoundSave::Get().Has(Me()) : Plays(); }, false },
		// Somebody who was just earned is introduced first, and the race still comes after that.
		{ TEXT("driver_and_car"), 25.f, [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Menu->Current() == EMenu::Meet) Press(EKeys::Escape); },
			[this, Race, Plays] { return Menu->WhyClosed(Race()).IsEmpty() ? Menu->Current() == EMenu::Ride && Menu->Racing == Race() : Plays(); }, true, true },
		{ TEXT("round_goes_on"), 15.f, [this] { if (!Menu->IsOpen()) return; Menu->Open(EMenu::Title); Menu->Continue(); }, Plays, true, true },
		// A battered car gets an arrow home to the repairs. With the switch off it lies on the sign, as it did before.
		{ TEXT("arrow_as_before"), 8.f, [this, TankBehind]
			{
				UMapGate::bArrowsMakeRoom = false;
				for (int32 i = 0; i < 200 && Round->CarHealth() > Round->CarMax() * .25f; ++i) Round->HurtCar(Round->CarMax() * .02f);
				TankBehind();
			}, [IsShown] { return IsShown() && SRoundScreens::ArrowsOnSign > 0; }, true, true },
		{ TEXT("arrow_makes_room"), .6f, [] { UMapGate::bArrowsMakeRoom = true; }, [IsShown] { return IsShown() && SRoundScreens::ArrowsDrawn > 0 && !SRoundScreens::ArrowsOnSign; } } };
}
