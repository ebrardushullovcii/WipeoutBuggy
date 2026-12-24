#include "FxField.h"
#include "TuneMenu.h"
#include "WeaponCalm.h"
#include "WeaponTrick.h"

namespace
{
	/** A share from data/rules.csv, in percent. */
	void Share(FTunePage& P, const TCHAR* Text, FName Key, FCalmNumber& N, double Step, double Most)
	{
		P.Number(Text, TEXT("%"), Key, Step, 0, Most, 0, [&N] { return N.Now() * 100.0; }, [&N](double V) { N.Mine = FMath::IsNearlyEqual(float(V / 100.0), N.Usual(), 0.001f) ? -1.f : float(V / 100.0); }).Starts(N.Usual() * 100.0);
	}
}

/** F1: what weapons do so that the driver still sees the road. */
static FTunePageMaker DriversViewLines(TEXT("Driver's view"), 45, [](FTunePage& P, UTunePanel&)
{
	P.Choice(TEXT("Weapons while driving"), "ViewCalm", [] { return TArray<FString>{ TEXT("Calm: small at first, and the road stays free"), TEXT("As they were on 23 December") }; }, [] { return FCalmView::bOn ? 0 : 1; }, [](int32 I) { FCalmView::bOn = I == 0; }).Starts(0);
	P.Number(TEXT("They cover so much of the road ahead right now"), TEXT("%"), NAME_None, 1, 0, 100, 0, [] { return FCalmView::Does * 100.0; }, [](double) {}).OnlyShown();
	P.Number(TEXT("Without fading it would be"), TEXT("%"), NAME_None, 1, 0, 100, 0, [] { return FCalmView::Would * 100.0; }, [](double) {}).OnlyShown();
	P.Switch(TEXT("What gets between the camera and the road fades"), "ViewFade", [] { return FDriversView::bFade; }, [](bool b) { FDriversView::bFade = b; }).Starts(1);
	Share(P, TEXT("All weapons together may cover: early in the round"), "ViewMost0", FCalmView::Most[0], 5, 100);
	Share(P, TEXT("In the middle of the round"), "ViewMost1", FCalmView::Most[1], 5, 100);
	Share(P, TEXT("Late in the round"), "ViewMost2", FCalmView::Most[2], 5, 100);
	Share(P, TEXT("At least so much is left of whatever fades"), "ViewLeast", FCalmView::Least, 5, 100);
	Share(P, TEXT("Size of ducks and sharks: level 1"), "ViewSize1", FCalmView::Sizes[0], 5, 200);
	Share(P, TEXT("Level 2"), "ViewSize2", FCalmView::Sizes[1], 5, 200);
	Share(P, TEXT("Level 3"), "ViewSize3", FCalmView::Sizes[2], 5, 200);
	Share(P, TEXT("Level 4"), "ViewSize4", FCalmView::Sizes[3], 5, 200);
	Share(P, TEXT("Level 5"), "ViewSize5", FCalmView::Sizes[4], 5, 200);
	P.Number(TEXT("Whale: how much is left of her when she hides the road"), TEXT("%"), "ViewLeft", 5, 0, 100, 0, [] { return FDriversView::Left * 100.0; }, [](double V) { FDriversView::Left = float(V / 100.0); }).Starts(22);
	P.Number(TEXT("Whale: she keeps out of the car's way for the next"), TEXT("s"), "ViewAhead", 0.2, 0, 6, 1, [] { return FDriversView::Ahead; }, [](double V) { FDriversView::Ahead = float(V); }).Starts(3.2);
}, FTricks::Shown);
