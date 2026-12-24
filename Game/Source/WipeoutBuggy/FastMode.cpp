#include "FastMode.h"
#include "GameSettings.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "PuffField.h"
#include "SafeFile.h"
#include "SpeedSwitches.h"
#include "SunShadows.h"
#include "TunePanel.h"
#include "WeaponCalm.h"

namespace FastModeLocal
{
	static const FName FastCvarTag(TEXT("WipeoutFastMode"));

	struct FSavedVar
	{
		FString OrigValue;
		EConsoleVariableFlags OrigSetBy = ECVF_SetByConstructor;
	};

	static bool bFastActive = false;
	static int32 ActiveScaleOverride = 100;
	static int32 SavedNonFastQual = 3;
	static TMap<FString, FSavedVar> SavedVars;
	static bool bSavedCpp = false;
	static int32 SavedPuffFadeCut = 0;
	static float SavedSkipBelow = 0.f;
	static bool bSavedSunShadows = false;
	static bool bOrigKeepStill = false;
	static bool bOrigKeepFrozen = false;
	static bool bOrigBigProxies = false;
	static EShadowNearMode OrigNearMode = EShadowNearMode::Full;
	static int32 OrigSunRes = 2048;
	static bool bSavedSmartOcc = false;
	static int32 OrigSmartOccChoice = 0;

	static void SetSmartOccSwitch(int32 ChoiceIdx)
	{
		for (FSpeedSwitch& SwItem : FSpeedSwitches::All())
		{
			if (SwItem.Key == "SmartOcc")
			{
				if (!bSavedSmartOcc)
				{
					OrigSmartOccChoice = SwItem.Now;
					bSavedSmartOcc = true;
				}
				FSpeedSwitches::Set(SwItem, ChoiceIdx);
				return;
			}
		}
	}

	static void SetVar(const TCHAR* VarName, const TCHAR* ValStr)
	{
		IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(VarName);
		if (!CVar)
		{
			UE_LOG(LogTemp, Warning, TEXT("FastMode: CVar not found: %s"), VarName);
			return;
		}
		const FString KeyStr(VarName);
		const EConsoleVariableFlags CurSetBy = EConsoleVariableFlags(CVar->GetFlags() & ECVF_SetByMask);
		if (!SavedVars.Contains(KeyStr))
		{
			FSavedVar Entry;
			Entry.OrigValue = CVar->GetString();
			Entry.OrigSetBy = CurSetBy;
			SavedVars.Add(KeyStr, MoveTemp(Entry));
		}
		const EConsoleVariableFlags UseFlag = CurSetBy > ECVF_SetByCode ? CurSetBy : ECVF_SetByCode;
		CVar->Set(ValStr, UseFlag, FastCvarTag);
	}

	static void SetVarInt(const TCHAR* VarName, int32 IntVal)
	{
		SetVar(VarName, *FString::FromInt(IntVal));
	}

	static void SetVarFloat(const TCHAR* VarName, float FloatVal)
	{
		SetVar(VarName, *FString::SanitizeFloat(FloatVal, 0));
	}

