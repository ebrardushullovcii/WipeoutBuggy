// A monkey on the workbench of FTideMaker, for board_stay.cpp: thousands of random clicks, lines, keys and codes, and
// after each of them the island has to be one that can be written, read and built. Nothing may break, whatever anybody does.
#include <random>

namespace TideClip
{
	static FString Ours;
	static bool bCtrl = false;
	void Copy(const FString& Text) { Ours = Text; }
	FString Paste() { return Ours; }
	bool Shift() { return false; }
	bool Ctrl() { return bCtrl; }
}

static void TestBoardMaker(unsigned Seed, int Steps)
{
	Storage.clear();
	std::mt19937 Dice(Seed);
	SMenuScreens M; M.W = 1920; M.H = 1080;
	TSharedPtr<FTideBoard> B = MakeShared<FTideBoard>();
	FSlateWindowElementList Out;
	const auto Draw = [&]
	{
		FPainter P(Out, FWebGeo(), 0, Dice() % 4 == 0);
		Clicks.Reset(); M.Spots.Begin(); M.bUnder = M.bAsking; B->Paint(M, P); M.bUnder = false; M.Spots.End();
	};
	const auto Press = [&](FKey K) { if (!M.bAsking && !B->Makes(M, K, false)) { if (!B->Press(M, K) && K == EKeys::Enter) M.Spots.Act(); } };
	const FKey Keys[] = { EKeys::Z, EKeys::Z, EKeys::Tab, EKeys::Enter, EKeys::Enter, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Q, EKeys::E, EKeys::Left, EKeys::Right, EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::BackSpace,
		EKeys::A, EKeys::V, EKeys::C, EKeys::RightMouseButton, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_Special_Left, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_RightShoulder, EKeys::Escape };
	int Broken = 0, Played = 0, Most = 0, Drawn = 0, Kept = 0;
	// The door is only on the page over the real island, and there is none here.
	const auto Open = [&] { if (!B->Maker) B->Maker = MakeShared<FTideMaker>(*B); B->Maker->Open(M); };
	Draw(); Open();
	Want(B->View == FTideBoard::EView::Maker && B->Maker.IsValid() && B->Maker->Mine.Num() == 1, "board_maker: the door opens the workbench with an island on it");
	for (int S = 0; S < Steps && Broken < 5; ++S)
	{
		M.Now += .1; B->Update(M, .1f); Draw();
		if (M.bAsking) { M.Answer(Dice() % 2 == 0); continue; }
		if (!B->bSetup) // in a game: a few moments, sometimes the end, and back out
		{
			++Played;
			if (Dice() % 3 == 0) { B->Game.Life = Dice() % 2 ? B->Game.Full : 0; B->Game.State = B->Game.Life ? Tide::Phase::Won : Tide::Phase::Lost; B->Save(); for (int K = 0; K < 90; ++K) { M.Now += .1; B->Update(M, .1f); } Draw();
				if (B->Drawn() && !B->bSetup && !(B->Maker->Page == FTideMaker::EPage::Friend ? B->Maker->Guest == Tide::Installed() : B->Maker->Page == FTideMaker::EPage::Shelf ? B->Maker->Mine[B->Maker->Picked] == Tide::Installed() : B->Maker->D == Tide::Installed())) { ++Broken; Want(false, "board_maker: the end page is about another island"); }
				if (B->Drawn() && !B->bSetup && B->Game.State == Tide::Phase::Won && B->Maker->Page != FTideMaker::EPage::Friend && !M.Spots.Is("ShareWin")) { ++Broken; Want(false, "board_maker: Enter doesn't share after a win"); } }
			else
			{
				// One tower, so that there is something to keep, a few moments of the first wave, and the game is closed.
				B->Game.Coins += 2000;
				const std::vector<Tide::Point> Free = FindSpots(B->Game, 1);
				int Kind = 0; while (Kind < Tide::Kinds && (B->Game.Rule().Banned >> Kind & 1)) ++Kind;
				const bool bBuilt = !Free.empty() && Kind < Tide::Kinds && B->Game.Build(Kind, Free[0]) >= 0;
				B->Keep(); const int Stood = B->Game.Built();
				if (B->Game.Send()) for (int K = 0; K < 30; ++K) B->Update(M, .1f);
				const std::string Was = Tide::WriteCode(Tide::Installed());
				if (bBuilt && Dice() % 2)
				{
					Tide::Install(Tide::Pattern(int(Dice() % 8))); B = MakeShared<FTideBoard>();
					const bool bBack = B->Resume();
					++Kept; Want(bBack && B->Drawn() && !B->bSetup && B->Game.Built() == Stood && Tide::WriteCode(Tide::Installed()) == Was, "board_maker: a game on a drawn island goes on after the game was closed");
				}
			}
			B->bSetup = true; Draw();
		}
		if (B->View != FTideBoard::EView::Maker || !B->Maker) { B->View = FTideBoard::EView::Islands; B->bRules = false; Draw(); Open(); continue; }
		FTideMaker& T = *B->Maker;
		const unsigned What = Dice() % 10;
		if (What < 5 && Clicks.Num())
		{
			const FClick Spot = Clicks[int(Dice() % unsigned(Clicks.Num()))];
			const FName Id = Spot.Id; M.MouseAt = Spot.At + Spot.Size * FVector2f(float(Dice() % 100) * .01f, .5f);
			M.Spots.Focus(Id); if (Id != FName("Canvas")) M.Spots.Act();
		}
		else if (What < 8 && T.Page == FTideMaker::EPage::Bench)
		{
			// A line over the island, and now and then over its edge
			FVector2f At(float(Dice() % 1500), float(100 + Dice() % 880)), Way(float(int(Dice() % 160) - 80), float(int(Dice() % 160) - 80));
			M.MouseAt = At; Press(EKeys::LeftMouseButton);
			for (int K = int(Dice() % 40); K > 0; --K) { Way = Way * .9f + FVector2f(float(int(Dice() % 90) - 45), float(int(Dice() % 90) - 45)); At += Way; M.MouseAt = At; B->PointAt(M); if (Dice() % 30 == 0) Press(Keys[Dice() % std::size(Keys)]); }
			B->LetGo(M); ++Drawn;
		}
		else if (What == 8)
		{
			// What friends send: whole codes, cut ones, and ones with a wrong letter
			FString Code = UTF8_TO_TCHAR(Tide::WriteCode(Tide::Surprise(Dice())).c_str());
			if (Dice() % 3 == 0) Code = Code.Left(int(Dice() % unsigned(Code.Len())));
			else if (Dice() % 2 == 0) Code[int(Dice() % unsigned(Code.Len()))] = TCHAR('0' + Dice() % 70);
			TideClip::Ours = Code; TideClip::bCtrl = true; Press(EKeys::V); TideClip::bCtrl = false;
		}
		else Press(Keys[Dice() % std::size(Keys)]);
		Most = FMath::Max(Most, T.Mine.Num());
		const auto Bad = [&](const char* Why) { ++Broken; Want(false, "board_maker: seed " + std::to_string(Seed) + " step " + std::to_string(S) + ": " + Why); };
		if (T.Mine.Num() > 30 || T.Past.Num() > 60) Bad("too many of them");
		if (!T.bDown && !T.D.Roads.empty())
		{
			Tide::Draft Same = T.D, Back; Tide::Mend(Same);
			if (!(Same == T.D)) Bad("a value is out of its range");
			if (Tide::ReadCode(Tide::WriteCode(T.D), Back, true) != Tide::Reading::Good || !(Back == T.D)) Bad("its code doesn't bring it back");
		}
		if (B->Best[0][0] || B->ShellsEarned() || B->DaysWon) Bad("a drawn island counted for something");
	}
	Want(Broken == 0 && Played > 3 && Drawn > 50, "board_maker: seed " + std::to_string(Seed) + " survives (" + std::to_string(Played) + " games, " + std::to_string(Drawn) + " lines, " + std::to_string(Most) + " islands, " + std::to_string(Kept) + " continued)");
	std::printf("board_maker: seed %u: %d games, %d continued, %d lines, up to %d islands\n", Seed, Played, Kept, Drawn, Most);
}
