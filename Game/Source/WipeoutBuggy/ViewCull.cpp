#include "ViewCull.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "UnrealClient.h"

namespace ViewCullInternal
{
	static uint64 CachedFrame = MAX_uint64;
	static TWeakObjectPtr<const UWorld> CachedWorld;
	static TWeakObjectPtr<const UWorld> SunWorld;
	static FVector CachedSunHoriz = FVector::ZeroVector;
	static FViewCull CachedSnap;

	static uint64 PuffFrame = MAX_uint64;
	static int32 CurFramePuffs = 0;
	static int32 LastFramePuffs = 0;
}

const FViewCull& FViewCull::Current(const UWorld* World)
{
	using namespace ViewCullInternal;
	if (!World)
	{
		static const FViewCull Empty;
		return Empty;
	}
	const ARoundController* Ctrl = Cast<ARoundController>(UGameplayStatics::GetPlayerController(World, 0));
	const bool bBuilding = Ctrl && Ctrl->GetRound() && Ctrl->GetRound()->IsBuilding();
	const bool bHasWatch = Ctrl && Ctrl->Watch.IsSet() && !bBuilding;
	if (CachedFrame == GFrameCounter && CachedWorld.Get() == World
		&& (!bHasWatch || (CachedSnap.Eye.Equals(Ctrl->Watch->GetLocation(), 0.1)
			&& CachedSnap.Forward.Equals(Ctrl->Watch->GetUnitAxis(EAxis::X), 0.001))))
	{
		return CachedSnap;
	}
	CachedFrame = GFrameCounter;
	CachedWorld = World;
	CachedSnap = FViewCull();

	if (SunWorld.Get() != World)
	{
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
	CachedSnap.SunHoriz = CachedSunHoriz;

	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(World, 0);
	FVector CamLoc = FVector::ZeroVector;
	FRotator CamRot = FRotator::ZeroRotator;
	double CamFov = 70.0;
	bool bGotCam = false;
	if (bHasWatch)
	{
		CamLoc = Ctrl->Watch->GetLocation();
		CamRot = Ctrl->Watch->GetRotation().Rotator();
		CamFov = Cam ? FMath::Max(70.0, double(Cam->GetFOVAngle())) : 70.0;
		bGotCam = true;
	}
	else if (Ctrl)
	{
		if (const ABuggyPawn* Buggy = Cast<ABuggyPawn>(Ctrl->GetViewTarget()))
		{
			const FTransform CarCam = Buggy->CameraPlace();
			CamLoc = CarCam.GetLocation();
			CamRot = CarCam.GetRotation().Rotator();
			CamFov = double(Buggy->CameraFov());
			bGotCam = true;
		}
	}
	if (!bGotCam && Cam)
	{
		CamLoc = Cam->GetCameraLocation();
		CamRot = Cam->GetCameraRotation();
		CamFov = double(Cam->GetFOVAngle());
		bGotCam = true;
	}
	if (!bGotCam) return CachedSnap;

	const FRotationMatrix RotMat(CamRot);
	CachedSnap.Eye = CamLoc;
	CachedSnap.Forward = RotMat.GetUnitAxis(EAxis::X);
	CachedSnap.Right = RotMat.GetUnitAxis(EAxis::Y);
	CachedSnap.Up = RotMat.GetUnitAxis(EAxis::Z);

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
	const double HalfFovRad = FMath::DegreesToRadians(FMath::Clamp(CamFov, 30.0, 150.0) * 0.5);
	const double Tan169 = FMath::Tan(HalfFovRad) * 1.18;
	CachedSnap.TanH = Tan169 * Wider;
	CachedSnap.TanV = FMath::Max(Tan169 / Aspect, Tan169 * 0.62) * 1.18;
	CachedSnap.SecH = FMath::Sqrt(1.0 + CachedSnap.TanH * CachedSnap.TanH);
	CachedSnap.SecV = FMath::Sqrt(1.0 + CachedSnap.TanV * CachedSnap.TanV);
	CachedSnap.bValid = true;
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
