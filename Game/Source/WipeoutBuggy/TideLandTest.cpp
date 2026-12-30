// -TideLand=0: shows one island of Tower Defense by itself and takes pictures of it.
//
//   /Game/Maps/Tide -game -TideLand=<island> [-TideShots=play+low+close] [-TideWait=90] [-TideTag=name]
//
// Pictures go to Saved/TideLand. play is the view of the game, low and close go nearer, coast looks along the beach, top straight down.
#include "CoreMinimal.h"

#if !defined(WB_HARNESS) && !UE_BUILD_SHIPPING
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "TideLand.h"
#include "UnrealClient.h"

namespace TideLandTestLocal
{
	struct FView { const TCHAR* Name; FVector2D At; float Pitch, Yaw, Far, Fov; };
	/** Where it looks on the board, from how far in metres. */
	static const FView Views[] =
	{
		{ TEXT("play"), { 900, 552 }, -52, 0, 235, 30 },
		{ TEXT("low"), { 330, 640 }, -34, 25, 75, 40 },
		{ TEXT("close"), { 380, 380 }, -30, -35, 36, 45 },
		{ TEXT("coast"), { 240, 960 }, -14, 60, 40, 55 },
		{ TEXT("top"), { 740, 545 }, -89.9f, 0, 330, 30 },
	};
	static TWeakObjectPtr<ACameraActor> Cam;
	static TArray<int32> Todo;
	static int32 Waited = 0, Wait = 90, Island = 0;
	static FString Tag;

	static void Tick(UWorld* World, ELevelTick, float)
	{
		if (!World || !World->IsGameWorld()) return;
		APlayerController* Player = World->GetFirstPlayerController();
		if (!Player) return;
		if (!Cam.IsValid())
		{
			if (++Waited < 10) return;
			ATideLand* Land = World->SpawnActor<ATideLand>();
			Land->Show(Island);
			Cam = World->SpawnActor<ACameraActor>();
			Cam->GetCameraComponent()->bConstrainAspectRatio = false;
			Waited = 0;
		}
		if (Player->GetViewTarget() != Cam.Get()) Player->SetViewTarget(Cam.Get());
		if (Todo.IsEmpty()) { if (++Waited > 20) FPlatformMisc::RequestExit(false); return; }
		const FView& V = Views[Todo[0]];
		const FRotator Turn(V.Pitch, V.Yaw, 0);
		Cam->SetActorLocationAndRotation(FVector(ATideLand::ToWorld(V.At), 0) - Turn.Vector() * V.Far * 100.f, Turn);
		Cam->GetCameraComponent()->SetFieldOfView(V.Fov);
		if (++Waited < Wait) return;
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("TideLand") / FString::Printf(TEXT("%s%d-%s.png"), *Tag, Island, V.Name), false, false);
		Todo.RemoveAt(0); Waited = 0;
	}

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		if (!FParse::Value(FCommandLine::Get(), TEXT("TideLand="), Island)) return;
		FString Names = TEXT("play");
		FParse::Value(FCommandLine::Get(), TEXT("TideShots="), Names); FParse::Value(FCommandLine::Get(), TEXT("TideWait="), Wait); FParse::Value(FCommandLine::Get(), TEXT("TideTag="), Tag);
		TArray<FString> Parts; Names.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& P : Parts) for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Views)); ++i) if (P == Views[i].Name) Todo.Add(i);
		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);
	});
}
#endif
