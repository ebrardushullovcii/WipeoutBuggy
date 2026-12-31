// Offscreen package regression. Only the setup is scripted. The actions go through the
// player controller and the usual hit targets, with repeats before the release.
#include "MenuTest.h"
#include "BuggyPawn.h"
#include "GameSettings.h"
#include "Items.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerActor.h"

void AMenuTest::FillControlCheck()
{
	const bool Legacy = Name == TEXT("control137");
	const bool Swapped = Legacy && FParse::Param(FCommandLine::Get(),TEXT("LegacyBoostF"));
	const FKey Boost = Swapped ? EKeys::F : EKeys::LeftShift;
	const auto Event = [this](FKey K, EInputEvent E, float Value)
	{
		Player->InputKey(FInputKeyEventArgs::CreateSimulated(K,E,Value,1));
	};
	const auto Tap = [Event](FKey K)
	{
		Event(K,IE_Pressed,1.f);
		Event(K,IE_Repeat,1.f);
		Event(K,IE_Repeat,1.f);
		Event(K,IE_Released,0.f);
	};
	const auto Drive = [this] { return !Menu->IsOpen() && !Round->IsBuilding() && Round->Car(); };
	const auto Idle = [this,Drive] { return Drive() && !Round->Car()->IsTouched() && !Round->Items()->IsHeld(); };
	const auto Hit = [this,Tap](FName Id)
	{
		SRoundScreens* UI = Player->Screens();
		UI->MouseMoved(UI->TestSpot(Id) * Player->ViewScale());
		Tap(EKeys::LeftMouseButton);
	};
	const auto Tier = [this](int32 A, int32 B)
	{
		const ATowerActor* T = Round->TowerAt(27);
		return Round->IsBuilding() && T && Round->AllTowers().Num() == 1 && T->Tier[0] == A && T->Tier[1] == B;
	};
	const auto Add = [this](const TCHAR* Step, float Wait, TFunction<void()> Do, TFunction<bool()> Check)
	{
		Stops.Add({ FString(Step), Wait, MoveTemp(Do), MoveTemp(Check), false });
	};
	Add(TEXT("layout"),1.2f,[this] { Menu->Open(EMenu::Title); Menu->OpenSettings(0); },[Legacy,Boost,Swapped]
	{
		const FGameSettings& S = FGameSettings::Get();
		int32 Shake = 100;
		if (Legacy && !FParse::Value(FCommandLine::Get(),TEXT("LegacyShake="),Shake)) return false;
		return S.Num("shake") == Shake && S.Uses(EAct::Go,EKeys::W) && S.Uses(EAct::Boost,Boost) &&
			S.Uses(EAct::Trick,Swapped ? EKeys::LeftShift : EKeys::F) && S.Uses(EAct::Build,EKeys::B) &&
			S.Uses(EAct::Menu,EKeys::Escape) && S.Uses(EAct::Menu,EKeys::Gamepad_Special_Right) &&
			S.Uses(EAct::Item1,EKeys::LeftMouseButton) && S.Uses(EAct::Item2,EKeys::RightMouseButton) &&
			S.Uses(EAct::RaceItem,EKeys::E) && S.Uses(EAct::RaceAgain,EKeys::BackSpace) &&
			S.Uses(EAct::RaceItem,EKeys::Gamepad_FaceButton_Top) && S.Uses(EAct::RaceAgain,EKeys::Gamepad_Special_Left);
	});
	Add(TEXT("one_keyboard_page"),.25f,[Tap] { Tap(EKeys::E); },[this] { return Menu->Tabs == 1; });
	Add(TEXT("one_pad_page"),.25f,[Tap] { Tap(EKeys::Gamepad_RightShoulder); },[this] { return Menu->Tabs == 2 && Player->UsingGamepad(); });
	Add(TEXT("one_mouse_change"),.3f,[this,Tap]
	{
		KillsWas = FGameSettings::Get().Num("sym");
		Menu->MouseMoved(Menu->Spots.MiddleOf("PadStyle") * Player->ViewScale() * Menu->Fit);
		Tap(EKeys::LeftMouseButton);
	},[this] { return FGameSettings::Get().Num("sym") == (KillsWas+1)%5 && !Player->UsingGamepad(); });
	Add(TEXT("round"),2.4f,[this]
	{
		AItemThrower::bReal = false;
		Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Easy";
		Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		Menu->StartRound();
	},Drive);
	Add(TEXT("keys_drive"),.32f,[Event,Boost]
	{
		Event(EKeys::W,IE_Pressed,1); Event(EKeys::A,IE_Pressed,1); Event(Boost,IE_Pressed,1);
	},[this,Drive]
	{
		if (!Drive()) return false;
		const auto I = Round->Car()->GetInput();
		return I.Throttle > .8f && I.Steer < -.8f && I.bBoost && !I.bDrift;
	});
	Add(TEXT("keys_release"),.28f,[Event,Boost]
	{
		Event(EKeys::W,IE_Released,0); Event(EKeys::A,IE_Released,0); Event(Boost,IE_Released,0);
	},Idle);
	Add(TEXT("pad_drive"),.32f,[this,Event]
	{
		Event(EKeys::Gamepad_FaceButton_Bottom,IE_Pressed,1);
		Always = [Event] { Event(EKeys::Gamepad_RightTriggerAxis,IE_Axis,.8f); Event(EKeys::Gamepad_LeftX,IE_Axis,.8f); };
	},[this,Drive]
	{
		if (!Drive()) return false;
		const auto I = Round->Car()->GetInput();
		return I.Throttle > .5f && I.Steer > .5f && I.bBoost && !I.bDrift && Player->UsingGamepad();
	});
	Add(TEXT("pad_release"),.28f,[this,Event]
	{
		// Always already sent the held sample on this tick. Unreal adds axis samples
		// within a frame, so send exactly one neutral sample on a separate frame.
		Always = nullptr;
		Then([Event]
		{
			Event(EKeys::Gamepad_FaceButton_Bottom,IE_Released,0);
			Event(EKeys::Gamepad_RightTriggerAxis,IE_Axis,0); Event(EKeys::Gamepad_LeftX,IE_Axis,0);
		});
	},[this,Idle]
	{
		if (Idle()) return true;
		if (const ABuggyPawn* Car = Round->Car())
		{
			const auto I = Car->GetInput();
			UE_LOG(LogTemp, Warning, TEXT("MENU: after release throttle %.2f, steer %.2f, boost %d, drift %d"), I.Throttle, I.Steer, int32(I.bBoost), int32(I.bDrift));
		}
		return false;
	});
	Add(TEXT("one_build"),1.4f,[this,Tap] { Round->Xp = 10000; Tap(EKeys::B); },[this] { return Round->IsBuilding() && !Menu->IsOpen(); });
	Add(TEXT("one_mouse_pick"),.4f,[Hit] { Hit("CardWaterCannon"); },[this] { return Player->Screens()->InHand() == "WaterCannon"; });
	Add(TEXT("one_placement"),.7f,[Hit] { Hit("Pad27"); },[Tier] { return Tier(0,0); });
	Add(TEXT("one_keyboard_upgrade"),.6f,[this,Tap]
	{
		if (auto* T = Round->TowerAt(27)) Player->Screens()->Select(T,0);
		Tap(EKeys::Q);
	},[Tier] { return Tier(1,0); });
	Add(TEXT("one_pad_upgrade"),.6f,[Tap] { Tap(EKeys::Gamepad_RightShoulder); },[Tier] { return Tier(1,1); });
	Add(TEXT("one_back"),.4f,[Tap] { Tap(EKeys::Gamepad_FaceButton_Right); },[this,Tier] { return Tier(1,1) && !Player->Screens()->IsBoardOpen(); });
	Add(TEXT("leave_build"),1.f,[Tap] { Tap(EKeys::Escape); },Drive);
	Add(TEXT("one_mouse_throw"),.3f,[this,Tap]
	{
		Round->Items()->Fill(); KillsWas = Round->Items()->Thrown; Tap(EKeys::LeftMouseButton);
	},[this] { return Round->Items()->Thrown == KillsWas+1 && !Round->Items()->IsHeld() && Round->Items()->Left(1) == 1; });
	Add(TEXT("one_pad_throw"),.3f,[Tap] { Tap(EKeys::Gamepad_RightShoulder); },[this] { return Round->Items()->Thrown == KillsWas+2 && !Round->Items()->IsHeld() && !Round->Car()->GetInput().bDrift; });
	Add(TEXT("one_keyboard_throw"),.3f,[this,Tap] { Round->Items()->Fill(); Tap(EKeys::Q); },[this] { return Round->Items()->Thrown == KillsWas+3 && !Round->Items()->IsHeld(); });
	Add(TEXT("one_pause"),.5f,[Tap] { Tap(EKeys::Gamepad_Special_Right); },[this] { return Menu->Current() == EMenu::Pause; });
	Add(TEXT("one_resume"),.6f,[Tap] { Tap(EKeys::Gamepad_FaceButton_Bottom); },[this,Drive] { return Drive() && !Round->Car()->GetInput().bBoost; });
}
