#include "SpeedSwitches.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "FxField.h"
#include "FxStrips.h"
#include "HAL/IConsoleManager.h"
#include "InstancePool.h"
#include "Materials/Material.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PuffField.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"
#include "WeaponCalm.h"

namespace SpeedParts
{
	enum EGroup : int32 { Crowd, Towers, Weapons, Puffs, Strips, FxField, Water, Plants, Num };
	static bool bGone[Num] = {};
	/** Surfers cast shadows up to this detail level, counted from the nearest. */
	static int32 CrowdShadows = 3;
	/** 0 as set, 1 weapon props off, 2 weapon props and FxField off. */
	static int32 WeaponShadows = 0;
	/** Something was changed since the models were last looked through. */
	static bool bLook = false;
	static float Wait = 0.f;
	/** What we changed on it, to put it back the way it was. */
	struct FTouched { bool bShadow = false, bHidden = false, bHadShadow = false; };
	static TMap<TWeakObjectPtr<UStaticMeshComponent>, FTouched> Touched;

	static int32 GroupOf(const UStaticMeshComponent& C, const FString& Path)
	{
		if (C.IsA<UPuffField>()) return Puffs;
		if (C.GetOwner() && C.GetOwner()->IsA<AFxStrips>()) return Strips;
		if (C.GetOwner() && C.GetOwner()->IsA<AFxField>()) return FxField;
		if (Path.StartsWith(TEXT("/Game/Art/Effects/"))) return Strips;
		if (Path.StartsWith(TEXT("/Game/Art/Crowd/"))) return Crowd;
		if (Path.StartsWith(TEXT("/Game/Art/Towers/")) || Path.StartsWith(TEXT("/Game/Art/Merged/"))) return Towers;
		if (Path.StartsWith(TEXT("/Game/Art/Props/")) || Path.StartsWith(TEXT("/Game/Art/Items/"))) return Weapons;
		const UMaterialInterface* Skin = C.GetMaterial(0);
		const UMaterial* Base = Skin ? Skin->GetMaterial() : nullptr;
		if (!Base) return INDEX_NONE;
		if (Base->GetShadingModels().HasShadingModel(MSM_SingleLayerWater)) return Water;
		return Base->GetName().StartsWith(TEXT("M_Plant")) ? Plants : INDEX_NONE;
	}

	static void LookThrough(UWorld* World)
	{
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			UStaticMeshComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->GetStaticMesh()) continue;
			const FString Path = C->GetStaticMesh()->GetPathName();
			const int32 Group = GroupOf(*C, Path);
			if (Group == INDEX_NONE) continue;
			// The number at the end of a surfer's model is its detail level.
			const bool bDark = (Group == Crowd && Path.Len() > 2 && Path[Path.Len() - 2] == TEXT('_') && Path[Path.Len() - 1] - TEXT('0') >= CrowdShadows)
				|| (Group == Weapons && WeaponShadows >= 1)
				|| (Group == FxField && WeaponShadows >= 2);
			FTouched* T = Touched.Find(C);
			if (!T && !bGone[Group] && !bDark) continue;
			if (!T) T = &Touched.Add(C);
			if (bDark && !T->bShadow) { T->bShadow = true; T->bHadShadow = C->CastShadow; C->SetCastShadow(false); }
			else if (!bDark && T->bShadow) { T->bShadow = false; C->SetCastShadow(T->bHadShadow); }
			if (bGone[Group] && !T->bHidden && !C->bHiddenInGame) { T->bHidden = true; C->SetHiddenInGame(true); }
			else if (!bGone[Group] && T->bHidden) { T->bHidden = false; C->SetHiddenInGame(false); }
		}
		for (auto It = Touched.CreateIterator(); It; ++It) if (!It.Key().IsValid() || (!It.Value().bShadow && !It.Value().bHidden)) It.RemoveCurrent();
	}
}

