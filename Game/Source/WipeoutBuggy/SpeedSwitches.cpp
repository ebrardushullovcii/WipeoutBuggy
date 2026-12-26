#include "SpeedSwitches.h"
#include "Arsenal.h"
#include "Birds.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "CrowdFast.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "RHIStats.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FightBeat.h"
#include "Finds.h"
#include "FxField.h"
#include "FxStrips.h"
#include "GameFirst.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HeightCache.h"
#include "InstancePool.h"
#include "Leaves.h"
#include "LightShapes.h"
#include "MoveBoxes.h"
#include "LooseThings.h"
#include "MapActors.h"
#include "MergedArt.h"
#include "MapTrick.h"
#include "MaxAct.h"
#include "OnePaint.h"
#include "Materials/Material.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PooledMesh.h"
#include "PropArt.h"
#include "PuffField.h"
#include "RenderTimer.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "RoundScreens.h"
#include "Sea.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "ViewCull.h"
#include "SharedSettings.h"
#include "SignKit.h"
#include "SoundBoard.h"
#include "SolidPaint.h"
#include "SunShadows.h"
#include "TankActor.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"
#include "WeaponCalm.h"
#include "WeaponStage.h"
#include "Wildlife.h"

#if PLATFORM_WINDOWS
#include "RenderingThread.h"
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"

namespace SpeedParts
{
	// Change just the dedicated render thread. Windows gives UE's game, render and RHI threads the same priority.
	static void SetDrawFirst(float Value)
	{
		ENQUEUE_RENDER_COMMAND(WBSetDrawFirst)([bEnable = Value > 0.5f](FRHICommandListImmediate&)
		{
			if (!IsInActualRenderingThread() || IsInGameThread()) return;
			static thread_local int32 SavedDrawPriority = THREAD_PRIORITY_ERROR_RETURN;
			const HANDLE DrawThread = ::GetCurrentThread();
			const int32 BeforeDrawPriority = ::GetThreadPriority(DrawThread);
			if (BeforeDrawPriority == THREAD_PRIORITY_ERROR_RETURN || BeforeDrawPriority == THREAD_PRIORITY_IDLE) return;
			if (bEnable && (SavedDrawPriority != THREAD_PRIORITY_ERROR_RETURN || BeforeDrawPriority >= THREAD_PRIORITY_HIGHEST)) return;
			if (!bEnable && SavedDrawPriority == THREAD_PRIORITY_ERROR_RETURN) return;
			const int32 WantedDrawPriority = bEnable ? BeforeDrawPriority + 1 : SavedDrawPriority;
			if (!::SetThreadPriority(DrawThread, WantedDrawPriority))
			{
				UE_LOG(LogTemp, Warning, TEXT("DrawFirst: could not change render thread priority (%u)"), uint32(::GetLastError()));
				return;
			}
			SavedDrawPriority = bEnable ? BeforeDrawPriority : THREAD_PRIORITY_ERROR_RETURN;
			UE_LOG(LogTemp, Display, TEXT("DrawFirst: render thread priority %d -> %d"), BeforeDrawPriority, ::GetThreadPriority(DrawThread));
		});
	}
}
#include "Windows/HideWindowsPlatformTypes.h"
#endif

namespace SpeedParts
{
	enum EVisualGroup : int32
	{
		VG_Crowd = 0,
		VG_Towers,
		VG_MergedTowers,
		VG_TowerBase,
		VG_Weapons,
		VG_Puffs,
		VG_Strips,
		VG_FxField,
		VG_Water,
		VG_SmallPlants,
		VG_Trees,
		VG_Sky,
		VG_Animals,
		VG_LooseProps,
		VG_Houses,
		VG_Terrain,
		VG_Tank,
		VG_Buggy,
		VG_Num
	};

	static bool bGone[VG_Num] = {};
	static int32 CeilingLevel = 0;
	static bool bCeilingShadowOff = false;
	static TArray<TWeakObjectPtr<UInstancedStaticMeshComponent>> UnregEmptyComps;
	/** Surfers cast shadows up to this LOD (0 = never, 1 = LOD0 <=12m, 2 = <=30m, 3 = all). Driven by scalability or F1. */
	static int32 CrowdShadowLod = 3;
	static int32 CrowdShadowLodSeen = 3;
	static FAutoConsoleVariableRef CVarCrowdShadowLod(TEXT("wb.CrowdShadowLod"), CrowdShadowLod, TEXT("Surfer LOD cutoff for shadow casting (0=none, 1=12m, 2=30m, 3=60m)."), ECVF_Scalability);
	static FAutoConsoleVariableRef CVarCrowdLodScale(TEXT("wb.CrowdLodScale"), FSpeedSwitches::CrowdNear, TEXT("Surfer LOD distance scale."), ECVF_Scalability);
	static FAutoConsoleVariableRef CVarMergedLodScale(TEXT("wb.MergedLodScale"), FSpeedSwitches::MergedNear, TEXT("Merged tower LOD distance scale."), ECVF_Scalability);
	static bool bTowerShadowsOff = false;
	static bool bSurferWpoOff = false;
	static bool bDisableWorldPhysics = false;
	static bool bCullBehindShadows = false;
	static bool bCullFarMeshes = false;
	static bool bDisableHiddenShadows = false;

	static bool bDirtyScan = false;
	static float ScanCooldown = 0.f;

	// ---- Smart occlusion rule (adaptive per tower count, draw calls, and GPU backlog)
	static const TCHAR* const SmartOccAllVars =
		TEXT("r.AllowOcclusionQueries|r.NeverOcclusionTestDistance|r.DownsampledOcclusionQueries|r.InstanceCulling.OcclusionCull|r.GTSyncType");
	static int32 SmartOccMode = 0;       // 0 = Off, 1 = NearSkip (NeverOccDist + half-depth), 2 = Adaptive (OccOff+GTSync1 on towers, NearSkip on weapons/GPU backlog)
	static int32 SmartOccState = -1;     // -1 = inactive, 0 = near-skip 150m, 1 = near-skip 250m, 2 = occ-off + GPU inst cull + GTSync1
	static float SmartOccCooldown = 0.f;
	static float SmartOccGpuMs = 0.f;
	static float SmartOccCpuMs = 0.f;
	static float SmartOccDc = 0.f;
	static bool bSmartOccSeeded = false;
	static TWeakObjectPtr<ARoundGame> SmartOccRound;

	/** Remembers original state on every component we touch so ResetAll restores exact baseline. */
	struct FTouchedComp
	{
		bool bChangedShadow = false, bOrigShadow = false;
		bool bChangedHidden = false;
		bool bChangedWpo = false, bOrigWpo = true;
		bool bChangedPhysics = false, bOrigPhysics = false;
		bool bChangedDrawDist = false;
		float OrigDrawDist = 0.f;
	};
	static TMap<TWeakObjectPtr<UStaticMeshComponent>, FTouchedComp> TouchedComps;

	struct FTouchedSkyLight
	{
		bool bOrigVisible = true;
	};
	static TMap<TWeakObjectPtr<USkyLightComponent>, FTouchedSkyLight> TouchedSkyLights;
	static TMap<TWeakObjectPtr<USkeletalMeshComponent>, bool> TouchedSkelComps;
	static TWeakObjectPtr<UInstancedStaticMeshComponent> StandInWaterComp;
	static TWeakObjectPtr<UInstancedStaticMeshComponent> StandInTowerComp;
	static TWeakObjectPtr<UInstancedStaticMeshComponent> StandInHeroComp;

	static bool IsTreeMesh(const FString& MeshName)
	{
		return MeshName.Contains(TEXT("Palm")) || MeshName.Contains(TEXT("Citrus")) || MeshName.Contains(TEXT("Birch"))
			|| MeshName.Contains(TEXT("Fir")) || MeshName.Contains(TEXT("Maple")) || MeshName.Contains(TEXT("Saguaro"))
			|| MeshName.Contains(TEXT("Tree")) || MeshName.Contains(TEXT("Pine")) || MeshName.Contains(TEXT("Oak"));
	}

	static bool IsSmallPlantMesh(const FString& MeshName)
	{
		return MeshName.StartsWith(TEXT("Tuft")) || MeshName.StartsWith(TEXT("Reed")) || MeshName.StartsWith(TEXT("Fern"))
			|| MeshName.StartsWith(TEXT("Moss")) || MeshName.StartsWith(TEXT("Goldgrass")) || MeshName.StartsWith(TEXT("Marigold"))
			|| MeshName.StartsWith(TEXT("Dune")) || MeshName.StartsWith(TEXT("Oats")) || MeshName.StartsWith(TEXT("Poppy"))
			|| MeshName.StartsWith(TEXT("Lake_weed")) || MeshName.StartsWith(TEXT("Corn")) || MeshName.StartsWith(TEXT("Bush"))
			|| MeshName.StartsWith(TEXT("Agave")) || MeshName.StartsWith(TEXT("Heliconia")) || MeshName.StartsWith(TEXT("Myrtle"))
			|| MeshName.Contains(TEXT("Mussel"));
	}

	static bool IsHouseMesh(const UStaticMeshComponent& Comp, const FString& MeshName)
	{
		if (Comp.ComponentHasTag(TEXT("Fades"))) return true;
		return MeshName.Contains(TEXT("House")) || MeshName.Contains(TEXT("Shack")) || MeshName.Contains(TEXT("Cabin"))
			|| MeshName.Contains(TEXT("Building")) || MeshName.Contains(TEXT("Roof")) || MeshName.Contains(TEXT("Barn"))
			|| MeshName.Contains(TEXT("Hangar")) || MeshName.Contains(TEXT("Terminal")) || MeshName.Contains(TEXT("Garage"))
			|| MeshName.Contains(TEXT("Dock")) || MeshName.Contains(TEXT("Pier")) || MeshName.Contains(TEXT("Tower_"))
			|| MeshName.Contains(TEXT("Lighthouse_Map")) || MeshName.Contains(TEXT("Shop")) || MeshName.Contains(TEXT("Cafe"));
	}

	static bool IsTerrainMesh(const FString& MeshName)
	{
		return MeshName.Contains(TEXT("Ground")) || MeshName.Contains(TEXT("Terrain")) || MeshName.Contains(TEXT("Island"))
			|| MeshName.Contains(TEXT("Canyon")) || MeshName.Contains(TEXT("Basin")) || MeshName.Contains(TEXT("Floor"))
			|| MeshName.Contains(TEXT("Cliff")) || MeshName.Contains(TEXT("Road")) || MeshName.Contains(TEXT("Sand"))
			|| MeshName.Contains(TEXT("Dam_Wall")) || MeshName.Contains(TEXT("DamWall"));
	}

	static int32 ClassifyComponent(const UStaticMeshComponent& Comp, const FString& MeshPath, const FString& MeshName)
	{
		if (&Comp == StandInWaterComp.Get() || &Comp == StandInTowerComp.Get() || &Comp == StandInHeroComp.Get()) return INDEX_NONE;
		const AActor* OwnerActor = Comp.GetOwner();
		if (MeshName.StartsWith(TEXT("TowerBase_"))) return VG_TowerBase;
		if (Comp.IsA<UPuffField>()) return VG_Puffs;
		if (OwnerActor)
		{
			if (OwnerActor->IsA<AFxStrips>()) return VG_Strips;
			if (OwnerActor->IsA<AFxField>()) return VG_FxField;
			if (OwnerActor->IsA<ATankActor>()) return VG_Tank;
			if (OwnerActor->IsA<ABuggyPawn>()) return VG_Buggy;
			if (OwnerActor->IsA<ATowerActor>()) return MeshPath.StartsWith(TEXT("/Game/Art/Merged/")) ? VG_MergedTowers : VG_Towers;
			if (OwnerActor->IsA<ASea>()) return VG_Water;
			if (OwnerActor->IsA<ABirds>() || OwnerActor->IsA<AWildlife>()) return VG_Animals;
			if (OwnerActor->IsA<ALeaves>()) return VG_SmallPlants;
		}
		if (MeshPath.StartsWith(TEXT("/Game/Art/Effects/"))) return VG_Strips;
		if (MeshPath.StartsWith(TEXT("/Game/Art/Crowd/"))) return VG_Crowd;
		if (MeshPath.StartsWith(TEXT("/Game/Art/Merged/"))) return VG_MergedTowers;
		if (MeshPath.StartsWith(TEXT("/Game/Art/Towers/"))) return VG_Towers;
		if (MeshPath.StartsWith(TEXT("/Game/Art/Props/")) || MeshPath.StartsWith(TEXT("/Game/Art/Items/"))) return VG_Weapons;
		if (MeshPath.StartsWith(TEXT("/Game/Art/Pieces/"))) return VG_LooseProps;
		if (MeshName.Contains(TEXT("SkySphere")) || MeshPath.Contains(TEXT("SM_SkySphere"))) return VG_Sky;

		const UMaterialInterface* MatIface = Comp.GetMaterial(0);
		const UMaterial* BaseMat = MatIface ? MatIface->GetMaterial() : nullptr;
		if (BaseMat)
		{
			const FString MatName = BaseMat->GetName();
			if (MatName.Contains(TEXT("M_Sky"))) return VG_Sky;
			if (BaseMat->GetShadingModels().HasShadingModel(MSM_SingleLayerWater) || MatName.Contains(TEXT("M_Sea")) || MatName.Contains(TEXT("Falls")) || MatName.Contains(TEXT("Pool"))) return VG_Water;
			if (MatName == TEXT("M_Plant_Tree")) return VG_Trees;
			if (MatName.StartsWith(TEXT("M_Plant"))) return IsTreeMesh(MeshName) ? VG_Trees : VG_SmallPlants;
		}
		if (IsSmallPlantMesh(MeshName)) return VG_SmallPlants;
		if (IsTreeMesh(MeshName) && OwnerActor && OwnerActor->IsA<AArtInstances>()) return VG_Trees;

		if (Comp.IsSimulatingPhysics()) return VG_LooseProps;
		if (OwnerActor && OwnerActor->IsA<AArtInstances>()) return VG_LooseProps;
		if (IsHouseMesh(Comp, MeshName)) return VG_Houses;
		if (IsTerrainMesh(MeshName)) return VG_Terrain;
		if (MeshPath.StartsWith(TEXT("/Game/Art/Map")) || MeshPath.StartsWith(TEXT("/Game/Art/Maps/"))) return VG_LooseProps;
		return INDEX_NONE;
	}

	static void UpdateStandInProxies(UWorld* World)
	{
		if (!World) return;
		const auto MakeProxyIsmc = [](AActor* Owner, const TCHAR* MeshPath, bool bShadow) -> UInstancedStaticMeshComponent*
		{
			UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(MeshPath).TryLoad());
			if (!Owner || !Mesh) return nullptr;
			UMaterialInterface* DropMat = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Drop.M_Drop")).TryLoad());
			UInstancedStaticMeshComponent* C = FInstancePool::Make(Owner, Mesh, 3, bShadow, false, 16, DropMat);
			C->bReceivesDecals = false;
			return C;
		};

		// 1. Simple opaque painted water sheet stand-in (skips SingleLayerWater depth prepass + refraction + SSR)
		if (FSpeedLab::bStandInSimpleWater)
		{
			if (ASea* Sea = ASea::Get(World))
			{
				if (!StandInWaterComp.IsValid() || StandInWaterComp->GetWorld() != World)
					StandInWaterComp = MakeProxyIsmc(Sea, TEXT("/Engine/BasicShapes/Plane.Plane"), false);
				if (UInstancedStaticMeshComponent* C = StandInWaterComp.Get())
				{
					if (C->GetInstanceCount() != 1)
					{
						const FVector Mid = 0.5 * (Sea->AreaMin + Sea->AreaMax);
						const FVector Size = Sea->AreaMax - Sea->AreaMin;
						const FTransform Tf(FQuat::Identity, FVector(Mid.X, Mid.Y, Sea->GetActorLocation().Z), FVector(FMath::Max(Size.X / 100.0, 200.0), FMath::Max(Size.Y / 100.0, 200.0), 1.0));
						C->ClearInstances();
						C->AddInstance(Tf, true);
						C->SetCustomData(0, { 0.08f, 0.44f, 0.62f }, true);
					}
					if (!C->IsVisible()) C->SetVisibility(true, false);
				}
			}
		}
		else if (UInstancedStaticMeshComponent* C = StandInWaterComp.Get())
		{
			if (C->GetInstanceCount() > 0) C->ClearInstances();
			if (C->IsVisible()) C->SetVisibility(false, false);
		}

