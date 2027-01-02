// Cheaper light and shadows: the F1 page "Light & shadows", and its switches for -SpeedCompare=.
// Everything is in this one file. It adds its switches to FSpeedSwitches by itself once the engine is up.
//
//   -SpeedTest=crowd_700 -SpeedCompare=LightShadows              all switches below, one after the other
//   -SpeedTest=crowd_700 -SpeedCompare=ShadowTurns+SmoothBeside  only these
//   -SpeedTest=crowd_700 -SpeedCompare=Try "-SpeedTry=NoBloom:r.BloomQuality=0;Tiny:r.ScreenPercentage=50|r.BloomQuality=0"
//                                                                any console settings, without a new build
#include "Crowd.h"
#include "FlatPaint.h"
#include "HAL/IConsoleManager.h"
#include "LookOne.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "PhoneHeat.h"
#include "QualityShadows.h"
#include "SceneryCasters.h"
#include "SharedSettings.h"
#include "SoftSpots.h"
#include "SpeedSwitches.h"
#include "SunShadows.h"
#include "TowerShadows.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"

namespace LightShadows
{
	// The starting point of both cascade tests is the same as in the switch Csm4, so their results can be compared.
#define WB_CASCADES "r.Shadow.Virtual.Enable=0|r.Shadow.CSM.MaxCascades=4|r.Shadow.MaxCSMResolution=2048|r.Shadow.DistanceScale=0.95|r.Shadow.RadiusThreshold=0.025"
	// Bits 0 and 1: the two nearest cascades, up to about 40 m. Whatever moves there is redrawn in every picture.
#define WB_IN_TURNS "r.Shadow.CSMShadowDepthReuse=1|r.Shadow.CSMShadowDepthReuse.SeparateDynamic=1|r.Shadow.CSMShadowDepthReuse.DynamicInterval=1|r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask=3"

	static void AddSwitch(const TCHAR* Category, FName Key, const TCHAR* Title, const TCHAR* Vars, TArray<FSpeedSwitch::FChoice> Choices)
	{
		for (const FSpeedSwitch& Existing : FSpeedSwitches::All())
		{
			if (Existing.Key == Key && FCString::Stricmp(Existing.Category, Category) == 0) return;
		}
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = Key; Sw.Category = Category; Sw.Title = Title; Sw.Vars = Vars;
		Sw.Choices.Add({ TEXT("As set"), 0.f });
		Sw.Choices.Append(MoveTemp(Choices));
	}

