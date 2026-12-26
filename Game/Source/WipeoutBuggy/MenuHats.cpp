// The sign in the garage that picks the water tank's hat. See TankHats.h.
#include "MenuScreens.h"
#include "TankHats.h"
#include "Newcomers.h"
#include "Surprises.h"
#include "RoundGame.h"

// Empty until docs/surprises/hooks.patch is in, because the sign has to be a part of the menus.
#if defined(WB_HAT_SIGN)

using namespace Sign;

/** Goes round through no hat, the ones you have and the ones you could win. Whatever you have is put on right away. */
void SMenuScreens::HatSign(FPainter& P, FVector2f At)
{
	TArray<const FHatInfo*> List;
	for (const FHatInfo& One : FTankHats::All()) if (One.bReady || FTankHats::Owns(One.Name)) List.Add(&One);
	if (List.IsEmpty()) return;
	// Starts with the one the tank wears, also when that changed somewhere else. 0 is no hat.
	if (const FName Worn = FTankHats::Worn(); ShownHat < 0 || HatSeen != Worn) { HatSeen = Worn; ShownHat = List.IndexOfByPredicate([Worn](const FHatInfo* One) { return One->Name == Worn; }) + 1; }
	ShownHat = FMath::Clamp(ShownHat, 0, List.Num());
	const FHatInfo* Hat = ShownHat ? List[ShownHat - 1] : nullptr;
	const bool bHas = !Hat || FTankHats::Owns(Hat->Name);
	const ASurprises* Extras = Hat && bHas ? ASurprises::Of(Round) : nullptr;
	const bool bMissing = Extras && !Extras->Hats.Available(*Round, *Hat);

	const FVector2f Size(424, 186);
	const FName Id("TankHat");
	if (On(Id)) P.FocusRing(At, Size);
	P.Plate(EPlate::Navy, At, Size);
	if (Hat) P.Image(Hat->Icon, At + FVector2f(18, 34), { 116, 116 }, bHas ? FLinearColor::White : FLinearColor(.16f, .18f, .2f, .75f));
	else P.Circle(At + FVector2f(76, 92), 46, Hex(0xFBF0D0, .16f));
	const FString Name = Hat ? Hat->DisplayName : FString(TEXT("No hat"));
	const float Px = FMath::Min(30.f, 30.f * 258.f / FMath::Max(Measure(Name, Font(EFont::Sign, 30)).X, 1.f));
	P.Text(TEXT("The tank's hat"), At + FVector2f(146, 16), EFont::ExtraBold, 24, Mustard);
	P.Text(Name, At + FVector2f(146, 46), EFont::Sign, Px);
	P.Wrapped(!Hat ? FNewcomers::bHats && !FTankHats::Owned() ? FString(TEXT("Win one with a silly feat. Pick this to see them all.")) : FString::Printf(TEXT("You have %d of %d"), FTankHats::Owned(), List.Num()) : bMissing ? FString(TEXT("Yours. The model is missing.")) : bHas ? FString(TEXT("Wearing it. Pick again to change.")) : Hat->What, At + FVector2f(146, 88), 258, EFont::Bold, 24, Cream, 1.1f);
	Add(Id, At, Size, [this, Many = List.Num() + 1]
	{
		ShownHat = (ShownHat + 1) % Many;
		Sound(TEXT("ui_click"), 3);
		// Found again by name, because the list belongs to the picture that was just drawn.
		int32 i = 0;
		if (!ShownHat) FTankHats::Wear(NAME_None);
		for (const FHatInfo& One : FTankHats::All())
			if (One.bReady || FTankHats::Owns(One.Name))
				if (++i == ShownHat && FTankHats::Owns(One.Name)) { FTankHats::Wear(One.Name); Sound(TEXT("ui_hop"), 6); }
		HatSeen = FTankHats::Worn();
		if (ASurprises* S = ASurprises::Of(Round)) S->Hats.Prepare(*Round);
	});
}

#endif
