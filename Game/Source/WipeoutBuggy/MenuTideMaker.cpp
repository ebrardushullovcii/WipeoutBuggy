// -MenuTest=tidemaker in /Game/Maps/Tide: islands that players draw.
//   -TideShapes         every ready-made island as it stands in the world, one picture each. -TideFrom=2 -TideTo=4 takes only some, and -TideSeed=5 a surprise instead
//   -TidePages          only the pages of the workbench, one picture each
//   -TideWhole=1        one whole game on a drawn island with a robot at the towers, in three starts of the game with the same empty -ProfileDir=:
//                       1 draws it and plays to wave 4, 2 continues and plays until it is over, 3 looks whether the island is still there and has been won
//   without them        all of it, the way people use it: drawing with the mouse, keys and a gamepad, names, robots, codes, games there and back
#include "MenuTest.h"
#include "MenuScreens.h"
#include "TideBoard.h"
#include "RoundController.h"
#include "TideMakerShow.h"
#include "TideRobot.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/PlatformApplicationMisc.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#include "StaticMeshCompiler.h"
#include "TextureCompiler.h"
#endif

namespace TideClip
{
	/** Tests have a clipboard of their own, so they never touch what somebody has just copied. */
	static FString Ours;
	void Copy(const FString& Text) { if (FSafeFile::IsTest()) Ours = Text; else FPlatformApplicationMisc::ClipboardCopy(*Text); }
	FString Paste() { if (FSafeFile::IsTest()) return Ours; FString Text; FPlatformApplicationMisc::ClipboardPaste(Text); return Text; }
	bool Shift() { return FSlateApplication::IsInitialized() && FSlateApplication::Get().GetModifierKeys().IsShiftDown(); }
	bool Ctrl() { return FSlateApplication::IsInitialized() && (FSlateApplication::Get().GetModifierKeys().IsControlDown() || FSlateApplication::Get().GetModifierKeys().IsCommandDown()); }
}

/** True when nothing has been compiled for a few pictures. */
static bool MakerStill(int32& Calm)
{
#if WITH_EDITOR
	const bool bBusy = GShaderCompilingManager->IsCompiling() || FTextureCompilingManager::Get().GetNumRemainingTextures() || FStaticMeshCompilingManager::Get().GetNumRemainingMeshes();
	Calm = bBusy ? 0 : Calm + 1;
	return Calm > 5;
#else
	return ++Calm > 60;
#endif
}

