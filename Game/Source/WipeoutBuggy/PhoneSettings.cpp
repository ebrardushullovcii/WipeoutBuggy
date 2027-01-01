#include "CoreMinimal.h"

/**
 * Allows the Mac measurement harness to revert the four iOS scalability/sync CVar overrides
 * added in Game/Config/IOS/IOSDeviceProfiles.ini from a single build by passing -NoPhoneSettings.
 *
 * Complete no-op on PC, Mac editor, and the headless harness.
 */
#if PLATFORM_IOS && !defined(WB_HARNESS)
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"

namespace PhoneSettingsLocal
{
	static void ApplyOverrideIfRequested()
	{
		if (!FParse::Param(FCommandLine::Get(), TEXT("NoPhoneSettings"))) return;
		auto SetInt = [](const TCHAR* Name, int32 Value)
		{
			if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name))
				Var->Set(Value, ECVF_SetByCommandline);
		};
		// Restore pre-phone-settings ios/app defaults (from DefaultScalability.ini / DefaultEngine.ini).
		SetInt(TEXT("r.LUT.Size"), 32);
		SetInt(TEXT("r.EyeAdaptationQuality"), 2);
		SetInt(TEXT("r.Water.SingleLayer.Reflection"), 2);
		SetInt(TEXT("r.GTSyncType"), 1);
		UE_LOG(LogTemp, Display, TEXT("PhoneSettings: disabled by -NoPhoneSettings (restored ios/app CVars)"));
	}

	static struct FStart
	{
		FStart()
		{
			FCoreDelegates::OnPostEngineInit.AddStatic(&ApplyOverrideIfRequested);
		}
	} Start;
}
#endif