	static void SetStandIns(bool bOn)
	{
		if (ACrowd::bShadowStandIns == bOn) return;
		ACrowd::bShadowStandIns = bOn;
		for (TObjectIterator<ACrowd> It; It; ++It)
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && It->GetWorld() && It->GetWorld()->IsGameWorld()) It->SyncShadowStandIns();
	}

	/** Switches made from -SpeedTry="Name:var=value|var=value;Name:var=value". */
	static void AddTries()
	{
		FString Line;
		if (!FParse::Value(FCommandLine::Get(), TEXT("SpeedTry="), Line, false)) return;
		static TArray<TUniquePtr<FString>> Texts; // the switches only point at their texts
		TArray<FString> Tries;
		Line.TrimQuotes().ParseIntoArray(Tries, TEXT(";"));
		for (const FString& Try : Tries)
		{
			FString Name, Vars;
			if (!Try.Split(TEXT(":"), &Name, &Vars) || Name.IsEmpty() || !Vars.Contains(TEXT("=")))
			{
				UE_LOG(LogTemp, Warning, TEXT("SpeedTry: '%s' needs the form Name:var=value|var=value"), *Try);
				continue;
			}
			const TCHAR* Title = **Texts.Add_GetRef(MakeUnique<FString>(TEXT("Try: ") + Vars));
			const TCHAR* Kept = **Texts.Add_GetRef(MakeUnique<FString>(Vars.TrimStartAndEnd()));
			AddSwitch(TEXT("Try"), FName(*Name.TrimStartAndEnd()), Title, Kept, { { TEXT("On"), 1.f } });
		}
	}

	static void AddSwitches()
	{
		const TCHAR* Cat = TEXT("LightShadows");
		AddSwitch(Cat, "ShadowTurns", TEXT("Cascades, far shadows redrawn in turns"), TEXT(WB_CASCADES "|" WB_IN_TURNS "|r.Shadow.CSMShadowDepthReuse.Interval"),
			{ { TEXT("Every 2nd picture"), 2.f }, { TEXT("Every 3rd picture"), 3.f }, { TEXT("Every 4th picture"), 4.f } });
		AddSwitch(Cat, "ShadowKeep", TEXT("Cascades, shadows of still things kept"), TEXT(WB_CASCADES "|r.Shadow.CSMCaching=1"), { { TEXT("On"), 1.f } });
		AddSwitch(Cat, "ShadowHalf", TEXT("Look up today's shadows at a smaller size"), TEXT("r.Shadow.Virtual.ProjectionResolutionScale"), { { TEXT("75%"), 0.75f }, { TEXT("50%"), 0.5f } });
		AddSwitch(Cat, "ShadowLean", TEXT("Today's shadows as Fortnite sets them"),
			TEXT("r.Shadow.Virtual.NonNanite.IncludeInCoarsePages=0|r.Shadow.Virtual.ResolutionLodBiasDirectional=0|r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving=0"), { { TEXT("On"), 1.f } });
		AddSwitch(Cat, "SmoothBeside", TEXT("Smoothing runs beside other work"), TEXT("r.TSR.AsyncCompute"), { { TEXT("All of it (3)"), 3.f }, { TEXT("None (0)"), 0.f } });
		AddSwitch(Cat, "NoNanite", TEXT("Everything as ordinary models"), TEXT("r.Nanite"), { { TEXT("On"), 0.f } });
		AddSwitch(Cat, "CornersOne", TEXT("Dark corners in one step"), TEXT("r.AmbientOcclusionLevels"), { { TEXT("On"), 1.f } });
		AddSwitch(Cat, "FewPixels", TEXT("Hardly any pixels, shows the limit"), TEXT("r.ScreenPercentage"), { { TEXT("25%"), 25.f } });
		AddSwitch(Cat, "AllCheap", TEXT("Every cheap setting of light and picture at once"),
			TEXT(WB_CASCADES "|" WB_IN_TURNS "|r.Shadow.CSMShadowDepthReuse.Interval=3|r.AntiAliasingMethod=2|r.HZBOcclusion=1|r.AmbientOcclusionLevels=0|r.BloomQuality=0"), { { TEXT("On"), 1.f } });
		{
			FPhoneHeat::ApplyShadowDefaultsOnce();
			FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
			Sw.Key = "ShadowStandIns"; Sw.Category = Cat; Sw.Title = TEXT("One simple mesh casts the shadows of a kind of surfer");
			Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
			Sw.Now = ACrowd::bShadowStandIns ? 1 : 0;
			Sw.Apply = [](float Val) { SetStandIns(Val > 0.5f); };
		}
		AddTries();
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find them.
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitches); });

	static int32 Get(const TCHAR* Name, int32 Fallback) { const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name); return Var ? Var->GetInt() : Fallback; }
	static float GetFloat(const TCHAR* Name, float Fallback) { const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name); return Var ? Var->GetFloat() : Fallback; }
	static void Set(const TCHAR* Name, float Val)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name)) Var->Set(*FString::SanitizeFloat(Val, 0), ECVF_SetByCode);
	}

	static constexpr int32 Smoothers[] = { 4, 2, 1, 0 };
	static constexpr int32 FreshMasks[] = { -2, 1, 3, 7, -1 };
	static constexpr int32 CascadeSizes[] = { 1024, 2048, 3072, 4096 };

	template <int32 Num> static int32 Place(const int32 (&List)[Num], int32 Val, int32 Fallback)
	{
		for (int32 Index = 0; Index < Num; ++Index) if (List[Index] == Val) return Index;
		return Fallback;
	}

	static FTunePageMaker Page(TEXT("Light & shadows"), 51, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* PanelPtr = &Panel;

		P.Choice(TEXT("Look 1: nearly the same picture as before, faster"), "LightLookOne", [] { return FLookOne::Names(); },
			[] { return int32(FLookOne::Way()); }, [](int32 ChoiceIdx) { FLookOne::Set(FLookOne::EWay(FMath::Clamp(ChoiceIdx, 0, 2))); }).Starts(0).EveryCar();
		P.Action(TEXT("Look 1 right now"), [] {}, [] { return FLookOne::Summary(); }).OnlyShown();

		P.Action(TEXT("Active shadow setup"), [] {}, [PanelPtr] { return FSunShadows::ActiveSummary(PanelPtr->World()); }).OnlyShown();

		// Primary owner switch: OFF by default (Virtual shadow maps vs Sun shadows that keep what stands still).
		P.Choice(TEXT("Sun shadows that keep what stands still"), "LightShadowKeepStill",
			[] { return TArray<FString>{ TEXT("Off (virtual shadow maps)"), TEXT("On (keep what stands still)") }; },
			[] { return FSunShadows::bKeepStill ? 1 : 0; },
			[](int32 ChoiceIdx) { FSunShadows::SetKeepStill(ChoiceIdx == 1); }).Starts(0).EveryCar();

		P.Switch(TEXT("Low and Medium without look 1: cheaper cascaded shadows"), "LightLowCascades",
			[] { return FQualityShadows::bOn; }, [](bool bOn) { FQualityShadows::Set(bOn); }).Starts(0).EveryCar();

		P.Choice(TEXT("Kept shadows: method"), "LightShadowMethod",
			[] { return TArray<FString>{ TEXT("Auto (in turns)"), TEXT("In turns (split dynamic)"), TEXT("In turns (combined, water-safe)"), TEXT("Keep static (CSMCaching)"), TEXT("Plain cascades") }; },
			[] { return static_cast<int32>(FSunShadows::Method); },
			[](int32 ChoiceIdx) { FSunShadows::SetMethod(static_cast<EKeptShadowMethod>(FMath::Clamp(ChoiceIdx, 0, 4))); }).Starts(0).EveryCar();

		P.Number(TEXT("Kept shadows: far redraw interval (0=auto)"), TEXT("pics"), "LightShadowEvery", 1, 0, 8, 0,
			[] { return double(FSunShadows::ReuseIntervalOverride); },
			[](double Val) { FSunShadows::ReuseIntervalOverride = FMath::RoundToInt(Val); FSunShadows::RefreshAllWorlds(true); }).Starts(0).EveryCar();

		P.Choice(TEXT("Kept shadows: moving shadows fresh up to"), "LightShadowFresh",
			[] { return TArray<FString>{ TEXT("Auto per map"), TEXT("Cascade 0 (~18 m)"), TEXT("Cascades 0-1 (~55 m)"), TEXT("Cascades 0-2 (~135 m)"), TEXT("Everywhere") }; },
			[] { return Place(FreshMasks, FSunShadows::FreshMaskOverride, 0); },
			[](int32 ChoiceIdx) { FSunShadows::FreshMaskOverride = FreshMasks[FMath::Clamp(ChoiceIdx, 0, 4)]; FSunShadows::RefreshAllWorlds(true); }).Starts(0).EveryCar();

		P.Choice(TEXT("Kept shadows: cascade size"), "LightShadowRes",
			[] { return TArray<FString>{ TEXT("1024"), TEXT("2048"), TEXT("3072"), TEXT("4096") }; },
			[] { return Place(CascadeSizes, FSunShadows::Resolution, 1); },
			[](int32 ChoiceIdx) { FSunShadows::SetResolution(CascadeSizes[FMath::Clamp(ChoiceIdx, 0, 3)]); }).Starts(1).EveryCar();

		P.Choice(TEXT("Kept shadows: thin things far away"), "LightShadowThin",
			[] { return TArray<FString>{ TEXT("As before"), TEXT("Finer"), TEXT("Finest (3072)") }; },
			[] { return FMath::Clamp(FSunShadows::FarDetail, 0, 2); },
			[](int32 ChoiceIdx) { FSunShadows::SetFarDetail(FMath::Clamp(ChoiceIdx, 0, 2)); }).Starts(0).EveryCar();

		P.Switch(TEXT("Kept shadows: far map shadow cascade"), "LightShadowFarCasc",
			[] { return FSunShadows::bUseFarCascade; },
			[](bool bOn) { FSunShadows::bUseFarCascade = bOn; FSunShadows::RefreshAllWorlds(true); }).Starts(1).EveryCar();

		P.Number(TEXT("Kept shadows: reach scale"), TEXT("%"), "LightShadowFar", 5, 50, 150, 0,
			[] { return double(FSunShadows::DistancePct); },
			[](double Val) { FSunShadows::DistancePct = float(Val); FSunShadows::RefreshAllWorlds(false); }).Starts(100).EveryCar();

		P.Number(TEXT("Kept shadows: bias scale"), TEXT("%"), "LightShadowBias", 10, 50, 200, 0,
			[] { return double(FSunShadows::BiasPct); },
			[](double Val) { FSunShadows::BiasPct = float(Val); FSunShadows::RefreshAllWorlds(false); }).Starts(100).EveryCar();

		P.Number(TEXT("Kept shadows: border blend (0=auto)"), TEXT("%"), "LightShadowBlend", 2, 0, 30, 0,
			[] { return double(FSunShadows::TransitionPct); },
			[](double Val) { FSunShadows::TransitionPct = float(Val); FSunShadows::RefreshAllWorlds(false); }).Starts(0).EveryCar();

		P.Number(TEXT("Kept shadows: contact shadow under wheels"), TEXT("cm"), "LightShadowContact", 5, 0, 35, 0,
			[] { return double(FSunShadows::ContactShadowCm); },
			[](double Val) { FSunShadows::ContactShadowCm = float(Val); FSunShadows::RefreshAllWorlds(false); }).Starts(0).EveryCar();

		P.Switch(TEXT("Kept shadows: scenery casts through hidden simple models"), "LightSceneryCasters",
			[] { return USceneryCasters::bOn; }, [](bool bOn) { USceneryCasters::bOn = bOn; }).Starts(0).EveryCar();
		P.Switch(TEXT("Kept shadows: the water tank casts through hidden simple models"), "LightOwnCasters",
			[] { return USceneryCasters::bOwnThings; }, [](bool bOn) { USceneryCasters::bOwnThings = bOn; }).Starts(1).EveryCar();
		P.Switch(TEXT("Weapons' soft shadows: drawn without light"), "LightFlatShadowPictures",
			[] { return FFlatPaint::IsOn(); }, [](bool bOn) { FFlatPaint::Set(bOn); }).Starts(0).EveryCar();

		P.Switch(TEXT("Long soft spots on the ground, no sun shadows"), "LightSoftSpots",
			[] { return USoftSpots::bOn; }, [](bool bOn) { USoftSpots::Set(bOn); }).Starts(0).EveryCar();
		P.Number(TEXT("Soft spots: how dark"), TEXT("%"), "LightSoftSpotsDark", 5, 10, 90, 0,
			[] { return double(USoftSpots::Dark) * 100.0; }, [](double V) { USoftSpots::Dark = float(V / 100.0); }).Starts(80).EveryCar();

		// Step 5 independent next-step shadow cuts (all OFF by default)
		P.Choice(TEXT("Shadows only for what's near"), "LightShadowNearOnly",
			[] { return TArray<FString>{ TEXT("Off (full map)"), TEXT("Near 180 m (3 cascades)"), TEXT("Close 110 m (2 cascades)") }; },
			[] { return static_cast<int32>(FSunShadows::NearOnlyMode); },
			[](int32 ChoiceIdx) { FSunShadows::SetNearOnly(static_cast<EShadowNearMode>(FMath::Clamp(ChoiceIdx, 0, 2))); }).Starts(0).EveryCar();

		P.Switch(TEXT("Simple invisible shadow shapes for big things"), "LightShadowBigProxies",
			[] { return FSunShadows::bBigProxies; },
			[](bool bOn) { FSunShadows::SetBigProxies(bOn); }).Starts(0).EveryCar();

		P.Switch(TEXT("Keep static map shadows frozen longer"), "LightShadowKeepMap",
			[] { return FSunShadows::bKeepMapFrozen; },
			[](bool bOn) { FSunShadows::SetKeepMapFrozen(bOn); }).Starts(0).EveryCar();

		P.Number(TEXT("Shadows of small things left out below"), TEXT("% of the screen"), "LightShadowSmall", 0.5, 0, 10, 1,
			[] { return FCString::Atod(*FSharedSettings::Own(TEXT("r.Shadow.RadiusThreshold"), TEXT("0.03"))) * 100.0; },
			[](double V) { FSharedSettings::SetOwn(TEXT("r.Shadow.RadiusThreshold"), FString::SanitizeFloat(V / 100.0)); FSunShadows::RefreshAllWorlds(false); }).EveryCar();
		P.Switch(TEXT("One simple mesh casts each kind of surfer's shadows"), "LightStandIns", [] { return ACrowd::bShadowStandIns; }, [](bool bOn) { SetStandIns(bOn); }).Starts(FPhoneHeat::On() ? 1 : 0).EveryCar();
		P.Choice(TEXT("One-mesh towers: shadow version"), "LightTowerShadow",
			[] { return TArray<FString>{ TEXT("Always their own (0)"), TEXT("At least LOD 1"), TEXT("At least LOD 2"), TEXT("At least LOD 3"), TEXT("At least LOD 4") }; },
			[] { return FMath::Clamp(FTowerShadows::Version, 0, 4); },
			[](int32 ChoiceIdx)
			{
				const int32 V = FMath::Clamp(ChoiceIdx, 0, 4);
				FTowerShadows::Version = V;
				if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("wb.TowerShadowVersion"))) Var->Set(V, ECVF_SetByCode);
			}).Starts(FPhoneHeat::On() ? 3 : 0).EveryCar();
		P.Number(TEXT("Newest kind: size of the shadow picture"), TEXT("%"), "LightShadowLookup", 5, 25, 100, 0,
			[] { return double(GetFloat(TEXT("r.Shadow.Virtual.ProjectionResolutionScale"), 1.f)) * 100.0; }, [](double V) { Set(TEXT("r.Shadow.Virtual.ProjectionResolutionScale"), float(V / 100.0)); }).EveryCar();
		P.Number(TEXT("Newest kind: softer and cheaper by"), TEXT("steps"), "LightShadowSoft", 0.5, -2, 2, 1,
			[] { return double(GetFloat(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"), 0.f)); },
			[](double V) { Set(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"), float(V)); Set(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving"), float(V)); }).EveryCar();
		P.Switch(TEXT("Newest kind: surfers and towers in far shadows"), "LightShadowCoarse",
			[] { return Get(TEXT("r.Shadow.Virtual.NonNanite.IncludeInCoarsePages"), 1) != 0; }, [](bool bOn) { Set(TEXT("r.Shadow.Virtual.NonNanite.IncludeInCoarsePages"), bOn); }).EveryCar();
		P.Choice(TEXT("Smooth edges"), "LightSmooth",
			[] { return TArray<FString>{ TEXT("TSR, the best"), TEXT("TAA, cheaper"), TEXT("FXAA, the cheapest"), TEXT("Off") }; },
			[] { return Place(Smoothers, Get(TEXT("r.AntiAliasingMethod"), 4), 0); }, [](int32 Index) { Set(TEXT("r.AntiAliasingMethod"), Smoothers[FMath::Clamp(Index, 0, 3)]); }).EveryCar();
		P.Switch(TEXT("TSR runs beside other work"), "LightSmoothBeside",
			[] { return Get(TEXT("r.TSR.AsyncCompute"), 2) >= 3; }, [](bool bOn) { Set(TEXT("r.TSR.AsyncCompute"), bOn ? 3 : 2); }).EveryCar();
		P.Switch(TEXT("Nanite for models that have it"), "LightNanite",
			[] { return Get(TEXT("r.Nanite"), 1) != 0; }, [](bool bOn) { Set(TEXT("r.Nanite"), bOn); }).EveryCar();
	});

#undef WB_CASCADES
#undef WB_IN_TURNS
}
