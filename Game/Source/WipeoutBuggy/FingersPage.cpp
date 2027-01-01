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
	P.Number(TEXT("Touching counts this far around it"), TEXT("x"), "TouchCatch", .1, 1, 3, 1, [] { return T::StickCatch; }, [](double V) { T::StickCatch = V; });
	P.Number(TEXT("Gentle steering near the middle"), TEXT(""), "TouchCurve", .05, 1, 2.5, 2, [] { return T::SteerCurve; }, [](double V) { T::SteerCurve = V; });
	Share(TEXT("Middle of the stick that does nothing"), "TouchDead", T::Dead, 0, 30);
	P.Number(TEXT("Even gentler at full speed"), TEXT(""), "TouchCalm", .05, 0, 1.5, 2, [] { return T::CalmFast; }, [](double V) { T::CalmFast = V; });
	Share(TEXT("Helps to drive straight again"), "TouchStraight", T::Straightens, 0, 100);
	Share(TEXT("Helps against spinning"), "TouchSpin", T::SpinHelp, 0, 100);
	P.Action(TEXT("Show all hints again, one after the other"), [] { T::TellAgain(); });
	P.Number(TEXT("A tap on Back looks back for"), TEXT("s"), "TouchBack", .1, 0, 4, 1, [] { return T::BackSeconds; }, [](double V) { T::BackSeconds = V; });
	P.Action(TEXT("Feel all four vibrations"), [] { static int32 N = 0; Fingers::Buzz(Fingers::EBuzz(N++ % 4)); });
	Share(TEXT("Pull down this far to brake"), "TouchBrake", T::BrakeFrom, 20, 95);
	P.Number(TEXT("How fast dragging turns the view"), TEXT(""), "TouchLook", .2, .4, 8, 1, [] { return T::LookTurns; }, [](double V) { T::LookTurns = V; });
	P.Number(TEXT("A late push still flips with this much air left"), TEXT("s"), "TouchFlip", .05, .9, 2, 2, [] { return T::FlipLate; }, [](double V) { T::FlipLate = V; });
	P.Number(TEXT("The camera looks ahead"), TEXT("s"), "TouchAhead", .05, 0, 1, 2, [] { return T::AheadSeconds; }, [](double V) { T::AheadSeconds = V; });
	Share(TEXT("How far it looks into a turn"), "TouchAheadTurn", T::AheadTurn, 0, 200);
	P.Number(TEXT("Never farther than"), TEXT("m"), "TouchAheadMost", .5, 0, 15, 1, [] { return T::AheadMost; }, [](double V) { T::AheadMost = V; });
	Share(TEXT("Size of the buttons"), "TouchButtons", T::ButtonSize, 60, 140);
	Share(TEXT("How solid the buttons are"), "TouchSee", T::See, 20, 100);
	Share(TEXT("Size of the signs while driving"), "TouchSigns", T::SignSize, 50, 120);
	Share(TEXT("Size of the building view"), "TouchSheet", SRoundScreens::FingerSheet, 80, 125);
}, [](UWorld*) { return Fingers::Has(); });
