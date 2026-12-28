#include "BuggyPawn.h"
#include "TuneMenu.h"
#include "TunePanel.h"

/**
 * A car on its roof or side hops, and rights itself in the air. A car at the top of a jump straight up is just as slow for a moment,
 * and is no such car. ABuggyPawn::WatchForTrouble tells them apart by the height above the ground, and this is the line for that height.
 */
namespace LyingHopLines
{
	// On the page about driving, after its own lines.
	static FTunePageMaker Page(TEXT("Driving"), 15, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("No hop for a slow car in the air: from this high above the ground"), TEXT("m"), "LyingHigh", 0.5, 0.5, 30, 1, [] { return double(ABuggyPawn::LyingHigh); }, [](double V) { ABuggyPawn::LyingHigh = float(V); }).Starts(2.5).EveryCar();
		P.Switch(TEXT("No hop for a car that is upright and in a bounce"), "UprightWaits", [] { return ABuggyPawn::bUprightWaits; }, [](bool b) { ABuggyPawn::bUprightWaits = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Lands without bouncing up again when it's slow (0 is how it was)"), TEXT("%"), "CalmLanding", 10, 0, 200, 0, [] { return FBuggySim::CalmLanding * 100.0; }, [](double V) { FBuggySim::CalmLanding = float(V / 100.0); }).Starts(100).EveryCar();
		P.Number(TEXT("Full damping for steep landings below"), TEXT("km/h"), "CalmFrom", 2, 0, 80, 0, [] { return FBuggySim::CalmFrom * 3.6; }, [](double V) { FBuggySim::CalmFrom = float(V / 3.6); }).Starts(18).EveryCar();
		P.Number(TEXT("And not at all from"), TEXT("km/h"), "CalmUntil", 2, 2, 120, 0, [] { return FBuggySim::CalmUntil * 3.6; }, [](double V) { FBuggySim::CalmUntil = float(V / 3.6); }).Starts(50.4).EveryCar();
		P.Number(TEXT("Big air: travel at least this far"), TEXT("m"), "BigAirMetres", 1, 0, 40, 0, [] { return double(FBuggyLanding::BigAirMetres); }, [](double V) { FBuggyLanding::BigAirMetres = float(V); }).Starts(15).EveryCar();
	});
}
