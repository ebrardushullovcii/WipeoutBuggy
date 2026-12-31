// -TideLand=0: shows one island of Tower Defense by itself and takes pictures of it.
//
//   <any map> -game -TideLand=<island, or several as 0+3+7> [-TideShots=play+low+close] [-TideWait=90] [-TideTag=name]
//
// Only the map's light and sky stay. -TideLand=-1 keeps the map itself, to compare with. Pictures go to Saved/TideLand. play is the view of the game, low and close go nearer, coast looks along the beach, top straight down.
#include "CoreMinimal.h"

#if !defined(WB_HARNESS) && !UE_BUILD_SHIPPING
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/Light.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/HUD.h"
#include "GameFramework/Info.h"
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
		{ TEXT("play"), { 900, 545 }, -52, 0, 400, 30 },
		{ TEXT("view"), { 740, 560 }, -38, 0, 262, 40 }, // the lower camera, with real perspective
		{ TEXT("low"), { 330, 640 }, -34, 25, 75, 40 },
		{ TEXT("close"), { 380, 380 }, -30, -35, 36, 45 },
		{ TEXT("coast"), { 240, 960 }, -14, 60, 40, 55 },
		{ TEXT("north"), { 430, 200 }, -28, 0, 62, 45 },
		{ TEXT("start"), { 80, 350 }, -30, -30, 85, 45 },
		{ TEXT("top"), { 740, 545 }, -89.9f, 0, 330, 30 },
		{ TEXT("bare"), { 900, 545 }, -52, 0, 400, 30 }, // no plants and three times the finds, set while it runs like the F1 menu does
	};
	static TWeakObjectPtr<ACameraActor> Cam;
	static TArray<int32> Todo, All, Isles;
	static TWeakObjectPtr<ATideLand> Land;
	static int32 Waited = 0, Wait = 90, Island = 0;
	static FString Tag;

	/** Takes away the map that was loaded, but not its light. */
	static void Empty(UWorld* World)
	{
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			AActor* A = *It;
			if (A->IsA<ALight>() || A->IsA<AInfo>() || A->IsA<APostProcessVolume>() || A->IsA<AController>() || A->IsA<ACameraActor>() || A->IsA<APlayerCameraManager>() || A->IsA<AHUD>()) continue;
			if (const auto* S = Cast<AStaticMeshActor>(A); S && S->GetStaticMeshComponent()->GetStaticMesh() && S->GetStaticMeshComponent()->GetStaticMesh()->GetName().Contains(TEXT("SkySphere"))) continue;
			A->Destroy();
		}
	}

	static void Tick(UWorld* World, ELevelTick, float)
	{
		if (!World || !World->IsGameWorld()) return;
		APlayerController* Player = World->GetFirstPlayerController();
		if (!Player) return;
		if (!Cam.IsValid())
		{
			if (++Waited < 10) return;
			Island = Isles[0]; Isles.RemoveAt(0); Todo = All;
			if (Island >= 0) { Empty(World); Land = World->SpawnActor<ATideLand>(); Land->Show(Island); }
			Cam = World->SpawnActor<ACameraActor>();
			Cam->GetCameraComponent()->bConstrainAspectRatio = false;
			Waited = 0;
		}
		if (Player->GetViewTarget() != Cam.Get()) Player->SetViewTarget(Cam.Get());
		if (UGameViewportClient* View = World->GetGameViewport()) View->bDisableWorldRendering = false; // the menu switches it off
		if (Todo.IsEmpty())
		{
			if (++Waited < 3) return; // the last picture is still being written
			if (Isles.IsEmpty() || !Land.IsValid()) { if (Waited > 8) FPlatformMisc::RequestExit(false); return; }
			Island = Isles[0]; Isles.RemoveAt(0); Todo = All; Waited = 0;
			Land->Show(Island);
		}
		const FView& V = Views[Todo[0]];
		const FRotator Turn(V.Pitch, V.Yaw, 0);
		Cam->SetActorLocationAndRotation(FVector(ATideLand::ToWorld(V.At), 0) - Turn.Vector() * V.Far * 100.f, Turn);
		Cam->GetCameraComponent()->SetFieldOfView(V.Fov);
		if (Waited == 0 && Land.IsValid() && !FCString::Strcmp(V.Name, TEXT("bare"))) { ATideLand::Plants = 0; ATideLand::Finds = 3; ATideLand::Again(); }
		if (++Waited < Wait) return;
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("TideLand") / FString::Printf(TEXT("%s%d-%s.png"), *Tag, Island, V.Name), false, false);
		Todo.RemoveAt(0); Waited = 0;
	}

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		FString Which, Names = TEXT("play");
		if (!FParse::Value(FCommandLine::Get(), TEXT("TideLand="), Which)) return;
		FParse::Value(FCommandLine::Get(), TEXT("TideShots="), Names); FParse::Value(FCommandLine::Get(), TEXT("TideWait="), Wait); FParse::Value(FCommandLine::Get(), TEXT("TideTag="), Tag);
		TArray<FString> Parts; Which.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& P : Parts) Isles.Add(FCString::Atoi(*P));
		if (Isles.IsEmpty()) return;
		Names.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& P : Parts) for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Views)); ++i) if (P == Views[i].Name) All.Add(i);
		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);
	});
}
#endif
