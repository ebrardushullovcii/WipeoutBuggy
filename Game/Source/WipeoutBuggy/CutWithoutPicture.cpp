#include "CoreMinimal.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Misc/CoreDelegates.h"

/**
 * A camera cut ends with the frame, also in a game that draws no pictures.
 *
 * Unreal takes "the camera cut in this frame" back when it draws the picture (UGameViewportClient::Draw). A game started with -nullrhi never
 * draws one: the counting speed check, the proof tests and the round player. There the first cut of a run lasted until the run ended, and
 * FViewCull, which lets everything be drawn in the frame of a cut, let everything be drawn in every frame after it. A late round then
 * counted twice the draw orders and triangles it has. Such a game takes the cut back itself, when the frame is over.
 *
 * A game with pictures isn't touched.
 */
namespace CutWithoutPictureLocal
{
	static void EndCuts()
	{
		if (!GEngine) return;
		for (const FWorldContext& Context : GEngine->GetWorldContexts())
		{
			const UWorld* World = Context.World();
			if (!World || !World->IsGameWorld()) continue;
			for (FConstPlayerControllerIterator It = World->GetPlayerControllerIterator(); It; ++It)
			{
				const APlayerController* Player = It->Get();
				if (Player && Player->PlayerCameraManager) Player->PlayerCameraManager->bGameCameraCutThisFrame = false;
			}
		}
	}

	static void Start()
	{
		if (!FApp::CanEverRender()) FCoreDelegates::OnEndFrame.AddStatic(&EndCuts);
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
