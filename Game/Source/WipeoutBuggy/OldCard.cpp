#include "OldCard.h"
#include "DynamicRHI.h"
#include "HAL/PlatformMisc.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/MessageDialog.h"
#include "Misc/Parse.h"
#include "RHI.h"
#include "RHIGlobals.h"

namespace OldCardLocal
{
	/** A new driver may solve it and a new card surely does, so either one asks again. */
	static FString ThisCard() { return GRHIAdapterName + TEXT(", ") + GRHIAdapterUserDriverVersion; }

	static const TCHAR* DriverPage()
	{
		return IsRHIDeviceNVIDIA() ? TEXT("nvidia.com/drivers") : IsRHIDeviceAMD() ? TEXT("amd.com/support") : IsRHIDeviceIntel() ? TEXT("intel.com/support") : nullptr;
	}
}

bool FOldCard::Ask()
{
	using namespace OldCardLocal;
	const FString Name = GRHIAdapterName.IsEmpty() ? FString(TEXT("unknown")) : GRHIAdapterName;
	const FString Driver = GRHIAdapterUserDriverVersion.IsEmpty() ? FString(TEXT("unknown")) : GRHIAdapterUserDriverVersion;
	const FString Where = DriverPage() ? FString::Printf(TEXT(" You get it at %s."), DriverPage()) : FString();
	const FString Text = FString::Printf(TEXT("Wipeout Buggy needs DirectX 12, and this graphics card or its driver can't do all of it.\n\n")
		TEXT("Graphics card: %s\nDriver: %s\n\n")
		TEXT("What often helps: install the newest driver, then start the game again.%s If this message comes back after that, the graphics card is too old for the game.\n\n")
		TEXT("Do you want to try it anyway, with DirectX 11? The game may look wrong, run slowly or stop."), *Name, *Driver, *Where);
	return FMessageDialog::Open(EAppMsgType::YesNo, EAppReturnType::Yes, FText::FromString(Text), FText::FromString(TEXT("Wipeout Buggy: the graphics card"))) == EAppReturnType::Yes;
}

void FOldCard::Check()
{
	using namespace OldCardLocal;
	if (GIsEditor || !FApp::CanEverRender() || FApp::IsUnattended()) return;
	const bool bAsked = FParse::Param(FCommandLine::Get(), TEXT("OldCard"));
#if PLATFORM_WINDOWS
	const bool bOld = GDynamicRHIFailedToInitializeAdvancedPlatform;
#else
	const bool bOld = false;
#endif
	if (!bOld && !bAsked) return;
	const TCHAR* const Section = TEXT("WipeoutBuggy.OldCard");
	const TCHAR* const Key = TEXT("TriesAnyway");
	FString Before;
	if (!bAsked && GConfig && GConfig->GetString(Section, Key, Before, GGameUserSettingsIni) && Before == ThisCard()) return;
	if (!Ask())
	{
		FPlatformMisc::RequestExit(true, TEXT("OldCard"));
		return;
	}
	if (bAsked || !GConfig) return;
	GConfig->SetString(Section, Key, *ThisCard(), GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}
