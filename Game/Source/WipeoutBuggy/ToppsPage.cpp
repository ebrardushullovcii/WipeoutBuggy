// The page of the F1 menu for Tank Topps.
#include "ToppsAct.h"
#include "ShoreTry.h"

namespace ToppsPage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Topps(TEXT("Tank Topps"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static const TCHAR* const None = TEXT("Put him somewhere first");
		TowerTry::Start(P, Panel, "ShirtCannon", TEXT("Team spirit"), TEXT("Star signing"), Pick);
		P.Action(TEXT("A shirt for everyone near me"), [Me] { ShoreTry::Ask(Me, "ShirtCannon", "Shirts", None); }, [] { return FString::Printf(TEXT("%d shirts so far"), FTopps::Shirts); });
		P.Action(TEXT("His best trick, right now"), [Me] { ShoreTry::Ask(Me, "ShirtCannon", "Moment", None); }, [] { return FString::Printf(TEXT("%d bosses signed"), FTopps::Signed); });
		ShoreTry::Surfers(P, Me, [] { return FString::Printf(TEXT("The team has beaten %d"), FTopps::Beaten); });
		ShoreTry::Percent(P, TEXT("How many are on the team"), "ToppsTeam", FTopps::Team, 500);
		ShoreTry::Percent(P, TEXT("How long a shirt lasts"), "ToppsLong", FTopps::Long, 500, 10);
		ShoreTry::Percent(P, TEXT("How hard the team hits"), "ToppsPower", FTopps::Power, 500);
		P.Number(TEXT("Most team members on the map"), TEXT(""), "ToppsMost", 5, 0, 100, 0, [] { return FTopps::Most; }, [](double V) { FTopps::Most = V; }).Starts(30);
		P.Switch(TEXT("One team member never changes back"), "ToppsForever", [] { return FTopps::bForever; }, [](bool b) { FTopps::bForever = b; });
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
