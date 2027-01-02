// Tests and pictures of the bigger ways to play: -MenuTest=tidecurses, tidebreach, tidedoors, tidepuzzles and tidejourney. Like tideisles they need the real level: open /Game/Maps/Tide.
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
			{ TEXT("fight"), 900.f, [this] { Press(EKeys::SpaceBar); }, [Board] { return Board() && Board()->Game.WaveAge > 7.f; }, true, true },
			{ TEXT("over"), 200.f, [Board] { if (auto* D = Board()) { D->Game.Life = 0; D->Game.State = Tide::Phase::Lost; } }, [Board] { return Board() && Board()->Ended > 1.6f; }, true, true }
		};
		return true;
	}
	if (Name == TEXT("tidebreach"))
	{
		// A crowd gets through while the Backwash is full. Then the page with all islands while that game waits: on its own island, and with another one picked.
		const auto Big = [this, Board](bool bElsewhere) { return [this, Board, bElsewhere] { return Board() && Board()->bSetup && !Board()->Waiting().IsEmpty() && (Board()->PickedOver == Board()->Kept) == bElsewhere; }; };
		Stops = {
			{ TEXT("start"), 1.f, [this, Board] { Menu->Spots.Focus("StartTide"); FTideBoard::bAll = true; if (auto* D = Board()) D->Settings.Events = 0; Point("StartTide"); Press(EKeys::Enter); }, Yes, false },
			{ TEXT("crew"), 1.f, [Board] { TideTeam(Board(), 11, 0, 24, 3.f); if (auto* D = Board()) if (const int H = D->Game.Hired(); H >= 0) for (int& One : D->Game.Towers[H].Talent) One = 0; if (auto* D = Board()) D->Keep(); }, Yes, false },
			{ TEXT("send"), 900.f, [this] { Press(EKeys::SpaceBar); }, [Board] { return Board() && Board()->Game.WaveAge > 9.f; }, false, true },
			{ TEXT("breach"), .8f, [Board] { if (auto* D = Board()) { D->Game.Charge = D->Game.SeaAt(); D->Game.Life -= D->Game.Full / 3; } }, [Board] { return Board() && Board()->Breached == Board()->Game.Wave; } },
			// A merged tower right in front of the tank, and somebody at the tank: it turns see-through.
			{ TEXT("hidden"), 2.5f, [Board] { if (auto* D = Board()) { Tide::Match& G = D->Game; const Tide::Point Tank = G.Roads[0].At(G.Roads[0].Length); for (auto& S : G.Towers) if (S.Merge >= 0) { S.Pos = { Tank.X + 10, Tank.Y + 95 }; break; } int Some = 0; for (auto& U : G.Pack) if (!U.Away() && U.Way == 0 && Some++ < 3) { U.Along = G.Roads[0].Length - 60.f * Some; U.Held = 60.f; } } }, [Board] { return Board() && Board()->Game.State == Tide::Phase::Running; } },
			{ TEXT("waits"), 3.f, [this, Board] { if (auto* D = Board()) D->bSetup = true; Menu->Spots.Focus("Continue"); }, Big(false) },
			{ TEXT("elsewhere"), 3.f, [this] { Menu->Spots.Focus("StartTide"); if (auto* D = FTideBoard::Live) { D->PickedOver = D->Kept; D->Island = 1; } }, Big(true) }
		};
		return true;
	}
	if (Name == TEXT("tidedoors"))
	{
		Stops = {
			// The doors somebody sees after the first game, and after the first win.
			{ TEXT("few"), 2.f, [Board] { FTideBoard::bAll = false; FTideBoard::bFew = true; if (auto* D = Board()) { for (auto& Row : D->Best) for (auto& One : Row) One = 0; D->Farthest[0][0] = 6; } }, Yes },
			{ TEXT("more"), 2.f, [Board] { if (auto* D = Board()) D->Best[0][0] = 2; }, Yes }
		};
		return true;
	}
	if (Name == TEXT("tidejourney"))
	{
		using FStage = Tide::Journey::Stage;
		const auto Tour = [Board](TFunction<void(FTideBoard&)> Do) { return TFunction<void()>([Board, Do] { if (auto* D = Board()) Do(*D); }); };
		const auto At = [Board](FStage Now) { return [Board, Now] { return Board() && Board()->bOnTour && Board()->Tour.Now == Now; }; };
		Stops = {
			{ TEXT("doors"), 4.f, [Board] { if (auto* D = Board()) D->bAll = true; }, Yes }, // whoever has never played sees only the islands
			{ TEXT("who"), 9.f, Go("Journey"), [Board] { return Board() && Board()->View == FTideBoard::EView::Journey && !Board()->bOnTour; } },
			{ TEXT("map"), 9.f, Go("SetOut"), At(FStage::Map) },
			{ TEXT("halfway"), 9.f, Tour([](FTideBoard& D) { D.Tour = Tide::SetOut(7, 0, 1); for (int I = 0; I < 3; ++I) { int L = 0; while (!(D.Tour.Open() >> L & 1)) ++L; D.Tour.Path.push_back(L); ++D.Tour.Done; } D.Tour.Level = 8; D.Tour.Lives = 14; D.Tour.Talents[0] = D.Tour.Talents[1] = 1; D.Tour.Cash = 130; D.Tour.Taken = 0x8A51; }), At(FStage::Map) },
			{ TEXT("way"), 9.f, [this, Board] { if (auto* D = Board()) { int L = 0; while (!(D->Tour.Open() >> L & 1)) ++L; D->GoTo(*Menu, L); } }, At(FStage::Visit) },
			{ TEXT("event"), 9.f, Tour([](FTideBoard& D) { D.Tour.Try = 2; D.Tour.Answered = -1; }), At(FStage::Visit) },
			{ TEXT("answered"), 9.f, Go("Way0"), [Board] { return Board() && Board()->Tour.Answered == 0; } },
			{ TEXT("ashore"), 600.f, [this, Calm] { *Calm = 0; Point("TourGo"); Press(EKeys::Enter); }, [Board, Ready] { return Board() && Board()->bTouring && Ready(); }, true, true },
			{ TEXT("crew"), 1.f, [Board] { TideTeam(Board(), 9, 1, 4, 1.f); if (auto* D = Board()) if (const int H = D->Game.Hired(); H >= 0) for (int& One : D->Game.Towers[H].Talent) One = 0; }, Yes, false },
			{ TEXT("fight"), 900.f, [this] { Press(EKeys::SpaceBar); }, [Board] { return Board() && Board()->Game.WaveAge > 7.f; }, true, true },
			{ TEXT("held"), 400.f, Tour([](FTideBoard& D) { D.bPretend = true; D.Game.Wave = D.Game.Last(); D.Game.State = Tide::Phase::Won; D.bFinishNow = true; }), [Board] { return Board() && Board()->Ended > 2.5f; }, true, true },
			{ TEXT("onward"), 300.f, Go("TourOn"), [Board] { return Board() && Board()->bSetup && Board()->Tour.Done == 4; }, true, true },
			{ TEXT("home"), 9.f, Tour([](FTideBoard& D) { while (D.Tour.Path.size() < 7) D.Tour.Path.push_back(1); D.Tour.Done = 7; D.Tour.Waves = 68; D.Tour.Popped = 8127; D.Tour.Now = FStage::Won; }), At(FStage::Won) }
		};
		return true;
	}
	if (Name == TEXT("tidepuzzles"))
	{
		Stops = {
			{ TEXT("doors"), 1.f, [Board] { if (auto* D = Board()) D->bAll = true; }, Yes, false }, // whoever has never played sees only the islands
			{ TEXT("list"), 25.f, Go("Puzzles"), [Board] { return Board() && Board()->View == FTideBoard::EView::Puzzles; } },
			{ TEXT("locked"), 6.f, [Board] { FTideBoard::bAll = false; }, Yes },
			{ TEXT("one"), 600.f, [this, Board, Calm] { *Calm = 0; if (auto* D = Board()) { D->bAll = true; D->StartPuzzle(*Menu, 17); } }, [Board, Ready] { return Board() && Board()->Riddle == 17 && Ready(); }, true, true },
			{ TEXT("picked"), 4.f, [Board] { if (auto* D = Board()) D->Tool = Tide::Ramp; }, Yes },
			{ TEXT("sand"), 600.f, [this, Board, Calm] { *Calm = 0; if (auto* D = Board()) D->StartPuzzle(*Menu, 8); }, [Board, Ready] { return Board() && Board()->Riddle == 8 && Ready(); }, true, true },
			{ TEXT("snow"), 600.f, [this, Board, Calm] { *Calm = 0; if (auto* D = Board()) D->StartPuzzle(*Menu, 13); }, [Board, Ready] { return Board() && Board()->Riddle == 13 && Ready(); }, true, true },
			{ TEXT("back"), 600.f, [this, Board, Calm] { *Calm = 0; if (auto* D = Board()) D->StartPuzzle(*Menu, 17); }, [Board, Ready] { return Board() && Board()->Riddle == 17 && Ready(); }, false, true },
			{ TEXT("built"), 600.f, [Board] { if (auto* D = Board()) { D->Tried = Tide::Puzzles[17].Best; D->PlanPuzzle(); D->bHint = true; } }, [Board, Ready] { return Board() && Board()->Game.Built() > 0 && Ready(); }, true, true },
			{ TEXT("runs"), 900.f, [this] { Press(EKeys::SpaceBar); }, [Board] { return Board() && Board()->Game.WaveAge > 6.f; }, true, true },
			{ TEXT("solved"), 400.f, [Board]
			{
				// Almost to the end at once: how long that takes, a copy finds out.
				auto* D = Board(); if (!D) return;
				Tide::Match Ahead = D->Game; int Steps = 0;
				while (Ahead.State == Tide::Phase::Running && Steps < 3000) { Ahead.Advance(.1); ++Steps; }
				for (int N = 0; N < Steps - 8; ++N) D->Game.Advance(.1);
			}, [Board] { return Board() && Board()->Game.State == Tide::Phase::Won && Board()->Ended > 2.5f; }, true, true }
		};
		return true;
	}
	return false;
}