		// 2. Joined 1-piece-per-tower stand-in (1 draw call for all standing towers, zero per-frame rebuilds)
		if (FSpeedLab::bStandInTowerJoined)
		{
			ARoundGame* Round = nullptr;
			if (TActorIterator<ARoundGame> It(World); It) Round = *It;
			if (Round)
			{
				if (!StandInTowerComp.IsValid() || StandInTowerComp->GetWorld() != World)
					StandInTowerComp = MakeProxyIsmc(Round, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), true);
				if (UInstancedStaticMeshComponent* C = StandInTowerComp.Get())
				{
					int32 ValidTowers = 0;
					for (ATowerActor* T : Round->AllTowers()) if (IsValid(T)) ++ValidTowers;
					if (C->GetInstanceCount() != ValidTowers)
					{
						C->ClearInstances();
						TArray<float> Colors;
						for (ATowerActor* T : Round->AllTowers())
						{
							if (!IsValid(T)) continue;
							const bool bMerged = T->IsMergedTower();
							const float Rad = bMerged ? 5.2f : 3.2f;
							const float Tall = bMerged ? 9.5f : 6.5f;
							const FTransform Tf(T->GetActorQuat(), T->GetActorLocation() + FVector(0.0, 0.0, Tall * 50.0), FVector(Rad, Rad, Tall));
							C->AddInstance(Tf, true);
							const uint32 H = GetTypeHash(T->Info ? T->Info->Name : FName("Tower"));
							Colors.Add(0.25f + 0.65f * ((H & 0xFF) / 255.f));
							Colors.Add(0.25f + 0.65f * (((H >> 8) & 0xFF) / 255.f));
							Colors.Add(0.25f + 0.65f * (((H >> 16) & 0xFF) / 255.f));
						}
						if (C->GetInstanceCount() > 0) C->SetCustomData(0, C->GetInstanceCount() - 1, Colors, true);
					}
					if (!C->IsVisible()) C->SetVisibility(true, false);
				}
			}
		}
		else if (UInstancedStaticMeshComponent* C = StandInTowerComp.Get())
		{
			if (C->GetInstanceCount() > 0) C->ClearInstances();
			if (C->IsVisible()) C->SetVisibility(false, false);
		}

		// 3. Simple 1-material proxy stand-in for Hero Buggy (68 mats -> 1) + Water Tank (73 comps / 99 mats -> 1)
		if (FSpeedLab::bStandInSimpleBuggyTank)
		{
			AActor* Host = nullptr;
			if (TActorIterator<ARoundGame> It(World); It) Host = *It;
			if (!Host) if (TActorIterator<ABuggyPawn> It(World); It) Host = *It;
			if (Host)
			{
				if (!StandInHeroComp.IsValid() || StandInHeroComp->GetWorld() != World)
					StandInHeroComp = MakeProxyIsmc(Host, TEXT("/Engine/BasicShapes/Cube.Cube"), true);
				if (UInstancedStaticMeshComponent* C = StandInHeroComp.Get())
				{
					TArray<FTransform> HeroTfs;
					TArray<float> Colors;
					for (TActorIterator<ABuggyPawn> It(World); It; ++It)
					{
						HeroTfs.Emplace(It->GetActorQuat(), It->GetActorLocation() + FVector(0.0, 0.0, 20.0), FVector(3.8f, 2.2f, 1.35f));
						Colors.Append({ 0.92f, 0.42f, 0.08f });
					}
					for (TActorIterator<ATankActor> It(World); It; ++It)
					{
						HeroTfs.Emplace(It->GetActorQuat(), It->GetActorLocation() + FVector(0.0, 0.0, 950.0), FVector(12.f, 12.f, 18.f));
						Colors.Append({ 0.18f, 0.68f, 0.88f });
					}
					if (C->GetInstanceCount() != HeroTfs.Num())
					{
						C->ClearInstances();
						for (const FTransform& Tf : HeroTfs) C->AddInstance(Tf, true);
						if (HeroTfs.Num() > 0) C->SetCustomData(0, HeroTfs.Num() - 1, Colors, true);
					}
					else if (HeroTfs.Num() > 0)
					{
						C->BatchUpdateInstancesTransforms(0, HeroTfs, true, false, true);
					}
					if (!C->IsVisible()) C->SetVisibility(true, false);
				}
			}
		}
		else if (UInstancedStaticMeshComponent* C = StandInHeroComp.Get())
		{
			if (C->GetInstanceCount() > 0) C->ClearInstances();
			if (C->IsVisible()) C->SetVisibility(false, false);
		}
	}

	static void ApplyWorldScan(UWorld* World)
	{
		FVector CamEye = FVector::ZeroVector;
		FVector CamFwd = FVector::ForwardVector;
		bool bHasCam = false;
		if (const APlayerController* PC = World->GetFirstPlayerController())
		{
			if (const APlayerCameraManager* CamMgr = PC->PlayerCameraManager)
			{
				CamEye = CamMgr->GetCameraLocation();
				CamFwd = CamMgr->GetCameraRotation().Vector();
				bHasCam = true;
			}
		}

		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			UStaticMeshComponent* Comp = *It;
			if (Comp->GetWorld() != World || !Comp->IsRegistered() || !Comp->GetStaticMesh()) continue;
			const FString MeshPath = Comp->GetStaticMesh()->GetPathName();
			const FString MeshName = Comp->GetStaticMesh()->GetName();
			const int32 Grp = ClassifyComponent(*Comp, MeshPath, MeshName);

			bool bWantShadowOff = false;
			if (Grp == VG_Crowd && CrowdShadowLod < 3)
			{
				const int32 PathLen = MeshPath.Len();
				if (CrowdShadowLod == 0) bWantShadowOff = true;
				else if (PathLen > 2 && MeshPath[PathLen - 2] == TEXT('_') && (MeshPath[PathLen - 1] - TEXT('0')) >= CrowdShadowLod) bWantShadowOff = true;
			}
			else if ((Grp == VG_Towers || Grp == VG_MergedTowers) && bTowerShadowsOff) bWantShadowOff = true;

			if (bDisableHiddenShadows && (Comp->bHiddenInGame || !Comp->IsVisible()) && Comp->CastShadow)
			{
				bWantShadowOff = true;
			}
			if (bCullBehindShadows && bHasCam && Grp != VG_Terrain && Grp != VG_Sky && Grp != VG_Water && !Comp->IsA<UInstancedStaticMeshComponent>())
			{
				const FBoxSphereBounds Bnd = Comp->Bounds;
				if (!FSpeedLab::IsInFrontOfCamera(CamEye, CamFwd, Bnd.Origin, float(Bnd.SphereRadius) + 400.f, 0.20f))
				{
					bWantShadowOff = true;
				}
			}

			const bool bWantHide = (Grp != INDEX_NONE && bGone[Grp])
				|| (CeilingLevel > 0 && CeilingLevel < 4 && Grp == INDEX_NONE)
				|| (FSpeedLab::bStandInSimpleWater && Grp == VG_Water)
				|| (FSpeedLab::bStandInTowerJoined && (Grp == VG_Towers || Grp == VG_MergedTowers || Grp == VG_TowerBase))
				|| (FSpeedLab::bStandInSimpleBuggyTank && (Grp == VG_Buggy || Grp == VG_Tank));
			const bool bWantWpoOff = (Grp == VG_Crowd && bSurferWpoOff);
			const bool bWantPhysOff = (bDisableWorldPhysics && Grp == VG_LooseProps && !Comp->IsA<UInstancedStaticMeshComponent>());
			const bool bWantFarCull = (bCullFarMeshes && (Grp == VG_LooseProps || Grp == VG_SmallPlants || Grp == VG_Trees || Grp == VG_Houses || Grp == VG_Towers || Grp == VG_MergedTowers) && !Comp->IsA<UInstancedStaticMeshComponent>());

			FTouchedComp* Saved = TouchedComps.Find(Comp);
			if (!Saved && !bWantShadowOff && !bWantHide && !bWantWpoOff && !bWantPhysOff && !bWantFarCull) continue;
			if (!Saved) Saved = &TouchedComps.Add(Comp);

			if (bWantShadowOff && !Saved->bChangedShadow)
			{
				Saved->bChangedShadow = true;
				Saved->bOrigShadow = Comp->CastShadow != 0;
				Comp->SetCastShadow(false);
			}
			else if (!bWantShadowOff && Saved->bChangedShadow)
			{
				Saved->bChangedShadow = false;
				Comp->SetCastShadow(Saved->bOrigShadow);
			}

			if (bWantHide && !Saved->bChangedHidden && !Comp->bHiddenInGame)
			{
				Saved->bChangedHidden = true;
				Comp->SetHiddenInGame(true);
			}
			else if (!bWantHide && Saved->bChangedHidden)
			{
				Saved->bChangedHidden = false;
				Comp->SetHiddenInGame(false);
			}

			if (bWantWpoOff && !Saved->bChangedWpo)
			{
				Saved->bChangedWpo = true;
				Saved->bOrigWpo = Comp->bEvaluateWorldPositionOffset != 0;
				Comp->SetEvaluateWorldPositionOffset(false);
			}
			else if (!bWantWpoOff && Saved->bChangedWpo)
			{
				Saved->bChangedWpo = false;
				Comp->SetEvaluateWorldPositionOffset(Saved->bOrigWpo);
			}

			if (bWantPhysOff && !Saved->bChangedPhysics && Comp->IsSimulatingPhysics())
			{
				Saved->bChangedPhysics = true;
				Saved->bOrigPhysics = true;
				Comp->SetSimulatePhysics(false);
			}
			else if (!bWantPhysOff && Saved->bChangedPhysics)
			{
				Saved->bChangedPhysics = false;
				Comp->SetSimulatePhysics(Saved->bOrigPhysics);
			}

			if (bWantFarCull && !Saved->bChangedDrawDist)
			{
				Saved->bChangedDrawDist = true;
				Saved->OrigDrawDist = Comp->CachedMaxDrawDistance;
				Comp->SetCachedMaxDrawDistance(FSpeedLab::FarCutoffCm);
			}
			else if (!bWantFarCull && Saved->bChangedDrawDist)
			{
				Saved->bChangedDrawDist = false;
				Comp->SetCachedMaxDrawDistance(Saved->OrigDrawDist);
			}
		}

		// SkyLight toggle when Sky is turned off
		for (TObjectIterator<USkyLightComponent> It; It; ++It)
		{
			USkyLightComponent* Light = *It;
			if (Light->GetWorld() != World || !Light->IsRegistered()) continue;
			FTouchedSkyLight* SavedLight = TouchedSkyLights.Find(Light);
			if (bGone[VG_Sky] && !SavedLight)
			{
				FTouchedSkyLight Entry;
				Entry.bOrigVisible = Light->IsVisible();
				TouchedSkyLights.Add(Light, Entry);
				Light->SetVisibility(false);
			}
			else if (!bGone[VG_Sky] && SavedLight)
			{
				Light->SetVisibility(SavedLight->bOrigVisible);
				TouchedSkyLights.Remove(Light);
			}
		}

		// Driver skeletal mesh toggle (bNoDriver or StandInSimpleBuggyTank)
		const bool bHideDriver = FSpeedLab::bNoDriver || FSpeedLab::bStandInSimpleBuggyTank;
		for (TObjectIterator<USkeletalMeshComponent> It; It; ++It)
		{
			USkeletalMeshComponent* Skel = *It;
			if (Skel->GetWorld() != World || !Skel->IsRegistered()) continue;
			if (!Skel->GetOwner() || !Skel->GetOwner()->IsA<ABuggyPawn>()) continue;
			bool* SavedTick = TouchedSkelComps.Find(Skel);
			if (bHideDriver && !SavedTick)
			{
				TouchedSkelComps.Add(Skel, Skel->IsComponentTickEnabled());
				Skel->SetHiddenInGame(true);
				Skel->SetComponentTickEnabled(false);
			}
			else if (!bHideDriver && SavedTick)
			{
				Skel->SetHiddenInGame(false);
				Skel->SetComponentTickEnabled(*SavedTick);
				TouchedSkelComps.Remove(Skel);
			}
		}
		for (auto It = TouchedSkelComps.CreateIterator(); It; ++It)
		{
			if (!It.Key().IsValid()) It.RemoveCurrent();
		}

		UpdateStandInProxies(World);

		for (auto It = TouchedComps.CreateIterator(); It; ++It)
		{
			const FTouchedComp& Entry = It.Value();
			if (!It.Key().IsValid() || (!Entry.bChangedShadow && !Entry.bChangedHidden && !Entry.bChangedWpo && !Entry.bChangedPhysics && !Entry.bChangedDrawDist))
			{
				It.RemoveCurrent();
			}
		}
		for (auto It = TouchedSkyLights.CreateIterator(); It; ++It)
		{
			if (!It.Key().IsValid()) It.RemoveCurrent();
		}
	}

	static void ApplyConsoleVars(const TCHAR* VarsStr, float ChoiceVal, bool bRestore)
	{
		if (!VarsStr || !*VarsStr) return;
		TArray<FString> Entries;
		FString(VarsStr).ParseIntoArray(Entries, TEXT("|"));
		// The settings belong to FSharedSettings, because Fast mode, sun shadows and soft spots want some of the same ones.
		const FSharedSettings::FHold Hold;
		for (const FString& Entry : Entries)
		{
			FString VarName = Entry, FixedVal;
			const bool bHasFixed = Entry.Split(TEXT("="), &VarName, &FixedVal);
			if (bRestore) FSharedSettings::Drop(FSharedSettings::EOwner::SpeedSwitches, *VarName);
			else FSharedSettings::Want(FSharedSettings::EOwner::SpeedSwitches, *VarName, bHasFixed ? FixedVal : FString::SanitizeFloat(ChoiceVal, 0));
		}
	}

	static void ApplySmartOccState(int32 NewState)
	{
		if (NewState == SmartOccState) return;
		SmartOccState = NewState;
		if (NewState < 0)
		{
			ApplyConsoleVars(SmartOccAllVars, 0.f, true);
			return;
		}
		if (NewState == 0)
		{
			ApplyConsoleVars(TEXT("r.AllowOcclusionQueries=1|r.NeverOcclusionTestDistance=15000|r.DownsampledOcclusionQueries=1|r.InstanceCulling.OcclusionCull=0|r.GTSyncType=0"), 1.f, false);
		}
		else if (NewState == 1)
		{
			ApplyConsoleVars(TEXT("r.AllowOcclusionQueries=1|r.NeverOcclusionTestDistance=25000|r.DownsampledOcclusionQueries=1|r.InstanceCulling.OcclusionCull=0|r.GTSyncType=0"), 1.f, false);
		}
		else
		{
			ApplyConsoleVars(TEXT("r.AllowOcclusionQueries=0|r.NeverOcclusionTestDistance=0|r.DownsampledOcclusionQueries=0|r.InstanceCulling.OcclusionCull=1|r.GTSyncType=1"), 1.f, false);
		}
	}

	static void TickSmartOcc(UWorld* World, float Dt)
	{
		if (SmartOccMode <= 0)
		{
			if (SmartOccState >= 0) ApplySmartOccState(-1);
			return;
		}
		const float GpuMs = float(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
		const float CpuMs = float(FMath::Max(FPlatformTime::ToMilliseconds(GGameThreadTime), FPlatformTime::ToMilliseconds(GRenderThreadTime)));
		const float Dc = float(GNumDrawCallsRHI[0]);
		if (!bSmartOccSeeded)
		{
			SmartOccGpuMs = GpuMs;
			SmartOccCpuMs = CpuMs;
			SmartOccDc = Dc;
			bSmartOccSeeded = true;
		}
		else
		{
			SmartOccGpuMs = FMath::Lerp(SmartOccGpuMs, GpuMs, 0.15f);
			SmartOccCpuMs = FMath::Lerp(SmartOccCpuMs, CpuMs, 0.15f);
			SmartOccDc = FMath::Lerp(SmartOccDc, Dc, 0.15f);
		}

		SmartOccCooldown -= Dt;
		if (SmartOccState >= 0 && SmartOccCooldown > 0.f) return;

		if (!SmartOccRound.IsValid() || SmartOccRound->GetWorld() != World)
		{
			SmartOccRound.Reset();
			if (TActorIterator<ARoundGame> It(World); It) SmartOccRound = *It;
		}
		const int32 TowerCount = SmartOccRound.IsValid() ? SmartOccRound->AllTowers().Num() : 0;

		int32 WantState = 0;
		if (SmartOccMode == 1)
		{
			WantState = (TowerCount >= 14) ? 1 : 0;
		}
		else
		{
			const bool bGpuBacklog = (SmartOccGpuMs > SmartOccCpuMs + 2.5f && SmartOccGpuMs > 10.5f);
			const bool bManyTowers = (SmartOccState == 2) ? (TowerCount >= 12 || SmartOccDc >= 700.f) : (TowerCount >= 14 || SmartOccDc >= 900.f);
			WantState = (!bGpuBacklog && bManyTowers) ? 2 : 0;
		}
		ApplySmartOccState(WantState);
		SmartOccCooldown = 1.0f;
	}

	// ---- Live F1 performance meter
	static bool bLiveMeter = false;
	static float LiveAccumTime = 0.f;
	static int32 LiveAccumFrames = 0;
	static double LiveFrameSum = 0.0, LiveGameSum = 0.0, LiveDrawSum = 0.0, LiveGpuSum = 0.0;
	static double BaseFrameMs = 0.0, BaseGameMs = 0.0, BaseDrawMs = 0.0, BaseGpuMs = 0.0;
	static bool bHasLiveBase = false;
	static FString LiveReadout = TEXT("measuring...");

	static void UpdateLiveMeter(UTunePanel& Panel, float Dt)
	{
		const float RealMs = float(FApp::GetDeltaTime() * 1000.0);
		LiveAccumTime += Dt;
		++LiveAccumFrames;
		LiveFrameSum += RealMs;
		LiveGameSum += FPlatformTime::ToMilliseconds(GGameThreadTime);
		LiveDrawSum += FPlatformTime::ToMilliseconds(GRenderThreadTime);
		LiveGpuSum += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
		if (LiveAccumTime < 0.5f || LiveAccumFrames <= 0) return;

		const double AvgF = LiveFrameSum / LiveAccumFrames;
		const double AvgG = LiveGameSum / LiveAccumFrames;
		const double AvgD = LiveDrawSum / LiveAccumFrames;
		const double AvgGpu = LiveGpuSum / LiveAccumFrames;
		const double Fps = AvgF > 0.01 ? 1000.0 / AvgF : 0.0;

		if (!bHasLiveBase)
		{
			BaseFrameMs = AvgF; BaseGameMs = AvgG; BaseDrawMs = AvgD; BaseGpuMs = AvgGpu;
			bHasLiveBase = true;
		}
		const double SavedF = BaseFrameMs - AvgF;
		LiveReadout = FString::Printf(TEXT("%.0f fps (%.1f ms | G %.1f D %.1f GPU %.1f | %+.2f ms vs base)"),
			Fps, AvgF, AvgG, AvgD, AvgGpu, -SavedF);
		if (bLiveMeter) Panel.Say(LiveReadout, 1.5f);

		LiveAccumTime = 0.f;
		LiveAccumFrames = 0;
		LiveFrameSum = LiveGameSum = LiveDrawSum = LiveGpuSum = 0.0;
	}
}

