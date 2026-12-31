// The race's two pages of the F1 menu, and the way to the race from the coast.
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Challenges.h"
#include "Finds.h"
#include "GameData.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "Misc/PackageName.h"
#include "NewCars.h"
#include "RaceCartWheel.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceGameMode.h"
#include "SafeFile.h"
#include "RaceScreens.h"
#include "RaceTrack.h"
#include "TunePanel.h"

namespace RacePage
{
	// The menus' "Go race for it" and "Race to Redwater" start the course that opens this map.
	static const bool bHooked = []
	{
		FMenuHooks::Race = [](UWorld* W, FName OpensMap)
		{
			for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (T.OpensMap == OpensMap) { UGameplayStatics::OpenLevel(W, FName(*T.Level())); return; }
			UE_LOG(LogTemp, Error, TEXT("Race: no course opens %s"), *OpensMap.ToString());
		};
		FMenuHooks::HasRace = [](FName OpensMap)
		{
			return FRaceData::Get().Tracks.ContainsByPredicate([OpensMap](const FRaceTrackRow& T) { return T.OpensMap == OpensMap && FPackageName::DoesPackageExist(T.Level()); });
		};
		return true;
	}();

	static ARaceDirector* Race(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return M ? M->GetDirector() : nullptr;
	}
	static const TArray<TPair<FString, float>>& Places(const ARaceDirector* R)
	{
		static const TArray<TPair<FString, float>> None;
		return R ? R->Course().Places : None;
	}
	static const TCHAR* Items[] = { TEXT("Water balloon"), TEXT("Banana board"), TEXT("Mini wave"), TEXT("Seagull thief") };
	static int32 From = 0, Item = 0;

	static void Share(FTunePage& P, const TCHAR* Name, FName Key, double Most, float& Value)
	{
		float* V = &Value;
		P.Number(Name, TEXT("%"), Key, 5, 0, Most, 0, [V] { return *V * 100.0; }, [V](double New) { *V = New / 100.0; }).Starts(100).EveryCar();
	}
	/** A number of race_rules.csv. It counts right away and stays when the file is read again. */
	static FTuneLine& Rule(FTunePage& P, const TCHAR* Name, const TCHAR* Unit, FName Which, double Step, double Least, double Most, int32 Digits, double Times, UTunePanel* RetuneCar = nullptr)
	{
		return P.Number(Name, Unit, *(TEXT("Race") + Which.ToString()), Step, Least, Most, Digits, [Which, Times] { return FRaceData::Get().Rule(Which) * Times; }, [Which, Times, RetuneCar](double New)
		{
			FRaceData::Get().TryRule(Which, float(New / Times));
			if (RetuneCar) if (ARaceDirector* R = Race(RetuneCar->World())) R->TuneAgain();
		}).Starts(FRaceData::Get().PlainRule(Which) * Times).EveryCar();
	}

	static TArray<FString> DriverNames() { TArray<FString> List; for (const FName Who : FChallenges::Everyone()) List.Add(FGameData::Get().Table("drivers").Get(Who).Text("DisplayName")); return List; }

