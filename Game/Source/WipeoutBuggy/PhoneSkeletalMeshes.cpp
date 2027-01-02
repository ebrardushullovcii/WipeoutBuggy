#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Engine/SkeletalMesh.h"
#include "HAL/IConsoleManager.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "PerPlatformProperties.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"
#include <initializer_list>

/**
 * Strips LOD0 on multi-LOD driver/rider USkeletalMesh assets during iOS cooks only,
 * without modifying any shared asset files (Windows cooks stay completely untouched).
 * Drivers and race riders have 5 LODs built with 0.5 cm error on LOD1 (imperceptible at the 8.4 m driving camera).
 * Lives in its own file so it never conflicts with PhoneMeshes.cpp edits on other branches.
 */
namespace PhoneSkeletalMeshes
{
	// Kill switch: set false to keep LOD0 on all driver/rider skeletal meshes.
	constexpr bool bStripDriverLod0 = true;

	static int32 CountStripped = 0;

	static bool StartsWithAny(const FString& Haystack, std::initializer_list<const TCHAR*> Prefixes)
	{
		for (const TCHAR* P : Prefixes) if (Haystack.StartsWith(P, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static bool IsDriverOrRider(const FString& Pkg)
	{
		return StartsWithAny(Pkg, {
			TEXT("/Game/Art/Drivers/"),
			TEXT("/Game/Art/Driver/"),
			TEXT("/Game/Art/Rider/"),
			TEXT("/Game/Art/Race/Riders/")
		});
	}

	static void Tune(USkeletalMesh* Skel, const FString& Pkg)
	{
		if (!bStripDriverLod0 || !IsDriverOrRider(Pkg)) return;
		if (Skel->GetLODNum() < 2 || Skel->GetMinLod().Default >= 1) return;

		Skel->SetMinLod(FPerPlatformInt(1));
		Skel->SetDisableBelowMinLodStripping(FPerPlatformBool(false));
		Skel->ClearAllCachedCookedPlatformData();
		++CountStripped;
		UE_LOG(LogTemp, Display, TEXT("PhoneSkeletalMeshes: stripped LOD0 on %s (%d LODs -> MinLod=1; %d total)"),
			*Skel->GetName(), Skel->GetLODNum(), CountStripped);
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
		if (bStripDriverLod0)
		{
			if (IConsoleVariable* StripSkel = IConsoleManager::Get().FindConsoleVariable(TEXT("r.SkeletalMesh.StripMinLodDataDuringCooking")))
			{
				StripSkel->Set(1, ECVF_SetByCode);
			}
		}
		UE_LOG(LogTemp, Display, TEXT("PhoneSkeletalMeshes: on (strip_driver_lod0=%d)"), int32(bStripDriverLod0));
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([](const FEndLoadPackageContext& Loaded)
		{
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				const FString Pkg = Package->GetName();
				ForEachObjectWithPackage(Package, [&Pkg](UObject* O)
				{
					if (USkeletalMesh* Skel = Cast<USkeletalMesh>(O)) Tune(Skel, Pkg);
					return true;
				}, false);
			}
		});
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