TArray<FSpeedSwitch>& FSpeedSwitches::All()
{
	using namespace SpeedParts;
	static TArray<FSpeedSwitch> List;
	if (List.Num()) return List;

	const auto AddVar = [](FName Key, const TCHAR* Cat, const TCHAR* Title, const TCHAR* Vars, TArray<FSpeedSwitch::FChoice> Choices, bool bCostMap = false, bool bPriceFlag = false, int32 CostChoice = 1)
	{
		FSpeedSwitch& Sw = List.AddDefaulted_GetRef();
		Sw.Key = Key; Sw.Category = Cat; Sw.Title = Title; Sw.Vars = Vars;
		Sw.bInCostMap = bCostMap; Sw.bPrice = bPriceFlag; Sw.CostMapChoice = CostChoice;
		Sw.Choices.Add({ TEXT("As set"), 0.f });
		Sw.Choices.Append(MoveTemp(Choices));
	};
	const auto AddOwn = [](FName Key, const TCHAR* Cat, const TCHAR* Title, TArray<FSpeedSwitch::FChoice> Choices, TFunction<void(float)> Fn, bool bCostMap = false, bool bPriceFlag = false, bool bOptFlag = false, int32 CostChoice = 1, bool bAllSigns = false)
	{
		FSpeedSwitch& Sw = List.AddDefaulted_GetRef();
		Sw.Key = Key; Sw.Category = Cat; Sw.Title = Title; Sw.Vars = TEXT("");
		Sw.Choices = MoveTemp(Choices);
		Sw.Apply = MoveTemp(Fn);
		Sw.bInCostMap = bCostMap; Sw.bPrice = bPriceFlag; Sw.bOptimization = bOptFlag;
		Sw.CostMapChoice = CostChoice; Sw.bNeedsAllSigns = bAllSigns;
	};
	const auto AddOpt = [&AddOwn](FName Key, const TCHAR* Title, TArray<FSpeedSwitch::FChoice> Choices, TFunction<void(float)> Fn)
	{
		AddOwn(Key, TEXT("Optimizations"), Title, MoveTemp(Choices), MoveTemp(Fn), true, false, true, 1, false);
	};
	const auto AddOff = [&AddOwn](FName Key, const TCHAR* Cat, const TCHAR* Title, TFunction<void(bool)> Fn, bool bCostMap = true, bool bAllSigns = false)
	{
		AddOwn(Key, Cat, Title, { { TEXT("On"), 0.f }, { TEXT("Off"), 1.f } },
			[Fn](float Val) { Fn(Val > 0.5f); }, bCostMap, true, false, 1, bAllSigns);
	};

	// ================================================================ 0. AGENT OPTIMIZATION SWITCHES (ON by default; choice 1 = OFF / before)
	static const TCHAR* const OldEpicEngineVars =
		TEXT("r.TSR.History.ScreenPercentage=200|r.TSR.History.UpdateQuality=3|r.TSR.RejectionAntiAliasingQuality=2")
		TEXT("|r.SceneColorFormat=4|r.SSR.Quality=3|r.SSR.HalfResSceneColor=0|r.AmbientOcclusionLevels=-1")
		TEXT("|r.TranslucencyLightingVolume.Dim=64|r.TranslucencyLightingVolume.Blur=1|r.VolumetricFog=1")
		TEXT("|r.AnisotropicMaterials=1|r.Streaming.FramesForFullUpdate=5");
	static const TCHAR* const OldVsmShadowVars =
		TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional=-1.5|r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving=-1.5")
		TEXT("|r.Shadow.Virtual.NonNanite.IncludeInCoarsePages=1|r.Shadow.Virtual.SMRT.RayCountDirectional=8")
		TEXT("|r.Shadow.Virtual.SMRT.SamplesPerRayDirectional=4|r.Shadow.RadiusThreshold=0.01");
	static const TCHAR* const OldOccBufVars = TEXT("r.NumBufferedOcclusionQueries=1|r.Occlusion.ResetHoldsBufferedFrames=0");

	const auto SetTowerGroupsNow = [](bool bOn)
	{
		FTowerArt::bEnabled = bOn;
		for (TObjectIterator<ATowerActor> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SetGrouped(bOn);
		}
	};
	const auto SetTowerSmallCullNow = [](bool bOn)
	{
		FTowerArt::bCullSmall = bOn;
		for (TObjectIterator<ARoundGame> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
			{
				if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RefreshCullDistances();
			}
		}
	};
	const auto SetWeaponShadowsNow = [](int32 Mode)
	{
		AArsenal::WeaponShadowMode = Mode;
		AFxField::bCastShadows = (Mode == 0);
		for (TObjectIterator<AArsenal> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncWeaponShadows();
		for (TObjectIterator<AFxField> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncShadows();
	};
	const auto SetCrowdExtraShadowsNow = [](bool bTrim)
	{
		ACrowd::bTrimExtraShadows = bTrim;
		for (TObjectIterator<ACrowd> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncExtraShadows();
	};
	const auto SetSceneryCullNow = [](bool bOn)
	{
		FViewCull::bSceneryCull = bOn;
		for (TObjectIterator<AArtInstances> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->ApplyCull();
	};
	const auto SetTankStaticNow = [](bool bOn)
	{
		ATankActor::bStaticSplit = bOn;
		for (TObjectIterator<ATankActor> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncMobility();
	};
	const auto SetBuggyCleanNow = [](bool bOn)
	{
		ABuggyPawn::bCleanBuggy = bOn;
		for (TObjectIterator<ABuggyPawn> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncCleanBuggy();
	};
	const auto SetHudCacheNow = [](float Hz)
	{
		SRoundScreens::HudCacheHz = Hz;
		for (TObjectIterator<ARoundController> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncHudCache();
	};
	const auto SetTowerHideEmptyNow = [](bool bOn)
	{
		FTowerArt::bHideEmpty = bOn;
		for (TObjectIterator<ARoundGame> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
			{
				if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RefreshEmptyVisibility();
			}
		}
	};
	const auto SetTowerStaticShadowNow = [](bool bOn)
	{
		FTowerArt::bStaticShadow = bOn;
		for (TObjectIterator<ARoundGame> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
			{
				if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RefreshStaticShadows();
			}
		}
	};
	const auto SetTowerBaseInstNow = [](bool bOn)
	{
		FTowerArt::bInstanceBases = bOn;
		for (TObjectIterator<ATowerActor> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncBaseVisual();
	};
	const auto SetCrowdActivePoolsNow = [](bool bOn)
	{
		ACrowd::bActivePools = bOn;
		for (TObjectIterator<ACrowd> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncActivePools();
	};
	const auto SetPropLazyVelNow = [](bool bOn)
	{
		FPropArt::bLazyVelocity = bOn;
		FPropArt::SyncAllLazyVelocity();
	};
	const auto SetMaxBandsInstNow = [](bool bOn)
	{
		FMax::bInstanceBands = bOn;
	};
	const auto SetTowerFxCleanNow = [](bool bOn)
	{
		FTowerArt::bCleanTowerFx = bOn;
		for (TObjectIterator<ARoundGame> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
			{
				if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RefreshCleanTowerFx();
			}
		}
	};
	const auto SetUnregEmptyGroupsNow = [](bool bOn)
	{
		FInstancePool::bUnregEmpty = bOn;
		if (bOn)
		{
			int32 UnregCount = 0;
			for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
			{
				UInstancedStaticMeshComponent* Comp = *It;
				if (!Comp || Comp->HasAnyFlags(RF_ClassDefaultObject) || !Comp->IsRegistered()) continue;
				if (!Comp->IsA<UPooledMeshComponent>() && !Comp->IsA<UPuffField>()) continue;
				UWorld* CompWorld = Comp->GetWorld();
				if (!CompWorld || !CompWorld->IsGameWorld() || CompWorld->bIsTearingDown) continue;
				const int32 NumInst = Comp->GetInstanceCount();
				bool bEmptyNow = (NumInst == 0) || !Comp->IsVisible();
				if (!bEmptyNow)
				{
					bool bAllHiddenZ = true;
					for (int32 InstIdx = 0; InstIdx < NumInst; ++InstIdx)
					{
						FTransform InstTf;
						if (Comp->GetInstanceTransform(InstIdx, InstTf, true) && InstTf.GetLocation().Z >= -50000.0)
						{
							bAllHiddenZ = false;
							break;
						}
					}
					bEmptyNow = bAllHiddenZ;
				}
				if (bEmptyNow)
				{
					Comp->UnregisterComponent();
					UnregEmptyComps.Add(Comp);
					++UnregCount;
				}
			}
			UE_LOG(LogTemp, Display, TEXT("UnregEmptyGroups ON: unregistered %d empty pooled ISMCs"), UnregCount);
		}
		else
		{
			int32 ReRegCount = 0;
			for (const TWeakObjectPtr<UInstancedStaticMeshComponent>& WeakComp : UnregEmptyComps)
			{
				if (UInstancedStaticMeshComponent* Comp = WeakComp.Get())
				{
					if (!Comp->IsRegistered() && Comp->GetOwner() && !Comp->GetOwner()->IsActorBeingDestroyed())
					{
						UWorld* CompWorld = Comp->GetWorld();
						if (CompWorld && CompWorld->IsGameWorld() && !CompWorld->bIsTearingDown)
						{
							Comp->RegisterComponent();
							++ReRegCount;
						}
					}
				}
			}
			UnregEmptyComps.Reset();
			for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
			{
				UInstancedStaticMeshComponent* Comp = *It;
				if (!IsValid(Comp) || Comp->HasAnyFlags(RF_ClassDefaultObject) || Comp->IsRegistered() || Comp->IsBeingDestroyed()) continue;
				if (!Comp->IsA<UPooledMeshComponent>() && !Comp->IsA<UPuffField>()) continue;
				if (!Comp->GetAttachParent()) continue;
				AActor* CompOwner = Comp->GetOwner();
				if (!IsValid(CompOwner) || CompOwner->IsActorBeingDestroyed()) continue;
				UWorld* CompWorld = CompOwner->GetWorld();
				if (CompWorld && CompWorld->IsGameWorld() && !CompWorld->bIsTearingDown)
				{
					Comp->RegisterComponent();
					++ReRegCount;
				}
			}
			for (TObjectIterator<ARoundGame> It; It; ++It)
			{
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
				{
					if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RefreshEmptyVisibility();
				}
			}
			UE_LOG(LogTemp, Display, TEXT("UnregEmptyGroups OFF: re-registered %d empty pooled ISMCs"), ReRegCount);
		}
	};
	const auto SetCeilingLevelNow = [](int32 InLevel)
	{
		CeilingLevel = InLevel;
		if (InLevel <= 0)
		{
			for (int32 GrpIdx = 0; GrpIdx < VG_Num; ++GrpIdx) bGone[GrpIdx] = false;
			FSpeedLab::bNoHud = false;
			FSpeedLab::bNoNumbers = false;
			if (bCeilingShadowOff)
			{
				bCeilingShadowOff = false;
				ApplyConsoleVars(TEXT("r.ShadowQuality=0"), 0.f, true);
			}
			bDirtyScan = true;
			return;
		}
		bGone[VG_Buggy] = false;
		bGone[VG_Terrain] = (InLevel < 3);
		bGone[VG_Sky] = (InLevel < 3);
		bGone[VG_Water] = (InLevel < 3);
		bGone[VG_SmallPlants] = (InLevel < 4);
		bGone[VG_Trees] = (InLevel < 4);
		bGone[VG_Houses] = (InLevel < 4);
		bGone[VG_LooseProps] = (InLevel < 4);
		bGone[VG_Animals] = (InLevel < 4);
		bGone[VG_Tank] = (InLevel < 5);
		bGone[VG_Crowd] = (InLevel < 6);
		bGone[VG_Towers] = (InLevel < 7);
		bGone[VG_MergedTowers] = (InLevel < 7);
		bGone[VG_TowerBase] = (InLevel < 7);
		bGone[VG_Weapons] = (InLevel < 8);
		bGone[VG_FxField] = (InLevel < 8);
		bGone[VG_Strips] = (InLevel < 8);
		bGone[VG_Puffs] = (InLevel < 8);
		FSpeedLab::bNoHud = (InLevel < 9);
		FSpeedLab::bNoNumbers = (InLevel < 9);
		const bool bWantNoShad = (InLevel == 1);
		if (bWantNoShad != bCeilingShadowOff)
		{
			bCeilingShadowOff = bWantNoShad;
			ApplyConsoleVars(TEXT("r.ShadowQuality=0"), 0.f, !bWantNoShad);
		}
		bDirtyScan = true;
	};

	AddOpt("AllOpts", TEXT("OPT ALL: every optimization on vs all off (before)"),
		{ { TEXT("All optimizations ON"), 1.f }, { TEXT("All optimizations OFF (as before)"), 0.f } },
		[SetTowerGroupsNow, SetTowerSmallCullNow, SetWeaponShadowsNow, SetCrowdExtraShadowsNow, SetSceneryCullNow, SetTankStaticNow, SetBuggyCleanNow, SetTowerHideEmptyNow, SetTowerStaticShadowNow, SetTowerBaseInstNow, SetCrowdActivePoolsNow, SetPropLazyVelNow, SetMaxBandsInstNow, SetTowerFxCleanNow](float V)
		{
			const bool bOn = V > 0.5f;
			FInstancePool::bRebuild = !bOn;
			FInstancePool::bFastBounds = bOn;
			FFightBeat::PerSecond = bOn ? 60.f : 0.f;
			FCrowdFast::bEnabled = bOn;
			FCalmView::bFast = bOn;
			USoundBoard::bFast = bOn;
			SetTowerGroupsNow(bOn);
			FTowerArt::bThrottleFar = bOn;
			SetTowerSmallCullNow(bOn);
			SetTowerHideEmptyNow(bOn);
			SetTowerStaticShadowNow(bOn);
			SetTowerBaseInstNow(bOn);
			SetMaxBandsInstNow(bOn);
			SetTowerFxCleanNow(bOn);
			Sign::bBatch = bOn;
			Sign::bMeasureCache = bOn;
			SetWeaponShadowsNow(bOn ? 1 : 0);
			SetCrowdExtraShadowsNow(bOn);
			AMapTricks::ShadowMode = bOn ? 1 : 0;
			FViewCull::bCrowdCull = bOn;
			FViewCull::bFxCull = bOn;
			FViewCull::bPropCull = bOn;
			FLightShapes::Set(bOn);
			FViewCull::bNatureCull = bOn;
			FViewCull::bHideEmptyPools = bOn;
			SetCrowdActivePoolsNow(bOn);
			SetPropLazyVelNow(bOn);
			SetSceneryCullNow(bOn);
			FViewCull::bMinimapCache = bOn;
			FPropArt::bFastPath = bOn;
			AArsenal::bDrawFast = bOn;
			FViewCull::bWorldFast = bOn;
			SetTankStaticNow(bOn);
			SetBuggyCleanNow(bOn);
			FInstancePool::bPoolSleep = bOn;
			AArsenal::bFloorCache = bOn;
			for (TObjectIterator<UPuffField> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SetComponentTickEnabled(true);
			ApplyConsoleVars(OldEpicEngineVars, 1.f, bOn);
			ApplyConsoleVars(OldVsmShadowVars, 1.f, bOn);
			ApplyConsoleVars(OldOccBufVars, 1.f, bOn);
			// The list above is written by hand. Switches added since then come along here, and every line shows afterwards where it stands.
			for (FSpeedSwitch& Sw : FSpeedSwitches::All())
			{
				if (!Sw.bOptimization || Sw.Key == "AllOpts") continue;
				if (Sw.Key == "AllCodeOpts") Sw.Now = bOn ? 0 : 1; else FSpeedSwitches::Set(Sw, bOn ? 0 : 1);
			}
		});

	AddOpt("AllCodeOpts", TEXT("OPT CODE: all C++ opts (Rebuild+Bounds+Crowd+Calm+Sound+Towers+HUD+Shadows+Cull)"),
		{ { TEXT("All C++ opts ON"), 1.f }, { TEXT("All C++ opts OFF (as before)"), 0.f } },
		[SetTowerGroupsNow, SetTowerSmallCullNow, SetWeaponShadowsNow, SetCrowdExtraShadowsNow, SetSceneryCullNow, SetTankStaticNow, SetBuggyCleanNow, SetTowerHideEmptyNow, SetTowerStaticShadowNow, SetTowerBaseInstNow, SetCrowdActivePoolsNow, SetPropLazyVelNow, SetMaxBandsInstNow, SetTowerFxCleanNow](float V)
		{
			const bool bOn = V > 0.5f;
			FInstancePool::bRebuild = !bOn;
			FInstancePool::bFastBounds = bOn;
			FFightBeat::PerSecond = bOn ? 60.f : 0.f;
			FCrowdFast::bEnabled = bOn;
			FCalmView::bFast = bOn;
			USoundBoard::bFast = bOn;
			SetTowerGroupsNow(bOn);
			FTowerArt::bThrottleFar = bOn;
			SetTowerSmallCullNow(bOn);
			SetTowerHideEmptyNow(bOn);
			SetTowerStaticShadowNow(bOn);
			SetTowerBaseInstNow(bOn);
			SetMaxBandsInstNow(bOn);
			SetTowerFxCleanNow(bOn);
			Sign::bBatch = bOn;
			Sign::bMeasureCache = bOn;
			SetWeaponShadowsNow(bOn ? 1 : 0);
			SetCrowdExtraShadowsNow(bOn);
			AMapTricks::ShadowMode = bOn ? 1 : 0;
			FViewCull::bCrowdCull = bOn;
			FViewCull::bFxCull = bOn;
			FViewCull::bPropCull = bOn;
			FLightShapes::Set(bOn);
			FViewCull::bNatureCull = bOn;
			FViewCull::bHideEmptyPools = bOn;
			SetCrowdActivePoolsNow(bOn);
			SetPropLazyVelNow(bOn);
			SetSceneryCullNow(bOn);
			FViewCull::bMinimapCache = bOn;
			FPropArt::bFastPath = bOn;
			AArsenal::bDrawFast = bOn;
			FViewCull::bWorldFast = bOn;
			SetTankStaticNow(bOn);
			SetBuggyCleanNow(bOn);
			FInstancePool::bPoolSleep = bOn;
			AArsenal::bFloorCache = bOn;
			for (TObjectIterator<UPuffField> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SetComponentTickEnabled(true);
		});

	AddOpt("EngineFree", TEXT("OPT: Engine & picture defaults (perf-free)"),
		{ { TEXT("perf-free defaults ON"), 1.f }, { TEXT("Old Epic defaults (before)"), 0.f } },
		[](float V) { ApplyConsoleVars(OldEpicEngineVars, 1.f, V > 0.5f); });

	AddOpt("Rebuild", TEXT("OPT: Surfers, props & splashes moved in place"),
		{ { TEXT("Moved in place"), 0.f }, { TEXT("Rebuilt every frame, as before"), 1.f } },
		[](float V) { FInstancePool::bRebuild = V > 0.f; });

	AddOpt("TowerGroups", TEXT("OPT: Tower parts in shared groups (100 m cells)"),
		{ { TEXT("Grouped (100 m cells)"), 1.f }, { TEXT("One component per part, as before"), 0.f } },
		[SetTowerGroupsNow](float V) { SetTowerGroupsNow(V > 0.5f); });

	AddOpt("TowerSkins", TEXT("OPT: A finished tower is one mesh"),
		{ { TEXT("One mesh per tower"), 1.f }, { TEXT("Part by part, as before"), 0.f } },
		[](float V)
		{
			FTowerSkin::bEnabled = V > 0.5f;
			for (TObjectIterator<ATowerActor> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->RefreshSkin();
		});

	AddOpt("MergedOne", TEXT("OPT: A merged tower has one paint, and is lighter far away"),
		{ { TEXT("One paint, five versions"), 1.f }, { TEXT("Up to eight paints, three versions, as before"), 0.f } },
		[](float V) { FMergedArt::OnePaint = V > 0.5f ? 1 : 0; });

	AddOpt("SkinShadows", TEXT("OPT: One-mesh towers redraw their shadow only when a part moved"),
		{ { TEXT("When a part moved"), 1.f }, { TEXT("In every picture"), 0.f } },
		[](float V)
		{
			// Also for a round that doesn't exist yet, such as with -SpeedOff on the command line.
			FTowerSkin::ShadowStep = V > 0.5f ? 0.5f : -1.f;
			for (TObjectIterator<ARoundGame> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->Skin.SetShadowStep(V > 0.5f ? 0.5f : -1.f);
		});

	AddOpt("TowerThrottle", TEXT("OPT: Far & off-screen tower updates throttled"),
		{ { TEXT("Slow down and sleep"), 1.f }, { TEXT("Every frame, as before"), 0.f } },
		[](float V) { FTowerArt::bThrottleFar = V > 0.5f; });

#if PLATFORM_WINDOWS
	AddOwn("DrawFirst", TEXT("Optimizations"), TEXT("Give the render thread priority on a busy PC"),
		{ { TEXT("Usual priority"), 0.f }, { TEXT("One step higher"), 1.f } }, SetDrawFirst);
#endif

	AddOwn("GameFirst", TEXT("Optimizations"), TEXT("Windows lets the game go first, only while it's in front"),
		{ { TEXT("As the game comes: on, but off in speed tests"), 0.f }, { TEXT("Above normal"), 1.f }, { TEXT("Usual priority"), 2.f } },
		[](float V) { const int32 Way = FMath::RoundToInt(V); FGameFirst::Set(Way == 0 ? FGameFirst::ComesOn() : Way == 1); });

	AddOwn("CalmPools", TEXT("Optimizations"), TEXT("Keep shader precompile and background pools at lowest priority while the game runs above normal"),
		{ { TEXT("Usual pool priorities"), 0.f }, { TEXT("Lowest while above normal"), 1.f } },
		[](float V) { FGameFirst::SetCalmPools(V > 0.5f); });

	AddOpt("TowerSmallCull", TEXT("OPT: Tiny tower details culled far away"),
		{ { TEXT("Cull beyond 130-220 m"), 1.f }, { TEXT("Never cull, as before"), 0.f } },
		[SetTowerSmallCullNow](float V) { SetTowerSmallCullNow(V > 0.5f); });

	AddOpt("TowerHideEmpty", TEXT("OPT: Hide empty tower pools after upgrades or removals"),
		{ { TEXT("Hide empty pools"), 1.f }, { TEXT("Keep visible, as before"), 0.f } },
		[SetTowerHideEmptyNow](float V) { SetTowerHideEmptyNow(V > 0.5f); });

	AddOpt("TowerStaticShadow", TEXT("OPT: Cache VSM shadows as Static on settled still tower pools"),
		{ { TEXT("Static shadow cache"), 1.f }, { TEXT("Movable Auto, as before"), 0.f } },
		[SetTowerStaticShadowNow](float V) { SetTowerStaticShadowNow(V > 0.5f); });

	AddOpt("TowerBaseInst", TEXT("OPT: Instance standing tower base visuals in FTowerArt"),
		{ { TEXT("Instanced bases"), 1.f }, { TEXT("One component per base, as before"), 0.f } },
		[SetTowerBaseInstNow](float V) { SetTowerBaseInstNow(V > 0.5f); });

	AddOpt("HudBatch", TEXT("OPT: HUD signs and minimap batching"),
		{ { TEXT("Batched"), 1.f }, { TEXT("One layer per piece, as before"), 0.f } },
		[](float V) { Sign::bBatch = V > 0.f; });

	AddOpt("UiMeasure", TEXT("OPT: Cache HUD font info & text size measurements"),
		{ { TEXT("Cached"), 1.f }, { TEXT("Measure every frame, as before"), 0.f } },
		[](float V) { Sign::bMeasureCache = V > 0.5f; });

	AddOpt("WeaponShadows", TEXT("OPT: Weapon & FX soft ground shadows"),
		{ { TEXT("Soft ground shadow"), 1.f }, { TEXT("Real sun shadows, as before"), 0.f }, { TEXT("Off"), 2.f } },
		[SetWeaponShadowsNow](float V) { SetWeaponShadowsNow(FMath::RoundToInt(V)); });

	AddOpt("MapTrickShadows", TEXT("OPT: Map trick shapes cast shadows"),
		{ { TEXT("Big shapes only"), 1.f }, { TEXT("All shapes, as before"), 0.f }, { TEXT("None"), 2.f } },
		[](float V) { AMapTricks::ShadowMode = FMath::RoundToInt(V); });

	AddOpt("CrowdExtraShadows", TEXT("OPT: Cap 3-LOD enemy shadows at 60 m & skip gear shadows"),
		{ { TEXT("Trimmed"), 1.f }, { TEXT("Infinite 3-LOD + gear shadows, as before"), 0.f } },
		[SetCrowdExtraShadowsNow](float V) { SetCrowdExtraShadowsNow(V > 0.5f); });

	AddOpt("LightModels", TEXT("OPT: Lighter models of weapons, bosses and items further away"),
		{ { TEXT("From where nobody can tell"), 1.f }, { TEXT("Always the full models, as before"), 0.f }, { TEXT("Always the lightest, also up close"), 2.f } },
		[](float V) { FInstancePool::SetOnlyModel(V > 1.5f ? 99 : V > 0.5f ? 0 : 1); });

	AddOpt("LightCars", TEXT("OPT: Lighter cars and drivers, without what nobody can see"),
		{ { TEXT("From where nobody can tell"), 1.f }, { TEXT("Always the full cars and drivers"), 0.f }, { TEXT("Always the lightest, also up close"), 2.f } },
		[](float V) { FOnePaint::SetOnlyCar(V > 1.5f ? 99 : V > 0.5f ? 0 : 1); });

	AddOpt("VsmTune", TEXT("OPT: Normal VSM shadow density (bias 0), 4x2 SMRT & no coarse non-Nanite"),
		{ { TEXT("Tuned VSM (bias 0, 4x2 SMRT)"), 1.f }, { TEXT("Old Ultra VSM (-1.5 bias, 8x4 SMRT, coarse)"), 0.f } },
		[](float V) { ApplyConsoleVars(OldVsmShadowVars, 1.f, V > 0.5f); });

	AddOpt("OccBuf2", TEXT("OPT: Buffer hardware occlusion queries 2 frames (cut RT wait)"),
		{ { TEXT("2 frames buffered"), 1.f }, { TEXT("1 frame, as before"), 0.f } },
		[](float V) { ApplyConsoleVars(OldOccBufVars, 1.f, V > 0.5f); });

	AddOpt("CullCrowd", TEXT("OPT: Skip off-screen crowd drawing (keep shadows)"),
		{ { TEXT("Cull off-screen"), 1.f }, { TEXT("Draw all, as before"), 0.f } },
		[](float V) { FViewCull::bCrowdCull = V > 0.5f; });

	AddOpt("CullFx", TEXT("OPT: Skip off-screen splashes, puffs & strips + puff cap"),
		{ { TEXT("Cull off-screen"), 1.f }, { TEXT("Spawn & draw all, as before"), 0.f } },
		[](float V) { FViewCull::bFxCull = V > 0.5f; });

	AddOpt("CullProps", TEXT("OPT: Skip off-screen weapon props"),
		{ { TEXT("Cull off-screen"), 1.f }, { TEXT("Draw all, as before"), 0.f } },
		[](float V) { FViewCull::bPropCull = V > 0.5f; });

	AddOpt("LightShapes", TEXT("OPT: Puffs, balls & beams with as many triangles as they need"),
		{ { TEXT("Light shapes"), 1.f }, { TEXT("Unreal's own ball and tube, as before"), 0.f } },
		[](float V) { FLightShapes::Set(V > 0.5f); });

	AddOpt("MoveBoxes", TEXT("OPT: Moving models have a box that holds all of their moves"),
		{ { TEXT("Box around every move"), 1.f }, { TEXT("Box at rest, as before (may vanish)"), 0.f } },
		[](float V) { FMoveBoxes::Set(V > 0.5f); });

	AddOpt("LightTornado", TEXT("OPT: Tornadoes from towers in one spinning piece"),
		{ { TEXT("One spinning piece"), 1.f }, { TEXT("26 balls, as before"), 0.f } },
		[](float V) { AFxField::bLightTornado = V > 0.5f; });

	AddOpt("CullNature", TEXT("OPT: Skip off-screen birds & wildlife"),
		{ { TEXT("Cull off-screen"), 1.f }, { TEXT("Draw all, as before"), 0.f } },
		[](float V) { FViewCull::bNatureCull = V > 0.5f; });

	AddOpt("CullCutSafe", TEXT("OPT: Fresh live camera & camera-cut bypass for view culling"),
		{ { TEXT("Cut-safe (live camera)"), 1.f }, { TEXT("Old cached camera"), 0.f } },
		[](float V) { FViewCull::bCutSafe = V > 0.5f; });

	AddOpt("HideEmpty", TEXT("OPT: Hide idle instance pools & puff fields"),
		{ { TEXT("Hide after 30 idle frames"), 1.f }, { TEXT("Always visible, as before"), 0.f } },
		[](float V)
		{
			FViewCull::bHideEmptyPools = V > 0.5f;
			for (TObjectIterator<UPuffField> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SetComponentTickEnabled(true);
		});

	AddOpt("CrowdActivePools", TEXT("OPT: Crowd draws only active instance pools instead of walking all ~471"),
		{ { TEXT("Active pools only"), 1.f }, { TEXT("Walk all ~471 pools, as before"), 0.f } },
		[SetCrowdActivePoolsNow](float V) { SetCrowdActivePoolsNow(V > 0.5f); });

	AddOpt("QuickHops", TEXT("OPT: A hit that hops on only looks for as many as it needs"),
		{ { TEXT("As many as it needs"), 1.f }, { TEXT("Everybody close, as before"), 0.f } },
		[](float V) { AArsenal::bQuickHops = V > 0.5f; });

	AddOpt("HopBalls", TEXT("OPT: Balls that fly from one hit surfer to the next, at most at once"),
		{ { TEXT("250"), 250.f }, { TEXT("As many as there are hits, as before"), 1000000.f }, { TEXT("100"), 100.f } },
		[](float V) { AArsenal::MostHopBalls = FMath::RoundToInt(V); });

	AddOpt("StormTurns", TEXT("OPT: Tornadoes hit one after the other"),
		{ { TEXT("Take turns"), 1.f }, { TEXT("All in the same picture, as before"), 0.f } },
		[](float V) { AArsenal::bStormTurns = V > 0.5f; });

	AddOpt("CullScenery", TEXT("OPT: Cull tiny far scenery & ground-cover shadows"),
		{ { TEXT("Cull & drop small plant shadows"), 1.f }, { TEXT("Map defaults, as before"), 0.f } },
		[SetSceneryCullNow](float V) { SetSceneryCullNow(V > 0.5f); });

	AddOpt("MiniCache", TEXT("OPT: Cache minimap roads & 20 Hz crowd/edge arrows"),
		{ { TEXT("Cached (20 Hz)"), 1.f }, { TEXT("Rebuild every frame, as before"), 0.f } },
		[](float V) { FViewCull::bMinimapCache = V > 0.5f; });

	AddOpt("TankStatic", TEXT("OPT: Keep 44 still water-tank shell parts Static for shadow cache"),
		{ { TEXT("Static shell"), 1.f }, { TEXT("All 73 movable, as before"), 0.f } },
		[SetTankStaticNow](float V) { SetTankStaticNow(V > 0.5f); });

	AddOpt("WeaponsDrawFast", TEXT("OPT: Fast weapon draw (cached prop bounds, view cull, boss list, 3-pt shadows)"),
		{ { TEXT("Fast weapon draw"), 1.f }, { TEXT("As before"), 0.f } },
		[](float V) { const bool bOn = V > 0.5f; FPropArt::bFastPath = bOn; AArsenal::bDrawFast = bOn; });

	AddOpt("NatureWorldFast", TEXT("OPT: Cached world actor lookups & batched bird/leaf updates"),
		{ { TEXT("Cached & batched"), 1.f }, { TEXT("Per-frame scans, as before"), 0.f } },
		[](float V) { FViewCull::bWorldFast = V > 0.5f; });

	AddOpt("LooseRest", TEXT("OPT: Loose things lie still until something hits them"),
		{ { TEXT("Lie still"), 1.f }, { TEXT("Jump up at the start, as before"), 0.f } },
		[](float V) { ULooseThings::bRest = V > 0.5f; });

	AddOpt("LooseFall", TEXT("OPT: Loose things that hang in the air fall down first"),
		{ { TEXT("Fall, then lie still"), 1.f }, { TEXT("Hang until something hits them"), 0.f } },
		[](float V) { ULooseThings::bFall = V > 0.5f; });

	AddOpt("PhysicsNoWait", TEXT("OPT: Pictures don't wait for the physics"),
		{ { TEXT("Don't wait"), 1.f }, { TEXT("Wait, as before"), 0.f } },
		[](float V) { ULooseThings::bNoWait = V > 0.5f; ULooseThings::Refresh(); });

	AddOpt("BuggyClean", TEXT("OPT: Buggy overlaps off & Driver skeletal URO (30 Hz)"),
		{ { TEXT("Clean (no overlaps + 30 Hz Driver)"), 1.f }, { TEXT("As before"), 0.f } },
		[SetBuggyCleanNow](float V) { SetBuggyCleanNow(V > 0.5f); });

	AddOpt("PoolSleep", TEXT("OPT: Stationary pool skip (<=512, O(1) probe) & idle PuffField tick sleep"),
		{ { TEXT("Sleep idle pools & puffs"), 1.f }, { TEXT("As before"), 0.f } },
		[](float V)
		{
			FInstancePool::bPoolSleep = V > 0.5f;
			for (TObjectIterator<UPuffField> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SetComponentTickEnabled(true);
		});

	AddOpt("FloorCache", TEXT("OPT: Fill empty-air floor levels & reuse 1 m cell slope for weapon shadows"),
		{ { TEXT("Cached levels + fast shadow slope"), 1.f }, { TEXT("Trace each level + 4x OnSlope, as before"), 0.f } },
		[](float V) { AArsenal::bFloorCache = V > 0.5f; });

	// Comes switched off, so it's no "optimization" line: "all on" and "all off" both leave it alone, and its first choice is off.
	// On Ski Lift it let new surfers start inside the mountain, which made the map far harder.
	AddOwn("SharedHeights", TEXT("Optimizations"), TEXT("Shared round height cache (grid pre-seed, calm warm, zero-trace splashes)"),
		{ { TEXT("As the game comes: separate caches + splash traces"), 0.f }, { TEXT("Shared cache"), 1.f } },
		[](float V)
		{
			const bool bWas = FHeightCache::bEnabled;
			FHeightCache::bEnabled = V > 0.5f;
			if (bWas == FHeightCache::bEnabled) return;
			// The command line comes after the round has measured its roads. Without measuring again, "off" would keep what the shared map found.
			for (TObjectIterator<ACrowd> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->MeasureAgain();
		});
	List.Last().bOffFirst = true;

	AddOpt("PooledBounds", TEXT("OPT: O(1) pooled mesh bounds and unchanged static skip"),
		{ { TEXT("O(1) bounds & skip"), 1.f }, { TEXT("O(N) engine bounds, as before"), 0.f } },
		[](float V) { FInstancePool::bFastBounds = V > 0.5f; });

	AddOpt("FightBeat", TEXT("OPT: Surfers & towers think 60 Hz, gliding in between"),
		{ { TEXT("60 Hz, gliding"), 60.f }, { TEXT("Every picture, as before"), 0.f }, { TEXT("120 Hz, gliding"), 120.f }, { TEXT("30 Hz, gliding"), 30.f } },
		[](float V) { FFightBeat::PerSecond = V; });

	AddOwn("PrepareCrowd", TEXT("Optimizations"), TEXT("Prepare crowd spacing between fight steps"),
		{ { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } },
		[](float V)
		{
			FCrowdFast::bPrepareSpacing = V > 0.5f;
			if (FCrowdFast::bPrepareSpacing) FCrowdFast::StatJobs = FCrowdFast::StatPreparedSteps = 0;
			else UE_LOG(LogTemp, Display, TEXT("PrepareCrowd: %llu of %llu jobs ready and checked in time"),
				FCrowdFast::StatPreparedSteps, FCrowdFast::StatJobs);
		});
	List.Last().bOffFirst = true;

	AddOpt("CrowdFast", TEXT("OPT: Parallel surfer separation, walk and draw"),
		{ { TEXT("Parallel"), 1.f }, { TEXT("Single-threaded, as before"), 0.f } },
		[](float V) { FCrowdFast::bEnabled = V > 0.5f; });

	const auto AddWorkers = [&AddOwn](FName Key, const TCHAR* Title, int32& Limit)
	{
		AddOwn(Key, TEXT("CrowdWorkers"), Title,
			{ { TEXT("As usual"), -1.f }, { TEXT("Up to 3 helpers"), 3.f }, { TEXT("Up to 1 helper"), 1.f }, { TEXT("Game thread alone"), 0.f } },
			[&Limit](float V) { Limit = FMath::RoundToInt(V); });
		List.Last().bOffFirst = true;
	};
	AddWorkers("CrowdStepWorkers", TEXT("Helpers for moving the crowd"), FCrowdWorkers::Step);
	AddWorkers("CrowdDrawWorkers", TEXT("Helpers for preparing crowd models"), FCrowdWorkers::Draw);

	AddOpt("CalmFast", TEXT("OPT: Fast weapon calm-view culling & lazy inverse"),
		{ { TEXT("Fast culling"), 1.f }, { TEXT("Original, as before"), 0.f } },
		[](float V) { FCalmView::bFast = V > 0.5f; });

	AddOpt("SoundFast", TEXT("OPT: Throttled crowd audio scan & cached loop volume"),
		{ { TEXT("10 Hz scan & cached"), 1.f }, { TEXT("Every frame, as before"), 0.f } },
		[](float V) { USoundBoard::bFast = V > 0.5f; });

	AddOwn("Preload", TEXT("Optimizations"), TEXT("OPT: Load the round's models and pictures ahead (next map)"),
		{ { TEXT("Only this round's, in the background"), 2.f }, { TEXT("All there are, before the round"), 1.f }, { TEXT("When they first show"), 0.f } },
		[](float V) { RoundPreload::How = (RoundPreload::EHow)FMath::RoundToInt(V); }, false, false, false, 1, false);

	// ---- PR 210 / calm view diagnostics (from perf-graphics)
	AddOwn("CalmGrow", TEXT("Calm"), TEXT("Weapons grow and picture budget (PR 210)"), { { TEXT("On"), 1.f }, { TEXT("Off (before PR 210)"), 0.f } }, [](float V) { FCalmView::bGrows = V > 0.f; });
	AddOwn("CalmFade", TEXT("Calm"), TEXT("Weapons fade when in front of view"), { { TEXT("On"), 1.f }, { TEXT("Off"), 0.f } }, [](float V) { FDriversView::bFade = V > 0.f; });
	AddOwn("CalmOff", TEXT("Calm"), TEXT("Calm view (size, show and fade)"), { { TEXT("On"), 1.f }, { TEXT("Off (23 Dec)"), 0.f } }, [](float V) { FCalmView::bOn = V > 0.f; });
	AddOwn("ShowCap", TEXT("Calm"), TEXT("Maxed/merged weapon show multiplier"), { { TEXT("As in rules.csv (1.5)"), -1.f }, { TEXT("Capped at 1.0"), 1.f } }, [](float V) { FCalmView::Shows[5].Mine = V; });
	AddOwn("SkipLowFade", TEXT("Calm"), TEXT("Skip heavily faded weapon pieces"), { { TEXT("Draw dotted"), 0.f }, { TEXT("Skip <= 0.16"), 0.16f }, { TEXT("Skip <= 0.30"), 0.30f } }, [](float V) { FCalmView::SkipBelow = V; });
	AddOwn("PuffFadeCut", TEXT("Calm"), TEXT("Skip invisible near & faint swollen puffs"),
		{ { TEXT("Draw all puffs"), 0.f }, { TEXT("Skip <0.08 + inside 250cm"), 1.f }, { TEXT("Skip <0.16 + close veil"), 2.f } },
		[](float V) { UPuffField::FadeCutMode = FMath::RoundToInt(V); }, false, true);

	AddOpt("MaxBandsInst", TEXT("OPT: Instance Max Volume sweatbands in 2 shared pools (no shadows)"),
		{ { TEXT("2 instanced pools"), 1.f }, { TEXT("2 shadow components per tower, as before"), 0.f } },
		[SetMaxBandsInstNow](float V) { SetMaxBandsInstNow(V > 0.5f); });

	AddOpt("TowerFxClean", TEXT("OPT: Instance Lighthouse beams/spots/flames & skip bogus sun shadows on FX"),
		{ { TEXT("Instanced & no FX shadows"), 1.f }, { TEXT("Separate shadow components, as before"), 0.f } },
		[SetTowerFxCleanNow](float V) { SetTowerFxCleanNow(V > 0.5f); });

	AddOpt("PropLazyVel", TEXT("OPT: Skip velocity prev-transforms & WPO on static props/finds until moved"),
		{ { TEXT("Lazy prev-tf & static WPO off"), 1.f }, { TEXT("Always prev-tf + WPO, as before"), 0.f } },
		[SetPropLazyVelNow](float V) { SetPropLazyVelNow(V > 0.5f); });

	AddOwn("FindsCull", TEXT("Optimizations"), TEXT("Tighter far distance culling on map finds (uses live camera)"),
		{ { TEXT("500 m, as before"), 0.f }, { TEXT("130 m small / 200 m shrines"), 1.f } },
		[](float V) { AFinds::bTightCull = V > 0.5f; });

	// ================================================================ 1. SURFERS
	AddOff("SurferThink", TEXT("Surfers"), TEXT("Surfers: thinking and AI"), [](bool bOff) { FSpeedLab::bNoSurferThink = bOff; });
	AddOff("SurferWalk", TEXT("Surfers"), TEXT("Surfers: walking and crowd move"), [](bool bOff) { FSpeedLab::bNoSurferWalk = bOff; });
	AddOff("CrowdGone", TEXT("Surfers"), TEXT("Surfers: meshes hidden (drawn)"), [](bool bOff) { bGone[VG_Crowd] = bOff; bDirtyScan = true; });
	AddOff("SurferDraw", TEXT("Surfers"), TEXT("Surfers: being drawn (CPU upload + mesh)"), [](bool bOff) { FSpeedLab::bNoSurferDraw = bOff; bGone[VG_Crowd] = bOff; bDirtyScan = true; });
	AddOff("SurferUpload", TEXT("Surfers"), TEXT("Surfers: CPU draw upload only"), [](bool bOff) { FSpeedLab::bNoSurferDraw = bOff; });
	AddVar("CrowdShadows", TEXT("Surfers"), TEXT("Surfers: shadows"), TEXT("wb.CrowdShadowLod"),
		{ { TEXT("Up to 30 m"), 2.f }, { TEXT("Up to 12 m"), 1.f }, { TEXT("Never"), 0.f } }, true, false, 3);
	AddOff("SurferAnim", TEXT("Surfers"), TEXT("Surfers: animation (CPU + vertex WPO)"), [](bool bOff) { FSpeedLab::bNoSurferAnim = bOff; bSurferWpoOff = bOff; bDirtyScan = true; });
	AddVar("CrowdNear", TEXT("Surfers"), TEXT("Surfers: LOD switch distance"), TEXT("wb.CrowdLodScale"),
		{ { TEXT("9, 22 and 45 m"), 0.75f }, { TEXT("6, 15 and 30 m"), 0.5f } });

	// ================================================================ 2. TOWERS
	AddOff("TowerParts", TEXT("Towers"), TEXT("Towers: moving parts animation"), [](bool bOff) { FSpeedLab::bNoTowerParts = bOff; });
	AddOff("TowerAim", TEXT("Towers"), TEXT("Towers: aiming and targeting"), [](bool bOff) { FSpeedLab::bNoTowerAim = bOff; });
	AddOff("TowerShadow", TEXT("Towers"), TEXT("Towers: shadows"), [](bool bOff) { bTowerShadowsOff = bOff; bDirtyScan = true; });
	AddOff("TowerFx", TEXT("Towers"), TEXT("Towers: beams, bolts, waves, tornadoes"), [](bool bOff) { FSpeedLab::bNoTowerFx = bOff; });
	AddOff("TowersGone", TEXT("Towers"), TEXT("Towers: meshes hidden"), [](bool bOff) { bGone[VG_Towers] = bOff; bGone[VG_MergedTowers] = bOff; bDirtyScan = true; });
	AddVar("SkinNear", TEXT("Towers"), TEXT("One-mesh towers get lighter nearer"), TEXT("wb.TowerSkinLodScale"), { { TEXT("At 70% of the way"), 0.7f }, { TEXT("At half the way"), 0.5f }, { TEXT("At a third"), 0.33f } });
	AddVar("SkinLast", TEXT("Towers"), TEXT("One-mesh towers: lightest version"), TEXT("wb.TowerSkinLast"), { { TEXT("Without the one from 200 m on"), 3.f }, { TEXT("Only the two finest"), 1.f }, { TEXT("Always the finest"), 0.f } });
	AddVar("TowerShadowVersion", TEXT("Towers"), TEXT("One-mesh towers: shadow of a lighter version"), TEXT("wb.TowerShadowVersion"), { { TEXT("At least the second"), 1.f }, { TEXT("At least the third"), 2.f }, { TEXT("At least the fourth"), 3.f } });
	AddOwn("TowerFarShadows", TEXT("Towers"), TEXT("One-mesh towers: shadows far away"),
		{ { TEXT("Follow every move"), float(FTowerSkin::Never) }, { TEXT("Stand still from 65 m on"), 2.f }, { TEXT("Stand still from 120 m on"), 3.f } },
		[](float V)
		{
			// Also for a round that doesn't exist yet, such as with -SpeedOn on the command line.
			FTowerSkin::StillFrom = FMath::RoundToInt(V);
			for (TObjectIterator<ARoundGame> It; It; ++It)
				if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->Skin.RefreshShadows();
		});
	AddVar("TowerShadowRate", TEXT("Towers"), TEXT("Shadows of moving towers, times a second"), TEXT("wb.TowerShadowRate"), { { TEXT("60"), 60.f }, { TEXT("30"), 30.f } });
	AddVar("MergedLightShadows", TEXT("Towers"), TEXT("Merged towers: shadow of the lighter version"), TEXT("wb.MergedLightShadows"), { { TEXT("On"), 1.f } });
	AddVar("MergedNear", TEXT("Towers"), TEXT("Merged towers get lighter nearer"), TEXT("wb.MergedLodScale"),
		{ { TEXT("At half the way"), 0.5f }, { TEXT("At a third"), 0.35f } });
	AddVar("ModelNear", TEXT("Towers"), TEXT("Towers and scenery get simpler"), TEXT("r.StaticMeshLODDistanceScale"),
		{ { TEXT("1.5 times sooner"), 1.5f }, { TEXT("2.5 times sooner"), 2.5f } });

	// ================================================================ 3. WEAPONS, SPLASHES, SPARKS, NUMBERS
	AddOff("WeaponsThink", TEXT("Weapons & FX"), TEXT("Weapons: logic and firing"), [](bool bOff) { FSpeedLab::bNoWeaponsThink = bOff; });
	AddOff("WeaponsDraw", TEXT("Weapons & FX"), TEXT("Weapons: CPU draw + models"), [](bool bOff) { FSpeedLab::bNoWeaponsDraw = bOff; bGone[VG_Weapons] = bOff; bDirtyScan = true; });
	AddOff("WeaponsGone", TEXT("Weapons & FX"), TEXT("Weapons: models hidden only"), [](bool bOff) { bGone[VG_Weapons] = bOff; bDirtyScan = true; }, false);
	AddOff("Shots", TEXT("Weapons & FX"), TEXT("Shots & FxField (tick + draw + mesh)"), [](bool bOff) { FSpeedLab::bNoShots = bOff; bGone[VG_FxField] = bOff; bDirtyScan = true; });
	AddOff("FxFieldGone", TEXT("Weapons & FX"), TEXT("FxField meshes hidden only"), [](bool bOff) { bGone[VG_FxField] = bOff; bDirtyScan = true; }, false);
	AddOff("Splashes", TEXT("Weapons & FX"), TEXT("Splashes & fire strips (tick + mesh)"), [](bool bOff) { FSpeedLab::bNoSplashes = bOff; bGone[VG_Strips] = bOff; bDirtyScan = true; });
	AddOff("StripsGone", TEXT("Weapons & FX"), TEXT("Splash strips hidden only"), [](bool bOff) { bGone[VG_Strips] = bOff; bDirtyScan = true; }, false);
	AddOff("Sparks", TEXT("Weapons & FX"), TEXT("Sparks, foam & dust (tick + mesh)"), [](bool bOff) { FSpeedLab::bNoSparks = bOff; bGone[VG_Puffs] = bOff; bDirtyScan = true; });
	AddOff("PuffsGone", TEXT("Weapons & FX"), TEXT("Puff particles hidden only"), [](bool bOff) { bGone[VG_Puffs] = bOff; bDirtyScan = true; }, false);
	AddOff("Numbers", TEXT("Weapons & FX"), TEXT("Floating numbers, shouts & hit tags"), [](bool bOff) { FSpeedLab::bNoNumbers = bOff; });
	AddOff("TrickLights", TEXT("Weapons & FX"), TEXT("Mini-evolution light shows (spots, spouts, equalizer)"), [](bool bOff) { FWeaponStage::Lights.Mine = bOff ? 0.f : -1.f; });
	AddOff("ViewHitBeams", TEXT("Weapons & FX"), TEXT("Weapon hit beams and tails (ViewHitBeams)"), [](bool bOff) { FWeaponStage::Beams.Mine = bOff ? 0.f : -1.f; });
	AddOff("ViewBigEnd", TEXT("Weapons & FX"), TEXT("Weapon level-5 big end scale (ViewBigEnd)"), [](bool bOff) { FWeaponStage::Ends.Mine = bOff ? 0.f : -1.f; });

	// ================================================================ 4. EVERY SIGN ON THE SCREEN BY ITSELF
	AddOwn("HudCache", TEXT("HUD"), TEXT("HUD: cache SRoundScreens in SInvalidationPanel while driving"),
		{ { TEXT("Every frame (as before)"), 0.f }, { TEXT("30 Hz cached"), 30.f }, { TEXT("60 Hz cached"), 60.f } },
		[SetHudCacheNow](float V) { SetHudCacheNow(V); }, false, true);
	AddOff("AllHud", TEXT("HUD"), TEXT("HUD: all screens and signs"), [](bool bOff) { FSpeedLab::bNoHud = bOff; }, true, false);
	AddOff("HudForceAll", TEXT("HUD"), TEXT("HUD: calm signs vs all signs shown"), [](bool bShowAll) { FSpeedLab::bForceAllSigns = bShowAll; }, true, false);
	AddOff("HudWave", TEXT("HUD"), TEXT("HUD sign: wave counter"), [](bool bOff) { FSpeedLab::bHideHudWave = bOff; }, true, true);
	AddOff("HudTank", TEXT("HUD"), TEXT("HUD sign: water tank bar"), [](bool bOff) { FSpeedLab::bHideHudTank = bOff; }, true, true);
	AddOff("HudBoss", TEXT("HUD"), TEXT("HUD sign: boss health bar"), [](bool bOff) { FSpeedLab::bHideHudBoss = bOff; }, true, true);
	AddOff("HudMinimap", TEXT("HUD"), TEXT("HUD sign: minimap"), [](bool bOff) { FSpeedLab::bHideHudMinimap = bOff; }, true, true);
	AddOff("HudCar", TEXT("HUD"), TEXT("HUD sign: car life ring"), [](bool bOff) { FSpeedLab::bHideHudCar = bOff; }, true, true);
	AddOff("HudBoost", TEXT("HUD"), TEXT("HUD sign: boost bar and XP"), [](bool bOff) { FSpeedLab::bHideHudBoost = bOff; }, true, true);
	AddOff("HudBuild", TEXT("HUD"), TEXT("HUD sign: build hint and trick"), [](bool bOff) { FSpeedLab::bHideHudBuild = bOff; }, true, true);
	AddOff("HudWeapons", TEXT("HUD"), TEXT("HUD sign: weapon & effect slots"), [](bool bOff) { FSpeedLab::bHideHudWeapons = bOff; }, true, true);
	AddOff("HudItems", TEXT("HUD"), TEXT("HUD sign: thrown items & aim"), [](bool bOff) { FSpeedLab::bHideHudItems = bOff; }, true, true);
	AddOff("HudEdges", TEXT("HUD"), TEXT("HUD sign: offscreen edge arrows"), [](bool bOff) { FSpeedLab::bHideHudEdges = bOff; }, true, true);
	AddOff("HudChests", TEXT("HUD"), TEXT("HUD sign: chest tags & banners"), [](bool bOff) { FSpeedLab::bHideHudChests = bOff; }, true, true);
	AddOff("HudEndless", TEXT("HUD"), TEXT("HUD sign: endless screen & shouts"), [](bool bOff) { FSpeedLab::bHideHudEndless = bOff; }, true, true);

	// ================================================================ 5. SOUNDS
	AddOff("Sounds", TEXT("Audio"), TEXT("Sounds (SoundBoard + AudioMixer)"), [](bool bOff)
	{
		FSpeedLab::bNoSounds = bOff;
		ApplyConsoleVars(TEXT("au.DisableSound=1"), 1.f, !bOff);
	});

	// ================================================================ 6. WORLD & ENVIRONMENT
	AddOff("PlantsGone", TEXT("World"), TEXT("World: all plants and trees"), [](bool bOff) { bGone[VG_SmallPlants] = bOff; bGone[VG_Trees] = bOff; bDirtyScan = true; });
	AddOff("SmallPlantsGone", TEXT("Objects"), TEXT("Object: grass, tufts, reeds, bushes & corn only"), [](bool bOff) { bGone[VG_SmallPlants] = bOff; bDirtyScan = true; }, false);
	AddOff("TreesGone", TEXT("Objects"), TEXT("Object: palms & trees only"), [](bool bOff) { bGone[VG_Trees] = bOff; bDirtyScan = true; }, false);
	AddOff("TankGone", TEXT("Objects"), TEXT("Object: water tank (73 parts / 165k tris / 99 mats)"), [](bool bOff) { bGone[VG_Tank] = bOff; bDirtyScan = true; }, false);
	AddOff("BuggyGone", TEXT("Objects"), TEXT("Object: hero buggy (149k tris / 68 mats)"), [](bool bOff) { bGone[VG_Buggy] = bOff; bDirtyScan = true; }, false);
	AddOff("DriverGone", TEXT("Objects"), TEXT("Object: driver skeletal mesh (19.6k tris)"), [](bool bOff) { FSpeedLab::bNoDriver = bOff; bDirtyScan = true; }, false);
	AddOff("CrowdGearGone", TEXT("Objects"), TEXT("Object: surfer boards, hats, shirts & carried props"), [](bool bOff) { FSpeedLab::bNoCrowdGear = bOff; }, false);
	AddOff("BossesGone", TEXT("Objects"), TEXT("Object: boss models (54k-94k tris each)"), [](bool bOff) { FSpeedLab::bNoBosses = bOff; }, false);
	AddOff("MergedTowersGone", TEXT("Objects"), TEXT("Object: merged towers (102k-174k tris each)"), [](bool bOff) { bGone[VG_MergedTowers] = bOff; bDirtyScan = true; }, false);
	AddOff("WaterGone", TEXT("World"), TEXT("World: sea, pools, waterfalls & water tick"), [](bool bOff) { FSpeedLab::bNoWater = bOff; bGone[VG_Water] = bOff; bDirtyScan = true; });
	AddOff("Sky", TEXT("World"), TEXT("World: sky dome and sky light"), [](bool bOff) { bGone[VG_Sky] = bOff; bDirtyScan = true; });
	AddOff("Animals", TEXT("World"), TEXT("World: birds, wildlife, leaves & geysers"), [](bool bOff) { FSpeedLab::bNoAnimals = bOff; bGone[VG_Animals] = bOff; bDirtyScan = true; });
	AddOff("LooseProps", TEXT("World"), TEXT("World: loose props, rocks & map clutter"), [](bool bOff) { bGone[VG_LooseProps] = bOff; bDirtyScan = true; });
	AddOff("Houses", TEXT("World"), TEXT("World: houses and buildings"), [](bool bOff) { bGone[VG_Houses] = bOff; bDirtyScan = true; });
	AddOff("Terrain", TEXT("World"), TEXT("World: ground and terrain mesh"), [](bool bOff) { bGone[VG_Terrain] = bOff; bDirtyScan = true; }, false);
	AddOff("TowerBaseGone", TEXT("Towers"), TEXT("Towers: slope bases hidden"), [](bool bOff) { bGone[VG_TowerBase] = bOff; bDirtyScan = true; }, false);

	// ================================================================ 7. EACH STEP OF THE PICTURE (RENDER PIPELINE — all perf-graphics keys preserved)
	FSunShadows::AddSwitches(List);
	AddVar("Shadows", TEXT("Picture"), TEXT("Picture: all shadows off"), TEXT("r.ShadowQuality"), { { TEXT("Left out"), 0.f } }, true, true);
	AddVar("ShadowMode", TEXT("Picture"), TEXT("Shadow map kind"), TEXT("r.Shadow.Virtual.Enable"), { { TEXT("Cascaded (CSM)"), 0.f } });
	AddVar("ShadowProj", TEXT("Picture"), TEXT("VSM shadow projection"), TEXT("r.Shadow.Virtual.ProjectionMethodDirectional"), { { TEXT("PCSS (1)"), 1.f } });
	AddVar("VsmPcss", TEXT("Picture"), TEXT("Picture: VSM tuned (PCSS + bias 0)"),
		TEXT("r.Shadow.Virtual.ProjectionMethodDirectional=1|r.Shadow.Virtual.PCSS.SampleCountDirectional=8|r.Shadow.Virtual.ResolutionLodBiasDirectional=0|r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving=0|r.Shadow.RadiusThreshold=0.03"),
		{ { TEXT("On"), 1.f } }, true, false);
	AddVar("Csm3", TEXT("Picture"), TEXT("Picture: shadows CSM 3x2048"),
		TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=3|r.Shadow.MaxCSMResolution=2048|r.Shadow.DistanceScale=0.85|r.Shadow.RadiusThreshold=0.03"),
		{ { TEXT("On"), 1.f } }, true, false);
	AddVar("Csm4", TEXT("Picture"), TEXT("Picture: shadows CSM 4x2048"),
		TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=4|r.Shadow.MaxCSMResolution=2048|r.Shadow.DistanceScale=0.95|r.Shadow.RadiusThreshold=0.025"),
		{ { TEXT("On"), 1.f } });
	AddVar("Csm4Hi", TEXT("Picture"), TEXT("Picture: shadows CSM 4x4096"),
		TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=4|r.Shadow.MaxCSMResolution=4096|r.Shadow.DistanceScale=1.0|r.Shadow.RadiusThreshold=0.02"),
		{ { TEXT("On"), 1.f } });
	AddVar("ShadowTurns", TEXT("Picture"), TEXT("Picture: CSM 4x2048 depth reuse (static /3, near dyn /1)"),
		TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=4|r.Shadow.MaxCSMResolution=2048|r.Shadow.RadiusThreshold=0.02|r.Shadow.CSMShadowDepthReuse=1|r.Shadow.CSMShadowDepthReuse.Interval=3|r.Shadow.CSMShadowDepthReuse.SeparateDynamic=1|r.Shadow.CSMShadowDepthReuse.DynamicInterval=1|r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask=3"),
		{ { TEXT("On"), 1.f } }, true, false);
	AddVar("ShadowKeep", TEXT("Picture"), TEXT("Picture: CSM 4x2048 cached static shadows"),
		TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=4|r.Shadow.MaxCSMResolution=2048|r.Shadow.RadiusThreshold=0.02|r.Shadow.CSMCaching=1"),
		{ { TEXT("On"), 1.f } }, true, false);
	AddVar("ShadowHalf", TEXT("Picture"), TEXT("Picture: VSM half-res projection"),
		TEXT("r.Shadow.Virtual.ProjectionResolutionScale"), { { TEXT("Half (0.5)"), 0.5f } }, true, false);
	AddVar("ShadowSharp", TEXT("Picture"), TEXT("How sharp shadows are"), TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional|r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving"),
		{ { TEXT("A bit softer (-1)"), -1.f }, { TEXT("Softer (-0.5)"), -0.5f }, { TEXT("As in High (0)"), 0.f }, { TEXT("Medium (0.5)"), 0.5f } });
	AddVar("ShadowEdge", TEXT("Picture"), TEXT("Soft edges of shadows"), TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional"), { { TEXT("Half (4)"), 4.f }, { TEXT("Hard (0)"), 0.f } });
	AddVar("ShadowRay", TEXT("Picture"), TEXT("Shadow ray steps"), TEXT("r.Shadow.Virtual.SMRT.SamplesPerRayDirectional"), { { TEXT("Half (2)"), 2.f } });
	AddVar("ShadowSmall", TEXT("Picture"), TEXT("Shadows of small things"), TEXT("r.Shadow.RadiusThreshold"), { { TEXT("Fewer (0.02)"), 0.02f }, { TEXT("As in High (0.04)"), 0.04f } });
	AddVar("VsmWpoBias", TEXT("Picture"), TEXT("VSM WPO shadow bias"), TEXT("r.Shadow.Virtual.Clipmap.WPODisableDistance.LodBias"), { { TEXT("Tighter (1)"), 1.f }, { TEXT("Exact (0)"), 0.f } });
	AddVar("VsmStatic", TEXT("Picture"), TEXT("VSM static cache delay"), TEXT("r.Shadow.Virtual.Cache.FramesStaticThreshold"), { { TEXT("30 frames"), 30.f } });
	AddVar("VsmRecvMask", TEXT("Picture"), TEXT("VSM sun receiver mask"), TEXT("r.Shadow.Virtual.UseReceiverMaskDirectional"), { { TEXT("Off (0)"), 0.f } }, true, false);
	AddVar("VsmFirst", TEXT("Picture"), TEXT("VSM closest clipmap"), TEXT("r.Shadow.Virtual.Clipmap.FirstLevel"), { { TEXT("Level 7"), 7.f } });
	AddVar("Contact", TEXT("Picture"), TEXT("Picture: contact shadows"), TEXT("r.ContactShadows"), { { TEXT("Off"), 0.f } }, true, false);
	AddVar("Smoother", TEXT("Picture"), TEXT("Picture: smoothing (AA / TSR)"), TEXT("r.AntiAliasingMethod"),
		{ { TEXT("TAA (2)"), 2.f }, { TEXT("FXAA (1)"), 1.f }, { TEXT("Off (0)"), 0.f } }, true, false, 3);
	AddVar("Smooth", TEXT("Picture"), TEXT("Picture: TSR 100% history"), TEXT("r.TSR.History.ScreenPercentage"), { { TEXT("100%"), 100.f } }, true, false);
	AddVar("TsrQual", TEXT("Picture"), TEXT("TSR update quality"), TEXT("r.TSR.History.UpdateQuality"), { { TEXT("High (2)"), 2.f }, { TEXT("Medium (1)"), 1.f }, { TEXT("Low (0)"), 0.f } });
	AddVar("TsrExtra", TEXT("Picture"), TEXT("TSR reprojection & resurrection"), TEXT("r.TSR.ReprojectionField|r.TSR.Resurrection"), { { TEXT("Off"), 0.f } });
	AddVar("TsrFlicker", TEXT("Picture"), TEXT("TSR flicker luma prepass"), TEXT("r.TSR.ShadingRejection.Flickering"), { { TEXT("Off (0)"), 0.f } }, false, true);
	AddVar("TsrRejectAA", TEXT("Picture"), TEXT("TSR spatial rejection AA pass"), TEXT("r.TSR.RejectionAntiAliasingQuality"), { { TEXT("Off (0)"), 0.f } }, false, true);
	// Give this experiment its own settings so resetting Lean TSR or Fast mode cannot undo it.
	AddOwn("TsrPair", TEXT("Picture"), TEXT("TSR: skip flicker detection and older frames"),
		{ { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } },
		[](float Value)
		{
			constexpr auto Pair = FSharedSettings::EOwner::TsrPair;
			const FSharedSettings::FHold Hold;
			if (Value > 0.5f)
			{
				FSharedSettings::Want(Pair, TEXT("r.TSR.ShadingRejection.Flickering"), TEXT("0"));
				FSharedSettings::Want(Pair, TEXT("r.TSR.Resurrection"), TEXT("0"));
			}
			else FSharedSettings::DropAll(Pair);
		});
	List.Last().bOffFirst = true;
	AddVar("TsrLean", TEXT("Picture"), TEXT("TSR lean at 100% (Med update, no flicker/AA/reproj/resurrect)"),
		TEXT("r.TSR.History.UpdateQuality=1|r.TSR.ShadingRejection.Flickering=0|r.TSR.RejectionAntiAliasingQuality=0|r.TSR.ReprojectionField=0|r.TSR.Resurrection=0|r.TSR.LensDistortion=0"),
		{ { TEXT("Lean TSR"), 1.f } }, false, true);
	AddVar("TsrLow", TEXT("Picture"), TEXT("TSR low at 100% (Low update + lean passes)"),
		TEXT("r.TSR.History.UpdateQuality=0|r.TSR.ShadingRejection.Flickering=0|r.TSR.RejectionAntiAliasingQuality=0|r.TSR.ReprojectionField=0|r.TSR.Resurrection=0|r.TSR.LensDistortion=0"),
		{ { TEXT("Low TSR"), 1.f } }, false, true);
	AddVar("SmoothBeside", TEXT("Picture"), TEXT("TSR async compute"), TEXT("r.TSR.AsyncCompute"), { { TEXT("All passes (3)"), 3.f } }, true, false);
	AddVar("NoNanite", TEXT("Picture"), TEXT("Nanite off (fallback meshes)"), TEXT("r.Nanite"), { { TEXT("Off (0)"), 0.f } }, true, false);
	AddVar("Corners", TEXT("Picture"), TEXT("Picture: ambient occlusion (SSAO)"), TEXT("r.AmbientOcclusionLevels"), { { TEXT("Off"), 0.f }, { TEXT("1 level (half cost)"), 1.f } }, true, false);
	// Unreal's newer way to the dark corners (GTAO). It works beside the shadows on the card's second queue, so the picture waits only for joining it at the end. Compute=3 asks for that queue on every card.
	AddVar("AoBeside", TEXT("Picture"), TEXT("Dark corners beside the shadows (GTAO)"), TEXT("r.AmbientOcclusion.Method=1|r.AmbientOcclusion.Compute=3|r.GTAO.Downsample"),
		{ { TEXT("Half size"), 1.f }, { TEXT("Full size"), 0.f } }, false, true, 2);
	AddVar("AoMip", TEXT("Picture"), TEXT("SSAO sharpness"), TEXT("r.AmbientOcclusionMipLevelFactor"), { { TEXT("High (0.6)"), 0.6f }, { TEXT("Medium (1.0)"), 1.0f } });
	AddVar("Water", TEXT("Picture"), TEXT("Mirror in the water"), TEXT("r.Water.SingleLayer.Reflection"), { { TEXT("Only the sky"), 2.f }, { TEXT("Off"), 0.f } });
	AddVar("SsrHalf", TEXT("Picture"), TEXT("Water reflection color size"), TEXT("r.SSR.HalfResSceneColor"), { { TEXT("Half size"), 1.f } });
	AddVar("SsrQual", TEXT("Picture"), TEXT("Water reflection quality"), TEXT("r.SSR.Quality"), { { TEXT("High (2)"), 2.f }, { TEXT("Medium (1)"), 1.f }, { TEXT("Off (0)"), 0.f } });
	AddVar("WaterReflDown", TEXT("Picture"), TEXT("Water reflection downsample"), TEXT("r.Water.SingleLayer.Reflection.DownsampleFactor"), { { TEXT("Half (2)"), 2.f } });
	AddVar("WaterRefrDown", TEXT("Picture"), TEXT("Water refraction downsample"), TEXT("r.Water.SingleLayer.RefractionDownsampleFactor"), { { TEXT("Half (2)"), 2.f } });
	AddVar("Mirrors", TEXT("Picture"), TEXT("Picture: mirrors & reflections (SSR + water)"),
		TEXT("r.SSR.Quality=0|r.Water.SingleLayer.Reflection=0"), { { TEXT("Off"), 0.f } }, true, false);
	AddVar("Bloom", TEXT("Picture"), TEXT("Picture: bloom"), TEXT("r.BloomQuality"),
		{ { TEXT("Quality 3"), 3.f }, { TEXT("Off (0)"), 0.f } }, true, false, 2);
	AddVar("Fog", TEXT("Picture"), TEXT("Picture: fog & volumetric fog"),
		TEXT("r.Fog=0|r.VolumetricFog=0|r.VolumetricCloud=0"), { { TEXT("Off"), 0.f } }, true, false);
	AddVar("TransVol", TEXT("Picture"), TEXT("Picture: translucency light volume"), TEXT("r.TranslucencyLightingVolume.Dim"), { { TEXT("Medium (32)"), 32.f }, { TEXT("Low (24)"), 24.f }, { TEXT("Off (0)"), 0.f } }, true, false, 3);
	AddVar("TransBlur", TEXT("Picture"), TEXT("Translucency light blur"), TEXT("r.TranslucencyLightingVolume.Blur"), { { TEXT("Off"), 0.f } });
	AddVar("SeeThrough", TEXT("Picture"), TEXT("Separate translucency size"), TEXT("r.SeparateTranslucencyScreenPercentage"), { { TEXT("75%"), 75.f }, { TEXT("50%"), 50.f } });
	AddVar("PostProcess", TEXT("Picture"), TEXT("Picture: post-processing off"),
		TEXT("r.BloomQuality=0|r.AmbientOcclusionLevels=0|r.DepthOfFieldQuality=0|r.MotionBlurQuality=0|r.LensFlareQuality=0|r.SceneColorFringeQuality=0|r.Tonemapper.GrainQuantization=0"),
		{ { TEXT("Off"), 0.f } }, true, true);
	AddVar("Vrs", TEXT("Picture"), TEXT("Picture: software VRS off"), TEXT("r.VRS.EnableSoftware|r.VRS.ContrastAdaptiveShading|r.Nanite.SoftwareVRS"), { { TEXT("Off"), 0.f } }, true, false);
	AddVar("VrsCas", TEXT("Picture"), TEXT("Picture: VRS CAS + software VRS off"), TEXT("r.VRS.ContrastAdaptiveShading=0|r.VRS.EnableSoftware=0"), { { TEXT("Off (CAS+SoftVRS=0)"), 0.f } }, false, true);
	AddVar("ColorFmt", TEXT("Picture"), TEXT("Picture: 32-bit scene color"), TEXT("r.SceneColorFormat"), { { TEXT("32-bit (3)"), 3.f } }, true, false);
	AddVar("NaniteShading", TEXT("Picture"), TEXT("Nanite: share shading across similar pixels"), TEXT("r.VRS.NaniteEmitGBuffer"), { { TEXT("More sharing"), 1.f } });
	// The minimum is in requests. Unreal can still grow the buffer when new scenery comes into view.
	AddVar("NaniteFeedback", TEXT("Picture"), TEXT("Nanite: smaller streaming feedback buffer"), TEXT("r.Nanite.Streaming.GPURequestsBufferMinSize"), { { TEXT("4,096 minimum"), 4096.f } });
	AddVar("NaniteEdge", TEXT("Picture"), TEXT("Nanite triangle size"), TEXT("r.Nanite.MaxPixelsPerEdge"), { { TEXT("2 px"), 2.f }, { TEXT("4 px"), 4.f } });
	AddVar("GpuPart", TEXT("Picture"), TEXT("GPU particle simulation"), TEXT("r.GPUParticle.Simulate"), { { TEXT("Off"), 0.f } });
	AddVar("SkinCache", TEXT("Picture"), TEXT("GPU skin cache"), TEXT("r.SkinCache.Mode"), { { TEXT("Off"), 0.f } });
	AddVar("Aniso", TEXT("Picture"), TEXT("Anisotropic material pass"), TEXT("r.AnisotropicMaterials"), { { TEXT("Off"), 0.f } });
	AddVar("UnusedFx", TEXT("Picture"), TEXT("Unused fog, clouds & DF shadows"), TEXT("r.VolumetricFog|r.VolumetricCloud|r.HeterogeneousVolumes.Allowed|r.DistanceFieldShadowing|r.CapsuleShadows"), { { TEXT("Off"), 0.f } });
	AddVar("Preset", TEXT("Picture"), TEXT("Overall quality preset"), TEXT("sg.AntiAliasingQuality|sg.ShadowQuality|sg.ReflectionQuality|sg.PostProcessQuality|sg.EffectsQuality|sg.ViewDistanceQuality|sg.FoliageQuality|sg.TextureQuality|sg.ShadingQuality"),
		{ { TEXT("High (2)"), 2.f }, { TEXT("Medium (1)"), 1.f }, { TEXT("Low (0)"), 0.f } });
	AddVar("Size", TEXT("Picture"), TEXT("Picture: render resolution (fill check)"), TEXT("r.ScreenPercentage"),
		{ { TEXT("83%"), 83.f }, { TEXT("67%"), 67.f }, { TEXT("50%"), 50.f } }, true, true, 3);
	AddVar("RdgNoDebug", TEXT("Picture"), TEXT("Picture: disable Dev RDG validation & events"),
		TEXT("r.RDG.Validation=0|r.RDG.Events=0"), { { TEXT("Off"), 1.f } }, false, true);
	AddVar("NoRender", TEXT("Picture"), TEXT("Picture: 3D rendering off (ShowFlag.Rendering 0)"),
		TEXT("ShowFlag.Rendering=0"), { { TEXT("Off"), 1.f } }, false, true);

	// ================================================================ 7a. RDG PASS AUDIT GROUPS (default OFF; for 1080p PC GPU testing)
	AddVar("RdgDeadPasses", TEXT("RdgAudit"), TEXT("RDG: turn off unused passes (LightFunctionAtlas, GPUParticles, Niagara, SkyEd, Hair, DF)"),
		TEXT("r.LightFunctionAtlas=0|r.LightFunctionQuality=0|r.GPUParticle.Simulate=0|fx.NiagaraComponentsEnabled=0|r.SkyAtmosphere.EditorNotifications=0|r.HairStrands.Strands=0|r.HairStrands.Cards=0|r.HairStrands.Meshes=0|r.VolumetricFog=0|r.VolumetricCloud=0|r.HeterogeneousVolumes.Allowed=0|r.DistanceFieldShadowing=0|r.CapsuleShadows=0"),
		{ { TEXT("Off (skip unused)"), 1.f } }, false, false);
	AddVar("RdgNoTransVol", TEXT("RdgAudit"), TEXT("RDG: translucency lighting volume off (skips 32^3 clear + 2x VSM injection)"),
		TEXT("r.TranslucencyLightingVolume=0"), { { TEXT("Off (0)"), 1.f } }, false, false);
	AddVar("RdgBloomFast", TEXT("RdgAudit"), TEXT("RDG: quarter-res fast bloom (shrinks 17 post-TSR passes)"),
		TEXT("r.PostProcessing.QuarterResolutionDownsample=1|r.Downsample.Quality=1|r.FastBlurThreshold=0|r.BloomQuality=3"),
		{ { TEXT("Quarter-res fast"), 1.f } }, false, false);
	AddVar("RdgNoBloom", TEXT("RdgAudit"), TEXT("RDG: bloom off completely (drops all 17 downsample + blur passes)"),
		TEXT("r.BloomQuality=0"), { { TEXT("Off (0)"), 1.f } }, false, false);
	AddVar("RdgWaterNoSsr", TEXT("RdgAudit"), TEXT("RDG: water sky-only reflection (drops SLW SSR + SSR TAA + half-res history)"),
		TEXT("r.Water.SingleLayer.Reflection=2|r.SSR.Quality=0|r.Water.SingleLayer.SSRTAA=0"),
		{ { TEXT("Sky only (no SSR)"), 1.f } }, false, false);
	AddVar("RdgWaterHalfRes", TEXT("RdgAudit"), TEXT("RDG: half-res SingleLayerWater refraction copy + half-res SSR input color"),
		TEXT("r.Water.SingleLayer.RefractionDownsampleFactor=2|r.SSR.HalfResSceneColor=1"),
		{ { TEXT("Half res"), 1.f } }, false, false);
	AddVar("RdgTonemapLean", TEXT("RdgAudit"), TEXT("RDG: tonemapper quality 2 (keeps vignette, drops unused grain) + 16^3 LUT"),
		TEXT("r.Tonemapper.Quality=2|r.Tonemapper.GrainQuantization=0|r.LUT.Size=16"),
		{ { TEXT("Quality 2 + 16^3 LUT"), 1.f } }, false, false);

	// ================================================================ 7b. RESOLUTION x TSR HISTORY MATRIX (-SpeedCompare=resolutions)
	AddVar("Res100Tsr200", TEXT("Resolutions"), TEXT("Res: 100% + TSR history 200%"),
		TEXT("r.ScreenPercentage=100|r.TSR.History.ScreenPercentage=200"), { { TEXT("100% / TSR 200%"), 1.f } }, false, true);
	AddVar("Res77Tsr100", TEXT("Resolutions"), TEXT("Res: 77% (1478x832) + TSR history 100%"),
		TEXT("r.ScreenPercentage=77|r.TSR.History.ScreenPercentage=100"), { { TEXT("77% / TSR 100%"), 1.f } }, false, true);
	AddVar("Res77Tsr200", TEXT("Resolutions"), TEXT("Res: 77% (1478x832) + TSR history 200%"),
		TEXT("r.ScreenPercentage=77|r.TSR.History.ScreenPercentage=200"), { { TEXT("77% / TSR 200%"), 1.f } }, false, true);
	AddVar("Res75Tsr100", TEXT("Resolutions"), TEXT("Res: 75% (1440x810) + TSR history 100%"),
		TEXT("r.ScreenPercentage=75|r.TSR.History.ScreenPercentage=100"), { { TEXT("75% / TSR 100%"), 1.f } }, false, true);
	AddVar("Res75Tsr200", TEXT("Resolutions"), TEXT("Res: 75% (1440x810) + TSR history 200%"),
		TEXT("r.ScreenPercentage=75|r.TSR.History.ScreenPercentage=200"), { { TEXT("75% / TSR 200%"), 1.f } }, false, true);
	AddVar("Res67Tsr100", TEXT("Resolutions"), TEXT("Res: 67% (1286x724) + TSR history 100%"),
		TEXT("r.ScreenPercentage=67|r.TSR.History.ScreenPercentage=100"), { { TEXT("67% / TSR 100%"), 1.f } }, false, true);
	AddVar("Res67Tsr200", TEXT("Resolutions"), TEXT("Res: 67% (1286x724) + TSR history 200%"),
		TEXT("r.ScreenPercentage=67|r.TSR.History.ScreenPercentage=200"), { { TEXT("67% / TSR 200%"), 1.f } }, false, true);

	// ================================================================ 8. PHYSICS
	AddOff("CarPhysics", TEXT("Physics"), TEXT("Physics: buggy simulation & tick"), [](bool bOff) { FSpeedLab::bNoCarPhysics = bOff; });
	AddOff("WorldPhysics", TEXT("Physics"), TEXT("Physics: loose bodies & car-crowd collisions"), [](bool bOff)
	{
		FSpeedLab::bNoWorldPhysics = bOff;
		bDisableWorldPhysics = bOff;
		bDirtyScan = true;
	});

	// ================================================================ 9. BEHIND CAMERA, FAR AWAY, HIDDEN, OCCLUSION
	AddOff("BehindCam", TEXT("Offscreen"), TEXT("Offscreen: skip behind-camera surfers, towers & shadows"), [](bool bOff)
	{
		FSpeedLab::bCullBehindCam = bOff;
		bCullBehindShadows = bOff;
		bDirtyScan = true;
	});
	AddOff("FarAway", TEXT("Offscreen"), TEXT("Offscreen: skip far away (>80 m) & ViewDistance 0.4"), [](bool bOff)
	{
		FSpeedLab::bCullFarAway = bOff;
		bCullFarMeshes = bOff;
		bDirtyScan = true;
		ApplyConsoleVars(TEXT("r.ViewDistanceScale=0.4"), 0.4f, !bOff);
	});
	AddOff("HiddenWork", TEXT("Offscreen"), TEXT("Offscreen: skip hidden work + instance occlusion cull"), [](bool bOff)
	{
		FSpeedLab::bSkipHiddenWork = bOff;
		bDisableHiddenShadows = bOff;
		bDirtyScan = true;
		ApplyConsoleVars(TEXT("r.InstanceCulling.OcclusionCull=1"), 1.f, !bOff);
	});
	AddVar("Occlusion", TEXT("Offscreen"), TEXT("Offscreen: instance occlusion cull"), TEXT("r.InstanceCulling.OcclusionCull"), { { TEXT("On"), 1.f } });
	AddVar("ShadowFar", TEXT("Offscreen"), TEXT("Offscreen: skip coarse far VSM shadows"), TEXT("r.Shadow.Virtual.NonNanite.IncludeInCoarsePages"), { { TEXT("Left out"), 0.f } }, true, false);
	AddVar("OccQueries", TEXT("Offscreen"), TEXT("Offscreen: hardware occlusion queries off"), TEXT("r.AllowOcclusionQueries"), { { TEXT("Off"), 0.f } }, true, false);
	AddVar("OccBuffer", TEXT("Offscreen"), TEXT("Offscreen: buffered occlusion queries"), TEXT("r.NumBufferedOcclusionQueries"),
		{ { TEXT("1 frame (old)"), 1.f }, { TEXT("3 frames"), 3.f } }, true, false);
	AddVar("OccNone", TEXT("Offscreen"), TEXT("Offscreen: no occ queries + GPU instance occ cull"),
		TEXT("r.AllowOcclusionQueries=0|r.InstanceCulling.OcclusionCull=1"), { { TEXT("On"), 1.f } }, true, false);
	AddVar("OccNoneSync", TEXT("Offscreen"), TEXT("Offscreen: no occ queries + N-1 RHI sync (no ring stall)"),
		TEXT("r.AllowOcclusionQueries=0|r.InstanceCulling.OcclusionCull=1|r.GTSyncType=1"), { { TEXT("On"), 1.f } }, false, true);
	AddVar("OccDist", TEXT("Offscreen"), TEXT("Offscreen: skip near/mid occ queries (keep far fence)"),
		TEXT("r.NeverOcclusionTestDistance"), { { TEXT("120 m"), 12000.f }, { TEXT("200 m"), 20000.f }, { TEXT("400 m"), 40000.f } }, false, true);
	AddVar("OccDownsample", TEXT("Offscreen"), TEXT("Offscreen: downsampled hardware occlusion queries"),
		TEXT("r.DownsampledOcclusionQueries"), { { TEXT("Half depth"), 1.f } }, false, true);
	AddOwn("SmartOcc", TEXT("Offscreen"), TEXT("Offscreen: smart occlusion rule (towers vs weapons/GPU backlog)"),
		{ { TEXT("Off (as set)"), 0.f }, { TEXT("Near skip (150-250 m + half-depth)"), 1.f }, { TEXT("Adaptive (off on towers, near-skip on weapons)"), 2.f } },
		[](float V)
		{
			SmartOccMode = FMath::RoundToInt(V);
			SmartOccCooldown = 0.f;
			bSmartOccSeeded = false;
			if (SmartOccMode <= 0) ApplySmartOccState(-1);
		}, false, true);
	AddVar("VisDirect", TEXT("Offscreen"), TEXT("Offscreen: visibility direct on render thread"),
		TEXT("r.Visibility.TaskSchedule"), { { TEXT("Direct (0)"), 0.f } }, true, false);
	AddVar("Hzb", TEXT("Offscreen"), TEXT("Offscreen: HZB occlusion"), TEXT("r.HZBOcclusion"),
		{ { TEXT("Off (0)"), 0.f }, { TEXT("On (1)"), 1.f } }, true, false);	// 2 is the same, only forced on OpenGL too
	AddVar("HideRoom", TEXT("Offscreen"), TEXT("Offscreen: room around things when testing whether they're hidden"), TEXT("r.ExpandAllOcclusionTestedBBoxesAmount"),
		{ { TEXT("40 cm"), 40.f }, { TEXT("80 cm"), 80.f } }, false, false);
	AddVar("AsyncEof", TEXT("Offscreen"), TEXT("Engine: EndOfFrameUpdates threading (0=GT, 1=Parallel, 2=Async)"),
		TEXT("AllowAsyncRenderThreadUpdates|AllowAsyncRenderThreadUpdatesEditorGameWorld"),
		{ { TEXT("Parallel (1)"), 1.f }, { TEXT("Async (2)"), 2.f } }, false, true);
	AddVar("SceneCullDyn", TEXT("Offscreen"), TEXT("Offscreen: skip CPU SceneCulling hierarchy for dynamic ISMCs"),
		TEXT("r.SceneCulling.TreatInstancedDynamicAsUnCullable"), { { TEXT("GPU cull dynamic ISMCs (1)"), 1.f } }, true, false);
	AddVar("OccSubPrims", TEXT("Offscreen"), TEXT("Offscreen: disable HISM sub-primitive occlusion queries"),
		TEXT("r.AllowSubPrimitiveQueries"), { { TEXT("Off (0)"), 0.f } }, true, false);
	AddVar("OccCombo", TEXT("Offscreen"), TEXT("Offscreen: GPU culling combo (NoOccQueries+NoSubPrim+InstOcc+DynUncull)"),
		TEXT("r.AllowOcclusionQueries=0|r.AllowSubPrimitiveQueries=0|r.InstanceCulling.OcclusionCull=1|r.SceneCulling.TreatInstancedDynamicAsUnCullable=1"),
		{ { TEXT("On"), 1.f } }, true, false);
	AddVar("GpuScenePar", TEXT("Offscreen"), TEXT("Offscreen: parallel GPU Scene upload threshold"),
		TEXT("r.GPUScene.ParallelUpdate"),
		{ { TEXT("64 items"), 64.f }, { TEXT("128 items"), 128.f } }, true, false);
	AddOwn("KeepUnseenFx", TEXT("Offscreen"), TEXT("Offscreen: puffs, drops & splashes that start off screen wait for the camera"),
		{ { TEXT("Kept while there is room"), 1.f }, { TEXT("Dropped for good, as before"), 0.f } },
		[](float V) { FViewCull::bKeepUnseenFx = V > 0.5f; });

	AddOwn("UnregEmptyGroups", TEXT("Offscreen"), TEXT("Offscreen: unregister empty pooled groups (crowd, weapons, towers, puffs)"),
		{ { TEXT("Registered (as before)"), 0.f }, { TEXT("Empty groups unregistered"), 1.f } },
		[SetUnregEmptyGroupsNow](float V) { SetUnregEmptyGroupsNow(V > 0.5f); }, false, true);

	AddOwn("CeilingLadder", TEXT("Groups"), TEXT("LADDER: car only -> put back block by block"),
		{
			{ TEXT("Full scene (normal)"), 0.f },
			{ TEXT("1. Car only (no shadows, no HUD)"), 1.f },
			{ TEXT("2. Car only (+ shadows)"), 2.f },
			{ TEXT("3. + Terrain, sky, water"), 3.f },
			{ TEXT("4. + Map scenery (plants, houses, props, animals)"), 4.f },
			{ TEXT("5. + Water tank"), 5.f },
			{ TEXT("6. + Surfers"), 6.f },
			{ TEXT("7. + Towers & bases"), 7.f },
			{ TEXT("8. + Weapons & FX"), 8.f },
			{ TEXT("9. + HUD (full scene check)"), 9.f },
		},
		[SetCeilingLevelNow](float V) { SetCeilingLevelNow(FMath::RoundToInt(V)); }, false, true, false, 1, false);

	// ================================================================ 9b. QUESTION-2 STAND-IN PROTOTYPES (all off by default; compare + picture pairs)
	AddOwn("StandInCrowdBlobs", TEXT("StandIns"), TEXT("STAND-IN: surfer real shadows -> 1-DC soft oval blobs"),
		{ { TEXT("Real shadows (as set)"), 0.f }, { TEXT("Soft blobs (<90 m)"), 1.f } },
		[](float V)
		{
			const bool bOn = V > 0.5f;
			FSpeedLab::bStandInCrowdBlobs = bOn;
			CrowdShadowLod = bOn ? 0 : 3;
			bDirtyScan = true;
		}, false, true);
	AddOwn("StandInCrowdCards", TEXT("StandIns"), TEXT("STAND-IN: far surfers (>28 m) -> 1-DC 2-tri flat cards"),
		{ { TEXT("3D models (as set)"), 0.f }, { TEXT("Flat cards (>28 m)"), 1.f } },
		[](float V) { FSpeedLab::bStandInCrowdCards = V > 0.5f; }, false, true);
	AddOwn("StandInTowerJoined", TEXT("StandIns"), TEXT("STAND-IN: 33-129 tower parts -> 1 joined piece per tower"),
		{ { TEXT("Full tower pieces (as set)"), 0.f }, { TEXT("1-DC joined proxy"), 1.f } },
		[](float V) { FSpeedLab::bStandInTowerJoined = V > 0.5f; bDirtyScan = true; }, false, true);
	AddOwn("StandInSimpleWater", TEXT("StandIns"), TEXT("STAND-IN: SingleLayerWater sea -> opaque painted sheet"),
		{ { TEXT("SingleLayerWater (as set)"), 0.f }, { TEXT("Opaque painted sheet"), 1.f } },
		[](float V) { FSpeedLab::bStandInSimpleWater = V > 0.5f; bDirtyScan = true; }, false, true);
	AddOwn("StandInSimpleBuggyTank", TEXT("StandIns"), TEXT("STAND-IN: Buggy (68 mats) + Tank (73 parts) -> 2 simple proxies"),
		{ { TEXT("Full Buggy + Tank (as set)"), 0.f }, { TEXT("2 single-mat proxies"), 1.f } },
		[](float V) { FSpeedLab::bStandInSimpleBuggyTank = V > 0.5f; bDirtyScan = true; }, false, true);
	AddOwn("StandInPaintedGround", TEXT("StandIns"), TEXT("STAND-IN: cut grass/small plants, keep trees & painted ground"),
		{ { TEXT("All plants (as set)"), 0.f }, { TEXT("Painted ground + trees only"), 1.f } },
		[](float V) { bGone[VG_SmallPlants] = V > 0.5f; bDirtyScan = true; }, false, true);
	AddOwn("StandInWeaponSolid", TEXT("StandIns"), TEXT("STAND-IN: faded weapons solid or gone (no grainy stipple)"),
		{ { TEXT("Dithered fade (as set)"), 0.f }, { TEXT("Solid or gone (Skip <= 0.55)"), 0.55f } },
		[](float V) { FCalmView::SkipBelow = V; }, false, true);
	AddOwn("StandInLodAggressive", TEXT("StandIns"), TEXT("STAND-IN: aggressive LODs (scenery 2.5x, crowd 0.5x, merged 0.35x)"),
		{ { TEXT("Normal LODs (as set)"), 0.f }, { TEXT("Early LODs"), 1.f } },
		[](float V)
		{
			const bool bOn = V > 0.5f;
			FSpeedSwitches::CrowdNear = bOn ? 0.5f : 1.f;
			FSpeedSwitches::MergedNear = bOn ? 0.35f : 1.f;
			ApplyConsoleVars(TEXT("r.StaticMeshLODDistanceScale=2.5"), 2.5f, !bOn);
		}, false, true);
	AddOwn("StandInCheapPuffs", TEXT("StandIns"), TEXT("STAND-IN: 960-tri puff/drop spheres -> 12-tri low-poly proxy (80x fewer tris)"),
		{ { TEXT("960-tri Sphere (as set)"), 0.f }, { TEXT("12-tri proxy"), 1.f } },
		[](float V)
		{
			const bool bOn = V > 0.5f;
			UStaticMesh* TargetMesh = Cast<UStaticMesh>(FSoftObjectPath(bOn ? TEXT("/Engine/BasicShapes/Cube.Cube") : TEXT("/Engine/BasicShapes/Sphere.Sphere")).TryLoad());
			if (!TargetMesh) return;
			for (TObjectIterator<UPuffField> It; It; ++It)
			{
				UPuffField* Field = *It;
				if (!Field || Field->HasAnyFlags(RF_ClassDefaultObject) || !Field->GetWorld() || !Field->GetWorld()->IsGameWorld()) continue;
				if (Field->GetStaticMesh() != TargetMesh) Field->SetStaticMesh(TargetMesh);
			}
		}, false, true);

	const auto AddSolid = [&AddOwn](FName Key, const TCHAR* Title, bool& Flag)
	{
		AddOwn(Key, TEXT("Picture"), Title, { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } },
			[&Flag](float V) { Flag = V > 0.5f; });
		List.Last().bOffFirst = true;
	};
	AddSolid("SolidCrowd", TEXT("Solid paint on distant surfers and gear"), FSolidPaint::bCrowd);
	AddSolid("SolidWeapons", TEXT("Solid paint on weapons clear of the camera"), FSolidPaint::bWeapons);
	AddSolid("SolidPuffs", TEXT("Solid paint on puffs clear of the camera"), FSolidPaint::bPuffs);

	// ================================================================ 9c. ONE PAINT INSTEAD OF MANY
	const auto AddPaint = [&AddOwn, &AddOpt](FName Key, const TCHAR* Title, FOnePaint::EWhat What)
	{
		const auto Put = [What](float Val) { FOnePaint::Set(What, Val > 0.5f); };
		// The first choice is how the game comes.
		if (FOnePaint::IsOn(What)) AddOpt(Key, Title, { { TEXT("One paint"), 1.f }, { TEXT("As before"), 0.f } }, Put);
		else AddOwn(Key, TEXT("One paint"), Title, { { TEXT("As before"), 0.f }, { TEXT("One paint"), 1.f } }, Put, true);
	};
	AddPaint("OneCar", TEXT("OPT: Buggy with one paint instead of 29, lighter far away"), FOnePaint::Car);
	AddPaint("OnePlants", TEXT("Plants on every map: Nanite, no drawing orders"), FOnePaint::Plants);
	AddPaint("OneTank", TEXT("OPT: Water tank with Nanite, no drawing orders"), FOnePaint::Tank);
	AddPaint("OneGround", TEXT("Coast ground, rocks, houses: lighter paint"), FOnePaint::Ground);
	AddPaint("OnePeople", TEXT("Race spectators: one paint, lighter far away"), FOnePaint::People);
	AddPaint("OneRivals", TEXT("Rivals' cars: Nanite, no drawing orders"), FOnePaint::Rivals);

	// ================================================================ 10. BIG GROUPS TOGETHER
	AddOff("GroupSurfers", TEXT("Groups"), TEXT("GROUP: all surfers (think+walk+draw+anim+shadow)"), [](bool bOff)
	{
		FSpeedLab::bNoSurferThink = bOff;
		FSpeedLab::bNoSurferWalk = bOff;
		FSpeedLab::bNoSurferDraw = bOff;
		FSpeedLab::bNoSurferAnim = bOff;
		bSurferWpoOff = bOff;
		CrowdShadowLod = bOff ? 0 : 3;
		bGone[VG_Crowd] = bOff;
		bDirtyScan = true;
	});
	AddOff("GroupTowers", TEXT("Groups"), TEXT("GROUP: all towers (aim+parts+fx+mesh+shadow)"), [](bool bOff)
	{
		FSpeedLab::bNoTowerAim = bOff;
		FSpeedLab::bNoTowerParts = bOff;
		FSpeedLab::bNoTowerFx = bOff;
		bTowerShadowsOff = bOff;
		bGone[VG_Towers] = bOff;
		bGone[VG_MergedTowers] = bOff;
		bDirtyScan = true;
	});
	AddOff("GroupWeaponsFx", TEXT("Groups"), TEXT("GROUP: all weapons, shots, splashes, sparks, numbers"), [SetWeaponShadowsNow](bool bOff)
	{
		FSpeedLab::bNoWeaponsThink = bOff;
		FSpeedLab::bNoWeaponsDraw = bOff;
		FSpeedLab::bNoShots = bOff;
		FSpeedLab::bNoSplashes = bOff;
		FSpeedLab::bNoSparks = bOff;
		FSpeedLab::bNoNumbers = bOff;
		SetWeaponShadowsNow(bOff ? 2 : 1);
		bGone[VG_Weapons] = bOff;
		bGone[VG_FxField] = bOff;
		bGone[VG_Strips] = bOff;
		bGone[VG_Puffs] = bOff;
		bDirtyScan = true;
	});
	AddOff("GroupHud", TEXT("Groups"), TEXT("GROUP: all HUD & screens"), [](bool bOff)
	{
		FSpeedLab::bNoHud = bOff;
		FSpeedLab::bNoNumbers = bOff;
	});
	AddOff("GroupWorld", TEXT("Groups"), TEXT("GROUP: all world (plants+water+sky+animals+props+houses)"), [](bool bOff)
	{
		FSpeedLab::bNoWater = bOff;
		FSpeedLab::bNoAnimals = bOff;
		bGone[VG_SmallPlants] = bOff;
		bGone[VG_Trees] = bOff;
		bGone[VG_Water] = bOff;
		bGone[VG_Sky] = bOff;
		bGone[VG_Animals] = bOff;
		bGone[VG_LooseProps] = bOff;
		bGone[VG_Houses] = bOff;
		bDirtyScan = true;
	});
	AddVar("GroupRenderFx", TEXT("Groups"), TEXT("GROUP: all render effects (shadows+AA+AO+mirrors+bloom+fog)"),
		TEXT("r.ShadowQuality=0|r.ContactShadows=0|r.AntiAliasingMethod=0|r.AmbientOcclusionLevels=0|r.SSR.Quality=0|r.Water.SingleLayer.Reflection=0|r.BloomQuality=0|r.Fog=0|r.VolumetricFog=0|r.VolumetricCloud=0"),
		{ { TEXT("All off"), 1.f } }, true, true);
	AddOff("GroupOffscreen", TEXT("Groups"), TEXT("GROUP: behind cam + far away + hidden + occ queries off"), [](bool bOff)
	{
		FSpeedLab::bCullBehindCam = bOff;
		FSpeedLab::bCullFarAway = bOff;
		FSpeedLab::bSkipHiddenWork = bOff;
		bCullBehindShadows = bOff;
		bCullFarMeshes = bOff;
		bDisableHiddenShadows = bOff;
		bDirtyScan = true;
		ApplyConsoleVars(TEXT("r.ViewDistanceScale=0.4|r.InstanceCulling.OcclusionCull=1|r.Shadow.Virtual.NonNanite.IncludeInCoarsePages=0|r.Shadow.RadiusThreshold=0.04|r.AllowOcclusionQueries=0"), 1.f, !bOff);
	});
	AddOff("GroupAllGame", TEXT("Groups"), TEXT("GROUP: all game C++ ticks & uploads off (bare engine)"), [](bool bOff)
	{
		FSpeedLab::bNoSurferThink = bOff;
		FSpeedLab::bNoSurferWalk = bOff;
		FSpeedLab::bNoSurferDraw = bOff;
		FSpeedLab::bNoTowerAim = bOff;
		FSpeedLab::bNoTowerParts = bOff;
		FSpeedLab::bNoTowerFx = bOff;
		FSpeedLab::bNoWeaponsThink = bOff;
		FSpeedLab::bNoWeaponsDraw = bOff;
		FSpeedLab::bNoShots = bOff;
		FSpeedLab::bNoSplashes = bOff;
		FSpeedLab::bNoSparks = bOff;
		FSpeedLab::bNoNumbers = bOff;
		FSpeedLab::bNoHud = bOff;
		FSpeedLab::bNoSounds = bOff;
		FSpeedLab::bNoWater = bOff;
		FSpeedLab::bNoAnimals = bOff;
		FSpeedLab::bNoCarPhysics = bOff;
		FSpeedLab::bNoWorldPhysics = bOff;
	});

	// ================================================================ 10b. CEILING PROBES (ShowFlag.Rendering 0 on/off in the same ABBA run)
	AddOwn("CeilNoRender", TEXT("Ceiling"), TEXT("CEILING: ShowFlag.Rendering 0 (0-GPU ceiling, full game)"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("Rendering OFF"), 1.f } },
		[](float V) { ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, V <= 0.5f); }, false, true);
	AddOwn("CeilNoHud", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + HUD & numbers OFF"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + NoHUD"), 1.f } },
		[](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, !bOff);
			FSpeedLab::bNoHud = bOff;
			FSpeedLab::bNoNumbers = bOff;
		}, false, true);
	AddOwn("CeilNoTowersMesh", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + tower meshes hidden"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + TowersGone"), 1.f } },
		[](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, !bOff);
			bGone[VG_Towers] = bOff;
			bGone[VG_MergedTowers] = bOff;
			bDirtyScan = true;
		}, false, true);
	AddOwn("CeilNoTowerParts", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + tower moving parts & meshes OFF"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + NoTowerParts"), 1.f } },
		[](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, !bOff);
			FSpeedLab::bNoTowerParts = bOff;
			bGone[VG_Towers] = bOff;
			bGone[VG_MergedTowers] = bOff;
			bDirtyScan = true;
		}, false, true);
	AddOwn("CeilOneMeshTowers", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + 1 static mesh per tower"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + 1-mesh towers"), 1.f } },
		[](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, !bOff);
			FSpeedLab::bNoTowerParts = bOff;
			FSpeedLab::bStandInTowerJoined = bOff;
			bDirtyScan = true;
		}, false, true);
	AddOwn("CeilOneMeshNoHud", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + 1-mesh towers + HUD OFF"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + 1-mesh + NoHUD"), 1.f } },
		[](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, !bOff);
			FSpeedLab::bNoTowerParts = bOff;
			FSpeedLab::bStandInTowerJoined = bOff;
			FSpeedLab::bNoHud = bOff;
			FSpeedLab::bNoNumbers = bOff;
			bDirtyScan = true;
		}, false, true);
	AddOwn("CeilNoTowerHud", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + all towers & HUD OFF"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + NoTowers + NoHUD"), 1.f } },
		[](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, !bOff);
			FSpeedLab::bNoTowerAim = bOff;
			FSpeedLab::bNoTowerParts = bOff;
			FSpeedLab::bNoTowerFx = bOff;
			bTowerShadowsOff = bOff;
			bGone[VG_Towers] = bOff;
			bGone[VG_MergedTowers] = bOff;
			FSpeedLab::bNoHud = bOff;
			FSpeedLab::bNoNumbers = bOff;
			bDirtyScan = true;
		}, false, true);
	AddOwn("CeilWall1", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + 1-mesh towers + HudCache 30Hz + AsyncEof 2"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + Wall1 fixes"), 1.f } },
		[SetHudCacheNow](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0|AllowAsyncRenderThreadUpdates=2|AllowAsyncRenderThreadUpdatesEditorGameWorld=2"), 0.f, !bOff);
			FSpeedLab::bNoTowerParts = bOff;
			FSpeedLab::bStandInTowerJoined = bOff;
			SetHudCacheNow(bOff ? 30.f : 0.f);
			bDirtyScan = true;
		}, false, true);
	AddOwn("CeilNoGame", TEXT("Ceiling"), TEXT("CEILING: Rendering OFF + all game ticks & pools OFF (bare UE5)"),
		{ { TEXT("Normal rendering"), 0.f }, { TEXT("NoRender + Bare UE5"), 1.f } },
		[](float V)
		{
			const bool bOff = V > 0.5f;
			ApplyConsoleVars(TEXT("ShowFlag.Rendering=0"), 0.f, !bOff);
			FSpeedLab::bNoSurferThink = bOff;
			FSpeedLab::bNoSurferWalk = bOff;
			FSpeedLab::bNoSurferDraw = bOff;
			FSpeedLab::bNoTowerAim = bOff;
			FSpeedLab::bNoTowerParts = bOff;
			FSpeedLab::bNoTowerFx = bOff;
			FSpeedLab::bNoWeaponsThink = bOff;
			FSpeedLab::bNoWeaponsDraw = bOff;
			FSpeedLab::bNoShots = bOff;
			FSpeedLab::bNoSplashes = bOff;
			FSpeedLab::bNoSparks = bOff;
			FSpeedLab::bNoNumbers = bOff;
			FSpeedLab::bNoHud = bOff;
			FSpeedLab::bNoSounds = bOff;
			FSpeedLab::bNoWater = bOff;
			FSpeedLab::bNoAnimals = bOff;
			FSpeedLab::bNoCarPhysics = bOff;
			FSpeedLab::bNoWorldPhysics = bOff;
			bGone[VG_Towers] = bOff;
			bGone[VG_MergedTowers] = bOff;
			bGone[VG_Crowd] = bOff;
			bGone[VG_Weapons] = bOff;
			bGone[VG_FxField] = bOff;
			bGone[VG_Strips] = bOff;
			bGone[VG_Puffs] = bOff;
			bDirtyScan = true;
		}, false, true);

	return List;
}

