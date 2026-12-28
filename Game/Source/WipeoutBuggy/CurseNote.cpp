// What the Wheel of Misfortune still does to you: a small plate at the left edge while you drive, and a line in the pause menu.
#include "Finds.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "SignKit.h"

using namespace Sign;

void SRoundScreens::CurseNote(const FPainter& P) const
{
	const AFinds* Finds = AFinds::Of(Round);
	if (!AFinds::bShowCurse || !Finds || !Finds->CurseLeft() || Round->IsOver()) return;
	const FString Name = Finds->CurseName(), Stays = Finds->CurseStays();
	const float Wide = 64.f + FMath::Max(Measure(Name, Font(EFont::ExtraBold, 24)).X, Measure(Stays, Font(EFont::Bold, 20)).X) + 18.f;
	// Under the wave's corner and what it says there, and above the calls after a trick.
	const FVector2f At(30.f, 392.f);
	const FPainter Q = P.Faded(.9f);
	Q.Fill(At, { Wide, 64.f }, Hex(0x2A1238, .8f), 14.f);
	Q.Image(TEXT("wheel-of-misfortune"), At + FVector2f(10.f, 11.f), { 42.f, 42.f });
	Q.Text(Name, At + FVector2f(62.f, 7.f), EFont::ExtraBold, 24, Cream);
	Q.Text(Stays, At + FVector2f(62.f, 35.f), EFont::Bold, 20, Mustard);
}

FString SRoundScreens::CurseLine(const ARoundGame* Game)
{
	const AFinds* Finds = AFinds::Of(Game);
	return Finds && Finds->CurseLeft() ? FString::Printf(TEXT("%s, %s. A curse from the Wheel of Misfortune"), *Finds->CurseName(), *Finds->CurseStays()) : FString();
}
