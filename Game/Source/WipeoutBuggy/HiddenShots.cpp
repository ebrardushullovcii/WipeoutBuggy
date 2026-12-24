// Two pictures of the same frozen moment: once the card is asked what's hidden, once it skips hidden things by itself.
// They must look the same. Only with -HiddenShots (or -HiddenShots=<seconds until the first moment>), next to -SpeedTest.
#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "UnrealClient.h"

namespace HiddenShots
{
	// "Asks" comes twice, so the pair shows how much two pictures differ anyway
	static const TCHAR* const Names[] = { TEXT("asks"), TEXT("card"), TEXT("asks-again") };
	static constexpr int32 Moments = 3, WaitPictures = 16;
	static float FirstAt = 6.f, Clock = 0.f;
	static int32 Moment = 0, Step = -1, Wait = 0;
	static FString AskWas, CullWas;

	static IConsoleVariable* Var(const TCHAR* Name) { return IConsoleManager::Get().FindConsoleVariable(Name); }

	static void SetVars(const FString& Ask, const FString& Cull)
	{
		if (IConsoleVariable* V = Var(TEXT("r.AllowOcclusionQueries"))) V->SetWithCurrentPriority(*Ask);
		if (IConsoleVariable* V = Var(TEXT("r.InstanceCulling.OcclusionCull"))) V->SetWithCurrentPriority(*Cull);
	}

	static UWorld* GameWorld()
	{
		if (GEngine)
			for (const FWorldContext& C : GEngine->GetWorldContexts())
				if (C.World() && C.World()->IsGameWorld()) return C.World();
		return nullptr;
	}

	static bool Tick(float Dt)
	{
		UWorld* World = GameWorld();
		if (!World || World->GetTimeSeconds() < 1.f) return true;
		if (Step < 0)
		{
			Clock += FMath::Min(Dt, 0.1f);
			if (Clock < FirstAt + Moment * 4.f) return true;
			if (IConsoleVariable* V = Var(TEXT("r.AllowOcclusionQueries"))) AskWas = V->GetString();
			if (IConsoleVariable* V = Var(TEXT("r.InstanceCulling.OcclusionCull"))) CullWas = V->GetString();
			ARoundGame::bFreezeVisuals = true;
			UGameplayStatics::SetGamePaused(World, true);
			SetVars(TEXT("1"), TEXT("0"));
			Step = 0; Wait = WaitPictures;
			return true;
		}
		if (--Wait > 0) return true;
		if (Step < int32(UE_ARRAY_COUNT(Names)))
		{
			const FString Path = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("SpeedTests/HiddenShots") / FString::Printf(TEXT("%d-%s.png"), Moment + 1, Names[Step]));
			FScreenshotRequest::RequestScreenshot(Path, false, false);
			UE_LOG(LogTemp, Display, TEXT("HiddenShots %s"), *Path);
			// The picture is taken at the end of this frame: change the settings only after it
			Step += 10; Wait = 3;
			return true;
		}
		Step -= 9;
		if (Step < int32(UE_ARRAY_COUNT(Names)))
		{
			const bool bAsk = Step != 1;
			SetVars(bAsk ? TEXT("1") : TEXT("0"), bAsk ? TEXT("0") : TEXT("1"));
			Wait = WaitPictures;
			return true;
		}
		SetVars(AskWas, CullWas);
		UGameplayStatics::SetGamePaused(World, false);
		ARoundGame::bFreezeVisuals = false;
		Step = -1;
		return ++Moment < Moments;
	}

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (!FParse::Param(Cmd, TEXT("HiddenShots")) && !FParse::Value(Cmd, TEXT("HiddenShots="), FirstAt)) return;
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	});
}