void FSpeedSwitches::Set(FSpeedSwitch& Switch, int32 Choice)
{
	using namespace SpeedParts;
	Choice = FMath::Clamp(Choice, 0, Switch.Choices.Num() - 1);
	if (Switch.Now == Choice) return;
	Switch.Now = Choice;
	if (Switch.Apply)
	{
		Switch.Apply(Switch.Choices[Choice].Value);
		return;
	}
	ApplyConsoleVars(Switch.Vars, Switch.Choices[Choice].Value, Choice == 0);
}

void FSpeedSwitches::ResetAll()
{
	using namespace SpeedParts;
	for (FSpeedSwitch& Sw : All()) Set(Sw, 0);
	FSpeedLab::bForceAllSigns = false;
	bDirtyScan = true;
}

void FSpeedSwitches::SetAllPerfOff(bool bOff)
{
	const int32 Target = bOff ? 1 : 0;
	for (FSpeedSwitch& Sw : All())
	{
		if (!Sw.bOptimization) continue;
		if (Sw.Key == "AllOpts" || Sw.Key == "AllCodeOpts") { Sw.Now = Target; continue; }
		Set(Sw, Target);
	}
}

void FSpeedSwitches::ApplyCommandLine()
{
	const auto ApplyList = [](const TCHAR* ParamName, int32 DefaultChoice)
	{
		FString Arg;
		if (!FParse::Value(FCommandLine::Get(), ParamName, Arg) || Arg.IsEmpty()) return;
		TArray<FString> Items;
		Arg.ParseIntoArray(Items, TEXT("+"));
		TArray<FString> Applied;
		for (const FString& RawItem : Items)
		{
			const FString Item = RawItem.TrimStartAndEnd();
			if (Item.IsEmpty()) continue;
			if (Item.Equals(TEXT("all"), ESearchCase::IgnoreCase))
			{
				SetAllPerfOff(DefaultChoice != 0);
				Applied.Add(TEXT("all"));
				continue;
			}
			FString KeyStr = Item, ChoiceStr;
			int32 WantChoice = DefaultChoice;
			const bool bChoiceSaid = Item.Split(TEXT("="), &KeyStr, &ChoiceStr);
			if (bChoiceSaid) WantChoice = FCString::Atoi(*ChoiceStr);
			bool bMatched = false;
			for (FSpeedSwitch& Sw : All())
			{
				if (Sw.Key.ToString().Equals(KeyStr, ESearchCase::IgnoreCase))
				{
					if (!bChoiceSaid && Sw.bOffFirst) WantChoice = 1 - DefaultChoice;
					Set(Sw, WantChoice);
					Applied.Add(FString::Printf(TEXT("%s=%d"), *Sw.Key.ToString(), Sw.Now));
					bMatched = true;
					break;
				}
			}
			if (!bMatched) UE_LOG(LogTemp, Warning, TEXT("SpeedSwitches: unknown switch '%s' in %s"), *KeyStr, ParamName);
		}
		if (Applied.Num()) UE_LOG(LogTemp, Display, TEXT("SpeedSwitches %s applied: %s"), ParamName, *FString::Join(Applied, TEXT(", ")));
	};

	ApplyList(TEXT("SpeedOff="), 1);
	ApplyList(TEXT("SpeedOn="), 0);
}

