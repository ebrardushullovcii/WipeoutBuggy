#include "TripSave.h"
#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Engine/World.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "TripSettings.h"
#include "TripTrims.h"

int32 ARoadTrip::Need() const
{
	// Four picks in the first minute. Then they come less often: about 17 in five minutes and 32 in a whole trip, and most of them are worth two or three (TripSettings::CardLuck).
	const float Cost = Rank <= 4 ? 18.f + (Rank - 1) * 24.f : 150.f * FMath::Pow(TripSettings::LevelGrowth, float(FMath::Min(Rank, 22) - 5)) * FMath::Pow(1.1f, float(FMath::Max(Rank - 22, 0)));
	if (TripSettings::XpRate <= 0.f) return MAX_int32 / 2; // no more levels, where dividing would have made every one of them free
	return FMath::Max(1, FMath::RoundToInt(FMath::Min(Cost / TripSettings::XpRate, 1e9f)));
}

void ARoadTrip::GiveLevel() { Xp = FMath::Max(Xp, Need()); }

void ARoadTrip::OfferLevel()
{
	Xp -= LevelCost = Need(); ++Rank;
	if (FirstPick < 0.f) FirstPick = News.RoundSeconds;
	bLevelPick = true;
	HealCar(MaxHealth * (TripSettings::LevelHeal + Meta.Sum("LevelHeal"))); // a level is also a breather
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
	if (Meta.Cards(*this).IsEmpty()) { Choose(0); return; } // without a card nobody could answer, and the trip would stand still for good
	for (const FTripCard& C : Meta.Cards(*this)) if (C.Kind == ETripCard::Weapon || C.Kind == ETripCard::Merge) Chests->PendingPreloads.AddUnique(C.Name);
	// A chest with one more of a souvenir that the car already has: nothing to choose and nothing new to read, so nobody has to stop for it.
	if (const TArray<FTripCard>& Only = Meta.Cards(*this); TripSettings::bOnlyCard && !Meta.Decide && About == ETripPick::Chest && Chests->Asks().IsEmpty() && Only.Num() == 1 && Only[0].Kind == ETripCard::Souvenir && Only[0].From > 0)
	{
		const FString Got = FString::Printf(TEXT("%s, number %d   /   %s"), *Only[0].Title, Only[0].Level, *Only[0].What);
		Choose(0);
		if (!Chests->IsPicking()) { Say(Got); return; }
	}
	if (Meta.Decide) while (Chests->IsPicking()) Choose(FMath::Clamp(Meta.Decide(Meta.Cards(*this)), 0, FMath::Max(Meta.Cards(*this).Num() - 1, 0)));
}

void ARoadTrip::Choose(int32 Index)
{
	if (!Chests->IsPicking()) return;
	if (!Chests->Asks().IsEmpty())
	{
		if (Index < 0 || Index > FMath::Min(Chests->Asks().Num(), 3)) return;
		Meta.Took = Index;
		const FName Super = Index < Chests->Asks().Num() && Index < 3 ? Chests->Asks()[Index] : NAME_None;
		{
			// The first merge of its kind pays garage points in an ordinary round. A trip never touches that album.
			TGuardValue<bool> NoSticker(bSetup, false);
			Chests->Answer(Super);
		}
		if (!Super.IsNone()) { Meta.Count("Merges", 1.f); Meta.Best(FName(*(TEXT("Super@") + Super.ToString())), 1.f); Meta.Merged(*this, Super); Merged = Super; }
		Noise2D(Super.IsNone() ? "LootChoose" : "LootMerge");
		const TFunction<int32(const TArray<FTripCard>&)> Decide = MoveTemp(Meta.Decide);
		Meta.Decide = nullptr;
		Show(Wanted);
		Meta.Decide = Decide;
		return;
	}
	if (!Meta.Take(*this, Index) && Meta.Cards(*this).Num()) { Noise2D("Denied"); return; }
	Noise2D("LootChoose");
	Meta.Close();
	Chests->Close();
	Waiting = 0.f;
	UGameplayStatics::SetGamePaused(this, false);
	bLevelPick = false;
	SelectedCard = 0;
	Wanted = ETripPick::None;
	Breathe();
}

