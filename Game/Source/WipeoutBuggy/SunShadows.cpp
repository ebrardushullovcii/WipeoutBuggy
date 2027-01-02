#ifdef __clang__
#pragma clang diagnostic ignored "-Wunreachable-code-loop-increment"
#endif
#include "SunShadows.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "RaceFeel.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Level.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "LightShapes.h"
#include "MapActors.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "Sea.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "TankActor.h"
#include "TowerActor.h"
#include "UObject/Package.h"
#include "UObject/UObjectIterator.h"

namespace SunShadowsLocal
{
	/** What the player set while Fast mode held the five values, and whether it holds them. */
	static FSunShadows::FLook OwnLook;
	static bool bFastHolds = false;

	// The settings belong to FSharedSettings, because Fast mode, the speed switches and soft spots want some of the same ones.
	static void SetShadowCVar(const TCHAR* VarName, const FString& ValueStr)
	{
		// Fast mode is a whole of its own, but otherwise a value the player set by hand stays.
		if (!bFastHolds && FSharedSettings::IsByHand(VarName)) return;
		FSharedSettings::Want(FSharedSettings::EOwner::SunShadows, VarName, ValueStr);
	}

	static void SetShadowCVarInt(const TCHAR* VarName, int32 Val)
	{
		SetShadowCVar(VarName, FString::FromInt(Val));
	}

	static void SetShadowCVarFloat(const TCHAR* VarName, float Val)
	{
		SetShadowCVar(VarName, FString::SanitizeFloat(Val, 0));
	}

	static void RestoreAllShadowCVars()
	{
		FSharedSettings::DropAll(FSharedSettings::EOwner::SunShadows);
	}

	static FName DetectLevelKey(const UWorld* WorldPtr)
	{
		if (!WorldPtr) return FName("Coast");
		const FString RawPkg = UWorld::RemovePIEPrefix(WorldPtr->GetOutermost()->GetName());
		const FString BaseName = FPaths::GetBaseFilename(RawPkg);
		if (!BaseName.IsEmpty()) return FRaceFeel::TrackOf(FName(*BaseName)); // a longer track is lit like the one it was made from
		return ADriveMap::NameOf(WorldPtr);
	}

	static bool IsRaceLevelName(FName LevelKey)
	{
		static const FName RaceNames[] = {
			"SaltRush", "PipeDream", "DownTheDrain", "AbandonShip", "ShortCut", "FinalBoardingCall", "BlackRun"
		};
		for (const FName RaceKey : RaceNames)
		{
			if (LevelKey == RaceKey) return true;
		}
		return false;
	}

	static bool IsTreeAssetName(const FString& MeshName)
	{
		return MeshName.Contains(TEXT("Palm")) || MeshName.Contains(TEXT("Citrus")) || MeshName.Contains(TEXT("Birch"))
			|| MeshName.Contains(TEXT("Fir")) || MeshName.Contains(TEXT("Maple")) || MeshName.Contains(TEXT("Saguaro"))
			|| MeshName.Contains(TEXT("Joshua")) || MeshName.Contains(TEXT("Tree")) || MeshName.Contains(TEXT("Pine"))
			|| MeshName.Contains(TEXT("Oak"));
	}

	static bool IsSmallPlantAssetName(const FString& MeshName)
	{
		return MeshName.StartsWith(TEXT("Tuft")) || MeshName.StartsWith(TEXT("Reed")) || MeshName.StartsWith(TEXT("Fern"))
			|| MeshName.StartsWith(TEXT("Moss")) || MeshName.StartsWith(TEXT("Goldgrass")) || MeshName.StartsWith(TEXT("Marigold"))
			|| MeshName.StartsWith(TEXT("Dune")) || MeshName.StartsWith(TEXT("Oats")) || MeshName.StartsWith(TEXT("Poppy"))
			|| MeshName.StartsWith(TEXT("Lake_weed")) || MeshName.StartsWith(TEXT("Mussel")) || MeshName.StartsWith(TEXT("Shingle"))
			|| MeshName.StartsWith(TEXT("Corn"));
	}

	// What a mesh's name and folder say about its far shadow. A mesh never changes these, so each one is read once:
	// putting the names together for every part on the map was most of the time this took.
	struct FMeshKind
	{
		bool bNever = false;
		bool bTower = false;
		bool bTree = false;
	};
	static FMeshKind KindOf(const UStaticMesh& MeshRef)
	{
		static TMap<TObjectKey<UStaticMesh>, FMeshKind> Known;
		if (const FMeshKind* Kind = Known.Find(&MeshRef)) return *Kind;

		const FString MeshPath = MeshRef.GetPathName();
		const FString MeshName = MeshRef.GetName();
		FMeshKind Kind;
		// Never include crowd, weapon props, puffs, strips, sky, or tiny ground cover in the far shadow cascade.
		Kind.bNever = MeshPath.StartsWith(TEXT("/Game/Art/Crowd/")) || MeshPath.StartsWith(TEXT("/Game/Art/Props/"))
			|| MeshPath.StartsWith(TEXT("/Game/Art/Items/")) || MeshPath.StartsWith(TEXT("/Game/Art/Pieces/")) || MeshPath.StartsWith(TEXT("/Game/Art/Effects/"))
			|| MeshName.Contains(TEXT("SkySphere")) || IsSmallPlantAssetName(MeshName);
		Kind.bTower = MeshPath.StartsWith(TEXT("/Game/Art/Towers/")) || MeshPath.StartsWith(TEXT("/Game/Art/Merged/"));
		Kind.bTree = IsTreeAssetName(MeshName);
		return Known.Add(&MeshRef, Kind);
	}

	static bool IsFarShadowCandidate(const UStaticMeshComponent& CompRef)
	{
		if (!CompRef.CastShadow || !CompRef.GetStaticMesh()) return false;
		const FMeshKind Kind = KindOf(*CompRef.GetStaticMesh());
		if (Kind.bNever) return false;

		const AActor* CompOwner = CompRef.GetOwner();
		if (CompOwner && CompOwner->IsA<ABuggyPawn>()) return false;
		if (CompOwner && CompOwner->IsA<ASea>()) return false;

		// Standing Water Tank shell parts and standing/merged towers cast far shadows for wide/overhead views (e.g. towers_35).
		if (CompOwner && CompOwner->IsA<ATankActor>()) return CompRef.Mobility != EComponentMobility::Movable;
		if (Kind.bTower)
		{
			return CompRef.GetStaticMesh()->GetBounds().SphereRadius >= 180.0;
		}

		// Large static map architecture, terrain, cliffs, mesas, dam walls, houses, bridges, piers, and trees.
		if (CompRef.Mobility == EComponentMobility::Movable) return false;
		if (Kind.bTree) return true;
		return CompRef.Bounds.SphereRadius >= 220.0;
	}

	static bool IsBigProxyTarget(const UStaticMeshComponent& CompRef)
	{
		const AActor* CompOwner = CompRef.GetOwner();
		if (!CompOwner || !CompRef.GetStaticMesh()) return false;
		if (CompOwner->IsA<ABuggyPawn>()) return true;
		if (CompOwner->IsA<ATankActor>()) return true;
		if (CompOwner->IsA<ATowerActor>()) return true;

		const FString MeshPath = CompRef.GetStaticMesh()->GetPathName();
		if (MeshPath.StartsWith(TEXT("/Game/Art/Towers/")) || MeshPath.StartsWith(TEXT("/Game/Art/Merged/")))
		{
			return true;
		}
		// Boss meshes in ACrowd (SurfVan, BoardGiant, KiteCaptain, SharkRider, SurferKing, fresh bosses)
		if (CompOwner->IsA<ACrowd>())
		{
			const FString MeshName = CompRef.GetStaticMesh()->GetName();
			if (MeshName.Contains(TEXT("SurfVan")) || MeshName.Contains(TEXT("BoardGiant"))
				|| MeshName.Contains(TEXT("KiteCaptain")) || MeshName.Contains(TEXT("SharkRider"))
				|| MeshName.Contains(TEXT("SurferKing")) || MeshName.Contains(TEXT("Thermidor"))
				|| MeshName.Contains(TEXT("Brenda")) || MeshName.Contains(TEXT("Baggage"))
				|| MeshName.Contains(TEXT("Cuckoo")) || MeshName.Contains(TEXT("Gouda")))
			{
				return true;
			}
		}
		return false;
	}

