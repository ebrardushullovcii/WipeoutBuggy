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
	// Large enough to read at a glance while driving: whoever is cursed has to know why the car does that.
	const float Wide = 98.f + FMath::Max(Measure(Name, Font(EFont::ExtraBold, 33)).X, Measure(Stays, Font(EFont::Bold, 27)).X) + 24.f;
	// Under the wave's corner and what it says there, and above the calls after a trick.
	const FVector2f At(30.f, 392.f);
	const FPainter Q = P.Faded(.95f);
	Q.Outlined(At, { Wide, 92.f }, Hex(0x2A1238, .9f), 16.f, 4.f, Purple);
	const FVector2f Mid = At + FVector2f(48.f, 46.f);
	Q.Circle(Mid, 38.f, Purple); Q.Circle(Mid, 34.f, Cream);
	Q.Image(TEXT("wheel-of-misfortune"), Mid - FVector2f(33.f, 33.f), { 66.f, 66.f });
	Q.Text(Name, At + FVector2f(98.f, 9.f), EFont::ExtraBold, 33, Cream);
	Q.Text(Stays, At + FVector2f(98.f, 49.f), EFont::Bold, 27, Mustard);
}

FString SRoundScreens::CurseLine(const ARoundGame* Game)
{
	const AFinds* Finds = AFinds::Of(Game);
	return Finds && Finds->CurseLeft() ? FString::Printf(TEXT("%s, %s. A curse from the Wheel of Misfortune"), *Finds->CurseName(), *Finds->CurseStays()) : FString();
}
