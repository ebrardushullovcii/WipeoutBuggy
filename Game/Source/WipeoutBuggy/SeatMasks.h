#pragma once

// Diagnostic companion to a 16:9 film. See Game/Tools/seat_masks.py.
// Capture only on request. No changes to the camera, materials or main view.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Crowd.h"
#include "Engine/TextureRenderTarget2D.h"
#include "FxField.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "UnrealClient.h"

namespace SeatMasks
{
	static void Sample(UWorld* World, const FString& File, int32 Frame)
	{
		ARoundController* Player = Cast<ARoundController>(World->GetFirstPlayerController());
		ARoundGame* Game = Player ? Player->GetRound() : nullptr;
		const APlayerCameraManager* Cam = Player ? Player->PlayerCameraManager.Get() : nullptr;
		if (!Cam || !Game || !Game->Crowd() || !Game->Car()) return;

		constexpr int32 Width = 640, Height = 360;
		const FTransform View(Cam->GetCameraRotation(), Cam->GetCameraLocation());
		USceneCaptureComponent2D* Lens = NewObject<USceneCaptureComponent2D>(Game);
		Lens->bCaptureEveryFrame = Lens->bCaptureOnMovement = false;
		Lens->CaptureSource = SCS_SceneDepth;
		Lens->FOVAngle = Cam->GetFOVAngle();
		Lens->SetWorldTransform(View);
		Lens->TextureTarget = NewObject<UTextureRenderTarget2D>(Lens);
		Lens->TextureTarget->InitCustomFormat(Width, Height, PF_A32B32G32R32F, true);
		Lens->TextureTarget->UpdateResourceImmediate(true);
		Lens->RegisterComponent();

		const auto Read = [Lens](TArray<FLinearColor>& Out)
		{
			Lens->CaptureScene();
			return Lens->TextureTarget->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(Out, FReadSurfaceDataFlags(RCM_MinMax));
		};
		// Isolated passes retain the actual animated meshes. Only the nearest surface
		// gets the pixel. Keep depth so overlapping riders can be separated offline.
		TArray<FLinearColor> Scene, Layer;
		TArray<uint16> Mask;
		Mask.SetNumZeroed(Width * Height);
		bool Ok = Read(Scene);
		Lens->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
		const auto Mark = [&](uint16 Label)
		{
			if (Ok) Ok = Read(Layer);
			if (!Ok) return;
			for (int32 i = 0; i < Mask.Num(); ++i)
			{
				const float Z = Layer[i].R;
				if (Z >= 1.f && Z < 60000.f && FMath::Abs(Scene[i].R - Z) < .5f)
					Mask[i] = Label ? Label : uint16(FMath::RoundToInt(Z));
			}
			Lens->ShowOnlyActors.Reset();
		};
		if (const FTowerArt* Art = Game->TowerVisualsOrNull())
			Art->VisitMeshes([Lens](UPrimitiveComponent* C) { if (C->IsRegistered()) Lens->ShowOnlyComponent(C); });
		for (ATowerActor* Tower : Game->AllTowers()) if (Tower) Lens->ShowOnlyActors.Add(Tower);
		Mark(60002);
		Lens->ClearShowOnlyComponents();
		Lens->ShowOnlyActors.Add(Game->Fx());
		Mark(60001);
		Lens->ShowOnlyActors.Add(Game->Arms());
		Mark(60000);
		Lens->ShowOnlyActors.Add(Game->Crowd());
		Mark(0);
		Lens->DestroyComponent();
		if (!Ok) { UE_LOG(LogTemp, Error, TEXT("Seat masks: depth read failed")); return; }

		const FString Dir = FPaths::ChangeExtension(File, TEXT("masks"));
		IFileManager::Get().MakeDirectory(*Dir, true);
		const FString Base = Dir / FString::Printf(TEXT("%06d"), Frame);
		FString Rows = FString::Printf(TEXT("%.5f,%d,%d,%d,%d,%d\n"), Cam->GetFOVAngle(), Width, Height, Game->Wave(), int32(Game->Car()->GetState().bBoosting), Game->News.Kills);
		for (const FSurfer& S : Game->Crowd()->Surfers)
		{
			const FVector P = View.InverseTransformPosition(S.Pos);
			if (P.X < -500. || P.X > 18000.) continue;
			const FVector Head = View.InverseTransformPosition(S.Pos + FVector(0., 0., 190. * S.Size));
			Rows += FString::Printf(TEXT("%d,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%d,%d\n"), S.Id, P.X, P.Y, P.Z, Head.X, Head.Y, Head.Z,
				int32(!S.bDead && !S.bOurs && !S.Info->bBoss), int32(S.bInBreaker));
		}
		if (!FFileHelper::SaveStringToFile(Rows, *(Base + TEXT(".csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ||
			!FFileHelper::SaveArrayToFile(TArrayView<const uint8>(reinterpret_cast<const uint8*>(Mask.GetData()), Mask.Num() * sizeof(uint16)), *(Base + TEXT(".bin"))))
			UE_LOG(LogTemp, Error, TEXT("Seat masks: cannot write %s"), *Base);
	}
}
