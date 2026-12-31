#include "PhoneCpu.h"
#include "Fingers.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "TuneMenu.h"
#include "UObject/UObjectGlobals.h"

namespace PhoneCpuLocal
{
	static bool ReadDefault()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoLightCpu"))) return false;
		int32 Val = -1;
		if (FParse::Value(Cmd, TEXT("LightCpu="), Val)) return Val > 0;
		if (FParse::Param(Cmd, TEXT("LightCpu"))) return true;
#if PLATFORM_IOS
		return true;
#else
		bool bIni = false;
		if (GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("LightCpu"), bIni, GGameIni)) return bIni;
		return false;
#endif
	}

	/** Reset cached default on map load so command-line changes in tests/harness always take effect. */
	static struct FPreLoadHook
	{
		FPreLoadHook()
		{
			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FPhoneCpu::Refresh(); });
		}
	} PreLoadHookInstance;

	/** F1: live switches for the phone's lighter CPU paths. Only shown on a phone, with -faketouches, or with -LightCpu. */
	static FTunePageMaker Page(TEXT("Phone CPU"), 53, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Lighter CPU for phones"), "PhoneCpuOn",
			[] { return FPhoneCpu::On(); },
			[](bool b) { FPhoneCpu::Mode = b ? 1 : 0; FPhoneCpu::Refresh(); })
			.Starts(FPhoneCpu::PlatformDefault() ? 1.0 : 0.0).EveryCar();
		P.Switch(TEXT("Keep physics tree quiet"), "PhoneCpuPhysics",
			[] { return FPhoneCpu::bPhysics; },
			[](bool b) { FPhoneCpu::bPhysics = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Update far instances less often"), "PhoneCpuInstances",
			[] { return FPhoneCpu::bInstances; },
			[](bool b) { FPhoneCpu::bInstances = b; })
			.Starts(1.0).EveryCar();
	}, [](UWorld*) { return FPhoneCpu::PlatformDefault() || Fingers::Has() || FPhoneCpu::Mode > 0; });
}

bool FPhoneCpu::PlatformDefault()
{
	return PhoneCpuLocal::ReadDefault();
}

void FPhoneCpu::Refresh()
{
	bActive = Mode >= 0 ? (Mode > 0) : PhoneCpuLocal::ReadDefault();
	bReady = true;
}
