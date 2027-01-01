#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "MeshDescription.h"
#include "PhoneCrowd.h"
#include "PhysicsEngine/BodySetup.h"
#include "StaticMeshResources.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"
#include <initializer_list>

/**
 * Phones have no Nanite and draw the plain model inside each Nanite model instead, which comes with every triangle.
 * While cooking for iOS, and only then, static meshes are trimmed in memory so no shared asset file changes and Windows cooks as before:
 *   1. Nanite solid meshes (>= 5k tris): build a lighter LOD1 and strip LOD0 while keeping full complex collision.
 *   2. Non-solid Nanite meshes (> 600 tris, including Auto fallback target): tighten fallback triangles to 25% (min 300 tris).
 *   3. Multi-LOD non-solid meshes (excluding player cars, signs with raised letters, Fin_GreatWave): strip LOD0 via MinLOD=1.
 *   4. Smaller vertex/index data: disable lightmap UVs (static lighting is off), high-precision tangents, ray tracing, distance fields,
 *      and reversed index buffers on non-mirrored visual folders (keeps full-precision UVs where assets explicitly use them for VAT/waves).
 *   5. Unused Chaos TriMesh collision: strip cooked collision only on strictly whitelisted purely-visual NoCollision folders (never touches
 *      CTF_UseComplexAsSimple, map/race geometry, InTheWay camera-fade pieces, or simple collision shapes; simple-only meshes switch
 *      CTF_UseDefault -> CTF_UseSimpleAsComplex to keep simple shapes while skipping the unused TriMesh BVH).
 *   -PhoneMeshes   previews visual mesh thinning in a game started from the editor (with -es31).
 */
namespace PhoneMeshes
{
	constexpr float Share = 0.25f;      // of all triangles
	constexpr float Least = 300.f;      // but never fewer than about this many
	constexpr float GroundShare = 0.2f, SolidShare = 0.5f; // of the ground, and of other big solid things like the lighthouse
	constexpr uint32 SolidFrom = 5000;  // triangles. Below that a solid thing stays as it is
	constexpr uint32 GroundFrom = 100000; // so big that it's the ground, and that throws no shadow on phones
	constexpr uint32 NaniteThinFrom = 600;
	static int32 CountNanite = 0, CountLod0 = 0, CountVerts = 0, CountNoCol = 0, CountSimpleOnly = 0;

