// Which surprises came in a round, for the round's JSON ("surprises"): every small one with its wave and how long it ran,
// and how often the runaway chest ran and Dustin came. Harness only, reads and changes nothing.
// Needs -fno-access-control, like Rounds.cpp, because what runs is private to the surprises.
#pragma once
#include "Dom/JsonObject.h"
#include "RoundGame.h"
#include "Surprises.h"

struct FSurpriseWatch
{
	TArray<TSharedPtr<FJsonValue>> Small;
	ESmall Running = ESmall::Num;
	double Since = 0;
	int32 Wave = 0, ChestRuns = 0, ChestCaught = 0, DustinVisits = 0, DustinFetched = 0;
	bool bChestRan = false, bDustinHere = false, bDustinSucks = false;

	void See(ARoundGame* Game)
	{
		ASurprises* S = ASurprises::Of(Game);
		if (!S) return;
		const double Now = Game->Crowd()->Clock();
		if (S->Small.Running != Running)
		{
			if (Running != ESmall::Num)
			{
				const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
				O->SetStringField(TEXT("name"), S->Small.Title(Running)); O->SetNumberField(TEXT("wave"), Wave); O->SetNumberField(TEXT("seconds"), FMath::RoundToDouble((Now - Since) * 10.) / 10.);
				Small.Add(MakeShared<FJsonValueObject>(O));
			}
			Running = S->Small.Running; Since = Now; Wave = Game->Wave();
		}
		const bool bRuns = S->Chest.IsRunning();
		if (bRuns && !bChestRan) ++ChestRuns;
		if (bChestRan && !bRuns && S->Chest.State == FRunawayChest::EState::Lies) ++ChestCaught;
		bChestRan = bRuns;
		const bool bHere = S->Dustin.IsWaiting() || S->Dustin.IsSucking();
		if (bHere && !bDustinHere) ++DustinVisits;
		bDustinHere = bHere;
		if (S->Dustin.IsSucking() && !bDustinSucks) ++DustinFetched;
		bDustinSucks = S->Dustin.IsSucking();
	}

	bool Any() const { return Small.Num() || ChestRuns || DustinVisits; }
	TSharedRef<FJsonObject> Json() const
	{
		const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
		Out->SetArrayField(TEXT("small"), Small);
		Out->SetNumberField(TEXT("chest_ran"), ChestRuns); Out->SetNumberField(TEXT("chest_caught"), ChestCaught);
		Out->SetNumberField(TEXT("dustin_came"), DustinVisits); Out->SetNumberField(TEXT("dustin_fetched"), DustinFetched);
		return Out;
	}
};
