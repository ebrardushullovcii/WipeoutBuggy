#include "ViewCull.h"
#include "BuggyPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "UnrealClient.h"

namespace ViewCullInternal
{
	static uint64 CachedFrame = MAX_uint64;
	static TWeakObjectPtr<const UWorld> CachedWorld;
	static TWeakObjectPtr<const AActor> CachedTarget;
	static bool bCachedWatch = false;
	static uint64 CachedPCFrame = MAX_uint64;
	static TWeakObjectPtr<const UWorld> CachedPCWorld;
	static TWeakObjectPtr<const APlayerController> CachedPC;
	static TWeakObjectPtr<const ARoundController> CachedCtrl;
	static TWeakObjectPtr<const ABuggyPawn> CachedBuggy;
	static bool bCachedHaveQuat = false;
	static FQuat CachedQuat = FQuat::Identity;
	static bool bCachedExplicitCut = false;
	static bool bCachedEngineCut = false;
	static TWeakObjectPtr<const UWorld> SunWorld;
	static FVector CachedSunHoriz = FVector::ZeroVector;
	static FViewCull CachedSnap;

	static bool bHasPrev = false;
	static FVector PrevEye = FVector::ZeroVector;
	static FVector PrevForward = FVector::ForwardVector;
	static TWeakObjectPtr<const AActor> PrevTarget;
	static bool bPrevWatch = false;

	static TWeakObjectPtr<const UWorld> CutWorld;
	static uint64 CutHoldUntilFrame = 0;
	static TWeakObjectPtr<const UWorld> SignaledCutWorld;
	static uint64 SignaledCutFrame = MAX_uint64;

	static uint64 PuffFrame = MAX_uint64;
	static int32 CurFramePuffs = 0;
	static int32 LastFramePuffs = 0;

	static void EnsureSunHoriz(const UWorld* World)
	{
		if (SunWorld.Get() == World) return;
		SunWorld = World;
		CachedSunHoriz = FVector::ZeroVector;
		if (TActorIterator<ADirectionalLight> It(World); It)
		{
			const FVector SunDir = It->GetActorForwardVector().GetSafeNormal();
			const double Down = FMath::Max(-SunDir.Z, 0.25);
			FVector Horiz(SunDir.X / Down, SunDir.Y / Down, 0.0);
			if (Horiz.SizeSquared() > 9.0) Horiz = Horiz.GetSafeNormal() * 3.0;
			CachedSunHoriz = Horiz;
		}
	}

	static void SignalEngineCutOnce(const UWorld* World)
	{
		if (!World) return;
		if (SignaledCutWorld.Get() == World && SignaledCutFrame == GFrameCounter) return;
		if (APlayerCameraManager* MutCam = UGameplayStatics::GetPlayerCameraManager(World, 0))
		{
			MutCam->SetGameCameraCutThisFrame();
			SignaledCutWorld = World;
			SignaledCutFrame = GFrameCounter;
		}
	}
}

void FViewCull::NotifyCameraCut(const UWorld* World, int32 HoldFrames, bool bSignalEngineCut)
{
	using namespace ViewCullInternal;
	if (!World || !bCutSafe) return;
	const uint64 ClampedHold = uint64(FMath::Max(HoldFrames, 1));
	const uint64 Until = GFrameCounter + ClampedHold - 1;
	if (CutWorld.Get() != World)
	{
		CutWorld = World;
		CutHoldUntilFrame = Until;
	}
	else if (Until > CutHoldUntilFrame)
	{
		CutHoldUntilFrame = Until;
	}
	if (CachedWorld.Get() == World && CachedFrame == GFrameCounter)
	{
		CachedSnap.bCameraCut = true;
		CachedSnap.bValid = false;
	}
	if (bSignalEngineCut)
	{
		SignalEngineCutOnce(World);
	}
}

bool FViewCull::IsCameraCut(const UWorld* World)
{
	if (!bCutSafe || !World) return false;
	return Current(World).bCameraCut;
}

