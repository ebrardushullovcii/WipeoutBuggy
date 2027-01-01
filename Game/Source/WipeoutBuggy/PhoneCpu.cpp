#include "PhoneCpu.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "RoundGame.h"
#include "TowerArt.h"
#include "TuneMenu.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectIterator.h"

namespace PhoneCpuLocal
{
	static bool ReadDefault()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoLightCpu"))) return false;
		int32 Val = -1;
		if (FParse::Value(Cmd, TEXT("LightCpu="), Val)) return Val > 0;
		if (FParse::Param(Cmd, TEXT("LightCpu"))) return true;
		bool bIni = false;
		if (GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("LightCpu"), bIni, GGameIni)) return bIni;
		return false;
	}

	/** Reset cached default on map load so command-line changes in tests/harness always take effect. */
	static struct FPreLoadHook
	{
		FPreLoadHook()
		{
			FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FPhoneCpu::Refresh(); });
		}
	} PreLoadHookInstance;

	static void RebuildTowerPools()
	{
		for (TObjectIterator<ARoundGame> It; It; ++It)
		{
			if (!It->HasAnyFlags(RF_ClassDefaultObject) && !It->IsActorBeingDestroyed() && It->GetWorld() && It->GetWorld()->IsGameWorld())
			{
				if (FTowerArt* Art = It->TowerVisualsOrNull()) Art->RebuildPools();
			}
		}
	}

	/** F1: live switches for the phone's lighter CPU paths. Only shown on a phone, with -faketouches, or with -LightCpu. */
	static FTunePageMaker Page(TEXT("Phone CPU"), 53, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Lighter CPU for phones"), "PhoneCpuOn",
			[] { return FPhoneCpu::On(); },
			[](bool b) { FPhoneCpu::Mode = b ? 1 : 0; FPhoneCpu::Refresh(); RebuildTowerPools(); })
			.Starts(FPhoneCpu::PlatformDefault() ? 1.0 : 0.0).EveryCar();
		P.Switch(TEXT("Keep physics tree quiet"), "PhoneCpuPhysics",
			[] { return FPhoneCpu::bPhysics; },
			[](bool b) { FPhoneCpu::bPhysics = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Update far instances less often"), "PhoneCpuInstances",
			[] { return FPhoneCpu::bInstances; },
			[](bool b) { FPhoneCpu::bInstances = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Skip unused motion vectors under FXAA"), "PhoneCpuPrevTf",
			[] { return FPhoneCpu::bSkipPrevTransforms; },
			[](bool b) { FPhoneCpu::bSkipPrevTransforms = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Share tower groups across the map"), "PhoneCpuTowerCells",
			[] { return FPhoneCpu::bShareTowerCells; },
			[](bool b) { FPhoneCpu::bShareTowerCells = b; RebuildTowerPools(); })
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

bool FPhoneCpu::SkipPrevTransforms()
{
	if (!On() || !bSkipPrevTransforms) return false;
#if defined(WB_HARNESS)
	return true;
#else
	static IConsoleVariable* MobileAA = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Mobile.AntiAliasing"));
	static IConsoleVariable* MotionBlur = IConsoleManager::Get().FindConsoleVariable(TEXT("r.MotionBlurQuality"));
	const int32 AA = MobileAA ? MobileAA->GetInt() : 1;
	const int32 MB = MotionBlur ? MotionBlur->GetInt() : 0;
	return AA != 2 && MB <= 0;
#endif
}

bool FPhoneCpu::ShareTowerCells()
{
	if (!On() || !bShareTowerCells) return false;
#if defined(WB_HARNESS)
	return true;
#else
	static IConsoleVariable* Vsm = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Enable"));
	return !Vsm || Vsm->GetInt() == 0;
#endif
}

bool FPhoneCpu::SkipVsmWork()
{
	if (!On() || !bInstances) return false;
#if defined(WB_HARNESS)
	return true;
#else
	static IConsoleVariable* Vsm = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Enable"));
	return !Vsm || Vsm->GetInt() == 0;
#endif
}
