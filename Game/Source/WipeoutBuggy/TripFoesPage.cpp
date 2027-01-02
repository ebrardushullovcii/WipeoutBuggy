#include "CrowdClothes.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include "TripSquads.h"
#include "TunePanel.h"

namespace
{
	using namespace TripSettings;
	int32 Chosen[5] = {};
	bool OnTrip(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowTrip(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnTrip(World); }

	void FillFoeSpawns(FTunePage& P, UTunePanel* Me)
	{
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
		Send(TEXT("Send a mixed squad (Enter)"), 4, []
		{
			TArray<FString> Out;
			for (const FTripSquadInfo& Sq : TripSquads::All()) Out.Add(Sq.Title);
			return Out;
		}, [](ARoadTrip& T, int32 I) { if (TripSquads::All().IsValidIndex(I)) TripSquads::Send(T, TripSquads::All()[I].Name); });
		P.Action(TEXT("Beat the boss now"), [Trip] { if (ARoadTrip* T = Trip()) T->BeatBoss(); }, [] { return FString(TEXT("Enter")); }).Live().When(OnTrip);
		P.Action(TEXT("Send boss to second half now"), [Trip] { if (ARoadTrip* T = Trip()) FTripSecondHalf::TriggerNow(*T); }, [] { return FString(TEXT("Enter")); }).Live().When(OnTrip);
		P.Switch(TEXT("Bosses change the fight at half health"), "TripBossSecondHalf", [] { return bBossSecondHalf; }, [](bool b) { bBossSecondHalf = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Second half warning time"), TEXT("x"), "TripSecondHalfWarn", .1, .5, 2.5, 1,
			[] { return SecondHalfWarn; }, [](double V) { SecondHalfWarn = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Second half damage"), TEXT("x"), "TripSecondHalfPower", .1, 0, 3, 1,
			[] { return SecondHalfPower; }, [](double V) { SecondHalfPower = float(V); }).Starts(1).EveryCar();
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
	}

	void FillFoeCrowd(FTunePage& P)
	{
		P.Number(TEXT("How fast endless gets harder"), TEXT("x"), "TripOvertime", .1, 0, 5, 1,
			[] { return Overtime; }, [](double V) { Overtime = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How hard their special moves hit"), TEXT("x"), "TripDanger", .1, 0, 5, 1,
			[] { return Danger; }, [](double V) { Danger = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How long the ground warns you"), TEXT("x"), "TripWarning", .1, .3, 3, 1,
			[] { return Warning; }, [](double V) { Warning = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("A new level repairs"), TEXT("%"), "TripLevelHeal", 1, 0, 50, 0, [] { return TripSettings::LevelHeal * 100.f; }, [](double V) { TripSettings::LevelHeal = float(V) * .01f; }).Starts(13).EveryCar();
		P.Number(TEXT("How hard the crowd hits"), TEXT("x"), "TripContact", .05, 0, 5, 2,
			[] { return Contact; }, [](double V) { Contact = float(V); }).Starts(.85).EveryCar();
		P.Number(TEXT("How much harder everything hits as the trip goes on"), TEXT("%"), "TripBite", 1, 0, 60, 0,
			[] { return Bite * 100.f; }, [](double V) { Bite = float(V) * .01f; }).Starts(10).EveryCar();
		P.Number(TEXT("How far people stay from the car (0: they stand against it)"), TEXT("m"), "TripKeep", .25, 0, 10, 2,
			[] { return Keep; }, [](double V) { Keep = float(V); }).Starts(3).EveryCar();
		P.Switch(TEXT("The crowd comes in groups"), "TripGroups", [] { return bGroups; }, [](bool b) { bGroups = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How many people a group has"), TEXT("x"), "TripGroupSize", 0.1, 0.3, 3, 1,
			[] { return GroupSize; }, [](double V) { GroupSize = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Groups wait this far away for their turn"), TEXT("m"), "TripGroupHold", 1, 12, 60, 0,
			[] { return GroupHold; }, [](double V) { GroupHold = float(V); }).Starts(25).EveryCar();
		P.Number(TEXT("Room between two groups"), TEXT("m"), "TripGroupGap", 1, 0, 40, 0,
			[] { return GroupGap; }, [](double V) { GroupGap = float(V); }).Starts(9).EveryCar();
		P.Number(TEXT("How many people press the car at once"), TEXT(""), "TripFront", 1, 2, 200, 0,
			[] { return Front; }, [](double V) { Front = float(V); }).Starts(14).EveryCar();
		P.Number(TEXT("How many more of them at every step of the danger"), TEXT(""), "TripFrontGrows", 0.5, 0, 20, 1,
			[] { return FrontGrows; }, [](double V) { FrontGrows = float(V); }).Starts(4).EveryCar();
		P.Number(TEXT("How much bigger dangerous enemies are"), TEXT("x"), "TripDangerSize", 0.1, 0, 3, 1,
			[] { return DangerSize; }, [](double V) { DangerSize = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("The bright spot under dangerous enemies"), TEXT("x"), "TripSpots", 0.1, 0, 3, 1,
			[] { return Spots; }, [](double V) { Spots = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How blue slowed surfers turn on a trip"), TEXT("x"), "TripColdLook", .1, 0, 1, 1,
			[] { return FCrowdClothes::ColdOnTrips; }, [](double V) { FCrowdClothes::ColdOnTrips = float(V); }).Starts(.2).EveryCar();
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
		P.Number(TEXT("The camera leans toward a boss at the edge, at most"), TEXT("°"), "TripBossLean", 1, 0, 20, 0,
			[] { return TripSettings::BossLean; }, [](double V) { TripSettings::BossLean = float(V); }).Starts(6);
		P.Number(TEXT("No ball gets wider than this on a trip"), TEXT("m"), "TripBall", .5, 1, 40, 1,
			[] { return TripSettings::Ball; }, [](double V) { TripSettings::Ball = float(V); }).Starts(6);
		P.Number(TEXT("How many chests show their time at once"), TEXT(""), "TripChestTags", 1, 0, 9, 0,
			[] { return TripSettings::ChestTags; }, [](double V) { TripSettings::ChestTags = FMath::RoundToInt32(V); }).Starts(1);
		P.Number(TEXT("How clearly a hit on the car shows"), TEXT("x"), "TripHitShows", .1, 0, 2, 1,
			[] { return TripSettings::HitShows; }, [](double V) { TripSettings::HitShows = float(V); }).Starts(1);
	}

	void FillFoeBosses(FTunePage& P, UTunePanel* Me)
	{
		const auto Trip = [Me] { return ARoadTrip::In(Me->World()); };
		P.Number(TEXT("A boss rests between moves"), TEXT("x"), "TripBossRest", .1, .2, 4, 1,
			[] { return BossRest; }, [](double V) { BossRest = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("A boss is open this long after a big move (0: never)"), TEXT("s"), "TripBossOpen", 0.5, 0, 15, 1,
			[] { return BossOpen; }, [](double V) { BossOpen = float(V); }).Starts(4).EveryCar();
		P.Number(TEXT("Ramming an open boss takes this much of his health"), TEXT("%"), "TripBossRam", 1, 0, 100, 0,
			[] { return BossRam * 100.f; }, [](double V) { BossRam = float(V) * .01f; }).Starts(8).EveryCar();
		P.Number(TEXT("How long a boss fight should last (0: his health is fixed)"), TEXT("s"), "TripBossLength", 5, 0, 300, 0,
			[] { return BossLength; }, [](double V) { BossLength = float(V); }).Starts(75).EveryCar();
		P.Number(TEXT("How far it is from the middle of the king's arena to the ropes (0: no arena)"), TEXT("m"), "TripKingCourt", 2, 0, 120, 0,
			[] { return KingCourt; }, [](double V) { KingCourt = float(V); }).Starts(46).EveryCar();
		P.Number(TEXT("A boss runs out of breath after (0: never)"), TEXT("s"), "TripBossTires", 5, 0, 300, 0,
			[] { return BossTires; }, [](double V) { BossTires = float(V); }).Starts(0).EveryCar();
		P.Number(TEXT("A boss lasts at least, without rams (the king three times that)"), TEXT("s"), "TripBossLasts", 1, 0, 120, 0,
			[] { return BossLasts; }, [](double V) { BossLasts = float(V); }).Starts(75).EveryCar();
		P.Number(TEXT("A boss keeps this far in front of the car (0: he follows)"), TEXT("m"), "TripBossAhead", 1, 0, 60, 0,
			[] { return BossAhead; }, [](double V) { BossAhead = float(V); }).Starts(27).EveryCar();
		P.Number(TEXT("New people per second at most"), TEXT(""), "TripMostNew", 5, 5, 400, 0,
			[] { return MostNew; }, [](double V) { MostNew = float(V); }).Starts(90).EveryCar();
		P.Number(TEXT("So many times as many come when the beach is empty"), TEXT("x"), "TripRefill", .25, 1, 6, 2,
			[] { return Refill; }, [](double V) { Refill = float(V); }).Starts(2.5).EveryCar();
		P.Switch(TEXT("Every minute has a theme"), "TripThemes", [] { return bThemes; }, [](bool b) { bThemes = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Minutes that belong to the land you're in"), TEXT("%"), "TripLandMinutes", 5, 0, 100, 0,
			[] { return LandMinutes * 100.f; }, [](double V) { LandMinutes = float(V) * .01f; }).Starts(70).EveryCar();
		P.Switch(TEXT("The crowd dresses for the land"), "TripLandClothes", [] { return bLandClothes; }, [Trip](bool b) { bLandClothes = b; if (ARoadTrip* T = Trip()) T->Dress(); }).Starts(1).EveryCar();
		P.Switch(TEXT("Enemies do their own tricks"), "TripJobs", [] { return bJobs; }, [](bool b) { bJobs = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Elites come"), "TripElites", [] { return bElites; }, [](bool b) { bElites = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Mixed squads come"), "TripSquads", [] { return bSquads; }, [](bool b) { bSquads = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How tough mixed squads are"), TEXT("x"), "TripSquadPower", .1, .3, 3, 1,
			[] { return SquadPower; }, [](double V) { SquadPower = float(V); }).Starts(1).EveryCar();
	}

	/** Every enemy, event and boss can be called here, and how hard they are. */
	FTunePageMaker FoesPage(TEXT("Survival enemies"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		FillFoeSpawns(P, &Panel);
		FillFoeCrowd(P);
		FillFoeBosses(P, &Panel);
	}, ShowTrip);
}