	static UStaticMesh* LoadSimpleCylinderMesh()
	{
		UStaticMesh* BaseCyl = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cylinder.Cylinder")).TryLoad());
		return FLightShapes::For(BaseCyl);
	}

	static UStaticMesh* LoadSimpleCubeMesh()
	{
		return Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cube.Cube")).TryLoad());
	}

	static void ApplyGlobalCVarsForProfile(const FSunShadowMapProfile& Prof)
	{
		const bool bWantKeep = FSunShadows::Keeps();
		const bool bWantNear = FSunShadows::NearOnlyMode != EShadowNearMode::Full;
		const bool bWantFrozen = FSunShadows::bKeepMapFrozen;

		// Every wish is made again from here on, so one that only another method needed doesn't stay behind.
		const FSharedSettings::FHold Hold;
		RestoreAllShadowCVars();

		if (!bWantKeep && !bWantNear && !bWantFrozen)
		{
			RestoreAllShadowCVars();
			return;
		}

		// If NearOnly or KeepMapFrozen is toggled without KeepStill, still apply their CVars cleanly.
		if (bWantKeep)
		{
			SetShadowCVarInt(TEXT("r.Shadow.Virtual.Enable"), 0);

			int32 TargetCascades = Prof.DynamicCascades;
			if (FSunShadows::NearOnlyMode == EShadowNearMode::Near180) TargetCascades = FMath::Min(TargetCascades, 3);
			else if (FSunShadows::NearOnlyMode == EShadowNearMode::Close110) TargetCascades = FMath::Min(TargetCascades, 2);

			const int32 ClampedRes = FMath::Clamp(FSunShadows::Dots(), 512, 4096);
			const float DistScale = FMath::Clamp(FSunShadows::DistancePct / 100.f, 0.4f, 1.8f);
			const float RadThresh = bWantFrozen ? FMath::Max(Prof.RadiusThreshold, 0.04f) : Prof.RadiusThreshold;

			SetShadowCVarInt(TEXT("r.Shadow.CSM.MaxCascades"), TargetCascades);
			SetShadowCVarInt(TEXT("r.Shadow.MaxCSMResolution"), ClampedRes);
			SetShadowCVarFloat(TEXT("r.Shadow.DistanceScale"), DistScale);
			SetShadowCVarFloat(TEXT("r.Shadow.RadiusThreshold"), RadThresh);
			SetShadowCVarFloat(TEXT("r.Shadow.CSM.TransitionScale"), 1.0f);
			SetShadowCVarInt(TEXT("r.Shadow.MaxNumFarShadowCascades"), (FSunShadows::bUseFarCascade && !bWantNear) ? Prof.FarCascades : 0);

			// Choose exact kept-shadow engine mechanism.
			EKeptShadowMethod EffectiveMethod = FSunShadows::Method;
			if (EffectiveMethod == EKeptShadowMethod::Auto)
			{
				EffectiveMethod = EKeptShadowMethod::InTurns;
			}

			int32 UseInterval = FSunShadows::ReuseIntervalOverride > 0 ? FSunShadows::ReuseIntervalOverride : Prof.ReuseInterval;
			int32 UseFarInterval = Prof.FarInterval;
			if (bWantFrozen)
			{
				UseInterval = FMath::Max(UseInterval, 6);
				UseFarInterval = FMath::Max(UseFarInterval, 12);
			}
			const int32 UseMask = FSunShadows::FreshMaskOverride != -2 ? FSunShadows::FreshMaskOverride : Prof.DynamicCascadeMask;

			if (EffectiveMethod == EKeptShadowMethod::InTurns)
			{
				SetShadowCVarInt(TEXT("r.Shadow.CSMCaching"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMScissorOptim"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse"), 1);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.SeparateDynamic"), 1);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicInterval"), 1);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), UseMask);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), FMath::Clamp(UseInterval, 1, 12));
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.FarInterval"), FMath::Clamp(UseFarInterval, 1, 24));
			}
			else if (EffectiveMethod == EKeptShadowMethod::CombinedTurns)
			{
				SetShadowCVarInt(TEXT("r.Shadow.CSMCaching"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMScissorOptim"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse"), 1);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.SeparateDynamic"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicInterval"), 1);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), FMath::Clamp(UseInterval, 1, 12));
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.FarInterval"), FMath::Clamp(UseFarInterval, 1, 24));
			}
			else if (EffectiveMethod == EKeptShadowMethod::CachedStatic)
			{
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.SeparateDynamic"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMScissorOptim"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMCaching"), 1);
				// Raise scrolling static subject limit (default 5 thrashes near towers/plants) and relax overlap throttle for fast driving.
				SetShadowCVarInt(TEXT("r.Shadow.MaxCSMScrollingStaticShadowSubjects"), 48);
				SetShadowCVarFloat(TEXT("r.Shadow.CSMScrollingOverlapAreaThrottle"), 0.55f);
				SetShadowCVarInt(TEXT("r.Shadow.WholeSceneShadowCacheMb"), 150);
			}
			else // PlainCascades
			{
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.SeparateDynamic"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMCaching"), 0);
				SetShadowCVarInt(TEXT("r.Shadow.CSMScissorOptim"), 1);
			}

			// Lighter versions of things in the shadows of far cascades are cheaper, but a palm 70 to 150 m away then casts the one meant for 170 to 370 m.
			const bool bSameVersion = FSunShadows::Detail() > 0 && !bWantFrozen;
			SetShadowCVarFloat(TEXT("r.Shadow.LODDistanceFactor"), bWantFrozen ? 2.0f : bSameVersion ? 1.f : 1.25f);
			SetShadowCVarFloat(TEXT("r.Shadow.LODDistanceFactor.CascadeScale"), bWantFrozen ? 1.5f : bSameVersion ? 0.f : 0.6f);
			SetShadowCVarFloat(TEXT("r.Shadow.FarShadow.LODDistanceFactor"), bWantFrozen ? 2.5f : 1.8f);
		}
		else
		{
			// VSM stays active; only apply standalone Step 5 switches (ShadowNearOnly / ShadowKeepMap).
			RestoreAllShadowCVars();
			if (bWantNear)
			{
				const float NearRad = FSunShadows::NearOnlyMode == EShadowNearMode::Close110 ? 0.055f : 0.04f;
				SetShadowCVarFloat(TEXT("r.Shadow.RadiusThreshold"), NearRad);
				SetShadowCVarInt(TEXT("r.Shadow.Virtual.Clipmap.LastLevel"), FSunShadows::NearOnlyMode == EShadowNearMode::Close110 ? 15 : 17);
			}
			if (bWantFrozen)
			{
				SetShadowCVarInt(TEXT("r.Shadow.Virtual.Cache.FramesStaticThreshold"), 20);
				SetShadowCVarFloat(TEXT("r.Shadow.LODDistanceFactor"), 2.0f);
			}
		}
	}
}

// ============================================================================ FSunShadows static API

