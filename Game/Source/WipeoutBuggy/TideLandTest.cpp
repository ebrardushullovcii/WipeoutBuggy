// -TideLand=0: shows one island of Tower Defense by itself and takes pictures of it.
//
//   <any map> -game -TideLand=<island, or several as 0+3+7> [-TideShots=play+card+low+close] [-TideWait=90] [-TideTag=name] [-TideHour=0..1]
//
//   <any map> -game -TideModels=<Maps/Corn/Meshes/Cow+Map/Tuff_00+...> [-TideWait=40] [-TideTag=name]   the models side by side, 24 to a picture, and how big they are in the log
//
// Only the map's light and sky stay. -TideLand=-1 keeps the map itself, to compare with. Pictures go to Saved/TideLand. play is the view of the game, low and close go nearer, coast looks along the beach, away to the horizon, top straight down.
#include "CoreMinimal.h"

#if !defined(WB_HARNESS) && !UE_BUILD_SHIPPING
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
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
#include "TideIslandShow.h"
#include "TideLand.h"
#include "UnrealClient.h"

namespace TideLandTestLocal
{
	struct FView { const TCHAR* Name; FVector2D At; float Pitch, Yaw, Far, Fov; };
	/** Where it looks on the board, from how far in metres. */
	static const FView Views[] =
	{
		{ TEXT("play"), { 900, 545 }, -52, 0, 400, 30 },
		{ TEXT("card"), { 742, 535 }, -52, 0, 432, 30 }, // the whole island for its postcard, cut to 560 x 352: art/screens/islands
		{ TEXT("view"), { 740, 560 }, -38, 0, 262, 40 }, // the lower camera, with real perspective
		{ TEXT("low"), { 330, 640 }, -34, 25, 75, 40 },
		{ TEXT("close"), { 380, 380 }, -30, -35, 36, 45 },
		{ TEXT("coast"), { 240, 960 }, -14, 60, 40, 55 },
		{ TEXT("north"), { 430, 200 }, -28, 0, 62, 45 },
		{ TEXT("start"), { 80, 350 }, -30, -30, 85, 45 },
		{ TEXT("away"), { 740, 500 }, -9, 0, 130, 75 }, // what the driver sees on the horizon
		{ TEXT("giant"), { 1535, 650 }, -20, 20, 95, 50 }, // the big thing in the water that only this island has
		{ TEXT("top"), { 740, 545 }, -89.9f, 0, 330, 30 },
		{ TEXT("bare"), { 900, 545 }, -52, 0, 400, 30 }, // no plants and three times the finds, set while it runs like the F1 menu does
	};
	static TWeakObjectPtr<ACameraActor> Cam;
	static TArray<int32> Todo, All, Isles;
	static TWeakObjectPtr<ATideLand> Land;
	static int32 Waited = 0, Wait = 90, Island = 0;
	static FString Tag;

	/** The sun as in the game, from noon to the last wave. */
	static float Day = 0.f;
	static void Sun(UWorld* World)
	{
		const float Hour = FMath::Lerp(ATideLand::Begins(Island), ATideLand::Ends(Island), Day);
		Land->Evening(Hour, true);
		for (TActorIterator<ALight> It(World); It; ++It) if (It->GetClass()->GetName().Contains(TEXT("Directional")))
		{
			It->SetActorRotation(FRotator(-42.f + Hour * 31.f, It->GetActorRotation().Yaw + Hour * 38.f, 0));
			It->GetLightComponent()->SetIntensity(It->GetLightComponent()->Intensity * 1.25f);
		}
		for (TActorIterator<ASkyLight> It(World); It; ++It) It->GetLightComponent()->SetIntensity(It->GetLightComponent()->Intensity * .7f);
	}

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

