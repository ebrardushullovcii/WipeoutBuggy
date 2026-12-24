// Saves every picture of a few seconds of a speed test, for Game/Tools/film_looks.py, which films the same seconds once per look and puts them side by side.
//   -SpeedTest=merged_crowd -LookFilm=<folder> [-LookFilmFrom=2] [-LookFilmSeconds=6] [-SpeedVideoLocked] -benchmark -UseFixedTimeStep -FPS=60
// The camera drives along behind the car. With -SpeedVideoLocked it stays where the speed test puts it.
// The scenes always start from the same dice and the car drives by itself, so with a fixed time step two films show the same moments.
#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RoundController.h"
#include "UnrealClient.h"

namespace LookFilm
{
	static FString Folder;
	static float From = 2.f, Seconds = 6.f;
	static int32 Picture = 0;
	static bool bLocked = false;

	static bool Tick(float)
	{
		const UWorld* World = nullptr;
		if (GEngine)
			for (const FWorldContext& C : GEngine->GetWorldContexts())
				if (C.World() && C.World()->IsGameWorld()) World = C.World();
		if (!World) return true;
		if (!bLocked) if (ARoundController* Player = Cast<ARoundController>(World->GetFirstPlayerController())) Player->Watch.Reset();
		if (World->GetTimeSeconds() < From) return true;
		if (World->GetTimeSeconds() < From + Seconds)
		{
			FScreenshotRequest::RequestScreenshot(Folder / FString::Printf(TEXT("%05d.png"), ++Picture), false, false);
			return true;
		}
		UE_LOG(LogTemp, Display, TEXT("LookFilm: %d pictures in %s"), Picture, *Folder);
		FPlatformMisc::RequestExit(false);
		return false;
	}

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (!FParse::Value(Cmd, TEXT("LookFilm="), Folder) || Folder.IsEmpty()) return;
		FParse::Value(Cmd, TEXT("LookFilmFrom="), From);
		FParse::Value(Cmd, TEXT("LookFilmSeconds="), Seconds);
		bLocked = FParse::Param(Cmd, TEXT("SpeedVideoLocked"));
		Folder = FPaths::ConvertRelativePathToFull(Folder.TrimQuotes());
		IFileManager::Get().MakeDirectory(*Folder, true);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	});
}
