// The menus under a finger: how big a page is on a phone, what a finger does, and the title. The map page and the towers are in MenuPrep.cpp. See MenuScreens.h and Fingers.h.
#include "MenuScreens.h"
#include "Fingers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"

using namespace Sign;

/** The page becomes this high in its own units, and never narrower than Least. Fewer units: everything is bigger. */
void SMenuScreens::PhoneSheet(float High, float Least)
{
	const FMargin S = Fingers::Safe();
	const float K = Owner.IsValid() ? FMath::Max(Owner->ViewScale(), .01f) : 1.f;
	// The bar at the bottom only needs half of what it asks for, as long as nothing is pressed there.
	Around = FMargin(S.Left / K, S.Top / K, S.Right / K, S.Bottom / K * .5f);
	const FVector2f Room(Whole.X - Around.Left - Around.Right, Whole.Y - Around.Top - Around.Bottom);
	Fit = FMath::Max(FMath::Min(Room.Y / High, Room.X / Least), .01f);
	W = Room.X / Fit; H = Room.Y / Fit;
}

void SMenuScreens::PhoneSheetFor(bool bTop)
{
	if (!Fingers::Has()) { Around = FMargin(0.f); return; }
	if (!Fingers::Used()) { PhoneSheet(1080, 1920); return; }
	if (bTop && bAsking) { PhoneSheet(Asked.bPad ? 860 : 760, 1000); return; }
	if (bTop && bCredits) { PhoneSheet(800, 1240); return; }
	if (bTop && !ListOf.IsNone()) { PhoneSheet(860, 1160); return; }
	switch (Page)
	{
	case EMenu::Title: PhoneSheet(800, 1300); break;
	case EMenu::Map: case EMenu::Towers: case EMenu::Ride: case EMenu::Garage: PhoneSheet(820, 1500); break;
	case EMenu::Pause: PhoneSheet(800, 1400); break;
	case EMenu::Settings: PhoneSheet(820, 1400); break;
	case EMenu::Result: PhoneSheet(Last.bWon && !(Round && Round->IsEndless()) ? 1070 : 940, 1500); break;
	case EMenu::Book: PhoneSheet(970, 1890); break;
	case EMenu::Hard: PhoneSheet(1000, 1760); break;
	case EMenu::Meet: PhoneSheet(900, 1500); break;
	default: PhoneSheet(1080, 1920); break;
	}
}

FPainter SMenuScreens::PhonePainter(const FPainter& Screen) const
{
	FPainter P = Screen;
	// A real scale, not a picture made bigger: letters stay sharp.
	P.Geo = Screen.Geo.MakeChild(FVector2f(W, H), FSlateLayoutTransform(Fit, FVector2f(Around.Left, Around.Top)));
	Sign::SheetSize = FVector2f(W, H);
	Sign::SheetRim = FMargin(Around.Left / Fit, Around.Top / Fit, Around.Right / Fit, Around.Bottom / Fit);
	return P;
}

void SMenuScreens::Finger(ETouchType::Type Type, FVector2f Pixels)
{
	if (!Owner.IsValid() || !IsOpen()) { bFinger = false; return; }
	const float Unit = FMath::Max(Owner->ViewScale(), .01f);
	if (Type == ETouchType::Began)
	{
		bFinger = true; bFingerMoved = false; FingerAt = FingerWas = Pixels; FingerFocus = Spots.Current;
		if (Page == EMenu::Result && !bAsking && !ResultReady()) { bFinger = false; return; }
		MouseMoved(Pixels); // the ring shows what is under the finger
		bPointing = true;
		if (Page == EMenu::Settings && !bAsking && ListOf.IsNone())
			for (const FSlider& S : Sliders)
				if (MouseAt.X > S.At.X - 24 && MouseAt.X < S.At.X + S.Size.X + 24 && MouseAt.Y > S.At.Y - 20 && MouseAt.Y < S.At.Y + S.Size.Y + 20)
				{
					Spots.Focus(FName(*(TEXT("Row_") + S.Row->Key.ToString())));
					bDragging = true; MouseMoved(Pixels); return;
				}
		return;
	}
	if (!bFinger) return;
	if (bDragging)
	{
		MouseMoved(Pixels);
		if (Type == ETouchType::Ended) { bDragging = false; bFinger = false; }
		return;
	}
	if (!bFingerMoved && FVector2f::Distance(Pixels, FingerAt) > 26.f * Unit) { bFingerMoved = true; Spots.Focus(FingerFocus); }
	if (bFingerMoved && !bAsking && ListOf.IsNone())
	{
		if (Page == EMenu::Map) MapScroll -= (Pixels.X - FingerWas.X) / (Unit * Fit);
		if (Page == EMenu::Settings) RowScroll -= (Pixels.Y - FingerWas.Y) / (Unit * Fit);
	}
	FingerWas = Pixels;
	if (Type != ETouchType::Ended) return;
	bFinger = false;
	if (bFingerMoved || bGoing || !LeaveTo.IsNone() || bArriving) return;
	MouseMoved(Pixels);
	Click();
}

void SMenuScreens::PhoneTitle(FPainter& P)
{
	const bool bWaits = FRoundSave::Get().Has(Me());
	const bool bFirst = !bWaits && (IsNew() || Me().OffersTutorial());
	Grid = FGrid{ { 14, 292 }, 600, 104, 0 };
	if (bWaits) ContinuePlanks(P, 0);
	else Plank(P, "Play", 0, 0, 0, TEXT("Play"), [this] { Play(); }, true, EPlate::Mustard, Me().OffersTutorial() ? FString(TEXT("Tutorial or maps")) : bFirst ? FString(TEXT("Choose a map")) : UpNext());
	Plank(P, "Garage", 0, 0, 0, TEXT("Garage"), [this] { GarageDoor(); });
	Plank(P, "Book", 0, 0, 0, TEXT("All upgrades"), [this] { OpenBook(); });
	Plank(P, "Tutorial", 0, 0, 0, TEXT("Tutorial"), [this] { StartTutorial(); }, false, bFirst ? EPlate::Teal : EPlate::Navy);
	Plank(P, "Settings", 0, 0, 0, TEXT("Settings"), [this] { OpenSettings(); });
	Grid.Reset();
	DriverBadge(P);
	Button(P, "Credits", EPlate::Navy, { W - 214, H - 150 }, { 200, 84 }, TEXT("Credits"), 28, [this] { bCredits = true; Spots.ForgetButtons(); Spots.Focus("CloseCredits"); Sound(TEXT("ui_click"), 3); }, nullptr, true);
}
