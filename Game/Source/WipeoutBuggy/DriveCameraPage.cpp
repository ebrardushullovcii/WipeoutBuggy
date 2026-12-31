// F1: the cameras for driving in a round. See DriveCamera.h.
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "DriveCamera.h"
#include "GameSettings.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "RoadTrip.h"
#include "RaceController.h"
#include "RaceScreens.h"
#include "RoundController.h"
#include "SpeedSwitches.h"
#include "TunePanel.h"

namespace
{
	/** The settings have these too, and keep them. So the lines have no key of their own, or the two files would argue. */
	int32 Setting(const TCHAR* Key) { return FGameSettings::Get().Num(Key); }
	void Setting(const TCHAR* Key, int32 To, const UTunePanel& Panel) { FGameSettings::Get().Set(Key, To, Panel.World()); }
	/** How the game comes, as in GameSettings.cpp. Written again, because this page is built before the tables are read, and asking the settings then would write
	 *  their names first: "Boost" on a card would show as "boost", see NameSpelling.h. */
	constexpr double ComesCamera = 1, ComesMouse = 40, ComesStick = 100;

	/** A number of the crowd camera that is a share. */
	void Share(FTunePage& P, const TCHAR* Text, FName Key, float& Is, double Step, double Most, double Usual)
	{
		P.Number(Text, TEXT("%"), Key, Step, 0, Most, 0, [&Is] { return Is * 100.0; }, [&Is](double V) { Is = float(V / 100.0); }).Starts(Usual);
	}
	void Plain(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Key, float& Is, double Step, double Least, double Most, int32 Digits, double Usual)
	{
		P.Number(Text, Unit, Key, Step, Least, Most, Digits, [&Is] { return double(Is); }, [&Is](double V) { Is = float(V); }).Starts(Usual);
	}
}

// What the farther camera costs: -SpeedTest=race_saltrush -SpeedCompare=CameraCloser, or with -SpeedOwnCamera in a round's scene. -SpeedOn=CameraCloser holds any other test there, like a drive test.
static FDelayedAutoRegisterHelper CameraSwitch(EDelayedRegisterRunPhase::ObjectSystemReady, []
{
	FCoreDelegates::GetOnPostEngineInit().AddLambda([]
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "CameraCloser"; Sw.Category = TEXT("Camera"); Sw.Title = TEXT("The driving camera closer: as in version 13, or as until 28 December");
		Sw.bOffFirst = true;
		Sw.bPrice = true; // only to compare, never saved. For good it's a ready-made view on the page Camera
		Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("10.4 m, version 13"), 1.f }, { TEXT("8.4 m, before"), 2.f } };
		Sw.Apply = [](float V)
		{
			const float Far = V > 1.5f ? 8.4f : V > 0.5f ? 10.4f : 0.f, High = V > 1.5f ? 4.7f : 5.8f;
			FDriveCamera::TestFar = Far > 0.f ? Far / UBuggyTuning::Plain().CamDistance : 1.f; FDriveCamera::TestHigh = Far > 0.f ? High / UBuggyTuning::Plain().CamHeight : 1.f;
		};
	});
});

