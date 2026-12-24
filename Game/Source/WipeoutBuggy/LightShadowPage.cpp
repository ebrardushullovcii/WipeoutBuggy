// Cheaper light and shadows: the F1 page "Light & shadows", and its switches for -SpeedCompare=.
// Everything is in this one file. It adds its switches to FSpeedSwitches by itself once the engine is up.
//
//   -SpeedTest=crowd_700 -SpeedCompare=LightShadows              all switches below, one after the other
//   -SpeedTest=crowd_700 -SpeedCompare=ShadowTurns+SmoothBeside  only these
//   -SpeedTest=crowd_700 -SpeedCompare=Try "-SpeedTry=NoBloom:r.BloomQuality=0;Tiny:r.ScreenPercentage=50|r.BloomQuality=0"
//                                                                any console settings, without a new build
#include "Crowd.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "SpeedSwitches.h"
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
			FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
			Sw.Key = "ShadowStandIns"; Sw.Category = Cat; Sw.Title = TEXT("One simple mesh casts the shadows of a kind of surfer");
			Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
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

	enum { Newest, Cascades, InTurns, Kept };

	static int32 Kind()
	{
		if (Get(TEXT("r.Shadow.Virtual.Enable"), 1)) return Newest;
		if (Get(TEXT("r.Shadow.CSMShadowDepthReuse"), 0)) return InTurns;
		return Get(TEXT("r.Shadow.CSMCaching"), 0) ? Kept : Cascades;
	}

	static void SetKind(int32 New)
	{
		Set(TEXT("r.Shadow.CSMShadowDepthReuse"), New == InTurns);
		Set(TEXT("r.Shadow.CSMShadowDepthReuse.SeparateDynamic"), New == InTurns);
		Set(TEXT("r.Shadow.CSMCaching"), New == Kept);
		if (New == InTurns)
		{
			if (Get(TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), 1) < 2) Set(TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), 3);
			if (!Get(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), 0)) Set(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), 3);
		}
		Set(TEXT("r.Shadow.Virtual.Enable"), New == Newest);
	}

	static constexpr int32 Smoothers[] = { 4, 2, 1, 0 };
	static constexpr int32 FreshMasks[] = { 1, 3, 7, -1 };

	template <int32 Num> static int32 Place(const int32 (&List)[Num], int32 Val, int32 Fallback)
	{
		for (int32 Index = 0; Index < Num; ++Index) if (List[Index] == Val) return Index;
		return Fallback;
	}

	static FTunePageMaker Page(TEXT("Light & shadows"), 51, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Choice(TEXT("Sun shadows"), "LightShadowKind",
			[] { return TArray<FString>{ TEXT("Newest kind"), TEXT("Cascades"), TEXT("Cascades, far ones in turns"), TEXT("Cascades, still things kept") }; },
			[] { return Kind(); }, [](int32 Index) { SetKind(Index); }).EveryCar();
		P.Number(TEXT("In turns: far shadows every"), TEXT("pictures"), "LightShadowEvery", 1, 1, 8, 0,
			[] { return double(Get(TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), 1)); }, [](double V) { Set(TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), float(V)); }).EveryCar();
		P.Choice(TEXT("In turns: moving shadows stay fresh up to"), "LightShadowFresh",
			[] { return TArray<FString>{ TEXT("about 10 m"), TEXT("about 40 m"), TEXT("about 130 m"), TEXT("everywhere") }; },
			[] { return Place(FreshMasks, Get(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), 3), 1); },
			[](int32 Index) { Set(TEXT("r.Shadow.CSMShadowDepthReuse.DynamicCascadeMask"), FreshMasks[FMath::Clamp(Index, 0, 3)]); }).EveryCar();
		P.Number(TEXT("How far shadows reach"), TEXT("%"), "LightShadowFar", 5, 10, 100, 0,
			[] { return double(GetFloat(TEXT("r.Shadow.DistanceScale"), 1.f)) * 100.0; }, [](double V) { Set(TEXT("r.Shadow.DistanceScale"), float(V / 100.0)); }).EveryCar();
		P.Number(TEXT("Shadows of small things left out below"), TEXT("% of the screen"), "LightShadowSmall", 0.5, 0, 10, 1,
			[] { return double(GetFloat(TEXT("r.Shadow.RadiusThreshold"), 0.01f)) * 100.0; }, [](double V) { Set(TEXT("r.Shadow.RadiusThreshold"), float(V / 100.0)); }).EveryCar();
		P.Switch(TEXT("One simple mesh casts each kind of surfer's shadows"), "LightStandIns", [] { return ACrowd::bShadowStandIns; }, [](bool bOn) { SetStandIns(bOn); }).EveryCar();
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
