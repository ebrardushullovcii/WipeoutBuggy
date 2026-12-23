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
		P.Action(TEXT("One double-decker now"), [Me] { ShoreTry::Ask(Me, "Signpost", "BigBus", None); });
		P.Action(TEXT("One falling sign now"), [Me] { ShoreTry::Ask(Me, "Signpost", "Sign", None); });
		P.Choice(TEXT("Play one of his moves (Enter)"), NAME_None, [] { return FNorbert::Moves(); }, [] { return FNorbert::Move; }, [](int32 I) { FNorbert::Move = I; })
			.OnEnter([Me] { ShoreTry::Ask(Me, "Signpost", "Move", None); });
		P.Action(TEXT("His best trick, right now"), [Me] { ShoreTry::Ask(Me, "Signpost", "Moment", None); });
		ShoreTry::Surfers(P, Me, [] { return FString::Printf(TEXT("%d m walked on detours"), FMath::RoundToInt(FNorbert::Walked)); });
		ShoreTry::Percent(P, TEXT("How far they walk"), "NorbertLength", FNorbert::Length, 400, 10);
		ShoreTry::Percent(P, TEXT("How many follow a sign"), "NorbertCount", FNorbert::Count, 400);
		ShoreTry::Percent(P, TEXT("How often one surfer believes him"), "NorbertTrust", FNorbert::Trust, 1000);
		ShoreTry::Percent(P, TEXT("How fast everything on him turns"), "NorbertTurning", FNorbert::Turning, 1000);
		P.Switch(TEXT("The big arrow follows my car"), "NorbertWithCar", [] { return FNorbert::bWithCar; }, [](bool b) { FNorbert::bWithCar = b; });
		P.Switch(TEXT("Show the detours"), "NorbertShow", [] { return FNorbert::bShow; }, [](bool b) { FNorbert::bShow = b; });
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
