// Race art: what a race only asks for when it's first used gets loaded before its start instead.
//
// A race asks for the seagull's model and its flying the first time somebody throws one. The game then stops until the files are there,
// in the middle of the driving. This file asks for those things in the background as soon as the race's level is open, and waits for
// whatever is still missing at the start signal, where a wait isn't felt.
//
// Once the files are there it also makes one of each, hidden: the items, the seagull, and the board and foam under the player's car.
// Making a thing is what gets its shaders ready for the graphics card, and without them the first one stops the picture or shows late.
//
// It also keeps out what a race never shows. Every level with water sets up the finale's set of props for the board under the car,
// and without a round that set asked for all 60 of its models: the surfer king, his riders, the dam's flood. See Brings below.
//
// And at the start signal it waits for everything that is still arriving, its own things or not. A file that arrives in the
// background still takes its last step on the game's own thread, and a big picture's last step is a long one.
//
// It adds two switches to FSpeedSwitches, so they're on the F1 pages "Race speed" and "What costs speed":
//   RaceLoadFirst   Before the start (the default) / When first used (as before)
//   RaceOwnArt      Left out (the default) / Loaded (as before). Counts from the next time a race's level opens.
//   -SpeedTest=race_saltrush -SpeedCount -SpeedOff=RaceLoadFirst   counts the files the race waits for the old way
//   -LoadTest=SaltRush -SpeedOff=RaceOwnArt                        measures a race's level with the finale's art, as before
//
// To add something: put its folder under /Game/Art into Folders below. Nothing else has to change, because Unreal finds a file
// that is already in memory without loading it again.
// The handle is this file's own. The round's loading (RoundArt) lets go of its things when a race opens, so nothing here may lean on it.
#include "RaceArt.h"
#include "Engine/AssetManager.h"
#include "Engine/EngineBaseTypes.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RoundPreload.h"
#include "SpeedCount.h"
#include "SpeedSwitches.h"
#include "WaterSkin.h"

namespace RaceArt
{
	/** Folders under /Game/Art whose things a race asks for only when they're first used. */
	static const TCHAR* const Folders[] = { TEXT("Race/Seagull"), TEXT("Race/Items") };

	/** Race HUD pictures in /Game/Art/Screens (skips tower/card art a race never shows; ~90 small files, ~8 MB). */
	static bool IsRaceScreen(const FString& Name)
	{
		static const TCHAR* const Prefixes[] = {
			TEXT("plate-"), TEXT("life-ring-"), TEXT("boost-"), TEXT("edge-"),
			TEXT("rival-"), TEXT("driver-"), TEXT("gamepad"), TEXT("button-spot-")
		};
		for (const TCHAR* Prefix : Prefixes)
			if (Name.StartsWith(Prefix)) return true;
		static const TCHAR* const Exact[] = {
			TEXT("garage-bolt"), TEXT("controls-sign"), TEXT("hazard-stripes"), TEXT("rope"),
			TEXT("duck"), TEXT("race-start"), TEXT("water-balloon"), TEXT("banana-board"),
			TEXT("mini-wave"), TEXT("seagull-thief"), TEXT("nana"), TEXT("lock")
		};
		for (const TCHAR* Item : Exact)
			if (Name == Item) return true;
		return false;
	}

	/** The switch: load when first used, as before. */
	static bool bLate = false;
	/** The other switch: every set of props brings all of its pieces to a race, as before. */
	static bool bAllArt = false;
	/** What the wait at the last start signal was for, for the screen. */
	static int32 LastWaitFiles = 0;
	static double LastWaitMs = 0.0;
	static TSharedPtr<FStreamableHandle> Coming;
	static TWeakObjectPtr<UWorld> Seen;
	static TWeakObjectPtr<ARaceDirector> Race;
	static bool bAsked = false, bDriving = false, bReady = false;
	/** FSpeedCount::BlockingLoads when the start signal came. */
	static int32 LoadsAtStart = 0;

