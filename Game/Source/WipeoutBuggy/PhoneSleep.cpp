#include "PhoneSleep.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "PhoneCores.h"
#include "TuneMenu.h"
#include "UObject/UObjectGlobals.h"

namespace PhoneSleepLocal
{
	static bool ReadDefault()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoPhoneSleep"))) return false;
		int32 Val = -1;
		if (FParse::Value(Cmd, TEXT("PhoneSleep="), Val)) return Val > 0;
		if (FParse::Param(Cmd, TEXT("PhoneSleep"))) return true;
		bool bIni = false;
		if (GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("PhoneSleep"), bIni, GGameIni)) return bIni;
#if PLATFORM_IOS
		return true;
#else
		return false;
#endif
	}

	/** Reset cached default on map load so command-line changes in tests/harness always take effect. */
	static struct FPreLoadHook
	{
		FPreLoadHook()
		{
			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FPhoneSleep::Refresh(); });
		}
	} PreLoadHookInstance;

	/** F1: live switches and rhythms for phone CPU sleep and frugal-core scheduling. */
	static FTunePageMaker Page(TEXT("Phone sleep"), 54, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Action(TEXT("Frugal cores right now"), [] {}, [] { return FPhoneCores::Summary(); }).OnlyShown();
		P.Switch(TEXT("Phone sleep and frugal cores"), "PhoneSleepOn",
			[] { return FPhoneSleep::On(); },
			[](bool b) { FPhoneSleep::Mode = b ? 1 : 0; FPhoneSleep::Refresh(); if (b && FPhoneSleep::bFrugalCores) FPhoneCores::Apply(); else FPhoneCores::Restore(); })
			.Starts(FPhoneSleep::PlatformDefault() ? 1.0 : 0.0).EveryCar();
		P.Switch(TEXT("Frugal E-cores: workers & bg pool"), "PhoneSleepCoresWorkers",
			[] { return FPhoneCores::bWorkers; },
			[](bool b) { FPhoneCores::bWorkers = b; FPhoneCores::Apply(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Frugal E-cores: audio decoding on bg pool"), "PhoneSleepCoresSound",
			[] { return FPhoneCores::bSound; },
			[](bool b) { FPhoneCores::bSound = b; FPhoneCores::Apply(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Frugal E-cores: streaming & IO pool"), "PhoneSleepCoresStreaming",
			[] { return FPhoneCores::bStreaming; },
			[](bool b) { FPhoneCores::bStreaming = b; FPhoneCores::Apply(); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Frugal E-cores: normal priority while loading"), "PhoneSleepCoresLoadBoost",
			[] { return FPhoneCores::bLoadBoost; },
			[](bool b) { FPhoneCores::bLoadBoost = b; FPhoneCores::Apply(); })
			.Starts(1.0).EveryCar();
		P.Choice(TEXT("Background thread pool QoS (iPhone)"), "PhoneSleepBgQos",
			[] { return TArray<FString>{ TEXT("Utility (E-cores, audio-safe)"), TEXT("Background (strict E-cores)") }; },
			[] { return FPhoneCores::BgPoolQosMode; },
			[](int32 V) { FPhoneCores::BgPoolQosMode = V; if (FPhoneSleep::FrugalCores()) FPhoneCores::Apply(); })
			.Starts(0.0).EveryCar();
		P.Switch(TEXT("Audio thread on E-core Utility QoS (off = safer)"), "PhoneSleepAudioQos",
			[] { return FPhoneCores::bAudioThreadUtility; },
			[](bool b) { FPhoneCores::bAudioThreadUtility = b; if (FPhoneSleep::FrugalCores()) FPhoneCores::Apply(); })
			.Starts(0.0).EveryCar();
		P.Switch(TEXT("Idle systems sleep (towers, chests, nature, FX)"), "PhoneSleepIdle",
			[] { return FPhoneSleep::bSleepIdle; },
			[](bool b) { FPhoneSleep::bSleepIdle = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Slower unnoticed rhythms"), "PhoneSleepRhythms",
			[] { return FPhoneSleep::bSlowRhythms; },
			[](bool b) { FPhoneSleep::bSlowRhythms = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Silence world in menus, pause and building"), "PhoneSleepMenu",
			[] { return FPhoneSleep::bMenuSleep; },
			[](bool b) { FPhoneSleep::bMenuSleep = b; })
			.Starts(1.0).EveryCar();
		P.Number(TEXT("Tower target checks (staggered in turns)"), TEXT("Hz"), "PhoneSleepTowerHz", 5, 5, 60, 0,
			[] { return double(FPhoneSleep::TowerTargetHz); },
			[](double V) { FPhoneSleep::TowerTargetHz = float(V); })
			.Starts(10.0).EveryCar();
		P.Number(TEXT("Sound loop & music decisions"), TEXT("Hz"), "PhoneSleepSoundHz", 5, 5, 60, 0,
			[] { return double(FPhoneSleep::SoundHz); },
			[](double V) { FPhoneSleep::SoundHz = float(V); })
			.Starts(20.0).EveryCar();
		P.Number(TEXT("Distances, arrows & camera occlusion"), TEXT("Hz"), "PhoneSleepArrowHz", 5, 5, 60, 0,
			[] { return double(FPhoneSleep::ArrowHz); },
			[](double V) { FPhoneSleep::ArrowHz = float(V); })
			.Starts(10.0).EveryCar();
		P.Number(TEXT("Weather & sun shadow checks"), TEXT("Hz"), "PhoneSleepLightHz", 1, 1, 30, 0,
			[] { return double(FPhoneSleep::WeatherLightHz); },
			[](double V) { FPhoneSleep::WeatherLightHz = float(V); })
			.Starts(5.0).EveryCar();
	}, [](UWorld*) { return FPhoneSleep::PlatformDefault() || Fingers::Has() || FPhoneSleep::Mode > 0; });
}

bool FPhoneSleep::PlatformDefault()
{
	return PhoneSleepLocal::ReadDefault();
}

void FPhoneSleep::Refresh()
{
	bActive = Mode >= 0 ? (Mode > 0) : PhoneSleepLocal::ReadDefault();
	bReady = true;
}

bool FPhoneSleep::IsWorldCovered(const UWorld* World)
{
	if (!MenuSleep() || !World) return false;
#if !defined(WB_HARNESS)
	if (const UGameViewportClient* View = World->GetGameViewport(); View && View->bDisableWorldRendering) return true;
#endif
	return false;
}

bool FPhoneSleep::IsWorldQuiet(const UWorld* World)
{
	if (!MenuSleep() || !World) return false;
	if (IsWorldCovered(World) || World->IsPaused()) return true;
	return false;
}
