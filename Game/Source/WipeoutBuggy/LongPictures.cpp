// Long pictures: names every picture that took longer than 60 ms, and what the game was doing in it.
//
// A race at 150 pictures a second still feels bad if one picture in a thousand takes a fifth of a second. Averages hide those, so this
// writes one line per long picture into the log:
//   Long picture: 419 ms, 2.9 s after SaltRush opened. 37 files arrived in the background (T_Cannon_0, ...), 0 waited for, memory cleared for 0 ms
// The three reasons it can see are the three that stop the game's own thread: files arriving that were asked for in the background
// (their last step always runs between two pictures), files the game stopped and waited for, and Unreal clearing memory.
// Where there is a graphics card, the line ends with the time of the game's own thread, of the thread that prepares the drawing and
// of the graphics card for that picture. A long picture with none of the three reasons and a short game thread is the graphics side:
// a material that is drawn for the first time, for one. The cloud has no graphics card and sees only the three reasons.
//
// On whenever a speed test runs, with -LongPictures on the command line, or from the F1 page "Race speed". -LongPictures=30 sets another limit in ms.
// Files arriving can only be named in the editor's game, which is what the PC and Mac measure with. A packaged game still counts the other two.
#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "DynamicRHI.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/PlatformTime.h"
#include "LongPictures.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "RenderTimer.h"
#include "SpeedCount.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"

namespace LongPictures
{
	static double Limit = 60.0;
	static bool bOn = false;
	/** Since the last picture. */
	static TArray<FString> Arrived;
	static int32 ArrivedCount = 0, WaitedAt = 0;
	static double ClearMs = 0.0, ClearBegan = 0.0;
	static double LastPicture = 0.0, OpenedAt = 0.0;
	static TWeakObjectPtr<UWorld> Seen;
	/** For this level. */
	static int32 Count = 0;
	static double Longest = 0.0;
	static FString LongestWhy;
	/** Long pictures made on purpose: how often, and when the last one was. */
	static int32 Made = 0;
	static double MadeAt = 0.0;
	static bool bJustMade = false;

	static UWorld* GameWorld()
	{
		if (!GEngine) return nullptr;
		for (const FWorldContext& C : GEngine->GetWorldContexts()) if ((C.WorldType == EWorldType::Game || C.WorldType == EWorldType::PIE) && C.World()) return C.World();
		return nullptr;
	}

	static bool Picture(float)
	{
		const double Now = FPlatformTime::Seconds();
		UWorld* World = GameWorld();
		const double Took = (Now - LastPicture) * 1000.0;
		const bool bNewLevel = Seen != World;
		if (bNewLevel) { Seen = World; OpenedAt = Now; Count = 0; Longest = 0.0; LongestWhy.Reset(); }
		// The first picture of a level holds the whole opening, which the loading test measures.
		if (bOn && World && !bNewLevel && LastPicture > 0.0 && Took > Limit && World->HasBegunPlay())
		{
			const int32 Waited = FSpeedCount::BlockingLoads - WaitedAt;
			FString Names;
			for (int32 i = 0; i < FMath::Min(Arrived.Num(), 6); ++i) Names += (i ? TEXT(", ") : TEXT("")) + FPackageName::GetShortName(Arrived[i]);
			FString Why = ArrivedCount ? FString::Printf(TEXT("%d files arrived in the background (%s%s)"), ArrivedCount, *Names, ArrivedCount > 6 ? TEXT(", ...") : TEXT("")) : FString(TEXT("no file arrived"));
			Why += FString::Printf(TEXT(", %d waited for, memory cleared for %.0f ms"), Waited, ClearMs);
			if (const double Game = FPlatformTime::ToMilliseconds(GGameThreadTime), Draw = FPlatformTime::ToMilliseconds(GRenderThreadTime); Game > 0.0 || Draw > 0.0)
				Why += FString::Printf(TEXT(". Game thread %.0f ms, drawing %.0f ms, graphics card %.0f ms"), Game, Draw, FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
			if (bJustMade) Why += TEXT(". Made on purpose, from F1");
			++Count;
			if (Took > Longest) { Longest = Took; LongestWhy = Why; }
			UE_LOG(LogTemp, Display, TEXT("Long picture: %.0f ms, %.1f s after %s opened. %s"), Took, Now - OpenedAt, *World->GetMapName(), *Why);
		}
		LastPicture = Now;
		Arrived.Reset(); ArrivedCount = 0; ClearMs = 0.0;
		WaitedAt = FSpeedCount::BlockingLoads;
		bJustMade = false;
		if (Made > 0 && World && World->HasBegunPlay() && Now - MadeAt >= (Made == 1 ? 5.0 : 1.0))
		{
			FPlatformProcess::Sleep(0.25f);
			MadeAt = FPlatformTime::Seconds();
			bJustMade = true;
		}
		return true;
	}

	FString Told()
	{
		if (!bOn) return TEXT("Off");
		return Count ? FString::Printf(TEXT("%d, the longest %.0f ms: %s"), Count, Longest, *LongestWhy) : FString::Printf(TEXT("None over %.0f ms since this level opened"), Limit);
	}

	void Turn() { bOn = !bOn; Count = 0; Longest = 0.0; LongestWhy.Reset(); }

	int32 Practice() { return Made; }
	void SetPractice(int32 Way) { Made = FMath::Clamp(Way, 0, 2); MadeAt = FPlatformTime::Seconds(); }

	static void Begin()
	{
		FString Tests;
		bOn = FParse::Param(FCommandLine::Get(), TEXT("LongPictures")) || FParse::Value(FCommandLine::Get(), TEXT("LongPictures="), Limit) || FParse::Value(FCommandLine::Get(), TEXT("SpeedTest="), Tests);
		Limit = FMath::Max(Limit, 5.0);
		FParse::Value(FCommandLine::Get(), TEXT("TryLongPictures="), Made); // the F1 line for a test: 1 or 2
		Made = FMath::Clamp(Made, 0, 2);
#if WITH_EDITOR
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([](const FEndLoadPackageContext& Context)
		{
			for (const UPackage* Package : Context.LoadedPackages)
			{
				if (!Package) continue;
				++ArrivedCount;
				if (Arrived.Num() < 6) Arrived.Add(Package->GetName());
			}
		});
#endif
		FCoreUObjectDelegates::GetPreGarbageCollectDelegate().AddLambda([] { ClearBegan = FPlatformTime::Seconds(); });
		FCoreUObjectDelegates::GetPostGarbageCollect().AddLambda([] { if (ClearBegan > 0.0) ClearMs += (FPlatformTime::Seconds() - ClearBegan) * 1000.0; ClearBegan = 0.0; });
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Picture));
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Begin); });
}
