// The page "Race corn" of the F1 menu. It shows up only in a race with corn.
#include "RaceCorn.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "TunePanel.h"

namespace RaceCornPage
{
	static ARaceDirector* Race(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return M ? M->GetDirector() : nullptr;
	}

	static FTunePageMaker Page(TEXT("Race corn"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Rivals open lanes, too"), "RaceCornOpen", [] { return RaceCorn.bOpen; }, [](bool b) { RaceCorn.bOpen = b; });
		P.Number(TEXT("Rivals take a lane that is flat by"), TEXT("%"), "RaceCornShare", 5, 0, 100, 0, [] { return RaceCorn.Share * 100.0; }, [](double V) { RaceCorn.Share = V / 100.0; }).Starts(50).EveryCar();
		P.Number(TEXT("Lane width"), TEXT("m"), "RaceCornLane", 1, 2, 14, 0, [] { return (double)RaceCorn.LaneWidth; }, [](double V) { RaceCorn.LaneWidth = V; }).Starts(6).EveryCar();
		P.Number(TEXT("Speed that standing corn leaves"), TEXT("%"), "RaceCornLeaves", 5, 20, 100, 0, [] { return RaceCorn.Leaves * 100.0; }, [](double V) { RaceCorn.Leaves = V / 100.0; }).Starts(55).EveryCar();
		P.Number(TEXT("Corn height"), TEXT("m"), "RaceCornHeight", 0.1, 0.3, 3, 1, [] { return (double)RaceCorn.Height; }, [](double V) { RaceCorn.Height = V; }).Starts(1.5).EveryCar().Looks();
		P.Switch(TEXT("Show corn"), "RaceCornShow", [] { return RaceCorn.bShow; }, [](bool b) { RaceCorn.bShow = b; }).Looks();
		P.Switch(TEXT("Flat corn shows combed straw"), "RaceCornStraw", [] { return RaceCorn.bStraw; }, [](bool b) { RaceCorn.bStraw = b; }).Looks();
		P.Switch(TEXT("Show gates, signs, plants and the land around"), "RaceCornScenery", [] { return RaceCorn.bScenery; }, [](bool b) { RaceCorn.bScenery = b; }).Looks();
		P.Action(TEXT("Flatten all shortcuts"), [Me] { if (ARaceDirector* R = Race(Me->World())) R->OpenShortcuts(); });
		P.Action(TEXT("Stand all corn up"), [Me] { if (ARaceDirector* R = Race(Me->World())) R->StandCornUp(); });
	}, [](UWorld* W) { const ARaceDirector* R = Race(W); return R && R->HasCorn(); });
}