FSunShadowMapProfile FSunShadows::ProfileFor(const UWorld* World, float SunElevationDeg)
{
	FSunShadowMapProfile Prof;
	Prof.MapKey = SunShadowsLocal::DetectLevelKey(World);
	Prof.bIsRace = SunShadowsLocal::IsRaceLevelName(Prof.MapKey);
	Prof.bHasWater = World && ASea::Get(World) != nullptr;

	// Defaults tuned for standard ~650 x 550 m daylight island maps (Cascade 0 = 0..17.6 m so the buggy at 9.6 m
	// and motorcycle at 11.4 m sit cleanly inside Cascade 0; Cascade 1 = 17.6..53.8 m keeps combat & nearby towers crisp).
	if (Prof.bIsRace)
	{
		// Races: 30-50 m/s driving speed, 8 racers close together, long sightlines down the track.
		Prof.DynamicDistanceCm = 32000.f;
		Prof.DynamicCascades = 4;
		Prof.CascadeDistributionExponent = 2.05f;
		Prof.CascadeTransitionFraction = 0.18f;
		Prof.ShadowDistanceFadeoutFraction = 0.14f;
		Prof.ShadowBias = 0.38f;
		Prof.ShadowSlopeBias = 0.55f;
		Prof.FarCascades = 1;
		Prof.FarDistanceCm = 120000.f;
		Prof.ReuseInterval = 2; // faster refresh for high-speed travel
		Prof.FarInterval = 5;
		Prof.DynamicCascadeMask = 1;
		Prof.RadiusThreshold = 0.025f;
		if (Prof.MapKey == "DownTheDrain" || Prof.MapKey == "AbandonShip" || Prof.MapKey == "SaltRush") Prof.bHasWater = true;
	}
	else if (Prof.MapKey == "Redwater")
	{
		// Low golden-hour sun (~30 deg): long shadows across 704x560 m canyon & tall outer mesas.
		Prof.DynamicDistanceCm = 30000.f;
		Prof.CascadeDistributionExponent = 2.10f;
		Prof.CascadeTransitionFraction = 0.16f;
		Prof.ShadowBias = 0.38f;
		Prof.ShadowSlopeBias = 0.65f;
		Prof.FarDistanceCm = 105000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 1;
	}
	else if (Prof.MapKey == "Dam")
	{
		// Tall dam wall + 46 m ground relief + 420 m mountain backdrop + draining lake (ASea).
		Prof.DynamicDistanceCm = 32000.f;
		Prof.CascadeDistributionExponent = 2.15f;
		Prof.CascadeTransitionFraction = 0.16f;
		Prof.ShadowBias = 0.42f;
		Prof.ShadowSlopeBias = 0.60f;
		Prof.FarDistanceCm = 120000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 1;
		Prof.bHasWater = true;
	}
	else if (Prof.MapKey == "Ship")
	{
		// Cruise ship surrounded by sea; camera rolls with FShipTrick::Roll; sliding ice cube & loungers.
		Prof.DynamicDistanceCm = 30000.f;
		Prof.CascadeDistributionExponent = 2.05f;
		Prof.CascadeTransitionFraction = 0.16f;
		Prof.ShadowBias = 0.38f;
		Prof.ShadowSlopeBias = 0.54f;
		Prof.FarDistanceCm = 95000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 1;
		Prof.bHasWater = true;
	}
	else if (Prof.MapKey == "Corn")
	{
		// Flat farmland with sunken barns, greenhouses, and raising corn rig.
		Prof.DynamicDistanceCm = 28000.f;
		Prof.CascadeDistributionExponent = 2.05f;
		Prof.CascadeTransitionFraction = 0.16f;
		Prof.ShadowBias = 0.38f;
		Prof.ShadowSlopeBias = 0.52f;
		Prof.FarDistanceCm = 95000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 1;
	}
	else if (Prof.MapKey == "Airport")
	{
		// Flight 9 jumbo plane (46 x 56 m) approaches fast from afar and lands on the runway.
		Prof.DynamicDistanceCm = 30000.f;
		Prof.CascadeDistributionExponent = 2.05f;
		Prof.CascadeTransitionFraction = 0.16f;
		Prof.ShadowBias = 0.40f;
		Prof.ShadowSlopeBias = 0.55f;
		Prof.FarDistanceCm = 100000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 3; // keep cascades 0-1 dynamic every frame so Flight 9's shadow stays smooth near runway
	}
	else if (Prof.MapKey == "Ski")
	{
		// Steep 56 m alpine slope with moving ski-lift chairs overhead and avalanches.
		Prof.DynamicDistanceCm = 32000.f;
		Prof.CascadeDistributionExponent = 2.10f;
		Prof.CascadeTransitionFraction = 0.17f;
		Prof.ShadowBias = 0.42f;
		Prof.ShadowSlopeBias = 0.60f;
		Prof.FarDistanceCm = 105000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 3; // keep moving ski-lift chair shadows smooth up to ~60 m
	}
	else if (Prof.MapKey == "Moon")
	{
		// Cheese moon: 86 m crater depth (-55..+31.5 m), 0.4g huge jumps with camera pullback, dark space contrast.
		Prof.DynamicDistanceCm = 32000.f;
		Prof.CascadeDistributionExponent = 2.00f; // Cascade 0 = 0..21.3 m, Cascade 1 = 21.3..64 m for high moon jumps
		Prof.CascadeTransitionFraction = 0.18f;
		Prof.ShadowBias = 0.42f;
		Prof.ShadowSlopeBias = 0.62f;
		Prof.FarDistanceCm = 100000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 1;
	}
	else // Coast and any future map
	{
		Prof.DynamicDistanceCm = 28000.f;
		Prof.CascadeDistributionExponent = 2.05f;
		Prof.CascadeTransitionFraction = 0.16f;
		Prof.ShadowBias = 0.36f;
		Prof.ShadowSlopeBias = 0.50f;
		Prof.FarDistanceCm = 95000.f;
		Prof.ReuseInterval = 3;
		Prof.FarInterval = 6;
		Prof.DynamicCascadeMask = 1;
		Prof.bHasWater = true;
	}

	// Automatic low-sun elevation guard: grazing sun angles (< 35 deg) need extra slope bias to avoid surface acne.
	if (SunElevationDeg > 1.f && SunElevationDeg < 35.f)
	{
		const float LowFactor = FMath::Clamp((35.f - SunElevationDeg) / 20.f, 0.f, 1.f);
		Prof.ShadowSlopeBias = FMath::Max(Prof.ShadowSlopeBias, 0.52f + LowFactor * 0.22f);
	}

	// Look 1 at a lower quality: every step reaches less far, in fewer maps, and leaves out more of the small things. So each is cheaper than the one above.
	if (bLookOne && !bKeepStill && LookLevel < 3)
	{
		struct FStep { float DistanceCm; int32 Cascades; float Exponent; float Radius; bool bFar; };
		static const FStep Steps[3] = { { 12000.f, 2, 2.5f, .055f, false }, { 20000.f, 3, 2.2f, .045f, true }, { 26000.f, 4, 2.05f, .035f, true } };
		const FStep& Step = Steps[FMath::Max(LookLevel, 0)];
		Prof.DynamicDistanceCm = FMath::Min(Prof.DynamicDistanceCm, Step.DistanceCm);
		Prof.CascadeDistributionExponent = FMath::Max(Prof.CascadeDistributionExponent, Step.Exponent);
		Prof.DynamicCascades = FMath::Min(Prof.DynamicCascades, Step.Cascades);
		Prof.RadiusThreshold = FMath::Max(Prof.RadiusThreshold, Step.Radius);
		if (!Step.bFar) Prof.FarCascades = 0;
	}

	// Optional NearOnly override (Step 5)
	if (NearOnlyMode == EShadowNearMode::Near180)
	{
		Prof.DynamicDistanceCm = 18000.f;
		Prof.DynamicCascades = 3;
		Prof.CascadeDistributionExponent = 2.25f;
		Prof.FarCascades = 0;
		Prof.DynamicCascadeMask = 1;
		Prof.RadiusThreshold = FMath::Max(Prof.RadiusThreshold, 0.035f);
	}
	else if (NearOnlyMode == EShadowNearMode::Close110)
	{
		Prof.DynamicDistanceCm = 11000.f;
		Prof.DynamicCascades = 2;
		Prof.CascadeDistributionExponent = 2.5f;
		Prof.FarCascades = 0;
		Prof.DynamicCascadeMask = 1;
		Prof.RadiusThreshold = FMath::Max(Prof.RadiusThreshold, 0.045f);
	}

	return Prof;
}

