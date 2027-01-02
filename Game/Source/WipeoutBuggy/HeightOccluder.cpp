#include "HeightOccluder.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "Misc/DelayedAutoRegister.h"
#include "PhoneUnseen.h"
#include "UObject/UObjectGlobals.h"
#include "ViewCull.h"
#include "WalkGrid.h"

namespace HeightOccluderLocal
{
	struct FSlot
	{
		int32 Id = -1;
		uint32 Epoch = 0;
		double ValidUntil = 0.0;
		uint8 bHidden = 0;
	};

	static TWeakObjectPtr<const UWorld> ActiveWorld;
	static uint64 LastFrame = MAX_uint64;
	static double LastCrowdNow = 0.0;
	static uint32 Epoch = 1;
	static int32 Cursor = 0;
	static bool bHasCam = false;
	static FVector AnchorEye = FVector::ZeroVector;
	static FVector AnchorFwd = FVector::ForwardVector;
	static FSlot Slots[FHeightOccluder::TableSize];

	// In the finished game Unreal's own list may not exist yet while the program starts.
	static FDelayedAutoRegisterHelper PreLoadHook(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FHeightOccluder::Reset(); }); });

	FORCEINLINE bool SampleMinHeight(const int16* ZPtr, int32 W, int32 H, int32 GX, int32 GY, float& OutMinZ)
	{
		// Require 1-cell border inside grid so the 3x3 cross stays in bounds; outside grid is conservatively unoccluded.
		if (GX <= 0 || GY <= 0 || GX >= W - 1 || GY >= H - 1) return false;
		const int32 Base = GY * W + GX;
		int32 MinZ = int32(ZPtr[Base]);
		MinZ = FMath::Min(MinZ, int32(ZPtr[Base - 1]));
		MinZ = FMath::Min(MinZ, int32(ZPtr[Base + 1]));
		MinZ = FMath::Min(MinZ, int32(ZPtr[Base - W]));
		MinZ = FMath::Min(MinZ, int32(ZPtr[Base + W]));
		OutMinZ = float(MinZ);
		return true;
	}
}

void FHeightOccluder::Reset()
{
	using namespace HeightOccluderLocal;
	ActiveWorld.Reset();
	LastFrame = MAX_uint64;
	LastCrowdNow = 0.0;
	++Epoch;
	if (Epoch == 0) Epoch = 1;
	Cursor = 0;
	bHasCam = false;
	FPhoneUnseen::StatHeightOccluded = 0;
}

bool FHeightOccluder::IsHiddenByTerrain(const FWalkGrid& Grid, const FVector& Eye, const FVector& TargetFeet, float TargetHeightCm, float MarginCm)
{
	if (!Grid.IsLoaded()) return false;
	const int32 W = Grid.Width();
	const int32 H = Grid.Height();
	const float Cell = Grid.CellSize();
	if (W < 4 || H < 4 || Cell <= 1.f) return false;

	const double DX = TargetFeet.X - Eye.X;
	const double DY = TargetFeet.Y - Eye.Y;
	const double Dist2DSq = DX * DX + DY * DY;
	// Never occlude anything close to the camera (28 m safety zone).
	if (Dist2DSq < 2800.0 * 2800.0) return false;

	const double TargetTopZ = TargetFeet.Z + double(TargetHeightCm);
	const double DZ = TargetTopZ - Eye.Z;
	const float InvCell = 1.f / Cell;
	const float X0 = Grid.OriginX();
	const float Y0 = Grid.OriginY();
	const int16* ZPtr = Grid.HeightCells().GetData();

	// March 8 interior samples along the sightline (t = 0.16 .. 0.84).
	// Require either 2 consecutive blocked samples or a deep (> +220 cm) wall/hill hit so thin ridges never pop.
	constexpr int32 Samples = 8;
	int32 Streak = 0;
	const float DeepThreshold = MarginCm + 220.f;
	for (int32 s = 0; s < Samples; ++s)
	{
		const double T = 0.16 + (0.68 / double(Samples - 1)) * double(s);
		const float PX = float(Eye.X + DX * T);
		const float PY = float(Eye.Y + DY * T);
		const float RayZ = float(Eye.Z + DZ * T);
		const int32 GX = FMath::FloorToInt((PX - X0) * InvCell);
		const int32 GY = FMath::FloorToInt((-PY - Y0) * InvCell);
		float MinTerrainZ = 0.f;
		if (HeightOccluderLocal::SampleMinHeight(ZPtr, W, H, GX, GY, MinTerrainZ))
		{
			const float Over = MinTerrainZ - RayZ;
			if (Over > MarginCm)
			{
				if (Over > DeepThreshold || ++Streak >= 2) return true;
				continue;
			}
		}
		Streak = 0;
	}
	return false;
}

