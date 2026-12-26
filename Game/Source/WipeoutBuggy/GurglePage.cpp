// The page of the F1 menu for Gurgle, the whirlpool.
#include "GurgleAct.h"
#include "Nonstop.h"
#include "TowerTry.h"

namespace GurglePage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Gurgle(TEXT("Gurgle"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Switch(TEXT("Plughole finishes weakened surfers through armor"), "GurgleFinishFlush", [] { return FGurgle::bFinishFlush; }, [](bool b) { FGurgle::bFinishFlush = b; }).Starts(1);
		UTunePanel* Me = &Panel;
		TowerTry::Start(P, Panel, "Whirlpool", TEXT("Spin cycle"), TEXT("Plughole"), Pick);
		P.Action(TEXT("Do everything he can, right now"), [] { FGurgle::bNow = true; }, [] { return FString::Printf(TEXT("%d whirlpools, %d down the drain"), FGurgle::Pools, FGurgle::Flushed); });
		P.Action(TEXT("Put 25 surfers on the closest road"), [Me] { if (ARoundGame* R = TowerTry::Round(Me->World())) R->DropSurfers(25); }, [] { return FString::Printf(TEXT("You have stirred for %.0f s"), FGurgle::Stirred); });
		P.Number(TEXT("How hard his whirlpools pull"), TEXT("%"), "GurglePull", 10, 0, 400, 0, [] { return FGurgle::Pull; }, [](double V) { FGurgle::Pull = V; }).Starts(100);
		P.Number(TEXT("How fast surfers go round"), TEXT("%"), "GurgleTurn", 10, 0, 300, 0, [] { return FGurgle::Turn; }, [](double V) { FGurgle::Turn = V; }).Starts(100);
		P.Number(TEXT("More whirlpools at once than his level says"), TEXT(""), "GurgleMore", 1, -3, 6, 0, [] { return FGurgle::More; }, [](double V) { FGurgle::More = V; }).Starts(0);
		P.Number(TEXT("How much surfers slow down in them"), TEXT("%"), "GurgleWade", 10, 0, 150, 0, [] { return FGurgle::Wade; }, [](double V) { FGurgle::Wade = V; }).Starts(100);
		P.Number(TEXT("Royal Flush: a flushed boss is safe from the next one for (0: never safe)"), TEXT("s"), "RoyalFlushRest", 5, 0, 180, 0, [] { return double(FNonstop::Num("RoyalFlushRest")); },
			[](double V) { FNonstop::SetNum("RoyalFlushRest", float(V)); }).Starts(FGameData::Get().Rule("RoyalFlushRest"));
		P.Number(TEXT("How often he burps after a meal"), TEXT("%"), "GurgleBurps", 5, 0, 100, 0, [] { return FGurgle::Burps; }, [](double V) { FGurgle::Burps = V; }).Starts(25);
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
