#pragma once

#include "CoreMinimal.h"
#include "BuggyPawn.h"
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"

/** What every page about a single tower starts with: pick its tiers, put it down for free, and drive there. */
namespace TowerTry
{
	inline ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}

	inline ATowerActor* Closest(const ARoundGame* R, FName Type)
	{
		ATowerActor* Best = nullptr;
		if (R && R->Car()) for (ATowerActor* T : R->AllTowers()) if (T->Info->Name == Type && (!Best || FVector::Dist2D(T->GetActorLocation(), R->Car()->GetActorLocation()) < FVector::Dist2D(Best->GetActorLocation(), R->Car()->GetActorLocation()))) Best = T;
		return Best;
	}

	/** The first path, the tier on it, and the tier of the other one. */
	struct FPick { int32 Main = 0, Tier = 0, Side = 0; };

	/** Mine has to live as long as the menu, so make it static. */
	inline void Start(FTunePage& P, UTunePanel& Panel, FName Type, const TCHAR* PathA, const TCHAR* PathB, FPick& Mine)
	{
		UTunePanel* Me = &Panel;
		FPick* I = &Mine;
		P.Choice(TEXT("Path"), NAME_None, [PathA, PathB] { return TArray<FString>{ PathA, PathB }; }, [I] { return I->Main; }, [I](int32 V) { I->Main = V; });
		P.Number(TEXT("Tier"), TEXT(""), NAME_None, 1, 0, 6, 0, [I] { return I->Tier; }, [I](double V) { I->Tier = FMath::RoundToInt(V); }).Starts(0);
		P.Number(TEXT("Other path's tier"), TEXT(""), NAME_None, 1, 0, 2, 0, [I] { return I->Side; }, [I](double V) { I->Side = FMath::RoundToInt(V); }).Starts(0);
		P.Action(TEXT("Put it on the closest square, for free"), [I, Me, Type] { if (ARoundGame* R = Round(Me->World())) R->FreeTower(Type, I->Main == 0 ? I->Tier : I->Side, I->Main == 0 ? I->Side : I->Tier); });
		P.Action(TEXT("Take me there"), [Me, Type]
		{
			const ARoundGame* R = Round(Me->World());
			const ATowerActor* T = Closest(R, Type);
			if (!T) { Me->Say(TEXT("Put it somewhere first")); return; }
			const FVector Way = T->GetActorRightVector(); // the models face +Y
			R->Car()->PlaceAt(T->GetActorLocation() + Way * 2600. + FVector(0, 0, 200), -Way, 0.f);
		});
	}
}
