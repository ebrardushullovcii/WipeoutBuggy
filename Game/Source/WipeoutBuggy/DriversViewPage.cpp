#include "FxField.h"
#include "TuneMenu.h"
#include "WeaponDriversView.h"
#include "WeaponTrick.h"

/** F1: what big things do so that the driver still sees the road. */
static FTunePageMaker DriversViewLines(TEXT("Driver's view"), 45, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Things between the camera and the road fade"), "ViewFade", [] { return FDriversView::bFade; }, [](bool b) { FDriversView::bFade = b; }).Starts(1);
	P.Number(TEXT("How much is left of them"), TEXT("%"), "ViewLeft", 5, 0, 100, 0, [] { return FDriversView::Left * 100.0; }, [](double V) { FDriversView::Left = float(V / 100.0); }).Starts(22);
	P.Number(TEXT("Big things keep out of the car's way for the next"), TEXT("s"), "ViewAhead", 0.2, 0, 6, 1, [] { return FDriversView::Ahead; }, [](double V) { FDriversView::Ahead = float(V); }).Starts(3.2);
}, FTricks::Shown);
