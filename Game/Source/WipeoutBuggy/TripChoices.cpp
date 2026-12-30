#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Engine/World.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "TripSettings.h"

int32 ARoadTrip::Need() const
{
	// Four picks in the first minute. Until level 29 each costs a fifth more than the last, while the crowd grows. From there on it slows, so a car is full around minute 15 of 20.
	const float Cost = Rank <= 4 ? 18.f + (Rank - 1) * 24.f : 120.f * FMath::Pow(1.2f, float(FMath::Min(Rank, 29) - 5)) * FMath::Pow(1.055f, float(FMath::Max(Rank - 29, 0)));
	return FMath::Max(1, FMath::RoundToInt(Cost / TripSettings::XpRate));
}

void ARoadTrip::GiveLevel() { Xp = FMath::Max(Xp, Need()); }

void ARoadTrip::OfferLevel()
{
	Xp -= Need(); ++Rank;
	if (FirstPick < 0.f) FirstPick = News.RoundSeconds;
	bLevelPick = true;
	HealCar(MaxHealth * .1f); // a level is also a breather
	Chests->Open();
	Show(ETripPick::Level);
}

/** What a boss has left behind: one big change. */
void ARoadTrip::OfferRule()
{
	Chests->Open();
	Show(ETripPick::Rule);
}

/** The world stands still, and these are the cards. The loot field only knows about merges: everything else is dealt in TripMeta.cpp. */
void ARoadTrip::Show(ETripPick About)
{
	Wanted = About;
	SelectedCard = 0;
	Meta.Deal(*this, About);
	for (const FTripCard& C : Meta.Cards(*this)) if (C.Kind == ETripCard::Weapon || C.Kind == ETripCard::Merge) Chests->PendingPreloads.AddUnique(C.Name);
	if (Meta.Decide) while (Chests->IsPicking()) Choose(FMath::Clamp(Meta.Decide(Meta.Cards(*this)), 0, FMath::Max(Meta.Cards(*this).Num() - 1, 0)));
}

void ARoadTrip::Choose(int32 Index)
{
	if (!Chests->IsPicking()) return;
	if (!Chests->Asks().IsEmpty())
	{
		if (Index < 0 || Index > FMath::Min(Chests->Asks().Num(), 3)) return;
		const FName Super = Index < Chests->Asks().Num() && Index < 3 ? Chests->Asks()[Index] : NAME_None;
		{
			// The first merge of its kind pays garage points in an ordinary round. A trip never touches that album.
			TGuardValue<bool> NoSticker(bSetup, false);
			Chests->Answer(Super);
		}
		if (!Super.IsNone()) Meta.Count("Merges", 1.f);
		const TFunction<int32(const TArray<FTripCard>&)> Decide = MoveTemp(Meta.Decide);
		Meta.Decide = nullptr;
		Show(Wanted);
		Meta.Decide = Decide;
		return;
	}
	if (!Meta.Take(*this, Index) && Meta.Cards(*this).Num()) return;
	Meta.Close();
	Chests->Close();
	Waiting = 0.f;
	UGameplayStatics::SetGamePaused(this, false);
	bLevelPick = false;
	SelectedCard = 0;
	Wanted = ETripPick::None;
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
	if (Pages.IsOpen()) return Pages.Press(*this, Key);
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
		if (Key == EKeys::G || Key == EKeys::Gamepad_FaceButton_Left) { Pages.Open(*this); return true; }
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
		const int32 Count = Meta.Cards(*this).Num();
		if (!Count) return false;
		if (Key == EKeys::Left || Key == EKeys::Gamepad_DPad_Left) SelectedCard = (SelectedCard + Count - 1) % Count;
		else if (Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Right) SelectedCard = (SelectedCard + 1) % Count;
		else if (Key == EKeys::P || Key == EKeys::Gamepad_FaceButton_Left)
		{
			if (Meta.About() == ETripPick::Level && Meta.Cards(*this)[SelectedCard].Kind != ETripCard::TuneUp && Meta.Cards(*this)[SelectedCard].Kind != ETripCard::Souvenir)
			{
				const FName Name = Meta.Cards(*this)[SelectedCard].Name;
				Pocket = Name == Pocket ? NAME_None : Name;
			}
		}
		else if (Key == EKeys::R || Key == EKeys::Gamepad_FaceButton_Top) { if (Meta.Roll(*this)) SelectedCard = 0; }
		else if (Key == EKeys::X || Key == EKeys::Gamepad_LeftShoulder) { if (Meta.Throw(*this, SelectedCard)) SelectedCard = FMath::Min(SelectedCard, Meta.Cards(*this).Num() - 1); }
		else if (bEnter) Choose(SelectedCard);
		else if (Key == EKeys::One) Choose(0);
		else if (Key == EKeys::Two) Choose(1);
		else if (Key == EKeys::Three) Choose(2);
		else if (Key == EKeys::Four) Choose(3);
		else return false;
		return true;
	}
	// The car's own trick. It says no by itself when it isn't ready.
	if (Key == FGameSettings::Get().KeyOf(EAct::Trick, false) || Key == FGameSettings::Get().KeyOf(EAct::Trick, true)) { Trick.Press(*this); return true; }
	if (bBack || Key == EKeys::Gamepad_Special_Right)
	{
		bPauseTrip = true;
		UGameplayStatics::SetGamePaused(this, true);
		return true;
	}
	return false;
}
