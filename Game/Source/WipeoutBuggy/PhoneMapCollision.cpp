#if WITH_EDITOR
#include "CoreMinimal.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Level.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "PhysicsEngine/BodySetup.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"
#include <initializer_list>

/**
 * Strips unused Chaos TriMesh collision from map-private scenery/visual-road meshes (/Game/Art/Race/Tracks/ and /Game/Art/Maps/)
 * during iOS cooks ONLY after verifying in the actual loaded .umap that EVERY component referencing the mesh has
 * ECollisionEnabled::NoCollision (and is not eligible for UInTheWay camera-fade queries, CTF_UseComplexAsSimple, or simple hulls).
 *
 * Lives in its own file so it never conflicts with PhoneMeshes.cpp edits on other branches, and has a single kill switch below.
 */
namespace PhoneMapCollision
{
	// Kill switch: set false to disable map/race .umap-verified NoCollision stripping.
	constexpr bool bStripMapNoCol = true;

	static TSet<FName> EverCollides;
	static TSet<FName> StrippedPackages;
	static int32 TotalStripped = 0;

	/** True only when the AssetRegistry is ready and lists WorldPkgName as the sole package referencing MeshPkgName. */
	static bool HasOnlyThisReferencer(FName MeshPkgName, FName WorldPkgName)
	{
		const IAssetRegistry* Reg = IAssetRegistry::Get();
		if (!Reg || Reg->IsLoadingAssets()) return false;
		TArray<FName> Referencers;
		if (!Reg->GetReferencers(MeshPkgName, Referencers, UE::AssetRegistry::EDependencyCategory::Package))
		{
			return false;
		}
		bool bSeenWorld = false;
		for (const FName Ref : Referencers)
		{
			if (Ref == WorldPkgName) bSeenWorld = true;
			else if (Ref != MeshPkgName) return false;
		}
		return bSeenWorld;
	}

