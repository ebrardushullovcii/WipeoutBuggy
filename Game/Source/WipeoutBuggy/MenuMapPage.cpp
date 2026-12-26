// -MenuTest=mappage: presses the lines of a map's F1 page that do something, one after the other, in a wave with a crowd on the road, with three pictures of each.
// It runs on the map that the level belongs to. -Press="hay|critics" takes only lines with one of these words in their name. -MapPage=Name takes another page.
#include "MenuTest.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/GameInstance.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Profile.h"
#include "RoadMap.h"
#include "RoundGame.h"
#include "TuneMenu.h"
#include "TunePanel.h"

void AMenuTest::FillMapPage()
{
	FString Asked, Title = Round->MapName().ToString();
	FParse::Value(FCommandLine::Get(), TEXT("Press="), Asked, false);
	FParse::Value(FCommandLine::Get(), TEXT("MapPage="), Title);
	TArray<FString> Words;
	Asked.ParseIntoArray(Words, TEXT("|"));
	// The page as the F1 menu fills it.
	FTunePage Page;
	Page.Panel = GetGameInstance()->GetSubsystem<UTunePanel>();
	for (const FTunePageMaker* M : FTunePageMaker::All()) if (Title == M->Name) M->Fill(Page, *Page.Panel);

	Stops = { { TEXT("start"), 1.5f, [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); Round->bEndlessHealth = true; }, [this] { return !Menu->IsOpen(); }, false } };
	int32 Count = 0;
	for (const FTuneLine& L : Page.Lines)
	{
		// Lines with a saved value are settings. What is left does something.
		if (!L.Press || !L.Key.IsNone() || L.bCareful) continue;
		if (Words.Num() && !Words.ContainsByPredicate([&L](const FString& W) { return L.Name.Contains(W); })) continue;
		const FString Pre = FString::Printf(TEXT("press_%02d_"), ++Count);
		Stops.Add({ Pre + TEXT("wave"), 1.5f, [this]
		{
			if (Round->GetPhase() != ERoundPhase::Fighting) { Round->StartWave(); Round->SkipQueue(); }
			const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f; const FVector2f P = R.At(From), F = -R.Forward(From);
			Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
			for (int32 i = Round->SurfersLeft(); i < 30; ++i) Round->Crowd()->Spawn("Surfer", 0, FMath::Max(From - 30.f - i / 5 * 1.6f, 4.f), (i % 5 - 2) * 95.f, 1.f, 0.f);
		}, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false });
		Stops.Add({ Pre + TEXT("a"), 1.5f, [Do = L.Press, Pressed = L.Name] { UE_LOG(LogTemp, Display, TEXT("MENU: presses %s"), *Pressed); Do(); }, nullptr });
		Stops.Add({ Pre + TEXT("b"), 2.5f, nullptr, nullptr });
		Stops.Add({ Pre + TEXT("c"), 4.f, nullptr, nullptr });
	}
	Stops.Add({ TEXT("pressed"), .5f, nullptr, [Count] { UE_LOG(LogTemp, Display, TEXT("MENU: %d lines pressed"), Count); return Count > 0; }, false });
}
