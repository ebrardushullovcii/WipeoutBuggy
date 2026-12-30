// The enemies with a job of their own, on the page "Newer enemies" of the F1 menu. Which one to drop in is chosen at the top of that page, in EnemiesPage.cpp.
#include "Crowd.h"
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SpecialEnemies.h"
#include "TunePanel.h"

#ifdef WITH_SPECIAL_ENEMIES // from Crowd.h, once docs/newest-enemies/hooks.patch is in
namespace SpecialsPage
{
	/** A number from data/enemy_moves.csv. Show turns it into what people read, for example a share into percent. */
	static void Line(FTunePage& P, const TCHAR* Name, const TCHAR* Unit, const TCHAR* Stat, double Step, double Least, double Most, int32 Digits, double Show = 1.0)
	{
		const FName S(Stat);
		P.Number(Name, Unit, FName(*(FString(TEXT("Special")) + Stat)), Step, Least, Most, Digits, [S, Show] { return FSpecialEnemies::Num(S) * Show; }, [S, Show](double V) { FSpecialEnemies::SetNum(S, (float)(V / Show)); }).Starts(FSpecialEnemies::Usual(S) * Show);
	}

	static FTunePageMaker Specials(TEXT("Newer enemies"), 43, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Simple shapes show who has no model yet"), "SpecialsShapes", [] { return FSpecialEnemies::bShapes; }, [](bool b) { FSpecialEnemies::bShapes = b; }).Starts(1);
		P.Action(TEXT("The closest one shows its next move"), [Me] { FSpecialEnemies* E = FSpecialEnemies::Get(); const FString Said = E ? E->ShowOff() : FString(); Me->Say(Said.IsEmpty() ? FString(TEXT("Nobody here who has a model of their own")) : Said); }, [] { const FSpecialEnemies* E = FSpecialEnemies::Get(); return E ? E->Say() : FString(); });
		P.Action(TEXT("Somebody takes the closest one's things"), [Me] { FSpecialEnemies* E = FSpecialEnemies::Get(); if (!E || !E->RobClosest()) Me->Say(TEXT("Nobody here who still has something")); });

		Line(P, TEXT("Worried mom: how big she is"), TEXT("x"), TEXT("MumSize"), 0.05, 0.5, 3, 2);
		Line(P, TEXT("Worried mom: dresses the others every"), TEXT("s"), TEXT("DressEvery"), 0.5, 1.5, 20, 1);
		Line(P, TEXT("Worried mom: how far"), TEXT("m"), TEXT("DressReach"), 1, 2, 40, 0);
		Line(P, TEXT("Worried mom: how many at a time"), TEXT(""), TEXT("DressCount"), 1, 0, 20, 0);
		Line(P, TEXT("Worried mom: extra health for each piece"), TEXT("%"), TEXT("GearHealth"), 10, 0, 300, 0, 100);
		Line(P, TEXT("Beachcomber: XP in his sack"), TEXT(""), TEXT("SackXp"), 5, 5, 300, 0);
		Line(P, TEXT("Melon dad: stops this far away"), TEXT("m"), TEXT("ThrowFrom"), 5, 20, 200, 0);
		Line(P, TEXT("Melon dad: time to dodge"), TEXT("s"), TEXT("MelonFlight"), 0.1, 0.2, 5, 1);
		Line(P, TEXT("Melon dad: how often at the car"), TEXT("%"), TEXT("MelonCarChance"), 5, 0, 100, 0, 100);
		P.Switch(TEXT("Cardboard sneak: towers see him"), "SpecialsSeen", [] { return FSpecialEnemies::bTowersSeeSneaks; }, [](bool b) { FSpecialEnemies::bTowersSeeSneaks = b; }).Starts(0);
		P.Action(TEXT("Cardboard sneak: expose all of them"), [Me] { FSpecialEnemies* E = FSpecialEnemies::Get(); const int32 N = E ? E->ExposeAll() : 0; Me->Say(N ? FString::Printf(TEXT("%d exposed"), N) : FString(TEXT("Nobody here hides behind cardboard"))); });
		Line(P, TEXT("Cardboard sneak: how close the car exposes him"), TEXT("m"), TEXT("FoundWithin"), 0.5, 0, 20, 1);
		Line(P, TEXT("Cardboard sneak: plays a tree when you are this close"), TEXT("m"), TEXT("FreezeWithin"), 1, 0, 60, 0);
		Line(P, TEXT("Cardboard sneak: how long the cardboard lies there"), TEXT("s"), TEXT("BoardStays"), 1, 1, 60, 0);
		P.Action(TEXT("Hitchhiker: the closest one jumps on now"), [Me] { FSpecialEnemies* E = FSpecialEnemies::Get(); if (!E || !E->JumpOnNow()) Me->Say(TEXT("No hitchhiker within 30 m, or no free place on the car")); });
		Line(P, TEXT("Hitchhiker: how many may ride"), TEXT(""), TEXT("RidersMost"), 1, 0, 4, 0);
		P.Switch(TEXT("Hitchhiker: also sits where she hides the road"), "SpecialsSeats", [] { return FSpecialEnemies::bSitsInTheWay; }, [](bool b) { FSpecialEnemies::bSitsInTheWay = b; }).Starts(0);
		Line(P, TEXT("Hitchhiker: how big on the car"), TEXT("x"), TEXT("RiderSize"), 0.05, 0.3, 3, 2);
		Line(P, TEXT("Hitchhiker: a drift this long throws her off"), TEXT("s"), TEXT("ThrowDriftSeconds"), 0.1, 0.1, 5, 1);
		Line(P, TEXT("Hitchhiker: jumps on below"), TEXT("m/s"), TEXT("JumpBelow"), 1, 0, 60, 0);
		Line(P, TEXT("Hitchhiker: how much each one slows you"), TEXT("%"), TEXT("RiderSlows"), 1, 0, 20, 0, 100);
		Line(P, TEXT("Sandcastle: takes this long to build"), TEXT("s"), TEXT("BuildSeconds"), 1, 1, 30, 0);
		Line(P, TEXT("Sandcastle: small surfers from one"), TEXT(""), TEXT("Guests"), 1, 1, 60, 0);
		Line(P, TEXT("Balloon seller: balloons"), TEXT(""), TEXT("Balloons"), 1, 1, 20, 0);
		Line(P, TEXT("Balloon seller: how high with all balloons"), TEXT("m"), TEXT("FloatHeight"), 0.25, 1, 10, 2);
		Line(P, TEXT("Balloon seller: how much lower for each one gone"), TEXT("m"), TEXT("SinkEach"), 0.05, 0, 1, 2);
		P.Action(TEXT("Balloon seller: the closest one loses a balloon"), [Me] { FSpecialEnemies* E = FSpecialEnemies::Get(); if (!E || !E->PopNow()) Me->Say(TEXT("No balloon seller here")); });
		Line(P, TEXT("Lullaby singer: towers sleep for"), TEXT("s"), TEXT("SleepSeconds"), 1, 1, 60, 0);
		Line(P, TEXT("Lullaby singer: a car this close wakes a tower, and nobody sings for it"), TEXT("m"), TEXT("WakeWithin"), 1, 0, 100, 0);
		Line(P, TEXT("Twins: time to beat the second one"), TEXT("s"), TEXT("WakeSeconds"), 0.5, 0.5, 20, 1);
		P.Action(TEXT("Tire roller: the closest one gets rammed now"), [Me] { FSpecialEnemies* E = FSpecialEnemies::Get(); if (!E || !E->RamNow()) Me->Say(TEXT("No tire roller within 60 m")); });
		Line(P, TEXT("Tire roller: how far a rammed tire rolls"), TEXT("m"), TEXT("RollBack"), 5, 5, 100, 0);
		Line(P, TEXT("Tire roller: how fast it rolls back"), TEXT("m/s"), TEXT("RollSpeed"), 1, 2, 40, 0);
		Line(P, TEXT("Tire roller: how long he is dizzy"), TEXT("s"), TEXT("DizzySeconds"), 0.5, 0, 20, 1);
	});

	/** Who comes in the waves by themselves, for leaving somebody out whose model or code doesn't work yet. Counts from the next wave on. */
	static FTunePageMaker InWaves(TEXT("Enemies in the waves"), 44, [](FTunePage& P, UTunePanel&)
	{
		P.Switch(TEXT("Newer enemies come in the waves"), "SpecialsOn", [] { return FSpecialEnemies::bInWaves; }, [](bool b) { FSpecialEnemies::bInWaves = b; }).Starts(1);
		P.Switch(TEXT("Also those without a model of their own"), "SpecialsPlain", [] { return FSpecialEnemies::bWithoutModel; }, [](bool b) { FSpecialEnemies::bWithoutModel = b; }).Starts(1);
		P.Number(TEXT("How many of the ten with a job of their own"), TEXT("x"), "SpecialsMany", 0.25, 0, 5, 2, [] { return FSpecialEnemies::HowMany; }, [](double V) { FSpecialEnemies::HowMany = (float)V; }).Starts(1);
		TArray<FName> All = { "SurferNoodles", "SurferKitchen", "RubberSurfer", "SurferLeader", "ChainSurfer" };
		All.Append(FSpecialEnemies::Known());
		for (const FName N : All)
			if (const FDataRow* R = FGameData::Get().Table("enemies").Find(N))
				P.Switch(*R->Text("DisplayName"), FName(*(TEXT("Comes") + N.ToString())), [N] { return FSpecialEnemies::Comes(N); }, [N](bool b) { FSpecialEnemies::SetComes(N, b); }).Starts(FSpecialEnemies::Usual(FSpecialEnemies::WaveStat(N), 1.f) > 0.f);
	});
}

#endif
