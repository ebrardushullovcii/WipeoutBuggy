#include "GameModes.h"
#include "RoadTrip.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include "TunePanel.h"

namespace
{
	using namespace TripSettings;
	int32 Chosen[4] = {};
	bool OnTrip(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowTrip(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnTrip(World); }

	/** Every enemy, event and boss can be called here, and how hard they are. */
	FTunePageMaker FoesPage(TEXT("Road Trip enemies"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Rounds;
		UTunePanel* Me = &Panel;
		const auto Trip = [Me] { return ARoadTrip::In(Me->World()); };
		// Left and right go through the list, and Enter sends it.
		const auto Send = [&](const TCHAR* Line, int32 Slot, TFunction<TArray<FString>()> Names, TFunction<void(ARoadTrip&, int32)> Act)
		{
			P.Choice(Line, NAME_None, MoveTemp(Names), [Slot] { return Chosen[Slot]; }, [Slot](int32 I) { Chosen[Slot] = I; })
				.OnEnter([Slot, Trip, Act] { if (ARoadTrip* T = Trip(); T && !T->IsOver()) Act(*T, Chosen[Slot]); }).When(OnTrip);
		};
		Send(TEXT("Send an event (Enter)"), 0, []
		{
			TArray<FString> Out;
			for (const FName Each : FTripFoes::Events()) Out.Add(Each.ToString());
			return Out;
		}, [](ARoadTrip& T, int32 I) { if (FTripFoes::Events().IsValidIndex(I)) T.Enemies().Event(T, FTripFoes::Events()[I]); });
		Send(TEXT("Send an elite (Enter)"), 1, []
		{
			TArray<FString> Out;
			for (int32 i = 1; i < int32(ETripTwist::Num); ++i) Out.Add(FTripFoes::TwistName(ETripTwist(i)));
			return Out;
		}, [](ARoadTrip& T, int32 I) { T.Enemies().SendElite(T, ETripTwist(I + 1)); });
		Send(TEXT("Send a boss (Enter)"), 2, [Trip]
		{
			TArray<FString> Out;
			if (ARoadTrip* T = Trip()) for (const FTripBossInfo& B : T->Enemies().Bosses) Out.Add(B.Name.ToString());
			return Out;
		}, [](ARoadTrip& T, int32 I) { if (T.Enemies().Bosses.IsValidIndex(I)) T.CallBoss(T.Enemies().Bosses[I].Name); });
		P.Action(TEXT("Beat the boss now"), [Trip] { if (ARoadTrip* T = Trip()) T->BeatBoss(); }, [] { return FString(TEXT("Enter")); }).Live().When(OnTrip);
		P.Switch(TEXT("A show for bosses and merged weapons"), "TripBossShow", [] { return bBossShow; }, [](bool b) { bBossShow = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Slow motion when a boss goes down"), TEXT("s"), "TripBossSlow", .1, 0, 4, 1,
			[] { return BossSlow; }, [](double V) { BossSlow = float(V); }).Starts(1.2).EveryCar();
		P.Number(TEXT("How long the cards wait after a boss"), TEXT("s"), "TripBossHold", .1, 0, 5, 1,
			[] { return BossHold; }, [](double V) { BossHold = float(V); }).Starts(1.8).EveryCar();
		P.Number(TEXT("How far a falling boss clears the crowd"), TEXT("m"), "TripBossWave", 5, 0, 150, 0,
			[] { return BossWave; }, [](double V) { BossWave = float(V); }).Starts(45).EveryCar();
		Send(TEXT("Change this minute's theme (Enter)"), 3, [Trip]
		{
			TArray<FString> Out;
			if (ARoadTrip* T = Trip()) for (const FTripMinute& M : T->Enemies().Minutes) Out.Add(M.Title);
			return Out;
		}, [](ARoadTrip& T, int32 I) { T.Enemies().SetTheme(T, I); });
		P.Action(TEXT("Go to the endless part now"), [Trip] { if (ARoadTrip* T = Trip()) T->Enemies().GoEndless(*T); }, [Trip]
		{
			ARoadTrip* T = Trip();
			return T && T->Enemies().Late(*T) > 0.f ? FString::Printf(TEXT("Minute %d"), 1 + int32(T->Enemies().Late(*T))) : FString(TEXT("Enter"));
		}).Live().When(OnTrip);
		P.Number(TEXT("How fast endless gets harder"), TEXT("x"), "TripOvertime", .1, 0, 5, 1,
			[] { return Overtime; }, [](double V) { Overtime = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How hard their special moves hit"), TEXT("x"), "TripDanger", .1, 0, 5, 1,
			[] { return Danger; }, [](double V) { Danger = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How long the ground warns you"), TEXT("x"), "TripWarning", .1, .3, 3, 1,
			[] { return Warning; }, [](double V) { Warning = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How hard the crowd hits"), TEXT("x"), "TripContact", .05, 0, 5, 2,
			[] { return Contact; }, [](double V) { Contact = float(V); }).Starts(.85).EveryCar();
		P.Number(TEXT("How much harder everything hits as the trip goes on"), TEXT("%"), "TripBite", 1, 0, 60, 0,
			[] { return Bite * 100.f; }, [](double V) { Bite = float(V) * .01f; }).Starts(10).EveryCar();
		P.Number(TEXT("How far people stay from the car (0: they stand against it)"), TEXT("m"), "TripKeep", .25, 0, 10, 2,
			[] { return Keep; }, [](double V) { Keep = float(V); }).Starts(3).EveryCar();
		P.Number(TEXT("How many jump at the car at once"), TEXT(""), "TripJumpers", 1, 0, 40, 0,
			[] { return Jumpers; }, [](double V) { Jumpers = float(V); }).Starts(6).EveryCar();
		P.Number(TEXT("How hard one jump hits"), TEXT("x"), "TripJumpHits", .05, 0, 10, 2,
			[] { return JumpHits; }, [](double V) { JumpHits = float(V); }).Starts(.55).EveryCar();
		P.Number(TEXT("How long you see a jump coming"), TEXT("s"), "TripJumpWarning", .05, .05, 2, 2,
			[] { return JumpWarning; }, [](double V) { JumpWarning = float(V); }).Starts(.5).EveryCar();
		P.Number(TEXT("A full car lasts this long in a crowd at least (0: no limit)"), TEXT("s"), "TripSurrounded", .5, 0, 60, 1,
			[] { return Surrounded; }, [](double V) { Surrounded = float(V); }).Starts(6).EveryCar();
		P.Number(TEXT("Extra tornadoes: how strong their jets are"), TEXT("%"), "TripStorms", 10, 0, 100, 0,
			[] { return TripSettings::Storms * 100.f; }, [](double V) { TripSettings::Storms = float(V) * .01f; }).Starts(40);
		P.Number(TEXT("The camera looks up at a tall boss, at most"), TEXT("°"), "TripBossLook", 1, 0, 20, 0,
			[] { return TripSettings::BossLookUp; }, [](double V) { TripSettings::BossLookUp = float(V); }).Starts(14);
		P.Number(TEXT("No ball gets wider than this on a trip"), TEXT("m"), "TripBall", .5, 1, 40, 1,
			[] { return TripSettings::Ball; }, [](double V) { TripSettings::Ball = float(V); }).Starts(6);
		P.Number(TEXT("How many chests show their time at once"), TEXT(""), "TripChestTags", 1, 0, 9, 0,
			[] { return TripSettings::ChestTags; }, [](double V) { TripSettings::ChestTags = FMath::RoundToInt32(V); }).Starts(1);
		P.Number(TEXT("How clearly a hit on the car shows"), TEXT("x"), "TripHitShows", .1, 0, 2, 1,
			[] { return TripSettings::HitShows; }, [](double V) { TripSettings::HitShows = float(V); }).Starts(1);
		P.Number(TEXT("A boss rests between moves"), TEXT("x"), "TripBossRest", .1, .2, 4, 1,
			[] { return BossRest; }, [](double V) { BossRest = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("A boss runs out of breath after (0: never)"), TEXT("s"), "TripBossTires", 5, 0, 300, 0,
			[] { return BossTires; }, [](double V) { BossTires = float(V); }).Starts(60).EveryCar();
		P.Number(TEXT("A boss lasts at least (the king three times that)"), TEXT("s"), "TripBossLasts", 1, 0, 60, 0,
			[] { return BossLasts; }, [](double V) { BossLasts = float(V); }).Starts(12).EveryCar();
		P.Number(TEXT("A boss keeps this far in front of the car (0: he follows)"), TEXT("m"), "TripBossAhead", 1, 0, 60, 0,
			[] { return BossAhead; }, [](double V) { BossAhead = float(V); }).Starts(27).EveryCar();
		P.Number(TEXT("New people per second at most"), TEXT(""), "TripMostNew", 5, 5, 400, 0,
			[] { return MostNew; }, [](double V) { MostNew = float(V); }).Starts(90).EveryCar();
		P.Switch(TEXT("Every minute has a theme"), "TripThemes", [] { return bThemes; }, [](bool b) { bThemes = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Enemies do their own tricks"), "TripJobs", [] { return bJobs; }, [](bool b) { bJobs = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Elites come"), "TripElites", [] { return bElites; }, [](bool b) { bElites = b; }).Starts(1).EveryCar();
	}, ShowTrip);
}
