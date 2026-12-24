// The page of the F1 menu for a map's trees and plants: how they are drawn, how far they keep their detail, and their shadows.
#include "PlantDraw.h"
#include "TunePanel.h"

namespace PlantsPage
{
	static FTunePageMaker Page(TEXT("Trees and plants"), 36, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("The graphics card picks what to draw"), "PlantsQuick", [] { return FPlantDraw::bQuick; }, [Me](bool b) { FPlantDraw::bQuick = b; FPlantDraw::Apply(Me->World()); }).Starts(1).EveryCar();
		P.Number(TEXT("In blocks this wide, 0 is one group"), TEXT("m"), "PlantsBlock", 50, 0, 1000, 0, [] { return double(FPlantDraw::Block); }, [Me](double V) { FPlantDraw::Block = V; FPlantDraw::Apply(Me->World()); }).Starts(0).EveryCar();
		P.Number(TEXT("How far away they keep their detail"), TEXT("%"), "PlantsDetail", 10, 20, 300, 0, [] { return FPlantDraw::Detail * 100.0; }, [Me](double V) { FPlantDraw::Detail = V / 100.0; FPlantDraw::Apply(Me->World()); }).Starts(100).EveryCar();
		P.Switch(TEXT("Their shadows"), "PlantsShadows", [] { return FPlantDraw::bShadows; }, [Me](bool b) { FPlantDraw::bShadows = b; FPlantDraw::Apply(Me->World()); }).Starts(1).EveryCar();
	}, [](UWorld* W) { return FPlantDraw::Count(W).X > 0; });
}