const FViewCull& FViewCull::Current(const UWorld* World)
{
	using namespace ViewCullInternal;
	if (!World)
	{
		static const FViewCull Empty;
		return Empty;
	}

	const APlayerController* PC = nullptr;
	const ARoundController* Ctrl = nullptr;
	if (CachedPCFrame == GFrameCounter && CachedPCWorld.Get() == World && CachedPC.IsValid())
	{
		PC = CachedPC.Get();
		Ctrl = CachedCtrl.Get();
	}
	else
	{
		PC = UGameplayStatics::GetPlayerController(World, 0);
		Ctrl = Cast<ARoundController>(PC);
		CachedPCFrame = GFrameCounter;
		CachedPCWorld = World;
		CachedPC = PC;
		CachedCtrl = Ctrl;
	}
	const bool bBuilding = Ctrl && Ctrl->GetRound() && Ctrl->GetRound()->IsBuilding();
	const bool bHasWatch = Ctrl && Ctrl->Watch.IsSet() && !bBuilding;
	const APlayerCameraManager* Cam = PC ? PC->PlayerCameraManager.Get() : nullptr;
	const AActor* LiveTarget = PC ? PC->GetViewTarget() : nullptr;

	// Legacy path when FViewCull::bCutSafe is toggled off in F1 for before/after comparison.
	if (!bCutSafe)
	{
		if (CachedFrame == GFrameCounter && CachedWorld.Get() == World
			&& (!bHasWatch || (CachedSnap.Eye.Equals(Ctrl->Watch->GetLocation(), 0.1)
				&& CachedSnap.Forward.Equals(Ctrl->Watch->GetUnitAxis(EAxis::X), 0.001))))
		{
			return CachedSnap;
		}
		CachedFrame = GFrameCounter;
		CachedWorld = World;
		bCachedHaveQuat = false;
		CachedSnap = FViewCull();
		EnsureSunHoriz(World);
		CachedSnap.SunHoriz = CachedSunHoriz;

		FVector CamLoc = FVector::ZeroVector;
		FRotator CamRot = FRotator::ZeroRotator;
		double LiveFov = 70.0;
		bool bGotCam = false;
		if (bHasWatch)
		{
			CamLoc = Ctrl->Watch->GetLocation();
			CamRot = Ctrl->Watch->GetRotation().Rotator();
			LiveFov = Cam ? FMath::Max(70.0, double(Cam->GetFOVAngle())) : 70.0;
			bGotCam = true;
		}
		else if (Ctrl)
		{
			if (const ABuggyPawn* Buggy = Cast<ABuggyPawn>(Ctrl->GetViewTarget()))
			{
				const FTransform CarCam = Buggy->CameraPlace();
				CamLoc = CarCam.GetLocation();
				CamRot = CarCam.GetRotation().Rotator();
				LiveFov = double(Buggy->CameraFov());
				bGotCam = true;
			}
		}
		if (!bGotCam && Cam)
		{
			CamLoc = Cam->GetCameraLocation();
			CamRot = Cam->GetCameraRotation();
			LiveFov = double(Cam->GetFOVAngle());
			bGotCam = true;
		}
		if (!bGotCam) return CachedSnap;

		const FRotationMatrix RotMat(CamRot);
		CachedSnap.Eye = CamLoc;
		CachedSnap.Forward = RotMat.GetUnitAxis(EAxis::X);
		CachedSnap.Right = RotMat.GetUnitAxis(EAxis::Y);
		CachedSnap.Up = RotMat.GetUnitAxis(EAxis::Z);
		CachedSnap.CamFov = LiveFov;

		double Aspect = 16.0 / 9.0, Wider = 1.0;
		if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
		{
			const FIntPoint Sz = GEngine->GameViewport->Viewport->GetSizeXY();
			if (Sz.X > 0 && Sz.Y > 0)
			{
				Aspect = FMath::Clamp(double(Sz.X) / double(Sz.Y), 1.2, 2.6);
				Wider = FMath::Max(double(Sz.X) / double(Sz.Y) / (16.0 / 9.0), 1.0);
			}
		}
		const double HalfFovRad = FMath::DegreesToRadians(FMath::Clamp(LiveFov, 30.0, 150.0) * 0.5);
		const double Tan169 = FMath::Tan(HalfFovRad) * 1.18;
		CachedSnap.TanH = Tan169 * Wider;
		CachedSnap.TanV = FMath::Max(Tan169 / Aspect, Tan169 * 0.62) * 1.18;
		CachedSnap.SecH = FMath::Sqrt(1.0 + CachedSnap.TanH * CachedSnap.TanH);
		CachedSnap.SecV = FMath::Sqrt(1.0 + CachedSnap.TanV * CachedSnap.TanV);
		CachedSnap.bHasCamera = true;
		CachedSnap.bValid = true;
		return CachedSnap;
	}

	// Resolve live camera transform (supports Watch, BuggyPawn, ACameraActor for build/race/finale, and PlayerCameraManager fallback).
	FVector CamLoc = FVector::ZeroVector;
	FRotator CamRot = FRotator::ZeroRotator;
	FQuat CamQuat = FQuat::Identity;
	bool bHaveQuat = false;
	double LiveFov = 70.0;
	bool bGotCam = false;
	if (bHasWatch)
	{
		CamLoc = Ctrl->Watch->GetLocation();
		CamQuat = Ctrl->Watch->GetRotation();
		bHaveQuat = true;
		if (const ACameraActor* SkyActor = Cast<ACameraActor>(LiveTarget); SkyActor && SkyActor->GetCameraComponent())
		{
			LiveFov = double(SkyActor->GetCameraComponent()->FieldOfView);
		}
		else
		{
			LiveFov = Cam ? FMath::Max(70.0, double(Cam->GetFOVAngle())) : 70.0;
		}
		bGotCam = true;
	}
	else if (LiveTarget)
	{
		const ABuggyPawn* BuggyTarget = (LiveTarget == CachedBuggy.Get()) ? CachedBuggy.Get() : Cast<ABuggyPawn>(LiveTarget);
		if (BuggyTarget)
		{
			CachedBuggy = BuggyTarget;
			const FTransform CarCam = BuggyTarget->CameraPlace();
			CamLoc = CarCam.GetLocation();
			CamQuat = CarCam.GetRotation();
			bHaveQuat = true;
			LiveFov = double(BuggyTarget->CameraFov());
			bGotCam = true;
		}
		else if (const ACameraActor* CamActor = Cast<ACameraActor>(LiveTarget); CamActor && CamActor->GetCameraComponent())
		{
			const UCameraComponent* CamComp = CamActor->GetCameraComponent();
			CamLoc = CamComp->GetComponentLocation();
			CamRot = CamComp->GetComponentRotation();
			LiveFov = double(CamComp->FieldOfView);
			bGotCam = true;
		}
	}
	if (!bGotCam && Cam)
	{
		CamLoc = Cam->GetCameraLocation();
		CamRot = Cam->GetCameraRotation();
		LiveFov = double(Cam->GetFOVAngle());
		bGotCam = true;
	}

	// Commit the previous frame's final camera once per GFrameCounter advance (never overwritten by same-frame pre-physics calls).
	const bool bNewFrame = (CachedFrame != GFrameCounter || CachedWorld.Get() != World);
	if (bNewFrame)
	{
		if (CachedWorld.Get() == World && CachedSnap.bHasCamera && CachedFrame != MAX_uint64 && GFrameCounter <= CachedFrame + 4)
		{
			PrevEye = CachedSnap.Eye;
			PrevForward = CachedSnap.Forward;
			PrevTarget = CachedTarget;
			bPrevWatch = bCachedWatch;
			bHasPrev = true;
		}
		else
		{
			bHasPrev = false;
			PrevTarget.Reset();
			bPrevWatch = false;
		}
	}

	if (!bGotCam)
	{
		CachedFrame = GFrameCounter;
		CachedWorld = World;
		CachedTarget.Reset();
		bCachedWatch = false;
		bCachedHaveQuat = false;
		CachedSnap = FViewCull();
		EnsureSunHoriz(World);
		CachedSnap.SunHoriz = CachedSunHoriz;
		return CachedSnap;
	}

	const bool bExplicitCut = (CutWorld.Get() == World && GFrameCounter <= CutHoldUntilFrame);
	const bool bEngineCut = (Cam && Cam->bGameCameraCutThisFrame);
	if (!bNewFrame
		&& CachedSnap.bHasCamera
		&& bHaveQuat && bCachedHaveQuat
		&& CachedTarget.Get() == LiveTarget
		&& bCachedWatch == bHasWatch
		&& bCachedExplicitCut == bExplicitCut
		&& bCachedEngineCut == bEngineCut
		&& CachedSnap.Eye.Equals(CamLoc, 0.5)
		&& CachedQuat.Equals(CamQuat, 0.0001)
		&& FMath::IsNearlyEqual(CachedSnap.CamFov, LiveFov, 0.1))
	{
		return CachedSnap;
	}

	const FVector LiveFwd = bHaveQuat ? CamQuat.GetAxisX() : FRotationMatrix(CamRot).GetUnitAxis(EAxis::X);
	const double JumpDistSq = bHasPrev ? FVector::DistSquared(CamLoc, PrevEye) : 0.0;
	const double FwdDot = bHasPrev ? FVector::DotProduct(LiveFwd, PrevForward) : 1.0;
	const bool bTargetChanged = bHasPrev && (LiveTarget != PrevTarget.Get() || bHasWatch != bPrevWatch);
	const bool bCpuJumpCut = bHasPrev && (JumpDistSq > FMath::Square(400.0) || FwdDot < 0.978); // > 4 m or > 12 deg in one frame
	const bool bHardJump = bHasPrev && (JumpDistSq > FMath::Square(800.0) || FwdDot < 0.707);   // > 8 m or > 45 deg in one frame
	const bool bCutNow = bExplicitCut || bEngineCut || bTargetChanged || bCpuJumpCut;

	if (!bNewFrame
		&& CachedSnap.bHasCamera
		&& CachedSnap.bCameraCut == bCutNow
		&& CachedSnap.Eye.Equals(CamLoc, 0.5)
		&& CachedSnap.Forward.Equals(LiveFwd, 0.0005)
		&& FMath::IsNearlyEqual(CachedSnap.CamFov, LiveFov, 0.1))
	{
		if (bHaveQuat) { bCachedHaveQuat = true; CachedQuat = CamQuat; }
		bCachedExplicitCut = bExplicitCut;
		bCachedEngineCut = bEngineCut;
		return CachedSnap;
	}

	CachedFrame = GFrameCounter;
	CachedWorld = World;
	CachedTarget = LiveTarget;
	bCachedWatch = bHasWatch;
	bCachedHaveQuat = bHaveQuat;
	if (bHaveQuat) CachedQuat = CamQuat;
	bCachedExplicitCut = bExplicitCut;
	bCachedEngineCut = bEngineCut;
	CachedSnap = FViewCull();
	EnsureSunHoriz(World);
	CachedSnap.SunHoriz = CachedSunHoriz;

	CachedSnap.Eye = CamLoc;
	CachedSnap.Forward = LiveFwd;
	if (bHaveQuat)
	{
		CachedSnap.Right = CamQuat.GetAxisY();
		CachedSnap.Up = CamQuat.GetAxisZ();
	}
	else
	{
		const FRotationMatrix RotMat(CamRot);
		CachedSnap.Right = RotMat.GetUnitAxis(EAxis::Y);
		CachedSnap.Up = RotMat.GetUnitAxis(EAxis::Z);
	}
	CachedSnap.CamFov = LiveFov;

	double Aspect = 16.0 / 9.0, Wider = 1.0;
	if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
	{
		const FIntPoint Sz = GEngine->GameViewport->Viewport->GetSizeXY();
		if (Sz.X > 0 && Sz.Y > 0)
		{
			Aspect = FMath::Clamp(double(Sz.X) / double(Sz.Y), 1.2, 2.6);
			// The field of view is the width of a 16:9 picture. A wider screen keeps the height and shows more at the sides, so the view is that much wider there.
			Wider = FMath::Max(double(Sz.X) / double(Sz.Y) / (16.0 / 9.0), 1.0);
		}
	}
	const double HalfFovRad = FMath::DegreesToRadians(FMath::Clamp(LiveFov, 30.0, 150.0) * 0.5);
	const double Tan169 = FMath::Tan(HalfFovRad) * 1.18;
	CachedSnap.TanH = Tan169 * Wider;
	CachedSnap.TanV = FMath::Max(Tan169 / Aspect, Tan169 * 0.62) * 1.18;
	CachedSnap.SecH = FMath::Sqrt(1.0 + CachedSnap.TanH * CachedSnap.TanH);
	CachedSnap.SecV = FMath::Sqrt(1.0 + CachedSnap.TanV * CachedSnap.TanV);
	CachedSnap.bHasCamera = true;
	CachedSnap.bCameraCut = bCutNow;
	CachedSnap.bValid = !bCutNow;

	// Signal UE's camera manager on hard cuts so TSR, velocity, hardware occlusion, and GPU HZB instance occlusion all reset cleanly.
	if (bHardJump && !bEngineCut)
	{
		SignalEngineCutOnce(World);
	}
	return CachedSnap;
}

void FViewCull::ReportFieldPuffs(int32 Count)
{
	using namespace ViewCullInternal;
	if (PuffFrame != GFrameCounter)
	{
		LastFramePuffs = CurFramePuffs;
		CurFramePuffs = 0;
		PuffFrame = GFrameCounter;
	}
	CurFramePuffs += FMath::Max(Count, 0);
}

int32 FViewCull::GlobalPuffCount()
{
	using namespace ViewCullInternal;
	return FMath::Max(CurFramePuffs, LastFramePuffs);
}
