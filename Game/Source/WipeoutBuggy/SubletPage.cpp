// The page of the F1 menu for Sublet.
#include "SubletAct.h"
#include "ShoreTry.h"

namespace SubletPage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Sublet(TEXT("Sublet"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static const TCHAR* const None = TEXT("Put him somewhere first");
		TowerTry::Start(P, Panel, "HermitCrab", TEXT("Property ladder"), TEXT("Always moving"), Pick);
		P.Action(TEXT("Follow me now"), [Me] { ShoreTry::Ask(Me, "HermitCrab", "Follow", None); }, [] { return FString::Printf(TEXT("Followed you %d times"), FSublet::Follows); });
		P.Action(TEXT("Send him home"), [Me] { ShoreTry::Ask(Me, "HermitCrab", "Home", None); }, [] { return FString::Printf(TEXT("Walked %d m"), FMath::RoundToInt(FSublet::Walked)); });
		P.Switch(TEXT("Worldwide Shipping works with the hotel in endless"), "SubletShipHotel", [] { return FSublet::bShipWithHotel; }, [](bool b) { FSublet::bShipWithHotel = b; }).Starts(1);
		P.Action(TEXT("Mail him to my car, with Always moving 6"), [Me] { ShoreTry::Ask(Me, "HermitCrab", "ShipMe", None); });
		P.Choice(TEXT("Play one of his moves (Enter)"), NAME_None, [] { return FSublet::Moves(); }, [] { return FSublet::Move; }, [](int32 I) { FSublet::Move = I; })
			.OnEnter([Me] { ShoreTry::Ask(Me, "HermitCrab", "Move", None); });
		P.Action(TEXT("His best trick, right now"), [Me] { ShoreTry::Ask(Me, "HermitCrab", "Moment", None); }, [] { return FString::Printf(TEXT("%d hotel guests"), FSublet::Guests); });
		ShoreTry::Surfers(P, Me, [] { return FString(); });
		ShoreTry::Percent(P, TEXT("How far he goes from home"), "SubletLease", FSublet::Lease, 400, 10);
		ShoreTry::Percent(P, TEXT("How fast he walks"), "SubletPace", FSublet::Pace, 400);
		ShoreTry::Percent(P, TEXT("How long he follows you"), "SubletKeys", FSublet::Keys, 400);
		P.Switch(TEXT("His feet and wheels follow the ground"), "SubletFeet", [] { return FSublet::bFeet; }, [](bool b) { FSublet::bFeet = b; });
		P.Switch(TEXT("Show his way"), "SubletWay", [] { return FSublet::bWay; }, [](bool b) { FSublet::bWay = b; });
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