	static void RestoreAll()
	{
		// 1. Unset FastMode's own CVar overrides first so SunShadows restores onto clean underlying values.
		IConsoleManager::Get().UnsetAllConsoleVariablesWithTag(FastCvarTag);
		for (const TPair<FString, FSavedVar>& SavedPair : SavedVars)
		{
			if (IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(*SavedPair.Key))
			{
				CVar->Unset(ECVF_SetByConsole, FastCvarTag);
				CVar->Unset(ECVF_SetByCode, FastCvarTag);
				CVar->Unset(ECVF_SetByScalability, FastCvarTag);
				if (CVar->GetString() != SavedPair.Value.OrigValue)
				{
					const EConsoleVariableFlags RestoreFlag = SavedPair.Value.OrigSetBy != ECVF_SetByConstructor
						? SavedPair.Value.OrigSetBy
						: ECVF_SetByScalability;
					CVar->Set(*SavedPair.Value.OrigValue, RestoreFlag);
				}
			}
		}
		SavedVars.Reset();

		// 2. Restore SmartOcc & perf-shadows's SunShadows state cleanly.
		if (bSavedSmartOcc)
		{
			for (FSpeedSwitch& SwItem : FSpeedSwitches::All())
			{
				if (SwItem.Key == "SmartOcc")
				{
					FSpeedSwitches::Set(SwItem, OrigSmartOccChoice);
					break;
				}
			}
			bSavedSmartOcc = false;
		}
		if (bSavedSunShadows)
		{
			FSunShadows::bKeepStill = bOrigKeepStill;
			FSunShadows::NearOnlyMode = OrigNearMode;
			FSunShadows::bKeepMapFrozen = bOrigKeepFrozen;
			FSunShadows::bBigProxies = bOrigBigProxies;
			FSunShadows::Resolution = OrigSunRes;
			FSunShadows::RefreshAllWorlds(true);
			bSavedSunShadows = false;
		}

		// 3. Restore C++ gameplay/effect switches.
		if (bSavedCpp)
		{
			UPuffField::FadeCutMode = SavedPuffFadeCut;
			FCalmView::SkipBelow = SavedSkipBelow;
			bSavedCpp = false;
		}
	}