static FTunePageMaker DriveCameras(TEXT("Look around"), 21, [](FTunePage& P, UTunePanel& Panel)
{
	using C = FDriveCamera;
	UTunePanel* Me = &Panel;
	const auto View = [Me]() -> const C* { const ABuggyPawn* Car = Me->Buggy(); return Car ? &Car->View : nullptr; };
	P.Choice(TEXT("Camera (C switches while driving)"), NAME_None, [] { TArray<FString> L; for (int32 i = 0; i < (int32)EDriveCamera::Count; ++i) L.Add(C::NameOf((EDriveCamera)i)); return L; },
		[] { return Setting(TEXT("cam")); }, [Me](int32 I) { Setting(TEXT("cam"), I, *Me); }).Starts(ComesCamera);
	P.Switch(TEXT("Look behind right now (while driving: hold X or the mouse wheel, X on the gamepad)"), NAME_None, [] { return C::bHoldBehind; }, [](bool b) { C::bHoldBehind = b; }).Starts(0);
	Plain(P, TEXT("Look behind: the camera sits above the car"), TEXT("m"), "BehindHigh", C::BehindHigh, 0.1, 1, 8, 1, 2.9);
	Plain(P, TEXT("Look behind: and behind its tail"), TEXT("m"), "BehindBack", C::BehindBack, 0.1, -3, 6, 1, 0.2);
	Plain(P, TEXT("Look behind: looks down by"), TEXT("°"), "BehindDown", C::BehindDown, 1, -10, 45, 0, 9);
	P.Action(TEXT("Look behind: the next race shows its hint again (Enter)"), [Me] { FGameSettings::Get().Tell(SRaceScreens::BehindHint, false); Me->Say(TEXT("It comes a few seconds into a race, with somebody close behind you"), 3.f); });

	P.Choice(TEXT("Free look: swings back"), NAME_None, [] { TArray<FString> L; if (const FSettingRow* R = FGameSettings::Get().Row("camback")) for (const auto& O : R->Options) L.Add(O.Value); return L; },
		[] { const FSettingRow* R = FGameSettings::Get().Row("camback"); return R ? R->Options.IndexOfByPredicate([](const auto& O) { return O.Key == Setting(TEXT("camback")); }) : 0; },
		[Me](int32 I) { const FSettingRow* R = FGameSettings::Get().Row("camback"); if (R && R->Options.IsValidIndex(I)) Setting(TEXT("camback"), R->Options[I].Key, *Me); }).Starts(2);
	P.Number(TEXT("Free look: speed of the mouse"), TEXT("%"), NAME_None, 20, 20, 300, 0, [] { return double(Setting(TEXT("camspeed"))); }, [Me](double V) { Setting(TEXT("camspeed"), FMath::RoundToInt32(V), *Me); }).Starts(ComesMouse);
	P.Number(TEXT("Free look: speed of the stick"), TEXT("%"), NAME_None, 20, 20, 300, 0, [] { return double(Setting(TEXT("camstick"))); }, [Me](double V) { Setting(TEXT("camstick"), FMath::RoundToInt32(V), *Me); }).Starts(ComesStick);
	P.Switch(TEXT("Free look: up looks down"), NAME_None, [] { return Setting(TEXT("camflip")) != 0; }, [Me](bool b) { Setting(TEXT("camflip"), b ? 1 : 0, *Me); }).Starts(0);
	Plain(P, TEXT("Free look: the stick pushed all the way, at 100%"), TEXT("°/s"), "LookStick", C::StickTurns, 10, 30, 400, 0, 170);
	P.Switch(TEXT("Free look: holds still while the car turns"), "LookStill", [] { return C::bHoldStill; }, [](bool b) { C::bHoldStill = b; }).Starts(1);
	Plain(P, TEXT("Free look: holds still when it looks this far to the side"), TEXT("°"), "LookStillFrom", C::StillFrom, 5, 0, 90, 0, 20);
	Plain(P, TEXT("Free look: a bumped mouse turns nothing below"), TEXT("°"), "LookBump", C::Bump, 0.5, 0, 15, 1, 3);
	P.Switch(TEXT("Free look: goes higher where a wall takes the room"), "LookOverWalls", [] { return C::bOverWalls; }, [](bool b) { C::bOverWalls = b; }).Starts(1);
	Plain(P, TEXT("Free look: how softly it swings back"), TEXT("s"), "LookBackSoft", C::BackSoft, 0.05, 0.05, 2, 2, 0.45);

	P.Number(TEXT("In a thick crowd: surfers right around the car"), TEXT(""), NAME_None, 1, 0, 500, 0, [View] { const C* V = View(); return V ? double(V->AroundCar()) : 0.0; }, [](double) {}).OnlyShown();
	P.Number(TEXT("In a thick crowd: the camera has lifted by"), TEXT("%"), NAME_None, 1, 0, 100, 0, [View] { const C* V = View(); return V ? double(V->LiftedForCrowd()) * 100.0 : 0.0; }, [](double) {}).OnlyShown();
	Plain(P, TEXT("In a thick crowd: counts surfers within"), TEXT("m"), "ThickCamWithin", C::ThickWithin, 1, 4, 40, 0, 14);
	Plain(P, TEXT("In a thick crowd: starts to lift at"), TEXT("surfers"), "ThickCamFrom", C::ThickFrom, 1, 0, 100, 0, 12);
	Plain(P, TEXT("In a thick crowd: all the way at"), TEXT("surfers"), "ThickCamFull", C::ThickFull, 5, 5, 300, 0, 60);
	Share(P, TEXT("In a thick crowd: farther away"), "ThickCamFar", C::ThickFarther, 5, 150, 19);
	Share(P, TEXT("In a thick crowd: higher"), "ThickCamHigh", C::ThickHigher, 5, 300, 31);
	Plain(P, TEXT("In a thick crowd: how softly it moves"), TEXT("s"), "ThickCamSoft", C::ThickSoft, 0.1, 0.1, 5, 1, 1.2);

	P.Number(TEXT("Crowd (hold V): surfers it watches right now"), TEXT(""), NAME_None, 1, 0, 100, 0, [View] { const C* V = View(); return V ? double(V->Watched()) : 0.0; }, [](double) {}).OnlyShown();
	P.Number(TEXT("Crowd: turned by"), TEXT("°"), NAME_None, 1, -180, 180, 0, [View] { const C* V = View(); return V ? double(V->Turned()) : 0.0; }, [](double) {}).OnlyShown();
	Plain(P, TEXT("Crowd: looks for groups within"), TEXT("m"), "CrowdCamRange", C::Range, 5, 15, 150, 0, 65);
	Plain(P, TEXT("Crowd: smallest group"), TEXT("surfers"), "CrowdCamFewest", C::Fewest, 1, 1, 50, 0, 5);
	Plain(P, TEXT("Crowd: turns at most"), TEXT("°"), "CrowdCamMost", C::MostTurn, 5, 0, 180, 0, 180);
	Plain(P, TEXT("Crowd: how fast it may turn"), TEXT("°/s"), "CrowdCamSpeed", C::TurnSpeed, 10, 10, 400, 0, 100);
	Plain(P, TEXT("Crowd: faster while the key is held"), TEXT("×"), "CrowdCamGlance", C::Glance, 0.1, 0.5, 4, 1, 1.8);
	Plain(P, TEXT("Crowd: how softly it turns"), TEXT("s"), "CrowdCamSoft", C::Soft, 0.05, 0.05, 2, 2, 0.5);
	Share(P, TEXT("Crowd: the group sits this far out, 100 is the edge"), "CrowdCamEdge", C::Edge, 5, 90, 50);
	Share(P, TEXT("Crowd: farther away when turned"), "CrowdCamFar", C::Farther, 5, 150, 30);
	Share(P, TEXT("Crowd: higher when turned"), "CrowdCamHigh", C::Higher, 5, 300, 60);
	Plain(P, TEXT("Crowd: wider when turned"), TEXT("°"), "CrowdCamWide", C::Wider, 1, 0, 30, 0, 6);
	Plain(P, TEXT("Crowd: road ahead that stays in the picture"), TEXT("s"), "CrowdCamRoad", C::RoadSeconds, 0.05, 0, 1.5, 2, 0.45);
	Plain(P, TEXT("Crowd: stays with a group for at least"), TEXT("s"), "CrowdCamStays", C::Stays, 0.5, 0, 15, 1, 3);
	Share(P, TEXT("Crowd: leaves it for one that's bigger by"), "CrowdCamBigger", C::Bigger, 10, 400, 60);
}, [](UWorld* W) { const APlayerController* Who = W ? W->GetFirstPlayerController() : nullptr; return Cast<ARoundController>(Who) || Cast<ARaceController>(Who) || Cast<ATripController>(Who); });
