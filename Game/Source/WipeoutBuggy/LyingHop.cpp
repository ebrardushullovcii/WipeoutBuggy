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
	});
}
