// The "Wild picture" page of the F1 menu: one switch for 60-drawn / 120-shown on phones (or PC with -PhoneHeat).
// The work is done by Plugins/WildPicture via r.Wild.Double, driven by FPhoneHeat when "120" is selected. Everything at 60 and below stays untouched.
#include "PhoneHeat.h"
#include "TuneMenu.h"

namespace WildPage
{
	static FTunePageMaker Page(TEXT("Wild picture"), 13, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("120 draws 60 and makes up the pictures in between"), "WildBetween120",
			[] { return FPhoneHeat::bBetween120; },
			[](bool b) { FPhoneHeat::bBetween120 = b; FPhoneHeat::SyncBetween(); })
			.Starts(1.0).EveryCar();
	}, [](UWorld*) { return FPhoneHeat::On(); });
}
