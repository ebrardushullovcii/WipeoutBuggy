#pragma once

#include "CoreMinimal.h"
#include "ShoreKit.h"
#include "TowerTry.h"

/** Lines that the F1 pages of the five newest towers have in common. */
namespace ShoreTry
{
	/** The closest one does this as soon as the fight goes on. */
	inline void Ask(UTunePanel* Me, FName Type, FName What, const TCHAR* None)
	{
		if (!FShore::Ask(TowerTry::Round(Me->World()), Type, What)) Me->Say(None);
	}

	inline void Percent(FTunePage& P, const TCHAR* Name, FName Key, float& Of, double Most, double Least = 0)
	{
		float* It = &Of;
		P.Number(Name, TEXT("%"), Key, 10, Least, Most, 0, [It] { return *It; }, [It](double V) { *It = V; }).Starts(100);
	}

	inline void Surfers(FTunePage& P, UTunePanel* Me, TFunction<FString()> Shows)
	{
		P.Action(TEXT("Put 25 surfers on the closest road"), [Me] { if (ARoundGame* R = TowerTry::Round(Me->World())) R->DropSurfers(25); }, MoveTemp(Shows));
	}
}
