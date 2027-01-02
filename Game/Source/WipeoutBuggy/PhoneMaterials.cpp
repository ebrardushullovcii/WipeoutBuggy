#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "MaterialDomain.h"
#include "MaterialShared.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionMaterialFunctionCall.h"
#include "Materials/MaterialFunctionInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"

/**
 * What fades on a phone is either there or gone, with a clean edge, in place of a pattern of dots. On the PC, leaves near the camera, whirlwinds and towers in the way fade
 * as dots (DitherTemporalAA), which its smoothing over several pictures blends. A phone's simple smoothing doesn't, and the dots only looked like noise.
 *
 * MSAA with alpha to coverage can fade them smoothly instead, that is Fades=2. The iPhone app crashed with MSAA as long as r.InstanceCulling.OcclusionCull was 1, because
 * that reads a depth which only exists inside the chip then. Whether 2 is cheaper than the simple smoothing has to be measured first.
 *
 * Only in memory, while cooking for iOS alone, and only with Fades=1 or 2 under [WipeoutBuggy.Picture] in IOSGame.ini. No file of the game changes.
 *   -PhoneMaterials=1   (or 2, with r.Mobile.AntiAliasing=3) the same in a game started from the editor
 */
namespace PhoneMaterials
{
	static int32 Count = 0;
	static bool bSamples = false; // alpha to coverage, for MSAA

	/** What goes into the dots, if this is where they come out. */
	static const FExpressionInput* Before(const FExpressionInput& In)
	{
		const UMaterialExpressionMaterialFunctionCall* Call = Cast<UMaterialExpressionMaterialFunctionCall>(In.Expression);
		if (!Call || !Call->MaterialFunction || Call->MaterialFunction->GetFName() != "DitherTemporalAA") return nullptr;
		for (const FFunctionExpressionInput& I : Call->FunctionInputs) if (I.Input.InputName == "Alpha Threshold" && I.Input.Expression) return &I.Input;
		return nullptr;
	}

	static bool Replace(FExpressionInput& In)
	{
		const FExpressionInput* From = Before(In);
		if (!From) return false;
		In.Connect(From->OutputIndex, From->Expression);
		In.SetMask(From->Mask, From->MaskR, From->MaskG, From->MaskB, From->MaskA);
		return true;
	}

	static void Soften(UMaterial* M, bool bTry)
	{
		if (M->BlendMode != BLEND_Masked || M->MaterialDomain != MD_Surface || M->bUseAlphaToCoverage) return;
		int32 Found = Replace(M->GetEditorOnlyData()->OpacityMask);
		for (UMaterialExpression* E : M->GetExpressions())
			if (E) for (FExpressionInputIterator It{ E }; It; ++It) Found += Replace(*It.Input);
		if (!Found && !bSamples) return; // cut-out leaves and nets have clean edges already
		M->bUseAlphaToCoverage = bSamples;
		if (Found) M->OpacityMaskClipValue = bSamples ? 0.05f : 0.5f;
		// Another material for Unreal, but the same one in every cook, so it's translated only once.
		M->StateId.A ^= 0x50484F4E; M->StateId.D ^= 0x46414445;
		M->UpdateCachedExpressionData();
		if (bTry)
		{
			FMaterialUpdateContext Update;
			Update.AddMaterial(M);
			M->ForceRecompileForRendering();
		}
		else M->ClearAllCachedCookedPlatformData();
		UE_LOG(LogTemp, Display, TEXT("PhoneMaterials: %s, %s (%d so far)"), *M->GetName(), bSamples ? TEXT("fades by samples") : TEXT("fades without dots"), ++Count);
	}

	static int32 CooksForPhone()
	{
		if (!IsRunningCookCommandlet()) return 0;
		ITargetPlatformManagerModule* Manager = GetTargetPlatformManager();
		if (!Manager) return 0;
		const TArray<ITargetPlatform*>& All = Manager->GetActiveTargetPlatforms();
		if (All.IsEmpty() || All.ContainsByPredicate([](const ITargetPlatform* P) { return P->IniPlatformName() != TEXT("IOS"); })) return 0;
		int32 Wanted = 0;
		FConfigCacheIni* Config = FConfigCacheIni::ForPlatform(TEXT("IOS"));
		return Config && Config->GetInt(TEXT("WipeoutBuggy.Picture"), TEXT("Fades"), Wanted, GGameIni) ? Wanted : 0;
	}

	static void Start()
	{
		int32 Try = 0;
		FParse::Value(FCommandLine::Get(), TEXT("PhoneMaterials="), Try);
		const bool bTry = Try > 0;
		const int32 Way = bTry ? Try : CooksForPhone();
		if (Way < 1) return;
		bSamples = Way == 2;
		UE_LOG(LogTemp, Display, TEXT("PhoneMaterials: on, %s"), bSamples ? TEXT("by samples") : TEXT("clean edges"));
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([bTry](const FEndLoadPackageContext& Loaded)
		{
			TArray<UMaterial*> Found; // all of them first, see PhoneMeshes.cpp
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				ForEachObjectWithPackage(Package, [&Found](UObject* O) { if (UMaterial* M = Cast<UMaterial>(O)) Found.Add(M); return true; }, false);
			}
			for (UMaterial* M : Found) Soften(M, bTry);
		});
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