void AMenuTest::FillTideMaker()
{
	if (FParse::Param(FCommandLine::Get(), TEXT("TideBlind"))) SMenuScreens::bBlind = true;
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Yes = [Board] { return Board() != nullptr; };
	const TSharedRef<int32> Calm = MakeShared<int32>(0);
	const auto Ready = [Calm] { return MakerStill(*Calm); };
	FTideBoard::bAll = true;
	if (FParse::Param(FCommandLine::Get(), TEXT("TideShapes")))
	{
		int32 From = 0, To = Tide::Patterns - 1, Seed = 0;
		FParse::Value(FCommandLine::Get(), TEXT("TideFrom="), From); FParse::Value(FCommandLine::Get(), TEXT("TideTo="), To);
		if (FParse::Value(FCommandLine::Get(), TEXT("TideSeed="), Seed)) From = To = 0;
		for (int32 I = From; I <= To; ++I) Stops.Append({
			{ TEXT("draw"), 1.f, [Board, I, Seed] { if (auto* D = Board()) { Tide::Install(Seed ? Tide::Surprise(unsigned(Seed)) : Tide::Pattern(I)); D->Begin(Tide::Homemade, 1); } }, Yes, false },
			{ TEXT("ready"), 900.f, [Calm] { *Calm = 0; }, Ready, false, true },
			{ FString::Printf(TEXT("shape_%d"), Seed ? Seed : I), 3.f, [] {}, Yes }
		});
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("TideShapes"))) return;
	const auto Maker = [Board]() -> FTideMaker* { return Board() ? Board()->Maker.Get() : nullptr; };
	const auto On = [Board, Maker](FTideMaker::EPage Page) { return TFunction<bool()>([Board, Maker, Page] { return Maker() && Board()->bSetup && Board()->View == FTideBoard::EView::Maker && Maker()->Page == Page; }); };
	const auto Move = [this](FVector2f To) { Menu->MouseMoved(To * Player->ViewScale() * Menu->Fit); };
	const auto Mouse = [this](bool bPress) { const EInputEvent E = bPress ? IE_Pressed : IE_Released; Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton, E, bPress ? 1.f : 0.f)); };
	const auto Where = [this](Tide::Point At) { return FTideBoard::Eye ? FTideBoard::Eye->Spot(At) : FVector2f(At.X + (Menu->W - 1920) * .5f, At.Y); };
	const auto Tap = [this, Move](FName Id) { return TFunction<void()>([this, Move, Id] { Then([this, Move, Id] { Move(Menu->Spots.MiddleOf(Id)); }); Press(EKeys::LeftMouseButton); }); };
	const auto Keys = [this](TArray<FKey> All) { return TFunction<void()>([this, All] { for (const FKey& K : All) Press(K); }); };
	/** Down at the first place, along all of them, and up at the last unless it stays down. */
	const auto Drag = [this, Move, Mouse, Where](TArray<Tide::Point> Way, bool bUp = true)
	{
		return TFunction<void()>([this, Move, Mouse, Where, Way, bUp]
		{
			Then([Move, Where, Way] { Move(Where(Way[0])); });
			Then([Mouse] { Mouse(true); });
			for (int32 I = 1; I < Way.Num(); ++I) for (int32 K = 1; K <= 3; ++K) Then([Move, Where, Way, I, K] { Move(Where(Way[I-1] + (Way[I] - Way[I-1]) * (K / 3.f))); });
			if (bUp) Then([Mouse] { Mouse(false); });
		});
	};
	const auto Is = [Maker](TFunction<bool(FTideMaker&)> What) { return TFunction<bool()>([Maker, What] { return Maker() && What(*Maker()); }); };
	using EPage = FTideMaker::EPage;
	int32 Start = 0; FParse::Value(FCommandLine::Get(), TEXT("TideWhole="), Start);
	const TFunction<void()> Calmly = [Calm] { *Calm = 0; };
	const TArray<Tide::Point> Hand = { { 40, 420 }, { 260, 330 }, { 480, 300 }, { 700, 380 }, { 740, 560 }, { 620, 720 }, { 420, 760 }, { 330, 860 }, { 620, 890 }, { 940, 830 }, { 1090, 640 }, { 1060, 420 }, { 1230, 330 } };
	Stops.Append({
		{ TEXT("islands"), 3.f, [Board] { if (auto* B = Board()) B->Farthest[0][1] = 9; }, // somebody who has played before, so everything is there
			 [Board] { return Board() && Board()->bSetup; } },
		{ TEXT("door"), 2.f, Tap("Maker"), On(Start > 1 ? EPage::Shelf : EPage::Bench) },
		{ TEXT("ready"), 900.f, Calmly, Ready, false, true },
	});
	const auto Playing = [Board] { return Board() && !Board()->bSetup && Board()->Drawn(); };
	const auto End = [Board](bool bWon) { return TFunction<void()>([Board, bWon] { if (auto* B = Board()) { B->Game.Life = bWon ? B->Game.Full : 0; B->Game.State = bWon ? Tide::Phase::Won : Tide::Phase::Lost; B->Save(); } }); };
	if (FParse::Param(FCommandLine::Get(), TEXT("TidePages")))
	{
		Stops.Append({
			{ TEXT("draw"), 1.f, [] {}, On(EPage::Bench) },
			{ TEXT("looks"), 1.f, Tap("Tab1"), On(EPage::Bench) },
			{ TEXT("surfers"), 1.f, Tap("Tab2"), On(EPage::Bench) },
			{ TEXT("by_hand"), 1.f, [Tap] { Tap("ByHand")(); Tap("MyWay")(); Tap("OneMore")(); }, On(EPage::Bench) },
			{ TEXT("wave"), 1.f, Tap("Who20"), Is([](FTideMaker& T) { return T.D.ByHand.size() == 1 && T.D.ByHand[0].Troops.size() > 1; }) },
			{ TEXT("towers"), 1.f, Tap("Tab3"), On(EPage::Bench) },
			{ TEXT("rules"), 1.f, Tap("Tab4"), On(EPage::Bench) },
			{ TEXT("share"), 1.f, Tap("Share"), On(EPage::Share) },
			{ TEXT("shelf"), 1.f, Keys({ EKeys::Escape, EKeys::Escape }), On(EPage::Shelf) },
			{ TEXT("more_of_them"), 1.f, [Maker] { if (auto* T = Maker()) for (const int I : { 2, 3, 5, 6 }) { T->Mine.Add(Tide::Pattern(I)); T->Mine.Last().bProven = I == 3; } }, On(EPage::Shelf) },
			{ TEXT("picked"), 1.f, Tap("Mine2"), On(EPage::Shelf) },
			{ TEXT("settled"), 900.f, Calmly, Ready, false, true },
			{ TEXT("shelf_there"), 2.f, [] {}, On(EPage::Shelf) },
			{ TEXT("friend"), 1.f, [Tap] { Tide::Draft Theirs = Tide::Surprise(4242); Theirs.By = "Somebody"; Theirs.bBoxes = true; Theirs.Knob[3] = 1; TideClip::Copy(UTF8_TO_TCHAR(Tide::WriteCode(Theirs).c_str())); Tap("PasteCode")(); }, On(EPage::Friend) },
			{ TEXT("settled"), 900.f, Calmly, Ready, false, true },
			{ TEXT("friend_there"), 2.f, [] {}, On(EPage::Friend) },
			{ TEXT("friend_game"), 4.f, Tap("MakerPlay"), Playing },
			{ TEXT("lost"), 600.f, End(false), [this, Board] { return Board() && Board()->Game.Finished() && Menu->Spots.MiddleOf("ShareWin").X > 0; }, true, true },
			{ TEXT("home"), 1.5f, Tap("ShareWin"), On(EPage::Shelf) },
			{ TEXT("own_game"), 4.f, Tap("MakerPlay"), Playing },
			{ TEXT("won"), 600.f, End(true), [this, Board] { return Board() && Board()->Game.Finished() && Menu->Spots.MiddleOf("ShareWin").X > 0 && Menu->Spots.Is("ShareWin") && Board()->Ended > 3; }, true, true },
		});
		return;
	}
	if (Start)
	{
		const TSharedRef<Tide::Robot> Robot = MakeShared<Tide::Robot>(); Robot->Begin(0, 0, 7);
		const TSharedRef<double> Next = MakeShared<double>(0), Told = MakeShared<double>(0);
		const auto Help = [Board, Robot, Next, Told]
		{
			const double Now = FPlatformTime::Seconds(); auto& G = Board()->Game;
			if (Now > *Told) { *Told = Now + 30; UE_LOG(LogTemp, Display, TEXT("MENU: wave %d, %d towers, %d lives, %.0f XP, %d wiped out"), G.Wave, G.Built(), int32(G.Life), double(G.Coins), int32(G.Popped)); }
			if (Now > *Next) { *Next = Now + 1; Robot->Help(G); }
		};
		if (Start == 1) Stops.Append({
			{ TEXT("drawn"), 1.5f, Drag(Hand), Is([](FTideMaker& T) { return !T.bDown && T.D.Roads.size() == 1 && T.D.Roads[0].size() > 6; }) },
			{ TEXT("easy"), 1.f, [this, Tap] { Tap("Tab4")(); Point("Dial0"); Press(EKeys::Left); Point("Dial1"); Press(EKeys::Left); Press(EKeys::Left); }, Is([](FTideMaker& T) { return T.D.Get(Tide::Dial::Waves) == 10 && T.D.Get(Tide::Dial::Hard) == 0; }) },
			{ TEXT("play"), 2.f, Tap("MakerPlay"), Playing },
			{ TEXT("wave_4"), 3600.f, [Board] { if (auto* B = Board()) B->Speed = 3; }, [Board, Playing, Help] { if (!Playing()) return false; if (Board()->Game.Wave >= 4 && Board()->Game.State == Tide::Phase::Ready) return true; Help(); return false; }, true, true },
			{ TEXT("left"), 2.f, [this] { Press(EKeys::Escape); Then([this] { if (Menu->bAsking) Menu->Answer(true); }); }, On(EPage::Bench) },
		});
		if (Start == 2) Stops.RemoveAll([](const FStop& S) { return S.Name == TEXT("door"); });
		if (Start == 2) Stops.Append({
			{ TEXT("waits"), 2.f, [Tap] { Tap("Maker")(); }, [Maker, On] { return On(EPage::Shelf)() && Maker()->Waits() == 5; } },
			{ TEXT("islands_again"), 1.5f, Keys({ EKeys::Escape }), [Board] { return Board() && Board()->bSetup && Board()->View != FTideBoard::EView::Maker; } },
			{ TEXT("forgotten"), 0.5f, [Board] { if (auto* B = Board()) B->Maker.Reset(); }, Yes, false }, // as if it had never been opened
			{ TEXT("continued"), 2.f, Tap("Continue"), [Board, Playing] { return Playing() && Board()->Game.Built() > 1 && Board()->Game.Wave >= 3; } },
			{ TEXT("over"), 3600.f, [Board] { if (auto* B = Board()) B->Speed = 3; }, [Board, Help] { if (Board()->Game.Finished()) return true; Help(); return false; }, true, true },
			{ TEXT("won"), 900.f, [] {}, [this, Board] { return Board() && Board()->Game.State == Tide::Phase::Won && Menu->Spots.Is("ShareWin") && Menu->Spots.MiddleOf("ShareWin").X > 0; }, true, true },
			{ TEXT("shared"), 2.f, Keys({ EKeys::Enter }), [On, Is] { return On(EPage::Share)() && Is([](FTideMaker& T) { return T.Mine.Num() == 1 && T.D == T.Mine[0] && T.D.Get(Tide::Dial::Waves) == 10; })(); } },
		});
		if (Start == 3) Stops.Append({
			{ TEXT("still_there"), 2.f, [] {}, [Maker, Is] { return Is([](FTideMaker& T) { return T.Mine.Num() == 1 && T.Mine[0].bProven && T.Mine[0].Roads.size() == 1 && T.Mine[0].Get(Tide::Dial::Waves) == 10; })(); } },
		});
		return;
	}
	const TSharedRef<FString> Code = MakeShared<FString>();
	Stops.Append({
		// The mouse
		{ TEXT("line"), 1.f, Drag(Hand, false), Is([](FTideMaker& T) { return T.bDown && T.Past.Num() == 0; }) },
		{ TEXT("drawn"), 1.5f, [Mouse] { Mouse(false); }, Is([](FTideMaker& T) { return !T.bDown && T.Past.Num() == 1 && T.D.Roads.size() == 1 && T.D.Roads[0].size() > 6 && Tide::Distance(T.D.Roads[0].back(), { 1230, 330 }) < 30; }) },
		{ TEXT("settled"), 900.f, Calmly, Ready, false, true },
		{ TEXT("new_island"), 2.f, [] {}, On(EPage::Bench) },
		{ TEXT("pulled"), 1.5f, [this, Drag] { Press(EKeys::Two); Drag({ { 1085, 640 }, { 1120, 640 }, { 1240, 680 } })(); }, Is([](FTideMaker& T) { return T.Past.Num() == 2 && T.D.Roads.size() == 1; }) },
		{ TEXT("river"), 1.5f, [this, Drag] { Press(EKeys::Three); Drag({ { 860, 250 }, { 860, 420 }, { 840, 600 }, { 800, 760 } })(); }, Is([](FTideMaker& T) { return T.Past.Num() == 3 && T.D.Water.size() > 3; }) },
		{ TEXT("square"), 1.5f, [this, Drag] { Press(EKeys::Four); Drag({ { 560, 560 }, { 561, 560 } })(); }, Is([](FTideMaker& T) { return T.Past.Num() == 4 && T.D.bSquares; }) },
		{ TEXT("rubbed"), 1.5f, [this, Move, Where] { Then([Move, Where] { Move(Where({ 860, 250 })); }); Press(EKeys::RightMouseButton); }, Is([](FTideMaker& T) { return T.Past.Num() == 5; }) },
		{ TEXT("undone"), 1.f, [this] { for (int I = 0; I < 2; ++I) Press(EKeys::Z); }, Is([](FTideMaker& T) { return T.Past.Num() == 3 && T.D.Water.size() > 3 && !T.D.bSquares; }) },
		{ TEXT("second_road"), 1.5f, [Tap, Drag] { Tap("Tool0")(); Tap("Lane1")(); Drag({ { 1400, 840 }, { 1260, 860 }, { 1180, 760 }, { 1090, 640 } })(); }, Is([](FTideMaker& T) { return T.D.Roads.size() == 2; }) },
		{ TEXT("settled"), 900.f, Calmly, Ready, false, true },
		{ TEXT("two_roads"), 2.f, [] {}, On(EPage::Bench) },
		{ TEXT("back_to_one"), 1.f, Tap("DropLane"), Is([](FTideMaker& T) { return T.D.Roads.size() == 1; }) },
		{ TEXT("too_short"), 1.f, Drag({ { 90, 500 }, { 200, 480 }, { 330, 500 } }), Is([](FTideMaker& T) { return !T.Troubles_().empty() && T.Troubles_()[0].bStops; }) },
		{ TEXT("cannot_play"), 1.f, Tap("MakerPlay"), On(EPage::Bench) },
		{ TEXT("whole_again"), 1.f, Keys({ EKeys::Z }), Is([](FTideMaker& T) { return T.D.Roads[0].size() > 6; }) },
		// A name, and a few rules
		{ TEXT("name"), 1.f, [this, Tap] { Tap("MakerName")(); for (const FKey& K : { EKeys::S, EKeys::O, EKeys::C, EKeys::K, EKeys::SpaceBar, EKeys::B, EKeys::A, EKeys::X, EKeys::BackSpace, EKeys::Y, EKeys::Enter }) Press(K); }, Is([](FTideMaker& T) { return T.D.Name == "Sock Bay"; }) },
		{ TEXT("rules"), 1.f, [this, Tap] { Tap("Tab4")(); Point("Dial1"); Press(EKeys::Left); Press(EKeys::Left); }, Is([](FTideMaker& T) { return T.D.Get(Tide::Dial::Waves) == 10; }) },
		{ TEXT("crowds"), 1.f, [Tap] { Tap("Tab2")(); Tap("Crowd1")(); }, Is([](FTideMaker& T) { return T.D.Invited == Tide::Crowds[1].Guests; }) },
		{ TEXT("robots"), 240.f, [] {}, Is([](FTideMaker& T) { return T.Judges.Done(); }), true, true },
		{ TEXT("share"), 1.f, Tap("Share"), [Maker, On, Code] { *Code = TideClip::Paste(); Tide::Draft Copy; return On(EPage::Share)() && Tide::ReadCode(TCHAR_TO_UTF8(**Code), Copy) == Tide::Reading::Good && Copy == Maker()->D; } },
		{ TEXT("shared"), 1.f, Tap("Done"), On(EPage::Bench) },
		// A game there, left and continued
		{ TEXT("play"), 2.f, Tap("MakerPlay"), Playing },
		{ TEXT("tower"), 1.5f, [this, Board, Move, Where]
		{
			auto* B = Board(); if (!B) return;
			Tide::Point Free{ 600, 500 }; float Best = 1.e9f;
			for (float X = 200; X < 1300; X += 20) for (float Y = 250; Y < 850; Y += 20) if (B->Game.Ground({ X, Y }) == Tide::Site::Clear && B->Game.From({ X, Y }) < Best) { Best = B->Game.From({ X, Y }); Free = { X, Y }; }
			Press(EKeys::One);
			Then([Move, Where, Free] { Move(Where(Free)); });
			Press(EKeys::LeftMouseButton);
		}, [Board, Playing] { return Playing() && Board()->Game.Built() == 1; } },
		{ TEXT("wave"), 4.f, Keys({ EKeys::SpaceBar }), [Board, Playing] { return Playing() && Board()->Game.State == Tide::Phase::Running; } },
		{ TEXT("left"), 1.5f, [this] { Press(EKeys::Escape); Then([this] { if (Menu->bAsking) Menu->Answer(true); }); }, On(EPage::Bench) },
		{ TEXT("shelf"), 1.5f, Keys({ EKeys::Escape }), On(EPage::Shelf) },
		{ TEXT("islands_again"), 1.5f, Keys({ EKeys::Escape }), [Board] { return Board() && Board()->bSetup && !Board()->Drawn() && Board()->Waiting().StartsWith(TEXT("Sock Bay")); } },
		{ TEXT("continued"), 2.f, [Tap] { Tide::Install(Tide::Pattern(3)); Tap("Continue")(); }, [Board, Playing] { return Playing() && Board()->Game.Built() == 1 && Tide::Installed().Name == "Sock Bay"; } },
		{ TEXT("won"), 600.f, End(true), [this, Board] { return Board() && Board()->Game.Finished() && Menu->Spots.MiddleOf("ShareWin").X > 0 && Menu->Spots.Is("ShareWin"); }, true, true },
		{ TEXT("proven"), 1.5f, Tap("Workbench"), Is([](FTideMaker& T) { return T.Mine.Num() == 1 && T.Mine[0].bProven; }) },
		// A friend's
		{ TEXT("nothing_to_paste"), 1.f, [Tap] { TideClip::Copy(TEXT("hello there")); Tap("PasteCode")(); }, On(EPage::Shelf) },
		{ TEXT("half_a_code"), 1.f, [Tap, Code] { TideClip::Copy(Code->Left(Code->Len() - 9)); Tap("PasteCode")(); }, On(EPage::Shelf) },
		{ TEXT("friend"), 1.5f, [Tap] { Tide::Draft Theirs = Tide::Surprise(4242); Theirs.By = "Somebody"; Theirs.bBoxes = true; Theirs.Knob[3] = 1; TideClip::Copy(UTF8_TO_TCHAR(Tide::WriteCode(Theirs).c_str())); Tap("PasteCode")(); }, On(EPage::Friend) },
		{ TEXT("kept"), 1.f, Tap("KeepIt"), Is([](FTideMaker& T) { return T.Mine.Num() == 2; }) },
		{ TEXT("friend_game"), 2.f, Tap("MakerPlay"), [Board, Playing] { return Playing() && Board()->Game.Life == 3; } },
		{ TEXT("lost"), 600.f, End(false), [this, Board] { return Board() && Board()->Game.Finished() && Menu->Spots.MiddleOf("ShareWin").X > 0; }, true, true },
		{ TEXT("home_again"), 1.5f, Tap("ShareWin"), On(EPage::Shelf) },
		// The same with a gamepad: a new island, a line with the pen, and off
		{ TEXT("pad_new"), 1.5f, [this] { Point("NewIsland"); Press(EKeys::Gamepad_FaceButton_Bottom); }, Is([](FTideMaker& T) { return T.Page == EPage::Bench && T.Mine.Num() == 3; }) },
		{ TEXT("pad_pen"), 1.f, [this, Maker] { Press(EKeys::Gamepad_FaceButton_Left); Then([Maker] { if (Maker()) Maker()->Pen = { 60, 500 }; }); Press(EKeys::Gamepad_FaceButton_Bottom); for (int I = 0; I < 9; ++I) Press(EKeys::Gamepad_DPad_Right); for (int I = 0; I < 9; ++I) Press(EKeys::Gamepad_DPad_Up); for (int I = 0; I < 20; ++I) Press(EKeys::Gamepad_DPad_Right); for (int I = 0; I < 16; ++I) Press(EKeys::Gamepad_DPad_Down); for (int I = 0; I < 9; ++I) Press(EKeys::Gamepad_DPad_Right); }, Is([](FTideMaker& T) { return T.bPen && T.bDown; }) },
		{ TEXT("pad_drawn"), 1.5f, Keys({ EKeys::Gamepad_FaceButton_Bottom }), Is([](FTideMaker& T) { return T.bPen && !T.bDown && T.Past.Num() == 1; }) },
		{ TEXT("pad_rules"), 1.f, [this] { Press(EKeys::Gamepad_FaceButton_Right); for (int I = 0; I < 4; ++I) Press(EKeys::Gamepad_RightShoulder); Press(EKeys::Gamepad_DPad_Down); Press(EKeys::Gamepad_DPad_Right); }, Is([](FTideMaker& T) { return !T.bPen && T.Tab == FTideMaker::ETab::Rules && T.D.Get(Tide::Dial::Hard) == 2; }) },
		{ TEXT("pad_play"), 2.f, Keys({ EKeys::Gamepad_Special_Right }), Playing },
		{ TEXT("pad_out"), 1.5f, Keys({ EKeys::Gamepad_FaceButton_Right }), On(EPage::Bench) },
	});
	// -TideLater leaves the drawing with the mouse out
	if (FParse::Param(FCommandLine::Get(), TEXT("TideLater")))
	{
		const int32 From = Stops.IndexOfByPredicate([](const FStop& S) { return S.Name == TEXT("line"); }), To = Stops.IndexOfByPredicate([](const FStop& S) { return S.Name == TEXT("name"); });
		if (From >= 0 && To > From) Stops.RemoveAt(From, To - From);
	}
}