	static void ApplyShadows(int32 ShadowPresetIdx, bool bUseBigProxies)
	{
		if (!bSavedSunShadows)
		{
			bOrigKeepStill = FSunShadows::bKeepStill;
			OrigNearMode = FSunShadows::NearOnlyMode;
			bOrigKeepFrozen = FSunShadows::bKeepMapFrozen;
			bOrigBigProxies = FSunShadows::bBigProxies;
			OrigSunRes = FSunShadows::Resolution;
			bSavedSunShadows = true;
		}

		if (ShadowPresetIdx == 4)
		{
			// Keep VSM (normal tuned density) without contact shadows
			FSunShadows::bKeepStill = false;
			FSunShadows::NearOnlyMode = EShadowNearMode::Full;
			FSunShadows::bKeepMapFrozen = false;
			FSunShadows::bBigProxies = bUseBigProxies;
			FSunShadows::RefreshAllWorlds(true);
			SetVarInt(TEXT("r.ContactShadows"), 0);
			SetVarFloat(TEXT("r.Shadow.PreShadowResolutionFactor"), 0.5f);
			SetVarInt(TEXT("wb.CrowdShadowLod"), 1);
			return;
		}
		if (ShadowPresetIdx == 5)
		{
			FSunShadows::bKeepStill = false;
			FSunShadows::NearOnlyMode = EShadowNearMode::Full;
			FSunShadows::bKeepMapFrozen = false;
			FSunShadows::bBigProxies = false;
			FSunShadows::RefreshAllWorlds(true);
			SetVarInt(TEXT("r.ShadowQuality"), 0);
			SetVarInt(TEXT("r.Shadow.Virtual.Enable"), 0);
			SetVarInt(TEXT("r.ContactShadows"), 0);
			SetVarInt(TEXT("wb.CrowdShadowLod"), 0);
			return;
		}

		// Delegate shadow system to perf-shadows's per-map/per-race tuned SunShadows ("sun shadows that keep what stands still").
		FSunShadows::bKeepStill = true;
		FSunShadows::NearOnlyMode = (ShadowPresetIdx == 0) ? EShadowNearMode::Near180
			: (ShadowPresetIdx == 2) ? EShadowNearMode::Close110
			: EShadowNearMode::Full;
		FSunShadows::bKeepMapFrozen = (ShadowPresetIdx == 3);
		FSunShadows::bBigProxies = bUseBigProxies;
		FSunShadows::Resolution = (ShadowPresetIdx == 1 || ShadowPresetIdx == 3) ? 2048 : 1536;
		FSunShadows::RefreshAllWorlds(true);

		SetVarInt(TEXT("r.ShadowQuality"), 3);
		SetVarInt(TEXT("r.ContactShadows"), 0);
		SetVarFloat(TEXT("r.Shadow.PreShadowResolutionFactor"), 0.5f);
		if (ShadowPresetIdx == 2)
		{
			// Bolder / Close shadows: drop shadows from small things & tighten cascade reach for big GPU + DC savings.
			SetVarFloat(TEXT("r.Shadow.RadiusThreshold"), 0.06f);
			SetVarFloat(TEXT("r.Shadow.DistanceScale"), 0.55f);
			SetVarInt(TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), 4);
		}
		SetVarInt(TEXT("wb.CrowdShadowLod"), (ShadowPresetIdx == 2) ? 0 : 1);
	}

	static void ApplySmoothing(int32 SmoothPresetIdx)
	{
		if (SmoothPresetIdx == 4) return; // Keep Ultra TSR
		if (SmoothPresetIdx == 2)
		{
			SetVarInt(TEXT("r.AntiAliasingMethod"), 2);
			SetVarInt(TEXT("r.TemporalAA.Quality"), 1);
			SetVarFloat(TEXT("r.Tonemapper.Sharpen"), 0.35f);
			return;
		}
		if (SmoothPresetIdx == 3)
		{
			SetVarInt(TEXT("r.AntiAliasingMethod"), 1);
			SetVarInt(TEXT("r.FXAA.Quality"), 3);
			SetVarFloat(TEXT("r.Tonemapper.Sharpen"), 0.25f);
			return;
		}
		// Lean / Low TSR at 100% history: keeps edges crisp & dithered weapon clouds translucent.
		SetVarInt(TEXT("r.AntiAliasingMethod"), 4);
		SetVarInt(TEXT("r.TSR.History.R11G11B10"), 1);
		SetVarFloat(TEXT("r.TSR.History.ScreenPercentage"), 100.f);
		SetVarInt(TEXT("r.TSR.History.UpdateQuality"), SmoothPresetIdx == 1 ? 1 : 0);
		SetVarInt(TEXT("r.TSR.RejectionAntiAliasingQuality"), 0);
		SetVarInt(TEXT("r.TSR.ShadingRejection.Flickering"), 0);
		SetVarInt(TEXT("r.TSR.ReprojectionField"), 0);
		SetVarInt(TEXT("r.TSR.Resurrection"), 0);
		SetVarInt(TEXT("r.TSR.LensDistortion"), 0);
	}

	static void ApplyAo(int32 AoPresetIdx)
	{
		if (AoPresetIdx == 2) return;
		if (AoPresetIdx == 1)
		{
			SetVarInt(TEXT("r.AmbientOcclusionLevels"), 1);
			SetVarFloat(TEXT("r.AmbientOcclusionMaxQuality"), 50.f);
			SetVarFloat(TEXT("r.AmbientOcclusionMipLevelFactor"), 1.0f);
		}
		else
		{
			SetVarInt(TEXT("r.AmbientOcclusionLevels"), 0);
			SetVarFloat(TEXT("r.AmbientOcclusionMaxQuality"), 0.f);
		}
	}

	static void ApplyWater(int32 WaterPresetIdx)
	{
		if (WaterPresetIdx == 1) return; // Keep Ultra SSR
		// Mode 2 (sky reflection only) keeps the tropical ocean bright instead of turning dark navy.
		SetVarInt(TEXT("r.Water.SingleLayer.Reflection"), WaterPresetIdx == 2 ? 0 : 2);
		SetVarInt(TEXT("r.Water.SingleLayer.Reflection.DownsampleFactor"), 2);
		SetVarInt(TEXT("r.Water.SingleLayer.RefractionDownsampleFactor"), 2);
		SetVarInt(TEXT("r.SSR.Quality"), 0);
		SetVarInt(TEXT("r.SSR.HalfResSceneColor"), 1);
		SetVarInt(TEXT("r.RefractionQuality"), 0);
	}

	static void ApplyPost(int32 PostPresetIdx)
	{
		if (PostPresetIdx == 2) return;
		SetVarInt(TEXT("r.BloomQuality"), PostPresetIdx == 1 ? 0 : 2);
		SetVarFloat(TEXT("r.Bloom.ScreenPercentage"), 25.f);
		SetVarInt(TEXT("r.FastBlurThreshold"), 0);
		SetVarInt(TEXT("r.Upscale.Quality"), 2);
		SetVarFloat(TEXT("r.Filter.SizeScale"), 0.7f);
		SetVarInt(TEXT("r.Tonemapper.Quality"), 2); // Clean toy look without film grain
		SetVarInt(TEXT("r.Fog.SeparateComposition"), 0);
		SetVarInt(TEXT("r.SkyAtmosphere.AerialPerspectiveLUT.FastApplyOnOpaque"), 1);
		SetVarInt(TEXT("r.SkyAtmosphere.AerialPerspectiveLUT.SampleCountMaxPerSlice"), 1);
		SetVarFloat(TEXT("r.SkyAtmosphere.AerialPerspectiveLUT.DepthResolution"), 8.f);
		SetVarInt(TEXT("r.SkyAtmosphere.FastSkyLUT"), 1);
		SetVarFloat(TEXT("r.SkyAtmosphere.FastSkyLUT.SampleCountMax"), 16.f);
		SetVarInt(TEXT("r.SkyAtmosphere.TransmittanceLUT.UseSmallFormat"), 1);
	}

	static void ApplyEffects(int32 EffectsPresetIdx)
	{
		if (EffectsPresetIdx == 1) return;
		SetVarInt(TEXT("r.TranslucencyLightingVolume.Dim"), 24);
		SetVarInt(TEXT("r.TranslucencyLightingVolume.Blur"), 0);
		SetVarInt(TEXT("r.SeparateTranslucencyScreenPercentage"), 50);
		SetVarInt(TEXT("r.SceneColorFormat"), 3);
		SetVarInt(TEXT("r.DetailMode"), 2);
		SetVarInt(TEXT("r.AnisotropicMaterials"), 0);
		SetVarInt(TEXT("r.VolumetricFog"), 0);
		SetVarInt(TEXT("r.VolumetricCloud"), 0);
		// Keep software VRS + CAS ON (verified GPU win across all scenes).
		SetVarInt(TEXT("r.VRS.EnableSoftware"), 1);
		SetVarInt(TEXT("r.VRS.ContrastAdaptiveShading"), 1);
		SetVarInt(TEXT("r.Nanite.SoftwareVRS"), 1);

		if (!bSavedCpp)
		{
			SavedPuffFadeCut = UPuffField::FadeCutMode;
			SavedSkipBelow = FCalmView::SkipBelow;
			bSavedCpp = true;
		}
		UPuffField::FadeCutMode = 2;
		FCalmView::SkipBelow = 0.22f;
	}

	static void ApplyLod(int32 LodPresetIdx)
	{
		if (LodPresetIdx == 1) return;
		if (LodPresetIdx == 2)
		{
			SetVarFloat(TEXT("r.StaticMeshLODDistanceScale"), 2.2f);
			SetVarFloat(TEXT("r.ViewDistanceScale"), 0.60f);
			SetVarInt(TEXT("r.SkeletalMeshLODBias"), 1);
			SetVarFloat(TEXT("r.Nanite.MaxPixelsPerEdge"), 3.0f);
			SetVarFloat(TEXT("foliage.DensityScale"), 0.35f);
			SetVarFloat(TEXT("grass.DensityScale"), 0.35f);
			SetVarFloat(TEXT("wb.CrowdLodScale"), 0.55f);
			SetVarFloat(TEXT("wb.MergedLodScale"), 0.45f);
			return;
		}
		SetVarFloat(TEXT("r.StaticMeshLODDistanceScale"), 1.6f);
		SetVarFloat(TEXT("r.ViewDistanceScale"), 0.75f);
		SetVarInt(TEXT("r.SkeletalMeshLODBias"), 1);
		SetVarFloat(TEXT("r.Nanite.MaxPixelsPerEdge"), 2.0f);
		SetVarFloat(TEXT("foliage.DensityScale"), 0.6f);
		SetVarFloat(TEXT("grass.DensityScale"), 0.6f);
		SetVarFloat(TEXT("wb.CrowdLodScale"), 0.7f);
		SetVarFloat(TEXT("wb.MergedLodScale"), 0.55f);
	}

	static void ApplyOcclusion(int32 OccPresetIdx)
	{
		if (OccPresetIdx == 3)
		{
			SetSmartOccSwitch(0);
			return;
		}
		if (OccPresetIdx == 1)
		{
			SetSmartOccSwitch(0);
			SetVarInt(TEXT("r.AllowOcclusionQueries"), 0);
			SetVarInt(TEXT("r.InstanceCulling.OcclusionCull"), 1);
			SetVarInt(TEXT("r.GTSyncType"), 1);
		}
		else if (OccPresetIdx == 2)
		{
			SetSmartOccSwitch(0);
			SetVarInt(TEXT("r.AllowOcclusionQueries"), 1);
			SetVarInt(TEXT("r.HZBOcclusion"), 1);
			SetVarInt(TEXT("r.NumBufferedOcclusionQueries"), 2);
		}
		else
		{
			// Smart adaptive occlusion (perf-graphics's SmartOcc Choice 2): GPU-only + GTSyncType=1 on tower-heavy
			// scenes without GPU backlog, falling back to 150m near-skip + half-depth queries on heavy weapons.
			SetVarInt(TEXT("r.HZBOcclusion"), 0);
			SetVarInt(TEXT("r.NumBufferedOcclusionQueries"), 2);
			SetSmartOccSwitch(2);
		}
	}

	static void ApplyAllActive()
	{
		const bool bBolderStyle = (FFastMode::StylePreset == 1);
		const int32 EffShadow = (bBolderStyle && FFastMode::ShadowPreset == 0) ? 2 : FFastMode::ShadowPreset;
		const bool bEffBigProxies = bBolderStyle ? true : FFastMode::bBigShadowProxies;
		const int32 EffLod = (bBolderStyle && FFastMode::LodPreset == 0) ? 2 : FFastMode::LodPreset;
		const int32 StyleScale = (bBolderStyle && FFastMode::FastScalePct == 100) ? 75 : FFastMode::FastScalePct;

		ApplyShadows(EffShadow, bEffBigProxies);
		ApplySmoothing(FFastMode::SmoothPreset);
		ApplyAo(FFastMode::AoPreset);
		ApplyWater(FFastMode::WaterPreset);
		ApplyPost(FFastMode::PostPreset);
		ApplyEffects(FFastMode::EffectsPreset);
		ApplyLod(EffLod);
		ApplyOcclusion(FFastMode::OccPreset);
		const int32 EffScale = ActiveScaleOverride < 100 ? ActiveScaleOverride : StyleScale;
		if (EffScale < 100) SetVarFloat(TEXT("r.ScreenPercentage"), float(FMath::Clamp(EffScale, 50, 100)));
	}

	static void RegisterSwitches()
	{
		TArray<FSpeedSwitch>& SwitchList = FSpeedSwitches::All();
		{
			FSpeedSwitch& Sw = SwitchList.AddDefaulted_GetRef();
			Sw.Key = "FastMode";
			Sw.Category = TEXT("FastPicture");
			Sw.Title = TEXT("Fast picture mode (Performance Mode)");
			Sw.Choices = {
				{ TEXT("Off (as set)"), 0.f },
				{ TEXT("Fast Balanced (100%)"), 100.f },
				{ TEXT("Fast (85%)"), 85.f },
				{ TEXT("Fast (75%)"), 75.f },
				{ TEXT("Fast Bolder (75% + Close)"), 175.f }
			};
			Sw.Apply = [](float ScaleVal)
			{
				const int32 CodeVal = FMath::RoundToInt(ScaleVal);
				const bool bWantBolder = (CodeVal == 175);
				const int32 ScalePct = bWantBolder ? 75 : (CodeVal > 0 ? CodeVal : 100);
				FFastMode::StylePreset = bWantBolder ? 1 : 0;
				if (CodeVal <= 0)
				{
					FFastMode::SetEnabled(false);
				}
				else
				{
					FFastMode::SetEnabledWithScale(true, ScalePct);
					FFastMode::Refresh();
				}
			};
		}
		{
			FSpeedSwitch& Sw = SwitchList.AddDefaulted_GetRef();
			Sw.Key = "FastTweak";
			Sw.Category = TEXT("FastTweak");
			Sw.Title = TEXT("Fast mode variants at 100%");
			Sw.Choices = {
				{ TEXT("Off (as set)"), 0.f },
				{ TEXT("Fast default (Near180+LowTSR)"), 1.f },
				{ TEXT("Fast + Full-map kept shadows"), 2.f },
				{ TEXT("Fast + Big shadow proxies"), 3.f },
				{ TEXT("Fast + Lean TSR"), 4.f },
				{ TEXT("Fast + FXAA"), 5.f },
				{ TEXT("Fast + No occlusion queries"), 6.f }
			};
			Sw.Apply = [](float ModeVal)
			{
				const int32 ModeIdx = FMath::RoundToInt(ModeVal);
				FFastMode::StylePreset = 0;
				FFastMode::ShadowPreset = (ModeIdx == 2) ? 1 : 0;
				FFastMode::bBigShadowProxies = (ModeIdx == 3);
				FFastMode::SmoothPreset = (ModeIdx == 4) ? 1 : (ModeIdx == 5) ? 3 : 0;
				FFastMode::OccPreset = (ModeIdx == 6) ? 1 : 0;
				if (ModeIdx <= 0)
				{
					FFastMode::SetEnabled(false);
				}
				else if (!FFastMode::IsEnabled())
				{
					FFastMode::SetEnabledWithScale(true, 100);
				}
				else
				{
					FFastMode::Refresh();
				}
			};
		}
		if (FParse::Param(FCommandLine::Get(), TEXT("FastMode")))
		{
			FFastMode::SetEnabled(true);
		}
	}

	static FDelayedAutoRegisterHelper RegisterFastMode(
		EDelayedRegisterRunPhase::ObjectSystemReady,
		[] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&RegisterSwitches); });

	static FTunePageMaker FastModePage(TEXT("Fast mode"), 49, [](FTunePage& FastPage, UTunePanel& FastPanel)
	{
		UTunePanel* FastPanelPtr = &FastPanel;

		FastPage.Switch(TEXT("Fast picture mode"), "FastModeOn",
			[] { return FFastMode::IsEnabled(); },
			[FastPanelPtr](bool bToggleOn)
			{
				if (FastPanelPtr && FastPanelPtr->IsOpen() && !FSafeFile::IsTest())
				{
					FGameSettings::Get().Set("qual", bToggleOn ? 4 : FFastMode::LastNonFastQuality(), FastPanelPtr->World());
				}
				FFastMode::SetEnabled(bToggleOn);
			}).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Fast strength"), "FastStylePreset",
			[] { return TArray<FString>{ TEXT("Balanced (100%, crisp)"), TEXT("Bolder (75%, close shadows, steeper LOD)") }; },
			[] { return FFastMode::StylePreset; },
			[](int32 ChoiceIdx) { FFastMode::StylePreset = FMath::Clamp(ChoiceIdx, 0, 1); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Shadows in Fast"), "FastShadowPreset",
			[] { return TArray<FString>{ TEXT("Kept shadows (Near 180m)"), TEXT("Kept shadows (Full map)"), TEXT("Kept shadows (Close 110m)"), TEXT("Kept + Frozen map"), TEXT("Tuned VSM"), TEXT("Off") }; },
			[] { return FFastMode::ShadowPreset; },
			[](int32 ChoiceIdx) { FFastMode::ShadowPreset = FMath::Clamp(ChoiceIdx, 0, 5); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Switch(TEXT("Simple shadow shapes in Fast"), "FastBigShadowProxies",
			[] { return FFastMode::bBigShadowProxies; },
			[](bool bToggleOn) { FFastMode::bBigShadowProxies = bToggleOn; FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Edge smoothing in Fast"), "FastSmoothPreset",
			[] { return TArray<FString>{ TEXT("Low TSR (100%)"), TEXT("Lean TSR (100%)"), TEXT("TAA + sharpen"), TEXT("FXAA + sharpen"), TEXT("Ultra TSR") }; },
			[] { return FFastMode::SmoothPreset; },
			[](int32 ChoiceIdx) { FFastMode::SmoothPreset = FMath::Clamp(ChoiceIdx, 0, 4); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Dark corners (SSAO) in Fast"), "FastAoPreset",
			[] { return TArray<FString>{ TEXT("Off (brightest)"), TEXT("1 step"), TEXT("Ultra (2 steps)") }; },
			[] { return FFastMode::AoPreset; },
			[](int32 ChoiceIdx) { FFastMode::AoPreset = FMath::Clamp(ChoiceIdx, 0, 2); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Water reflections in Fast"), "FastWaterPreset",
			[] { return TArray<FString>{ TEXT("Sky only (half-res)"), TEXT("Ultra mirrors (SSR)"), TEXT("Off") }; },
			[] { return FFastMode::WaterPreset; },
			[](int32 ChoiceIdx) { FFastMode::WaterPreset = FMath::Clamp(ChoiceIdx, 0, 2); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Glow & film grain in Fast"), "FastPostPreset",
			[] { return TArray<FString>{ TEXT("Light glow, no grain"), TEXT("No glow, no grain"), TEXT("Ultra") }; },
			[] { return FFastMode::PostPreset; },
			[](int32 ChoiceIdx) { FFastMode::PostPreset = FMath::Clamp(ChoiceIdx, 0, 2); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Puffs & faded weapons in Fast"), "FastEffectsPreset",
			[] { return TArray<FString>{ TEXT("Trimmed & clean"), TEXT("Ultra (all drawn)") }; },
			[] { return FFastMode::EffectsPreset; },
			[](int32 ChoiceIdx) { FFastMode::EffectsPreset = FMath::Clamp(ChoiceIdx, 0, 1); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Model detail & distance in Fast"), "FastLodPreset",
			[] { return TArray<FString>{ TEXT("Sooner (1.6x, Nanite 2px)"), TEXT("Ultra"), TEXT("Bolder (2.2x, Nanite 3px)") }; },
			[] { return FFastMode::LodPreset; },
			[](int32 ChoiceIdx) { FFastMode::LodPreset = FMath::Clamp(ChoiceIdx, 0, 2); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Choice(TEXT("Hidden-object checks in Fast"), "FastOccPreset",
			[] { return TArray<FString>{ TEXT("Smart adaptive (towers vs weapons)"), TEXT("GPU only (no queries)"), TEXT("HZB (1)"), TEXT("Default (2f buffer)") }; },
			[] { return FFastMode::OccPreset; },
			[](int32 ChoiceIdx) { FFastMode::OccPreset = FMath::Clamp(ChoiceIdx, 0, 3); FFastMode::Refresh(); }).Starts(0).EveryCar();

		FastPage.Number(TEXT("Fast render size override"), TEXT("%"), "FastScalePct", 5, 65, 100, 0,
			[] { return double(FFastMode::FastScalePct); },
			[](double PctVal) { FFastMode::FastScalePct = FMath::Clamp(FMath::RoundToInt(PctVal), 65, 100); FFastMode::Refresh(); }).Starts(100).EveryCar();
	});
}

bool FFastMode::IsEnabled() { return FastModeLocal::bFastActive; }

void FFastMode::NoteNonFastQuality(int32 Qual)
{
	if (Qual >= 0 && Qual <= 3) FastModeLocal::SavedNonFastQual = Qual;
}

int32 FFastMode::LastNonFastQuality() { return FastModeLocal::SavedNonFastQual; }

void FFastMode::SetEnabled(bool bEnable)
{
	SetEnabledWithScale(bEnable, 100);
}

void FFastMode::SetEnabledWithScale(bool bEnable, int32 OverrideScalePct)
{
	using namespace FastModeLocal;
	const int32 ClampedScale = FMath::Clamp(OverrideScalePct, 50, 100);
	if (bFastActive == bEnable && ActiveScaleOverride == ClampedScale) return;
	RestoreAll();
	bFastActive = bEnable;
	ActiveScaleOverride = ClampedScale;
	if (bFastActive) ApplyAllActive();
}

void FFastMode::Refresh()
{
	using namespace FastModeLocal;
	if (!bFastActive) return;
	RestoreAll();
	ApplyAllActive();
}
