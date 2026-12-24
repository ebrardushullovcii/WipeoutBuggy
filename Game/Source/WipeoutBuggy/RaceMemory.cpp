// Race memory: Unreal clears out what nobody uses any more every 180 seconds, wherever the race is by then.
//
// While it does, the game stands still: 24 ms in the cloud's Salt Rush, where a picture otherwise takes 1 ms, and that was the only
// long picture in three minutes of racing. Every race that still ran 180 seconds after its level opened got one, somewhere in a bend.
// The rounds already clear between two waves for the same reason.
//
// So a race clears at its start signal instead, unless its level has just opened and cleared anyway, and then holds the clearing back
// while the cars drive. Two seconds after the finish, with the cars rolling out, Unreal may clear again.
// A race throws little away: 585 things in three minutes against the 54,000 it holds. After 15 minutes one clearing goes through anyway.
//
// It adds one switch to FSpeedSwitches, so it's on the F1 pages "Race speed" and "What costs speed":
//   RaceClearMemory   At the start and after the finish (the default) / Every 180 seconds (as before)
//   -SpeedTest=race_saltrush -SpeedSeconds=180 -LongPictures=8                           no picture over 8 ms
//   -SpeedTest=race_saltrush -SpeedSeconds=180 -LongPictures=8 -SpeedOff=RaceClearMemory one, 180 s after the level opened
// F1's "Run memory cleanup now" still works in a race: Unreal lets a clearing that somebody asked for through.
#include "RaceMemory.h"
#include "Engine/Engine.h"
#include "Engine/EngineBaseTypes.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/PlatformTime.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "RaceDirector.h"
#include "SpeedSwitches.h"
#include "UObject/UObjectGlobals.h"

namespace RaceMemory
{
	/** A clearing this fresh is good for the whole race. */
	constexpr double Fresh = 20.0;
	/** After the finish, before Unreal may clear again. */
	constexpr double RollOut = 2.0;
	/** The longest time without any clearing. */
	constexpr double Longest = 900.0;

	/** The switch: every 180 seconds, as before. */
	static bool bAnyTime = false;
	static TWeakObjectPtr<UWorld> Seen;
	static TWeakObjectPtr<ARaceDirector> Race;
	static ERacePhase Was = ERacePhase::Done;
	static double ClearedAt = 0.0, ClearBegan = 0.0, LastMs = 0.0, DoneAt = 0.0;
	/** Clearings that came due in this race and were held back. */
	static bool bHolding = false;

	static void Tick(UWorld* World, ELevelTick, float)
	{
		if (!World || !World->IsGameWorld() || !GEngine) return;
		if (Seen != World)
		{
			Seen = World;
			Race.Reset();
			Was = ERacePhase::Done; bHolding = false;
			if (TActorIterator<ARaceDirector> It(World); It) Race = *It;
		}
		if (!Race.IsValid()) return;
		const ERacePhase Phase = Race->GetPhase();
		const double Now = FPlatformTime::Seconds();
		const bool bBegins = Phase != Was && Phase != ERacePhase::Done;
		if (Phase == ERacePhase::Done && Was != ERacePhase::Done) DoneAt = Now;
		Was = Phase;
		bHolding = false;
		if (bAnyTime) return;
		// A countdown or a start signal: clear now, where a longer picture isn't felt, so that the race has all of its time.
		if (bBegins && Now - ClearedAt > Fresh) { GEngine->ForceGarbageCollection(false); return; }
		const bool bDrives = Phase == ERacePhase::Race || (Phase == ERacePhase::Done && Now - DoneAt < RollOut);
		// Not while Unreal is still putting away what the last clearing found: that work is spread over many pictures and has to finish.
		if (!bDrives || Now - ClearedAt > Longest || IsIncrementalPurgePending() || IsIncrementalUnhashPending() || IsIncrementalReachabilityAnalysisPending()) return;
		GEngine->DelayGarbageCollection();
		bHolding = true;
	}

	FString Told(UWorld* World)
	{
		if (ClearedAt <= 0.0) return TEXT("Not cleared yet");
		const FString Last = FString::Printf(TEXT("%.0f s ago, it took %.0f ms"), FPlatformTime::Seconds() - ClearedAt, LastMs);
		return World && Seen == World && bHolding ? Last + TEXT(". Held back while the race runs") : Last;
	}

	static void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "RaceClearMemory";
		Sw.Category = TEXT("RaceSpeed");
		Sw.Title = TEXT("Race: clear memory at the start and after the finish, not while driving");
		Sw.Choices = { { TEXT("At the start and after the finish"), 0.f }, { TEXT("Every 180 seconds"), 1.f } };
		Sw.bOptimization = true;
		Sw.Apply = [](float Val) { bAnyTime = Val > 0.5f; };
		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);
		FCoreUObjectDelegates::GetPreGarbageCollectDelegate().AddLambda([] { ClearBegan = FPlatformTime::Seconds(); });
		FCoreUObjectDelegates::GetPostGarbageCollect().AddLambda([] { ClearedAt = FPlatformTime::Seconds(); if (ClearBegan > 0.0) LastMs = (ClearedAt - ClearBegan) * 1000.0; });
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find it.
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}
