// The corn's page of the F1 menu. It shows up only on a map with corn.
#include "CornSettings.h"
#include "TuneMenu.h"

/** The corn field sets this while it's in the world. */
bool bCornOnThisMap = false;

namespace CornPage
{
	static FTunePageMaker Page(TEXT("Corn"), 43, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("Corn height"), TEXT("m"), "CornHeight", 0.1, 0.3, 3, 1, [] { return Corn.Height; }, [](double V) { Corn.Height = V; }).Starts(1.5);
		P.Number(TEXT("Lane width"), TEXT("m"), "CornLane", 1, 2, 14, 0, [] { return Corn.LaneWidth; }, [](double V) { Corn.LaneWidth = V; }).Starts(6);
		P.Number(TEXT("Lanes stay flat for"), TEXT("waves"), "CornWaves", 1, 1, 10, 0, [] { return Corn.Waves; }, [](double V) { Corn.Waves = FMath::RoundToInt(V); }).Starts(2);
		P.Switch(TEXT("Enemies follow lanes"), "CornFollow", [] { return Corn.bFollow; }, [](bool b) { Corn.bFollow = b; });
		// Counts for everybody who lands from now on.
		P.Number(TEXT("How many follow them"), TEXT("%"), "CornShare", 5, 0, 100, 0, [] { return Corn.Share; }, [](double V) { Corn.Share = V; }).Starts(100);
		P.Number(TEXT("Longest detour for a lane"), TEXT("x"), "CornDetour", 0.1, 1, 6, 1, [] { return Corn.Detour; }, [](double V) { Corn.Detour = V; }).Starts(3.5);
		P.Switch(TEXT("Show their ways"), "CornWays", [] { return Corn.bShowWays; }, [](bool b) { Corn.bShowWays = b; });
		P.Action(TEXT("Flatten all corn"), [] { ++Corn.FlattenAll; });
		P.Action(TEXT("Stand all corn up"), [] { ++Corn.StandAll; });
		P.Switch(TEXT("Show corn"), "CornShow", [] { return Corn.bShow; }, [](bool b) { Corn.bShow = b; });
		P.Number(TEXT("Whole plants up to"), TEXT("m"), "CornWhole", 5, 0, 150, 0, [] { return Corn.Whole; }, [](double V) { Corn.Whole = V; }).Starts(35);
		P.Number(TEXT("Simple plants up to"), TEXT("m"), "CornSpikes", 10, 0, 400, 0, [] { return Corn.Spikes; }, [](double V) { Corn.Spikes = V; }).Starts(110);
	}, [](UWorld*) { return bCornOnThisMap; });
}
