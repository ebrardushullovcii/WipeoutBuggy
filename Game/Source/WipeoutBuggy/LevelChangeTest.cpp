#include "LevelChangeTest.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "CarModels.h"
#include "Containers/Ticker.h"
#include "Crowd.h"
#include "Kismet/GameplayStatics.h"
#include "Loadout.h"
#include "MapActors.h"
#include "MapForces.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UnrealType.h"
#include "WeaponAlienAbduction.h"
#include "WeaponKraken.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "WeaponStormGrid.h"
#include "WeaponTells.h"

namespace
{
	enum class EStop : uint8 { Begin, Race, Map, MapPlays, Over };
	using FValues = TMap<FString, FString>;

	/** Everything about the cars of a race that a round could have changed: the numbers they drive with, what they are made of and what the map does to them. */
	FValues ValuesOf(const ARaceDirector& Race)
	{
		FValues Out;
		const auto Number = [&Out](const FString& Key, double V) { Out.Add(Key, FString::SanitizeFloat(FMath::RoundToDouble(V * 1000.) / 1000.)); };
		const auto Tuning = [&Out](const FString& Whose, const UBuggyTuning& T)
		{
			for (TFieldIterator<FProperty> P(T.GetClass()); P; ++P) { FString V; P->ExportTextItem_InContainer(V, &T, nullptr, nullptr, PPF_None); Out.Add(Whose + TEXT(" tuning ") + P->GetName(), V); }
		};
		Tuning(TEXT("shared"), UBuggyTuning::Get());
		Number(TEXT("racers"), Race.GetRacers().Num());
		for (const FRacer& X : Race.GetRacers())
		{
			const FString Who = X.bPlayer ? FString(TEXT("player")) : X.Row.Name.ToString();
			Out.Add(Who + TEXT(" type"), X.Type.Name.ToString());
			Number(Who + TEXT(" mass"), X.Type.Mass); Number(Who + TEXT(" top speed share"), X.Type.TopSpeed); Number(Who + TEXT(" push share"), X.Type.Accel);
			Number(Who + TEXT(" boost speed share"), X.Type.BoostSpeed); Number(Who + TEXT(" boost seconds"), X.Type.BoostSeconds); Number(Who + TEXT(" boost per second"), X.Type.BoostPerSecond);
			Number(Who + TEXT(" side grip"), X.Type.SideGrip); Number(Who + TEXT(" toughness"), X.Type.Toughness); Number(Who + TEXT(" ram power"), X.Type.RamPower); Number(Who + TEXT(" ram damage"), X.Type.RamDamage);
			Number(Who + TEXT(" pace"), X.Row.Pace); Number(Who + TEXT(" fight"), X.Row.Fight); Number(Who + TEXT(" brave"), X.Row.Brave); Number(Who + TEXT(" slips"), X.Row.Slips);
			Number(Who + TEXT(" item wait"), X.Row.ItemWait); Number(Who + TEXT(" tricks"), X.Row.Tricks); Number(Who + TEXT(" grid"), X.Row.Grid);
			Number(Who + TEXT(" car top"), X.CarTop); Number(Who + TEXT(" car boost"), X.CarBoost); Number(Who + TEXT(" most health"), X.MostHealth); Number(Who + TEXT(" keeps"), X.Keeps);
			if (!X.Car) continue;
			Tuning(Who, X.Car->Tuning());
			const FMapForces& Map = X.Car->GetMapForces();
			Out.Add(Who + TEXT(" car"), X.Car->Model().Name.ToString());
			Out.Add(Who + TEXT(" map pull"), Map.Pull.ToString()); Out.Add(Who + TEXT(" map carry"), Map.Carry.ToString());
			Number(Who + TEXT(" map gravity in the air"), Map.AirGravity); Number(Who + TEXT(" map gravity on the ground"), Map.GroundGravity); Number(Who + TEXT(" map grip"), Map.Grip);
			Number(Who + TEXT(" map flip air"), Map.FlipMinAir); Number(Who + TEXT(" map float"), Map.bFloat); Number(Who + TEXT(" own gravity in the air"), X.Car->MapGravity());
			Number(Who + TEXT(" speed through"), X.Car->GetThrough()); Number(Who + TEXT(" boost gain"), X.Car->GetBoostGain()); Number(Who + TEXT(" size"), X.Car->GetSize());
			Number(Who + TEXT(" sound"), X.Car->SoundScale); Number(Who + TEXT(" nose up"), X.Car->StuntNose());
		}
		return Out;
	}

