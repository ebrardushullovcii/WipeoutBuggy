#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "MeshDescription.h"
#include "PhoneCrowd.h"
#include "PhysicsEngine/BodySetup.h"
#include "StaticMeshResources.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"

/**
 * Phones have no Nanite and draw the plain model inside each Nanite model instead, which comes with every triangle.
 * While cooking for iOS, and only then, that one gets lighter. It only changes in memory, so no file of the game changes and Windows cooks as before.
 *   -PhoneMeshes   does the same in a game started from the editor, to look at it on a PC (with -es31)
 * What something can drive or stand on keeps its full shape for that. Only what is drawn gets lighter: a second version with fewer triangles, and the phone never shows the first.
 * The Coast's ground alone was 1.09 million triangles, drawn for the picture and again for the shadow: nearly everything a phone had to draw.
 */
namespace PhoneMeshes
{
	constexpr float Share = 0.25f;     // of all triangles
	constexpr float Least = 300.f;     // but never fewer than about this many
	constexpr float GroundShare = 0.2f, SolidShare = 0.5f; // of the ground, and of other big solid things like the lighthouse
	constexpr uint32 SolidFrom = 5000;  // triangles. Below that a solid thing stays as it is
	constexpr uint32 GroundFrom = 100000; // so big that it's the ground, and that throws no shadow on phones
	static int32 Count = 0;

	static uint32 Triangles(const UStaticMesh* Mesh)
	{
		const uint32 Known = Mesh->GetSourceModel(0).CacheMeshDescriptionTrianglesCount;
		return Known == MAX_uint32 ? 0 : Known;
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

	static void LightenSolid(UStaticMesh* Mesh, bool bBuild)
	{
		const uint32 Known = Triangles(Mesh);
		if (Known < SolidFrom || Mesh->GetNumSourceModels() != 1) return;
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
		Renew(Mesh, bBuild);
		++Count;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: %s, %d triangles, draws %.0f %% of them (%d models so far)"), *Mesh->GetName(), int32(Known), Part * 100.f, Count);
	}

	/** The surfers farthest away, see PhoneCrowd.h. */
	static bool LightenCrowd(UStaticMesh* Mesh, bool bBuild)
	{
		if (Mesh->GetNumSourceModels() != 1 || !Mesh->GetPathName().StartsWith(TEXT("/Game/Art/Crowd/"))) return false;
		const int32 Want = FPhoneCrowd::Wanted(Mesh->GetName(), int32(Triangles(Mesh)));
		if (!Want) return false;
		FMeshDescription* Shape = Mesh->GetMeshDescription(0);
		if (!Shape) return false;
		const int32 Was = Shape->Triangles().Num(), Is = FPhoneCrowd::Lighten(*Shape, Want);
		UStaticMesh::FCommitMeshDescriptionParams Quiet;
		Quiet.bMarkPackageDirty = false;
		Mesh->CommitMeshDescription(0, Quiet);
		// The bones' numbers must arrive exactly, and the shading is ours.
		FMeshBuildSettings& How = Mesh->GetSourceModel(0).BuildSettings;
		How.bRecomputeNormals = false;
		Renew(Mesh, bBuild);
		++Count;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: %s, %d triangles, now %d (%d models so far)"), *Mesh->GetName(), Was, Is, Count);
		return true;
	}

	static void Lighten(UStaticMesh* Mesh, bool bBuild)
	{
		if (LightenCrowd(Mesh, bBuild)) return;
		if (!Mesh->IsNaniteEnabled()) return;
		const UBodySetup* Body = Mesh->GetBodySetup();
		if (Body && Body->GetCollisionTraceFlag() == CTF_UseComplexAsSimple) { LightenSolid(Mesh, bBuild); return; }
		FMeshNaniteSettings Now = Mesh->GetNaniteSettings();
		if (Now.FallbackTarget != ENaniteFallbackTarget::PercentTriangles || Now.FallbackPercentTriangles <= Share || Mesh->GetNumSourceModels() < 1) return;
		const uint32 Known = Triangles(Mesh);
		const float Wanted = Known == 0 ? Share : FMath::Clamp(Least / float(Known), Share, 1.f);
		if (Wanted >= Now.FallbackPercentTriangles) return;
		Now.FallbackPercentTriangles = Wanted;
		Mesh->SetNaniteSettings(Now);
		Renew(Mesh, bBuild);
		++Count;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: %s, %d triangles, now %.0f %% of them (%d models so far)"), *Mesh->GetName(), int32(Known), Wanted * 100.f, Count);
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
		// Leaves the full version of solid things out of the package. Their shape for driving is stored on its own.
		if (!bTry) if (IConsoleVariable* Strip = IConsoleManager::Get().FindConsoleVariable(TEXT("r.StaticMesh.StripMinLodDataDuringCooking"))) Strip->Set(1, ECVF_SetByCode);
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([bTry](const FEndLoadPackageContext& Loaded)
		{
			// All of them first: making one lighter creates objects, and Unreal stops the game when that happens while its list is being read.
			TArray<UStaticMesh*> Found;
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				ForEachObjectWithPackage(Package, [&Found](UObject* O) { if (UStaticMesh* Mesh = Cast<UStaticMesh>(O)) Found.Add(Mesh); return true; }, false);
			}
			for (UStaticMesh* Mesh : Found) Lighten(Mesh, bTry);
		});
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