	/** Models side by side, each made as big as the others. */
	static TArray<FString> Models;
	static void Show(UWorld* World)
	{
		static int32 Page = -1, Rest = 0;
		static TArray<TWeakObjectPtr<AActor>> Stand;
		APlayerController* Player = World->GetFirstPlayerController();
		if (!Player || ++Waited < 10) return;
		if (UGameViewportClient* View = World->GetGameViewport()) View->bDisableWorldRendering = false;
		if (!Cam.IsValid()) { Empty(World); Cam = World->SpawnActor<ACameraActor>(); Cam->GetCameraComponent()->bConstrainAspectRatio = false; }
		if (Player->GetViewTarget() != Cam.Get()) Player->SetViewTarget(Cam.Get());
		if (++Rest == Wait && Page >= 0) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("TideLand") / FString::Printf(TEXT("%smodels-%d.png"), *Tag, Page), false, false);
		if (Page >= 0 && Rest < Wait + 3) return;
		if (++Page * 24 >= Models.Num()) { if (Page > 0 && Rest > 0) FPlatformMisc::RequestExit(false); return; }
		for (auto& A : Stand) if (A.IsValid()) A->Destroy();
		Stand.Reset(); Rest = 0;
		for (int32 I = Page * 24; I < FMath::Min(Models.Num(), Page * 24 + 24); ++I)
		{
			UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/%s.%s"), *Models[I], *FPaths::GetCleanFilename(Models[I]))).TryLoad());
			if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Tide: no mesh %s"), *Models[I]); continue; }
			const FBox B = Mesh->GetBoundingBox(); const FVector Size = B.GetSize(); const double Scale = 420. / FMath::Max(Size.GetMax(), 1.);
			UE_LOG(LogTemp, Display, TEXT("Tide: %d.%d %s is %.1f x %.1f x %.1f m, from %.1f %.1f %.1f, %d triangles"), Page, I % 24, *Models[I], Size.X * .01, Size.Y * .01, Size.Z * .01, B.Min.X * .01, B.Min.Y * .01, B.Min.Z * .01, Mesh->GetNumTriangles(0));
			AActor* A = World->SpawnActor<AActor>(); const FVector C = B.GetCenter(); const int32 K = I % 24;
			auto* Many = NewObject<UInstancedStaticMeshComponent>(A); A->SetRootComponent(Many); Many->SetMobility(EComponentMobility::Movable); Many->SetStaticMesh(Mesh); Many->SetNumCustomDataFloats(4); Many->RegisterComponent();
			Many->AddInstance(FTransform::Identity); ATideLand::Pose(*Many, 0, FPaths::GetCleanFilename(Models[I])); // without it the weapons' models are see-through
			A->SetActorScale3D(FVector(Scale));
			A->SetActorLocation(FVector((3 - K / 6) * 560., (K % 6 - 2.5) * 500., 0) - FVector(C.X, C.Y, B.Min.Z) * Scale);
			Stand.Add(A);
		}
		const FRotator Turn(-32, 0, 0); Cam->SetActorLocationAndRotation(FVector(900, 0, 100) - Turn.Vector() * 4700., Turn); Cam->GetCameraComponent()->SetFieldOfView(40);
	}

	static void Tick(UWorld* World, ELevelTick, float)
	{
		if (World && World->IsGameWorld() && Models.Num()) return Show(World);
		if (!World || !World->IsGameWorld()) return;
		APlayerController* Player = World->GetFirstPlayerController();
		if (!Player) return;
		if (!Cam.IsValid())
		{
			if (++Waited < 10) return;
			Island = Isles[0]; Isles.RemoveAt(0); Todo = All;
			if (Island >= 0) { Empty(World); Land = World->SpawnActor<ATideLand>(); Land->Show(Island); Sun(World); }
			Cam = World->SpawnActor<ACameraActor>();
			Cam->GetCameraComponent()->bConstrainAspectRatio = false;
			Waited = 0;
		}
		// The menu pauses the game, and what shows an island's rule has to change with the island all the same.
		for (TActorIterator<ATideIslandShow> It(World); It; ++It) It->SetTickableWhenPaused(true);
		if (Player->GetViewTarget() != Cam.Get()) Player->SetViewTarget(Cam.Get());
		if (UGameViewportClient* View = World->GetGameViewport())
		{
			// The menu switches the world off every frame, so it comes back right before each picture is drawn.
			static bool bBack = false;
			if (!bBack) View->OnBeginDraw().AddWeakLambda(View, [View] { View->bDisableWorldRendering = false; });
			bBack = true;
		}
		if (Todo.IsEmpty())
		{
			if (++Waited < 3) return; // the last picture is still being written
			if (Isles.IsEmpty() || !Land.IsValid()) { if (Waited > 8) FPlatformMisc::RequestExit(false); return; }
			Island = Isles[0]; Isles.RemoveAt(0); Todo = All; Waited = 0;
			Land->Show(Island); Sun(World);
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
		const bool bModels = FParse::Value(FCommandLine::Get(), TEXT("TideModels="), Which);
		if (bModels) { Which.ParseIntoArray(Models, TEXT("+")); Which = TEXT("0"); }
		if (!bModels && !FParse::Value(FCommandLine::Get(), TEXT("TideLand="), Which)) return;
		FParse::Value(FCommandLine::Get(), TEXT("TideShots="), Names); FParse::Value(FCommandLine::Get(), TEXT("TideWait="), Wait); FParse::Value(FCommandLine::Get(), TEXT("TideTag="), Tag); FParse::Value(FCommandLine::Get(), TEXT("TideHour="), Day);
		TArray<FString> Parts; Which.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& P : Parts) Isles.Add(FCString::Atoi(*P));
		if (Isles.IsEmpty()) return;
		Names.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& P : Parts) for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Views)); ++i) if (P == Views[i].Name) All.Add(i);
		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);
	});
}
#endif