	struct FTraveller
	{
		TWeakObjectPtr<UGameInstance> Game;
		TArray<FRaceTrackRow> Races;
		FName Home = "Coast";
		EStop Stop = EStop::Begin;
		/** 0 goes through the races without a round, 1 comes from a round each time. */
		int32 Pass = 0, At = 0;
		/** Levels that have opened so far, and how many there were when the next one was asked for. */
		int32 Opened = 0, AskedAt = -1;
		bool bHere = true;
		float Been = 0.f, Seconds = 20.f, Settle = 6.f;
		int32 Checks = 0, Wrong = 0;
		TMap<FName, FValues> Before;
		TSet<FString> PlayedSet;

		void Say(bool bOk, const FString& What)
		{
			++Checks;
			if (!bOk) ++Wrong;
			UE_LOG(LogTemp, Display, TEXT("LevelChange: %s %s: %s"), bOk ? TEXT("ok   ") : TEXT("WRONG"), Stop == EStop::Race && Races.IsValidIndex(At) ? *Races[At].Name.ToString() : *Home.ToString(), *What);
		}
		void Leave(const UWorld* W, const FString& Level, EStop To)
		{
			Stop = To; AskedAt = Opened; bHere = false; Been = 0.f;
			UGameplayStatics::SetGamePaused(W, false);
			UGameplayStatics::OpenLevel(W, FName(*Level));
		}
		void ToRace(const UWorld* W) { Leave(W, Races[At].Level(), EStop::Race); }
		void ToMap(const UWorld* W) { Leave(W, TEXT("/Game/Maps/") + Home.ToString(), EStop::Map); }

		/** Sets everything the weapons can tell the rest of the game, as far in the future as no round goes. */
		static void TellAll(const ARoundGame& Round)
		{
			const double Far = Round.Crowd()->Clock() + 100000.;
			FSecondPlace::Now = Round.Car()->GetActorTransform(); FSecondPlace::DamageShare = .5f;
			FCarSafe::Until = Far;
			FMoonTime::From = 0.; FMoonTime::Until = Far; FMoonTime::CarGravity = .3f;
			FTheDrop::At = Round.Crowd()->Clock(); FTheDrop::bNow = true;
			FPluggedIn::Exits.Add(0, 1); FPluggedIn::DamageShare = .5f;
			FStripped::Until.Add(1, Far); FStripped::Taken = 2.f;
			FBouncer::Shut = 0;
			FBigWaveShow::bOn = true; FBigWaveShow::Taken.Add(1, 0.f);
			FSoundStep::Now.Add("smoothie_glass", 3);
		}