int32 FSunShadows::Dots()
{
	const int32 Own = Detail() > 1 ? FMath::Max(Resolution, 3072) : Resolution;
	return bLookOne && !bKeepStill && LookLevel < 2 && Own == 2048 ? 1024 : Own;
}

void FSunShadows::SetLookOne(bool bOn, int32 Level)
{
	if (bLookOne == bOn && LookLevel == Level) return;
	const bool bShows = bOn || bLookOne;
	bLookOne = bOn; LookLevel = Level;
	if (bShows) RefreshAllWorlds(true);
}

void FSunShadows::SetKeepStill(bool bOn)
{
	if (SunShadowsLocal::bFastHolds) SunShadowsLocal::OwnLook.bKeepStill = bOn;
	if (bKeepStill == bOn) return;
	bKeepStill = bOn;
	RefreshAllWorlds(true);
}

void FSunShadows::SetMethod(EKeptShadowMethod InMethod)
{
	if (Method == InMethod) return;
	Method = InMethod;
	RefreshAllWorlds(true);
}

void FSunShadows::SetNearOnly(EShadowNearMode InMode)
{
	if (SunShadowsLocal::bFastHolds) SunShadowsLocal::OwnLook.NearOnlyMode = InMode;
	if (NearOnlyMode == InMode) return;
	NearOnlyMode = InMode;
	RefreshAllWorlds(true);
}

void FSunShadows::SetBigProxies(bool bOn)
{
	if (SunShadowsLocal::bFastHolds) SunShadowsLocal::OwnLook.bBigProxies = bOn;
	if (bBigProxies == bOn) return;
	bBigProxies = bOn;
	RefreshAllWorlds(false);
}

void FSunShadows::SetKeepMapFrozen(bool bOn)
{
	if (SunShadowsLocal::bFastHolds) SunShadowsLocal::OwnLook.bKeepMapFrozen = bOn;
	if (bKeepMapFrozen == bOn) return;
	bKeepMapFrozen = bOn;
	RefreshAllWorlds(true);
}

void FSunShadows::SetResolution(int32 InResolution)
{
	if (SunShadowsLocal::bFastHolds) SunShadowsLocal::OwnLook.Resolution = InResolution;
	if (Resolution == InResolution) return;
	Resolution = InResolution;
	RefreshAllWorlds(true);
}

void FSunShadows::SetFarDetail(int32 InDetail)
{
	if (FarDetail == InDetail) return;
	FarDetail = InDetail;
	RefreshAllWorlds(true);
}

void FSunShadows::HoldForFastMode(const FLook& Wish)
{
	using namespace SunShadowsLocal;
	if (!bFastHolds)
	{
		OwnLook = { bKeepStill, NearOnlyMode, bKeepMapFrozen, bBigProxies, Resolution };
		bFastHolds = true;
	}
	bKeepStill = Wish.bKeepStill; NearOnlyMode = Wish.NearOnlyMode; bKeepMapFrozen = Wish.bKeepMapFrozen; bBigProxies = Wish.bBigProxies; Resolution = Wish.Resolution;
	RefreshAllWorlds(true);
}

void FSunShadows::LetGoForFastMode()
{
	using namespace SunShadowsLocal;
	if (!bFastHolds) return;
	bFastHolds = false;
	bKeepStill = OwnLook.bKeepStill; NearOnlyMode = OwnLook.NearOnlyMode; bKeepMapFrozen = OwnLook.bKeepMapFrozen; bBigProxies = OwnLook.bBigProxies; Resolution = OwnLook.Resolution;
	RefreshAllWorlds(true);
}

void FSunShadows::RefreshAllWorlds(bool bInvalidateCache)
{
	bool bAnyWorld = false;
	if (GEngine)
	{
		for (const FWorldContext& Ctx : GEngine->GetWorldContexts())
		{
			UWorld* WorldPtr = Ctx.World();
			if (!WorldPtr || !WorldPtr->IsGameWorld()) continue;
			if (USunShadowsSubsystem* Sub = WorldPtr->GetSubsystem<USunShadowsSubsystem>())
			{
				Sub->ApplyNow(bInvalidateCache);
				bAnyWorld = true;
			}
		}
	}
	if (!bAnyWorld)
	{
		const FSunShadowMapProfile FallbackProf = ProfileFor(nullptr, 45.f);
		SunShadowsLocal::ApplyGlobalCVarsForProfile(FallbackProf);
	}
}

FString FSunShadows::ActiveSummary(const UWorld* World)
{
	if (!World) return Keeps() ? TEXT("Kept sun shadows") : TEXT("Virtual shadow maps");
	float ElevDeg = 45.f;
	if (TActorIterator<ADirectionalLight> It(const_cast<UWorld*>(World)); It)
	{
		const FVector SunDir = It->GetActorForwardVector();
		ElevDeg = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(-SunDir.Z, -1.0, 1.0)));
	}
	const FSunShadowMapProfile Prof = ProfileFor(World, ElevDeg);
	if (!Keeps())
	{
		const IConsoleVariable* Virtual = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Enable"));
		return FString::Printf(TEXT("%s | %s (sun %.0f deg)"), Virtual && Virtual->GetInt() == 0 ? TEXT("Cascades") : TEXT("VSM"), *Prof.MapKey.ToString(), ElevDeg);
	}
	const float DistM = (Prof.DynamicDistanceCm * FMath::Clamp(DistancePct / 100.f, 0.4f, 1.8f)) / 100.f;
	const bool bHasFar = bUseFarCascade && NearOnlyMode == EShadowNearMode::Full && Prof.FarCascades > 0;
	return FString::Printf(TEXT("Kept %dx%d | %s (%.0f deg) %.0fm%s"),
		Prof.DynamicCascades, Dots(), *Prof.MapKey.ToString(), ElevDeg, DistM,
		bHasFar ? *FString::Printf(TEXT(" +far %.0fm"), Prof.FarDistanceCm / 100.f) : TEXT(""));
}

void FSunShadows::AddSwitches(TArray<FSpeedSwitch>& OutSwitches)
{
	const auto AddShadowSwitch = [&OutSwitches](FName Key, const TCHAR* Title, TArray<FSpeedSwitch::FChoice> Choices, TFunction<void(float)> ApplyFn)
	{
		FSpeedSwitch& Sw = OutSwitches.AddDefaulted_GetRef();
		Sw.Key = Key;
		Sw.Category = TEXT("SunShadows");
		Sw.Title = Title;
		Sw.Vars = TEXT("");
		Sw.Choices = MoveTemp(Choices);
		Sw.Apply = MoveTemp(ApplyFn);
		Sw.bOptimization = false;
		Sw.bPrice = false;
		Sw.bInCostMap = false;
	};

	// Main switch: OFF by default (choice 0 = Virtual shadow maps, choice 1 = Keep what stands still).
	AddShadowSwitch("KeepShadows", TEXT("Sun shadows that keep what stands still"),
		{ { TEXT("Virtual shadow maps (today's)"), 0.f }, { TEXT("Keep what stands still"), 1.f } },
		[](float Val) { SetKeepStill(Val > 0.5f); });

	// Only does something while shadows are kept.
	AddShadowSwitch("KeptDetail", TEXT("Kept shadows: thin things far away cast finer shadows"),
		{ { TEXT("As before"), 0.f }, { TEXT("Crisper edges, same version as in the picture"), 1.f }, { TEXT("The same, with 3072 dots"), 2.f } },
		[](float Val) { SetFarDetail(FMath::RoundToInt(Val)); });

	AddShadowSwitch("LightShadowContact", TEXT("Kept shadows: contact shadow under wheels"),
		{ { TEXT("Off (0 cm)"), 0.f }, { TEXT("20 cm"), 20.f } },
		[](float Val) { FSunShadows::ContactShadowCm = Val; FSunShadows::RefreshAllWorlds(false); });
	OutSwitches.Last().bPrice = true; // only to compare, never saved. For good it's a line on Light & shadows

	// Step 5 independent switches (all OFF by default).
	AddShadowSwitch("ShadowNearOnly", TEXT("Shadows only for what's near"),
		{ { TEXT("Full map reach"), 0.f }, { TEXT("Near 180 m (3 cascades)"), 1.f }, { TEXT("Close 110 m (2 cascades)"), 2.f } },
		[](float Val) { SetNearOnly(static_cast<EShadowNearMode>(FMath::Clamp(FMath::RoundToInt(Val), 0, 2))); });

	AddShadowSwitch("ShadowBigProxies", TEXT("Simple invisible shadow shapes for big things"),
		{ { TEXT("Full meshes"), 0.f }, { TEXT("Simple shadow shapes"), 1.f } },
		[](float Val) { SetBigProxies(Val > 0.5f); });

	AddShadowSwitch("ShadowKeepMap", TEXT("Keep static map shadows frozen longer"),
		{ { TEXT("Standard cadence"), 0.f }, { TEXT("Frozen longer + light shadow LODs"), 1.f } },
		[](float Val) { SetKeepMapFrozen(Val > 0.5f); });
}

