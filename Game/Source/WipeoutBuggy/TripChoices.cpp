#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "TripSettings.h"

int32 ARoadTrip::Need() const
{
	// Four picks in the first minute, then about two a minute while the crowd and what it pays keep growing.
	const float Cost = Rank <= 4 ? 18.f + (Rank - 1) * 24.f : 120.f * FMath::Pow(1.2f, float(Rank - 5));
	return FMath::Max(1, FMath::RoundToInt(Cost / TripSettings::XpRate));
}

void ARoadTrip::GiveLevel() { Xp = FMath::Max(Xp, Need()); }

void ARoadTrip::OfferLevel()
{
	Xp -= Need(); ++Rank;
	if (FirstPick < 0.f) FirstPick = News.RoundSeconds;
	bLevelPick = true;
	HealCar(MaxHealth * .1f); // a level is also a breather
	SelectedCard = 0;
	Chests->Open();
	ArrangeCards();
}

void ARoadTrip::ArrangeCards()
{
	if (Chests->Signs.IsEmpty()) return;
	const FLoadout& Load = Weapons->Load;
	TArray<FOffer>& Cards = Chests->Signs;
	const TArray<FOffer> CanTake = Load.Possible();
	// Rebuild the held card from today's levels. It may already have evolved or merged.
	auto Deal = [&](FName Name, int32 Slot)
	{
		if (Name.IsNone() || !Cards.IsValidIndex(Slot)) return false;
		const int32 At = Cards.IndexOfByPredicate([Name](const FOffer& O) { return O.Name == Name; });
		if (At != INDEX_NONE) { Cards.Swap(At, Slot); return true; }
		const FOffer* Found = CanTake.FindByPredicate([Name](const FOffer& O) { return O.Name == Name; });
		if (!Found) return false;
		FOffer& O = Cards[Slot];
		O = *Found;
		O.To = O.From + 1;
		Load.Describe(O);
		return true;
	};
	if (bLevelPick && Rank <= 5)
	{
		static const FName Early[] = { "SpeedIsPower", "ShowOff", "GiantMode", "AirTime" };
		Deal(Early[Rank - 2], 0);
	}
	if (!Pocket.IsNone())
	{
		Deal(Pocket, Cards.Num() - 1);
		Pocket = NAME_None;
	}
	Chests->PreloadSigns();
}

void ARoadTrip::Choose(int32 Index)
{
	if (!Chests->IsPicking()) return;
	if (!Chests->Asks().IsEmpty())
	{
		if (Index < 0 || Index > FMath::Min(Chests->Asks().Num(), 3)) return;
		Chests->Answer(Index < Chests->Asks().Num() && Index < 3 ? Chests->Asks()[Index] : NAME_None);
		SelectedCard = 0;
		ArrangeCards();
		return;
	}
	if (Chests->IsFullChest())
	{
		// The defense's full chest can pay permanent garage points. Trips award only things usable here.
		if (Index == 0) HealCar(MaxHealth * .28f);
		else if (Index == 1) Buggy->AddBoost(1.f);
		else if (Index == 2) Blast(32.f, 250.f);
		else return;
	}
	else
	{
		if (!Chests->Offers().IsValidIndex(Index)) return;
		Chests->Take(Index);
	}
	Chests->Close();
	Waiting = 0.f;
	UGameplayStatics::SetGamePaused(this, false);
	bLevelPick = false;
	SelectedCard = 0;
}

bool ATripController::InputKey(const FInputKeyEventArgs& Args)
{
	if (Args.Event == IE_Pressed)
		if (ARoadTrip* Trip = ARoadTrip::In(GetWorld()); Trip && Trip->Press(Args.Key)) return true;
	return Super::InputKey(Args);
}

bool ARoadTrip::Press(const FKey& Key)
{
	if (!Chests || bStopping) return false;
	const bool bBack = Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right;
	const bool bEnter = Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom;
	if (IsOver() || bAtFinish || bPauseTrip)
	{
		if (bEnter && (bAtFinish || bPauseTrip))
		{
			bAtFinish = bPauseTrip = bSaved = false;
			UGameplayStatics::SetGamePaused(this, false);
			return true;
		}
		if (bEnter || Key == EKeys::R || Key == EKeys::Gamepad_FaceButton_Top)
		{
			bStopping = StartTrip(GetWorld());
			return true;
		}
		if (bBack)
		{
			bStopping = true;
			UGameplayStatics::SetGamePaused(this, false);
			UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Coast"));
			return true;
		}
	}
	if (Chests->IsPicking())
	{
		const int32 Count = Chests->Asks().Num() ? FMath::Min(Chests->Asks().Num(), 3) + 1 :
			Chests->IsFullChest() ? 3 : Chests->Offers().Num();
		if (!Count) return false;
		if (Key == EKeys::Left || Key == EKeys::Gamepad_DPad_Left) SelectedCard = (SelectedCard + Count - 1) % Count;
		else if (Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Right) SelectedCard = (SelectedCard + 1) % Count;
		else if (Key == EKeys::P || Key == EKeys::Gamepad_FaceButton_Left)
		{
			if (Chests->Offers().IsValidIndex(SelectedCard))
			{
				const FName Name = Chests->Offers()[SelectedCard].Name;
				Pocket = Name == Pocket ? NAME_None : Name;
			}
		}
		else if (bEnter) Choose(SelectedCard);
		else if (Key == EKeys::One) Choose(0);
		else if (Key == EKeys::Two) Choose(1);
		else if (Key == EKeys::Three) Choose(2);
		else if (Key == EKeys::Four) Choose(3);
		else return false;
		return true;
	}
	if (bBack || Key == EKeys::Gamepad_Special_Right)
	{
		bPauseTrip = true;
		UGameplayStatics::SetGamePaused(this, true);
		return true;
	}
	return false;
}
