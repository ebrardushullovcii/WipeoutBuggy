#include "ViewCull.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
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
	if (CachedFrame == GFrameCounter && CachedWorld.Get() == World) return CachedSnap;
	CachedFrame = GFrameCounter;
	CachedWorld = World;
	CachedSnap = FViewCull();

	if (SunWorld.Get() != World)
	{
		SunWorld = World;
		CachedSunHoriz = FVector::ZeroVector;
		for (TActorIterator<ADirectionalLight> It(World); It; ++It)
		{
			const FVector SunDir = It->GetActorForwardVector().GetSafeNormal();
			const double Down = FMath::Max(-SunDir.Z, 0.25);
			FVector Horiz(SunDir.X / Down, SunDir.Y / Down, 0.0);
			if (Horiz.SizeSquared() > 9.0) Horiz = Horiz.GetSafeNormal() * 3.0;
			CachedSunHoriz = Horiz;
			break;
		}
	}
	CachedSnap.SunHoriz = CachedSunHoriz;

	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(World, 0);
	if (!Cam) return CachedSnap;

	const FRotationMatrix RotMat(Cam->GetCameraRotation());
	CachedSnap.Eye = Cam->GetCameraLocation();
	CachedSnap.Forward = RotMat.GetUnitAxis(EAxis::X);
	CachedSnap.Right = RotMat.GetUnitAxis(EAxis::Y);
	CachedSnap.Up = RotMat.GetUnitAxis(EAxis::Z);

	double Aspect = 16.0 / 9.0;
	if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
	{
		const FIntPoint Sz = GEngine->GameViewport->Viewport->GetSizeXY();
		if (Sz.X > 0 && Sz.Y > 0) Aspect = FMath::Clamp(double(Sz.X) / double(Sz.Y), 1.2, 2.6);
	}
	const double HalfFovRad = FMath::DegreesToRadians(FMath::Clamp(double(Cam->GetFOVAngle()), 30.0, 150.0) * 0.5);
	CachedSnap.TanH = FMath::Tan(HalfFovRad) * 1.15;
	CachedSnap.TanV = FMath::Max(CachedSnap.TanH / Aspect, CachedSnap.TanH * 0.62) * 1.15;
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
