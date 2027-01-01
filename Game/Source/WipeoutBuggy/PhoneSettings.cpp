#include "CoreMinimal.h"

/**
 * Allows the Mac measurement harness to revert the iOS RHI sync CVar override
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
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.GTSyncType")))
			Var->Set(1, ECVF_SetByCommandline);
		UE_LOG(LogTemp, Display, TEXT("PhoneSettings: disabled by -NoPhoneSettings (restored r.GTSyncType=1)"));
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