void FHeightOccluder::BeginCrowdFrame(const UWorld* World, const ACrowd& Crowd, const FVector& Eye, const FVector& Forward, bool bCameraCut)
{
	using namespace HeightOccluderLocal;
	if (!FPhoneUnseen::HeightOcclude() || !World || !Crowd.Grid.IsLoaded())
	{
		FPhoneUnseen::StatHeightOccluded = 0;
		return;
	}
	// CrowdBothWays calls Draw twice on the same frame; keep verdicts identical across both passes.
	if (ActiveWorld.Get() == World && LastFrame == GFrameCounter)
	{
		return;
	}

	const bool bWorldChanged = (ActiveWorld.Get() != World);
	ActiveWorld = World;
	LastFrame = GFrameCounter;

	const double CrowdNow = Crowd.Clock();
	const bool bClockRewound = (CrowdNow + 0.01 < LastCrowdNow);
	LastCrowdNow = CrowdNow;

	const bool bCamMoved = !bHasCam
		|| FVector::DistSquared(Eye, AnchorEye) > 600.0 * 600.0
		|| FVector::DotProduct(Forward, AnchorFwd) < 0.978; // > 6 m or > 12 deg invalidates hidden cache immediately

	if (bWorldChanged || bCameraCut || bCamMoved || bClockRewound)
	{
		++Epoch;
		if (Epoch == 0) Epoch = 1;
		AnchorEye = Eye;
		AnchorFwd = Forward;
		bHasCam = true;
		if (bWorldChanged || bClockRewound) Cursor = 0;
	}

	const int32 Count = Crowd.Surfers.Num();
	if (Count <= 0)
	{
		FPhoneUnseen::StatHeightOccluded = 0;
		return;
	}

	const FViewCull& CamCull = FViewCull::Current(World);
	if (!CamCull.bValid)
	{
		FPhoneUnseen::StatHeightOccluded = 0;
		return;
	}

	const double HoldSec = double(FMath::Clamp(FPhoneUnseen::OccludeHoldSec, 0.1f, 1.0f));
	const float MarginCm = FMath::Clamp(FPhoneUnseen::OccludeMarginCm, 40.f, 300.f);
	const int32 Budget = FMath::Clamp(FPhoneUnseen::OccludeBudget, 4, 128);
	const bool bHasSpecial = Crowd.Special.HasJobs();

	int32 Tested = 0;
	int32 Visited = 0;
	while (Tested < Budget && Visited < Count)
	{
		const int32 Idx = Cursor % Count;
		Cursor = (Idx + 1) % Count;
		++Visited;

		const FSurfer& S = Crowd.Surfers[Idx];
		// Skip dead, bosses, flyers, airborne, or special-job surfers (always keep them visible when in frustum).
		if (S.bDead || !S.Info || S.Info->bBoss || S.Info->bFlies) continue;
		if (S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held)
		{
			FSlot& ClearSlot = Slots[uint32(S.Id) & TableMask];
			if (ClearSlot.Id == S.Id && ClearSlot.Epoch == Epoch) ClearSlot.bHidden = 0;
			continue;
		}
		if (bHasSpecial && Crowd.Special.HasJob(S.Id)) continue;

		// Only spend occlusion budget on surfers that are currently inside the camera frustum and >= 28 m away.
		if (FVector::DistSquared2D(Eye, S.Pos) < 2800.0 * 2800.0) continue;
		if (!CamCull.InFrustum(S.Pos + FVector(0.0, 0.0, 90.0 * double(S.Size)), 220.f * S.Size)) continue;

		FSlot& Slot = Slots[uint32(S.Id) & TableMask];
		if (Slot.Id == S.Id && Slot.Epoch == Epoch && CrowdNow < Slot.ValidUntil)
		{
			// Still fresh; skip re-testing until TTL expires.
			continue;
		}

		const float TopHeightCm = 220.f * S.Size;
		const bool bHidden = IsHiddenByTerrain(Crowd.Grid, Eye, S.Pos, TopHeightCm, MarginCm);
		Slot.Id = S.Id;
		Slot.Epoch = Epoch;
		Slot.ValidUntil = CrowdNow + HoldSec;
		Slot.bHidden = bHidden ? 1 : 0;
		++Tested;
	}

	// Count currently cached occluded surfers among the live crowd for F1 diagnostics.
	int32 HiddenCount = 0;
	for (int32 i = 0; i < Count; ++i)
	{
		const FSurfer& S = Crowd.Surfers[i];
		if (S.bDead || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held) continue;
		const FSlot& Slot = Slots[uint32(S.Id) & TableMask];
		if (Slot.Id == S.Id && Slot.Epoch == Epoch && Slot.bHidden && CrowdNow < Slot.ValidUntil) ++HiddenCount;
	}
	FPhoneUnseen::StatHeightOccluded = HiddenCount;
}

bool FHeightOccluder::IsSurferHidden(const UWorld* World, int32 SurferId, double CrowdNow)
{
	using namespace HeightOccluderLocal;
	if (!FPhoneUnseen::HeightOcclude() || ActiveWorld.Get() != World) return false;
	const FSlot& Slot = Slots[uint32(SurferId) & TableMask];
	return Slot.Id == SurferId && Slot.Epoch == Epoch && Slot.bHidden != 0 && CrowdNow < Slot.ValidUntil;
}