bool ARoadTrip::Press(const FKey& Key)
{
	if (!Chests || bStopping) return false;
	if (Journey.IsBetween()) return true;
	// The driver's special is on the key that throws things in a round.
	if (!Pages.WantsMouse(*this) && TripSettings::bSpecials && FGameSettings::Get().Uses(EAct::Item1, Key)) { if (!Meta.Special.Press(*this, Meta) && Meta.Special.Left <= 0.f && !TripTrims::Honk(*this)) Noise2D("TrickNo"); return true; }
	if (Key == EKeys::LeftMouseButton) { if (!Pages.WantsMouse(*this)) return false; Pages.Click(*this); return true; }
	if (Pages.IsOpen()) return Pages.Press(*this, Key);
	const bool bBack = Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right;
	const bool bEnter = Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom;
	if (FTripPages::IsStopped(*this)) return Pages.PressStop(*this, Key);
	if (Chests->IsPicking())
	{
		const int32 Count = Meta.Cards(*this).Num();
		if (!Count) return false;
		SelectedCard = FMath::Clamp(SelectedCard, 0, Count - 1);
		if (!Pages.Deck.IsReady()) return true;
		if (Key == EKeys::Left || Key == EKeys::Gamepad_DPad_Left) { SelectedCard = (SelectedCard + Count - 1) % Count; Noise2D("Click"); }
		else if (Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Right) { SelectedCard = (SelectedCard + 1) % Count; Noise2D("Click"); }
		else if (Key == EKeys::P || Key == EKeys::Gamepad_LeftShoulder)
		{
			if (Meta.About() == ETripPick::Level && Meta.Cards(*this)[SelectedCard].Kind != ETripCard::TuneUp && Meta.Cards(*this)[SelectedCard].Kind != ETripCard::Souvenir && Meta.Cards(*this)[SelectedCard].Kind != ETripCard::Gold)
			{
				const FName Name = Meta.Cards(*this)[SelectedCard].Name;
				Pocket = Name == Pocket ? NAME_None : Name;
				Noise2D("Click");
			}
			else Noise2D("Denied");
		}
		else if (Key == EKeys::R || Key == EKeys::Gamepad_FaceButton_Left) { if (Meta.Roll(*this)) { SelectedCard = 0; Noise2D("LootOpen"); } else Noise2D("Denied"); }
		else if (Key == EKeys::X || Key == EKeys::Gamepad_FaceButton_Top) { if (Meta.Throw(*this, SelectedCard)) { SelectedCard = FMath::Clamp(SelectedCard, 0, FMath::Max(Meta.Cards(*this).Num() - 1, 0)); Noise2D("Click"); } else Noise2D("Denied"); }
		else if (bEnter || Key == EKeys::SpaceBar) Choose(SelectedCard);
		else if (Key == EKeys::One) Choose(0);
		else if (Key == EKeys::Two) Choose(1);
		else if (Key == EKeys::Three) Choose(2);
		else if (Key == EKeys::Four) Choose(3);
		else if (Key == EKeys::Five) Choose(4);
		else return false;
		return true;
	}
	// The car's own trick. It says no by itself when it isn't ready.
	if (FGameSettings::Get().Uses(EAct::Trick, Key)) { Trick.Press(*this); return true; }
	if (bBack || Key == EKeys::Gamepad_Special_Right)
	{
		PauseTrip();
		return true;
	}
	return false;
}

void ARoadTrip::PauseTrip() { if (Journey.IsBetween()) return; FTripSave::Keep(*this); bPauseTrip = true; Noise2D("BuildOpen"); UGameplayStatics::SetGamePaused(this, true); }
