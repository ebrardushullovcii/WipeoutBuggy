// The page of the F1 menu for the six small surprises: start each one, go and watch it, and every number from data/surprises.csv.
#include "Crowd.h"
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "Surprises.h"
#include "TankHats.h"
#include "TunePanel.h"

namespace SmallSurprisesPage
{
	static ARoundGame* Game(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static bool Shown(UWorld* W) { return ASurprises::Of(Game(W)) != nullptr; }

	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits)
	{
		const FDataRow* R = FGameData::Get().Table("surprises").Find(Name);
		P.Number(Text, Unit, FName(*(TEXT("Surprise") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(ASurprises::Num(Name)); }, [Name](double V) { ASurprises::SetNum(Name, float(V)); }).Starts(R ? R->Num("Value") : Least);
	}

	struct FOne { ESmall Which; const TCHAR* Start; const TCHAR* On; const TCHAR* Key; };
	static const FOne Six[] =
	{
		{ ESmall::Lunch, TEXT("Lunch Break (Coast): start it now"), TEXT("Lunch Break: in the game"), TEXT("SmallOnLunch") },
		{ ESmall::Gulls, TEXT("Gull Heist (Coast): start it now"), TEXT("Gull Heist: in the game"), TEXT("SmallOnGulls") },
		{ ESmall::Mirage, TEXT("Mirage (Redwater): start it now"), TEXT("Mirage: in the game"), TEXT("SmallOnMirage") },
		{ ESmall::Derby, TEXT("Tumbleweed Derby (Redwater): start it now"), TEXT("Tumbleweed Derby: in the game"), TEXT("SmallOnDerby") },
		{ ESmall::Inspection, TEXT("Safety Inspection (Dam): start it now"), TEXT("Safety Inspection: in the game"), TEXT("SmallOnInspection") },
		{ ESmall::Burps, TEXT("The Plughole burps (Dam): start it now"), TEXT("The Plughole burps: in the game"), TEXT("SmallOnBurps") },
	};

	static FTunePageMaker Lines(TEXT("Small surprises"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Game(Me->World()); };
		const auto Go = [G, Me](ESmall Which)
		{
			ARoundGame* R = G();
			if (const ASurprises* S = ASurprises::Of(R); S && !S->Small.GoTo(*R, Which)) Me->Say(TEXT("That place is on another map"));
		};

		P.Switch(TEXT("Small surprises: in the game"), "SmallOn", [] { return FSmallSurprises::bOn; }, [](bool b) { FSmallSurprises::bOn = b; }).Starts(1);
		P.Action(TEXT("Small surprises: end the one that runs"), [G] { ARoundGame* R = G(); if (ASurprises* S = ASurprises::Of(R)) S->Small.StopNow(*R); },
			[G] { ARoundGame* R = G(); const ASurprises* S = ASurprises::Of(R); return S ? S->Small.Told(*R) : FString(); });
		for (const FOne& O : Six)
			P.Action(O.Start, [G, Me, Which = O.Which] { ARoundGame* R = G(); if (ASurprises* S = ASurprises::Of(R)) Me->Say(S->Small.StartNow(*R, Which)); });
		P.Action(TEXT("Gull Heist: take me to the nest"), [Go] { Go(ESmall::Gulls); });
		P.Action(TEXT("Mirage: take me to the lake"), [Go] { Go(ESmall::Mirage); });
		P.Action(TEXT("The Plughole burps: take me to the Plughole"), [Go] { Go(ESmall::Burps); });
		for (const FOne& O : Six)
			P.Switch(O.On, O.Key, [i = (int32)O.Which] { return FSmallSurprises::On[i]; }, [i = (int32)O.Which](bool b) { FSmallSurprises::On[i] = b; }).Starts(1);
		Line(P, TEXT("Small surprises: the first one comes in wave"), TEXT(""), "SmallFirstWave", 1, 1, 30, 0);
		Line(P, TEXT("Small surprises: the second one comes in wave"), TEXT(""), "SmallSecondWave", 1, 1, 30, 0);
		Line(P, TEXT("Small surprises: so long into the wave"), TEXT("s"), "SmallStartSeconds", 1, 0, 60, 0);

		Line(P, TEXT("Lunch Break: they sit and eat for"), TEXT("s"), "LunchSeconds", 0.5, 2, 30, 1);

		P.Switch(TEXT("Gull Heist: an arrow points to the nest"), "SmallArrow", [] { return FSmallSurprises::bArrow; }, [](bool b) { FSmallSurprises::bArrow = b; }).Starts(1);
		Line(P, TEXT("Gull Heist: they carry off at most"), TEXT("XP"), "GullXp", 5, 1, 400, 0);
		Line(P, TEXT("Gull Heist: gulls"), TEXT(""), "GullCount", 1, 1, 40, 0);
		Line(P, TEXT("Gull Heist: they fly"), TEXT("m/s"), "GullSpeed", 1, 5, 60, 0);
		Line(P, TEXT("Gull Heist: time to ram the nest"), TEXT("s"), "GullSeconds", 1, 5, 90, 0);
		Line(P, TEXT("Gull Heist: the nest gives back"), TEXT("times"), "GullBack", 0.25, 0, 10, 2);
		Line(P, TEXT("Gull Heist: never rammed, the gulls keep"), TEXT("share"), "GullKeep", 0.05, 0, 1, 2);

		Line(P, TEXT("Mirage: surfers see it from"), TEXT("m"), "MirageMetres", 2, 10, 100, 0);
		Line(P, TEXT("Mirage: so many run to it"), TEXT(""), "MirageCount", 1, 1, 80, 0);
		Line(P, TEXT("Mirage: the lake stays"), TEXT("s"), "MirageSeconds", 1, 3, 60, 0);
		Line(P, TEXT("Mirage: heads stay in the sand"), TEXT("s"), "MirageStuckSeconds", 0.5, 0.5, 30, 1);
		Line(P, TEXT("Mirage: the hot air shimmers"), TEXT("times"), "MirageHaze", 0.1, 0, 5, 1);

		Line(P, TEXT("Tumbleweed Derby: balls"), TEXT(""), "DerbyCount", 5, 1, 120, 0);
		Line(P, TEXT("Tumbleweed Derby: the wind blows"), TEXT("s"), "DerbySeconds", 1, 5, 90, 0);
		Line(P, TEXT("Tumbleweed Derby: they roll"), TEXT("m/s"), "DerbySpeed", 0.5, 2, 30, 1);
		Line(P, TEXT("Tumbleweed Derby: size"), TEXT("times"), "DerbySize", 0.1, 0.5, 4, 1);
		Line(P, TEXT("Tumbleweed Derby: XP for a bump"), TEXT("XP"), "DerbyXp", 1, 0, 50, 0);

		Line(P, TEXT("Safety Inspection: they queue for"), TEXT("s"), "InspectionSeconds", 1, 3, 60, 0);
		Line(P, TEXT("Safety Inspection: so many queue"), TEXT(""), "InspectionCount", 1, 1, 60, 0);
		Line(P, TEXT("Safety Inspection: a hard hat stops this share of the damage"), TEXT(""), "InspectionHelps", 0.05, 0, 0.95, 2);
		P.Action(TEXT("Safety Inspection: hard hats for all walking surfers, or take them off"), [G, Me]
		{
			ARoundGame* R = G();
			if (!R || !R->Crowd()) return;
			static bool bWorn = false;
			if (!SmallCrowd::bHooked) { Me->Say(TEXT("The crowd can't carry them yet")); return; }
			bWorn = !bWorn;
			for (FSurfer& S : R->Crowd()->Surfers) if (!S.bDead && S.Kind == 0) SmallCrowd::Carry(S, SmallCrowd::HardHat, bWorn);
		});
		P.Action(TEXT("Safety Inspection: beaten in the queue so far, for the tank's hard hat"), [] {}, [] { return FString::FromInt(FTankHats::Queued); });

		Line(P, TEXT("The Plughole burps: things that fly out"), TEXT(""), "BurpCount", 1, 1, 40, 0);
		Line(P, TEXT("The Plughole burps: one every"), TEXT("s"), "BurpEverySeconds", 0.1, 0.1, 5, 1);
		Line(P, TEXT("The Plughole burps: they fly for"), TEXT("s"), "BurpFlySeconds", 0.2, 1, 10, 1);
		Line(P, TEXT("The Plughole burps: the shadow shows this long before"), TEXT("s"), "BurpWarnSeconds", 0.1, 0.2, 5, 1);
		Line(P, TEXT("The Plughole burps: hits everybody within"), TEXT("m"), "BurpMetres", 0.5, 1, 15, 1);
		Line(P, TEXT("The Plughole burps: damage, as a share of a basic surfer"), TEXT(""), "BurpDamage", 0.05, 0, 5, 2);
	}, Shown);
}