void FSpeedSwitches::Tick(UWorld* World, float Dt)
{
	using namespace SpeedParts;
	if (!World) return;
	TickSmartOcc(World, Dt);
	if (CrowdShadowLod != CrowdShadowLodSeen) { CrowdShadowLodSeen = CrowdShadowLod; bDirtyScan = true; }
	if (FSpeedLab::bStandInSimpleBuggyTank) UpdateStandInProxies(World);
	bool bNeedScan = bDirtyScan || TouchedComps.Num() > 0 || TouchedSkyLights.Num() > 0 || TouchedSkelComps.Num() > 0
		|| CrowdShadowLod < 3 || bTowerShadowsOff || bSurferWpoOff
		|| bDisableWorldPhysics || bCullBehindShadows || bCullFarMeshes || bDisableHiddenShadows
		|| FSpeedLab::bNoDriver || FSpeedLab::bStandInSimpleWater || FSpeedLab::bStandInTowerJoined || FSpeedLab::bStandInSimpleBuggyTank
		|| StandInWaterComp.IsValid() || StandInTowerComp.IsValid() || StandInHeroComp.IsValid();
	for (const bool bFlag : bGone) bNeedScan |= bFlag;
	if (!bNeedScan) return;
	ScanCooldown -= Dt;
	if (!bDirtyScan && ScanCooldown > 0.f) return;
	bDirtyScan = false;
	ScanCooldown = bCullBehindShadows ? 0.25f : 0.75f;
	ApplyWorldScan(World);
}

