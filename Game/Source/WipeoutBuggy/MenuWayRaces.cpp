// The race club's sign and postcard on the title.
#include "MenuScreens.h"
#if __has_include("MenuWay.h")
#include "MenuRaceClub.h"
#include "MenuWay.h"
#include "Profile.h"
#include "RaceData.h"

namespace MenuWayRaces
{
	static UProfile* Mine() { return SMenuScreens::ClubPlayer(); }
	static FMenuWay::FMake Races({ "Races", 30, TEXT("race-start"), {},
		[] { const UProfile* P = Mine(); return P ? FString::Printf(TEXT("%d of %d ribbons"), FRaceClub::Stamps(*P), FRaceClub::MostStamps()) : FString(); },
		[] { const UProfile* P = Mine(); return P && FRaceClub::Run(*P).IsOn() ? FRaceClubPage::News(*P) : FString(); },
		[](SMenuScreens& M) { M.Open(EMenu::Races); return true; }, {}, 1,
		[] { const UProfile* P = Mine(); return P ? FRaceClubPage::DayWaits(*P) : FString(); } });
}
#endif