// ============================================================================ USunShadowsSubsystem

bool USunShadowsSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* WorldPtr = Cast<UWorld>(Outer);
	return WorldPtr && WorldPtr->IsGameWorld();
}

TStatId USunShadowsSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(USunShadowsSubsystem, STATGROUP_Tickables);
}

void USunShadowsSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	bHasLastCamera = false;
	LastTowerCount = -1;
	LastMergedCount = -1;
	PartsWaiting.Reset();
	PartsThisTime = NextLevel = NextActor = 0;
	FullLooks = 3;
	if (UDirectionalLightComponent* SunComp = FindSunComponent())
	{
		CaptureOriginalSun(SunComp);
	}
	ApplyNow(false);
}

void USunShadowsSubsystem::Deinitialize()
{
	RestoreComponentTags();
	if (UDirectionalLightComponent* SunComp = CachedSun.Get())
	{
		RestoreOriginalSun(SunComp);
	}
	HideProxyPools();
	ProxyHost = nullptr;
	StaticCylinderProxy = nullptr;
	MovableBoxProxy = nullptr;
	MovableCylinderProxy = nullptr;
	Super::Deinitialize();
}

UDirectionalLightComponent* USunShadowsSubsystem::FindSunComponent() const
{
	if (CachedSun.IsValid()) return CachedSun.Get();
	UWorld* WorldPtr = GetWorld();
	if (!WorldPtr) return nullptr;
	for (TActorIterator<ADirectionalLight> It(WorldPtr); It; ++It)
	{
		if (UDirectionalLightComponent* Comp = Cast<UDirectionalLightComponent>(It->GetLightComponent()))
		{
			return Comp;
		}
	}
	return nullptr;
}

void USunShadowsSubsystem::CaptureOriginalSun(UDirectionalLightComponent* SunComp)
{
	if (!SunComp || SavedSun.bValid) return;
	CachedSun = SunComp;
	SavedSun.bValid = true;
	SavedSun.DynamicShadowDistanceMovableLight = SunComp->DynamicShadowDistanceMovableLight;
	SavedSun.DynamicShadowCascades = SunComp->DynamicShadowCascades;
	SavedSun.CascadeDistributionExponent = SunComp->CascadeDistributionExponent;
	SavedSun.CascadeTransitionFraction = SunComp->CascadeTransitionFraction;
	SavedSun.ShadowDistanceFadeoutFraction = SunComp->ShadowDistanceFadeoutFraction;
	SavedSun.ShadowBias = SunComp->ShadowBias;
	SavedSun.ShadowSharpen = SunComp->ShadowSharpen;
	SavedSun.ShadowSlopeBias = SunComp->ShadowSlopeBias;
	SavedSun.ShadowCascadeBiasDistribution = SunComp->ShadowCascadeBiasDistribution;
	SavedSun.FarShadowCascadeCount = SunComp->FarShadowCascadeCount;
	SavedSun.FarShadowDistance = SunComp->FarShadowDistance;
	SavedSun.ContactShadowLength = SunComp->ContactShadowLength;
	SavedSun.bContactShadowLengthInWS = SunComp->ContactShadowLengthInWS != 0;
}

void USunShadowsSubsystem::RestoreOriginalSun(UDirectionalLightComponent* SunComp)
{
	if (!SunComp || !SavedSun.bValid) return;
	bool bDirty = false;
	const auto RestoreFloat = [&bDirty](float& Field, float Orig) { if (!FMath::IsNearlyEqual(Field, Orig, 1e-4f)) { Field = Orig; bDirty = true; } };
	const auto RestoreInt = [&bDirty](int32& Field, int32 Orig) { if (Field != Orig) { Field = Orig; bDirty = true; } };

	RestoreFloat(SunComp->DynamicShadowDistanceMovableLight, SavedSun.DynamicShadowDistanceMovableLight);
	RestoreInt(SunComp->DynamicShadowCascades, SavedSun.DynamicShadowCascades);
	RestoreFloat(SunComp->CascadeDistributionExponent, SavedSun.CascadeDistributionExponent);
	RestoreFloat(SunComp->CascadeTransitionFraction, SavedSun.CascadeTransitionFraction);
	RestoreFloat(SunComp->ShadowDistanceFadeoutFraction, SavedSun.ShadowDistanceFadeoutFraction);
	RestoreFloat(SunComp->ShadowBias, SavedSun.ShadowBias);
	RestoreFloat(SunComp->ShadowSharpen, SavedSun.ShadowSharpen);
	RestoreFloat(SunComp->ShadowSlopeBias, SavedSun.ShadowSlopeBias);
	RestoreFloat(SunComp->ShadowCascadeBiasDistribution, SavedSun.ShadowCascadeBiasDistribution);
	RestoreInt(SunComp->FarShadowCascadeCount, SavedSun.FarShadowCascadeCount);
	RestoreFloat(SunComp->FarShadowDistance, SavedSun.FarShadowDistance);
	RestoreFloat(SunComp->ContactShadowLength, SavedSun.ContactShadowLength);
	const uint32 OrigWs = SavedSun.bContactShadowLengthInWS ? 1u : 0u;
	if (SunComp->ContactShadowLengthInWS != OrigWs) { SunComp->ContactShadowLengthInWS = OrigWs; bDirty = true; }

	if (bDirty) SunComp->MarkRenderStateDirty();
}

