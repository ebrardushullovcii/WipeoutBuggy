#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "MaterialDomain.h"
#include "MaterialShared.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionMaterialFunctionCall.h"
#include "Materials/MaterialExpressionSceneDepth.h"
#include "Materials/MaterialExpressionSceneDepthWithoutWater.h"
#include "Materials/MaterialExpressionSingleLayerWaterMaterialOutput.h"
#include "Materials/MaterialFunctionInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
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
	static bool bPhoneWater = false; // opaque FloorMap sea + SceneDepth-free mist (no TBDR SceneColor/SceneDepth copy)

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

	static void CommitMaterial(UMaterial* M, uint32 SaltA, uint32 SaltD, bool bTry)
	{
		// Another material for Unreal, but the same one in every cook, so it's translated only once.
		M->StateId.A ^= SaltA; M->StateId.D ^= SaltD;
		M->UpdateCachedExpressionData();
		if (bTry)
		{
			FMaterialUpdateContext Update;
			Update.AddMaterial(M);
			M->ForceRecompileForRendering();
		}
		else M->ClearAllCachedCookedPlatformData();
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
		CommitMaterial(M, 0x50484F4E, 0x46414445, bTry);
		UE_LOG(LogTemp, Display, TEXT("PhoneMaterials: %s, %s (%d so far)"), *M->GetName(), bSamples ? TEXT("fades by samples") : TEXT("fades without dots"), ++Count);
	}

	/** Rewrites M_Sea from SingleLayerWater + SceneDepthWithoutWater to opaque DefaultLit using FloorMap depth so iOS avoids SceneColor/SceneDepth TBDR copies. */
	static void PhoneSea(UMaterial* M, bool bTry)
	{
		if (M->GetFName() != "M_Sea" || !M->GetShadingModels().HasShadingModel(MSM_SingleLayerWater)) return;
		FString SharedCode, PhoneCode;
		const FString ShaderDir = FPaths::ProjectDir() / TEXT("Tools/shaders");
		if (!FFileHelper::LoadFileToString(SharedCode, *(ShaderDir / TEXT("sea_shared.hlsl"))) ||
			!FFileHelper::LoadFileToString(PhoneCode, *(ShaderDir / TEXT("sea_phone.hlsl"))))
		{
			UE_LOG(LogTemp, Error, TEXT("PhoneMaterials: missing sea_shared.hlsl or sea_phone.hlsl in %s; leaving M_Sea unchanged"), *ShaderDir);
			return;
		}
		UMaterialExpressionCustom* LookNode = nullptr;
		TArray<UMaterialExpression*> Drop;
		for (UMaterialExpression* E : M->GetExpressions())
		{
			if (!E) continue;
			if (E->IsA<UMaterialExpressionSingleLayerWaterMaterialOutput>() || E->IsA<UMaterialExpressionSceneDepthWithoutWater>())
			{
				Drop.Add(E);
			}
			else if (UMaterialExpressionCustom* Custom = Cast<UMaterialExpressionCustom>(E))
			{
				if (Custom->Inputs.ContainsByPredicate([](const FCustomInput& I) { return I.InputName == "SceneZ"; })) LookNode = Custom;
			}
		}
		if (!LookNode)
		{
			UE_LOG(LogTemp, Warning, TEXT("PhoneMaterials: M_Sea has no SceneZ custom node; leaving unchanged"));
			return;
		}
		LookNode->Inputs.RemoveAll([](const FCustomInput& I) { return I.InputName == "SceneZ"; });
		LookNode->Code = SharedCode + TEXT("\n") + PhoneCode;
		LookNode->Description = TEXT("sea_phone.hlsl");
		M->GetEditorOnlyData()->Opacity.Expression = nullptr;
		for (UMaterialExpression* E : Drop) M->GetExpressionCollection().RemoveExpression(E);
		M->SetShadingModel(MSM_DefaultLit);
		M->BlendMode = BLEND_Opaque;
		CommitMaterial(M, 0x50485345, 0x41574154, bTry);
		UE_LOG(LogTemp, Display, TEXT("PhoneMaterials: M_Sea -> opaque FloorMap phone sea (no SingleLayerWater, no SceneDepth/SceneColor copy)"));
	}

	/** Removes the SceneDepth read from M_Mist so no translucent particle/beam forces a scene-depth resolve on phones. */
	static void PhoneMist(UMaterial* M, bool bTry)
	{
		if (M->GetFName() != "M_Mist") return;
		UMaterialExpressionCustom* MistNode = nullptr;
		TArray<UMaterialExpression*> Drop;
		for (UMaterialExpression* E : M->GetExpressions())
		{
			if (!E) continue;
			if (E->IsA<UMaterialExpressionSceneDepth>()) Drop.Add(E);
			else if (UMaterialExpressionCustom* Custom = Cast<UMaterialExpressionCustom>(E))
			{
				if (Custom->Inputs.ContainsByPredicate([](const FCustomInput& I) { return I.InputName == "SceneZ"; })) MistNode = Custom;
			}
		}
		if (!MistNode) return;
		MistNode->Inputs.RemoveAll([](const FCustomInput& I) { return I.InputName == "SceneZ"; });
		MistNode->Code = TEXT("float Rim = saturate(dot(normalize(Up), ToEye));\nfloat Soft = saturate((PixelZ - 220) / 420);\nreturn saturate(Solid * Rim * Rim * Soft);");
		for (UMaterialExpression* E : Drop) M->GetExpressionCollection().RemoveExpression(E);
		CommitMaterial(M, 0x50484D49, 0x53544E44, bTry);
		UE_LOG(LogTemp, Display, TEXT("PhoneMaterials: M_Mist -> no SceneDepth read"));
	}

	static bool IsIosCook()
	{
		if (!IsRunningCookCommandlet()) return false;
		ITargetPlatformManagerModule* Manager = GetTargetPlatformManager();
		if (!Manager) return false;
		const TArray<ITargetPlatform*>& All = Manager->GetActiveTargetPlatforms();
		return !All.IsEmpty() && !All.ContainsByPredicate([](const ITargetPlatform* P) { return P->IniPlatformName() != TEXT("IOS"); });
	}

	static int32 IosPictureInt(const TCHAR* Key)
	{
		if (!IsIosCook()) return 0;
		int32 Wanted = 0;
		FConfigCacheIni* Config = FConfigCacheIni::ForPlatform(TEXT("IOS"));
		return Config && Config->GetInt(TEXT("WipeoutBuggy.Picture"), Key, Wanted, GGameIni) ? Wanted : 0;
	}

	static void Start()
	{
		int32 Try = 0;
		FParse::Value(FCommandLine::Get(), TEXT("PhoneMaterials="), Try);
		const bool bTryFades = Try > 0;
		const int32 Way = bTryFades ? Try : IosPictureInt(TEXT("Fades"));
		int32 WaterFlag = -1;
		const bool bHasWaterFlag = FParse::Value(FCommandLine::Get(), TEXT("PhoneWater="), WaterFlag);
		const bool bTryWater = bHasWaterFlag ? (WaterFlag > 0) : bTryFades;
		bPhoneWater = bHasWaterFlag ? (WaterFlag > 0) : (bTryFades || IosPictureInt(TEXT("PhoneWater")) > 0);
		if (Way < 1 && !bPhoneWater) return;
		bSamples = Way == 2;
		const bool bTry = bTryFades || bTryWater;
		UE_LOG(LogTemp, Display, TEXT("PhoneMaterials: on (fades=%d, phoneWater=%d)"), Way, bPhoneWater ? 1 : 0);
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([bTry, bDoFades = Way >= 1](const FEndLoadPackageContext& Loaded)
		{
			TArray<UMaterial*> Found; // all of them first, see PhoneMeshes.cpp
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				ForEachObjectWithPackage(Package, [&Found](UObject* O) { if (UMaterial* M = Cast<UMaterial>(O)) Found.Add(M); return true; }, false);
			}
			for (UMaterial* M : Found)
			{
				if (bDoFades) Soften(M, bTry);
				if (bPhoneWater) { PhoneSea(M, bTry); PhoneMist(M, bTry); }
			}
		});
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
