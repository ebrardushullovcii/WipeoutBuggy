// Tests and pictures of the bigger ways to play: -MenuTest=tidecurses, tidepuzzles and tidejourney. Like tideisles they need the real level: open /Game/Maps/Tide.
#include "MenuTest.h"
#include "RoundController.h"
#include "TideBoard.h"
#include "TideCurses.h"
#include "TideWorld.h"

void TideTeam(FTideBoard* D, int Most, int Star, int Wave, float Tough);
bool TideStill(int32& Calm);

bool AMenuTest::FillTideModes()
{
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Yes = [Board] { return Board() != nullptr; };
	const TSharedRef<int32> Calm = MakeShared<int32>(0);
	const auto Ready = [Calm] { return TideStill(*Calm); };
	if (Name == TEXT("tidecurses"))
	{
		using EAsk = FTideBoard::EAsk;
		Stops = {
			{ TEXT("start"), 1.f, Go("StartTide"), Yes, false },
			{ TEXT("crew"), 1.f, [Board] { TideTeam(Board(), 11, 0, 24, 1.f); }, Yes, false },
			{ TEXT("ready"), 600.f, [Calm] { *Calm = 0; }, Ready, false, true },
			{ TEXT("won"), 300.f, [Board] { if (auto* D = Board()) { D->bPretend = true; D->Game.Skip(D->Game.Last() + 1); D->Game.State = Tide::Phase::Won; D->Ended = 2.f; } }, [Board] { return Board() && Board()->Ended > 2.5f; }, true, true },
			{ TEXT("bargains"), 400.f, [this] { Point("Endless"); Press(EKeys::Enter); }, [Board] { return Board() && Board()->Asks() == EAsk::Bargain && Board()->Dealt > 1.f; }, true, true },
			{ TEXT("taken"), 400.f, [this] { Press(EKeys::Two); }, [Board] { return Board() && Board()->Asks() == EAsk::Nothing && Board()->Game.More.AllRanks() == 1; }, true, true },
			{ TEXT("many"), 60.f, [Board] { if (auto* D = Board()) { for (const auto& C : { TPair<Tide::Curse, int>(Tide::Curse::Union, 3), TPair<Tide::Curse, int>(Tide::Curse::Kites, 2), TPair<Tide::Curse, int>(Tide::Curse::Boxes, 1), TPair<Tide::Curse, int>(Tide::Curse::Rings, 2) }) D->Game.Hex(C.Key, C.Value); D->Game.Wave += 23; if (const int H = D->Game.Hired(); H >= 0) for (int& One : D->Game.Towers[H].Talent) One = 0; D->Game.More.Carried = 90; D->Game.More.Bargains = 5; } }, Yes },
			{ TEXT("fight"), 400.f, [this] { Press(EKeys::SpaceBar); }, [Board] { return Board() && Board()->Game.WaveAge > 7.f; }, true, true },
			{ TEXT("over"), 200.f, [Board] { if (auto* D = Board()) { D->Game.Life = 0; D->Game.State = Tide::Phase::Lost; } }, [Board] { return Board() && Board()->Ended > 1.6f; }, true, true }
		};
		return true;
	}
	return false;
}
