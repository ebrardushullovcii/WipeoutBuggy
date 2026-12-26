// -MenuTest=gate: drives to the gate of the race before and after a win. The sign has to come only after the win and only between waves, and its key has to save the round and lead to the race.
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

void AMenuTest::FillGate()
{
	const TSharedRef<FVector> Home = MakeShared<FVector>(FVector::ZeroVector);
	const auto Gate = [this] { return UMapGate::Get(GetWorld()); };
	// From the side where the round started, rolling towards the gate. And back there, with nothing left of the last visit.
	const auto Drive = [this, Home, Gate]
	{
		if (!Gate() || !Round->Car()) return;
		const FVector Way = (Gate()->Middle - *Home).GetSafeNormal2D();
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
		{ TEXT("before_the_win"), 2.f, Drive, [this, IsHidden] { return !Menu->IsOpen() && IsHidden(); } },
		{ TEXT("won"), 25.f, [this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; }, false, true },
		{ TEXT("stay"), 25.f, [this, Away] { while (Me().NewDrivers().Num()) Me().Met(Me().NewDrivers()[0]); Menu->Stay(); Away(); }, [Plays, Gate] { return Plays() && Gate() && Gate()->IsOpen() && (!Gate()->Moves() || Gate()->Share >= 1.f); }, false, true },
		{ TEXT("sign"), 25.f, Drive, [this, Plays, IsShown] { return Plays() && IsShown() && Menu->KeepsRound(); }, true, true },
		{ TEXT("switched_off"), 1.f, [this] { UMapGate::bOffers = false; Press(SMenuScreens::RaceKey(false)); }, [Plays, IsHidden] { return Plays() && IsHidden(); }, false },
		{ TEXT("in_a_wave"), 2.f, [this, Drive, Press1] { UMapGate::bOffers = true; Round->StartWave(); Drive(); Press1(); }, [this, Plays, IsHidden, Gate] { return Plays() && Round->GetPhase() == ERoundPhase::Fighting && Gate()->Left > 0.f && IsHidden(); } },
		{ TEXT("wave_over"), 25.f, [this, Away] { Round->SkipQueue(); Round->Crowd()->Clear(); Away(); }, [this, Plays, IsHidden] { return Plays() && Round->GetPhase() == ERoundPhase::Ready && IsHidden(); }, false, true },
		// With four stars asked for, one win on easy isn't enough. Where a race arrives, the map is open already, and so is its race.
		{ TEXT("locked"), 25.f, [Drive] { UProfile::RaceStars = 4; Drive(); }, [this, IsShown, Race] { return IsShown() && Menu->OfferRace().bOpen == Menu->WhyClosed(Race()).IsEmpty(); }, true, true },
		{ TEXT("locked_key"), .8f, [this, Press1] { if (!Menu->OfferRace().bOpen) Press1(); }, Plays, false },
		{ TEXT("key"), 2.5f, [this, Drive, Press1] { UProfile::RaceStars = 0; Drive(); Then(Press1); },
			[this, Race, Plays] { return Menu->WhyClosed(Race()).IsEmpty() ? Menu->Current() == EMenu::Ride && Menu->Racing == Race() && FRoundSave::Get().Has(Me()) : Plays(); } },
		{ TEXT("round_goes_on"), 15.f, [this] { if (!Menu->IsOpen()) return; Menu->Open(EMenu::Title); Menu->Continue(); }, Plays, true, true } };
}
