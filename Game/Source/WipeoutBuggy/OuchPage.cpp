// The page of the F1 menu for Auntie Ouch.
#include "OuchAct.h"
#include "ShoreTry.h"

namespace OuchPage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Ouch(TEXT("Auntie Ouch"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static const TCHAR* const None = TEXT("Put her somewhere first");
		TowerTry::Start(P, Panel, "UrchinNursery", TEXT("Playtime"), TEXT("Sharp lessons"), Pick);
		P.Action(TEXT("Fill the ground now"), [Me] { ShoreTry::Ask(Me, "UrchinNursery", "Fill", None); }, [] { return FString::Printf(TEXT("%d lie there"), FOuch::Lying); });
		P.Action(TEXT("Clear the ground"), [Me] { ShoreTry::Ask(Me, "UrchinNursery", "Clear", None); });
		P.Action(TEXT("Put eight on my bumper"), [Me] { ShoreTry::Ask(Me, "UrchinNursery", "Lift", None); }, [] { return FString::Printf(TEXT("%d lifts so far"), FOuch::Lifts); });
		P.Action(TEXT("Her best trick, right now"), [Me] { ShoreTry::Ask(Me, "UrchinNursery", "Moment", None); });
		ShoreTry::Surfers(P, Me, [] { return FString::Printf(TEXT("%d steps on urchins"), FOuch::Steps); });
		ShoreTry::Percent(P, TEXT("How many lie there at once"), "OuchMany", FOuch::Many, 400);
		ShoreTry::Percent(P, TEXT("How long they sleep"), "OuchSleep", FOuch::Sleep, 400, 10);
		ShoreTry::Percent(P, TEXT("How long people hop"), "OuchHop", FOuch::Hop, 400);
		P.Switch(TEXT("Show where they lie down"), "OuchShow", [] { return FOuch::bShow; }, [](bool b) { FOuch::bShow = b; });
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