		bool Step(float Dt)
		{
			UWorld* W = Game.IsValid() ? Game->GetWorld() : nullptr;
			if (!W) return true;
			Been += Dt;
			if (!bHere)
			{
				// The level that was asked for takes a while, and nothing is looked at in the one that goes.
				if (Opened == AskedAt || !W->HasBegunPlay())
				{
					if (Been < 300.f) return true;
					Say(false, TEXT("the level never opened"));
					Stop = EStop::Over;
				}
				bHere = true; Been = 0.f;
			}
			const ARoundController* Player = Cast<ARoundController>(W->GetFirstPlayerController());
			ARoundGame* Round = Player ? Player->GetRound() : nullptr;
			const ARaceGameMode* Mode = W->GetAuthGameMode<ARaceGameMode>();
			const ARaceDirector* Race = Mode ? Mode->GetDirector() : nullptr;
			switch (Stop)
			{
			case EStop::Begin:
				if (Been < Settle) break;
				UE_LOG(LogTemp, Display, TEXT("LevelChange: %d races, from %s, %.0f s of a round before each"), Races.Num(), *Home.ToString(), Seconds);
				Say(FWeaponTells::Left().IsEmpty(), TEXT("nothing is set before anything was played"));
				ToRace(W);
				break;
			case EStop::Race:
			{
				if (Been < Settle) break;
				if (!Race || !Race->GetRacers().Num()) { if (Been < 60.f) break; Say(false, TEXT("no race began in this level")); }
				const FValues Now = Race ? ValuesOf(*Race) : FValues();
				if (Pass == 0)
				{
					if (Race) Say(Now.Num() > 100, FString::Printf(TEXT("noted %d values of %d cars, without a round before"), Now.Num(), Race->GetRacers().Num()));
					Before.Add(Races[At].Name, Now);
					if (++At < Races.Num()) { ToRace(W); break; }
					Pass = 1; At = 0;
					ToMap(W);
					break;
				}
				const FString Left = FWeaponTells::Left();
				Say(Left.IsEmpty(), Left.IsEmpty() ? FString(TEXT("nothing of what the weapons told the round is left")) : TEXT("the round is over, but still set: ") + Left);
				const FValues& Was = Before.FindOrAdd(Races[At].Name);
				TArray<FString> Changed;
				for (const TPair<FString, FString>& V : Now) if (const FString* Old = Was.Find(V.Key); !Old || *Old != V.Value) Changed.Add(FString::Printf(TEXT("%s was %s, is %s"), *V.Key, Old ? **Old : TEXT("not there"), *V.Value));
				for (const TPair<FString, FString>& V : Was) if (!Now.Contains(V.Key)) Changed.Add(FString::Printf(TEXT("%s was %s, is not there"), *V.Key, *V.Value));
				Changed.Sort();
				Say(Changed.IsEmpty() && Now.Num() > 100, FString::Printf(TEXT("%d of %d values of the cars are different after a round"), Changed.Num(), Now.Num()));
				for (const FString& C : Changed) UE_LOG(LogTemp, Display, TEXT("LevelChange:       %s"), *C);
				if (++At < Races.Num()) ToMap(W); else Stop = EStop::Over;
				break;
			}
			case EStop::Map:
				if (!Round || !Round->Car() || !Round->Crowd() || !Round->Arms()) { if (Been < 60.f) break; Say(false, TEXT("no round began in this level")); Stop = EStop::Over; break; }
				if (Been < Settle) break;
				Say(FWeaponTells::Left().IsEmpty(), TEXT("the round starts with nothing set"));
				if (Player->Menu()) Player->Menu()->Open(EMenu::None);
				// The seven whose round effects reach beyond the weapon, so the game sets them by itself as well.
				for (const FName Merge : { FName("MeteorShower"), FName("DanceFloor"), FName("StormGrid"), FName("GhostArmy"), FName("FireTornado"), FName("AlienAbduction"), FName("Kraken") })
					Round->Arms()->Load.Give(Merge, FLoadout::MostWeaponLevel(Merge));
				Round->Arms()->Refresh();
				if (Round->CanStartWave()) Round->StartWave();
				PlayedSet.Reset();
				Stop = EStop::MapPlays; Been = 0.f;
				break;
			case EStop::MapPlays:
			{
				if (!Round || !Round->Car() || !Round->Crowd()) { Say(false, TEXT("the round is gone")); Stop = EStop::Over; break; }
				TArray<FString> Set;
				FWeaponTells::Left().ParseIntoArray(Set, TEXT(", "));
				PlayedSet.Append(Set);
				if (Been < Seconds) break;
				UE_LOG(LogTemp, Display, TEXT("LevelChange:       the weapons set by themselves in %.0f s: %s"), Seconds, PlayedSet.Num() ? *FString::Join(PlayedSet.Array(), TEXT(", ")) : TEXT("nothing"));
				TellAll(*Round);
				FWeaponTells::Left().ParseIntoArray(Set, TEXT(", "));
				Say(Set.Num() == 9, FString::Printf(TEXT("all 9 are set when the round is left for the race, the test finds %d"), Set.Num()));
				ToRace(W);
				break;
			}
			default:
				UE_LOG(LogTemp, Display, TEXT("LevelChange: %s, %d of %d checks ok, %d races"), Wrong ? TEXT("SOMETHING WRONG") : TEXT("ALL GOOD"), Checks - Wrong, Checks, Races.Num());
				FPlatformMisc::RequestExit(false);
				return false;
			}
			return true;
		}
	};
}

void FLevelChangeTest::Start(UWorld* World)
{
	static bool bRunning = false;
	if (bRunning || !World || !FParse::Param(FCommandLine::Get(), TEXT("LevelChangeTest"))) return; // every level on the way leads through here as well
	bRunning = true;
	const TSharedRef<FTraveller> T = MakeShared<FTraveller>();
	T->Game = World->GetGameInstance();
	T->Home = ADriveMap::NameOf(World);
	FParse::Value(FCommandLine::Get(), TEXT("LevelChangeSeconds="), T->Seconds);
	// -LevelChangeRaces=PipeDream+BlackRun for some of them. Without it, every race that has a level.
	FString Only;
	TArray<FString> Wanted;
	if (FParse::Value(FCommandLine::Get(), TEXT("LevelChangeRaces="), Only)) Only.ParseIntoArray(Wanted, TEXT("+"));
	for (const FRaceTrackRow& R : FRaceData::Get().Tracks)
		if ((Wanted.IsEmpty() || Wanted.Contains(R.Name.ToString())) && FPackageName::DoesPackageExist(R.Level())) T->Races.Add(R);
	if (T->Races.IsEmpty()) { UE_LOG(LogTemp, Display, TEXT("LevelChange: SOMETHING WRONG, no race has a level")); FPlatformMisc::RequestExit(false); return; }
	// Outside of any level, because it goes through all of them.
	FCoreUObjectDelegates::PostLoadMapWithWorld.AddLambda([T](UWorld*) { ++T->Opened; });
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([T](float Dt) { return T->Step(FMath::Min(Dt, .1f)); }));
}