void USunShadowsSubsystem::ApplySunLightSettings(UDirectionalLightComponent* SunComp, bool bInvalidateCache)
{
	if (!SunComp) return;
	CaptureOriginalSun(SunComp);

	const FVector SunForward = SunComp->GetForwardVector();
	const float SunElevDeg = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(-SunForward.Z, -1.0, 1.0)));
	const FSunShadowMapProfile Prof = FSunShadows::ProfileFor(GetWorld(), SunElevDeg);

	SunShadowsLocal::ApplyGlobalCVarsForProfile(Prof);

	if (!FSunShadows::Keeps())
	{
		RestoreOriginalSun(SunComp);
		return;
	}

	const float BiasMult = FMath::Clamp(FSunShadows::BiasPct / 100.f, 0.5f, 2.0f);
	const float WantTransition = FSunShadows::TransitionPct > 0.5f
		? FMath::Clamp(FSunShadows::TransitionPct / 100.f, 0.05f, 0.30f)
		: Prof.CascadeTransitionFraction;
	const int32 WantFarCount = (FSunShadows::bUseFarCascade && FSunShadows::NearOnlyMode == EShadowNearMode::Full) ? Prof.FarCascades : 0;
	const float WantContactLen = FSunShadows::ContactShadowCm > 0.5f ? FSunShadows::ContactShadowCm : SavedSun.ContactShadowLength;
	const uint32 WantContactWs = FSunShadows::ContactShadowCm > 0.5f ? 1u : (SavedSun.bContactShadowLengthInWS ? 1u : 0u);

	bool bDirty = bInvalidateCache;
	const auto SetF = [&bDirty](float& Field, float Val) { if (!FMath::IsNearlyEqual(Field, Val, 1e-4f)) { Field = Val; bDirty = true; } };
	const auto SetI = [&bDirty](int32& Field, int32 Val) { if (Field != Val) { Field = Val; bDirty = true; } };

	SetF(SunComp->DynamicShadowDistanceMovableLight, Prof.DynamicDistanceCm);
	SetI(SunComp->DynamicShadowCascades, Prof.DynamicCascades);
	SetF(SunComp->CascadeDistributionExponent, Prof.CascadeDistributionExponent);
	SetF(SunComp->CascadeTransitionFraction, WantTransition);
	SetF(SunComp->ShadowDistanceFadeoutFraction, Prof.ShadowDistanceFadeoutFraction);
	SetF(SunComp->ShadowBias, FMath::Clamp(Prof.ShadowBias * BiasMult, 0.05f, 2.0f));
	// The blur is 2 to 3 dots of the cascade wide, about half a metre in the third and a metre in the fourth. This makes it half as wide for free, because the shader does this step anyway.
	SetF(SunComp->ShadowSharpen, FSunShadows::Detail() > 0 ? FMath::Max(SavedSun.ShadowSharpen, .15f) : SavedSun.ShadowSharpen);
	SetF(SunComp->ShadowSlopeBias, FMath::Clamp(Prof.ShadowSlopeBias * BiasMult, 0.05f, 2.5f));
	SetF(SunComp->ShadowCascadeBiasDistribution, Prof.ShadowCascadeBiasDistribution);
	SetI(SunComp->FarShadowCascadeCount, WantFarCount);
	SetF(SunComp->FarShadowDistance, Prof.FarDistanceCm);
	SetF(SunComp->ContactShadowLength, WantContactLen);
	if (SunComp->ContactShadowLengthInWS != WantContactWs) { SunComp->ContactShadowLengthInWS = WantContactWs; bDirty = true; }

	if (bDirty) SunComp->MarkRenderStateDirty();
}

void USunShadowsSubsystem::InvalidateSunCache()
{
	if (UDirectionalLightComponent* SunComp = FindSunComponent())
	{
		SunComp->MarkRenderStateDirty();
	}
}

void USunShadowsSubsystem::SyncComponentTags(bool bForceFullScan, float DeltaTime)
{
	UWorld* WorldPtr = GetWorld();
	if (!WorldPtr) return;

	const bool bNeedFarTags = FSunShadows::Keeps() && FSunShadows::bUseFarCascade && FSunShadows::NearOnlyMode == EShadowNearMode::Full;
	const bool bNeedProxies = FSunShadows::bBigProxies;

	if (!bNeedFarTags && !bNeedProxies)
	{
		if (TouchedComps.Num() > 0) RestoreComponentTags();
		return;
	}
	if (bForceFullScan)
	{
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It) SyncPart(*It, bNeedFarTags, bNeedProxies);
		DropUntouched();
		return;
	}

	// Every part on the map is looked at again every 0.75 s, a few in each picture. All 2,200 at once cost one picture
	// 1.3 to 1.9 ms. A part that comes or goes halfway through may have to wait for the next time around.
	PartsDue = FMath::Min(PartsDue + PartsLastTime * DeltaTime / 0.75f, float(PartsLastTime));
	while (PartsDue >= 1.f)
	{
		if (PartsWaiting.IsEmpty() && !NextActorsParts())
		{
			DropUntouched();
			PartsLastTime = FMath::Max(PartsThisTime, 2000);
			PartsThisTime = NextLevel = NextActor = 0;
			return;
		}
		SyncPart(PartsWaiting.Pop(EAllowShrinking::No).Get(), bNeedFarTags, bNeedProxies);
		++PartsThisTime;
		PartsDue -= 1.f;
	}
}

bool USunShadowsSubsystem::NextActorsParts()
{
	const TArray<ULevel*>& Levels = GetWorld()->GetLevels();
	for (; NextLevel < Levels.Num(); ++NextLevel, NextActor = 0)
	{
		if (!Levels[NextLevel]) continue;
		const auto& Actors = Levels[NextLevel]->Actors;
		while (NextActor < Actors.Num())
		{
			const AActor* ActorPtr = Actors[NextActor++];
			if (!ActorPtr) continue;
			for (UActorComponent* CompPtr : ActorPtr->GetComponents())
			{
				if (UStaticMeshComponent* PartPtr = Cast<UStaticMeshComponent>(CompPtr)) PartsWaiting.Add(PartPtr);
			}
			if (PartsWaiting.Num() > 0) return true;
		}
	}
	return false;
}

void USunShadowsSubsystem::SyncPart(UStaticMeshComponent* CompPtr, bool bNeedFarTags, bool bNeedProxies)
{
	if (!CompPtr || CompPtr->GetWorld() != GetWorld() || !CompPtr->IsRegistered() || !CompPtr->GetStaticMesh()) return;
	if (CompPtr == StaticCylinderProxy || CompPtr == MovableBoxProxy || CompPtr == MovableCylinderProxy) return;

	const bool bWantFar = bNeedFarTags && SunShadowsLocal::IsFarShadowCandidate(*CompPtr);
	const bool bWantProxyMute = bNeedProxies && SunShadowsLocal::IsBigProxyTarget(*CompPtr);

	FSavedCompShadow* Saved = TouchedComps.Find(CompPtr);
	if (!Saved && !bWantFar && !bWantProxyMute) return;
	if (!Saved) Saved = &TouchedComps.Add(CompPtr);

	if (bWantFar && !Saved->bChangedFar)
	{
		Saved->bChangedFar = true;
		Saved->bOrigFar = CompPtr->bCastFarShadow != 0;
		if (!Saved->bOrigFar) CompPtr->SetCastFarShadow(true);
	}
	else if (!bWantFar && Saved->bChangedFar)
	{
		Saved->bChangedFar = false;
		CompPtr->SetCastFarShadow(Saved->bOrigFar);
	}

	if (bWantProxyMute && !Saved->bChangedCast)
	{
		Saved->bChangedCast = true;
		Saved->bOrigCast = CompPtr->CastShadow != 0;
		if (Saved->bOrigCast) CompPtr->SetCastShadow(false);
	}
	else if (!bWantProxyMute && Saved->bChangedCast)
	{
		Saved->bChangedCast = false;
		CompPtr->SetCastShadow(Saved->bOrigCast);
	}
}

void USunShadowsSubsystem::DropUntouched()
{
	for (auto EntryIt = TouchedComps.CreateIterator(); EntryIt; ++EntryIt)
	{
		if (!EntryIt.Key().IsValid() || (!EntryIt.Value().bChangedFar && !EntryIt.Value().bChangedCast))
		{
			EntryIt.RemoveCurrent();
		}
	}
}

void USunShadowsSubsystem::RestoreComponentTags()
{
	for (TPair<TWeakObjectPtr<UStaticMeshComponent>, FSavedCompShadow>& Pair : TouchedComps)
	{
		UStaticMeshComponent* CompPtr = Pair.Key.Get();
		if (!CompPtr || !CompPtr->IsRegistered()) continue;
		if (Pair.Value.bChangedFar) CompPtr->SetCastFarShadow(Pair.Value.bOrigFar);
		if (Pair.Value.bChangedCast) CompPtr->SetCastShadow(Pair.Value.bOrigCast);
	}
	TouchedComps.Reset();
}

