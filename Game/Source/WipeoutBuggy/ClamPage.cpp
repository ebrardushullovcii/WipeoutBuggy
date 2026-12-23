// The page of the F1 menu for Clamantha.
#include "ClamAct.h"
#include "ShoreTry.h"

namespace ClamPage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Clam(TEXT("Clamantha"), 51, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static const TCHAR* const None = TEXT("Put her somewhere first");
		TowerTry::Start(P, Panel, "Bank", TEXT("Savings"), TEXT("Loan shark"), Pick);
		P.Action(TEXT("Fill the vault"), [Me] { ShoreTry::Ask(Me, "Bank", "Fill", None); }, [Me] { const ARoundGame* R = TowerTry::Round(Me->World()); return FString::Printf(TEXT("%d XP saved this round"), R ? FMath::RoundToInt(FClam::Saved(*R)) : 0); });
		P.Action(TEXT("Pay out now"), [Me] { ShoreTry::Ask(Me, "Bank", "Pay", None); }, [Me] { const ARoundGame* R = TowerTry::Round(Me->World()); return FString::Printf(TEXT("%d XP interest this round"), R ? FMath::RoundToInt(FClam::Earned(*R)) : 0); });
		P.Action(TEXT("Send the shark"), [Me] { ShoreTry::Ask(Me, "Bank", "Shark", None); });
		P.Choice(TEXT("Play one of her moves (Enter)"), NAME_None, [] { return FClam::Moves(); }, [] { return FClam::Move; }, [](int32 I) { FClam::Move = I; })
			.OnEnter([Me] { ShoreTry::Ask(Me, "Bank", "Move", None); });
		P.Choice(TEXT("How full she looks"), NAME_None, [] { return TArray<FString>{ TEXT("As full as she is"), TEXT("Empty"), TEXT("A few stars"), TEXT("Half full"), TEXT("Nearly full"), TEXT("Full") }; }, [] { return FClam::Pile + 1; }, [](int32 I) { FClam::Pile = I - 1; }).Starts(0);
		P.Action(TEXT("Her best trick, right now"), [Me] { ShoreTry::Ask(Me, "Bank", "Moment", None); });
		P.Action(TEXT("Drop 50 XP next to her"), [Me]
		{
			ARoundGame* R = TowerTry::Round(Me->World());
			const ATowerActor* T = TowerTry::Closest(R, "Bank");
			if (!T) { Me->Say(None); return; }
			// Out of your reach, so you can watch her wait until they nearly vanish.
			for (int32 i = 0; i < 10; ++i) { const float Q = 2.f * PI * i / 10.f; R->DropXp(T->GetActorLocation() + FVector(FMath::Cos(Q), FMath::Sin(Q), 0) * 1800. + FVector(0, 0, 80), 5.f); }
		}, [Me] { const ARoundGame* R = TowerTry::Round(Me->World()); return FString::Printf(TEXT("You can spend %d"), R ? FMath::Max(FClam::Purse(*R), 0) : 0); });
		ShoreTry::Surfers(P, Me, [] { return FString(); });
		ShoreTry::Percent(P, TEXT("Interest"), "ClamInterest", FClam::Interest, 1000);
		ShoreTry::Percent(P, TEXT("How much fits into the vault"), "ClamRoom", FClam::Room, 1000);
		P.Switch(TEXT("Credit"), "ClamCredit", [] { return FClam::bCredit; }, [](bool b) { FClam::bCredit = b; });
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
