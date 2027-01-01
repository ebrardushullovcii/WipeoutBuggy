// The "Wild picture" page of the F1 menu: every wild way to draw with less power, one line each, to switch while playing. Phones only, or a PC with -PhoneHeat.
// The work is done by Plugins/WildPicture. It only listens to console settings, so without it these lines do nothing.
#include "HAL/IConsoleManager.h"
#include "PhoneHeat.h"
#include "TuneMenu.h"

namespace WildPage
{
	static IConsoleVariable* Var(const TCHAR* Name) { return IConsoleManager::Get().FindConsoleVariable(Name); }
	static double Get(const TCHAR* Name) { const IConsoleVariable* V = Var(Name); return V ? V->GetFloat() : 0.0; }
	static void Set(const TCHAR* Name, double To) { if (IConsoleVariable* V = Var(Name)) V->Set(float(To), ECVF_SetByCode); }

	static FTunePageMaker Page(TEXT("Wild picture"), 13, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Draw every second picture, make up the ones in between"), "WildDouble", [] { return Get(TEXT("r.Wild.Double")) > 0; }, [](bool b) { Set(TEXT("r.Wild.Double"), b ? 1 : 0); });
		P.Number(TEXT("Sharpen the made up ones"), TEXT("%"), "WildDoubleSharp", 2, 0, 40, 0, [] { return Get(TEXT("r.Wild.DoubleSharp")) * 100.0; }, [](double V) { Set(TEXT("r.Wild.DoubleSharp"), V / 100.0); });
		P.Switch(TEXT("Surfers and weapons move along in them"), "WildDoubleMove", [] { return Get(TEXT("r.Wild.DoubleMove")) > 0; }, [](bool b) { Set(TEXT("r.Wild.DoubleMove"), b ? 1 : 0); });
		P.Switch(TEXT("Show in pink what nobody ever drew"), "WildDoubleHoles", [] { return Get(TEXT("r.Wild.DoubleHoles")) > 0; }, [](bool b) { Set(TEXT("r.Wild.DoubleHoles"), b ? 1 : 0); });
		P.Action(TEXT("Pictures so far"), [] {}, [] { return FString::Printf(TEXT("%.0f drawn, %.0f made up"), Get(TEXT("r.Wild.DoubleDrawn")), Get(TEXT("r.Wild.DoubleMade"))); }).OnlyShown();
		P.Switch(TEXT("Draw the world narrow and stretch it"), "WildSqueeze", [] { return Get(TEXT("r.Wild.Squeeze")) > 0; }, [](bool b) { Set(TEXT("r.Wild.Squeeze"), b ? 1 : 0); });
		P.Number(TEXT("Its width, compared with the screen"), TEXT("%"), "WildSqueezeWide", 2, 30, 100, 0, [] { return Get(TEXT("r.Wild.SqueezeWide")); }, [](double V) { Set(TEXT("r.Wild.SqueezeWide"), V); });
		P.Number(TEXT("Its height, compared with the screen"), TEXT("%"), "WildSqueezeHigh", 2, 30, 100, 0, [] { return Get(TEXT("r.Wild.SqueezeHigh")); }, [](double V) { Set(TEXT("r.Wild.SqueezeHigh"), V); });
	}, [](UWorld*) { return FPhoneHeat::On(); });
}
