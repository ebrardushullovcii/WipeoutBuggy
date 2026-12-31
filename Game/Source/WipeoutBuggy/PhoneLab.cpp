#include "CoreMinimal.h"

// For measuring only, and not in the players' version: takes console commands while the iPhone app runs, so one start is enough to compare many settings.
// Put them into Saved/lab.txt, one per line. The game runs them within a quarter of a second, takes the file away and writes "PhoneLab: ..." into the log.
#if PLATFORM_IOS && !UE_BUILD_SHIPPING
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace PhoneLab
{
	static bool Look(float)
	{
		const FString File = FPaths::ProjectSavedDir() / TEXT("lab.txt");
		TArray<FString> Lines;
		if (!GEngine || !IFileManager::Get().FileExists(*File) || !FFileHelper::LoadFileToStringArray(Lines, *File)) return true;
		IFileManager::Get().Delete(*File);
		UWorld* World = nullptr;
		for (const FWorldContext& C : GEngine->GetWorldContexts()) if (C.WorldType == EWorldType::Game && C.World()) World = C.World();
		for (const FString& Line : Lines)
			if (const FString Command = Line.TrimStartAndEnd(); !Command.IsEmpty())
				UE_LOG(LogTemp, Display, TEXT("PhoneLab: %s: %s"), *Command, GEngine->Exec(World, *Command) ? TEXT("done") : TEXT("UNKNOWN"));
		return true;
	}

	static struct FStart
	{
		FStart() { FCoreDelegates::OnPostEngineInit.AddLambda([] { FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Look), .25f); }); }
	} Start;
}
#endif
