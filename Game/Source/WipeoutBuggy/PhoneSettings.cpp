#include "PhoneSettings.h"
#include "Fingers.h"
#include "PhoneHeat.h"
#include "TuneMenu.h"

#if !defined(WB_HARNESS)
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"
#endif

namespace PhoneSettingsLocal
{
	static void SetIntCVar(const TCHAR* Name, int32 Value)
	{
#if !defined(WB_HARNESS)
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			Var->Set(Value, ECVF_SetByCode);
		}
#else
		(void)Name;
		(void)Value;
#endif
	}

	static bool PhoneActive()
	{
		return FPhoneHeat::On() || Fingers::Has();
	}

#if !defined(WB_HARNESS)
	static void ApplyOnStart()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		const bool bNoAll = FParse::Param(Cmd, TEXT("NoPhoneSettings"));
#if PLATFORM_IOS
		if (bNoAll)
		{
			if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.GTSyncType")))
				Var->Set(1, ECVF_SetByCommandline);
			UE_LOG(LogTemp, Display, TEXT("PhoneSettings: disabled by -NoPhoneSettings (restored r.GTSyncType=1)"));
		}
#endif
		if (!PhoneActive()) return;
		if (bNoAll || FParse::Param(Cmd, TEXT("NoPhoneEyeAdaptation")))
		{
			FPhoneSettings::bNoEyeAdaptation = false;
			if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.EyeAdaptationQuality")))
				Var->Set(2, ECVF_SetByCommandline);
			UE_LOG(LogTemp, Display, TEXT("PhoneSettings: restored r.EyeAdaptationQuality=2"));
		}
		else
		{
			SetIntCVar(TEXT("r.EyeAdaptationQuality"), FPhoneSettings::WantedEyeAdaptation());
		}
		if (bNoAll || FParse::Param(Cmd, TEXT("NoPhoneLutSize")))
		{
			FPhoneSettings::bSmallLut = false;
			if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.LUT.Size")))
				Var->Set(32, ECVF_SetByCommandline);
			UE_LOG(LogTemp, Display, TEXT("PhoneSettings: restored r.LUT.Size=32"));
		}
		else
		{
			SetIntCVar(TEXT("r.LUT.Size"), FPhoneSettings::WantedLutSize());
		}
	}

	static struct FStart
	{
		FStart()
		{
			FCoreDelegates::OnPostEngineInit.AddStatic(&ApplyOnStart);
		}
	} Start;
#endif

	static FTunePageMaker Page(TEXT("Phone settings"), 14, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Skip auto-exposure on phone (EyeAdaptationQuality=0)"), "PhoneNoEyeAdapt",
			[] { return FPhoneSettings::bNoEyeAdaptation; },
			[](bool b) { FPhoneSettings::SetNoEyeAdaptation(b); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Compact 16x16x16 color LUT on phone (r.LUT.Size=16)"), "PhoneSmallLut",
			[] { return FPhoneSettings::bSmallLut; },
			[](bool b) { FPhoneSettings::SetSmallLut(b); })
			.Starts(1.0).EveryCar();
	}, [](UWorld*) { return PhoneActive(); });
}

void FPhoneSettings::SetNoEyeAdaptation(bool bOn)
{
	bNoEyeAdaptation = bOn;
	if (PhoneSettingsLocal::PhoneActive())
	{
		PhoneSettingsLocal::SetIntCVar(TEXT("r.EyeAdaptationQuality"), WantedEyeAdaptation());
	}
}

void FPhoneSettings::SetSmallLut(bool bOn)
{
	bSmallLut = bOn;
	if (PhoneSettingsLocal::PhoneActive())
	{
		PhoneSettingsLocal::SetIntCVar(TEXT("r.LUT.Size"), WantedLutSize());
	}
}

void FPhoneSettings::ApplyAll()
{
	if (!PhoneSettingsLocal::PhoneActive()) return;
	PhoneSettingsLocal::SetIntCVar(TEXT("r.EyeAdaptationQuality"), WantedEyeAdaptation());
	PhoneSettingsLocal::SetIntCVar(TEXT("r.LUT.Size"), WantedLutSize());
}
