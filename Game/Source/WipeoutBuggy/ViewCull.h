#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * Per-frame camera frustum and sun-shadow-reach culler shared by crowd, props, effects, wildlife, and scenery.
 * Only gates purely visual drawing and purely visual particle spawns; gameplay simulation never depends on it.
 */
struct FViewCull
{
	// Live F1 switches (Engine & picture page)
	static inline bool bCrowdCull = true;
	static inline bool bFxCull = true;
	static inline bool bPropCull = true;
	static inline bool bNatureCull = true;
	static inline bool bHideEmptyPools = true;
	static inline bool bSceneryCull = true;
	static inline bool bMinimapCache = true;
	static inline bool bWorldFast = true;
	static inline bool bCutSafe = true;
	/** Off for the comparison in F1: a puff, drop or splash that starts off screen is dropped for good, as before. */
	static inline bool bKeepUnseenFx = true;
	static inline int32 MaxGlobalPuffs = 480;
	static inline float FxMaxDistM = 120.f;

	bool bValid = false;
	bool bHasCamera = false;
	bool bCameraCut = false;
	double CamFov = 70.0;
	FVector Eye = FVector::ZeroVector;
	FVector Forward = FVector::ForwardVector;
	FVector Right = FVector::RightVector;
	FVector Up = FVector::UpVector;
	FVector SunHoriz = FVector::ZeroVector;
	double TanH = 1.2;
	double TanV = 0.8;
	double SecH = 1.6;
	double SecV = 1.3;

	/** Returns the fresh live camera snapshot for the current frame and world. */
	static const FViewCull& Current(const UWorld* World);

	/** Disables CPU off-screen culling for HoldFrames after a camera cut or teleport, and optionally notifies Unreal's camera manager. */
	static void NotifyCameraCut(const UWorld* World, int32 HoldFrames = 2, bool bSignalEngineCut = true);
	/** True when the current frame is protected by a camera-cut bypass. */
	static bool IsCameraCut(const UWorld* World);

	/** Tracks live puffs across all UPuffField instances for the combined global limit. */
	static void ReportFieldPuffs(int32 Count);
	static int32 GlobalPuffCount();

	FORCEINLINE bool InFrustum(const FVector& Pos, float Radius, float MaxDist = 0.f) const
	{
		if (!bValid) return true;
		const FVector Delta = Pos - Eye;
		const double Deep = Delta | Forward;
		const double RadD = double(Radius);
		if (Deep < -RadD) return false;
		if (MaxDist > 0.f && Delta.SizeSquared() > double(MaxDist) * double(MaxDist)) return false;
		const double ClampDeep = FMath::Max(Deep, 0.0);
		if (FMath::Abs(Delta | Right) > ClampDeep * TanH + RadD * SecH) return false;
		if (FMath::Abs(Delta | Up) > ClampDeep * TanV + RadD * SecV) return false;
		return true;
	}

	/** Conservative visibility test covering both the object sphere and its sun-cast shadow footprint. */
	FORCEINLINE bool InViewOrShadow(const FVector& Pos, float Radius, float Height) const
	{
		if (!bValid) return true;
		if (InFrustum(Pos, Radius)) return true;
		if (Height <= 0.f) return false;
		const FVector ShadowOff = SunHoriz * double(Height);
		const double HalfLen = ShadowOff.Size() * 0.5;
		return InFrustum(Pos + ShadowOff * 0.5, Radius + float(HalfLen));
	}

	/** True when a purely visual effect (splash, foam, puff, strip) is worth spawning. */
	FORCEINLINE bool CanSpawnFx(const FVector& Pos, float Radius = 300.f) const
	{
		if (!bFxCull || !bValid) return true;
		return InFrustum(Pos, Radius, FxMaxDistM * 100.f);
	}

	/** Like CanSpawnFx, for puffs, drops and splashes, which are only drawn while they're in the picture: also made when they start off screen but close, because the camera can turn to them before they're gone. */
	FORCEINLINE bool CanSpawnUnseenFx(const FVector& Pos, float Radius = 300.f) const
	{
		if (!bFxCull || !bValid) return true;
		if (!bKeepUnseenFx) return InFrustum(Pos, Radius, FxMaxDistM * 100.f);
		return FVector::DistSquared(Pos, Eye) <= FMath::Square(double(FxMaxDistM) * 100.0);
	}
};