	static FTunePageMaker Page(TEXT("Race"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Race(Me->World()); };
		P.Switch(TEXT("Simulate a full disk until switched off"), NAME_None, [] { return FSafeFile::bPretendFull.load(); }, [](bool b) { FSafeFile::bPretendFull = b; }).Starts(0);
		P.Choice(TEXT("Driver behind the wheel"), NAME_None, [] { return DriverNames(); }, [G] { const ARaceDirector* R = G(); return R ? FMath::Max(FChallenges::Everyone().Find(R->GetDriver()), 0) : 0; }, [G](int32 I) { if (ARaceDirector* R = G(); R && FChallenges::Everyone().IsValidIndex(I)) R->SetDriver(FChallenges::Everyone()[I]); });
		P.Choice(TEXT("Start from (Enter)"), NAME_None, [G] { TArray<FString> L; for (const auto& X : Places(G())) L.Add(X.Key); return L; }, [] { return From; }, [](int32 I) { From = I; })
			.OnEnter([G] { if (ARaceDirector* R = G(); R && Places(R).IsValidIndex(From)) R->StartFrom(FRaceFeel::Station(Places(R)[From].Value)); });
		P.Choice(TEXT("Take an item (Enter)"), NAME_None, [] { TArray<FString> L; for (const TCHAR* X : Items) L.Add(X); return L; }, [] { return Item; }, [](int32 I) { Item = I; })
			.OnEnter([G, Me] { if (ARaceDirector* R = G()) { R->GiveItem((ERaceItem)(Item + 1)); Me->Say(FString(Items[Item]) + TEXT(": press E")); } });
		Share(P, TEXT("How long item boxes stay away"), "RaceBoxes", 400, ARaceDirector::BoxWait);
		P.Switch(TEXT("Down the Drain: show item boxes above roof ramps"), "RaceBoxRoof", [] { return ARaceDirector::bBoxesAboveRoofs; },
			[](bool b) { ARaceDirector::bBoxesAboveRoofs = b; }).Looks();
		P.Switch(TEXT("Bridges can be dropped"), "RaceBridges", [] { return ARaceDirector::bDropBridges; }, [](bool b) { ARaceDirector::bDropBridges = b; });
		P.Number(TEXT("A race is over after"), TEXT(" s"), "RaceMostSeconds", 10, 20, 400, 0, [] { return (double)ARaceDirector::MostSeconds; }, [](double V) { ARaceDirector::MostSeconds = V; }).Starts(400);
		P.Switch(TEXT("Garage upgrades count for ramming and taking a ram"), "RaceGarageRam", [] { return FRaceBonuses::bGarageRam; }, [](bool b) { FRaceBonuses::bGarageRam = b; }).Starts(1);
		Share(P, TEXT("How much cars differ in ramming"), "RaceRamDifference", 100, FRaceBonuses::RamDifference);
		P.Switch(TEXT("Drivers use their race bonuses"), "RaceDrivers", [] { return FRaceBonuses::bDrivers; }, [](bool b) { FRaceBonuses::bDrivers = b; }).Starts(1);
		P.Switch(TEXT("A missed plane still pays for finishing"), "RaceMissedPays", [] { return ARaceDirector::bMissedPays; }, [](bool b) { ARaceDirector::bMissedPays = b; }).Starts(0);
		P.Switch(TEXT("Your life ring never runs out"), NAME_None, [] { return ARaceDirector::bEndlessHealth; }, [](bool b) { ARaceDirector::bEndlessHealth = b; });
		P.Choice(TEXT("Small map"), "RaceMapSpot", [] { return TArray<FString>{ TEXT("On the right, under the points"), TEXT("At the top, in the middle"), TEXT("Nowhere") }; },
			[] { return SRaceScreens::MapSpot; }, [](int32 I) { SRaceScreens::MapSpot = FMath::Clamp(I, 0, 2); }).Starts(0).EveryCar().Looks();
		P.Number(TEXT("Small map: size"), TEXT("%"), "RaceMapSize", 5, 50, 100, 0, [] { return FMath::RoundToDouble(SRaceScreens::MapSize * 100.0); }, [](double V) { SRaceScreens::MapSize = float(V / 100.0); }).Starts(70).EveryCar().Looks();
		// The shopping cart's lost wheel. Found or lying there again only counts until the game closes.
		// The page is made before any race, so the lines are always on it and show where a wheel lies.
		const auto Wheel = [](UWorld* W) { return ARaceCartWheel::Get(W) != nullptr; };
		P.Action(TEXT("Shopping cart's lost wheel: go there"), [Me] { if (ARaceCartWheel* W = ARaceCartWheel::Get(Me->World())) W->GoThere(); }, [Me] { return FString::Printf(TEXT("%d of 4 found"), AFinds::WheelsFound(Me->World())); }).When(Wheel);
		P.Switch(TEXT("Shopping cart's lost wheel: this one is found, until the game closes"), NAME_None, [Me] { const ARaceCartWheel* W = ARaceCartWheel::Get(Me->World()); return W && W->IsFound(); },
			[Me](bool b) { if (ARaceCartWheel* W = ARaceCartWheel::Get(Me->World())) W->SetFound(b); }).When(Wheel);
		P.Action(TEXT("Pause as if the gamepad disconnected"), [Me] { if (ARaceController* C = Cast<ARaceController>(Me->World()->GetFirstPlayerController())) C->PauseForPad(); });
		P.Number(TEXT("The sign at the end says this place, only to look at (0 is the real one)"), TEXT(""), NAME_None, 1, 0, 8, 0, [] { return (double)SRaceScreens::ShowPlace; }, [](double V) { SRaceScreens::ShowPlace = FMath::RoundToInt(V); }).Starts(0).Looks();
		P.Action(TEXT("Wipe out right now"), [G] { if (ARaceDirector* R = G()) R->WipeOutPlayer(); });
		// ---- Back on the road
		Rule(P, TEXT("Back on the road after a fall or reset"), TEXT(" s"), "FallSeconds", .05, .1, 3, 2, 1);
		Rule(P, TEXT("Back on the road after a wipeout"), TEXT(" s"), "WipeoutSeconds", .05, .1, 5, 2, 1);
		Rule(P, TEXT("Longest wait to get back, including a jump"), TEXT(" s"), "ReturnLimit", .1, 1, 5, 1, 1);
		Rule(P, TEXT("How far back a car returns on solid road"), TEXT(" m"), "ReturnBack", 1, 0, 15, 0, 1);
		Rule(P, TEXT("How much forward speed it keeps"), TEXT("%"), "ReturnSpeed", 5, 0, 100, 0, 100);
		Rule(P, TEXT("Speed on return, at most"), TEXT(" m/s"), "RespawnSpeed", 1, 0, 40, 0, 1);
		Rule(P, TEXT("Missed jump: count skipped metres at this share of top speed"), TEXT("%"), "ReturnPace", 5, 30, 100, 0, 100);
		Rule(P, TEXT("Missed jump: how far past the gap the car lands"), TEXT(" m"), "ReturnLanding", 1, 3, 10, 0, 1);
		Rule(P, TEXT("Room for a run-up before a jump"), TEXT(" m"), "ReturnRunUp", 1, 10, 45, 0, 1);
		Rule(P, TEXT("Health after a wipeout"), TEXT("%"), "ReturnHealth", 5, 25, 100, 0, 100);
		Rule(P, TEXT("Protection after a fall or wipeout"), TEXT(" s"), "ReturnShield", .1, 0, 4, 1, 1);
		Rule(P, TEXT("Drive through a returning rival for at least"), TEXT(" s"), "ReturnGhost", .1, .1, 4, 1, 1);

		P.Action(TEXT("Race again"), [G, Me]
		{
			// Another number of rivals needs a fresh level. Everything else starts at once.
			ARaceDirector* R = G();
			if (R && !R->FromMoment() && R->GetRacers().Num() != ARaceDirector::RivalCount + 1) UGameplayStatics::OpenLevel(Me->World(), FName(*R->Course().Level()));
			else if (R) R->Restart();
		});
		P.Action(TEXT("Back to the coast"), [Me] { UGameplayStatics::OpenLevel(Me->World(), TEXT("/Game/Maps/Coast")); });
	}, [](UWorld* W) { return Race(W) != nullptr; });

	// Everything about the seven others: how they go after you, how they catch up, and how they drive.
	static FTunePageMaker Rivals(TEXT("Race rivals"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Race(Me->World()); };
		const auto Driving = [](UWorld* W) { return Race(W) != nullptr; };
		// ---- After the player
		static int32 How = 0;
		static const EHuntMove Moves[] = { EHuntMove::Ram, EHuntMove::Tail, EHuntMove::Squeeze, EHuntMove::Block, EHuntMove::Brake };
		Share(P, TEXT("How aggressive the rivals are"), "RaceFight", 300, ARaceDirector::RivalFight);
		Rule(P, TEXT("How many come after you at once"), TEXT(""), "HuntAtOnce", 1, 1, 7, 0, 1);
		Rule(P, TEXT("How long you see an attack coming"), TEXT(" s"), "HuntWarn", 0.05, 0.1, 2, 2, 1);
		Rule(P, TEXT("Your break after a hit or a crash"), TEXT(" s"), "HuntBreak", 0.5, 0, 10, 1, 1);
		Rule(P, TEXT("They go easier on cars slower than"), TEXT(" km/h"), "HuntCarTop", 5, 5, 150, 0, 3.6);
		Rule(P, TEXT("How hard they ram you"), TEXT("%"), "HuntPower", 5, 50, 300, 0, 100);
		P.Choice(TEXT("Attack me now (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("Ram from the side"), TEXT("Ram from behind"), TEXT("Squeeze me to the edge"), TEXT("Get in my way"), TEXT("Brake in front of me") }; }, [] { return How; }, [](int32 I) { How = I; })
			.OnEnter([G, Me] { ARaceDirector* R = G(); Me->Say(R && R->SendRival(Moves[How]) ? TEXT("Here they come") : TEXT("Nobody is close enough right now")); }).When(Driving);

		// ---- Catching up
		Rule(P, TEXT("Rivals ahead: their speed next to yours, at most"), TEXT("%"), "SpeedAhead", 1, 50, 150, 0, 100);
		Rule(P, TEXT("Rivals far ahead: their speed next to yours"), TEXT("%"), "SpeedFarAhead", 1, 50, 150, 0, 100);
		Rule(P, TEXT("Rivals behind: their speed next to yours, at most"), TEXT("%"), "SpeedBehind", 5, 100, 250, 0, 100);
		Rule(P, TEXT("How far behind they need to be for that"), TEXT(" m"), "CatchUpMetres", 10, 10, 400, 0, 1);
		Rule(P, TEXT("How soon that starts: below 1 right behind you, above 1 only far back"), TEXT(""), "CatchUpCurve", 0.1, 0.3, 3, 1, 1);
		Rule(P, TEXT("Rivals chasing you: how many at once with all they have"), TEXT(""), "ChaseAtOnce", 1, 0, 7, 0, 1);
		Rule(P, TEXT("Rivals chasing you: how much of that the others do"), TEXT("%"), "ChaseRest", 5, 0, 100, 0, 100);
		Rule(P, TEXT("Rivals chasing you: how much of it is left late in the race"), TEXT("%"), "ChaseLate", 5, 0, 100, 0, 100);
		Rule(P, TEXT("Rivals chasing you: how hard their engines pull"), TEXT("%"), "ChasePull", 5, 100, 250, 0, 100);
		Rule(P, TEXT("Rivals chasing you: how much speed they dare in bends"), TEXT("%"), "ChaseGrip", 5, 100, 250, 0, 100);
		Rule(P, TEXT("Rivals chasing you: how many of their mistakes are left"), TEXT("%"), "ChaseMistakes", 10, 0, 100, 0, 100);
		Rule(P, TEXT("After a mistake: how much of the lost way rivals ahead give back"), TEXT("%"), "MistakeBack", 5, 0, 100, 0, 100);
		Rule(P, TEXT("After a mistake: but never more than you drive in"), TEXT(" s"), "MistakeMost", 0.5, 0, 30, 1, 1);
		Rule(P, TEXT("After a mistake: their speed next to yours until then"), TEXT("%"), "MistakePace", 1, 30, 100, 0, 100);
		Rule(P, TEXT("After a mistake: clean driving until the next one counts again"), TEXT(" s"), "MistakeNew", 1, 0, 60, 0, 1);
		P.Action(TEXT("What they still give back right now"), [] {}, [G] { const ARaceDirector* R = G(); return R ? FString::Printf(TEXT("%.0f m"), R->GetHunt().GetOwed()) : FString(); }).OnlyShown().When(Driving);
		Rule(P, TEXT("A rival you hit doesn't chase you for"), TEXT(" s"), "HitLasts", 1, 0, 60, 0, 1);
		Rule(P, TEXT("And drives at this much of its speed until then"), TEXT("%"), "HitPace", 5, 30, 100, 0, 100);
		Rule(P, TEXT("Extra boost for you when you ram a rival"), TEXT("%"), "RamBoost", 5, 0, 100, 0, 100);
		Rule(P, TEXT("Fully upgraded car: how much slower than you that makes them"), TEXT("%"), "UpgradeEdge", 1, 0, 50, 0, 100);
		P.Action(TEXT("Your upgrades, and how fast they drive for it"), [] {}, [G] { const ARaceDirector* R = G(); return R ? FString::Printf(TEXT("%.0f%% of all, they drive at %.1f%%"), R->Upgraded() * 100.f, R->GetHunt().Copied() * 100.f) : FString(); }).OnlyShown().When(Driving);
		Rule(P, TEXT("How far ahead they take it easy"), TEXT(" m"), "EaseMetres", 10, 10, 400, 0, 1);
		Rule(P, TEXT("How far ahead they stop waiting for you"), TEXT(" m"), "LostMetres", 10, 20, 1000, 0, 1);
		Rule(P, TEXT("They ease off when the flood carries them, up to"), TEXT("%"), "CarriedMost", 10, 100, 400, 0, 100);
		Rule(P, TEXT("How long the chase fades before the sprint or finish"), TEXT(" s"), "LastSeconds", 5, 0, 120, 0, 1);
		Rule(P, TEXT("Final sprint: rivals ahead stop waiting (0 turns it off)"), TEXT("m"), "SprintMetres", 25, 0, 1000, 0, 1);
		P.Switch(TEXT("Final sprint: always, even before you win this race"), "RaceSprintAlways",
			[] { return FRaceData::Get().Rule("SprintAlways") > 0.f; },
			[](bool b) { FRaceData::Get().TryRule("SprintAlways", b ? 1.f : 0.f); }).Starts(0).EveryCar();
		Rule(P, TEXT("Before the finish: nobody attacks or throws at you in the last"), TEXT(" s"), "LastPeace", 1, 0, 60, 0, 1);
		Rule(P, TEXT("Rival pace as the chase fades, relative to your car"), TEXT("%"), "LevelPace", 1, 50, 130, 0, 100);
		P.Action(TEXT("Your usual speed, which they go by"), [] {}, [G] { const ARaceDirector* R = G(); return R ? FString::Printf(TEXT("%.0f km/h"), R->GetHunt().GetPace() * 3.6f) : FString(); }).OnlyShown().When(Driving);

		// ---- Every race's own numbers. In a race only the one that's being driven shows, on its longer version or not. Anywhere else all of them do.
		for (const FRaceTrackRow& T : FRaceData::Get().Tracks)
		{
			const FName Course = T.Name;
			const auto Own = [&](const FString& Name, FName Key, double Step, double Least, double Most, double Plain, TFunction<double()> Get) -> FTuneLine&
			{
				return P.Number(*(T.Title + TEXT(": ") + Name), TEXT("%"), *(TEXT("Race") + Key.ToString()), Step, Least, Most, 0, MoveTemp(Get), [Key](double New) { FRaceData::Get().TryRule(Key, float(New / 100.0)); }).Starts(Plain * 100.0).EveryCar();
			};
			Own(TEXT("how much of the waiting far ahead it wants"), FRaceData::WaitKey(Course), 5, 0, 100, FRaceData::Get().PlainWait(Course), [Course] { return FRaceData::Get().WaitOf(Course) * 100.0; })
				.When([Course](UWorld* W) { const ARaceDirector* R = Race(W); return !R || R->Course().Name == Course; });
			for (const bool bLong : { false, true })
			{
				const auto Driven = [Course, bLong](UWorld* W) { const ARaceDirector* R = Race(W); return !R || (R->Course().Name == Course && FRaceFeel::IsFast() == bLong); };
				const FString Which = bLong ? TEXT(", longer") : TEXT("");
				Own(TEXT("rivals' speed on the last part") + Which, FRaceData::PaceKey(Course, bLong), 1, 30, 250, FRaceData::Get().PlainPace(Course, bLong), [Course, bLong] { return FRaceData::Get().PaceOf(Course, bLong) * 100.0; }).When(Driven);
				Own(TEXT("how much upgrades help") + Which, FRaceData::HelpKey(Course, bLong), 10, 0, 400, FRaceData::Get().PlainHelp(Course, bLong), [Course, bLong] { return FRaceData::Get().HelpOf(Course, bLong) * 100.0; }).When(Driven);
			}
		}

		// ---- Every car's own numbers, by the same rule: those of the one you drive, or all of them.
		Rule(P, TEXT("Extra landing grip: how long it lasts"), TEXT("s"), "LandingSeconds", 0.1, 0.1, 5, 1, 1, Me);
		Rule(P, TEXT("Extra landing grip: minimum time in the air"), TEXT("s"), "LandingMinAir", 0.05, 0, 2, 2, 1, Me);
		Rule(P, TEXT("How much of the steering change affects wheel response"), TEXT("%"), "SteeringResponse", 5, 0, 100, 0, 100, Me);
		Rule(P, TEXT("How much of it affects the steering angle at top speed"), TEXT("%"), "SteeringFast", 5, 0, 100, 0, 100, Me);
		for (const FDataRow& Row : FGameData::Get().Table("cars").Rows)
		{
			const FName Car = Row.Name("Name");
			const FString Title = Row.Text("DisplayName");
			const FRaceData& Data = FRaceData::Get();
			const auto Driven = [Car](UWorld* W) { const ARaceDirector* R = Race(W); return !R || (R->GetPlayer() && R->GetPlayer()->Car && R->GetPlayer()->Car->Model().Name == Car); };
			if (Car == "Dragster")
				Rule(P, TEXT("Dragster: share of this track's extra help for upgrades"), TEXT("%"), "DragsterUpgradeHelp", 5, 0, 100, 0, 100).When(Driven);
			if (Car == "BumperCar")
			{
				Rule(P, TEXT("Bumper car: share of this track's extra help for upgrades"), TEXT("%"), "BumperUpgradeHelp", 5, 0, 100, 0, 100).When(Driven);
				P.Number(TEXT("Bumper car: how much of the speed difference it keeps after a bump"), TEXT("%"), "RaceBumperRival", 5, 0, 150, 0, [] { return FNewCars::RivalKeep * 100.0; }, [](double V) { FNewCars::RivalKeep = float(V / 100.0); }).Starts(30).EveryCar().When(Driven);
				P.Switch(TEXT("Bumper car: rivals throw it back like walls, as before"), "RaceBumperWalls", [] { return FNewCars::bRivalsAreWalls; }, [](bool b) { FNewCars::bRivalsAreWalls = b; }).Starts(0).EveryCar().When(Driven);
			}
			const auto Own = [&](const TCHAR* Name, FName Key, double Step, double Least, double Most, double Plain, TFunction<double()> Get)
			{
				const bool bPace = Key == FRaceData::CarKey(Car);
				P.Number(*(Title + Name), TEXT("%"), *(TEXT("Race") + Key.ToString()), Step, Least, Most, bPace ? 1 : 0, MoveTemp(Get), [Key, G, bPace](double New)
				{
					FRaceData::Get().TryRule(Key, float(New / 100.0));
					// Rivals read the pace on every beat. Only handling needs a new copy of the car's tuning.
					if (!bPace) if (ARaceDirector* R = G()) R->TuneAgain();
				}).Starts(Plain * 100.0).EveryCar().When(Driven);
			};
			Own(TEXT(": rivals' speed against it"), FRaceData::CarKey(Car), 0.5, 50, 150, Data.PlainCar(Car), [Car] { return FRaceData::Get().CarOf(Car) * 100.0; });
			Own(TEXT(": its grip in races"), FRaceData::GripKey(Car), 5, 50, 200, Data.PlainOf(FRaceData::GripKey(Car), Car, "RaceGrip", 1.f), [Car] { return FRaceData::Get().GripOf(Car) * 100.0; });
			Own(TEXT(": how readily it steers in races"), FRaceData::SteeringKey(Car), 5, 50, 300, Data.PlainOf(FRaceData::SteeringKey(Car), Car, "RaceSteering", 1.f), [Car] { return FRaceData::Get().SteeringOf(Car) * 100.0; });
			Own(TEXT(": more grip right after a landing"), FRaceData::LandingKey(Car), 10, 0, 300, Data.PlainOf(FRaceData::LandingKey(Car), Car, "RaceLandingGrip", 0.f), [Car] { return FRaceData::Get().LandingOf(Car) * 100.0; });
		}

		// ---- All the time
		Share(P, TEXT("How fast the rivals are altogether"), "RaceSpeed", 130, ARaceDirector::RivalSpeed);
		Share(P, TEXT("How many mistakes they make"), "RaceMistakes", 500, ARaceDirector::RivalMistakes);
		P.Switch(TEXT("Rivals back out when stuck"), "RaceBackOut", [] { return ARaceDirector::bRivalBackOut; }, [](bool b) { ARaceDirector::bRivalBackOut = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Seconds rivals back up"), TEXT(" s"), "RaceBackSeconds", 0.1, 0.3, 2.0, 1, [] { return (double)ARaceDirector::BackOutSeconds; }, [](double V) { ARaceDirector::BackOutSeconds = V; }).Starts(0.7).EveryCar();
		P.Number(TEXT("Seconds before a stuck car is rescued"), TEXT(" s"), "RaceStuckWait", 0.5, 1.5, 10.0, 1, [] { return (double)ARaceDirector::StuckSeconds; }, [](double V) { ARaceDirector::StuckSeconds = V; }).Starts(3.0).EveryCar();
		P.Number(TEXT("A car that moved this far, or will within a second, isn't stuck"), TEXT(" m"), "RaceStuckRoom", 0.5, 1.0, 10.0, 1, [] { return (double)ARaceDirector::StuckRoom; }, [](double V) { ARaceDirector::StuckRoom = V; }).Starts(3.0).EveryCar();
		P.Switch(TEXT("A rival put back on the road stays see-through until nobody is inside it"), "RaceGhostWaits", [] { return ARaceDirector::bGhostWaits; }, [](bool b) { ARaceDirector::bGhostWaits = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Rivals, from the next race on"), TEXT(""), "RaceRivals", 1, 0, 7, 0, [] { return (double)ARaceDirector::RivalCount; }, [](double V) { ARaceDirector::RivalCount = FMath::RoundToInt(V); }).Starts(7).EveryCar();
	});

	static FTunePageMaker Way(TEXT("Go racing"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		// Every course in race_tracks.csv whose level has been imported
		for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (FPackageName::DoesPackageExist(T.Level()))
			P.Action(*(TEXT("Race: ") + T.Title), [Me, Name = T.Name] { UGameplayStatics::OpenLevel(Me->World(), FName(*FRaceData::Get().Track(Name).Level())); }, [] { return FString(TEXT("Press Enter")); });
	}, [](UWorld* W) { return !Race(W); });
}
