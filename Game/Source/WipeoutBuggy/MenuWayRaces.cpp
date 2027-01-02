// The race club's postcard on the page "Where to?". Without that page the title has a plank for it, see MenuScreens.cpp.
#include "MenuScreens.h"
#if __has_include("MenuWay.h")
#include "MenuRaceClub.h"
#include "MenuWay.h"
#include "Profile.h"
#include "RaceData.h"

namespace MenuWayRaces
{
	static UProfile* Mine() { return SMenuScreens::ClubPlayer(); }
	static FMenuWay::FMake Races({ "Races", 30, TEXT("Races"), TEXT("Seven rivals, one finish line, no manners."), TEXT("race-start"), TEXT("To the grid"), {},
		[] { const UProfile* P = Mine(); return P ? FString::Printf(TEXT("%d of %d stamps"), FRaceClub::Stamps(*P), FRaceClub::MostStamps()) : FString(); },
		[] { const UProfile* P = Mine(); return P && FRaceClub::Run(*P).IsOn() ? FRaceClubPage::News(*P) : FString(); },
		[](SMenuScreens& M) { M.Open(EMenu::Races); return true; } });
}
#endif