void USunShadowsSubsystem::EnsureProxyPools()
{
	UWorld* WorldPtr = GetWorld();
	if (!WorldPtr) return;

	if (!IsValid(ProxyHost))
	{
		FActorSpawnParameters SpawnParams;
		SpawnParams.ObjectFlags |= RF_Transient;
		SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		ProxyHost = WorldPtr->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, SpawnParams);
		if (ProxyHost && !ProxyHost->GetRootComponent())
		{
			USceneComponent* RootComp = NewObject<USceneComponent>(ProxyHost, TEXT("ShadowProxyRoot"));
			RootComp->SetMobility(EComponentMobility::Static);
			ProxyHost->SetRootComponent(RootComp);
			RootComp->RegisterComponent();
		}
	}
	if (!IsValid(ProxyHost) || !ProxyHost->GetRootComponent()) return;

	const auto MakeHiddenShadowPool = [this](const TCHAR* CompName, UStaticMesh* MeshAsset, EComponentMobility::Type MobilityType, bool bFarShadow) -> UInstancedStaticMeshComponent*
	{
		if (!MeshAsset) return nullptr;
		UInstancedStaticMeshComponent* PoolComp = NewObject<UInstancedStaticMeshComponent>(ProxyHost, CompName);
		PoolComp->bDisableCollision = true;
		PoolComp->SetMobility(MobilityType);
		PoolComp->SetStaticMesh(MeshAsset);
		PoolComp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		PoolComp->SetGenerateOverlapEvents(false);
		PoolComp->SetCanEverAffectNavigation(false);
		PoolComp->bReceivesDecals = false;
		PoolComp->bAffectDynamicIndirectLighting = false;
		PoolComp->bAffectDistanceFieldLighting = false;
		PoolComp->bCastContactShadow = false;
		PoolComp->SetCastShadow(true);
		PoolComp->SetCastFarShadow(bFarShadow);
		// Completely invisible in basepass/depth, casts real directional sun shadow only!
		PoolComp->SetHiddenInGame(true);
		PoolComp->SetCastHiddenShadow(true);
		PoolComp->SetUsingAbsoluteLocation(true);
		PoolComp->SetUsingAbsoluteRotation(true);
		PoolComp->SetUsingAbsoluteScale(true);
		PoolComp->SetupAttachment(ProxyHost->GetRootComponent());
		PoolComp->SetWorldTransform(FTransform::Identity);
		PoolComp->RegisterComponent();
		return PoolComp;
	};

	if (!IsValid(StaticCylinderProxy))
	{
		StaticCylinderProxy = MakeHiddenShadowPool(TEXT("StaticBigShadowCyls"), SunShadowsLocal::LoadSimpleCylinderMesh(), EComponentMobility::Static, true);
	}
	if (!IsValid(MovableBoxProxy))
	{
		MovableBoxProxy = MakeHiddenShadowPool(TEXT("MovableBigShadowBoxes"), SunShadowsLocal::LoadSimpleCubeMesh(), EComponentMobility::Movable, false);
	}
	if (!IsValid(MovableCylinderProxy))
	{
		MovableCylinderProxy = MakeHiddenShadowPool(TEXT("MovableBigShadowCyls"), SunShadowsLocal::LoadSimpleCylinderMesh(), EComponentMobility::Movable, false);
	}
}

void USunShadowsSubsystem::HideProxyPools()
{
	if (IsValid(StaticCylinderProxy) && StaticCylinderProxy->GetInstanceCount() > 0) StaticCylinderProxy->ClearInstances();
	if (IsValid(MovableBoxProxy) && MovableBoxProxy->GetInstanceCount() > 0) MovableBoxProxy->ClearInstances();
	if (IsValid(MovableCylinderProxy) && MovableCylinderProxy->GetInstanceCount() > 0) MovableCylinderProxy->ClearInstances();
}

void USunShadowsSubsystem::UpdateProxyPools(bool bForceStaticRebuild)
{
	if (!FSunShadows::bBigProxies)
	{
		HideProxyPools();
		return;
	}
	EnsureProxyPools();
	UWorld* WorldPtr = GetWorld();
	if (!WorldPtr) return;

	// 1. Static shadow proxies: Water Tank + standing/merged towers (rebuilt ONLY on tower count/merge change).
	if (IsValid(StaticCylinderProxy) && bForceStaticRebuild)
	{
		const auto MeasureVisualBox = [](const AActor* ActorPtr) -> FBox
		{
			FBox VisualBox(ForceInit);
			if (!ActorPtr) return VisualBox;
			TInlineComponentArray<UStaticMeshComponent*> MeshComps(ActorPtr);
			for (const UStaticMeshComponent* Mc : MeshComps)
			{
				if (!Mc || !Mc->IsRegistered() || !Mc->GetStaticMesh() || Mc->bHiddenInGame) continue;
				VisualBox += Mc->Bounds.GetBox();
			}
			return VisualBox;
		};

		TArray<FTransform> StaticTfs;
		for (TActorIterator<ATankActor> It(WorldPtr); It; ++It)
		{
			const FBox TankBox = MeasureVisualBox(*It);
			if (TankBox.IsValid)
			{
				const FVector Size = TankBox.GetSize();
				const double DiaM = FMath::Clamp(FMath::Max(Size.X, Size.Y) / 100.0 * 0.85, 5.0, 16.0);
				const double TallM = FMath::Clamp(Size.Z / 100.0 * 0.92, 6.0, 22.0);
				const FVector Center = TankBox.GetCenter();
				StaticTfs.Emplace(It->GetActorQuat(), FVector(Center.X, Center.Y, TankBox.Min.Z + TallM * 50.0), FVector(DiaM, DiaM, TallM));
			}
			else
			{
				const FVector TankLoc = It->GetActorLocation();
				StaticTfs.Emplace(It->GetActorQuat(), TankLoc + FVector(0.0, 0.0, 750.0), FVector(10.5, 10.5, 15.0));
			}
		}
		for (TActorIterator<ARoundGame> RoundIt(WorldPtr); RoundIt; ++RoundIt)
		{
			for (const TObjectPtr<ATowerActor>& TowerPtr : RoundIt->AllTowers())
			{
				const ATowerActor* Tower = TowerPtr.Get();
				if (!IsValid(Tower)) continue;
				const bool bMerged = Tower->IsMergedTower();
				const FBox TBox = MeasureVisualBox(Tower);
				if (TBox.IsValid)
				{
					const FVector Size = TBox.GetSize();
					const double DiaX = FMath::Clamp(Size.X / 100.0 * 0.78, 1.8, 14.0);
					const double DiaY = FMath::Clamp(Size.Y / 100.0 * 0.78, 1.8, 14.0);
					const double TallM = FMath::Clamp(Size.Z / 100.0 * 0.90, 2.5, 16.0);
					const FVector Center = TBox.GetCenter();
					StaticTfs.Emplace(FQuat::Identity, FVector(Center.X, Center.Y, TBox.Min.Z + TallM * 50.0), FVector(DiaX, DiaY, TallM));
				}
				else
				{
					const double CylDia = bMerged ? 6.4 : 3.6;
					const double CylTall = bMerged ? 9.8 : 7.0;
					StaticTfs.Emplace(Tower->GetActorQuat(), Tower->GetActorLocation() + FVector(0.0, 0.0, CylTall * 50.0), FVector(CylDia, CylDia, CylTall));
				}
			}
		}
		StaticCylinderProxy->ClearInstances();
		if (StaticTfs.Num() > 0)
		{
			StaticCylinderProxy->AddInstances(StaticTfs, false, true);
		}
		StaticCylinderProxy->MarkRenderStateDirty();
	}

	// 2. Movable shadow proxies: Hero Buggy (2 boxes in 1 ISM instead of 63 shadow DCs) + Bosses (1 shape each instead of 60-94k tris).
	TArray<FTransform> BoxTfs;
	TArray<FTransform> CylTfs;

	for (TActorIterator<ABuggyPawn> CarIt(WorldPtr); CarIt; ++CarIt)
	{
		const ABuggyPawn* CarPtr = *CarIt;
		if (!IsValid(CarPtr)) continue;
		const float CarScale = FMath::Max(CarPtr->GetSize(), 0.25f);
		const FQuat CarQ = CarPtr->GetActorQuat();
		const FVector CarPos = CarPtr->GetActorLocation();
		// Two-part dune-buggy silhouette (lower hull + upper rollcage/cabin) in a single ISM draw call.
		BoxTfs.Emplace(CarQ, CarPos + CarQ.RotateVector(FVector(0.0, 0.0, 48.0 * CarScale)), FVector(3.8 * CarScale, 2.35 * CarScale, 0.78 * CarScale));
		BoxTfs.Emplace(CarQ, CarPos + CarQ.RotateVector(FVector(-25.0 * CarScale, 0.0, 118.0 * CarScale)), FVector(2.05 * CarScale, 1.55 * CarScale, 0.76 * CarScale));
	}

	for (TActorIterator<ACrowd> CrowdIt(WorldPtr); CrowdIt; ++CrowdIt)
	{
		const ACrowd* CrowdPtr = *CrowdIt;
		if (!IsValid(CrowdPtr)) continue;
		static const FName N_SurfVan("SurfVan"), N_SurferKing("SurferKing");
		for (const int32 BossIdx : CrowdPtr->BossIndices())
		{
			if (!CrowdPtr->Surfers.IsValidIndex(BossIdx)) continue;
			const FSurfer& Unit = CrowdPtr->Surfers[BossIdx];
			if (Unit.bDead || !Unit.Info || !Unit.Info->bBoss) continue;
			const FQuat UnitQ(FRotator(0.f, Unit.Yaw, 0.f));
			const float UnitScale = FMath::Max(Unit.Size, 0.5f);
			if (Unit.Info->Name == N_SurfVan)
			{
				BoxTfs.Emplace(UnitQ, Unit.Pos + FVector(0.0, 0.0, 260.0 * UnitScale), FVector(9.2 * UnitScale, 4.4 * UnitScale, 4.8 * UnitScale));
			}
			else
			{
				const double Rad = Unit.Info->Name == N_SurferKing ? 5.6 : 4.2;
				const double Tall = Unit.Info->Name == N_SurferKing ? 11.5 : 8.5;
				CylTfs.Emplace(UnitQ, Unit.Pos + FVector(0.0, 0.0, Tall * 50.0 * UnitScale), FVector(Rad * UnitScale, Rad * UnitScale, Tall * UnitScale));
			}
		}
	}

	const auto SyncMovablePool = [](UInstancedStaticMeshComponent* PoolComp, const TArray<FTransform>& Tfs)
	{
		if (!IsValid(PoolComp)) return;
		if (Tfs.IsEmpty())
		{
			if (PoolComp->GetInstanceCount() > 0) PoolComp->ClearInstances();
			return;
		}
		if (PoolComp->GetInstanceCount() != Tfs.Num())
		{
			PoolComp->ClearInstances();
			PoolComp->AddInstances(Tfs, false, true);
		}
		else
		{
			PoolComp->BatchUpdateInstancesTransforms(0, Tfs, true, false, true);
		}
	};
	SyncMovablePool(MovableBoxProxy, BoxTfs);
	SyncMovablePool(MovableCylinderProxy, CylTfs);
}

