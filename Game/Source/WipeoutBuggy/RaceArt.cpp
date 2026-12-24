// Race art: what a race only asks for when it's first used gets loaded before its start instead.
//
// A race asks for the seagull's model and its flying the first time somebody throws one. The game then stops until the files are there,
// in the middle of the driving. This file asks for those things in the background as soon as the race's level is open, and waits for
// whatever is still missing at the start signal, where a wait isn't felt.
//
// It adds one switch to FSpeedSwitches, so it's on the F1 pages "Race speed" and "What costs speed":
//   RaceLoadFirst   Before the start (the default) / When first used (as before)
//   -SpeedTest=race_saltrush -SpeedCount -SpeedOff=RaceLoadFirst   counts the files the race waits for the old way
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
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Paths.h"
#include "RaceDirector.h"
#include "RoundPreload.h"
#include "SpeedCount.h"
#include "SpeedSwitches.h"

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
	static TSharedPtr<FStreamableHandle> Coming;
	static TWeakObjectPtr<UWorld> Seen;
	static TWeakObjectPtr<ARaceDirector> Race;
	static bool bAsked = false, bDriving = false;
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
			bAsked = bDriving = false;
			if (TActorIterator<ARaceDirector> It(World); It) Race = *It;
		}
		if (!Race.IsValid()) return;
		if (!bAsked && !bLate) { bAsked = true; Ask(); }
		const bool bNow = Race->GetPhase() == ERacePhase::Race;
		if (bNow && !bDriving)
		{
			// The start signal. What isn't there yet has to come now: a longer "GO" isn't felt, a stop in the first bend is.
			if (Coming && Coming->IsLoadingInProgress() && !bLate) Coming->WaitUntilComplete();
			LoadsAtStart = FSpeedCount::BlockingLoads;
		}
		bDriving = bNow;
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
		Sw.Title = TEXT("Race: load the seagull, items and HUD pictures before the start");
		Sw.Choices = { { TEXT("Before the start"), 0.f }, { TEXT("When first used"), 1.f } };
		Sw.bOptimization = true;
		Sw.Apply = [](float Val) { bLate = Val > 0.5f; };
		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find it.
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}