	static bool HasAny(const FString& Haystack, std::initializer_list<const TCHAR*> Needles)
	{
		for (const TCHAR* N : Needles) if (Haystack.Contains(N, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static bool IsMapPrivateMesh(const FString& Pkg)
	{
		return Pkg.StartsWith(TEXT("/Game/Art/Race/Tracks/"), ESearchCase::IgnoreCase)
			|| Pkg.StartsWith(TEXT("/Game/Art/Maps/"), ESearchCase::IgnoreCase)
			|| Pkg.StartsWith(TEXT("/Game/Art/Map/"), ESearchCase::IgnoreCase);
	}

	static bool NameLooksSolid(const FString& Name)
	{
		return HasAny(Name, {
			TEXT("_Solid"), TEXT("_Col_"), TEXT("Solid"), TEXT("Ground"), TEXT("Headlands"),
			TEXT("Track"), TEXT("Wall"), TEXT("Ramp"), TEXT("Bridge"), TEXT("Tank"),
			TEXT("Gate"), TEXT("Find_"), TEXT("Show_")
		});
	}

	/** Mirrors UInTheWay::Fits so camera-fade roofs keep their query collision intact. */
	static bool MatchesInTheWay(const UStaticMeshComponent* Comp, const UStaticMesh* Mesh)
	{
		if (Comp->GetClass() != UInstancedStaticMeshComponent::StaticClass()) return false;
		const UInstancedStaticMeshComponent* ISM = static_cast<const UInstancedStaticMeshComponent*>(Comp);
		if (ISM->GetInstanceCount() != 1 || Comp->GetNumOverrideMaterials() > 0) return false;
		const FVector Size = Mesh->GetBoundingBox().GetSize();
		if (Size.GetMax() < 600. || Size.GetMax() > 6000. || Size.Z < 300.) return false;
		const int32 NumMats = Comp->GetNumMaterials();
		if (NumMats <= 0) return false;
		for (int32 i = 0; i < NumMats; ++i)
		{
			UMaterialInterface* Paint = Comp->GetMaterial(i);
			const UMaterial* Base = Paint ? Paint->GetBaseMaterial() : nullptr;
			if (!Base || Base->GetFName() != FName(TEXT("M_Painted"))) return false;
		}
		return true;
	}

	static void AuditWorld(UWorld* World)
	{
		if (!bStripMapNoCol || !World || !World->PersistentLevel) return;
		UPackage* WorldPkg = World->GetOutermost();
		if (!WorldPkg) return;
		const FName WorldPkgName = WorldPkg->GetFName();

		TSet<UStaticMesh*> CollidesInWorld;
		TSet<UStaticMesh*> CandidateNoCol;

		for (AActor* Actor : World->PersistentLevel->Actors)
		{
			if (!Actor) continue;
			TInlineComponentArray<UStaticMeshComponent*> Comps(Actor);
			for (UStaticMeshComponent* Comp : Comps)
			{
				if (!Comp) continue;
				UStaticMesh* Mesh = Comp->GetStaticMesh();
				if (!Mesh) continue;
				UPackage* MeshPkg = Mesh->GetOutermost();
				if (!MeshPkg) continue;
				const FName PkgFName = MeshPkg->GetFName();
				const FString PkgStr = PkgFName.ToString();

				if (Comp->GetCollisionEnabled() != ECollisionEnabled::NoCollision || MatchesInTheWay(Comp, Mesh))
				{
					CollidesInWorld.Add(Mesh);
					EverCollides.Add(PkgFName);
					if (StrippedPackages.Remove(PkgFName) > 0)
					{
						if (UBodySetup* Body = Mesh->GetBodySetup())
						{
							if (Body->bNeverNeedsCookedCollisionData)
							{
								Body->bNeverNeedsCookedCollisionData = false;
								Body->InvalidatePhysicsData();
								UE_LOG(LogTemp, Warning, TEXT("PhoneMapCollision: %s restored collision on %s"),
									*World->GetName(), *PkgStr);
							}
						}
					}
				}
				else if (IsMapPrivateMesh(PkgStr))
				{
					CandidateNoCol.Add(Mesh);
				}
			}
		}

		int32 StrippedHere = 0;
		for (UStaticMesh* Mesh : CandidateNoCol)
		{
			if (CollidesInWorld.Contains(Mesh)) continue;
			UPackage* MeshPkg = Mesh->GetOutermost();
			if (!MeshPkg) continue;
			const FName PkgFName = MeshPkg->GetFName();
			if (EverCollides.Contains(PkgFName)) continue;
			if (NameLooksSolid(Mesh->GetName())) continue;
			if (!HasOnlyThisReferencer(PkgFName, WorldPkgName)) continue;

			UBodySetup* Body = Mesh->GetBodySetup();
			if (!Body) continue;
			if (Body->GetCollisionTraceFlag() == CTF_UseComplexAsSimple) continue;
			if (Body->AggGeom.GetElementCount() > 0) continue;

			if (!Body->bNeverNeedsCookedCollisionData)
			{
				Body->bNeverNeedsCookedCollisionData = true;
				Body->ClearPhysicsMeshes();
				Body->InvalidatePhysicsData();
				StrippedPackages.Add(PkgFName);
				++StrippedHere;
				++TotalStripped;
			}
		}

		UE_LOG(LogTemp, Display, TEXT("PhoneMapCollision: %s stripped %d verified-NoCollision meshes (kept %d colliding; %d total)"),
			*World->GetName(), StrippedHere, CollidesInWorld.Num(), TotalStripped);
	}

	static bool CooksForPhone()
	{
		if (!IsRunningCookCommandlet()) return false;
		ITargetPlatformManagerModule* Manager = GetTargetPlatformManager();
		if (!Manager) return false;
		const TArray<ITargetPlatform*>& All = Manager->GetActiveTargetPlatforms();
		// Never when Windows is cooked in the same run.
		return All.Num() > 0 && !All.ContainsByPredicate([](const ITargetPlatform* P) { return P->IniPlatformName() != TEXT("IOS"); });
	}

	static void Start()
	{
		if (!CooksForPhone()) return;
		UE_LOG(LogTemp, Display, TEXT("PhoneMapCollision: on (strip=%d)"), int32(bStripMapNoCol));
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([](const FEndLoadPackageContext& Loaded)
		{
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/Maps/"))) continue;
				ForEachObjectWithPackage(Package, [](UObject* O)
				{
					if (UWorld* World = Cast<UWorld>(O)) AuditWorld(World);
					return true;
				}, false);
			}
		});
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
