// The page of the F1 menu for Tank Topps.
#include "ToppsAct.h"
#include "ShoreTry.h"

namespace ToppsPage
{
	static TowerTry::FPick Pick;
	/** Everybody a shirt fits at some tier, so all bosses are out. */
	static const TArray<FName>& Wearers()
	{
		static TArray<FName> L;
		if (L.IsEmpty()) for (const TPair<FName, FEnemyInfo>& E : FGameData::Get().Enemies) if (!E.Value.bBoss && E.Value.PushTaken >= 0.2f) L.Add(E.Key);
		return L;
	}

	static FTunePageMaker Topps(TEXT("Tank Topps"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static const TCHAR* const None = TEXT("Put him somewhere first");
		TowerTry::Start(P, Panel, "ShirtCannon", TEXT("Team spirit"), TEXT("Star signing"), Pick);
		P.Action(TEXT("A shirt for everyone near me"), [Me] { ShoreTry::Ask(Me, "ShirtCannon", "Shirts", None); }, [] { return FString::Printf(TEXT("%d shirts so far"), FTopps::Shirts); });
		P.Action(TEXT("His best trick, right now"), [Me] { ShoreTry::Ask(Me, "ShirtCannon", "Moment", None); }, [] { return FString::Printf(TEXT("%d bosses signed"), FTopps::Signed); });
		P.Choice(TEXT("Play one of his moves (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("Fire"), TEXT("Goal"), TEXT("Conduct the wave"), TEXT("Sign"), TEXT("Knocked out"), TEXT("Back on his feet"), TEXT("Idle") }; }, [] { return FTopps::Move; }, [](int32 I) { FTopps::Move = I; })
			.OnEnter([Me] { ShoreTry::Ask(Me, "ShirtCannon", "Move", None); });
		P.Choice(TEXT("Drop one in with a shirt on (Enter)"), NAME_None, [] { TArray<FString> L; for (const FName N : Wearers()) L.Add(FGameData::Get().Enemy(N).DisplayName); return L; }, [] { return FMath::Max(Wearers().Find(FTopps::Wearer), 0); }, [](int32 I) { if (Wearers().IsValidIndex(I)) FTopps::Wearer = Wearers()[I]; })
			.OnEnter([Me] { if (ARoundGame* R = TowerTry::Round(Me->World()); R && TowerTry::Closest(R, "ShirtCannon")) R->DropSurfers(1, FTopps::Wearer); ShoreTry::Ask(Me, "ShirtCannon", "Dress", None); });
		P.Action(TEXT("Make one of the team the captain"), [Me] { ShoreTry::Ask(Me, "ShirtCannon", "Captain", None); });
		P.Action(TEXT("All shirts shrink now"), [Me] { ShoreTry::Ask(Me, "ShirtCannon", "Shrink", None); });
		P.Action(TEXT("Sign the boss who's here, at any tier"), [Me] { ShoreTry::Ask(Me, "ShirtCannon", "SignNow", None); });
		ShoreTry::Surfers(P, Me, [] { return FString::Printf(TEXT("The team has beaten %d"), FTopps::Beaten); });
		ShoreTry::Percent(P, TEXT("How many are on the team"), "ToppsTeam", FTopps::Team, 500);
		ShoreTry::Percent(P, TEXT("How long a shirt lasts"), "ToppsLong", FTopps::Long, 500, 10);
		ShoreTry::Percent(P, TEXT("How hard the team hits"), "ToppsPower", FTopps::Power, 500);
		P.Number(TEXT("Most team members on the map"), TEXT(""), "ToppsMost", 5, 0, 100, 0, [] { return FTopps::Most; }, [](double V) { FTopps::Most = V; }).Starts(30);
		P.Switch(TEXT("One team member never changes back"), "ToppsForever", [] { return FTopps::bForever; }, [](bool b) { FTopps::bForever = b; });
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