	static bool HasAny(const FString& Haystack, std::initializer_list<const TCHAR*> Needles)
	{
		for (const TCHAR* N : Needles) if (Haystack.Contains(N, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static bool StartsWithAny(const FString& Haystack, std::initializer_list<const TCHAR*> Prefixes)
	{
		for (const TCHAR* P : Prefixes) if (Haystack.StartsWith(P, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static uint32 Triangles(const UStaticMesh* Mesh)
	{
		if (Mesh->GetNumSourceModels() < 1) return 0;
		const uint32 Known = Mesh->GetSourceModel(0).CacheMeshDescriptionTrianglesCount;
		return Known == MAX_uint32 ? 0 : Known;
	}

	static bool IsProtectedVisualDetail(const FString& Pkg, const FString& Name)
	{
		// Keep LOD0 on player's own cars and close-up pickups/items (chests, XP stars), plus raised-letter signs and paint-driven waves.
		if (StartsWithAny(Pkg, { TEXT("/Game/Art/Car/"), TEXT("/Game/Art/Cars/"), TEXT("/Game/Art/One/car/"), TEXT("/Game/Art/Items/") })) return true;
		if (Name.Equals(TEXT("Fin_GreatWave"), ESearchCase::IgnoreCase)) return true;
		return HasAny(Name, {
			TEXT("Sign"), TEXT("Board"), TEXT("Score"), TEXT("GhostPrice_"), TEXT("Critics"),
			TEXT("Barry"), TEXT("Queue"), TEXT("Quartet"), TEXT("Toll"), TEXT("Pennant"),
			TEXT("Word"), TEXT("Card"), TEXT("Hat_"), TEXT("BigCheese"), TEXT("StartNow"),
			TEXT("StandToday"), TEXT("SoapSurfer"), TEXT("RideRing"), TEXT("LiftFridge"),
			TEXT("DamLeak"), TEXT("DamBurst"), TEXT("PlugholeToys"), TEXT("PipeTub"),
			TEXT("Sweeper"), TEXT("Ice_Cube_"), TEXT("Ski_Pupil_"), TEXT("Combine"), TEXT("Kelvin_Job")
		});
	}

	static bool IsVisualOnlyNoCollisionFolder(const FString& Pkg)
	{
		// Strictly whitelisted folders whose static meshes are rendered with NoCollision everywhere (InstancePool / BuggyPawn visual meshes).
		// Excludes /Game/Art/Map/, /Game/Art/Maps/, /Game/Art/Race/Tracks/, /Game/Art/Plants/, /Game/Art/Tank/ (grounds, walls, InTheWay, hulls).
		return StartsWithAny(Pkg, {
			TEXT("/Game/Art/Crowd/"),
			TEXT("/Game/Art/Towers/"),
			TEXT("/Game/Art/TowerSkins/"),
			TEXT("/Game/Art/Merged/"),
			TEXT("/Game/Art/Props/"),
			TEXT("/Game/Art/Cars/"),
			TEXT("/Game/Art/Car/"),
			TEXT("/Game/Art/One/car/"),
			TEXT("/Game/Art/Race/Rivals/"),
			TEXT("/Game/Art/Race/Items/"),
			TEXT("/Game/Art/Race/Seagull/"),
			TEXT("/Game/Art/Items/"),
			TEXT("/Game/Art/Pieces/"),
			TEXT("/Game/Art/Water/")
		});
	}

	static bool IsNonMirroredFolder(const FString& Pkg)
	{
		// Instanced/pooled meshes that never use negative scale (maps, race tracks and cars can mirror parts).
		return StartsWithAny(Pkg, {
			TEXT("/Game/Art/Crowd/"),
			TEXT("/Game/Art/Towers/"),
			TEXT("/Game/Art/TowerSkins/"),
			TEXT("/Game/Art/Merged/"),
			TEXT("/Game/Art/Props/"),
			TEXT("/Game/Art/Items/"),
			TEXT("/Game/Art/Pieces/")
		});
	}

	static bool NameLooksSolid(const FString& Name)
	{
		return HasAny(Name, {
			TEXT("_Solid"), TEXT("_Col_"), TEXT("Solid"), TEXT("Ground"), TEXT("Track"),
			TEXT("Wall"), TEXT("Ramp"), TEXT("Bridge"), TEXT("Tank"), TEXT("Gate"),
			TEXT("Find_"), TEXT("Show_")
		});
	}

	/** A cook has already prepared the full version for the phone by now and would keep it. So that one goes, and the cook makes the lighter one. The shape for driving comes from the PC's version, which stays. */
	static void Renew(UStaticMesh* Mesh, bool bBuild)
	{
		if (bBuild) { Mesh->Build(true); return; }
		FStaticMeshRenderData* Data = Mesh->GetRenderData();
		if (!Data) return;
		Mesh->ClearAllCachedCookedPlatformData();
		Data->SupportedPlatforms.Empty();
	}

	static bool LightenSolid(UStaticMesh* Mesh)
	{
		const uint32 Known = Triangles(Mesh);
		if (Known < SolidFrom || Mesh->GetNumSourceModels() != 1) return false;
		const float Part = Known >= GroundFrom ? GroundShare : SolidShare;
		Mesh->SetNumSourceModels(2);
		FStaticMeshSourceModel& Light = Mesh->GetSourceModel(1);
		Light.BuildSettings = Mesh->GetSourceModel(0).BuildSettings;
		Light.ReductionSettings.BaseLODModel = 0;
		Light.ReductionSettings.PercentTriangles = Part;
		// The ground is painted by the colors in its corners.
		Light.ReductionSettings.VertexColorImportance = EMeshFeatureImportance::High;
		Light.ReductionSettings.SilhouetteImportance = EMeshFeatureImportance::High;
		for (int32 i = 0; i < Mesh->GetSectionInfoMap().GetSectionNumber(0); ++i)
		{
			FMeshSectionInfo Info = Mesh->GetSectionInfoMap().Get(0, i);
			if (Known >= GroundFrom) Info.bCastShadow = false;
			Mesh->GetSectionInfoMap().Set(1, i, Info);
			Mesh->GetOriginalSectionInfoMap().Set(1, i, Info);
		}
		Mesh->SetMinLOD(FPerPlatformInt(1));
		++CountNanite;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: solid %s, %d triangles, draws %.0f %% of them (%d nanite so far)"), *Mesh->GetName(), int32(Known), Part * 100.f, CountNanite);
		return true;
	}

	/** The crowd, see PhoneCrowd.h. What only comes in one version gets a second one here, and Crowd.cpp picks it. */
	static bool LightenCrowd(UStaticMesh* Mesh, const FString& Pkg)
	{
		if (Mesh->GetNumSourceModels() != 1 || !Pkg.StartsWith(TEXT("/Game/Art/Crowd/"))) return false;
		const FString Name = Mesh->GetName(), Bare = Pkg.LeftChop(1);
		const int32 Stored = int32(Triangles(Mesh)), Known = Stored ? Stored : MAX_int32 / 8;
		int32 Want = FPhoneCrowd::Wanted(Name, Known), Far = 0;
		if (!Want && FPhoneCrowd::On())
		{
			if (Name.EndsWith(TEXT("_2")) && Known < 1500 && !FPackageName::DoesPackageExist(Bare + TEXT("3")) && FPackageName::DoesPackageExist(Bare + TEXT("0"))) Far = FPhoneCrowd::Far;
			// The giant, the van and the king come with 60,000 to 90,000 triangles and nothing lighter. The other bosses have 16,000 and 5,000 from a little farther away.
			else if (Name.EndsWith(TEXT("_0")) && Known > 30000 && !FPackageName::DoesPackageExist(Bare + TEXT("1"))) { Want = FPhoneCrowd::Boss; Far = FPhoneCrowd::FarBoss; }
		}
		if (!Want && !Far) return false;
		FMeshDescription* Shape = Mesh->GetMeshDescription(0);
		if (!Shape) return false;
		const int32 Was = Shape->Triangles().Num();
		int32 Is = Was, IsFar = 0;
		UStaticMesh::FCommitMeshDescriptionParams Quiet;
		Quiet.bMarkPackageDirty = false;
		Mesh->GetSourceModel(0).BuildSettings.bRecomputeNormals = false; // the reduced ones bring their own
		if (Want)
		{
			Is = FPhoneCrowd::Lighten(*Shape, Want);
			Mesh->CommitMeshDescription(0, Quiet);
		}
		if (Far)
		{
			FMeshDescription Light = *Mesh->GetMeshDescription(0);
			IsFar = FPhoneCrowd::Lighten(Light, Far);
			Mesh->SetNumSourceModels(2);
			Mesh->GetSourceModel(1).BuildSettings = Mesh->GetSourceModel(0).BuildSettings;
			Mesh->CreateMeshDescription(1, MoveTemp(Light));
			Mesh->CommitMeshDescription(1, Quiet);
			for (int32 i = 0; i < Mesh->GetSectionInfoMap().GetSectionNumber(0); ++i)
			{
				Mesh->GetSectionInfoMap().Set(1, i, Mesh->GetSectionInfoMap().Get(0, i));
				Mesh->GetOriginalSectionInfoMap().Set(1, i, Mesh->GetOriginalSectionInfoMap().Get(0, i));
			}
			Mesh->bAutoComputeLODScreenSize = false;
			Mesh->GetSourceModel(0).ScreenSize = FPerPlatformFloat(1.f);
			Mesh->GetSourceModel(1).ScreenSize = FPerPlatformFloat(.35f);
		}
		++CountNanite;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: crowd %s, %d triangles, now %d, far %d"), *Name, Was, Is, IsFar);
		return true;
	}

	static bool LightenNaniteFallback(UStaticMesh* Mesh, const FString& Pkg, const FString& Name)
	{
		if (Mesh->GetNumSourceModels() < 1 || IsProtectedVisualDetail(Pkg, Name)) return false;
		const uint32 Known = Triangles(Mesh);
		if (Known > 0 && Known < NaniteThinFrom) return false;

		FMeshNaniteSettings Now = Mesh->GetNaniteSettings();
		const float Wanted = Known == 0 ? Share : FMath::Clamp(Least / float(Known), Share, 1.f);
		if (Now.FallbackTarget == ENaniteFallbackTarget::PercentTriangles && Now.FallbackPercentTriangles <= Wanted)
		{
			return false;
		}
		Now.FallbackTarget = ENaniteFallbackTarget::PercentTriangles;
		Now.FallbackPercentTriangles = Wanted;
		Mesh->SetNaniteSettings(Now);
		++CountNanite;
		return true;
	}

	static void Tune(UStaticMesh* Mesh, const FString& Pkg, bool bBuild)
	{
		const FString Name = Mesh->GetName();
		UBodySetup* Body = Mesh->GetBodySetup();
		const bool bComplexSolid = Body && Body->GetCollisionTraceFlag() == CTF_UseComplexAsSimple;
		const bool bCrowd = LightenCrowd(Mesh, Pkg);
		bool bRenderChanged = bCrowd;

		// 1 & 2. Nanite meshes: lighten solid meshes via LOD1, and tighten non-solid fallback meshes (including Auto fallback).
		if (Mesh->IsNaniteEnabled())
		{
			if (bComplexSolid) bRenderChanged |= LightenSolid(Mesh);
			else bRenderChanged |= LightenNaniteFallback(Mesh, Pkg, Name);
		}

		// 3. Strip LOD0 on multi-LOD non-solid meshes where the phone never shows LOD0 (keeps player car & raised-letter signs at LOD0).
		if (!bCrowd && !bComplexSolid && Mesh->GetNumSourceModels() >= 2 && Mesh->GetMinLOD().Default < 1 && !IsProtectedVisualDetail(Pkg, Name))
		{
			Mesh->SetMinLOD(FPerPlatformInt(1));
			bRenderChanged = true;
			++CountLod0;
		}

		// 4. Smaller vertex/index data, no lightmap UVs, no ray tracing, no distance fields.
		if (!bBuild)
		{
			if (Mesh->bSupportRayTracing)
			{
				Mesh->bSupportRayTracing = false;
				bRenderChanged = true;
			}
			const bool bDropReversed = IsNonMirroredFolder(Pkg);
			bool bVertsChanged = false;
			for (int32 i = 0; i < Mesh->GetNumSourceModels(); ++i)
			{
				FMeshBuildSettings& Build = Mesh->GetSourceModel(i).BuildSettings;
				if (Build.bGenerateLightmapUVs) { Build.bGenerateLightmapUVs = false; bVertsChanged = true; }
				if (Build.bUseHighPrecisionTangentBasis) { Build.bUseHighPrecisionTangentBasis = false; bVertsChanged = true; }
				if (Build.DistanceFieldResolutionScale > 0.f) { Build.DistanceFieldResolutionScale = 0.f; bVertsChanged = true; }
				if (bDropReversed && Build.bBuildReversedIndexBuffer) { Build.bBuildReversedIndexBuffer = false; bVertsChanged = true; }
			}
			if (bVertsChanged)
			{
				bRenderChanged = true;
				++CountVerts;
			}
		}

		// 5. Strip unused Chaos TriMesh collision on cook (never touches CTF_UseComplexAsSimple, map/race geometry, or simple shapes).
		if (!bBuild && Body && !bComplexSolid)
		{
			const int32 SimpleCount = Body->AggGeom.GetElementCount();
			if (SimpleCount > 0)
			{
				if (Body->CollisionTraceFlag == CTF_UseDefault)
				{
					Body->CollisionTraceFlag = CTF_UseSimpleAsComplex;
					Body->InvalidatePhysicsData();
					++CountSimpleOnly;
				}
			}
			else if (IsVisualOnlyNoCollisionFolder(Pkg) && !NameLooksSolid(Name) && !Body->bNeverNeedsCookedCollisionData)
			{
				Body->bNeverNeedsCookedCollisionData = true;
				Body->ClearPhysicsMeshes();
				Body->InvalidatePhysicsData();
				++CountNoCol;
			}
		}

		if (bRenderChanged)
		{
			Renew(Mesh, bBuild);
		}

		const int32 Total = CountNanite + CountLod0 + CountVerts + CountNoCol + CountSimpleOnly;
		if (Total > 0 && Total % 1000 == 0)
		{
			UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: progress nanite=%d lod0_stripped=%d verts=%d no_col=%d simple_only=%d"),
				CountNanite, CountLod0, CountVerts, CountNoCol, CountSimpleOnly);
		}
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
		const bool bTry = FParse::Param(FCommandLine::Get(), TEXT("PhoneMeshes"));
		if (!bTry && !CooksForPhone()) return;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: on"));
		// Leaves the full version of stripped LOD0s out of the package. Solid collision shapes stay stored on their own.
		if (!bTry)
		{
			if (IConsoleVariable* Strip = IConsoleManager::Get().FindConsoleVariable(TEXT("r.StaticMesh.StripMinLodDataDuringCooking"))) Strip->Set(1, ECVF_SetByCode);
			if (IConsoleVariable* StripSkel = IConsoleManager::Get().FindConsoleVariable(TEXT("r.SkeletalMesh.StripMinLodDataDuringCooking"))) StripSkel->Set(1, ECVF_SetByCode);
		}
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([bTry](const FEndLoadPackageContext& Loaded)
		{
			// All of them first: making one lighter creates objects, and Unreal stops the game when that happens while its list is being read.
			TArray<TPair<UStaticMesh*, FString>> Found;
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				const FString Pkg = Package->GetName();
				ForEachObjectWithPackage(Package, [&Found, &Pkg](UObject* O) { if (UStaticMesh* Mesh = Cast<UStaticMesh>(O)) Found.Emplace(Mesh, Pkg); return true; }, false);
			}
			for (const TPair<UStaticMesh*, FString>& Entry : Found) Tune(Entry.Key, Entry.Value, bTry);
		});
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
