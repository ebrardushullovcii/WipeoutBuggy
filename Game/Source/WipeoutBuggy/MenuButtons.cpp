// -MenuTest=buttons followed by -MenuTest=buttonsload with the same disposable -ProfileDir.
#include "MenuTest.h"
#include "GameSettings.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"

void AMenuTest::FillButtons()
{
	FGameSettings& S = FGameSettings::Get();
	const auto Open = [this] { Menu->Open(EMenu::Title); Menu->OpenSettings(2); };
	const auto Here = [this] { return Menu->Current() == EMenu::Settings && Menu->Tabs == 2; };
	const auto Pick = [this](EAct A, int32 D)
	{
		Point(FName(*FString::Printf(TEXT("Key_%d_%d"), (int32)A, D)));
		Press(EKeys::Enter);
	};
	const auto Group = [this](EButtonGroup G)
	{
		Point(FName(*FString::Printf(TEXT("Controls_%d"), (int32)G)));
		Press(EKeys::Enter);
	};
	const auto Saved = [&S]
	{
		return S.Uses(EAct::RaceItem,EKeys::K) && S.Uses(EAct::RaceAgain,EKeys::J) &&
			S.Uses(EAct::Boost,EKeys::ThumbMouseButton) && S.Uses(EAct::Goal,EKeys::U) &&
			S.Uses(EAct::Accept,EKeys::Gamepad_FaceButton_Right) && S.Uses(EAct::Back,EKeys::Gamepad_FaceButton_Bottom) &&
			S.RightSteer() && S.LookX() == EKeys::Gamepad_LeftX && S.Uses(EAct::Menu,EKeys::Escape);
	};
	if (Name == TEXT("buttonsload"))
	{
		Stops.Add({ TEXT("saved"), 1.2f, Open, Saved });
		Stops.Add({ TEXT("reset"), .6f, [this] { Press(EKeys::R); }, [this,&S]
		{
			for (int32 I=0; I<(int32)EAct::Count; ++I) for (int32 D=0; D<FGameSettings::Devices; ++D)
				if (S.KeyOf((EAct)I,D) != S.Standard((EAct)I,D)) return false;
			return !Menu->bAsking;
		} });
		Stops.Add({ TEXT("round"), 2.3f, [this,&S]
		{
			S.Bind(EAct::Build,FGameSettings::Mouse,EKeys::MiddleMouseButton);
			S.Bind(EAct::Slot1,false,EKeys::J);
			Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Easy"; Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			Menu->StartRound();
		}, [this] { return !Menu->IsOpen() && Round->HasSetup(); } });
		Stops.Add({ TEXT("mouse_build"), 1.f, [this] { Press(EKeys::MiddleMouseButton); }, [this] { return Round->IsBuilding(); } });
		Stops.Add({ TEXT("tray_key"), .8f, [this] { Press(EKeys::J); }, [this] { return Round->IsBuilding() && Player->Screens()->InHand() == "WaterCannon"; } });
		Stops.Add({ TEXT("leave"), .6f, [this,&S] { Press(EKeys::Escape); Press(EKeys::Escape); Then([this,&S] { S.Reset(TEXT("Buttons"),GetWorld()); }); },
			[this] { return !Round->IsBuilding() && !Menu->IsOpen(); }, false });
		return;
	}
	Stops.Add({ TEXT("drive"), 1.2f, [this,&S,Open] { S.Reset(TEXT("Buttons"), GetWorld()); Open(); Point("Key_4_0"); }, Here });
	Stops.Add({ TEXT("mouse"), .6f, [this,Pick] { Pick(EAct::Boost,2); }, [this] { return Menu->bListening && Menu->ListenDevice == 2; } });
	Stops.Add({ TEXT("side_button"), .6f, [this] { Press(EKeys::ThumbMouseButton); }, [&S] { return S.Uses(EAct::Boost,EKeys::ThumbMouseButton); } });
	Stops.Add({ TEXT("reserved"), .6f, [this,Pick] { Pick(EAct::Boost,0); Press(EKeys::F3); }, [this] { return Menu->bListening && !Menu->ListenNote.IsEmpty(); } });
	Stops.Add({ TEXT("conflict"), .6f, [this] { Press(EKeys::SpaceBar); }, [this] { return Menu->bAsking && !Menu->bListening; } });
	Stops.Add({ TEXT("cancel"), .6f, [this] { Press(EKeys::Escape); }, [&S] { return S.Uses(EAct::Boost,EKeys::LeftShift); }, false });
	Stops.Add({ TEXT("steer"), .8f, [this,Pick] { Pick(EAct::Left,1); Press(EKeys::Gamepad_RightStick_Right); }, [&S] { return S.RightSteer() && S.KeyOf(EAct::Right,true)==EKeys::Gamepad_RightX; } });
	Stops.Add({ TEXT("race"), 1.f, [this,Group,Pick]
	{
		Group(EButtonGroup::Race); Pick(EAct::RaceItem,0); Press(EKeys::K); Pick(EAct::RaceAgain,0); Press(EKeys::J);
	}, [&S] { return S.Uses(EAct::RaceItem,EKeys::K) && S.Uses(EAct::RaceAgain,EKeys::J) && S.Uses(EAct::Item2,EKeys::E); } });
	Stops.Add({ TEXT("towers"), .85f, [this,Group,Pick]
	{
		Group(EButtonGroup::Towers); Pick(EAct::Goal,0); Press(EKeys::U);
	}, [&S] { return S.PageKey(EKeys::U,EButtonGroup::Towers)==EKeys::G && !S.PageKey(EKeys::G,EButtonGroup::Towers).IsValid(); } });
	Stops.Add({ TEXT("shapes"), 1.f, [this,Group,&S]
	{
		S.Set("sym",3,GetWorld()); Group(EButtonGroup::Menus); Point("Key_25_1"); Press(EKeys::Gamepad_RightThumbstick);
	}, [this,&S] { return Menu->ButtonGroup == EButtonGroup::Menus && S.Caption(EAct::Accept,true) == TEXT("Cross"); } });
	Stops.Add({ TEXT("swap"), .6f, [this,Pick] { Pick(EAct::Accept,1); Press(EKeys::Gamepad_FaceButton_Right); }, [this] { return Menu->bAsking; } });
	Stops.Add({ TEXT("switched"), .8f, [this,&S]
	{
		Point("Yes"); Press(EKeys::Enter); Then([this,&S] { S.Set("sym",4,GetWorld()); }); Press(EKeys::Gamepad_RightThumbstick);
	}, Saved });
	Stops.Add({ TEXT("new_choose"), .6f, [this] { Point("Key_25_1"); Press(EKeys::Gamepad_FaceButton_Right); }, [this] { return Menu->bListening; } });
	Stops.Add({ TEXT("escape"), .6f, [this,&S] { Press(EKeys::Escape); Then([this,&S] { S.Set("sym",0,GetWorld()); }); }, [this,Saved] { return !Menu->bListening && Saved(); } });
}
