// Dustin's page of the F1 menu: call him, scatter stars, and every number from data/surprises.csv.
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "TunePanel.h"

namespace DustinPage
{
	static ARoundGame* Game(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static bool Shown(UWorld* W) { return ASurprises::Of(Game(W)) != nullptr; }
	static int32 Clip = 0;

	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits)
	{
		const FDataRow* R = FGameData::Get().Table("surprises").Find(Name);
		P.Number(Text, Unit, FName(*(TEXT("Surprise") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(ASurprises::Num(Name)); }, [Name](double V) { ASurprises::SetNum(Name, float(V)); }).Starts(R ? R->Num("Value") : Least);
	}

	static FTunePageMaker Lines(TEXT("Dustin, the XP vacuum"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Game(Me->World()); };
		const auto Do = [G](TFunction<void(FDustin&, ARoundGame&)> What) { return TFunction<void()>([G, What] { ARoundGame* R = G(); if (ASurprises* S = ASurprises::Of(R)) What(S->Dustin, *R); }); };
		const auto Tell = [G](FString (FDustin::*What)(const ARoundGame&) const) { return TFunction<FString()>([G, What] { const ARoundGame* R = G(); const ASurprises* S = ASurprises::Of(R); return S ? (S->Dustin.*What)(*R) : FString(); }); };

		P.Switch(TEXT("In the game"), "DustinOn", [] { return FDustin::bOn; }, [](bool b) { FDustin::bOn = b; }).Starts(1);
		P.Switch(TEXT("On the car he never hides the road ahead"), "DustinLow", [] { return FDustin::bLow; }, [](bool b) { FDustin::bLow = b; }).Starts(1);
		P.Action(TEXT("Put him 25 m ahead"), Do([](FDustin& D, ARoundGame& R) { D.PutAhead(R); }), Tell(&FDustin::Told));
		P.Action(TEXT("Let him come where he would by himself"), Do([](FDustin& D, ARoundGame& R) { D.PutSomewhere(R); }));
		P.Action(TEXT("Suck in all XP, right now"), Do([](FDustin& D, ARoundGame& R) { D.FetchNow(R); }), Tell(&FDustin::ToldXp));
		P.Action(TEXT("Scatter 100 stars over the roads"), Do([](FDustin&, ARoundGame& R) { FDustin::Scatter(R, 100); }), [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%d lie there"), R ? R->Stars().Num() : 0); });
		P.Action(TEXT("Take him away"), Do([](FDustin& D, ARoundGame&) { D.TakeAway(); }));
		P.Choice(TEXT("Show this in front of the car (Enter)"), NAME_None, [] { return FDustin::ClipNames(); }, [] { return Clip; }, [](int32 i) { Clip = i; })
			.OnEnter(Do([](FDustin& D, ARoundGame& R) { D.ShowClip(R, Clip); }));
		P.Switch(TEXT("An arrow points to him"), "DustinArrow", [] { return FDustin::bArrow; }, [](bool b) { FDustin::bArrow = b; }).Starts(1);
		Line(P, TEXT("First wave he can come in"), TEXT(""), "DustinFirstWave", 1, 1, 30, 0);
		Line(P, TEXT("Waves without him after a visit"), TEXT(""), "DustinRest", 1, 0, 30, 0);
		Line(P, TEXT("How likely he comes in each wave after that"), TEXT(""), "DustinChance", 0.05, 0, 1, 2);
		Line(P, TEXT("Waits for you"), TEXT("s"), "DustinStaySeconds", 5, 5, 300, 0);
		Line(P, TEXT("Sucks for"), TEXT("s"), "DustinSuckSeconds", 0.25, 0.5, 12, 2);
		Line(P, TEXT("Share of the faded XP that comes back"), TEXT(""), "DustinFadedShare", 0.05, 0, 2, 2);
		Line(P, TEXT("Size"), TEXT("times"), "DustinSize", 0.1, 0.3, 3, 1);
		// His little ones, who pull in what lies around them.
		const auto Few = [G](TFunction<void(FLittleDustins&, ARoundGame&)> What) { return TFunction<void()>([G, What] { ARoundGame* R = G(); if (ASurprises* S = ASurprises::Of(R)) What(S->Little, *R); }); };
		P.Switch(TEXT("Little ones: in the game"), "LittleOn", [] { return FLittleDustins::bOn; }, [](bool b) { FLittleDustins::bOn = b; }).Starts(1);
		P.Action(TEXT("Little ones: put one 25 m ahead"), Few([](FLittleDustins& L, ARoundGame& R) { L.PutAhead(R); }), [G] { const ARoundGame* R = G(); const ASurprises* S = ASurprises::Of(R); return S ? S->Little.Told(*R) : FString(); });
		P.Action(TEXT("Little ones: let one come where it would by itself"), Few([](FLittleDustins& L, ARoundGame& R) { L.PutSomewhere(R); }));
		P.Action(TEXT("Little ones: take all away"), Few([](FLittleDustins& L, ARoundGame&) { L.TakeAway(); }));
		Line(P, TEXT("Little ones: how many in a round"), TEXT(""), "LittlePerRound", 1, 0, 60, 0);
		Line(P, TEXT("Little ones: first wave"), TEXT(""), "LittleFirstWave", 1, 1, 30, 0);
		Line(P, TEXT("Little ones: from this wave on two at once"), TEXT(""), "LittleTwoFromWave", 1, 1, 60, 0);
		Line(P, TEXT("Little ones: wait for you"), TEXT("s"), "LittleStaySeconds", 5, 5, 300, 0);
		Line(P, TEXT("Little ones: pull in every star within"), TEXT("m"), "LittleMetres", 10, 10, 500, 0);
		Line(P, TEXT("Little ones: size"), TEXT("times"), "LittleSize", 0.05, 0.2, 2, 2);
		P.Switch(TEXT("Gulls drop stranded XP stars on the nearest reachable ground"), "BirdStarLanding", [] { return FXpDrop::bBirdLanding; }, [](bool b) { FXpDrop::bBirdLanding = b; }).Starts(1).EveryCar();
		P.Number(TEXT("A surfer's star is worth so much of its usual XP (below 0: what the difficulty says)"), TEXT("%"), "StarXp", 1, -1, 300, 0, [] { return ARoundGame::StarXpFor < 0.f ? -1. : ARoundGame::StarXpFor * 100.; }, [](double V) { ARoundGame::StarXpFor = V < 0. ? -1.f : float(V / 100.); }).Starts(-1).EveryCar();
	}, Shown);
}
