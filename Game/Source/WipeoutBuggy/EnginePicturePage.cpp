// The "Engine & picture" page of the F1 menu: live switches for every picture-affecting scalability default,
// shader/VRS option, and garbage collection setting, so changes can be A/B compared while playing.
#include "Arsenal.h"
#include "Crowd.h"
#include "Engine/Engine.h"
#include "Finds.h"
#include "GameFirst.h"
#include "HAL/IConsoleManager.h"
#include "LookOne.h"
#include "MapActors.h"
#include "MaxAct.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "SharedSettings.h"
#include "SignKit.h"
#include "SpeedSwitches.h"
#include "TankActor.h"
#include "TowerArt.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"
#include "ViewCull.h"

namespace EnginePicture
{
	static int32 GetIntVar(const TCHAR* VarName, int32 Fallback)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(VarName)) return Var->GetInt();
		return Fallback;
	}

	static float GetFloatVar(const TCHAR* VarName, float Fallback)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(VarName)) return Var->GetFloat();
		return Fallback;
	}

	static void SetIntVar(const TCHAR* VarName, int32 Val)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(VarName)) Var->Set(Val, ECVF_SetByCode);
	}

	static void SetFloatVar(const TCHAR* VarName, float Val)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(VarName)) Var->Set(Val, ECVF_SetByCode);
	}

	static int32 IndexOfClosest(int32 Current, const int32* Allowed, int32 Count)
	{
		int32 BestIdx = 0;
		int32 BestDist = FMath::Abs(Current - Allowed[0]);
		for (int32 Idx = 1; Idx < Count; ++Idx)
		{
			const int32 Dist = FMath::Abs(Current - Allowed[Idx]);
			if (Dist < BestDist) { BestDist = Dist; BestIdx = Idx; }
		}
		return BestIdx;
	}

	static FTunePageMaker Page(TEXT("Engine & picture"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* PanelPtr = &Panel;

		P.Number(TEXT("Render resolution scale"), TEXT("%"), "EngScreenPct", 5, 50, 100, 0,
			[] { return double(GetFloatVar(TEXT("r.ScreenPercentage"), 100.f)); },
			[](double Val) { SetFloatVar(TEXT("r.ScreenPercentage"), float(Val)); }).EveryCar();

		P.Choice(TEXT("TSR history resolution"), "EngTsrHistory",
			[] { return TArray<FString>{ TEXT("100% (screen)"), TEXT("200% (4K supersample)") }; },
			[] { return GetFloatVar(TEXT("r.TSR.History.ScreenPercentage"), 100.f) >= 150.f ? 1 : 0; },
			[](int32 ChoiceIdx) { SetFloatVar(TEXT("r.TSR.History.ScreenPercentage"), ChoiceIdx == 1 ? 200.f : 100.f); }).EveryCar();

		P.Choice(TEXT("TSR update quality"), "EngTsrUpdate",
			[] { return TArray<FString>{ TEXT("Low (0)"), TEXT("Medium (1)"), TEXT("High (2)"), TEXT("Epic (3)") }; },
			[] { return FMath::Clamp(GetIntVar(TEXT("r.TSR.History.UpdateQuality"), 2), 0, 3); },
			[](int32 ChoiceIdx) { SetIntVar(TEXT("r.TSR.History.UpdateQuality"), FMath::Clamp(ChoiceIdx, 0, 3)); }).EveryCar();

		P.Choice(TEXT("TSR anti-aliasing quality"), "EngTsrRejectAA",
			[] { return TArray<FString>{ TEXT("Off (0)"), TEXT("High (1)"), TEXT("Epic (2)") }; },
			[] { return FMath::Clamp(GetIntVar(TEXT("r.TSR.RejectionAntiAliasingQuality"), 1), 0, 2); },
			[](int32 ChoiceIdx) { SetIntVar(TEXT("r.TSR.RejectionAntiAliasingQuality"), FMath::Clamp(ChoiceIdx, 0, 2)); }).EveryCar();

		P.Choice(TEXT("Scene color precision"), "EngSceneColor",
			[] { return TArray<FString>{ TEXT("32-bit (fast)"), TEXT("64-bit (FP16)") }; },
			[] { return GetIntVar(TEXT("r.SceneColorFormat"), 3) >= 4 ? 1 : 0; },
			[](int32 ChoiceIdx) { SetIntVar(TEXT("r.SceneColorFormat"), ChoiceIdx == 1 ? 4 : 3); }).EveryCar();

		P.Choice(TEXT("Water reflections"), "EngWaterRefl",
			[] { return TArray<FString>{ TEXT("Off (0)"), TEXT("Sky only (2)"), TEXT("Screen reflections (3)") }; },
			[] { static const int32 Opts[] = { 0, 2, 3 }; return IndexOfClosest(GetIntVar(TEXT("r.Water.SingleLayer.Reflection"), 3), Opts, 3); },
			[](int32 ChoiceIdx) { static const int32 Opts[] = { 0, 2, 3 }; SetIntVar(TEXT("r.Water.SingleLayer.Reflection"), Opts[FMath::Clamp(ChoiceIdx, 0, 2)]); }).EveryCar();

		P.Choice(TEXT("Water reflection quality"), "EngSsrQual",
			[] { return TArray<FString>{ TEXT("Off (0)"), TEXT("Low (1)"), TEXT("High (2)"), TEXT("Ultra (3)") }; },
			[] { return FMath::Clamp(GetIntVar(TEXT("r.SSR.Quality"), 2), 0, 3); },
			[](int32 ChoiceIdx) { SetIntVar(TEXT("r.SSR.Quality"), FMath::Clamp(ChoiceIdx, 0, 3)); }).EveryCar();

		P.Choice(TEXT("Water reflection color"), "EngSsrHalf",
			[] { return TArray<FString>{ TEXT("Half size"), TEXT("Full size") }; },
			[] { return GetIntVar(TEXT("r.SSR.HalfResSceneColor"), 1) == 0 ? 1 : 0; },
			[](int32 ChoiceIdx) { SetIntVar(TEXT("r.SSR.HalfResSceneColor"), ChoiceIdx == 1 ? 0 : 1); }).EveryCar();

		P.Choice(TEXT("Ambient occlusion detail"), "EngSsaoLevels",
			[] { return TArray<FString>{ TEXT("Off (0)"), TEXT("Low (1)"), TEXT("High (2)"), TEXT("Full (-1)") }; },
			[]
			{
				const int32 Levels = FCString::Atoi(*FSharedSettings::Own(TEXT("r.AmbientOcclusionLevels"), TEXT("2")));
				if (Levels < 0) return 3;
				return FMath::Clamp(Levels, 0, 2);
			},
			[](int32 ChoiceIdx)
			{
				static const int32 Opts[] = { 0, 1, 2, -1 };
				FSharedSettings::SetOwn(TEXT("r.AmbientOcclusionLevels"), FString::FromInt(Opts[FMath::Clamp(ChoiceIdx, 0, 3)]));
				FLookOne::Refresh();
			}).EveryCar();

		P.Number(TEXT("Ambient occlusion quality"), TEXT("%"), "EngSsaoQual", 25, 0, 100, 0,
			[] { return double(GetFloatVar(TEXT("r.AmbientOcclusionMaxQuality"), 100.f)); },
			[](double Val) { SetFloatVar(TEXT("r.AmbientOcclusionMaxQuality"), float(Val)); }).EveryCar();

		P.Choice(TEXT("Translucency light grid"), "EngTransVol",
			[] { return TArray<FString>{ TEXT("Low (24)"), TEXT("Medium (32)"), TEXT("High (48)"), TEXT("Ultra (64)") }; },
			[] { static const int32 Opts[] = { 24, 32, 48, 64 }; return IndexOfClosest(GetIntVar(TEXT("r.TranslucencyLightingVolume.Dim"), 32), Opts, 4); },
			[](int32 ChoiceIdx) { static const int32 Opts[] = { 24, 32, 48, 64 }; SetIntVar(TEXT("r.TranslucencyLightingVolume.Dim"), Opts[FMath::Clamp(ChoiceIdx, 0, 3)]); }).EveryCar();

		P.Switch(TEXT("Translucency light blur"), "EngTransBlur",
			[] { return GetIntVar(TEXT("r.TranslucencyLightingVolume.Blur"), 0) != 0; },
			[](bool bOn) { SetIntVar(TEXT("r.TranslucencyLightingVolume.Blur"), bOn ? 1 : 0); }).EveryCar();

		P.Switch(TEXT("Volumetric fog"), "EngVolFog",
			[] { return GetIntVar(TEXT("r.VolumetricFog"), 0) != 0; },
			[](bool bOn) { SetIntVar(TEXT("r.VolumetricFog"), bOn ? 1 : 0); }).EveryCar();

		P.Switch(TEXT("Anisotropic materials"), "EngAnisoMat",
			[] { return GetIntVar(TEXT("r.AnisotropicMaterials"), 0) != 0; },
			[](bool bOn) { SetIntVar(TEXT("r.AnisotropicMaterials"), bOn ? 1 : 0); }).EveryCar();

		P.Switch(TEXT("Software variable-rate shading"), "EngSoftVrs",
			[] { return GetIntVar(TEXT("r.VRS.EnableSoftware"), 1) != 0; },
			[](bool bOn)
			{
				SetIntVar(TEXT("r.VRS.EnableSoftware"), bOn ? 1 : 0);
				SetIntVar(TEXT("r.VRS.ContrastAdaptiveShading"), bOn ? 1 : 0);
			}).EveryCar();

		P.Choice(TEXT("Who skips hidden things"), "EngAskHidden",
			[] { return TArray<FString>{ TEXT("Ask the card and wait (normal)"), TEXT("Card alone"), TEXT("Card alone, threads in step (faster, big things may vanish)") }; },
			[] { return GetIntVar(TEXT("r.AllowOcclusionQueries"), 1) != 0 ? 0 : GetIntVar(TEXT("r.GTSyncType"), 0) == 1 ? 2 : 1; },
			[](int32 ChoiceIdx)
			{
				SetIntVar(TEXT("r.AllowOcclusionQueries"), ChoiceIdx == 0 ? 1 : 0);
				SetIntVar(TEXT("r.InstanceCulling.OcclusionCull"), ChoiceIdx == 0 ? 0 : 1);
				SetIntVar(TEXT("r.GTSyncType"), ChoiceIdx == 2 ? 1 : 0);
			}).EveryCar(); // starts as DefaultEngine.ini says

		P.Switch(TEXT("Windows lets the game go first while it's in front"), "EngGameFirst",
			[] { return FGameFirst::IsOn(); },
			[](bool bOn)
			{
				if (bOn == FGameFirst::IsOn()) return;
				FGameFirst::Set(bOn);
				// "What costs speed" has a line for the same thing. It says the same from here on, in the menu and in the saved values,
				// or the older choice over there would come back at the next start and "Reset every switch" would pass this one by.
				for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "GameFirst") Sw.Now = bOn == FGameFirst::ComesOn() ? 0 : bOn ? 1 : 2;
			}).EveryCar();
		P.Action(TEXT("The game's priority in Windows right now"), nullptr, [] { return FGameFirst::Summary(); });
		P.Switch(TEXT("Keep shader and background pools at lowest priority while game goes first"), "EngCalmPools",
			[] { return FGameFirst::IsCalmPoolsOn(); },
			[](bool bOn)
			{
				if (bOn == FGameFirst::IsCalmPoolsOn()) return;
				FGameFirst::SetCalmPools(bOn);
				// Keep the matching line on "What costs speed" in sync so both pages, saved values, and ResetAll agree.
				for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "CalmPools") Sw.Now = bOn ? 1 : 0;
			}).EveryCar();
		P.Action(TEXT("Shader and background pools held at lowest right now"), nullptr, [] { return FGameFirst::PoolsSummary(); });

		P.Choice(TEXT("HZB occlusion culling"), "EngHzbOcc",
			[] { return TArray<FString>{ TEXT("Hardware queries (0)"), TEXT("HZB (1)") }; },
			[] { return FCString::Atoi(*FSharedSettings::Own(TEXT("r.HZBOcclusion"), TEXT("0"))) != 0 ? 1 : 0; },
			[](int32 ChoiceIdx) { FSharedSettings::SetOwn(TEXT("r.HZBOcclusion"), ChoiceIdx > 0 ? TEXT("1") : TEXT("0")); FLookOne::Refresh(); }).EveryCar();

		// More room makes things come out from behind others a little earlier, and hides a little less.
		P.Choice(TEXT("Room around things when testing if they're hidden"), "EngHideRoom",
			[] { return TArray<FString>{ TEXT("None"), TEXT("40 cm"), TEXT("80 cm") }; },
			[] { return FMath::Clamp(FMath::RoundToInt(GetFloatVar(TEXT("r.ExpandAllOcclusionTestedBBoxesAmount"), 0.f) / 40.f), 0, 2); },
			[](int32 ChoiceIdx) { SetFloatVar(TEXT("r.ExpandAllOcclusionTestedBBoxesAmount"), FMath::Clamp(ChoiceIdx, 0, 2) * 40.f); }).EveryCar();

		P.Choice(TEXT("Buffered occlusion queries"), "EngOccBuf",
			[] { return TArray<FString>{ TEXT("1 frame (sync)"), TEXT("2 frames (default)"), TEXT("3 frames") }; },
			[] { return FMath::Clamp(GetIntVar(TEXT("r.NumBufferedOcclusionQueries"), 2) - 1, 0, 2); },
			[](int32 ChoiceIdx) { SetIntVar(TEXT("r.NumBufferedOcclusionQueries"), FMath::Clamp(ChoiceIdx + 1, 1, 3)); }).EveryCar();

		P.Choice(TEXT("VSM sun shadow density"), "EngVsmBias",
			[] { return TArray<FString>{ TEXT("Normal (bias 0, 4x2 SMRT)"), TEXT("Old Ultra (-1.5 bias, 8x4 SMRT)") }; },
			[] { return GetFloatVar(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"), 0.f) < -0.5f ? 1 : 0; },
			[](int32 ChoiceIdx)
			{
				const bool bOld = ChoiceIdx == 1;
				SetFloatVar(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"), bOld ? -1.5f : 0.f);
				SetFloatVar(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving"), bOld ? -1.5f : 0.f);
				SetIntVar(TEXT("r.Shadow.Virtual.NonNanite.IncludeInCoarsePages"), bOld ? 1 : 0);
				SetIntVar(TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional"), bOld ? 8 : 4);
				SetIntVar(TEXT("r.Shadow.Virtual.SMRT.SamplesPerRayDirectional"), bOld ? 4 : 2);
				FSharedSettings::SetOwn(TEXT("r.Shadow.RadiusThreshold"), bOld ? TEXT("0.01") : TEXT("0.03"));
			}).EveryCar();

		P.Switch(TEXT("GPU instance occlusion culling"), "EngInstOcc",
			[] { return GetIntVar(TEXT("r.InstanceCulling.OcclusionCull"), 0) != 0; },
			[](bool bOn) { SetIntVar(TEXT("r.InstanceCulling.OcclusionCull"), bOn ? 1 : 0); }).EveryCar();

		P.Switch(TEXT("Skip off-screen crowd drawing"), "EngCullCrowd",
			[] { return FViewCull::bCrowdCull; },
			[](bool bOn) { FViewCull::bCrowdCull = bOn; }).EveryCar();

		P.Switch(TEXT("Skip off-screen splashes & puffs"), "EngCullFx",
			[] { return FViewCull::bFxCull; },
			[](bool bOn) { FViewCull::bFxCull = bOn; }).EveryCar();

		P.Switch(TEXT("Skip off-screen weapon props"), "EngCullProps",
			[] { return FViewCull::bPropCull; },
			[](bool bOn) { FViewCull::bPropCull = bOn; }).EveryCar();

		P.Switch(TEXT("Skip off-screen birds & wildlife"), "EngCullNature",
			[] { return FViewCull::bNatureCull; },
			[](bool bOn) { FViewCull::bNatureCull = bOn; }).EveryCar();

		P.Switch(TEXT("Camera-cut safe view culling"), "EngCullCutSafe",
			[] { return FViewCull::bCutSafe; },
			[](bool bOn) { FViewCull::bCutSafe = bOn; }).EveryCar();

		P.Switch(TEXT("Hide idle instance pools"), "EngHideEmpty",
			[] { return FViewCull::bHideEmptyPools; },
			[](bool bOn) { FViewCull::bHideEmptyPools = bOn; }).EveryCar();

		P.Switch(TEXT("Crowd active-pool draw list"), "EngCrowdActivePools",
			[] { return ACrowd::bActivePools; },
			[](bool bOn)
			{
				ACrowd::bActivePools = bOn;
				for (TObjectIterator<ACrowd> It; It; ++It)
					if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
						It->SyncActivePools();
			}).EveryCar();

		P.Switch(TEXT("Lazy velocity & static WPO off (props/finds)"), "EngPropLazyVel",
			[] { return FPropArt::bLazyVelocity; },
			[](bool bOn)
			{
				FPropArt::bLazyVelocity = bOn;
				FPropArt::SyncAllLazyVelocity();
			}).EveryCar();

		P.Switch(TEXT("Tighter far culling on map finds"), "EngFindsCull",
			[] { return AFinds::bTightCull; },
			[](bool bOn) { AFinds::bTightCull = bOn; }).EveryCar();

		P.Switch(TEXT("Instanced Max Volume sweatbands"), "EngMaxBandsInst",
			[] { return FMax::bInstanceBands; },
			[](bool bOn) { FMax::bInstanceBands = bOn; }).EveryCar();

		P.Switch(TEXT("Instanced tower FX & no FX shadows"), "EngTowerFxClean",
			[] { return FTowerArt::bCleanTowerFx; },
			[](bool bOn)
			{
				FTowerArt::bCleanTowerFx = bOn;
				for (TObjectIterator<ARoundGame> It; It; ++It)
					if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
						if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RefreshCleanTowerFx();
			}).EveryCar();

		P.Switch(TEXT("Cull tiny far scenery props"), "EngCullScenery",
			[] { return FViewCull::bSceneryCull; },
			[PanelPtr](bool bOn)
			{
				FViewCull::bSceneryCull = bOn;
				AArtInstances::ApplySceneryCull(PanelPtr->World());
			}).EveryCar();

		P.Switch(TEXT("Cache minimap roads & crowd dots"), "EngMiniCache",
			[] { return FViewCull::bMinimapCache; },
			[](bool bOn) { FViewCull::bMinimapCache = bOn; }).EveryCar();

		P.Switch(TEXT("Cache UI font & text sizes"), "EngUiMeasure",
			[] { return Sign::bMeasureCache; },
			[](bool bOn) { Sign::bMeasureCache = bOn; }).EveryCar();

		P.Switch(TEXT("Static water-tank shell parts"), "EngTankStatic",
			[] { return ATankActor::bStaticSplit; },
			[](bool bOn)
			{
				ATankActor::bStaticSplit = bOn;
				for (TObjectIterator<ATankActor> It; It; ++It)
					if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
						It->SyncMobility();
			}).EveryCar();

		P.Switch(TEXT("Fast weapon & boss draw path"), "EngWeaponsDrawFast",
			[] { return AArsenal::bDrawFast && FPropArt::bFastPath; },
			[](bool bOn)
			{
				AArsenal::bDrawFast = bOn;
				FPropArt::bFastPath = bOn;
			}).EveryCar();

		P.Switch(TEXT("Cached world lookups & batched birds"), "EngNatureWorldFast",
			[] { return FViewCull::bWorldFast; },
			[](bool bOn) { FViewCull::bWorldFast = bOn; }).EveryCar();

		P.Number(TEXT("Global puff limit"), TEXT(""), "EngMaxPuffs", 60, 120, 1200, 0,
			[] { return double(FViewCull::MaxGlobalPuffs); },
			[](double Val) { FViewCull::MaxGlobalPuffs = FMath::RoundToInt(Val); }).EveryCar();

		P.Number(TEXT("Max effect spawn distance"), TEXT("m"), "EngFxDist", 10, 50, 300, 0,
			[] { return double(FViewCull::FxMaxDistM); },
			[](double Val) { FViewCull::FxMaxDistM = float(Val); }).EveryCar();

		P.Number(TEXT("Texture streaming pool"), TEXT("MB"), "EngTexPool", 250, 500, 3000, 0,
			[] { return double(GetFloatVar(TEXT("r.Streaming.PoolSize"), 2000.f)); },
			[](double Val) { SetFloatVar(TEXT("r.Streaming.PoolSize"), float(Val)); }).EveryCar();

		P.Number(TEXT("Texture streaming scan cadence"), TEXT("f"), "EngStreamFrames", 5, 5, 60, 0,
			[] { return double(GetIntVar(TEXT("r.Streaming.FramesForFullUpdate"), 30)); },
			[](double Val) { SetIntVar(TEXT("r.Streaming.FramesForFullUpdate"), FMath::RoundToInt(Val)); }).EveryCar();

		P.Number(TEXT("Memory cleanup interval"), TEXT("s"), "EngGcInterval", 30, 60, 300, 0,
			[] { return double(GetFloatVar(TEXT("gc.TimeBetweenPurgingPendingKillObjects"), 180.f)); },
			[](double Val) { SetFloatVar(TEXT("gc.TimeBetweenPurgingPendingKillObjects"), float(Val)); }).EveryCar();

		P.Switch(TEXT("Clean up memory between waves"), "EngWaveGc",
			[] { return ARoundGame::bWaveBreakGC; },
			[](bool bOn) { ARoundGame::bWaveBreakGC = bOn; }).EveryCar();

		P.Number(TEXT("But only if the last time is this long ago"), TEXT("s"), "EngWaveGcEvery", 30, 0, 300, 0,
			[] { return double(ARoundGame::WaveBreakGCEvery); },
			[](double Val) { ARoundGame::WaveBreakGCEvery = float(Val); }).EveryCar();

		P.Action(TEXT("Run memory cleanup now"),
			[PanelPtr]
			{
				if (GEngine) GEngine->ForceGarbageCollection(false);
				PanelPtr->Say(TEXT("Memory cleanup scheduled"), 2.f);
			});
	});
}
