// F1 page, SpeedSwitches, and startup flags for the single-pass mobile spatial upscaler (Plugins/WildPicture/SharpUpscale.cpp).
// Drives r.Sharp.Method and r.Sharp.Strength via console variables (no link dependency on WildPicture),
// and zeroes r.Tonemapper.Sharpen via FSharedSettings whenever active so nothing is sharpened twice.
#include "SharpUpscalePage.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "TuneMenu.h"

namespace SharpUpscalePage
{
	static int32 MethodNow = 0;
	static float StrengthNow = 0.45f;

	static void Sync()
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Sharp.Method")))
		{
			Var->Set(MethodNow, ECVF_SetByCode);
		}
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Sharp.Strength")))
		{
			Var->Set(StrengthNow, ECVF_SetByCode);
		}
		// Avoid double-sharpening alongside IOSDeviceProfiles.ini's r.Tonemapper.Sharpen=0.4.
		if (MethodNow > 0)
		{
			FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.Tonemapper.Sharpen"), TEXT("0"));
		}
		else
		{
			FSharedSettings::Drop(FSharedSettings::EOwner::Phone, TEXT("r.Tonemapper.Sharpen"));
		}
	}

	static void SetMethod(int32 To)
	{
		MethodNow = FMath::Clamp(To, 0, 2);
		Sync();
	}

	static void SetStrength(float To)
	{
		StrengthNow = FMath::Clamp(To, 0.f, 1.f);
		Sync();
	}

	static void AddSwitch(FName Key, const TCHAR* Title, TArray<FSpeedSwitch::FChoice> Choices, TFunction<void(float)> ApplyFn)
	{
		for (const FSpeedSwitch& Existing : FSpeedSwitches::All())
		{
			if (Existing.Key == Key) return;
		}
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = Key;
		Sw.Category = TEXT("SharpUpscale");
		Sw.Title = Title;
		Sw.Choices = MoveTemp(Choices);
		Sw.Apply = MoveTemp(ApplyFn);
	}

	static void Start()
	{
		AddSwitch("SharpUpscale", TEXT("Cleverer enlarging: method (replaces r.Upscale)"),
			{ { TEXT("Today's"), 0.f }, { TEXT("SGSR 1 (Snapdragon)"), 1.f }, { TEXT("FSR 1 (EASU + RCAS)"), 2.f } },
			[](float V) { SetMethod(FMath::RoundToInt(V)); });
		AddSwitch("SharpStrength", TEXT("Cleverer enlarging: sharpening strength"),
			{ { TEXT("As set (45%)"), -1.f }, { TEXT("Off (0%)"), 0.f }, { TEXT("Mild (25%)"), 0.25f }, { TEXT("Medium (45%)"), 0.45f }, { TEXT("Strong (70%)"), 0.70f } },
			[](float V) { if (V >= 0.f) SetStrength(V); });

		float GivenStrength = -1.f;
		if (FParse::Value(FCommandLine::Get(), TEXT("SharpStrength="), GivenStrength))
		{
			SetStrength(GivenStrength);
		}
		FString Arg;
		if (FParse::Value(FCommandLine::Get(), TEXT("SharpUpscale="), Arg))
		{
			Arg = Arg.TrimStartAndEnd();
			if (Arg.Equals(TEXT("SGSR"), ESearchCase::IgnoreCase) || Arg.Equals(TEXT("GSR"), ESearchCase::IgnoreCase) || Arg == TEXT("1")) SetMethod(1);
			else if (Arg.Equals(TEXT("FSR"), ESearchCase::IgnoreCase) || Arg == TEXT("2")) SetMethod(2);
			else if (Arg.Equals(TEXT("Off"), ESearchCase::IgnoreCase) || Arg == TEXT("0")) SetMethod(0);
		}
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start);
	});

	static FTunePageMaker Page(TEXT("Sharp enlarging"), 14, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Choice(TEXT("Enlarging method (replaces Unreal's upscale)"), "SharpMethod",
			[] { return TArray<FString>{ TEXT("Today's (Unreal)"), TEXT("SGSR 1 (Snapdragon)"), TEXT("FSR 1 (EASU + RCAS)") }; },
			[] { return MethodNow; },
			[](int32 I) { SetMethod(I); }).Starts(0).EveryCar();
		P.Number(TEXT("Enlarging sharpening strength"), TEXT("%"), "SharpStrength", 5, 0, 100, 0,
			[] { return double(StrengthNow) * 100.0; },
			[](double V) { SetStrength(float(V / 100.0)); }).Starts(45).EveryCar();
	});
}

int32 FSharpUpscale::Method() { return SharpUpscalePage::MethodNow; }
void FSharpUpscale::SetMethod(int32 To) { SharpUpscalePage::SetMethod(To); }
float FSharpUpscale::Strength() { return SharpUpscalePage::StrengthNow; }
void FSharpUpscale::SetStrength(float To) { SharpUpscalePage::SetStrength(To); }
