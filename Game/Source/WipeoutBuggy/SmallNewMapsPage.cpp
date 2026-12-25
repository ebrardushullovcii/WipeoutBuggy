// The page of the F1 menu for the small surprises of the five new maps: start each one, go and watch it, and every number of theirs from data/surprises.csv.
// The waves they come in and the switch for all small surprises are on the page "Small surprises".
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SmallShapes.h"
#include "SmallSurprises.h"
#include "Surprises.h"
#include "TunePanel.h"

namespace SmallNewMapsPage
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
	static const FOne All[] =
	{
		{ ESmall::Mice, TEXT("Crater Mice (Moon): start it now"), TEXT("Crater Mice: in the game"), TEXT("SmallOnMice") },
		{ ESmall::Cow, TEXT("Return to Sender (Corn): start it now"), TEXT("Return to Sender: in the game"), TEXT("SmallOnCow") },
		{ ESmall::Soup, TEXT("Soup to Go (Ski): start it now"), TEXT("Soup to Go: in the game"), TEXT("SmallOnSoup") },
		{ ESmall::Goose, TEXT("Goose Control (Airport): start it now"), TEXT("Goose Control: in the game"), TEXT("SmallOnGoose") },
		{ ESmall::Towels, TEXT("Reserved (Ship): start it now"), TEXT("Reserved: in the game"), TEXT("SmallOnTowels") },
		{ ESmall::Ducks, TEXT("Abandon Pool! (Ship): start it now"), TEXT("Abandon Pool!: in the game"), TEXT("SmallOnDucks") },
		{ ESmall::Butter, TEXT("Hot Buttered (Corn): start it now"), TEXT("Hot Buttered: in the game"), TEXT("SmallOnButter") },
		{ ESmall::Boards, TEXT("Boarding Denied (Airport): start it now"), TEXT("Boarding Denied: in the game"), TEXT("SmallOnBoards") },
		{ ESmall::Floss, TEXT("Mint Condition (Moon): start it now"), TEXT("Mint Condition: in the game"), TEXT("SmallOnFloss") },
		{ ESmall::Lift, TEXT("Loose Change (Ski): start it now"), TEXT("Loose Change: in the game"), TEXT("SmallOnLift") },
	};

	static FTunePageMaker Lines(TEXT("Small surprises: new maps"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Game(Me->World()); };

		// Each one starts on any map and in any wave, so nobody has to play to wave 9 on the moon to see a mouse.
		for (const FOne& O : All)
			P.Action(O.Start, [G, Me, Which = O.Which] { ARoundGame* R = G(); if (ASurprises* S = ASurprises::Of(R)) Me->Say(S->Small.StartNow(*R, Which)); },
				[G, Which = O.Which] { const ASurprises* S = ASurprises::Of(G()); return S && S->Small.IsStandIn(Which) ? FString(TEXT("plain shapes, its models aren't in yet")) : FString(); });
		P.Action(TEXT("End the one that runs"), [G] { ARoundGame* R = G(); if (ASurprises* S = ASurprises::Of(R)) S->Small.StopNow(*R); },
			[G] { ARoundGame* R = G(); const ASurprises* S = ASurprises::Of(R); return S ? S->Small.Told(*R) : FString(); });
		P.Action(TEXT("Take me to the one that runs"), [G, Me] { ARoundGame* R = G(); if (const ASurprises* S = ASurprises::Of(R); S && !S->Small.GoToRunning(*R)) Me->Say(TEXT("None of them runs right now")); });
		P.Switch(TEXT("Plain shapes instead of their models, from the next start on"), "SmallPlainShapes", [] { return FSmallShapes::bAlways; }, [](bool b) { FSmallShapes::bAlways = b; }).Starts(0);
		P.Switch(TEXT("An arrow points to the one that runs"), "SmallArrowNew", [] { return FSmallSurprises::bArrowNew; }, [](bool b) { FSmallSurprises::bArrowNew = b; }).Starts(1);
		for (const FOne& O : All)
			P.Switch(O.On, O.Key, [i = (int32)O.Which] { return FSmallSurprises::On[i]; }, [i = (int32)O.Which](bool b) { FSmallSurprises::On[i] = b; }).Starts(1);

		Line(P, TEXT("Crater Mice: they keep at it for"), TEXT("s"), "MiceSeconds", 1, 4, 60, 0);
		Line(P, TEXT("Crater Mice: mice"), TEXT(""), "MiceCount", 1, 1, 8, 0);
		Line(P, TEXT("Crater Mice: XP for a tapped helmet"), TEXT("XP"), "MiceXp", 1, 0, 100, 0);
		Line(P, TEXT("Crater Mice: a mouse stays up for"), TEXT("s"), "MiceUpSeconds", 0.1, 0.3, 10, 1);
		Line(P, TEXT("Crater Mice: and down for"), TEXT("s"), "MiceDownSeconds", 0.1, 0.1, 10, 1);
		Line(P, TEXT("Crater Mice: the car taps a helmet from"), TEXT("m"), "MiceTapMetres", 0.1, 1, 8, 1);
		Line(P, TEXT("Crater Mice: from one hole to the next"), TEXT("m"), "MiceApartMetres", 1, 4, 40, 0);

		Line(P, TEXT("Return to Sender: all of it takes"), TEXT("s"), "CowSeconds", 1, 5, 60, 0);
		Line(P, TEXT("Return to Sender: the cow falls for"), TEXT("s"), "CowFallSeconds", 0.5, 1, 30, 1);
		Line(P, TEXT("Return to Sender: the UFO hovers at"), TEXT("m"), "CowHighMetres", 1, 6, 80, 0);
		Line(P, TEXT("Return to Sender: the circle is this wide, from its middle"), TEXT("m"), "CowCircleMetres", 0.5, 1, 20, 1);
		Line(P, TEXT("Return to Sender: the circle appears this far ahead"), TEXT("m"), "CowAwayMetres", 1, 10, 100, 0);
		Line(P, TEXT("Return to Sender: XP for bouncing her back"), TEXT("XP"), "CowXp", 5, 0, 400, 0);

		Line(P, TEXT("Soup to Go: the soup lasts"), TEXT("s"), "SoupSeconds", 1, 2, 60, 0);
		Line(P, TEXT("Soup to Go: share of the car's health it brings back"), TEXT(""), "SoupHeal", 0.05, 0, 1, 2);
		Line(P, TEXT("Soup to Go: the dog skis at"), TEXT("m/s"), "SoupDogSpeed", 0.5, 2, 30, 1);
		Line(P, TEXT("Soup to Go: the car has to come this close"), TEXT("m"), "SoupReachMetres", 0.1, 1, 10, 1);
		Line(P, TEXT("Soup to Go: he comes by this far ahead"), TEXT("m"), "SoupLeadMetres", 1, 8, 80, 0);

		Line(P, TEXT("Goose Control: all of it takes"), TEXT("s"), "GooseSeconds", 1, 4, 60, 0);
		Line(P, TEXT("Goose Control: surfers in his flight"), TEXT(""), "GooseFlight", 1, 0, 8, 0);
		Line(P, TEXT("Goose Control: he stands this far ahead"), TEXT("m"), "GooseAwayMetres", 1, 10, 100, 0);
		Line(P, TEXT("Goose Control: under a wand means this close to it"), TEXT("m"), "GooseReachMetres", 0.1, 0.5, 10, 1);
		Line(P, TEXT("Goose Control: he calls surfers from this far"), TEXT("m"), "GooseCallMetres", 1, 5, 150, 0);
		Line(P, TEXT("Goose Control: the flight runs this many times its usual speed"), TEXT("x"), "GooseSpeed", 0.1, 0.5, 3, 1);

		Line(P, TEXT("Reserved: all of it takes"), TEXT("s"), "ReservedSeconds", 1, 3, 60, 0);
		Line(P, TEXT("Reserved: loungers"), TEXT(""), "ReservedCount", 1, 1, 8, 0);
		Line(P, TEXT("Reserved: surfers this close to the car get one"), TEXT("m"), "ReservedCallMetres", 1, 5, 150, 0);
		Line(P, TEXT("Reserved: the car clips a lounger from"), TEXT("m"), "ReservedReachMetres", 0.1, 0.5, 10, 1);
		Line(P, TEXT("Reserved: a bundle rolls at"), TEXT("m/s"), "ReservedRollSpeed", 1, 1, 40, 0);
		Line(P, TEXT("Reserved: and for"), TEXT("s"), "ReservedRollSeconds", 0.1, 0.1, 5, 1);
		Line(P, TEXT("Reserved: how far back a sunbather leans"), TEXT("deg"), "ReservedLeanDegrees", 1, -90, 90, 0);

		Line(P, TEXT("Abandon Pool!: all of it takes"), TEXT("s"), "PoolSeconds", 1, 4, 60, 0);
		Line(P, TEXT("Abandon Pool!: XP for the straggler"), TEXT("XP"), "PoolXp", 5, 0, 300, 0);
		Line(P, TEXT("Abandon Pool!: the car nudges him from"), TEXT("m"), "PoolReachMetres", 0.1, 0.5, 10, 1);
		Line(P, TEXT("Abandon Pool!: the parade is this far ahead"), TEXT("m"), "PoolAwayMetres", 1, 10, 100, 0);
		Line(P, TEXT("Abandon Pool!: its circle is this wide, from the middle"), TEXT("m"), "PoolRingMetres", 0.5, 3, 20, 1);
		Line(P, TEXT("Abandon Pool!: the ducks march at"), TEXT("m/s"), "PoolWalkSpeed", 0.1, 0.2, 10, 1);

		Line(P, TEXT("Hot Buttered: all of it takes"), TEXT("s"), "ButteredSeconds", 1, 4, 60, 0);
		Line(P, TEXT("Hot Buttered: cobs"), TEXT(""), "ButteredCobs", 1, 1, 6, 0);
		Line(P, TEXT("Hot Buttered: from one cob to the next"), TEXT("m"), "ButteredApartMetres", 1, 3, 40, 0);
		Line(P, TEXT("Hot Buttered: the first stands this far ahead"), TEXT("m"), "ButteredLeadMetres", 1, 8, 80, 0);
		Line(P, TEXT("Hot Buttered: the car clips a cob from"), TEXT("m"), "ButteredReachMetres", 0.1, 0.5, 10, 1);
		Line(P, TEXT("Hot Buttered: the popcorn reaches"), TEXT("m"), "ButteredBlastMetres", 0.5, 1, 15, 1);
		Line(P, TEXT("Hot Buttered: it costs this share of an ordinary surfer's health"), TEXT(""), "ButteredDamage", 0.05, 0, 3, 2);

		Line(P, TEXT("Boarding Denied: all of it takes"), TEXT("s"), "DeniedSeconds", 1, 4, 60, 0);
		Line(P, TEXT("Boarding Denied: the gate stands this far ahead"), TEXT("m"), "DeniedLeadMetres", 1, 8, 80, 0);
		Line(P, TEXT("Boarding Denied: the boards fly at"), TEXT("m/s"), "DeniedBoardSpeed", 1, 4, 60, 0);
		Line(P, TEXT("Boarding Denied: and for"), TEXT("s"), "DeniedBoardSeconds", 0.1, 0.2, 3, 1);
		Line(P, TEXT("Boarding Denied: a board costs this share of an ordinary surfer's health"), TEXT(""), "DeniedDamage", 0.05, 0, 3, 2);

		Line(P, TEXT("Mint Condition: all of it takes"), TEXT("s"), "MintSeconds", 1, 4, 60, 0);
		Line(P, TEXT("Mint Condition: surfers who wait at the floss"), TEXT(""), "MintCount", 1, 0, 8, 0);
		Line(P, TEXT("Mint Condition: the twang flings them back"), TEXT("m"), "MintBackMetres", 1, 0, 40, 0);
		Line(P, TEXT("Mint Condition: the floss is this far ahead"), TEXT("m"), "MintLeadMetres", 1, 8, 80, 0);
		Line(P, TEXT("Mint Condition: it stops surfers from this far"), TEXT("m"), "MintCallMetres", 1, 5, 150, 0);

		Line(P, TEXT("Loose Change: all of it takes"), TEXT("s"), "LooseSeconds", 1, 4, 60, 0);
		Line(P, TEXT("Loose Change: riders the chair catches"), TEXT(""), "LooseCount", 1, 1, 3, 0);
		Line(P, TEXT("Loose Change: XP from each rider's pockets"), TEXT("XP"), "LooseXp", 1, 0, 100, 0);
		Line(P, TEXT("Loose Change: beneath a rider means this close"), TEXT("m"), "LooseReachMetres", 0.1, 0.5, 10, 1);
		Line(P, TEXT("Loose Change: the chair catches surfers from this far"), TEXT("m"), "LooseCallMetres", 5, 5, 400, 0);
		Line(P, TEXT("Loose Change: it takes a chair at most this far from the car"), TEXT("m"), "LooseAwayMetres", 5, 10, 400, 0);
	}, Shown);
}
