// The page of the F1 menu for Glare, the lighthouse.
#include "GlareAct.h"
#include "TowerTry.h"

namespace GlarePage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Glare(TEXT("Glare"), 43, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		TowerTry::Start(P, Panel, "Lighthouse", TEXT("Searchlight"), TEXT("Lookout"), Pick);
		P.Action(TEXT("High Noon and the foghorn, right now"), [] { FGlare::bNow = true; }, [] { return FString::Printf(TEXT("%d noons, %d honks"), FGlare::Noons, FGlare::Honks); });
		P.Action(TEXT("Put 25 surfers on the closest road"), [Me] { if (ARoundGame* R = TowerTry::Round(Me->World())) R->DropSurfers(25); }, [] { return FString::Printf(TEXT("She has set %d on fire"), FGlare::Lit); });
		P.Number(TEXT("How fast she turns her head"), TEXT("%"), "GlareTurn", 10, 20, 400, 0, [] { return FGlare::Turn; }, [](double V) { FGlare::Turn = V; }).Starts(100);
		P.Number(TEXT("How many burning shorts you see at once"), TEXT(""), "GlareShorts", 4, 0, 60, 0, [] { return FGlare::Shorts; }, [](double V) { FGlare::Shorts = V; }).Starts(16);
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
