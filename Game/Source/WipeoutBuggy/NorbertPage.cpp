// The page of the F1 menu for Norbert.
#include "NorbertAct.h"
#include "ShoreTry.h"

namespace NorbertPage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Norbert(TEXT("Norbert"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static const TCHAR* const None = TEXT("Put him somewhere first");
		TowerTry::Start(P, Panel, "Signpost", TEXT("Scenic route"), TEXT("Rush hour"), Pick);
		P.Action(TEXT("Point where my car looks"), [Me] { ShoreTry::Ask(Me, "Signpost", "Look", None); }, [] { return FString::Printf(TEXT("%d detours so far"), FNorbert::Trips); });
		P.Action(TEXT("One bus now"), [Me] { ShoreTry::Ask(Me, "Signpost", "Bus", None); }, [] { return FString::Printf(TEXT("%d buses, %d bumps"), FNorbert::Buses, FNorbert::Bumps); });
		P.Action(TEXT("His best trick, right now"), [Me] { ShoreTry::Ask(Me, "Signpost", "Moment", None); });
		ShoreTry::Surfers(P, Me, [] { return FString::Printf(TEXT("%d m walked on detours"), FMath::RoundToInt(FNorbert::Walked)); });
		ShoreTry::Percent(P, TEXT("How far they walk"), "NorbertLength", FNorbert::Length, 400, 10);
		ShoreTry::Percent(P, TEXT("How many follow a sign"), "NorbertCount", FNorbert::Count, 400);
		ShoreTry::Percent(P, TEXT("How often one surfer believes him"), "NorbertTrust", FNorbert::Trust, 1000);
		P.Switch(TEXT("Show the detours"), "NorbertShow", [] { return FNorbert::bShow; }, [](bool b) { FNorbert::bShow = b; });
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
