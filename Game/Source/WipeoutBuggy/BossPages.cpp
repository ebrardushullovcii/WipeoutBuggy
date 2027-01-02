// The pages of the F1 menu for the five bosses: a button for each of their moves and every number of data/boss_moves.csv.
// A new boss gets a page of its own in the same way, in this file or in any other.
#include "BossMoves.h"
#include "BuggyPawn.h"
#include "GameData.h"
#include "PhoneHeat.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace BossPages
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static bool HasRound(UWorld* W) { return Round(W) != nullptr; }

	/** The closest one does it now. With none around, one drops in ahead of the car and starts with it, without its entrance. */
	static void Do(UTunePanel* Me, FName Boss, EBossAct Move, const FString& Cant)
	{
		ARoundGame* R = Round(Me->World());
		if (!R || !R->Car() || R->IsOver()) { Me->Say(TEXT("Start a round first")); return; }
		const FVector At = R->Car()->GetActorLocation();
		FSurfer* S = R->Crowd()->BossNamed(Boss, At);
		if (!S)
		{
			R->DropSurfers(1, Boss);
			S = R->Crowd()->BossNamed(Boss, At);
			if (S && Move != EBossAct::Arrive) { S->Boss.Act = EBossAct::None; S->Boss.Wait[0] = 5.f; S->Boss.Wait[1] = 6.f; S->Boss.Wait[2] = 4.f; }
		}
		if (!S || !R->Crowd()->StartMove(*S, Move)) Me->Say(Cant);
		else if (R->IsBuilding()) Me->Say(TEXT("As soon as the wave starts"));
	}
	static void Move(FTunePage& P, UTunePanel& Panel, const TCHAR* Title, FName Boss, EBossAct What, const TCHAR* Cant = TEXT("Not possible right now"))
	{
		UTunePanel* Me = &Panel;
		const FString Sorry(Cant);
		P.Action(Title, [Me, Boss, What, Sorry] { Do(Me, Boss, What, Sorry); });
	}
	/** Another one ahead of the car, with its entrance, and how the closest one is doing. */
	static void Drop(FTunePage& P, UTunePanel& Panel, FName Boss)
	{
		P.Switch(TEXT("All five: show where attacks land"), "BossWarnings", [] { return FBossMoves::bWarnings; }, [](bool b) { FBossMoves::bWarnings = b; }).Starts(1);
		UTunePanel* Me = &Panel;
		P.Action(TEXT("Drop one in ahead of you"), [Me, Boss]
		{
			ARoundGame* R = Round(Me->World());
			if (R && !R->IsOver()) R->DropSurfers(1, Boss); else Me->Say(TEXT("Start a round first"));
		}, [Me, Boss]
		{
			ARoundGame* R = Round(Me->World());
			const FSurfer* S = R && R->Car() ? R->Crowd()->BossNamed(Boss, R->Car()->GetActorLocation()) : nullptr;
			return S ? FString::Printf(TEXT("%d%% health"), FMath::CeilToInt(100.f * S->Health / FMath::Max(S->MaxHealth, 1.f))) : FString();
		});
	}
	/** A number of the table. Show turns it into what people read, for example a share into percent. */
	static void Line(FTunePage& P, const TCHAR* Name, const TCHAR* Unit, const TCHAR* Row, double Step, double Least, double Most, int32 Digits, double Show = 1.0)
	{
		const FName R(Row);
		P.Number(Name, Unit, FName(*(FString(TEXT("Boss")) + Row)), Step, Least, Most, Digits, [R, Show] { return FBossMoves::Num(R) * Show; }, [R, Show](double V) { FBossMoves::Set(R, (float)(V / Show)); }).Starts(FBossMoves::Usual(R) * Show);
	}

	static FTunePageMaker Van(TEXT("Surf van"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		const FName N = "SurfVan";
		Drop(P, Panel, N);
		Move(P, Panel, TEXT("Opens the doors now"), N, EBossAct::DoorsOpen);
		Move(P, Panel, TEXT("Rams you now"), N, EBossAct::Warn);
		Line(P, TEXT("Seconds per load (two loads per stop)"), TEXT("s"), TEXT("SurfVan_DropEvery"), 0.5, 2, 30, 1);
		Line(P, TEXT("Surfers per load"), TEXT(""), TEXT("SurfVan_DropCount"), 1, 0, 20, 0);
		Line(P, TEXT("Rams every"), TEXT("s"), TEXT("SurfVan_ChargeEvery"), 1, 2, 60, 0);
		Line(P, TEXT("Only when you are this close"), TEXT("m"), TEXT("SurfVan_ChargeRange"), 5, 10, 100, 0);
		Line(P, TEXT("How fast it rams"), TEXT("m/s"), TEXT("SurfVan_ChargeSpeed"), 1, 5, 40, 0);
		Line(P, TEXT("Damage of the ram"), TEXT(""), TEXT("SurfVan_ChargeDamage"), 1, 0, 100, 0);
	}, HasRound);

	static FTunePageMaker Captain(TEXT("Kite captain"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		const FName N = "KiteCaptain";
		Drop(P, Panel, N);
		Move(P, Panel, TEXT("Flies to another road now"), N, EBossAct::Switch, TEXT("No other road ahead of him to fly to"));
		Move(P, Panel, TEXT("Swoops now"), N, EBossAct::Smash);
		Move(P, Panel, TEXT("Falls down now"), N, EBossAct::Fall);
		Line(P, TEXT("Changes roads every"), TEXT("s"), TEXT("KiteCaptain_SwitchEvery"), 1, 2, 60, 0);
		Line(P, TEXT("How much closer to the tank that brings him"), TEXT("m"), TEXT("KiteCaptain_SwitchForward"), 5, 0, 150, 0);
		Line(P, TEXT("How fast he flies over"), TEXT("m/s"), TEXT("KiteCaptain_SwitchSpeed"), 1, 3, 40, 0);
		Line(P, TEXT("Damage he takes in the air"), TEXT("%"), TEXT("KiteCaptain_AirArmor"), 5, 0, 100, 0, 100);
		Line(P, TEXT("How long he stays on the ground"), TEXT("s"), TEXT("KiteCaptain_DownSeconds"), 0.5, 3, 30, 1);
		Line(P, TEXT("Can't be brought down again for"), TEXT("s"), TEXT("KiteCaptain_DownRest"), 1, 0, 60, 0);
		Line(P, TEXT("Pause between swoops"), TEXT("s"), TEXT("KiteCaptain_StrikeEvery"), 0.5, 0, 30, 1);
		Line(P, TEXT("How far a swoop reaches"), TEXT("m"), TEXT("KiteCaptain_StrikeReach"), 0.5, 3, 25, 1);
		Line(P, TEXT("How wide a swoop is"), TEXT("m"), TEXT("KiteCaptain_StrikeWidth"), 0.5, 1, 25, 1);
	}, HasRound);

	static FTunePageMaker Giant(TEXT("Board giant"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		const FName N = "BoardGiant";
		Drop(P, Panel, N);
		Move(P, Panel, TEXT("Holds up the board now"), N, EBossAct::Shield);
		Move(P, Panel, TEXT("Smashes now"), N, EBossAct::Smash);
		Line(P, TEXT("Damage he takes from the front"), TEXT("%"), TEXT("BoardGiant_Shield"), 5, 0, 100, 0, 100);
		Line(P, TEXT("How wide the board protects him"), TEXT("°"), TEXT("BoardGiant_ShieldArc"), 10, 0, 360, 0);
		Line(P, TEXT("Pause between smashes"), TEXT("s"), TEXT("BoardGiant_StrikeEvery"), 0.5, 0, 30, 1);
		Line(P, TEXT("How far a smash reaches"), TEXT("m"), TEXT("BoardGiant_StrikeReach"), 0.5, 3, 30, 1);
		Line(P, TEXT("How wide a smash is"), TEXT("m"), TEXT("BoardGiant_StrikeWidth"), 0.2, 1, 25, 1);
	}, HasRound);

	static FTunePageMaker Shark(TEXT("Shark rider"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		const FName N = "SharkRider";
		Drop(P, Panel, N);
		Move(P, Panel, TEXT("Dives now"), N, EBossAct::Dive, TEXT("No room to come up again ahead of her"));
		Move(P, Panel, TEXT("Bites now"), N, EBossAct::Smash);
		Line(P, TEXT("Dives every"), TEXT("s"), TEXT("SharkRider_DiveEvery"), 1, 4, 60, 0);
		Line(P, TEXT("Out of reach under the ground for"), TEXT("s"), TEXT("SharkRider_DiveSeconds"), 0.5, 1.5, 15, 1);
		Line(P, TEXT("Finds towers this far away"), TEXT("m"), TEXT("SharkRider_PopReach"), 5, 0, 100, 0);
		Line(P, TEXT("Damage to the tower she comes up at"), TEXT(""), TEXT("SharkRider_PopDamage"), 5, 0, 500, 0);
		Line(P, TEXT("Pause between bites"), TEXT("s"), TEXT("SharkRider_StrikeEvery"), 0.5, 0, 30, 1);
		Line(P, TEXT("How far a bite reaches"), TEXT("m"), TEXT("SharkRider_StrikeReach"), 0.5, 3, 25, 1);
		Line(P, TEXT("How wide a bite is"), TEXT("m"), TEXT("SharkRider_StrikeWidth"), 0.5, 1, 25, 1);
		P.Switch(TEXT("The sand the shark bursts out of lies along the slope"), "PhoneLaySand", [] { return FPhoneLook::bLaySand; }, [](bool b) { FPhoneLook::bLaySand = b; }).Starts(1).EveryCar().Looks();
	}, HasRound);

	static FTunePageMaker King(TEXT("Surfer king"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		const FName N = "SurferKing";
		Drop(P, Panel, N);
		Move(P, Panel, TEXT("Sends a big wave now"), N, EBossAct::BigWave);
		Move(P, Panel, TEXT("Surfers jump off now"), N, EBossAct::Drop);
		Move(P, Panel, TEXT("Hits now"), N, EBossAct::Smash);
		Move(P, Panel, TEXT("Loses the next piece of his robe now"), N, EBossAct::Tantrum, TEXT("There is nothing left of his robe"));
		Line(P, TEXT("Big wave every"), TEXT("s"), TEXT("SurferKing_WaveEvery"), 1, 4, 60, 0);
		Line(P, TEXT("Big wave: how long he warns you"), TEXT("s"), TEXT("SurferKing_WaveWarning"), 0.25, 0.5, 8, 2);
		Line(P, TEXT("Big wave: how fast"), TEXT("m/s"), TEXT("SurferKing_WaveSpeed"), 1, 2, 40, 0);
		Line(P, TEXT("Big wave: starts this far ahead of him"), TEXT("m"), TEXT("SurferKing_WaveStart"), 1, 0, 30, 0);
		Line(P, TEXT("Big wave: how far it rolls"), TEXT("m"), TEXT("SurferKing_WaveReach"), 5, 5, 150, 0);
		Line(P, TEXT("Big wave: how wide"), TEXT("m"), TEXT("SurferKing_WaveWidth"), 1, 3, 40, 0);
		Line(P, TEXT("Big wave: damage to the car"), TEXT(""), TEXT("SurferKing_WaveDamage"), 1, 0, 100, 0);
		Line(P, TEXT("Big wave: damage to towers"), TEXT(""), TEXT("SurferKing_WaveKnock"), 5, 0, 500, 0);
		Line(P, TEXT("Big wave: how close to him towers feel it"), TEXT("m"), TEXT("SurferKing_WaveTowers"), 1, 0, 80, 0);
		Line(P, TEXT("Surfers jump off every"), TEXT("s"), TEXT("SurferKing_DropEvery"), 0.5, 2, 60, 1);
		Line(P, TEXT("Surfers per drop"), TEXT(""), TEXT("SurferKing_DropCount"), 1, 0, 40, 0);
		Line(P, TEXT("His robe tears below"), TEXT("% health"), TEXT("SurferKing_Step1"), 1, 0, 100, 0, 100);
		Line(P, TEXT("He gets angry below"), TEXT("% health"), TEXT("SurferKing_Step2"), 1, 0, 100, 0, 100);
		Line(P, TEXT("Angry: big wave every"), TEXT("s"), TEXT("SurferKing_AngryWave"), 1, 4, 60, 0);
		Line(P, TEXT("Angry: how many jump off"), TEXT(""), TEXT("SurferKing_AngryDrop"), 1, 0, 40, 0);
		Line(P, TEXT("Your hits on the plug behind him"), TEXT("x"), TEXT("SurferKing_Plug"), 0.25, 0, 10, 2);
		Line(P, TEXT("Pause between hits at the car"), TEXT("s"), TEXT("SurferKing_StrikeEvery"), 0.5, 0, 30, 1);
		Line(P, TEXT("How far his hit reaches"), TEXT("m"), TEXT("SurferKing_StrikeReach"), 0.5, 3, 30, 1);
		Line(P, TEXT("How wide his hit is"), TEXT("m"), TEXT("SurferKing_StrikeWidth"), 0.5, 1, 30, 1);
	}, HasRound);
}
