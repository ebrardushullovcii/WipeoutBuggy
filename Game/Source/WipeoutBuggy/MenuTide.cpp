#include "MenuTest.h"
#include "GameModes.h"
#include "RoundController.h"
#include "TideBoard.h"

void AMenuTest::FillTide()
{
	const auto Open = [this] { return Menu->Current() == EMenu::Defense && Menu->Defense.IsValid(); };
	const auto Go = [this](FName Id) { return TFunction<void()>([this,Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Click = [this](float X, float Y)
	{
		return TFunction<void()>([this,X,Y]
		{
			Then([this,X,Y] { Menu->MouseMoved(FVector2f(X+(Menu->W-1920)*.5f,Y)*Player->ViewScale()*Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	const auto Count = [this,Open](int N) { return TFunction<bool()>([this,Open,N] { return Open() && int(Menu->Defense->Game.Towers.size()) == N; }); };
	const bool FilmRun = Name == TEXT("tidefilm");
	Stops = {
		{ TEXT("title"), 1.8f, [] { FGameModes::bShowUnfinished = true; }, [this] { return Menu->Current() == EMenu::Title && Menu->Spots.MiddleOf("Modes").X>0; } },
		{ TEXT("modes"), 1.3f, Go("Modes"), [this] { return Menu->Current() == EMenu::Modes; } },
		{ TEXT("island"), 1.8f, Go("TowerDefense"), Open },
		{ TEXT("board"), 1.1f, Go("StartTide"), Count(0) },
		{ TEXT("pick"), .7f, Click(1592,189), Open },
		{ TEXT("cannon"), 1.3f, Click(385,365), Count(1) },
		{ TEXT("wave"), 2.3f, Click(1260,62), [this,Open] { return Open() && Menu->Defense->Game.State == Tide::Phase::Running; } },
		{ TEXT("shoot"), 2.3f, [this] { Press(EKeys::One); }, [this,Open] { return Open() && Menu->Defense->Game.Towers.size() && Menu->Defense->Game.Towers[0].A == 1; } },
		{ TEXT("tray"), .7f, Click(1653,59), Count(1) },
		{ TEXT("zap"), .7f, Click(1773,373), Count(1) },
		{ TEXT("lightning"), 2.5f, Click(591,350), Count(2) },
		{ TEXT("power"), 5.8f, [this] { Press(EKeys::Two); Press(EKeys::Tab); }, Count(2) },
		{ TEXT("merge"), 1.f, [this] { Press(EKeys::M); }, Count(2) },
		{ TEXT("eel"), 3.f, Click(385,365), [this,Open] { return Open() && Menu->Defense->Game.Towers.size()==1 && Menu->Defense->Game.Towers[0].Merge==2; } },
		{ TEXT("speed"), 3.f, [this] { Press(EKeys::Tab); }, Count(1) },
		{ TEXT("shore"), 4.f, Click(1630,58), Count(1) }
	};
	if (!FilmRun) Stops.Append({
		{ TEXT("pause"), .6f, [this] { Press(EKeys::SpaceBar); }, Open },
		{ TEXT("back"), .5f, [this] { Press(EKeys::Escape); }, [this] { return Menu->bAsking; } },
		{ TEXT("leave"), .6f, [this] { if (Menu->bAsking) Menu->Answer(true); }, [this,Open] { return Open() && Menu->Defense->bSetup; } },
		{ TEXT("home"), .7f, [this] { Press(EKeys::Escape); Press(EKeys::Escape); }, [this] { return Menu->Current()==EMenu::Title && !Menu->Defense; } }
	});
}