// ---------------------------------------------------------------- ABBA comparison runner

bool FSpeedSwitches::StartCompare(const FString& Scene)
{
	Steps.Reset();
	ActiveBlock = INDEX_NONE;
	ActiveStep = INDEX_NONE;
	ShotsDir.Reset();
	LastBaseShotStep = INDEX_NONE;
	LastChangedShotStep = INDEX_NONE;
	ShotSkipFrames = 0;
	FString Names;
	if (!FParse::Value(FCommandLine::Get(), TEXT("SpeedCompare="), Names)) return false;
	BlockSeconds = 2.0f;
	FParse::Value(FCommandLine::Get(), TEXT("SpeedCompareSeconds="), BlockSeconds);
	BlockSeconds = FMath::Clamp(BlockSeconds, 1.2f, 30.f);
	if (FParse::Value(FCommandLine::Get(), TEXT("SpeedShots="), ShotsDir))
	{
		ShotsDir = ShotsDir.TrimQuotes();
		if (!ShotsDir.IsEmpty()) IFileManager::Get().MakeDirectory(*ShotsDir, true);
	}

	TArray<FString> Wanted;
	Names.ParseIntoArray(Wanted, TEXT("+"));
	const bool bAll = Names.Equals(TEXT("all"), ESearchCase::IgnoreCase);
	const bool bCostMap = Names.Equals(TEXT("costmap"), ESearchCase::IgnoreCase);
	const bool bSwitchesOnly = Names.Equals(TEXT("switches"), ESearchCase::IgnoreCase) || Names.Equals(TEXT("ops"), ESearchCase::IgnoreCase);
	const bool bHudOnly = Names.Equals(TEXT("hud"), ESearchCase::IgnoreCase);
	const bool bRenderOnly = Names.Equals(TEXT("render"), ESearchCase::IgnoreCase);
	const bool bResolutionsOnly = Names.Equals(TEXT("resolutions"), ESearchCase::IgnoreCase) || Names.Equals(TEXT("res"), ESearchCase::IgnoreCase);
	const bool bGroupsOnly = Names.Equals(TEXT("groups"), ESearchCase::IgnoreCase);
	const bool bOffscreenOnly = Names.Equals(TEXT("offscreen"), ESearchCase::IgnoreCase);

	const TArray<FSpeedSwitch>& Switches = All();
	for (int32 SwIdx = 0; SwIdx < Switches.Num(); ++SwIdx)
	{
		const FSpeedSwitch& Sw = Switches[SwIdx];
		bool bMatch = false;
		bool bSingleChoice = false;
		int32 WantedChoice = 1;

		if (bAll) { bMatch = true; }
		else if (bSwitchesOnly) { bMatch = Sw.bOptimization || Sw.Key == "Shadows"; bSingleChoice = true; }
		else if (bCostMap) { bMatch = Sw.bInCostMap || Sw.bOptimization; bSingleChoice = true; WantedChoice = FMath::Clamp(Sw.CostMapChoice, 1, FMath::Max(Sw.Choices.Num() - 1, 1)); }
		else if (bHudOnly) { bMatch = FCString::Stricmp(Sw.Category, TEXT("HUD")) == 0; bSingleChoice = true; }
		else if (bRenderOnly) { bMatch = FCString::Stricmp(Sw.Category, TEXT("Picture")) == 0; }
		else if (bResolutionsOnly) { bMatch = FCString::Stricmp(Sw.Category, TEXT("Resolutions")) == 0; bSingleChoice = true; }
		else if (bGroupsOnly) { bMatch = FCString::Stricmp(Sw.Category, TEXT("Groups")) == 0; bSingleChoice = true; }
		else if (bOffscreenOnly) { bMatch = FCString::Stricmp(Sw.Category, TEXT("Offscreen")) == 0; bSingleChoice = true; }
		else
		{
			for (const FString& W : Wanted)
			{
				if (W.Equals(Sw.Key.ToString(), ESearchCase::IgnoreCase) || W.Equals(Sw.Category, ESearchCase::IgnoreCase))
				{
					bMatch = true;
					break;
				}
			}
		}
		if (!bMatch || Sw.Choices.Num() < 2) continue;

		if (bSingleChoice)
		{
			FStep& Step = Steps.AddDefaulted_GetRef();
			Step.Switch = SwIdx;
			Step.Choice = FMath::Clamp(WantedChoice, 1, Sw.Choices.Num() - 1);
		}
		else
		{
			for (int32 ChIdx = 1; ChIdx < Sw.Choices.Num(); ++ChIdx)
			{
				FStep& Step = Steps.AddDefaulted_GetRef();
				Step.Switch = SwIdx;
				Step.Choice = ChIdx;
			}
		}
	}
	ResetAll();
	ApplyCommandLine();
	SceneName = Scene;
	TSet<int32> ComparedIdx;
	for (const FStep& QueuedStep : Steps) ComparedIdx.Add(QueuedStep.Switch);
	TArray<FString> HeldBoth;
	for (int32 HeldIdx = 0; HeldIdx < Switches.Num(); ++HeldIdx)
	{
		const FSpeedSwitch& HeldSw = Switches[HeldIdx];
		if (HeldSw.Now != 0 && !ComparedIdx.Contains(HeldIdx) && HeldSw.Choices.IsValidIndex(HeldSw.Now))
			HeldBoth.Add(FString::Printf(TEXT("%s=%d (%s)"), *HeldSw.Key.ToString(), HeldSw.Now, *HeldSw.Choices[HeldSw.Now].Text));
	}
	UE_LOG(LogTemp, Display, TEXT("SpeedCompare %s: queued %d ABBA tests (%.1f s/block, %.0f s total); held in both halves: %s"),
		*SceneName, Steps.Num(), BlockSeconds, CompareSeconds(),
		HeldBoth.Num() ? *FString::Join(HeldBoth, TEXT(", ")) : TEXT("none (all defaults)"));
	return Steps.Num() > 0;
}

