#include "BuggySim.h"
#include "TuneMenu.h"
#include "TunePanel.h"

/**
 * A car that noses into a tower, a tree or a wall slides round it. This line is for rounds only.
 *
 * Which way round is the steering's choice. With this line that holds only for a car that hit nearly head-on, and a car that already runs along the thing
 * keeps its way. Otherwise steering toward a tower chooses the way back, the nose never gets round against the tower, and the car crawls there.
 */
namespace SlideRoundLines
{
	// On the page about driving, after its own lines.
	static FTunePageMaker Page(TEXT("Driving"), 17, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("Sliding round a tower or wall in rounds. Steering chooses the way this close to head-on. 90 means always"), TEXT("degrees"), "SlideRoundHeadOn", 5, 0, 90, 0, [] { return double(FBuggySim::HeadOn); }, [](double V) { FBuggySim::HeadOn = float(V); }).Starts(FBuggySim::RoundHeadOn).EveryCar();
	});
}