void USunShadowsSubsystem::ApplyNow(bool bInvalidateCache)
{
	if (UDirectionalLightComponent* SunComp = FindSunComponent())
	{
		ApplySunLightSettings(SunComp, bInvalidateCache);
	}
	else
	{
		const FSunShadowMapProfile FallbackProf = FSunShadows::ProfileFor(GetWorld(), 45.f);
		SunShadowsLocal::ApplyGlobalCVarsForProfile(FallbackProf);
	}
	SyncComponentTags(true);
	UpdateProxyPools(true);
	bAppliedKeepState = FSunShadows::Keeps();
	bAppliedProxyState = FSunShadows::bBigProxies;
}

void USunShadowsSubsystem::Tick(float DeltaTime)
{
	UWorld* WorldPtr = GetWorld();
	if (!WorldPtr) return;
	if (FPhoneSleep::IsWorldCovered(WorldPtr)) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) DeltaTime = FPhonePace::StepDt();

	// A level without a sun is looked through again once a second, not in every frame: applying goes over everything that casts a shadow.
	if (SunLookWait > 0.f) SunLookWait -= DeltaTime;
	const bool bLooksForSun = FSunShadows::Keeps() && !CachedSun.IsValid() && SunLookWait <= 0.f;
	if (bAppliedKeepState != FSunShadows::Keeps() || bAppliedProxyState != FSunShadows::bBigProxies || bLooksForSun)
	{
		SunLookWait = 1.f;
		ApplyNow(true);
	}

	if (!FSunShadows::Keeps() && !FSunShadows::bBigProxies) return;

	// 1. Track large camera teleports (e.g. Moon edge wrap-around > 25 m).
	// Note: Never call MarkRenderStateDirty() under CSMShadowDepthReuse — destroying CSMDepthReuseData causes a 1..5-frame
	// shadow blink until each cascade's modulo stagger frame arrives. DepthReuse refreshes automatically within 0..2 frames,
	// and CSMCaching automatically invalidates when OverlappedAreaRatio drops on teleport.
	if (FSunShadows::Keeps())
	{
		if (const APlayerController* PC = WorldPtr->GetFirstPlayerController())
		{
			if (const APlayerCameraManager* CamMgr = PC->PlayerCameraManager)
			{
				LastCameraPos = CamMgr->GetCameraLocation();
				bHasLastCamera = true;
			}
		}
	}

	// Only static tower-count polling and static tag scans run at 5 Hz on phone; moving shadow proxies still update every frame.
	bool bCheckStatic = true;
	float StaticDt = DeltaTime;
	if (const float LightStep = FPhoneSleep::WeatherLightStep(); LightStep > 0.f && FullLooks <= 0)
	{
		SleepAccum += DeltaTime;
		if (SleepAccum < LightStep) bCheckStatic = false;
		else { StaticDt = SleepAccum; SleepAccum = 0.f; }
	}

	// 2. Detect tower build / sell / merge changes so far-shadow tags & static proxies refresh immediately.
	bool bTowersChanged = false;
	bool bTowerAddedOrMerged = false;
	if (bCheckStatic)
	{
		if (TActorIterator<ARoundGame> RoundIt(WorldPtr); RoundIt)
		{
			const int32 CurTowers = RoundIt->AllTowers().Num();
			int32 CurMerged = 0;
			for (const TObjectPtr<ATowerActor>& TowerPtr : RoundIt->AllTowers())
			{
				if (IsValid(TowerPtr) && TowerPtr->IsMergedTower()) ++CurMerged;
			}
			if (CurTowers != LastTowerCount || CurMerged != LastMergedCount)
			{
				bTowersChanged = (LastTowerCount != -1);
				bTowerAddedOrMerged = bTowersChanged && (CurTowers > LastTowerCount || CurMerged > LastMergedCount);
				LastTowerCount = CurTowers;
				LastMergedCount = CurMerged;
			}
		}
	}

	if (bTowersChanged)
	{
		SyncComponentTags(true);
		if (FSunShadows::bBigProxies) UpdateProxyPools(true);
		// Under CSMCaching, PreSceneUpdate auto-invalidates removed primitives but not newly added static towers.
		if (FSunShadows::Keeps() && bTowerAddedOrMerged && FSunShadows::Method == EKeptShadowMethod::CachedStatic)
		{
			InvalidateSunCache();
		}
	}
	else
	{
		// The map's own actors put up many of their parts right after OnWorldBeginPlay, a few only in the first picture. So the first pictures look at everything, and no shadow comes in later.
		if (bCheckStatic) SyncComponentTags(FullLooks > 0, StaticDt);
		if (FSunShadows::bBigProxies) UpdateProxyPools(false);
	}
	if (FullLooks > 0) --FullLooks;
}