float FSpeedSwitches::CompareSeconds() { return Steps.Num() * 4.f * BlockSeconds; }

void FSpeedSwitches::CompareFrame(float Clock, float FrameMs, float GameMs, float DrawMs, float GpuMs, float RhiMs, float UnnamedMs, int32 DrawCalls, int32 Primitives)
{
	if (Steps.IsEmpty()) return;
	const int32 GlobalBlock = FMath::Min(FMath::FloorToInt(Clock / BlockSeconds), Steps.Num() * 4 - 1);
	if (GlobalBlock < 0) return;
	const int32 StepIdx = GlobalBlock / 4;
	const int32 SubIdx = GlobalBlock % 4; // 0=A1, 1=B1, 2=B2, 3=A2
	const bool bChanged = (SubIdx == 1 || SubIdx == 2);

	if (GlobalBlock != ActiveBlock)
	{
		if (ActiveStep != INDEX_NONE && ActiveStep != StepIdx)
		{
			Set(All()[Steps[ActiveStep].Switch], 0);
			FSpeedLab::bForceAllSigns = false;
		}
		ActiveBlock = GlobalBlock;
		ActiveStep = StepIdx;
		FSpeedSwitch& Sw = All()[Steps[StepIdx].Switch];
		if (Sw.bNeedsAllSigns) FSpeedLab::bForceAllSigns = true;
		Set(Sw, bChanged ? Steps[StepIdx].Choice : 0);
	}

	// Skip initial settle time after a switch transition so stale pipelined frames do not pollute the block.
	const float BlockClock = Clock - GlobalBlock * BlockSeconds;
	if (!ShotsDir.IsEmpty() && BlockClock >= BlockSeconds - 0.12f)
	{
		const FSpeedSwitch& ShotSw = All()[Steps[StepIdx].Switch];
		const int32 ShotChoiceIdx = Steps[StepIdx].Choice;
		const FString StepTag = ShotSw.Choices.Num() > 2
			? FString::Printf(TEXT("%s-%s"), *ShotSw.Key.ToString(), *FString::SanitizeFloat(ShotSw.Choices[ShotChoiceIdx].Value, 0))
			: ShotSw.Key.ToString();
		if (SubIdx == 0 && LastBaseShotStep != StepIdx)
		{
			LastBaseShotStep = StepIdx;
			const FString ShotPath = ShotsDir / FString::Printf(TEXT("%s-%s-base.png"), *SceneName, *StepTag);
			FScreenshotRequest::RequestScreenshot(ShotPath, false, false);
			ShotSkipFrames = 3;
			UE_LOG(LogTemp, Display, TEXT("SpeedCompare shot: %s"), *ShotPath);
			return;
		}
		if (SubIdx == 2 && LastChangedShotStep != StepIdx)
		{
			LastChangedShotStep = StepIdx;
			const FString ShotPath = ShotsDir / FString::Printf(TEXT("%s-%s-changed.png"), *SceneName, *StepTag);
			FScreenshotRequest::RequestScreenshot(ShotPath, false, false);
			ShotSkipFrames = 3;
			UE_LOG(LogTemp, Display, TEXT("SpeedCompare shot: %s"), *ShotPath);
			return;
		}
	}
	if (ShotSkipFrames > 0)
	{
		--ShotSkipFrames;
		return;
	}
	const float SettleSec = FMath::Min(BlockSeconds * 0.35f, 0.7f);
	if (BlockClock < SettleSec) return;

	FHalfBlock& Blk = Steps[StepIdx].Blocks[SubIdx];
	const double Vals[MNum] = { FrameMs, GameMs, DrawMs, GpuMs, RhiMs, UnnamedMs, double(DrawCalls), double(Primitives) };
	for (int32 k = 0; k < MNum; ++k) Blk.Sum[k] += Vals[k];
	for (int32 k = 0; k < 4; ++k)
	{
		Blk.SumSq[k] += Vals[k] * Vals[k];
		Blk.Samples[k].Add(float(Vals[k]));
	}
	++Blk.Count;
}

