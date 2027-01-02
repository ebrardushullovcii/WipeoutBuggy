#include "QualityShadows.h"
#include "PhoneSleep.h"
#include "Containers/Ticker.h"
#include "FastMode.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"

namespace QualityShadowsLocal
{
	/** Low is 0 and Medium is 1. They're the levels with r.Shadow.Virtual.Enable=0 in DefaultScalability.ini. */
	constexpr int32 LastCheap = 1;
	static bool bWanted = false;

	// The quality can change in the settings, in F1, by a speed switch or in the console. Looking once per picture catches all of them. It can't be done
	// from the setting's own change event, because FSharedSettings may be the one that is changing it.
	static bool Look(float Dt)
	{
		if (FPhoneSleep::SleepIdle())
		{
			static float Wait = 0.f;
			if ((Wait += Dt) < 1.f) return true;
			Wait = 0.f;
		}
		FQualityShadows::Refresh();
		return true;
	}

	static void Start()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "LowCascades"; Sw.Category = TEXT("SunShadows"); Sw.Title = TEXT("Low and Medium without look 1: cheaper cascaded shadows");
		Sw.Choices = { { TEXT("Off (as before)"), 0.f }, { TEXT("On"), 1.f } };
		Sw.Apply = [](float Val) { FQualityShadows::Set(Val > 0.5f); };
		// Nobody has compared the pictures yet, so -SpeedOff=all and -SpeedCompare=switches leave it alone.
		Sw.bOptimization = false; Sw.bPrice = false; Sw.bInCostMap = false;
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Look));
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}

void FQualityShadows::Set(bool bNow)
{
	bOn = bNow;
	Refresh();
}

void FQualityShadows::Refresh()
{
	using namespace QualityShadowsLocal;
	bool bWant = false;
	if (bOn && !FFastMode::IsEnabled())
	{
		static const IConsoleVariable* Quality = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.ShadowQuality"));
		bWant = Quality && Quality->GetInt() <= LastCheap;
	}
	if (bWant == bWanted) return;
	bWanted = bWant;
	if (bWant) FSharedSettings::Want(FSharedSettings::EOwner::Quality, TEXT("r.Shadow.Virtual.Enable"), TEXT("0"));
	else FSharedSettings::Drop(FSharedSettings::EOwner::Quality, TEXT("r.Shadow.Virtual.Enable"));
	UE_LOG(LogTemp, Display, TEXT("QualityShadows: %s"), bWant ? TEXT("cascaded shadows for this quality") : TEXT("the usual shadows again"));
}
