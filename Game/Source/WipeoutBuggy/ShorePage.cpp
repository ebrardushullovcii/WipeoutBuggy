// The page of the F1 menu for what the five newest towers have in common.
#include "ShoreTry.h"

namespace ShorePage
{
	static ATowerActor* Closest(const ARoundGame* R)
	{
		ATowerActor* Best = nullptr;
		if (R && R->Car()) for (ATowerActor* T : R->AllTowers()) if (FShore::Is(T->Info->Name) && (!Best || FVector::Dist2D(T->GetActorLocation(), R->Car()->GetActorLocation()) < FVector::Dist2D(Best->GetActorLocation(), R->Car()->GetActorLocation()))) Best = T;
		return Best;
	}

	static FTunePageMaker Shore(TEXT("New towers"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static const TCHAR* const None = TEXT("Put one of the five somewhere first");
		P.Action(TEXT("Its best trick, right now"), [Me] { ShoreTry::Ask(Me, NAME_None, "Moment", None); }, [Me] { const ATowerActor* T = Closest(TowerTry::Round(Me->World())); return T ? FString::Printf(TEXT("%s is closest"), *T->Info->DisplayName) : FString(TEXT("None of the five is here")); });
		P.Action(TEXT("Put all five on the closest squares, for free"), [Me]
		{
			// FreeTower replaces what stands on the square, so these wait for free ones.
			ARoundGame* R = TowerTry::Round(Me->World());
			if (!R || !R->Car()) return;
			for (const FName Type : { FName("UrchinNursery"), FName("HermitCrab"), FName("ShirtCannon"), FName("Signpost"), FName("Bank") })
			{
				int32 Best = INDEX_NONE;
				const auto Away = [R](int32 i) { return FVector::DistSquared2D(R->Map().Sites[i].Where, R->Car()->GetActorLocation()); };
				for (int32 i = 0; i < R->Map().Sites.Num(); ++i) if (!R->TowerAt(i) && !R->IsCrowded(i, Type) && R->Fits(i, Type) && (Best == INDEX_NONE || Away(i) < Away(Best))) Best = i;
				const FTowerInfo* I = FGameData::Get().Tower(Type);
				if (Best == INDEX_NONE || !I) continue;
				const int32 Had = R->Xp;
				R->Xp = FMath::Max(Had, 0) + I->BuildXp;
				R->Build(Best, Type);
				R->Xp = Had;
			}
		});
		P.Action(TEXT("Knock the closest one out"), [Me] { if (ATowerActor* T = Closest(TowerTry::Round(Me->World()))) T->HurtTower(1000000.f); else Me->Say(None); });
		P.Action(TEXT("Repair the closest one"), [Me] { ARoundGame* R = TowerTry::Round(Me->World()); if (ATowerActor* T = Closest(R)) { if (T->IsKnockedOut()) { T->Repair(); R->LinkTowers(); } } else Me->Say(None); });
		ShoreTry::Percent(P, TEXT("How hard all five hit"), "ShoreHits", FShore::Hits, 500);
		ShoreTry::Percent(P, TEXT("How often they do things"), "ShoreOften", FShore::Often, 500, 10);
		ShoreTry::Percent(P, TEXT("How far they reach"), "ShoreFar", FShore::Far, 300, 10);
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