void FSpeedSwitches::EndCompare(const FString& Tag)
{
	if (!IsComparing()) return;
	ResetAll();
	ApplyCommandLine();

	static const TCHAR* const MetricNames[MNum] = { TEXT("frame"), TEXT("game"), TEXT("draw"), TEXT("gpu"), TEXT("rhi"), TEXT("unnamed"), TEXT("draw_calls"), TEXT("tris") };
	const auto Round2 = [](double Val) { return FMath::RoundToDouble(Val * 100.0) / 100.0; };
	const auto MedianOf = [](const TArray<float>& Arr) -> double
	{
		if (Arr.IsEmpty()) return 0.0;
		TArray<float> Copy = Arr;
		Copy.Sort();
		const int32 Mid = Copy.Num() / 2;
		return (Copy.Num() & 1) ? double(Copy[Mid]) : 0.5 * (double(Copy[Mid - 1]) + double(Copy[Mid]));
	};
	const auto Low1Of = [](const FHalfBlock& BlkA, const FHalfBlock& BlkB) -> double
	{
		TArray<float> AllFrames;
		AllFrames.Reserve(BlkA.Samples[0].Num() + BlkB.Samples[0].Num());
		AllFrames.Append(BlkA.Samples[0]);
		AllFrames.Append(BlkB.Samples[0]);
		if (AllFrames.IsEmpty()) return 0.0;
		AllFrames.Sort();
		return AllFrames[FMath::Clamp(FMath::FloorToInt(AllFrames.Num() * 0.99f), 0, AllFrames.Num() - 1)];
	};

	struct FSummaryRow
	{
		int32 StepIdx = 0;
		double MaxSaved = 0.0;
		double FrameSaved = 0.0, GameSaved = 0.0, DrawSaved = 0.0, GpuSaved = 0.0;
		TSharedPtr<FJsonObject> JsonObj;
	};
	TArray<FSummaryRow> Rows;
	Rows.Reserve(Steps.Num());

	for (int32 s = 0; s < Steps.Num(); ++s)
	{
		const FStep& Step = Steps[s];
		const FSpeedSwitch& Sw = All()[Step.Switch];
		const TSharedPtr<FJsonObject> Obj = MakeShared<FJsonObject>();
		Obj->SetStringField(TEXT("key"), Sw.Key.ToString());
		Obj->SetStringField(TEXT("category"), Sw.Category);
		Obj->SetBoolField(TEXT("optimization"), Sw.bOptimization);
		Obj->SetStringField(TEXT("what"), Sw.Title);
		Obj->SetStringField(TEXT("choice"), Sw.Choices[Step.Choice].Text);
		Obj->SetStringField(TEXT("console"), Sw.Vars);
		Obj->SetNumberField(TEXT("value"), Sw.Choices[Step.Choice].Value);
		const int32 FramesA = Step.Blocks[0].Count + Step.Blocks[3].Count;
		const int32 FramesB = Step.Blocks[1].Count + Step.Blocks[2].Count;
		Obj->SetNumberField(TEXT("frames"), FramesA + FramesB);
		Obj->SetNumberField(TEXT("frames_usual"), FramesA);
		Obj->SetNumberField(TEXT("frames_changed"), FramesB);

		double SavedVals[MNum] = {};
		double MedUsualVals[4] = {};
		double MedSavedVals[4] = {};
		double SeVals[4] = {};
		double DriftVals[4] = {};
		for (int32 m = 0; m < MNum; ++m)
		{
			const double MeanA1 = Step.Blocks[0].Count > 0 ? Step.Blocks[0].Sum[m] / Step.Blocks[0].Count : 0.0;
			const double MeanB1 = Step.Blocks[1].Count > 0 ? Step.Blocks[1].Sum[m] / Step.Blocks[1].Count : 0.0;
			const double MeanB2 = Step.Blocks[2].Count > 0 ? Step.Blocks[2].Sum[m] / Step.Blocks[2].Count : 0.0;
			const double MeanA2 = Step.Blocks[3].Count > 0 ? Step.Blocks[3].Sum[m] / Step.Blocks[3].Count : 0.0;
			const double Usual = 0.5 * (MeanA1 + MeanA2);
			const double Changed = 0.5 * (MeanB1 + MeanB2);
			const double Saved = Usual - Changed;
			SavedVals[m] = Saved;

			const bool bIsCount = (m == MDrawCalls || m == MTris);
			const FString Prefix(MetricNames[m]);
			Obj->SetNumberField(Prefix + (bIsCount ? TEXT("_usual") : TEXT("_ms_usual")), bIsCount ? FMath::RoundToDouble(Usual) : Round2(Usual));
			Obj->SetNumberField(Prefix + (bIsCount ? TEXT("_saved") : TEXT("_ms_saved")), bIsCount ? FMath::RoundToDouble(Saved) : Round2(Saved));

			if (m < 4)
			{
				const double MedA1 = MedianOf(Step.Blocks[0].Samples[m]);
				const double MedB1 = MedianOf(Step.Blocks[1].Samples[m]);
				const double MedB2 = MedianOf(Step.Blocks[2].Samples[m]);
				const double MedA2 = MedianOf(Step.Blocks[3].Samples[m]);
				MedUsualVals[m] = 0.5 * (MedA1 + MedA2);
				const double MedChanged = 0.5 * (MedB1 + MedB2);
				MedSavedVals[m] = MedUsualVals[m] - MedChanged;
				Obj->SetNumberField(Prefix + TEXT("_med_ms_usual"), Round2(MedUsualVals[m]));
				Obj->SetNumberField(Prefix + TEXT("_med_ms_changed"), Round2(MedChanged));
				Obj->SetNumberField(Prefix + TEXT("_med_ms_saved"), Round2(MedSavedVals[m]));
				Obj->SetNumberField(Prefix + TEXT("_med_ms_drift"), Round2(MedA2 - MedA1));

				const double Diff1 = MeanA1 - MeanB1;
				const double Diff2 = MeanA2 - MeanB2;
				const double PairSe = 0.5 * FMath::Abs(Diff1 - Diff2);
				double WithinVar = 0.0;
				for (int32 b = 0; b < 4; ++b)
				{
					const FHalfBlock& Blk = Step.Blocks[b];
					if (Blk.Count > 1)
					{
						const double BlkMean = Blk.Sum[m] / Blk.Count;
						const double Var = FMath::Max((Blk.SumSq[m] / Blk.Count) - BlkMean * BlkMean, 0.0);
						WithinVar += 0.25 * (Var / Blk.Count);
					}
				}
				SeVals[m] = FMath::Sqrt(PairSe * PairSe + WithinVar);
				DriftVals[m] = MeanA2 - MeanA1;
				Obj->SetNumberField(Prefix + TEXT("_ms_se"), Round2(SeVals[m]));
				Obj->SetNumberField(Prefix + TEXT("_ms_ci95"), Round2(1.96 * SeVals[m]));
				Obj->SetNumberField(Prefix + TEXT("_ms_drift"), Round2(DriftVals[m]));
			}
		}

		const double Low1Usual = Low1Of(Step.Blocks[0], Step.Blocks[3]);
		const double Low1Changed = Low1Of(Step.Blocks[1], Step.Blocks[2]);
		const double FrameUsual = Step.Blocks[0].Count + Step.Blocks[3].Count > 0 ? 0.5 * ((Step.Blocks[0].Count > 0 ? Step.Blocks[0].Sum[MFrame] / Step.Blocks[0].Count : 0.0) + (Step.Blocks[3].Count > 0 ? Step.Blocks[3].Sum[MFrame] / Step.Blocks[3].Count : 0.0)) : 0.0;
		const double FrameChanged = FrameUsual - SavedVals[MFrame];
		Obj->SetNumberField(TEXT("avg_fps_usual"), FrameUsual > 0.01 ? Round2(1000.0 / FrameUsual) : 0.0);
		Obj->SetNumberField(TEXT("avg_fps_changed"), FrameChanged > 0.01 ? Round2(1000.0 / FrameChanged) : 0.0);
		Obj->SetNumberField(TEXT("low_1_ms_usual"), Round2(Low1Usual));
		Obj->SetNumberField(TEXT("low_1_ms_changed"), Round2(Low1Changed));
		Obj->SetNumberField(TEXT("low_1_fps_usual"), Low1Usual > 0.01 ? Round2(1000.0 / Low1Usual) : 0.0);
		Obj->SetNumberField(TEXT("low_1_fps_changed"), Low1Changed > 0.01 ? Round2(1000.0 / Low1Changed) : 0.0);
		Obj->SetNumberField(TEXT("low_1_ms_saved"), Round2(Low1Usual - Low1Changed));
		if (Sw.Key == "PrepareCrowd" || FCString::Stricmp(Sw.Category, TEXT("CrowdWorkers")) == 0)
		{
			// Keep the two orders separate too. A warmer or busier second half can mask a regression.
			for (int32 b = 0; b < 4; ++b)
			{
				const FString Arm = b == 0 ? TEXT("a1") : b == 1 ? TEXT("b1") : b == 2 ? TEXT("b2") : TEXT("a2");
				for (int32 m = MFrame; m <= MGame; ++m)
				{
					TArray<float> Times = Step.Blocks[b].Samples[m];
					if (Times.IsEmpty()) continue;
					Times.Sort();
					Obj->SetNumberField(Arm + TEXT("_") + MetricNames[m] + TEXT("_p99_ms"),
						Round2(Times[FMath::Min(FMath::FloorToInt(Times.Num() * 0.99f), Times.Num() - 1)]));
				}
			}
		}

		FSummaryRow& Row = Rows.AddDefaulted_GetRef();
		Row.StepIdx = s;
		Row.FrameSaved = SavedVals[MFrame];
		Row.GameSaved = SavedVals[MGame];
		Row.DrawSaved = SavedVals[MDraw];
		Row.GpuSaved = SavedVals[MGpu];
		Row.MaxSaved = FMath::Max(FMath::Max(FMath::Abs(Row.FrameSaved), FMath::Abs(Row.GameSaved)), FMath::Max(FMath::Abs(Row.DrawSaved), FMath::Abs(Row.GpuSaved)));
		Row.JsonObj = Obj;

		UE_LOG(LogTemp, Display, TEXT("SpeedCompare %s [%s] %s (%s): med frame %+.2f (%.2f) | med game %+.2f | med draw %+.2f | med gpu %+.2f || avg frame %+.2f (+-%.2f) | game %+.2f | draw %+.2f | gpu %+.2f | unnamed %+.2f | dc %+.0f"),
			*SceneName, Sw.Category, Sw.Title, *Sw.Choices[Step.Choice].Text,
			MedSavedVals[MFrame], MedUsualVals[MFrame], MedSavedVals[MGame], MedSavedVals[MDraw], MedSavedVals[MGpu],
			Row.FrameSaved, 1.96 * SeVals[MFrame], Row.GameSaved, Row.DrawSaved, Row.GpuSaved, SavedVals[MUnnamed], SavedVals[MDrawCalls]);
	}

	// Sort JSON output by biggest impact on any pipeline stage (descending).
	Rows.Sort([](const FSummaryRow& A, const FSummaryRow& B) { return A.MaxSaved > B.MaxSaved; });
	TArray<TSharedPtr<FJsonValue>> JsonList;
	JsonList.Reserve(Rows.Num());
	for (const FSummaryRow& Row : Rows) JsonList.Add(MakeShared<FJsonValueObject>(Row.JsonObj));

	const TSharedPtr<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("scene"), SceneName);
	Root->SetNumberField(TEXT("block_seconds"), BlockSeconds);
	Root->SetNumberField(TEXT("count"), Rows.Num());
	{
		int32 OutResX = 1920, OutResY = 1080;
		FParse::Value(FCommandLine::Get(), TEXT("ResX="), OutResX);
		FParse::Value(FCommandLine::Get(), TEXT("ResY="), OutResY);
		if (GEngine && GEngine->GameViewport)
		{
			FVector2D VSize = FVector2D::ZeroVector;
			GEngine->GameViewport->GetViewportSize(VSize);
			if (VSize.X > 1.0 && VSize.Y > 1.0)
			{
				OutResX = FMath::RoundToInt(VSize.X);
				OutResY = FMath::RoundToInt(VSize.Y);
			}
		}
		const IConsoleVariable* CVarSp = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"));
		const IConsoleVariable* CVarRq = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.ResolutionQuality"));
		const IConsoleVariable* CVarTsr = IConsoleManager::Get().FindConsoleVariable(TEXT("r.TSR.History.ScreenPercentage"));
		const float ScreenPct = CVarSp ? CVarSp->GetFloat() : 0.f;
		const float ResQual = CVarRq ? CVarRq->GetFloat() : 0.f;
		const float TsrHistPct = CVarTsr ? CVarTsr->GetFloat() : 0.f;
		const float EffectivePct = ScreenPct > 0.f ? ScreenPct : ResQual;
		Root->SetNumberField(TEXT("res_x"), OutResX);
		Root->SetNumberField(TEXT("res_y"), OutResY);
		Root->SetNumberField(TEXT("screen_percentage"), Round2(ScreenPct));
		Root->SetNumberField(TEXT("resolution_quality"), Round2(ResQual));
		Root->SetNumberField(TEXT("tsr_history_pct"), Round2(TsrHistPct));
		Root->SetNumberField(TEXT("internal_res_x"), EffectivePct > 0.f ? FMath::RoundToInt(OutResX * EffectivePct / 100.f) : 0);
		Root->SetNumberField(TEXT("internal_res_y"), EffectivePct > 0.f ? FMath::RoundToInt(OutResY * EffectivePct / 100.f) : 0);
	}
	Root->SetArrayField(TEXT("compared"), JsonList);

	FString Text;
	FJsonSerializer::Serialize(Root.ToSharedRef(), TJsonWriterFactory<>::Create(&Text));
	const FString FileName = FString::Printf(TEXT("%s-%s-compare.json"), *Tag, *SceneName);
	const FString PrimaryFile = FPaths::ProjectSavedDir() / TEXT("SpeedTests") / FileName;
	FFileHelper::SaveStringToFile(Text, *PrimaryFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	if (FPaths::ShouldSaveToUserDir())
	{
		const FString LocalFile = FPaths::ProjectDir() / TEXT("Saved/SpeedTests") / FileName;
		if (FPaths::ConvertRelativePathToFull(LocalFile) != FPaths::ConvertRelativePathToFull(PrimaryFile))
			FFileHelper::SaveStringToFile(Text, *LocalFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	}
	UE_LOG(LogTemp, Display, TEXT("SpeedCompare %s: wrote %d sorted results to %s"), *SceneName, Rows.Num(), *PrimaryFile);
	Steps.Reset();
	ActiveBlock = INDEX_NONE;
	ActiveStep = INDEX_NONE;
}

// ---------------------------------------------------------------- F1 page: "What costs speed"

namespace SpeedPage
{
	// Use the saved choices themselves, so changing one line afterwards always takes effect.
	static void SetPictureGroup(bool bEnable, bool bDisableBloom)
	{
		const FSharedSettings::FHold Hold;
		for (FSpeedSwitch& Item : FSpeedSwitches::All())
		{
			if (Item.Key == "Bloom")
				FSpeedSwitches::Set(Item, bEnable && bDisableBloom ? 2 : 0);
			else if (Item.Key == "NaniteShading" || Item.Key == "NaniteFeedback" || Item.Key == "VsmRecvMask"
				|| Item.Key == "Water" || Item.Key == "WaterReflDown" || Item.Key == "WaterRefrDown")
				FSpeedSwitches::Set(Item, bEnable ? 1 : 0);
		}
	}

	static FTunePageMaker Page(TEXT("What costs speed"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		using namespace SpeedParts;
		UTunePanel* Me = &Panel;

		P.Action(TEXT("Live speed right now"), [] {}, [] { return LiveReadout; }).OnlyShown();
		P.Action(TEXT("Set current speed as baseline"), [] { bHasLiveBase = false; }, [] { return FString(TEXT("Enter")); });
		P.Switch(TEXT("Show live speed on screen"), "SpeedLiveMeter", [] { return bLiveMeter; }, [](bool bVal) { bLiveMeter = bVal; }).EveryCar();
		P.Action(TEXT("Reset every switch (as game comes)"), [] { FSpeedSwitches::ResetAll(); bHasLiveBase = false; });

		P.Action(TEXT("Try lighter Nanite, sun shadows and water with normal bloom"), [Me] { SetPictureGroup(true, false); Me->Save(); });
		P.Action(TEXT("Try the same picture with bloom off"), [Me] { SetPictureGroup(true, true); Me->Save(); });
		P.Action(TEXT("Reset just these seven picture settings"), [Me] { SetPictureGroup(false, false); Me->Save(); });

		const TArray<FSpeedSwitch>& Switches = FSpeedSwitches::All();
		for (int32 SwIdx = 0; SwIdx < Switches.Num(); ++SwIdx)
		{
			const FSpeedSwitch& Sw = Switches[SwIdx];
			P.Choice(Sw.Title, Sw.bPrice ? FName() : FName(*(TEXT("Speed") + Sw.Key.ToString())),
				[SwIdx]
				{
					TArray<FString> Out;
					for (const FSpeedSwitch::FChoice& Ch : FSpeedSwitches::All()[SwIdx].Choices) Out.Add(Ch.Text);
					return Out;
				},
				[SwIdx] { return FSpeedSwitches::All()[SwIdx].Now; },
				[SwIdx](int32 NewChoice) { FSpeedSwitches::Set(FSpeedSwitches::All()[SwIdx], NewChoice); }).Starts(0).EveryCar();
		}

		Panel.EveryFrame([Me](float Dt)
		{
			FSpeedSwitches::Tick(Me->World(), Dt);
			UpdateLiveMeter(*Me, Dt);
		});
	});
}