	static void Ask()
	{
		TArray<FSoftObjectPath> Paths;
		for (const TCHAR* Folder : Folders)
			for (const FString& Name : RoundPreload::NamesIn(Folder))
				Paths.Emplace(FString::Printf(TEXT("/Game/Art/%s/%s.%s"), Folder, *Name, *Name));
		for (const FString& Name : RoundPreload::NamesIn(TEXT("Screens")))
			if (IsRaceScreen(Name))
				Paths.Emplace(FString::Printf(TEXT("/Game/Art/Screens/%s.%s"), *Name, *Name));
		const int32 Count = Paths.Num();
		if (Count) Coming = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths), FStreamableDelegate(), FStreamableManager::AsyncLoadHighPriority);
		UE_LOG(LogTemp, Display, TEXT("RaceArt: asked for %d things before the start"), Count);
	}

	static void Tick(UWorld* World, ELevelTick, float)
	{
		if (!World || !World->IsGameWorld()) return;
		if (Seen != World)
		{
			// Another level: what the last race needed may go.
			Seen = World;
			Coming.Reset();
			Race.Reset();
			bAsked = bDriving = bReady = false;
			if (TActorIterator<ARaceDirector> It(World); It) Race = *It;
		}
		if (!Race.IsValid()) return;
		if (!bAsked && !bLate) { bAsked = true; Ask(); }
		const bool bNow = Race->GetPhase() == ERacePhase::Race;
		if (bNow && !bDriving)
		{
			// The start signal. What isn't there yet has to come now: a longer "GO" isn't felt, a stop in the first bend is.
			if (Coming && Coming->IsLoadingInProgress() && !bLate) Coming->WaitUntilComplete();
			LastWaitFiles = 0; LastWaitMs = 0.0;
			if (!bLate && IsAsyncLoading())
			{
				// And whatever else is on its way: the level's own things, sounds, a set of props. They would arrive in the first bends.
				const double From = FPlatformTime::Seconds();
				LastWaitFiles = GetNumAsyncPackages();
				FlushAsyncLoading();
				LastWaitMs = (FPlatformTime::Seconds() - From) * 1000.0;
				UE_LOG(LogTemp, Display, TEXT("RaceArt: waited %.0f ms at the start signal for %d files that were still arriving"), LastWaitMs, LastWaitFiles);
			}
			LoadsAtStart = FSpeedCount::BlockingLoads;
		}
		if (!bReady && bAsked && (bNow || !IsAsyncLoading()))
		{
			// The files are there. Now one of each is made and hidden, which has its shaders made for the graphics card too, a few seconds before anybody uses it.
			bReady = true;
			const double From = FPlatformTime::Seconds();
			Race->ReadyItems();
			if (AWaterSkin* Skin = AWaterSkin::Get(World)) Skin->Ready();
			UE_LOG(LogTemp, Display, TEXT("RaceArt: made the items, the seagull and the car's board ready %s, in %.1f ms"), bNow ? TEXT("at the start signal") : TEXT("before the start"), (FPlatformTime::Seconds() - From) * 1000.);
		}
		bDriving = bNow;
	}

	bool Brings(const UWorld* World, const TCHAR* File, FName Piece)
	{
		if (bAllArt || !World || !World->GetAuthGameMode<ARaceGameMode>()) return true;
		// The rounds' weapons and finds. A race only has the shopping cart's lost wheel and its receipt, see RaceCartWheel.h.
		if (FCString::Stricmp(File, TEXT("props.json")) == 0) return Piece == "Find_Lost_wheel" || Piece == "Find_Receipt";
		if (FCString::Stricmp(File, TEXT("finale.json")) != 0) return true;
		// What only the tower game's finale shows: the surfer king and his board, the riders, the foam of the big wave, what the flood lifts, the dam and the plughole.
		// Anything new in the set comes along until somebody adds it here, because a piece that is missing makes the game stop and wait when it's first shown.
		const FString Name = Piece.ToString();
		for (const TCHAR* Start : { TEXT("King"), TEXT("Rider"), TEXT("Foam"), TEXT("SoapSurfer"), TEXT("RideRing"), TEXT("Lift"), TEXT("Dam"), TEXT("Plughole") }) if (Name.StartsWith(Start)) return false;
		return true;
	}

	FString WaitedAtStart(UWorld* World)
	{
		if (!World || Seen != World || !Race.IsValid()) return TEXT("Not in a race");
		if (!bDriving) return TEXT("Counts at the start signal");
		return LastWaitFiles ? FString::Printf(TEXT("%.0f ms for %d files"), LastWaitMs, LastWaitFiles) : FString(TEXT("Everything was there"));
	}

	FString Waited(UWorld* World)
	{
		if (!World || Seen != World || !Race.IsValid()) return TEXT("Not in a race");
		if (!bDriving) return TEXT("Counts from the start signal");
		const int32 Count = FSpeedCount::BlockingLoads - LoadsAtStart;
		return Count ? FString::Printf(TEXT("%d, the last one %s"), Count, *FPaths::GetCleanFilename(FSpeedCount::BlockingLoadNames.Num() ? FSpeedCount::BlockingLoadNames.Last() : FString())) : FString(TEXT("None"));
	}

	void TellWaited(UWorld* World)
	{
		if (!World || Seen != World || !Race.IsValid()) return;
		const int32 From = FMath::Min(LoadsAtStart, FSpeedCount::BlockingLoadNames.Num());
		UE_LOG(LogTemp, Display, TEXT("RaceArt: this race stopped and waited for %d files since its start signal"), FSpeedCount::BlockingLoads - LoadsAtStart);
		for (int32 i = From; i < FSpeedCount::BlockingLoadNames.Num(); ++i) UE_LOG(LogTemp, Display, TEXT("RaceArt:   %s"), *FSpeedCount::BlockingLoadNames[i]);
	}

	static void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "RaceLoadFirst";
		Sw.Category = TEXT("RaceSpeed");
		Sw.Title = TEXT("Race: load and prepare the seagull, items and HUD pictures before the start");
		Sw.Choices = { { TEXT("Before the start"), 0.f }, { TEXT("When first used"), 1.f } };
		Sw.bOptimization = true;
		Sw.Apply = [](float Val) { bLate = Val > 0.5f; };
		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);

		FSpeedSwitch& Own = FSpeedSwitches::All().AddDefaulted_GetRef();
		Own.Key = "RaceOwnArt";
		Own.Category = TEXT("RaceSpeed");
		Own.Title = TEXT("Race: leave out the tower finale's models and pictures (from the next race)");
		Own.Choices = { { TEXT("Left out"), 0.f }, { TEXT("Loaded"), 1.f } };
		Own.bOptimization = true;
		Own.Apply = [](float Val) { bAllArt = Val > 0.5f; };
		// The command line's switches are applied once a level has begun to play, and by then its sets of props are set up. So the first level reads this one here.
		if (FString Off; FParse::Value(FCommandLine::Get(), TEXT("SpeedOff="), Off))
		{
			TArray<FString> Keys;
			Off.ParseIntoArray(Keys, TEXT("+"));
			for (const FString& Key : Keys) bAllArt |= Key.Equals(TEXT("RaceOwnArt"), ESearchCase::IgnoreCase) || Key.Equals(TEXT("all"), ESearchCase::IgnoreCase);
		}
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find it.
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}