TArray<FSpeedSwitch>& FSpeedSwitches::All()
{
	using namespace SpeedParts;
	static TArray<FSpeedSwitch> List;
	if (List.Num()) return List;

	const auto Var = [](FName Key, const TCHAR* Title, const TCHAR* Vars, TArray<FSpeedSwitch::FChoice> Choices)
	{
		FSpeedSwitch& S = List.AddDefaulted_GetRef();
		S.Key = Key; S.Title = Title; S.Vars = Vars;
		S.Choices.Add({ TEXT("As set") });
		S.Choices.Append(MoveTemp(Choices));
	};
	const auto Own = [](FName Key, const TCHAR* Title, TArray<FSpeedSwitch::FChoice> Choices, TFunction<void(float)> Apply, bool bOpt = false)
	{
		FSpeedSwitch& S = List.AddDefaulted_GetRef();
		S.Key = Key; S.Title = Title; S.Vars = TEXT("");
		S.Choices = MoveTemp(Choices);
		S.Apply = MoveTemp(Apply);
		S.bPerfOpt = bOpt;
	};
	const auto Price = [&Own](FName Key, const TCHAR* Title, EGroup Group)
	{
		Own(Key, Title, { { TEXT("Shown"), 0.f }, { TEXT("Left out"), 1.f } }, [Group](float V) { bGone[Group] = V > 0.f; bLook = true; });
		List.Last().bPrice = true;
	};

	Own("Rebuild", TEXT("Surfers, props and splashes on the graphics card"), { { TEXT("Moved in place"), 0.f }, { TEXT("Rebuilt every frame, as before"), 1.f } }, [](float V) { FInstancePool::bRebuild = V > 0.f; }, true);
	Own("TowerGroups", TEXT("Tower parts in shared groups"), { { TEXT("Grouped (100 m cells)"), 1.f }, { TEXT("One component per part, as before"), 0.f } }, [](float V)
	{
		const bool bOn = V > 0.5f;
		FTowerArt::bEnabled = bOn;
		for (TObjectIterator<ATowerActor> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SetGrouped(bOn);
		}
	}, true);
	Own("TowerThrottle", TEXT("Far and off-screen tower updates"), { { TEXT("Slow down and sleep"), 1.f }, { TEXT("Every frame, as before"), 0.f } }, [](float V)
	{
		FTowerArt::bThrottleFar = V > 0.5f;
	}, true);
	Own("TowerSmallCull", TEXT("Tiny tower details far away"), { { TEXT("Cull beyond 130-220 m"), 1.f }, { TEXT("Never cull, as before"), 0.f } }, [](float V)
	{
		FTowerArt::bCullSmall = V > 0.5f;
		for (TObjectIterator<ARoundGame> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
			{
				if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RefreshCullDistances();
			}
		}
	}, true);
	Own("HudBatch", TEXT("HUD signs and minimap batching"), { { TEXT("Batched"), 1.f }, { TEXT("One layer per piece, as before"), 0.f } }, [](float V) { Sign::bBatch = V > 0.f; }, true);
	Own("CalmGrow", TEXT("Weapons grow and picture budget (PR 210)"), { { TEXT("On"), 1.f }, { TEXT("Off (before PR 210)"), 0.f } }, [](float V) { FCalmView::bGrows = V > 0.f; });
	Own("CalmFade", TEXT("Weapons fade when in front of view"), { { TEXT("On"), 1.f }, { TEXT("Off"), 0.f } }, [](float V) { FDriversView::bFade = V > 0.f; });
	Own("CalmOff", TEXT("Calm view (size, show and fade)"), { { TEXT("On"), 1.f }, { TEXT("Off (23 Dec)"), 0.f } }, [](float V) { FCalmView::bOn = V > 0.f; });
	Own("ShowCap", TEXT("Maxed/merged weapon show multiplier"), { { TEXT("As in rules.csv (1.5)"), -1.f }, { TEXT("Capped at 1.0"), 1.f } }, [](float V) { FCalmView::Shows[5].Mine = V; });
	Own("SkipLowFade", TEXT("Skip heavily faded weapon pieces"), { { TEXT("Draw dotted"), 0.f }, { TEXT("Skip <= 0.16"), 0.16f }, { TEXT("Skip <= 0.30"), 0.30f } }, [](float V) { FCalmView::SkipBelow = V; });
	Own("WeaponShadows", TEXT("Weapons and FX cast shadows"), { { TEXT("As set"), 0.f }, { TEXT("Props off"), 1.f }, { TEXT("Props + FxField off"), 2.f } }, [](float V) { WeaponShadows = FMath::RoundToInt(V); bLook = true; });
	Own("CrowdShadows", TEXT("Surfers cast shadows"), { { TEXT("Up to 60 m"), 3.f }, { TEXT("Up to 30 m"), 2.f }, { TEXT("Up to 12 m"), 1.f }, { TEXT("Never"), 0.f } }, [](float V) { CrowdShadows = FMath::RoundToInt(V); bLook = true; });
	Own("CrowdNear", TEXT("Surfers get simpler from"), { { TEXT("12, 30 and 60 m"), 1.f }, { TEXT("9, 22 and 45 m"), 0.75f }, { TEXT("6, 15 and 30 m"), 0.5f } }, [](float V) { CrowdNear = V; });
	Own("MergedNear", TEXT("Merged towers get simpler from"), { { TEXT("50 and 115 m"), 1.f }, { TEXT("25 and 58 m"), 0.5f } }, [](float V) { MergedNear = V; });
	Var("ModelNear", TEXT("Towers and scenery get simpler"), TEXT("r.StaticMeshLODDistanceScale"), { { TEXT("1.5 times sooner"), 1.5f }, { TEXT("2.5 times sooner"), 2.5f } });
	Var("Occlusion", TEXT("Skip surfers and props behind something"), TEXT("r.InstanceCulling.OcclusionCull"), { { TEXT("On"), 1.f } });
	Var("Vrs", TEXT("Software variable-rate shading"), TEXT("r.VRS.EnableSoftware|r.VRS.ContrastAdaptiveShading|r.Nanite.SoftwareVRS"), { { TEXT("Off"), 0.f } });
	Var("ColorFmt", TEXT("Scene color precision"), TEXT("r.SceneColorFormat"), { { TEXT("32-bit (High)"), 3.f } });
	Var("ShadowMode", TEXT("Shadow map kind"), TEXT("r.Shadow.Virtual.Enable"), { { TEXT("Cascaded (CSM)"), 0.f } });
	Var("ShadowProj", TEXT("VSM shadow projection"), TEXT("r.Shadow.Virtual.ProjectionMethodDirectional"), { { TEXT("PCSS (1)"), 1.f } });
	Var("VsmPcss", TEXT("VSM tuned (PCSS + bias 0)"), TEXT("r.Shadow.Virtual.ProjectionMethodDirectional=1|r.Shadow.Virtual.PCSS.SampleCountDirectional=8|r.Shadow.Virtual.ResolutionLodBiasDirectional=0|r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving=0|r.Shadow.RadiusThreshold=0.03"), { { TEXT("On"), 1.f } });
	Var("Csm3", TEXT("Cascaded shadows (3x2048)"), TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=3|r.Shadow.MaxCSMResolution=2048|r.Shadow.DistanceScale=0.85|r.Shadow.RadiusThreshold=0.03"), { { TEXT("On"), 1.f } });
	Var("Csm4", TEXT("Cascaded shadows (4x2048)"), TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=4|r.Shadow.MaxCSMResolution=2048|r.Shadow.DistanceScale=0.95|r.Shadow.RadiusThreshold=0.025"), { { TEXT("On"), 1.f } });
	Var("Csm4Hi", TEXT("Cascaded shadows (4x4096)"), TEXT("r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=4|r.Shadow.MaxCSMResolution=4096|r.Shadow.DistanceScale=1.0|r.Shadow.RadiusThreshold=0.02"), { { TEXT("On"), 1.f } });
	Var("ShadowSharp", TEXT("How sharp shadows are"), TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional|r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving"), { { TEXT("A bit softer (-1)"), -1.f }, { TEXT("Softer (-0.5)"), -0.5f }, { TEXT("As in High (0)"), 0.f }, { TEXT("Medium (0.5)"), 0.5f } });
	Var("ShadowEdge", TEXT("Soft edges of shadows"), TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional"), { { TEXT("Half the work (4)"), 4.f }, { TEXT("Hard edges (0)"), 0.f } });
	Var("ShadowRay", TEXT("Shadow ray steps"), TEXT("r.Shadow.Virtual.SMRT.SamplesPerRayDirectional"), { { TEXT("Half (2)"), 2.f } });
	Var("ShadowSmall", TEXT("Shadows of small things"), TEXT("r.Shadow.RadiusThreshold"), { { TEXT("Fewer (0.02)"), 0.02f }, { TEXT("As in High (0.04)"), 0.04f } });
	Var("ShadowFar", TEXT("Moving things in the rough far shadows"), TEXT("r.Shadow.Virtual.NonNanite.IncludeInCoarsePages"), { { TEXT("Left out"), 0.f } });
	Var("VsmWpoBias", TEXT("VSM WPO shadow bias"), TEXT("r.Shadow.Virtual.Clipmap.WPODisableDistance.LodBias"), { { TEXT("Tighter (1)"), 1.f }, { TEXT("Exact (0)"), 0.f } });
	Var("VsmStatic", TEXT("VSM static cache delay"), TEXT("r.Shadow.Virtual.Cache.FramesStaticThreshold"), { { TEXT("30 frames"), 30.f } });
	Var("VsmFirst", TEXT("VSM closest clipmap"), TEXT("r.Shadow.Virtual.Clipmap.FirstLevel"), { { TEXT("Level 7"), 7.f } });
	Var("Contact", TEXT("Fine shadows where things touch"), TEXT("r.ContactShadows"), { { TEXT("Off"), 0.f } });
	Var("Corners", TEXT("Darker corners (SSAO)"), TEXT("r.AmbientOcclusionLevels"), { { TEXT("Off"), 0.f } });
	Var("AoMip", TEXT("Darker corners sharpness"), TEXT("r.AmbientOcclusionMipLevelFactor"), { { TEXT("High (0.6)"), 0.6f }, { TEXT("Medium (1.0)"), 1.0f } });
	Var("Water", TEXT("Mirror in the water"), TEXT("r.Water.SingleLayer.Reflection"), { { TEXT("Only the sky"), 2.f }, { TEXT("Off"), 0.f } });
	Var("SsrHalf", TEXT("Water reflection color size"), TEXT("r.SSR.HalfResSceneColor"), { { TEXT("Half size"), 1.f } });
	Var("SsrQual", TEXT("Water reflection quality"), TEXT("r.SSR.Quality"), { { TEXT("High (2)"), 2.f }, { TEXT("Medium (1)"), 1.f }, { TEXT("Off (0)"), 0.f } });
	Var("WaterReflDown", TEXT("Water reflection downsample"), TEXT("r.Water.SingleLayer.Reflection.DownsampleFactor"), { { TEXT("Half (2)"), 2.f } });
	Var("WaterRefrDown", TEXT("Water refraction downsample"), TEXT("r.Water.SingleLayer.RefractionDownsampleFactor"), { { TEXT("Half (2)"), 2.f } });
	Var("Smooth", TEXT("Smoothing works at"), TEXT("r.TSR.History.ScreenPercentage"), { { TEXT("The size of the screen (100%)"), 100.f } });
	Var("TsrQual", TEXT("TSR update quality"), TEXT("r.TSR.History.UpdateQuality"), { { TEXT("High (2)"), 2.f }, { TEXT("Medium (1)"), 1.f }, { TEXT("Low (0)"), 0.f } });
	Var("TsrExtra", TEXT("TSR reprojection and resurrection"), TEXT("r.TSR.ReprojectionField|r.TSR.Resurrection"), { { TEXT("Off"), 0.f } });
	Var("Smoother", TEXT("Kind of smoothing"), TEXT("r.AntiAliasingMethod"), { { TEXT("TAA (2)"), 2.f }, { TEXT("FXAA (1)"), 1.f } });
	Var("Hzb", TEXT("HZB occlusion"), TEXT("r.HZBOcclusion"), { { TEXT("Off (0)"), 0.f }, { TEXT("Approximate (1)"), 1.f }, { TEXT("Conservative (2)"), 2.f } });
	Var("NaniteEdge", TEXT("Nanite triangle size"), TEXT("r.Nanite.MaxPixelsPerEdge"), { { TEXT("2 px"), 2.f }, { TEXT("4 px"), 4.f } });
	Var("GpuPart", TEXT("GPU particle simulation"), TEXT("r.GPUParticle.Simulate"), { { TEXT("Off"), 0.f } });
	Var("SkinCache", TEXT("GPU skin cache"), TEXT("r.SkinCache.Mode"), { { TEXT("Off"), 0.f } });
	Var("Aniso", TEXT("Anisotropic material pass"), TEXT("r.AnisotropicMaterials"), { { TEXT("Off"), 0.f } });
	Var("TransVol", TEXT("Translucency light volume"), TEXT("r.TranslucencyLightingVolume.Dim"), { { TEXT("Medium (32)"), 32.f }, { TEXT("Low (24)"), 24.f } });
	Var("TransBlur", TEXT("Translucency light blur"), TEXT("r.TranslucencyLightingVolume.Blur"), { { TEXT("Off"), 0.f } });
	Var("SeeThrough", TEXT("Splashes, smoke and glass drawn at"), TEXT("r.SeparateTranslucencyScreenPercentage"), { { TEXT("75% size"), 75.f }, { TEXT("50% size"), 50.f } });
	Var("UnusedFx", TEXT("Unused fog, clouds and distance shadows"), TEXT("r.VolumetricFog|r.VolumetricCloud|r.HeterogeneousVolumes.Allowed|r.DistanceFieldShadowing|r.CapsuleShadows"), { { TEXT("Off"), 0.f } });
	Var("Preset", TEXT("Overall quality preset"), TEXT("sg.AntiAliasingQuality|sg.ShadowQuality|sg.ReflectionQuality|sg.PostProcessQuality|sg.EffectsQuality|sg.ViewDistanceQuality|sg.FoliageQuality|sg.TextureQuality|sg.ShadingQuality"), { { TEXT("High (2)"), 2.f }, { TEXT("Medium (1)"), 1.f }, { TEXT("Low (0)"), 0.f } });
	Var("Size", TEXT("Size the world is drawn at"), TEXT("r.ScreenPercentage"), { { TEXT("83%"), 83.f }, { TEXT("67%"), 67.f }, { TEXT("50%"), 50.f } });
	Var("Shadows", TEXT("All shadows"), TEXT("r.ShadowQuality"), { { TEXT("Left out"), 0.f } });
	List.Last().bPrice = true;
	Price("CrowdGone", TEXT("Surfers"), Crowd);
	Price("TowersGone", TEXT("Towers"), Towers);
	Price("WeaponsGone", TEXT("Models of weapons and items"), Weapons);
	Price("PuffsGone", TEXT("Puff particles"), Puffs);
	Price("StripsGone", TEXT("Splash and fire strips"), Strips);
	Price("FxFieldGone", TEXT("Fx balls, waves, beams and rings"), FxField);
	Price("WaterGone", TEXT("Water"), Water);
	Price("PlantsGone", TEXT("Plants"), Plants);
	return List;
}

void FSpeedSwitches::Set(FSpeedSwitch& Switch, int32 Choice)
{
	Choice = FMath::Clamp(Choice, 0, Switch.Choices.Num() - 1);
	if (Switch.Now == Choice) return;
	Switch.Now = Choice;
	if (Switch.Apply) { Switch.Apply(Switch.Choices[Choice].Value); return; }
	TArray<FString> Entries;
	FString(Switch.Vars).ParseIntoArray(Entries, TEXT("|"));
	for (const FString& Entry : Entries)
	{
		FString Name = Entry, Fixed;
		const bool bFixed = Entry.Split(TEXT("="), &Name, &Fixed);
		IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(*Name);
		if (!V) { UE_LOG(LogTemp, Warning, TEXT("Speed: this Unreal has no %s"), *Name); continue; }
		// The picture settings write the same ones, so ours lies on top and comes off again.
		static TMap<FString, FString> Usual;
		if (Choice > 0 && !Usual.Contains(Name)) Usual.Add(Name, V->GetString());
		if (Choice == 0)
		{
			V->Unset(ECVF_SetByCode, "WipeoutSpeed");
			// Finished versions don't remember what was below.
			FString Old;
			if (Usual.RemoveAndCopyValue(Name, Old) && V->GetString() != Old) V->Set(*Old, ECVF_SetByCode, "WipeoutSpeed");
		}
		else V->Set(bFixed ? *Fixed : *FString::SanitizeFloat(Switch.Choices[Choice].Value, 0), ECVF_SetByCode, "WipeoutSpeed");
	}
}

void FSpeedSwitches::ResetAll() { for (FSpeedSwitch& S : All()) Set(S, 0); }

void FSpeedSwitches::SetAllPerfOff(bool bOff)
{
	for (FSpeedSwitch& Sw : All())
	{
		if (Sw.bPerfOpt) Set(Sw, bOff ? 1 : 0);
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
			if (Item.Split(TEXT("="), &KeyStr, &ChoiceStr)) WantChoice = FCString::Atoi(*ChoiceStr);
			bool bMatched = false;
			for (FSpeedSwitch& Sw : All())
			{
				if (Sw.Key.ToString().Equals(KeyStr, ESearchCase::IgnoreCase))
				{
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
	bool bAny = bLook || Touched.Num() > 0 || CrowdShadows < 3 || WeaponShadows > 0;
	for (const bool b : bGone) bAny |= b;
	if (!bAny) return;
	Wait -= Dt;
	if (!bLook && Wait > 0.f) return;
	bLook = false; Wait = 1.f;
	LookThrough(World);
}

// ---------------------------------------------------------------- measuring all of them

bool FSpeedSwitches::StartCompare(const FString& Scene)
{
	Steps.Reset();
	Block = INDEX_NONE;
	FString Names;
	if (!FParse::Value(FCommandLine::Get(), TEXT("SpeedCompare="), Names)) return false;
	BlockSeconds = 3.f;
	FParse::Value(FCommandLine::Get(), TEXT("SpeedCompareSeconds="), BlockSeconds);
	BlockSeconds = FMath::Clamp(BlockSeconds, 1.5f, 30.f);
	TArray<FString> Wanted;
	Names.ParseIntoArray(Wanted, TEXT("+"));
	const bool bAll = Names.Equals(TEXT("all"), ESearchCase::IgnoreCase);
	for (int32 i = 0; i < All().Num(); ++i)
	{
		if (!bAll && !Wanted.Contains(All()[i].Key.ToString())) continue;
		for (int32 k = 1; k < All()[i].Choices.Num(); ++k) { FStep& S = Steps.AddDefaulted_GetRef(); S.Switch = i; S.Choice = k; }
	}
	ResetAll();
	SceneName = Scene;
	return Steps.Num() > 0;
}

float FSpeedSwitches::CompareSeconds() { return Steps.Num() * 4 * BlockSeconds; }

void FSpeedSwitches::CompareFrame(float Clock, float FrameMs, float GameMs, float DrawMs, float GpuMs)
{
	const int32 Here = FMath::Min(FMath::FloorToInt(Clock / BlockSeconds), Steps.Num() * 4 - 1);
	if (Here < 0) return;
	FStep& S = Steps[Here / 4];
	const bool bChanged = Here % 4 == 1 || Here % 4 == 2;
	if (Here != Block)
	{
		Block = Here;
		Set(All()[S.Switch], bChanged ? S.Choice : 0);
	}
	// The first moments still show the frames from before, and the change itself.
	if (Clock - Here * BlockSeconds < FMath::Min(BlockSeconds * 0.4f, 1.f)) return;
	const double Ms[] = { FrameMs, GameMs, DrawMs, GpuMs };
	for (int32 i = 0; i < 4; ++i) S.Sum[(bChanged ? 4 : 0) + i] += Ms[i];
	++S.Frames[bChanged];
}

void FSpeedSwitches::EndCompare(const FString& Tag)
{
	if (!IsComparing()) return;
	ResetAll();
	static const TCHAR* const Names[] = { TEXT("frame"), TEXT("game"), TEXT("draw"), TEXT("gpu") };
	TArray<TSharedPtr<FJsonValue>> List;
	for (const FStep& S : Steps)
	{
		const FSpeedSwitch& W = All()[S.Switch];
		const TSharedPtr<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("key"), W.Key.ToString());
		O->SetStringField(TEXT("what"), W.Title);
		O->SetStringField(TEXT("choice"), W.Choices[S.Choice].Text);
		O->SetStringField(TEXT("console"), W.Vars);
		O->SetNumberField(TEXT("value"), W.Choices[S.Choice].Value);
		O->SetNumberField(TEXT("frames"), S.Frames[0] + S.Frames[1]);
		FString Line;
		for (int32 i = 0; i < 4; ++i)
		{
			const double Usual = S.Sum[i] / FMath::Max(S.Frames[0], 1), Changed = S.Sum[4 + i] / FMath::Max(S.Frames[1], 1);
			O->SetNumberField(FString(Names[i]) + TEXT("_ms_usual"), FMath::RoundToDouble(Usual * 100.0) / 100.0);
			O->SetNumberField(FString(Names[i]) + TEXT("_ms_saved"), FMath::RoundToDouble((Usual - Changed) * 100.0) / 100.0);
			Line += FString::Printf(TEXT(" | %s %.2f, saves %.2f"), Names[i], Usual, Usual - Changed);
		}
		UE_LOG(LogTemp, Display, TEXT("SpeedCompare %s: %s: %s%s"), *SceneName, W.Title, *W.Choices[S.Choice].Text, *Line);
		List.Add(MakeShared<FJsonValueObject>(O));
	}
	const TSharedPtr<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("scene"), SceneName);
	Root->SetNumberField(TEXT("block_seconds"), BlockSeconds);
	Root->SetArrayField(TEXT("compared"), List);
	FString Text;
	FJsonSerializer::Serialize(Root.ToSharedRef(), TJsonWriterFactory<>::Create(&Text));
	const FString File = FPaths::ProjectSavedDir() / TEXT("SpeedTests") / FString::Printf(TEXT("%s-%s-compare.json"), *Tag, *SceneName);
	FFileHelper::SaveStringToFile(Text, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	Steps.Reset();
}

// ---------------------------------------------------------------- the page of the F1 menu

namespace SpeedPage
{
	static FTunePageMaker Page(TEXT("What costs speed"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		for (int32 i = 0; i < FSpeedSwitches::All().Num(); ++i)
		{
			const FSpeedSwitch& S = FSpeedSwitches::All()[i];
			P.Choice(S.Title, S.bPrice ? FName() : FName(*(TEXT("Speed") + S.Key.ToString())),
				[i] { TArray<FString> Out; for (const FSpeedSwitch::FChoice& C : FSpeedSwitches::All()[i].Choices) Out.Add(C.Text); return Out; },
				[i] { return FSpeedSwitches::All()[i].Now; },
				[i](int32 New) { FSpeedSwitches::Set(FSpeedSwitches::All()[i], New); }).Starts(0).EveryCar();
		}
		P.Action(TEXT("Everything as the game comes"), [] { FSpeedSwitches::ResetAll(); });
		Panel.EveryFrame([Me](float Dt) { FSpeedSwitches::Tick(Me->World(), Dt); });
	});
}
