#include "LookOne.h"
#include "PhoneSleep.h"
#include "Containers/Ticker.h"
#include "FastMode.h"
#include "HAL/IConsoleManager.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "SunShadows.h"

namespace LookOneLocal
{
	using EOwner = FSharedSettings::EOwner;
	static FLookOne::EWay Chosen = FLookOne::EWay::AsItComes;
	/** The shadow quality it was last drawn for. */
	static int32 Level = 3;
	static bool bCounts = false, bCorners = false, bHidden = false;

	/** Does the game come with it? */
	static bool ComesWithIt()
	{
		static const bool bWith = [] { bool bOn = false; if (GConfig) GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("LookOne"), bOn, GGameIni); return bOn; }();
		return bWith;
	}

	/** Asked in every picture, so each one is looked up by name only once. The engine keeps both for as long as it runs. */
	static int32 Shadows()
	{
		static const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.ShadowQuality"));
		return Var ? Var->GetInt() : 0;
	}
	static int32 PostProcess()
	{
		static const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.PostProcessQuality"));
		return Var ? Var->GetInt() : 0;
	}

	static bool Wanted()
	{
		if (Chosen == FLookOne::EWay::Off || FFastMode::IsEnabled()) return false;
		return Chosen == FLookOne::EWay::Always || ComesWithIt();
	}

	/** One step only where there would be more. Low quality has none, and this must never add work. */
	static bool WantsCorners()
	{
		const TCHAR* const Steps = TEXT("r.AmbientOcclusionLevels");
		if (FSharedSettings::IsByHand(Steps) || PostProcess() < 1) return false;
		const int32 Own = FCString::Atoi(*FSharedSettings::Own(Steps, TEXT("2")));
		return bCorners || Own < 0 || Own > 1;
	}

	static void Hold(bool bOn, const TCHAR* Setting, const TCHAR* Value)
	{
		if (bOn) FSharedSettings::Want(EOwner::LookOne, Setting, Value);
		else FSharedSettings::Drop(EOwner::LookOne, Setting);
	}

	static void Start()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "LookOne"; Sw.Category = TEXT("SunShadows"); Sw.Title = TEXT("Look 1: nearly the same picture as before, faster");
		// Off is the second one, because -SpeedOff=LookOne and -SpeedCompare=LookOne take that.
		const TArray<FString> Names = FLookOne::Names();
		for (int32 i = 0; i < Names.Num(); ++i) Sw.Choices.Add({ Names[i], float(i) });
		Sw.Apply = [](float Val) { FLookOne::Set(FLookOne::EWay(FMath::Clamp(FMath::RoundToInt(Val), 0, 2))); };
		// It's how the game looks and the owner's choice, so -SpeedOff=all and -SpeedCompare=switches leave it alone.
		Sw.bOptimization = false; Sw.bPrice = false; Sw.bInCostMap = false;
		FLookOne::Refresh();
		FTSTicker::GetCoreTicker().AddTicker(TEXT("LookOne"), 0.f, [](float Dt)
		{
			if (FPhoneSleep::SleepIdle())
			{
				static float Wait = 0.f;
				if ((Wait += Dt) < 1.f) return true;
				Wait = 0.f;
			}
			FLookOne::Refresh();
			return true;
		});
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}

void FLookOne::Set(EWay New)
{
	LookOneLocal::Chosen = New;
	Refresh();
}

FLookOne::EWay FLookOne::Way() { return LookOneLocal::Chosen; }

TArray<FString> FLookOne::Names()
{
	return { LookOneLocal::ComesWithIt() ? TEXT("On (as the game comes)") : TEXT("Off (as the game comes)"), TEXT("Off"), TEXT("On") };
}

void FLookOne::Refresh()
{
	using namespace LookOneLocal;
	const bool bNow = Wanted();
	const bool bCornersNow = bNow && WantsCorners(), bHiddenNow = bNow && !FSharedSettings::IsByHand(TEXT("r.HZBOcclusion"));
	const int32 LevelNow = FMath::Clamp(Shadows(), 0, 3);
	if (bNow == bCounts && bCornersNow == bCorners && bHiddenNow == bHidden && LevelNow == Level) return;
	const FSharedSettings::FHold All;
	if (bCornersNow != bCorners) Hold(bCornersNow, TEXT("r.AmbientOcclusionLevels"), TEXT("1"));
	if (bHiddenNow != bHidden) Hold(bHiddenNow, TEXT("r.HZBOcclusion"), TEXT("1"));
	bCorners = bCornersNow; bHidden = bHiddenNow;
	if (LevelNow != Level || bNow != bCounts) FSunShadows::SetLookOne(bNow, LevelNow);
	Level = LevelNow;
	if (bNow == bCounts) return;
	bCounts = bNow;
	// The same as the switches NaniteShading and NaniteFeedback.
	Hold(bNow, TEXT("r.VRS.NaniteEmitGBuffer"), TEXT("1"));
	Hold(bNow, TEXT("r.Nanite.Streaming.GPURequestsBufferMinSize"), TEXT("4096"));
	UE_LOG(LogTemp, Display, TEXT("LookOne: %s"), bNow ? TEXT("on") : TEXT("off"));
}

FString FLookOne::Summary()
{
	using namespace LookOneLocal;
	if (!bCounts) return Chosen == EWay::Off ? TEXT("Off") : FFastMode::IsEnabled() ? TEXT("Off, Fast mode has its own") : TEXT("Off");
	return bCorners && bHidden ? TEXT("On") : TEXT("On, except for what you set yourself or the quality leaves out");
}
