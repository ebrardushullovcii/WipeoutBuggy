#include "Fingers.h"
#include "RoundScreens.h"
#include "TouchControls.h"
#include "TuneMenu.h"

/** F1: how it feels to drive and build with fingers. Only where there is a touch screen, or with -faketouches. */
static FTunePageMaker FingersPage(TEXT("Fingers"), 11, [](FTunePage& P, UTunePanel&)
{

	P.Group = ETuneGroup::Driving;
	using T = STouchControls;
	const auto Share = [&P](const TCHAR* Text, FName Key, float& Value, double Low, double High)
	{
		P.Number(Text, TEXT("%"), Key, 5, Low, High, 0, [&Value] { return Value * 100.0; }, [&Value](double V) { Value = float(V / 100.0); });
	};
	P.Switch(TEXT("The car gives gas by itself"), "TouchGas", [] { return T::bAutoGas; }, [](bool b) { T::bAutoGas = b; });
	P.Number(TEXT("How far the stick goes"), TEXT(""), "TouchStick", 10, 50, 260, 0, [] { return T::StickReach; }, [](double V) { T::StickReach = V; });
	P.Number(TEXT("Gentle steering near the middle"), TEXT(""), "TouchCurve", .05, 1, 2.5, 2, [] { return T::SteerCurve; }, [](double V) { T::SteerCurve = V; });
	Share(TEXT("Pull down this far to brake"), "TouchBrake", T::BrakeFrom, 20, 95);
	P.Number(TEXT("How fast dragging turns the view"), TEXT(""), "TouchLook", .2, .4, 8, 1, [] { return T::LookTurns; }, [](double V) { T::LookTurns = V; });
	Share(TEXT("Size of the buttons"), "TouchButtons", T::ButtonSize, 60, 140);
	Share(TEXT("Size of the signs while driving"), "TouchSigns", T::SignSize, 50, 120);
	Share(TEXT("Size of the building view"), "TouchSheet", SRoundScreens::FingerSheet, 80, 125);
}, [](UWorld*) { return Fingers::Has(); });
