// The workbench for islands: drawing on the real one, the pages beside it, and the way to friends. What a drawing means is in TideMaker.cpp.
#include "TideMakerShow.h"
#include "TideArt.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "RoundController.h"
#include "TowerSigns.h"
#include "TunePanel.h"
#include "Dom/JsonObject.h"

using namespace Sign;
using namespace TideArt;

namespace TideMakerLocal
{
	FString Uni(const char* Text) { return FString(UTF8_TO_TCHAR(Text)); }
	FString Uni(const std::string& Text) { return FString(UTF8_TO_TCHAR(Text.c_str())); }
	std::string Plain(const FString& Text) { return std::string(TCHAR_TO_UTF8(*Text)); }
	FName Numbered(const TCHAR* Word, int N) { return FName(*FString::Printf(TEXT("%s%d"), Word, N)); }
	const TCHAR* const Grades[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
	const TCHAR* const Signs[] = { TEXT("Crowds"), TEXT("Strong"), TEXT("Slow"), TEXT("Flyers"), TEXT("Far"), TEXT("Helpers"), TEXT("XP") };
	/** A maker can put down all of them but the one for helpers, which gives nothing on the ground. */
	const int Sorts[] = { Tide::ForCrowds, Tide::ForStrong, Tide::ForSlow, Tide::ForFlyers, Tide::ForFar, Tide::ForXp };
	void SortSign(const FPainter& P, int Sort, FVector2f C, float R)
	{
		if (Sort < TowerSigns::Count) { TowerSigns::Draw(P, Sort, C, R); return; }
		P.Circle(C, R, Hex(0x9A6410), R * .15f, Ink); P.Star(C, R * .68f, Mustard);
	}
	FString ValueOf(const Tide::Draft& Of, Tide::Dial Which)
	{
		const Tide::DialKind& K = Tide::DialOf(Which);
		const int V = Of.Get(Which);
		if (Which == Tide::Dial::Hard) return Grades[FMath::Clamp(V, 0, 3)];
		if (V == 0 && K.Word) return Uni(K.Word);
		if (Which == Tide::Dial::Bosses && V == 1) return TEXT("Every wave");
		return Number(V) + Uni(K.Unit);
	}
	int Ones(unsigned Bits) { return FMath::CountBits64(uint64(Bits)); }
	/** What a key writes into a name, or nothing. */
	TCHAR LetterOf(const FKey& Key, bool bBig)
	{
		const FString K = Key.GetFName().ToString();
		if (K.Len() == 1 && FChar::IsAlpha(K[0])) return bBig ? FChar::ToUpper(K[0]) : FChar::ToLower(K[0]);
		static const TCHAR* const Digits[] = { TEXT("Zero"), TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four"), TEXT("Five"), TEXT("Six"), TEXT("Seven"), TEXT("Eight"), TEXT("Nine") };
		for (int I = 0; I < 10; ++I) if (K == Digits[I] || K == FString(TEXT("NumPad")) + Digits[I]) return TCHAR('0' + I);
		if (Key == EKeys::SpaceBar) return TEXT(' ');
		if (K == TEXT("Hyphen") || K == TEXT("Subtract")) return TEXT('-');
		if (K == TEXT("Apostrophe") || K == TEXT("Quote")) return TEXT('\'');
		if (K == TEXT("Period")) return TEXT('.');
		if (K == TEXT("Comma")) return TEXT(',');
		return 0;
	}
	const FLinearColor Lane_[] = { FLinearColor(1.f, .55f, .05f), FLinearColor(.05f, .62f, .9f), FLinearColor(.9f, .18f, .45f) };
}
using namespace TideMakerLocal;

// ---------------------------------------------------------------- what there is

FTideMaker::FTideMaker(FTideBoard& Of) : Board(Of)
{
	Luck = unsigned(FMath::RandRange(1, 1000000));
	Load();
}

void FTideMaker::Load()
{
	FSafeFile::EFound Found;
	const TSharedRef<FJsonObject> Data = File.Load(Found);
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	// The file holds the same codes that friends send, and goes through the same checks.
	if (Data->TryGetArrayField(TEXT("Islands"), List)) for (const TSharedPtr<FJsonValue>& V : *List)
	{
		Tide::Draft One;
		if (Mine.Num() < MostMine && V.IsValid() && Tide::ReadCode(Plain(V->AsString()), One, true) == Tide::Reading::Good) Mine.Add(One);
	}
	Data->TryGetNumberField(TEXT("Picked"), Picked);
	Picked = FMath::Clamp(Picked, 0, FMath::Max(0, Mine.Num() - 1));
}

void FTideMaker::Keep()
{
	KeepIn = 0;
	if (Mine.IsValidIndex(Here) && !D.Roads.empty() && Page != EPage::Friend) Mine[Here] = D;
	TArray<TSharedPtr<FJsonValue>> List;
	for (const Tide::Draft& One : Mine) if (const std::string C = Tide::WriteCode(One); !C.empty()) List.Add(MakeShared<FJsonValueString>(Uni(C)));
	const TSharedRef<FJsonObject> Data = MakeShared<FJsonObject>();
	Data->SetArrayField(TEXT("Islands"), List);
	Data->SetNumberField(TEXT("Picked"), Picked);
	if (!File.Save(Data)) Say(TEXT("Could not save it. Is the disk full?"));
}

/** The island that stands in the world while the page is open. */
void FTideMaker::Stand(const Tide::Draft& What)
{
	Board.Island = Tide::Homemade;
	if (!(What == Tide::Installed()) || !Tide::Drawings) Tide::Install(What);
}

void FTideMaker::Open(SMenuScreens& M)
{
	if (Board.Island != Tide::Homemade) { WasIsland = Board.Island; WasLevel = Board.Level; }
	Board.View = FTideBoard::EView::Maker;
	if (!Mine.Num())
	{
		Tide::Draft First = Tide::Pattern(0); First.Name = "My island";
		Mine.Add(First); Edit(0);
		Say(TEXT("Draw right on the island. Start in the sea, end where the tank goes."));
		SaidFor = 12;
		M.Spots.Focus("Canvas");
		return;
	}
	Enter(EPage::Shelf); M.PageAt = M.Now; M.Spots.Focus(Numbered(TEXT("Mine"), Picked));
}

void FTideMaker::Enter(EPage To)
{
	if (Page == EPage::Bench && To != EPage::Bench) Keep();
	Page = To; Typing = 0; bPen = bDown = bMouse = false; Stroke.clear(); HeldRoad = HeldCorner = -1; HandNo = 0; Choosing = -1; Hint.Reset(); SaidFor = 0;
	if (To == EPage::Shelf) { bLooked = false; if (Mine.IsValidIndex(Picked)) Stand(Mine[Picked]); }
}

void FTideMaker::Edit(int Which)
{
	if (!Mine.IsValidIndex(Which)) return;
	Enter(EPage::Bench);
	// Everybody who may come and everything that may be built has its picture on the pages there.
	for (const int Type : Tide::Guests) PictureStart(RiderArt(Type));
	for (int I = 0; I < Tide::Riders; ++I) if (Tide::Visitors[I].Is(Tide::Chief)) PictureStart(RiderArt(I));
	for (int I = 0; I < Tide::Kinds; ++I) PictureStart(Art(I));
	Here = Picked = Which; D = Mine[Which]; Past.Reset(); Lane = 0; Tab = ETab::Draw; Tool = ETool::Draw;
	Settle();
}

// ---------------------------------------------------------------- changing it

void FTideMaker::Remember(const Tide::Draft& What)
{
	Past.Add(What);
	if (Past.Num() > 60) Past.RemoveAt(0);
}

void FTideMaker::Remember()
{
	Remember(D);
}

void FTideMaker::Change(TFunctionRef<void(Tide::Draft&)> Do)
{
	Tide::Draft Next = D;
	Do(Next); Tide::Mend(Next);
	if (Next == D) return;
	Remember();
	D = MoveTemp(Next);
	Settle();
}

/** The roads as they are drawn, from the corners. */
void FTideMaker::Lay()
{
	Laid.clear();
	for (const auto& R : D.Roads) { Laid.emplace_back(); Laid.back().Lay(R); }
}

/** After every change: what is wrong with it, and the real island. */
void FTideMaker::Settle()
{
	const bool bSame = Mine.IsValidIndex(Here) && Mine[Here] == D;
	if (!bSame) D.bProven = false;
	Lay();
	Troubles = Tide::Worries(D);
	Lane = FMath::Clamp(Lane, 0, FMath::Min(int(D.Roads.size()), Tide::Draft::MostRoads - 1));
	if (!D.Roads.empty()) Stand(D);
	Since = 0; if (!bSame) KeepIn = 2;
}

void FTideMaker::Undo(SMenuScreens& M)
{
	if (!Past.Num()) { M.Shake("MakerUndo"); return; }
	D = Past.Pop(); Settle();
	M.Sound(TEXT("ui_back"), 2);
}

bool FTideMaker::Stops() const
{
	for (const Tide::Worry& W : Troubles) if (W.bStops) return true;
	return false;
}

void FTideMaker::TurnDial(SMenuScreens& M, Tide::Dial Which, int Way)
{
	const int Many = int(Tide::DialOf(Which).Values.size()), To = D.Knob[int(Which)] + Way;
	if (To < 0 || To >= Many) { M.Shake(Numbered(TEXT("Dial"), int(Which))); return; }
	Change([&](Tide::Draft& N) { N.Knob[int(Which)] = To; });
	M.Sound(TEXT("ui_click"), 3);
}

// ---------------------------------------------------------------- the hand on the island

TOptional<FBox2f> FTideMaker::Room() const
{
	if (Page == EPage::Bench || Page == EPage::Friend || (Page == EPage::Share && CameFrom != EPage::Shelf)) return FBox2f(FVector2f(20, 112), FVector2f(1440, 965));
	return FBox2f(FVector2f(400, 112), FVector2f(1330, 745)); // between the signs, the cards and the plate
}

FVector2f FTideMaker::Spot(const SMenuScreens& M, Tide::Point Place) const
{
	return FTideBoard::Eye ? FTideBoard::Eye->Spot(Place) : FVector2f(Place.X + (M.W - 1920) * .5f, Place.Y);
}
Tide::Point FTideMaker::Below(const SMenuScreens& M) const
{
	return FTideBoard::Eye ? FTideBoard::Eye->Under(M.MouseAt) : Tide::Point{ M.MouseAt.X - (M.W - 1920) * .5f, M.MouseAt.Y };
}
bool FTideMaker::OnIsland(const SMenuScreens& M) const
{
	return Page == EPage::Bench && M.MouseAt.X < (M.W - 1920) * .5f + 1448 && M.MouseAt.Y > 112 && M.MouseAt.Y < 968;
}

/** The hand comes down at Pen. */
void FTideMaker::Begin(SMenuScreens& M)
{
	if (bDown) return;
	bDown = true; Was = D; Stroke.clear(); HeldRoad = HeldCorner = -1;
	const float Near = 46;
	if (Tool == ETool::Draw) Stroke.push_back(Pen);
	else if (Tool == ETool::Bend)
	{
		if (!Tide::CornerAt(D, Pen, Near, HeldRoad, HeldCorner))
			for (int R = 0; R < int(Laid.size()) && HeldCorner < 0; ++R)
				if (Laid[size_t(R)].From(Pen) < Near && Tide::AddCorner(D, R, Pen) && !Tide::CornerAt(D, Pen, Near, HeldRoad, HeldCorner)) HeldCorner = -1;
		if (HeldCorner < 0) { D = Was; bDown = false; Say(TEXT("Take hold of the road. Pull anywhere, or at one of the dots.")); }
		else { Grip = D; M.Sound(TEXT("ui_click"), 3); }
	}
	else if (Tool == ETool::Square)
	{
		bDown = false;
		const int What = Sort;
		const Tide::Point To = Pen;
		const auto Count = D.Squares.size();
		Change([What, To](Tide::Draft& N) { Tide::Mark(N, To, What); });
		M.Sound(D.Squares.size() == Count ? TEXT("ui_back") : TEXT("ui_click"), 2);
	}
	else Go(M);
}

/** And moves to Pen. */
void FTideMaker::Go(SMenuScreens& M)
{
	if (!bDown) return;
	if (Tool == ETool::Draw) { if (Stroke.empty() || Tide::Distance(Stroke.back(), Pen) > 7) { if (Stroke.size() < 4000) Stroke.push_back(Pen); } }
	else if (Tool == ETool::Bend) { if (HeldCorner >= 0) { D = Grip; Tide::MoveCorner(D, HeldRoad, HeldCorner, Pen); } } // always from where it was taken, or it would pull along every corner and wipe out every pond it passes
	else if (Tool == ETool::Pond)
	{
		// Pulled along, ponds become a river.
		const float R = Tide::WaterSizes[Wet];
		if (!Stroke.empty() && Tide::Distance(Stroke.back(), Pen) < R * 1.15f) return;
		if (Tide::AddWater(D, Pen, Wet)) { Stroke.push_back(Pen); M.Sound(TEXT("ui_hop"), 6); }
		else if (Stroke.empty()) { Stroke.push_back(Pen); Say(int(D.Water.size()) >= Tide::Draft::MostWater ? TEXT("That's all the water there is.") : TEXT("Not here. The tank likes its water inside.")); }
	}
	else if (Tool == ETool::Rubber) Rub(M);
}

void FTideMaker::Rub(SMenuScreens& M)
{
	int R = -1, C = -1;
	const auto Count = [this] { size_t N = D.Water.size() + D.Squares.size(); for (const auto& One : D.Roads) N += One.size(); return N; };
	const size_t Had = Count();
	for (const Tide::Square& Q : D.Squares) if (D.bSquares && Tide::Distance(Q.At, Pen) < 40) { Tide::Mark(D, Q.At, Q.Kind); break; }
	if (Count() == Had) Tide::DropWater(D, Pen);
	// A corner only goes when it's hit well, or a river could hardly be rubbed out below a bridge.
	if (Count() == Had && Tide::CornerAt(D, Pen, 30, R, C)) Tide::DropCorner(D, R, C);
	if (Count() != Had) M.Sound(TEXT("ui_back"), 2);
}

/** The hand goes up. */
void FTideMaker::End(SMenuScreens& M)
{
	if (!bDown) return;
	bDown = false;
	if (Tool == ETool::Draw)
	{
		float Long = 0;
		for (size_t I = 1; I < Stroke.size(); ++I) Long += Tide::Distance(Stroke[I-1], Stroke[I]);
		if (Long < 120) Say(bPen ? TEXT("Press once to start, draw with the stick or the arrows, and press again to finish.") : TEXT("Hold the button down and draw a line, from the sea to the tank."));
		else
		{
			Tide::Draft Next = D;
			const int Made = Tide::Trace(Next, Stroke, Lane < int(D.Roads.size()) ? Lane : -1);
			if (Made < 0) { Say(TEXT("That didn't become a road. Try a longer line.")); M.Sound(TEXT("ui_back"), 2); }
			else
			{
				Tide::Mend(Next); Remember(D); D = Next; Lane = Made; Settle();
				M.Sound(TEXT("tower_build"), 3);
				if (!Troubles.size()) Say(TEXT("There's your island. Try it, or pull the road where you want it."));
			}
		}
		Stroke.clear();
		return;
	}
	Stroke.clear(); HeldRoad = HeldCorner = -1;
	Tide::Mend(D);
	if (!(D == Was)) { Remember(Was); Settle(); } else D = Was;
}

void FTideMaker::Moved(SMenuScreens& M)
{
	if (Page != EPage::Bench) return;
	if (bMouse || OnIsland(M)) { bPen = false; Pen = Below(M); }
	if (bMouse) Go(M);
}

void FTideMaker::LetGo(SMenuScreens& M)
{
	if (!bMouse) return;
	Pen = Below(M); Go(M); End(M);
	bMouse = false;
}

// ---------------------------------------------------------------- keys

void FTideMaker::Write(SMenuScreens& M, int What)
{
	Typing = What; Typed = Uni(What == 1 ? D.Name : D.By);
	if (Typed == TEXT("My island")) Typed.Reset();
	M.Sound(TEXT("ui_click"), 3);
}

void FTideMaker::Written(SMenuScreens& M, bool bKeep)
{
	const int What = Typing;
	Typing = 0;
	if (!bKeep) { M.Sound(TEXT("ui_back"), 2); return; }
	const std::string Text = Tide::CleanName(Plain(Typed), What == 1 ? Tide::Draft::MostLetters : 16);
	const bool bProven = D.bProven;
	// Another name doesn't make it another island.
	Change([&](Tide::Draft& N) { (What == 1 ? N.Name : N.By) = Text; });
	D.bProven = bProven;
	if (Page == EPage::Share) ShowCode(M);
	M.Sound(TEXT("ui_click"), 3);
}

bool FTideMaker::Press(SMenuScreens& M, FKey Key, bool bRepeat)
{
	if (Typing)
	{
		if (Key == EKeys::LeftMouseButton || Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom) Written(M, true);
		else if (Key == EKeys::Escape || Key == EKeys::RightMouseButton || Key == EKeys::Gamepad_FaceButton_Right) Written(M, false);
		else if (Key == EKeys::BackSpace) Typed = Typed.LeftChop(1);
		else if (const TCHAR C = LetterOf(Key, TideClip::Shift() || Typed.IsEmpty() || Typed.EndsWith(TEXT(" "))); C && Typed.Len() < (Typing == 1 ? Tide::Draft::MostLetters : 16)) Typed.AppendChar(C);
		return true;
	}
	if (TideClip::Ctrl() && Key == EKeys::V && !bRepeat) { Paste(M); return true; }
	if (TideClip::Ctrl() && Key == EKeys::C && !bRepeat && Page != EPage::Friend) { if (Page == EPage::Shelf && !Mine.IsValidIndex(Picked)) return true; ShowCode(M); return true; }
	const FVector2f Way = Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
		: Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
	if (!Way.IsZero()) return Step(M, Way);
	if (bRepeat) return false;
	const bool bGo = Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::Gamepad_FaceButton_Bottom, bBack = Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right;
	if (bBack && Page == EPage::Bench)
	{
		// First what is in the hand, then the pen, then the page.
		if (bDown) { bDown = bMouse = false; Stroke.clear(); D = Was; HeldRoad = HeldCorner = -1; Lay(); M.Sound(TEXT("ui_back"), 2); return true; }
		if (bPen) { bPen = false; M.Spots.Focus("Tab0"); M.Sound(TEXT("ui_back"), 2); return true; }
		if (Choosing >= 0) { Choosing = -1; return true; }
		if (HandNo) { HandNo = 0; M.Spots.Focus("ByHand"); return true; }
	}
	if (bBack || (Key == EKeys::RightMouseButton && !OnIsland(M))) { Back(M); return true; }
	if (bGo && M.On("Canvas"))
	{
		if (!bPen) { bPen = true; M.Sound(TEXT("ui_click"), 3); if (Pen.X < 80 || Pen.X > 1400) Pen = { 740, 544 }; return true; }
		if (bDown) End(M); else Begin(M);
		return true;
	}
	if (Page != EPage::Bench) return false;
	if (Key == EKeys::LeftMouseButton && OnIsland(M))
	{
		bPen = false; Pen = Below(M); bMouse = true;
		M.Spots.Focus("Canvas");
		Begin(M);
		return true;
	}
	if (Key == EKeys::RightMouseButton)
	{
		if (bDown) return true;
		// The right button rubs out, whatever is in the hand.
		Pen = Below(M); Was = D; Rub(M); Tide::Mend(D);
		if (!(D == Was)) { Remember(Was); Settle(); }
		return true;
	}
	if (Key == EKeys::Z || Key == EKeys::Gamepad_LeftTrigger) { if (!bDown) Undo(M); return true; }
	if (Key == EKeys::Gamepad_Special_Right) { Play(M); return true; }
	if (Key == EKeys::Gamepad_Special_Left) { ShowCode(M); return true; }
	if (Key == EKeys::Tab || Key == EKeys::Gamepad_FaceButton_Left) { if (!bDown) { bPen = !bPen; M.Spots.Focus(bPen ? "Canvas" : "Tab0"); M.Sound(TEXT("ui_click"), 3); } return true; }
	const int Turns = Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder ? -1 : Key == EKeys::E || Key == EKeys::Gamepad_RightShoulder ? 1 : 0;
	if (Turns && !bDown)
	{
		// With the pen on the island they go through what it can do, otherwise through the pages.
		if (bPen) Tool = ETool((int(Tool) + Turns + 5) % 5);
		else { Tab = ETab((int(Tab) + Turns + 5) % 5); HandNo = 0; Choosing = -1; M.Spots.Focus(Numbered(TEXT("Tab"), int(Tab))); }
		M.Sound(TEXT("ui_click"), 3);
		return true;
	}
	static const FKey Digits[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five };
	for (int I = 0; I < 5; ++I) if (Key == Digits[I] && !bDown) { Tab = ETab::Draw; HandNo = 0; Tool = ETool(I); M.Sound(TEXT("ui_click"), 3); return true; }
	return false;
}

bool FTideMaker::Step(SMenuScreens& M, FVector2f Way)
{
	if (Typing) return true;
	if (Page == EPage::Bench && bPen)
	{
		const FVector2f Stick = M.Owner.IsValid() ? FVector2f(M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)) : FVector2f::ZeroVector;
		if (Stick.Size() > .3f) return true; // it glides, in Update
		Pen = { FMath::Clamp(Pen.X + Way.X * 24, 40.f, 1440.f), FMath::Clamp(Pen.Y + Way.Y * 24, 120.f, 1050.f) };
		Go(M);
		return true;
	}
	if (Way.X != 0) if (const TFunction<void(int)>* Turned = Rows.Find(M.Spots.Current)) { const TFunction<void(int)> Now = *Turned; Now(Way.X > 0 ? 1 : -1); return true; }
	return false;
}

void FTideMaker::Stroll(float Dt)
{
	if (WalksOn != Tide::Grounds)
	{
		WalksOn = Tide::Grounds; Walk = Tide::Match();
		Walk.Begin(Tide::Homemade, 0, 0, 7);
		Walk.Tune.Invincible = Walk.Endless = true;
		Rest = .5f; NextWho = 0;
	}
	if (Walk.State == Tide::Phase::Ready)
	{
		if ((Rest -= Dt) > 0) return;
		// A few of everybody who may come, one kind after the other.
		const unsigned Who = Tide::Installed().Invited;
		int Type = Tide::Surfer;
		for (int I = 0; I < Tide::GuestKinds; ++I) if (const int K = (NextWho + I) % Tide::GuestKinds; Who >> K & 1) { Type = Tide::Guests[K]; NextWho = K + 1; break; }
		Walk.Wave = 0;
		for (int& I : Walk.Three) I = -1;
		Walk.Only(Type, 9); Rest = 1;
	}
	Walk.Advance(FMath::Min(Dt, .1f) * 1.5f);
}

void FTideMaker::Update(SMenuScreens& M, float Dt)
{
	SaidFor -= Dt; Since += Dt;
	if (Board.Island == Tide::Homemade) Stroll(Dt);
	if (KeepIn > 0 && (KeepIn -= Dt) <= 0) Keep();
	if (Page == EPage::Shelf && !bLooked)
	{
		// Somebody has just copied a code: then it's the first thing to offer.
		bLooked = true;
		Tide::Draft Other;
		bCopied = Tide::ReadCode(Plain(TideClip::Paste().Left(20000)), Other) == Tide::Reading::Good && !Mine.ContainsByPredicate([&](const Tide::Draft& One) { return One == Other; });
	}
	if (Page != EPage::Bench) return;
	if (bPen && M.Owner.IsValid())
	{
		const FVector2f Stick(M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
		if (Stick.Size() > .2f)
		{
			Pen = { FMath::Clamp(Pen.X + Stick.X * Stick.Size() * 620 * Dt, 40.f, 1440.f), FMath::Clamp(Pen.Y + Stick.Y * Stick.Size() * 620 * Dt, 120.f, 1050.f) };
			Go(M);
		}
	}
	// Robots try it while nobody draws.
	if (bTries && !bDown && Since > .5f && !Stops() && Tide::Installed() == D) { Judges.Games = Robots; Judges.Work(FMath::Clamp(Dt * 180.f, 2.f, 40.f)); }
}

// ---------------------------------------------------------------- ways in and out

void FTideMaker::Back(SMenuScreens& M)
{
	M.Sound(TEXT("ui_back"), 2);
	if (Page == EPage::Share) { Enter(CameFrom); if (Page == EPage::Bench) Settle(); M.Spots.Focus("Share"); return; }
	if (Page == EPage::Bench || Page == EPage::Friend) { Enter(EPage::Shelf); M.PageAt = M.Now; M.Spots.Focus(Numbered(TEXT("Mine"), Picked)); return; }
	Keep();
	Board.Island = WasIsland; Board.Level = WasLevel; Board.View = FTideBoard::EView::Islands;
	M.Spots.Focus("Maker");
}

void FTideMaker::Play(SMenuScreens& M)
{
	const Tide::Draft& What = Page == EPage::Friend ? Guest : Page == EPage::Shelf && Mine.IsValidIndex(Picked) ? Mine[Picked] : D;
	for (const Tide::Worry& W : Tide::Worries(What)) if (W.bStops)
	{
		M.Shake("MakerPlay"); Say(Uni(W.Text)); M.Sound(TEXT("ui_back"), 2);
		return;
	}
	if (Page == EPage::Bench) Keep();
	Stand(What);
	M.Sound(TEXT("ui_click"), 3);
	Board.Begin(Tide::Homemade, 0);
}

void FTideMaker::Recognise()
{
	const Tide::Draft& Now = Tide::Installed();
	const bool bKept = Mine.ContainsByPredicate([&Now](const Tide::Draft& One) { return One == Now; }); // a friend's island that was kept is one of their own now
	if (Page == EPage::Friend ? Guest == Now && !bKept : Page == EPage::Shelf ? Mine.IsValidIndex(Picked) && Mine[Picked] == Now : D == Now) return;
	const int At = Mine.IndexOfByPredicate([&Now](const Tide::Draft& One) { return One == Now; });
	if (At != INDEX_NONE) { Page = EPage::Shelf; Picked = At; } else { Page = EPage::Friend; Guest = Now; }
}

int FTideMaker::Waits() const
{
	if ((Page != EPage::Friend && (Page != EPage::Shelf || !Mine.IsValidIndex(Picked))) || !Board.Kept.StartsWith(TEXT("*"))) return 0;
	// It may have been won since, and the code says that too.
	const FString Code = Board.Also(TEXT("island"));
	Tide::Draft One = Page == EPage::Friend ? Guest : Mine[Picked]; One.bProven = false;
	if (Code != Uni(Tide::WriteCode(One))) { One.bProven = true; if (Code != Uni(Tide::WriteCode(One))) return 0; }
	TArray<FString> Bits;
	Board.Kept.ParseIntoArray(Bits, TEXT("|"));
	return Bits.Num() < 10 ? 0 : FCString::Atoi(*Bits[2]) + 1;
}

void FTideMaker::Won()
{
	Recognise();
	for (Tide::Draft& One : Mine) if (One == Tide::Installed()) One.bProven = true;
	if (D == Tide::Installed()) D.bProven = true;
	if (Page != EPage::Friend) Keep();
}

void FTideMaker::ShowCode(SMenuScreens& M)
{
	if (Page == EPage::Shelf) { if (!Mine.IsValidIndex(Picked)) return; Here = Picked; D = Mine[Picked]; Settle(); KeepIn = 0; }
	if (Stops()) { M.Shake("Share"); for (const Tide::Worry& W : Troubles) if (W.bStops) Say(Uni(W.Text)); return; }
	if (Page != EPage::Share) { const EPage Old = Page; Enter(EPage::Share); CameFrom = Old; }
	if (Mine.IsValidIndex(Here)) Mine[Here] = D;
	Letters = Uni(Tide::WriteCode(D));
	TideClip::Copy(FString::Printf(TEXT("%s: an island for Wipeout Buggy's tower defense. Copy this and paste it under Your islands.\n%s"), *Uni(D.Name), *Letters));
	M.Sound(TEXT("ui_click"), 3); M.Spots.Focus("Done");
}

void FTideMaker::Paste(SMenuScreens& M)
{
	Tide::Draft Other;
	const Tide::Reading R = Tide::ReadCode(Plain(TideClip::Paste().Left(20000)), Other);
	if (R != Tide::Reading::Good)
	{
		M.Shake("PasteCode"); M.Sound(TEXT("ui_back"), 2);
		Say(R == Tide::Reading::NoCode ? TEXT("There's no island in what you copied. Codes begin with ISLE.") : R == Tide::Reading::Newer ? TEXT("This island is from a newer version of the game. Update it first.")
			: R == Tide::Reading::Unplayable ? TEXT("Nobody can play this island. Ask for another one.") : TEXT("Some of this code is missing. Copy all of it, from ISLE to the end."));
		return;
	}
	if (Page == EPage::Bench) Keep();
	Enter(EPage::Friend);
	Guest = Other; Stand(Guest); bCopied = false;
	M.Sound(TEXT("unlock_new")); M.Spots.Focus("MakerPlay");
}

// ---------------------------------------------------------------- pieces

bool FTideMaker::Chip(SMenuScreens& M, const FPainter& P, FName Id, FVector2f At, FVector2f Size, const FString& Text, bool bOn, TFunction<void()> Act, float Px)
{
	const bool bHere = M.On(Id);
	if (bHere) P.FocusRing(At, Size, 14);
	P.Plate(bOn ? EPlate::Mustard : EPlate::Cream, At + FVector2f(M.ShakeOf(Id), 0), Size);
	if (!Text.IsEmpty()) Fitted(P, Text, At + FVector2f(Size.X * .5f, Size.Y * .5f - Px * .68f), Size.X - 26, EFont::ExtraBold, Px, Ink);
	M.Add(Id, At, Size, [this, &M, Does = MoveTemp(Act)] { M.Sound(TEXT("ui_click"), 3); Does(); }, true);
	return bHere;
}

bool FTideMaker::Tick(SMenuScreens& M, const FPainter& P, FName Id, FVector2f At, const TCHAR* Text, bool bOn, TFunction<void()> Act)
{
	const FVector2f Size(404, 50), Box = At + FVector2f(10, 9);
	const bool bHere = M.On(Id);
	if (bHere) P.FocusRing(At, Size, 14);
	P.Fill(At, Size, Hex(0x0E1B28, .5f), 14);
	P.Fill(Box, { 32, 32 }, bOn ? Mustard : Hex(0x5B7288), 8);
	if (bOn) P.Line({ Box + FVector2f(7, 17), Box + FVector2f(14, 24), Box + FVector2f(26, 8) }, Ink, 5);
	Fitted(P, Text, At + FVector2f(56, 9), Size.X - 70, EFont::ExtraBold, 24, bOn ? Mustard : Cream, EAlign::Left);
	M.Add(Id, At, Size, [this, &M, Does = MoveTemp(Act)] { M.Sound(TEXT("ui_click"), 3); Does(); }, true);
	return bHere;
}

/** A name, its value, and an arrow on both sides. The mouse hits an arrow, keys and sticks turn the whole row. */
void FTideMaker::RowOf(SMenuScreens& M, const FPainter& P, FName Id, FVector2f At, float Wide, const FString& Words, const FString& Value, TFunction<void(int)> Turned, bool bUsual)
{
	const float High = 46, Arrows = Wide * .46f, X = At.X + Wide - Arrows;
	if (M.On(Id)) P.FocusRing(At, { Wide, High }, 14);
	P.Fill(At, { Wide, High }, Hex(0x0E1B28, .5f), 14);
	Fitted(P, Words, At + FVector2f(14, 8), Wide - Arrows - 20, EFont::ExtraBold, 23, Cream, EAlign::Left);
	const float Off = M.ShakeOf(Id);
	for (const int Way : { -1, 1 })
	{
		const FVector2f Corner(Way < 0 ? X : At.X + Wide - 42, At.Y + 2), C = Corner + FVector2f(21, 21);
		P.Fill(Corner, { 42, 42 }, Teal, 12);
		P.Shape({ C + FVector2f(Way * 9.f, 0), C + FVector2f(-Way * 6.f, -10), C + FVector2f(-Way * 6.f, 10) }, Cream);
	}
	Fitted(P, Value, { X + Arrows * .5f + Off, At.Y + 8 }, Arrows - 92, EFont::Black, 24, bUsual ? Cream : Mustard);
	Rows.Add(Id, Turned);
	M.Add(Id, At, { Wide, High }, [&M, Turns = MoveTemp(Turned), X, Arrows] { Turns(M.MouseAt.X > X && M.MouseAt.X < X + Arrows * .5f ? -1 : 1); }, true);
}

void FTideMaker::DialRow(SMenuScreens& M, const FPainter& P, Tide::Dial Which, FVector2f At, float Wide)
{
	const Tide::DialKind& K = Tide::DialOf(Which);
	const FName Id = Numbered(TEXT("Dial"), int(Which));
	if (M.On(Id)) Hint = Uni(K.Line);
	RowOf(M, P, Id, At, Wide, Uni(K.Name), ValueOf(D, Which), [this, &M, Which](int Way) { TurnDial(M, Which, Way); }, D.Knob[int(Which)] == K.Usual);
}

/** A small picture of a drawing, 318 by 226 at scale 1, as on the island page. */
void FTideMaker::Little(const FPainter& P, const Tide::Draft& What, FVector2f At, float Scale)
{
	const FString Key = Uni(Tide::WriteCode(What));
	FTiny* T = Tiny.Find(Key);
	if (!T)
	{
		if (Tiny.Num() > 120) Tiny.Reset();
		FTiny New; New.Land = Tide::LandOf(What);
		for (const auto& R : What.Roads) { New.Roads.emplace_back(); New.Roads.back().Lay(R); }
		T = &Tiny.Add(Key, MoveTemp(New));
	}
	const Tide::Look& Paint_ = Tide::Islands[Tide::DressOf(What.Look)].Paint;
	P.Fill(At, FVector2f(318, 226) * Scale, Hex(Paint_.Sea), 16 * FMath::Min(1.f, Scale * 1.5f));
	const float Z = .215f * Scale;
	const FVector2f Move = At + FVector2f(7, 41 - .215f * 177) * Scale;
	const auto On = [&](Tide::Point Q) { return Move + FVector2f(Q.X, Q.Y) * Z; };
	for (const float Grow : { 6.f, -22.f })
	{
		const FLinearColor Color = Hex(Grow > 0 ? Paint_.Sand : Paint_.Lawn);
		if (T->Land.empty()) P.Fill(Move + FVector2f(79 - Grow, 118 - Grow) * Z, FVector2f(1323 + 2 * Grow, 852 + 2 * Grow) * Z, Color, (132 + Grow) * Z);
		for (const Tide::Strip& S : T->Land) Ribbon(P, { On(S.A), On(S.B) }, 2 * (S.Radius + Grow) * Z, Color);
	}
	for (const Tide::Pool& W : What.Water) P.Circle(On(W.At), W.Radius * Z, Hex(Paint_.Shore));
	for (const bool bRim : { true, false }) for (const Tide::Trail& R : T->Roads)
	{
		TArray<FVector2f> Path;
		for (const Tide::Point N : R.Nodes) Path.Add(On(N));
		Ribbon(P, Path, (bRim ? 18 : 12) * Scale, bRim ? Ink : Hex(Paint_.Sand));
	}
	if (T->Roads.size()) P.Circle(On(T->Roads[0].Nodes.back()), 13 * Scale, Teal, 3, Ink);
}

void FTideMaker::NamePlate(SMenuScreens& M, const FPainter& P, FName Id, int What, FVector2f At, FVector2f Size)
{
	const bool bNow = Typing == What;
	if (M.On(Id) || bNow) P.FocusRing(At, Size);
	P.Plate(bNow ? EPlate::Cream : EPlate::Navy, At, Size);
	FString Words = bNow ? Typed : Uni(What == 1 ? D.Name : D.By);
	if (bNow && FMath::Fmod(float(M.Now), 1.f) < .55f) Words += TEXT("|");
	if (!bNow && Words.IsEmpty()) Words = TEXT("Who made it?");
	const float Px = FMath::Min(40.f, Size.Y * .55f);
	Fitted(P, Words, At + FVector2f(Size.X * .5f, Size.Y * .5f - Px * .66f), Size.X - 40, EFont::Sign, Px, bNow ? Ink : Mustard);
	M.Add(Id, At, Size, [this, &M, What] { Write(M, What); }, true);
	if (M.On(Id) && !bNow) Hint = What == 1 ? TEXT("Press it to give it a name.") : TEXT("Your name goes along with the code.");
}

/** What makes this island different from a usual one, a line each. */
TArray<FString> FTideMaker::Special(const Tide::Draft& What)
{
	TArray<FString> All;
	for (int I = 1; I < Tide::Dials; ++I)
	{
		if (I == int(Tide::Dial::Waves) || What.Knob[I] == Tide::DialOf(Tide::Dial(I)).Usual) continue;
		const FString Value = ValueOf(What, Tide::Dial(I));
		All.Add(FString::Printf(TEXT("%s: %s"), *Uni(Tide::DialOf(Tide::Dial(I)).Name), *(FChar::IsAlpha(Value[0]) ? Value.ToLower() : Value)));
	}
	if (What.bNonstop) All.Add(TEXT("No breaks between waves"));
	if (What.bBoxes) All.Add(TEXT("Every fifth one hides in a box"));
	if (What.bPure) All.Add(TEXT("No crates, prizes, races, backwash or selling"));
	if (What.bApart) All.Add(TEXT("No merging"));
	if (const int N = Ones(What.Towers); N < Tide::Kinds) All.Add(FString::Printf(TEXT("Only %d %s of tower"), N, N == 1 ? TEXT("kind") : TEXT("kinds")));
	if (!What.Invited) All.Add(TEXT("Nobody but bosses"));
	else if (const int N = Ones(What.Invited); N < Tide::GuestKinds) All.Add(FString::Printf(TEXT("%d %s of surfers"), N, N == 1 ? TEXT("kind") : TEXT("kinds")));
	if (const int N = int(What.ByHand.size())) All.Add(FString::Printf(TEXT("%d %s made by hand"), N, N == 1 ? TEXT("wave") : TEXT("waves")));
	if (What.bTide && What.Roads.size() > 1) All.Add(TEXT("The tide picks the road"));
	if (What.Law && Tide::HabitFits(What, What.Law)) All.Insert(Uni(Tide::HabitOf(What.Law).Rule.Line), 0);
	if (What.Happens && Tide::HappeningFits(What, What.Happens)) All.Add(Uni(Tide::HappeningOf(What.Happens).Name));
	return All;
}

FString FTideMaker::InShort(const Tide::Draft& What)
{
	const int Lives = What.Get(Tide::Dial::Lives);
	return FString::Printf(TEXT("%s, %d waves, %d %s"), Grades[FMath::Clamp(What.Get(Tide::Dial::Hard), 0, 3)], What.Get(Tide::Dial::Waves), Lives, Lives == 1 ? TEXT("life") : TEXT("lives"));
}

// ---------------------------------------------------------------- what lies over the island

void FTideMaker::Over(SMenuScreens& M, FPainter& P, float X)
{
	const float Beat = .5f + .5f * FMath::Sin(float(M.Now) * 5);
	const auto Road_ = [&](const Tide::Trail& R, FLinearColor Color, float Thick)
	{
		TArray<FVector2f> Path;
		for (float S = 0; S <= R.Length; S += 24) Path.Add(Spot(M, R.At(S)));
		if (Path.Num() > 1) P.Line(Path, Color, Thick);
	};
	// While something is being pulled the real island waits, and a line shows where it will be.
	const bool bMoves = bDown && (Tool == ETool::Bend || Tool == ETool::Pond || Tool == ETool::Rubber);
	if (bMoves && Tool != ETool::Pond) Lay();
	if (bMoves) for (const Tide::Pool& W : D.Water)
	{
		TArray<FVector2f> Rim;
		for (int I = 0; I <= 20; ++I) Rim.Add(Spot(M, W.At + Tide::Point{ FMath::Cos(I * PI / 10), FMath::Sin(I * PI / 10) } * W.Radius));
		P.Shape(Rim, Hex(0x2BB3D8, .75f));
	}
	for (int R = int(Laid.size()) - 1; R >= 0; --R)
	{
		const FLinearColor C = Lane_[R % 3];
		if (!bMoves && Tool != ETool::Bend && !(Laid.size() > 1)) break;
		Road_(Laid[size_t(R)], Ink.CopyWithNewOpacity(bMoves ? .8f : .45f), bMoves ? 13 : 9);
		Road_(Laid[size_t(R)], C.CopyWithNewOpacity(bMoves ? 1 : .8f), bMoves ? 8 : 5);
	}
	if (Tool == ETool::Bend || Tool == ETool::Rubber) for (const auto& R : D.Roads) for (size_t I = 0; I < R.size(); ++I)
	{
		const bool bNear = Tide::Distance(R[I], Pen) < 46;
		P.Circle(Spot(M, R[I]), bNear ? 15 : 10, I == 0 ? Foam : I + 1 == R.size() ? Teal : Cream, 4, Ink);
	}
	// Where they come from
	for (size_t R = 0; R < D.Roads.size(); ++R) if (D.Roads.size() > 1)
	{
		const FVector2f C = Spot(M, Laid[R].At(70));
		P.Circle(C, 21, Lane_[R % 3], 4, int(R) == Lane ? Cream : Ink);
		P.Text(FString::FromInt(int(R) + 1), C - FVector2f(0, 17), EFont::Black, 26, Ink, EAlign::Center);
	}
	const auto& Squares = D.bSquares ? D.Squares : Tide::Islands[Tide::Homemade].Squares;
	if (Tool == ETool::Square || D.bSquares) for (const Tide::Square& Q : Squares) SortSign(P, Q.Kind, Spot(M, Q.At), D.bSquares ? 19 : 14);
	// What is wrong, right where it is
	if (!bDown) for (const Tide::Worry& W : Troubles) if (W.What == Tide::Trouble::Itself || W.bStops)
	{
		const FVector2f C = Spot(M, W.At);
		P.Circle(C, 30 + 8 * Beat, FLinearColor(1, .1f, .03f, .25f), 5, Red);
		P.Text(TEXT("!"), C - FVector2f(0, 30), EFont::Black, 46, Cream, EAlign::Center, 5);
	}
	// The line in the hand
	if (bDown && Tool == ETool::Draw && Stroke.size() > 1)
	{
		TArray<FVector2f> Path;
		for (const Tide::Point Q : Stroke) Path.Add(Spot(M, Q));
		const float Thick = FTideBoard::Eye ? 30 : 60;
		Ribbon(P, Path, Thick + 8, Ink.CopyWithNewOpacity(.55f)); Ribbon(P, Path, Thick, Lane_[Lane % 3]);
	}
	const bool bMouseOn = !P.bPad && OnIsland(M) && !bPen;
	if (bPen || bMouseOn)
	{
		const FVector2f C = Spot(M, Pen);
		if (Tool == ETool::Pond)
		{
			TArray<FVector2f> Rim;
			for (int I = 0; I <= 24; ++I) Rim.Add(Spot(M, Pen + Tide::Point{ FMath::Cos(I * PI / 12), FMath::Sin(I * PI / 12) } * Tide::WaterSizes[Wet]));
			P.Line(Rim, Foam, 5);
		}
		else if (Tool == ETool::Square) SortSign(P, Sort, C, 21);
		else if (Tool == ETool::Rubber) { P.Group(C - FVector2f(22, 15), { 44, 30 }, 1, -24).Outlined({ 0, 0 }, { 44, 30 }, Hex(0xF05F8D), 8); }
		if (bPen) { P.Circle(C, 16, FLinearColor(1, 1, 1, .15f), 5, bDown ? Mustard : Cream); P.Circle(C, 5, bDown ? Mustard : Cream); }
	}
}

// ---------------------------------------------------------------- the workbench

void FTideMaker::ShowBench(SMenuScreens& M, FPainter& P, float X)
{
	if (!FTideBoard::Eye) { P.Fill({ 0, 0 }, { M.W, M.H }, Hex(Tide::Islands[Tide::DressOf(D.Look)].Paint.Sea)); Little(P, D, { X - 32.6f, -13.7f }, 1 / .215f); P.Layer += 40; } // as large as the board itself
	P.Fill({ 0, 0 }, { M.W, 106 }, Hex(0x0E1B28, .5f));
	Over(M, P, X);
	++P.Layer;
	M.Add("Canvas", { X + 30, 116 }, { 1410, 840 }, [] {}, true);
	if (M.On("Canvas") && !bPen && (P.bPad || !OnIsland(M))) P.FocusRing({ X + 26, 114 }, { 1410, 842 }, 30);

	M.Button(P, "Back", EPlate::Cream, { X + 26, 19 }, { 158, 74 }, TEXT("Back"), 30, [this, &M] { Back(M); }, nullptr, true);
	NamePlate(M, P, "MakerName", 1, { X + 200, 19 }, { 470, 74 });
	Chip(M, P, "Dice", { X + 682, 23 }, { 66, 66 }, FString(), false, [this] { const bool bProven = D.bProven; Change([this](Tide::Draft& N) { N.Name = Tide::RandomName(++Luck); }); D.bProven = bProven; });
	{
		// A die, for who can't think of a name
		const FPainter Die = P.Group({ X + 697, 38 }, { 36, 36 }, 1, 12);
		Die.Outlined({ 0, 0 }, { 36, 36 }, FLinearColor::White, 8, 3);
		for (const FVector2f C : { FVector2f(10, 10), FVector2f(26, 26), FVector2f(18, 18), FVector2f(26, 10), FVector2f(10, 26) }) Die.Circle(C, 3.6f, Ink);
		if (M.On("Dice")) Hint = TEXT("Another name.");
	}
	const FKeyName UndoKey{ TEXT("Z"), TEXT("LT") }, PlayKey{ TEXT(""), TEXT("Menu") };
	M.Button(P, "MakerUndo", Past.Num() ? EPlate::Navy : EPlate::Off, { X + 764, 19 }, { 220, 74 }, TEXT("Undo"), 29, [this, &M] { Undo(M); }, &UndoKey, true);
	M.Button(P, "Share", EPlate::Teal, { X + 1000, 19 }, { 200, 74 }, TEXT("Share"), 30, [this, &M] { ShowCode(M); }, nullptr, true);
	if (!Stops() && Since > 1 && SaidFor <= 0) { const float Beat = 4 * FMath::Max(0.f, FMath::Sin(float(M.Now) * 3)); P.FocusRing({ X + 1456 - Beat, 19 - Beat }, { 440 + 2 * Beat, 74 + 2 * Beat }); }
	M.Button(P, "MakerPlay", Stops() ? EPlate::Off : EPlate::Mustard, { X + 1456, 19 }, { 440, 74 }, TEXT("Try it"), 38, [this, &M] { Play(M); }, P.bPad ? &PlayKey : nullptr, true);
	const int Count = int(D.Roads.size());
	if (Count) Fitted(P, D.bProven ? FString(TEXT("You have won it")) : InShort(D), { X + 1326, 41 }, 212, EFont::ExtraBold, 25, D.bProven ? Mustard : Cream);

	// The page beside it
	const FVector2f Panel_(X + 1456, 108), In(X + 1474, 184);
	P.Plate(EPlate::Navy, Panel_, { 440, 952 });
	static const TCHAR* const Names[] = { TEXT("Draw"), TEXT("Looks"), TEXT("Surfers"), TEXT("Towers"), TEXT("Rules") };
	static constexpr float Wides[] = { 66, 76, 95, 89, 68 };
	float TabX = In.X - 4;
	for (int I = 0; I < 5; ++I) { Chip(M, P, Numbered(TEXT("Tab"), I), { TabX, 120 }, { Wides[I], 54 }, Names[I], int(Tab) == I, [this, I] { Tab = ETab(I); HandNo = 0; Choosing = -1; SaidFor = 0; }, 25); TabX += Wides[I] + 4.5f; }
	switch (Tab)
	{
	case ETab::Draw: TabDraw(M, P, In); break;
	case ETab::Looks: TabLooks(M, P, In); break;
	case ETab::Surfers: if (HandNo) TabWave(M, P, In); else TabSurfers(M, P, In); break;
	case ETab::Towers: TabTowers(M, P, In); break;
	default: TabRules(M, P, In); break;
	}

	// One line of help below the island: what is wrong, what was just said, or what the robots think.
	const Tide::Worry* Worst = nullptr;
	for (const Tide::Worry& W : Troubles) if (!Worst || (W.bStops && !Worst->bStops)) Worst = &W;
	const FVector2f Low(X + 26, 972), Wide(1414, 88);
	const bool bBad = Worst && Worst->bStops;
	P.Plate(bBad ? EPlate::Red : EPlate::Navy, Low, Wide);
	const int Grade = Judges.Drawing == Tide::Drawings ? Judges.Grade() : -1;
	FString Left, Right;
	if (bPen && SaidFor <= 0)
	{
		static const TCHAR* const Does[] = { TEXT("start a line, move, and the same again to finish"), TEXT("take hold of the road, move, and again to let go"), TEXT("pour some water"), TEXT("put it down, or take it away"), TEXT("erase") };
		const float Long = P.Key({ TEXT("Enter"), TEXT("A") }, Low + FVector2f(24, 20), 1.1f);
		P.Text(Does[int(Tool)], Low + FVector2f(40 + Long, 24), EFont::ExtraBold, 29, Cream);
		const float Far = P.Text(TEXT("done"), Low + FVector2f(Wide.X - 30, 24), EFont::ExtraBold, 29, Cream, EAlign::Right);
		const FKeyName Done{ TEXT("Esc"), TEXT("B") };
		P.Key(Done, Low + FVector2f(Wide.X - 50 - Far - FPainter::KeyWidth(Done, P.bPad, 1.1f), 20), 1.1f);
		return;
	}
	if (SaidFor > 0) Left = Said;
	else if (!Hint.IsEmpty()) Left = Hint;
	else if (Worst) Left = Uni(Worst->Text);
	if (!Left.IsEmpty()) { Fitted(P, Left, Low + FVector2f(Wide.X * .5f, 24), Wide.X - 60, EFont::ExtraBold, 30, Cream); return; }
	if (!bTries) { P.Text(TEXT("Draw on the island. The right button erases."), Low + FVector2f(Wide.X * .5f, 24), EFont::ExtraBold, 30, Cream, EAlign::Center); return; }
	// Six robots have a go.
	const int Shown = Judges.Drawing == Tide::Drawings ? Judges.Played : 0;
	for (int I = 0; I < Robots; ++I)
	{
		const FVector2f C = Low + FVector2f(48 + I * 52.f, 46);
		const bool bHas = I < Shown, bWon = I < Judges.Won && bHas;
		P.Fill(C - FVector2f(17, 15), { 34, 30 }, !bHas ? Hex(0x5B7288) : bWon ? Green : Hex(0xC9583A), 8);
		P.Line({ C - FVector2f(0, 15), C - FVector2f(0, 25) }, Cream, 3); P.Circle(C - FVector2f(0, 26), 4, bHas ? Mustard : Cream);
		for (const float E : { -7.f, 7.f }) P.Circle(C + FVector2f(E, -3), 4, Cream);
		P.Fill(C + FVector2f(-8, bWon ? 5.f : 7.f), { 16, bWon ? 5.f : 3.f }, Cream, 2);
	}
	const float From_ = 70 + Robots * 52.f;
	if (Grade < 0) Fitted(P, FString::Printf(TEXT("Robots are trying it out. %d of %d are back."), Shown, Robots), Low + FVector2f(From_, 24), Wide.X - From_ - 30, EFont::ExtraBold, 30, Cream, EAlign::Left);
	else
	{
		const float Long = P.Text(FString(UTF8_TO_TCHAR(Tide::Verdict::GradeName(Grade))), Low + FVector2f(From_, 21), EFont::Sign, 35, Mustard);
		FString More = UTF8_TO_TCHAR(Tide::Verdict::GradeLine(Grade));
		if (Grade > 2 && Judges.LostIn() > 0) More += FString::Printf(TEXT(" Trouble starts around wave %d."), Judges.LostIn());
		Fitted(P, More, Low + FVector2f(From_ + Long + 24, 25), Wide.X - From_ - Long - 54, EFont::ExtraBold, 27, Cream, EAlign::Left);
	}
}

static void TideMakerHead(const FPainter& P, const TCHAR* Words, FVector2f At) { P.Text(Words, At, EFont::Sign, 25, Mustard); }

void FTideMaker::TabDraw(SMenuScreens& M, FPainter& P, FVector2f At)
{
	static const TCHAR* const Names[] = { TEXT("Draw a road"), TEXT("Bend it"), TEXT("Water"), TEXT("Special squares"), TEXT("Eraser") };
	static const TCHAR* const Does[] = { TEXT("Hold the button and draw from the sea to where the tank should stand."), TEXT("Take the road anywhere and pull it where you want it."), TEXT("Press for a pond, pull for a river. A road over it gets a bridge."),
		TEXT("Towers on them are better at something."), TEXT("Erases water, squares and corners. The right mouse button always does.") };
	for (int I = 0; I < 6; ++I)
	{
		const FVector2f C = At + FVector2f(I % 2 * 206.f, I / 2 * 80.f);
		if (I < 5) { if (Chip(M, P, Numbered(TEXT("Tool"), I), C, { 198, 72 }, Names[I], int(Tool) == I, [this, I] { Tool = ETool(I); }, 24)) Hint = Does[I]; }
		else if (Chip(M, P, "Surprise", C, { 198, 72 }, TEXT("Surprise me"), false, [this] { const Tide::Draft New = Tide::Surprise(++Luck * 7919u); Change([&](Tide::Draft& N) { Tide::Reshape(N, New); N.Name = New.Name; }); Lane = 0; }, 24)) Hint = TEXT("Another island every time. Undo brings the last one back.");
	}
	float Y = At.Y + 254;
	if (Tool == ETool::Draw || Tool == ETool::Bend)
	{
		TideMakerHead(P, TEXT("Which road"), { At.X, Y });
		const int Have = int(D.Roads.size());
		for (int I = 0; I < Tide::Draft::MostRoads; ++I)
		{
			if (I > Have) break;
			const FVector2f C(At.X + I * 82, Y + 36);
			if (Chip(M, P, Numbered(TEXT("Lane"), I), C, { 74, 56 }, I < Have ? FString::FromInt(I + 1) : FString(TEXT("+")), Lane == I, [this, I] { Lane = I; Tool = ETool::Draw; }, 30)) Hint = I < Have ? TEXT("The next line you draw becomes this road.") : TEXT("One more road. Draw it into another one or to the tank.");
			if (I < Have) P.Fill({ C.X + 14, Y + 84 }, { 46, 5 }, Lane_[I], 2);
		}
		if (Have > 1)
		{
			if (Chip(M, P, "DropLane", { At.X + 250, Y + 36 }, { 154, 56 }, TEXT("Take it away"), false, [this] { const int Which = Lane; Change([Which](Tide::Draft& N) { Tide::DropRoad(N, Which); }); Lane = 0; }, 22)) Hint = TEXT("Takes the chosen road away.");
			if (Chip(M, P, "TideRule", { At.X, Y + 100 }, { 404, 46 }, D.bTide ? TEXT("The tide picks a road for each wave") : TEXT("Everybody takes turns on the roads"), D.bTide, [this] { Change([](Tide::Draft& N) { N.bTide = !N.bTide; }); }, 21)) Hint = TEXT("With the tide, only one road is dry in every wave.");
		}
	}
	else if (Tool == ETool::Pond)
	{
		TideMakerHead(P, TEXT("How much water"), { At.X, Y });
		static const TCHAR* const Sizes[] = { TEXT("A puddle"), TEXT("A pond"), TEXT("A lake") };
		for (int I = 0; I < 3; ++I) Chip(M, P, Numbered(TEXT("Wet"), I), { At.X + I * 137, Y + 36 }, { 130, 56 }, Sizes[I], Wet == I, [this, I] { Wet = I; }, 23);
		if (D.Water.size()) Chip(M, P, "Dry", { At.X, Y + 100 }, { 404, 46 }, TEXT("Let all the water out"), false, [this] { Change([](Tide::Draft& N) { N.Water.clear(); }); }, 21);
	}
	else if (Tool == ETool::Square)
	{
		TideMakerHead(P, TEXT("What they give"), { At.X, Y });
		for (int I = 0; I < 6; ++I)
		{
			const FVector2f C(At.X + I * 68.2f, Y + 36);
			if (Chip(M, P, Numbered(TEXT("Sort"), I), C, { 62, 56 }, FString(), Sort == Sorts[I], [this, I] { Sort = Sorts[I]; })) Hint = FTideBoard::Gives(Sorts[I]);
			SortSign(P, Sorts[I], C + FVector2f(31, 28), 18);
		}
		if (D.bSquares) Chip(M, P, "AutoSquares", { At.X, Y + 100 }, { 404, 46 }, TEXT("Let the game find good places"), false, [this] { Change([](Tide::Draft& N) { N.bSquares = false; }); }, 21);
		else P.Text(TEXT("The game has found these places."), { At.X, Y + 106 }, EFont::Bold, 23, Cream);
	}
	else P.Wrapped(Does[int(Tool)], { At.X, Y + 10 }, 404, EFont::Bold, 26, Cream);
	Y = At.Y + 420;
	// Ready-made ones first, and then the game's own islands.
	struct FStart { Tide::Draft What; FString Line; };
	static const TArray<FStart> All = []
	{
		TArray<FStart> A;
		for (int I = 0; I < Tide::Patterns; ++I) A.Add({ Tide::Pattern(I), Uni(Tide::PatternNames[I].Line) });
		for (int I = 0; I < Tide::DressKinds; ++I) if (const Tide::Draft K = Tide::Known(I); !K.Roads.empty()) A.Add({ K, FString::Printf(TEXT("%s, to change as you like."), *Uni(K.Name)) });
		return A;
	}();
	const int Pages = (All.Num() + 7) / 8;
	StartPage = FMath::Clamp(StartPage, 0, Pages - 1);
	TideMakerHead(P, StartPage ? TEXT("Islands you know") : TEXT("Ready to change"), { At.X, Y });
	for (const int Way : { -1, 1 }) Chip(M, P, Way < 0 ? "StartBack" : "StartOn", { At.X + (Way < 0 ? 312.f : 360.f), Y - 8 }, { 44, 42 }, Way < 0 ? TEXT("<") : TEXT(">"), false, [this, Way, Pages] { StartPage = (StartPage + Way + Pages) % Pages; }, 24);
	for (int K = 0; K < 8; ++K)
	{
		const int I = StartPage * 8 + K;
		if (!All.IsValidIndex(I)) break;
		const FName Id = Numbered(TEXT("Ready"), I);
		const FVector2f C(At.X + K % 2 * 206.f, Y + 38 + K / 2 * 98.f), Size(198, 90);
		if (M.On(Id)) { P.FocusRing(C, Size, 14); Hint = All[I].Line; }
		P.Plate(EPlate::Cream, C, Size);
		Little(P, All[I].What, C + FVector2f(8, 11), .3f);
		P.Wrapped(Uni(All[I].What.Name), C + FVector2f(106, 15), 88, EFont::ExtraBold, 17, Ink, 1.05f);
		M.Add(Id, C, Size, [this, &M, I]
		{
			Change([&](Tide::Draft& N)
			{
				const bool bPlain = N.Name == "My island" || All.ContainsByPredicate([&N](const FStart& A) { return A.What.Name == N.Name; });
				Tide::Reshape(N, All[I].What); if (bPlain) N.Name = All[I].What.Name;
			});
			Lane = 0; M.Sound(TEXT("tower_build"), 3);
		}, true);
	}
}

void FTideMaker::TabLooks(SMenuScreens& M, FPainter& P, FVector2f At)
{
	// Ten at a time, and the page with the chosen one comes by itself.
	constexpr int Each = 10;
	const int Pages = (Tide::DressKinds + Each - 1) / Each;
	if (LooksFor != D.Look) { LooksFor = D.Look; LooksPage = D.Look / Each; }
	LooksPage = FMath::Clamp(LooksPage, 0, Pages - 1);
	TideMakerHead(P, TEXT("It looks like"), At);
	for (const int Way : { -1, 1 }) Chip(M, P, Way < 0 ? "LooksBack" : "LooksOn", { At.X + (Way < 0 ? 312.f : 360.f), At.Y - 8 }, { 44, 42 }, Way < 0 ? TEXT("<") : TEXT(">"), false, [this, Way, Pages] { LooksPage = (LooksPage + Way + Pages) % Pages; }, 24);
	for (int K = 0; K < Each; ++K)
	{
		const int I = LooksPage * Each + K;
		if (I >= Tide::DressKinds) break;
		const FVector2f C = At + FVector2f(K % 2 * 206.f, 40 + K / 2 * 47.f);
		Chip(M, P, Numbered(TEXT("Dress"), I), C, { 198, 43 }, FString(), D.Look == I, [this, I] { Change([I](Tide::Draft& N) { N.Look = I; }); }, 22);
		const Tide::Look& Paint_ = Tide::Islands[Tide::DressOf(I)].Paint;
		P.Circle(C + FVector2f(23, 21), 9, Hex(Paint_.Lawn), 3, Hex(Paint_.Sand));
		Fitted(P, Uni(Tide::Dresses[I]), C + FVector2f(110, 7), 146, EFont::ExtraBold, 22, Ink);
	}
	float Y = At.Y + 50 + Each / 2 * 47.f;
	const auto Choices_ = [&](const TCHAR* Head, const TCHAR* Id, std::initializer_list<const TCHAR*> Words, int Now, TFunction<void(Tide::Draft&, int)> Set)
	{
		TideMakerHead(P, Head, { At.X, Y });
		const float Wide = (404 + 7.f) / float(Words.size());
		int I = 0;
		for (const TCHAR* W : Words) { Chip(M, P, Numbered(Id, I), { At.X + I * Wide, Y + 34 }, { Wide - 7, 46 }, W, Now == I, [this, Set, I] { Change([&](Tide::Draft& N) { Set(N, I); }); }, 23); ++I; }
		Y += 92;
	};
	Choices_(TEXT("Land"), TEXT("Shore"), { TEXT("All round"), TEXT("By the road"), TEXT("Only just") }, D.Shore, [](Tide::Draft& N, int I) { N.Shore = I; });
	Choices_(TEXT("Hills"), TEXT("Hills"), { TEXT("Flat"), TEXT("Soft"), TEXT("Hilly"), TEXT("Steep") }, D.Hills, [](Tide::Draft& N, int I) { N.Hills = I; });
	TideMakerHead(P, TEXT("What happens there"), { At.X, Y });
	for (int I = 0; I < Tide::HappeningKinds; ++I)
	{
		const bool bFits = Tide::HappeningFits(D, I);
		const Tide::Event& E = Tide::HappeningOf(I);
		const FName Id = Numbered(TEXT("Event"), I);
		const FVector2f C(At.X + I % 2 * 206.f, Y + 34 + I / 2 * 47.f);
		const FPainter Q = bFits ? P : P.Faded(.45f);
		if (Chip(M, Q, Id, C, { 198, 43 }, I ? Uni(E.Name) : FString(TEXT("Nothing")), D.Happens == I, [this, &M, I, bFits, Id] { if (!bFits) { M.Shake(Id); return; } Change([I](Tide::Draft& N) { N.Happens = I; }); }, 22))
			Hint = !bFits ? FString(E.What == Tide::Happens::Winds ? TEXT("The wind needs two roads.") : E.What == Tide::Happens::Flood ? TEXT("High water needs a bridge.") : TEXT("This one needs a rule to go with it, on the page with the rules.")) : I ? Uni(E.Tip) : FString(TEXT("A quiet day at the sea."));
	}
}

void FTideMaker::TabSurfers(SMenuScreens& M, FPainter& P, FVector2f At)
{
	for (int I = 0; I < Tide::CrowdKinds; ++I)
	{
		const Tide::Crowd& C = Tide::Crowds[I];
		if (Chip(M, P, Numbered(TEXT("Crowd"), I), At + FVector2f(I % 2 * 206.f, I / 2 * 47.f), { 198, 42 }, Uni(C.Name), D.Invited == C.Guests, [this, I] { Change([I](Tide::Draft& N) { N.Invited = Tide::Crowds[I].Guests; if (!N.Kings && !N.Invited) N.Kings = (1u << Tide::ChiefKinds) - 1; }); }, 21)) Hint = Uni(C.Line);
	}
	float Y = At.Y + (Tide::CrowdKinds + 1) / 2 * 47.f + 6;
	const auto Faces = [&](const TCHAR* Word, int Many, int First, unsigned Has, TFunction<void(Tide::Draft&, int)> Flip)
	{
		for (int I = 0; I < Many; ++I)
		{
			const FName Id = Numbered(Word, I);
			const FVector2f C(At.X + I % 7 * 58.2f, Y + I / 7 * 62.f), Size(54, 58);
			const bool bIn = Has >> I & 1;
			const int Who = Tide::WhoIs(First + I);
			if (M.On(Id)) { P.FocusRing(C, Size, 12); Hint = FString::Printf(TEXT("%s: %s"), *Uni(Tide::Visitors[Who].Name), *Uni(Tide::Visitors[Who].Tip)); }
			P.Fill(C, Size, bIn ? Hex(0xFFF4D8) : Hex(0x0E1B28, .55f), 12);
			P.Standing(RiderArt(Who), C + FVector2f(4, 4), { 46, 50 }, bIn ? FLinearColor::White : FLinearColor(.16f, .21f, .28f));
			M.Add(Id, C, Size, [this, &M, Flip, I] { M.Sound(TEXT("ui_click"), 3); Change([&](Tide::Draft& N) { Flip(N, I); }); }, true);
		}
		Y += (Many + 6) / 7 * 62.f + 8;
	};
	TideMakerHead(P, TEXT("Who may come"), { At.X, Y }); Y += 34;
	Faces(TEXT("Guest"), Tide::GuestKinds, 0, D.Invited, [](Tide::Draft& N, int I) { N.Invited ^= 1u << I; });
	TideMakerHead(P, TEXT("And which bosses"), { At.X, Y }); Y += 34;
	Faces(TEXT("King"), Tide::ChiefKinds, 32, D.Kings, [](Tide::Draft& N, int I) { N.Kings ^= 1u << I; });
	DialRow(M, P, Tide::Dial::Bosses, { At.X, Y }, 404); Y += 54;
	const int Hands = int(D.ByHand.size());
	if (Chip(M, P, "ByHand", { At.X, Y }, { 404, 58 }, Hands ? FString::Printf(TEXT("Waves by hand: %d"), Hands) : FString(TEXT("Make waves by hand")), Hands > 0, [this, &M]
	{
		HandNo = D.ByHand.empty() ? D.Get(Tide::Dial::First) : D.ByHand[0].Number; M.Spots.Focus("WaveNo");
	}, 25)) Hint = TEXT("Say exactly who comes in which wave, how many and when.");
}

void FTideMaker::TabWave(SMenuScreens& M, FPainter& P, FVector2f At)
{
	const int First = D.Get(Tide::Dial::First), Last = First + D.Get(Tide::Dial::Waves) - 1;
	HandNo = FMath::Clamp(HandNo, First, Last);
	const auto Find = [](Tide::Draft& Of, int Number) -> Tide::HandWave* { for (auto& W : Of.ByHand) if (W.Number == Number) return &W; return nullptr; };
	const Tide::HandWave* Now = Find(D, HandNo);
	const auto Edit_ = [this, Find](TFunction<void(Tide::HandWave&)> Do)
	{
		if (!Find(D, HandNo) && int(D.ByHand.size()) >= Tide::Draft::MostByHand) { Say(TEXT("Forty waves by hand are enough for anybody.")); return; }
		Change([&](Tide::Draft& N)
		{
			Tide::HandWave* W = Find(N, HandNo);
			if (!W) { N.ByHand.push_back(Tide::AsMade(N, HandNo)); W = &N.ByHand.back(); }
			Do(*W);
		});
	};
	if (Choosing >= 0)
	{
		TideMakerHead(P, TEXT("Who comes?"), At);
		for (int I = 0; I < Tide::GuestKinds + Tide::ChiefKinds; ++I)
		{
			const bool bBoss = I >= Tide::GuestKinds;
			const int Index = bBoss ? 32 + I - Tide::GuestKinds : I, Who = Tide::WhoIs(Index), Slot = bBoss ? I - Tide::GuestKinds : I;
			const FName Id = Numbered(TEXT("Who"), I);
			const FVector2f C(At.X + Slot % 5 * 81.5f, At.Y + 38 + (bBoss ? 5 : 0) * 88.f + Slot / 5 * 88.f + (bBoss ? 20 : 0)), Size(76, 82);
			if (M.On(Id)) { P.FocusRing(C, Size, 12); Hint = FString::Printf(TEXT("%s: %s"), *Uni(Tide::Visitors[Who].Name), *Uni(Tide::Visitors[Who].Tip)); }
			P.Fill(C, Size, Hex(0xFFF4D8), 12);
			P.Standing(RiderArt(Who), C + FVector2f(5, 5), { 66, 72 });
			M.Add(Id, C, Size, [this, &M, Edit_, Index]
			{
				const int Slot_ = Choosing;
				Edit_([Slot_, Index](Tide::HandWave& W)
				{
					if (Slot_ >= int(W.Troops.size())) W.Troops.push_back({ Index, Index >= 32 ? 1 : 8, 3, W.Troops.empty() ? 0 : 3 });
					else { Tide::Troop& T = W.Troops[size_t(Slot_)]; if (Index >= 32 && T.Who < 32) T.Many = 1; T.Who = Index; }
				});
				Choosing = -1; M.Sound(TEXT("ui_click"), 3); M.Spots.Focus(Numbered(TEXT("Face"), Slot_));
			}, true);
		}
		Chip(M, P, "NoWho", { At.X, At.Y + 794 }, { 404, 54 }, TEXT("Nobody new"), false, [this] { Choosing = -1; }, 24);
		return;
	}
	RowOf(M, P, "WaveNo", At, 404, TEXT("Wave"), FString::Printf(TEXT("%d of %d"), HandNo, Last), [this, &M, First, Last](int Way) { HandNo = HandNo + Way > Last ? First : HandNo + Way < First ? Last : HandNo + Way; M.Sound(TEXT("ui_click"), 3); });
	Chip(M, P, "AsUsual", At + FVector2f(0, 54), { 198, 46 }, TEXT("As usual"), !Now, [this] { Change([this](Tide::Draft& N) { N.ByHand.erase(std::remove_if(N.ByHand.begin(), N.ByHand.end(), [this](const Tide::HandWave& W) { return W.Number == HandNo; }), N.ByHand.end()); }); }, 23);
	Chip(M, P, "MyWay", At + FVector2f(206, 54), { 198, 46 }, TEXT("My way"), Now != nullptr, [Edit_] { Edit_([](Tide::HandWave&) {}); }, 23);
	const Tide::HandWave Shown = Now ? *Now : Tide::AsMade(D, HandNo);
	const FPainter Q = Now ? P : P.Faded(.6f);
	float Y = At.Y + 112;
	for (int I = 0; I < int(Shown.Troops.size()); ++I)
	{
		const Tide::Troop& T = Shown.Troops[size_t(I)];
		const int Who = Tide::WhoIs(T.Who);
		Q.Fill({ At.X, Y }, { 404, 158 }, Hex(0x0E1B28, .35f), 14);
		const FName Face = Numbered(TEXT("Face"), I);
		const FVector2f C(At.X + 8, Y + 8), Size(92, 104);
		if (M.On(Face)) { P.FocusRing(C, Size, 12); Hint = FString::Printf(TEXT("%s. Press to send somebody else."), *Uni(Tide::Visitors[Who].Name)); }
		Q.Fill(C, Size, Hex(0xFFF4D8), 12); Q.Standing(RiderArt(Who), C + FVector2f(6, 6), { 80, 92 });
		M.Add(Face, C, Size, [this, &M, I] { Choosing = I; M.Spots.Focus("Who0"); M.Sound(TEXT("ui_click"), 3); }, true);
		Chip(M, Q, Numbered(TEXT("Gone"), I), { At.X + 8, Y + 118 }, { 92, 34 }, TEXT("Out"), false, [this, Edit_, I] { Edit_([I](Tide::HandWave& W) { if (W.Troops.size() > 1 && I < int(W.Troops.size())) W.Troops.erase(W.Troops.begin() + I); }); }, 19);
		const auto Turned = [&](const TCHAR* Word, TFunction<void(Tide::Troop&, int)> Do) { return [this, &M, Edit_, I, Do](int Way) { Edit_([&](Tide::HandWave& W) { if (I < int(W.Troops.size())) Do(W.Troops[size_t(I)], Way); }); M.Sound(TEXT("ui_click"), 3); }; };
		const int Step_ = T.Many >= 30 ? 5 : T.Many >= 12 ? 2 : 1;
		RowOf(M, Q, Numbered(TEXT("Many"), I), { At.X + 108, Y + 6 }, 290, TEXT("How many"), FString::FromInt(T.Many), Turned(TEXT(""), [Step_](Tide::Troop& X, int Way) { X.Many += Way * Step_; }));
		RowOf(M, Q, Numbered(TEXT("Gap"), I), { At.X + 108, Y + 56 }, 290, TEXT("One every"), FString::Printf(TEXT("%g s"), Tide::Gaps[T.Gap]), Turned(TEXT(""), [](Tide::Troop& X, int Way) { X.Gap += Way; }));
		RowOf(M, Q, Numbered(TEXT("From"), I), { At.X + 108, Y + 106 }, 290, TEXT("After"), FString::Printf(TEXT("%g s"), Tide::Starts[T.Start]), Turned(TEXT(""), [](Tide::Troop& X, int Way) { X.Start += Way; }));
		Y += 166;
	}
	if (int(Shown.Troops.size()) < Tide::MostTroops) Chip(M, P, "OneMore", { At.X, Y }, { 404, 54 }, TEXT("Somebody else, too"), false, [this, &M, Shown] { Choosing = int(Shown.Troops.size()); M.Spots.Focus("Who0"); }, 24);
}

void FTideMaker::TabTowers(SMenuScreens& M, FPainter& P, FVector2f At)
{
	TideMakerHead(P, TEXT("Towers they may build"), At);
	for (int I = 0; I < Tide::Kinds; ++I)
	{
		const FName Id = Numbered(TEXT("Kit"), I);
		const FVector2f C(At.X + I % 4 * 102.f, At.Y + 38 + I / 4 * 104.f), Size(97, 98);
		const bool bIn = D.Towers >> I & 1;
		if (M.On(Id)) { P.FocusRing(C, Size, 12); Hint = FString::Printf(TEXT("%s: %s"), *Uni(Tide::Kits[I].Name), *Uni(Tide::Guides[I].Does)); }
		P.Plate(bIn ? EPlate::Cream : EPlate::Off, C, Size);
		P.Standing(Art(I), C + FVector2f(10, 6), { 77, 84 }, bIn ? FLinearColor::White : FLinearColor(.16f, .21f, .28f));
		M.Add(Id, C, Size, [this, &M, I] { M.Sound(TEXT("ui_click"), 3); Change([I](Tide::Draft& N) { N.Towers ^= 1u << I; }); }, true);
	}
	const bool bAllIn = D.Towers == (1u << Tide::Kinds) - 1;
	Chip(M, P, "AllKits", At + FVector2f(3 * 102, 38 + 3 * 104), { 97, 98 }, bAllIn ? TEXT("None") : TEXT("All"), false, [this, bAllIn] { Change([bAllIn](Tide::Draft& N) { N.Towers = bAllIn ? 0u : (1u << Tide::Kinds) - 1; }); }, 24);
	float Y = At.Y + 38 + 4 * 104 + 14;
	DialRow(M, P, Tide::Dial::Most, { At.X, Y }, 404); DialRow(M, P, Tide::Dial::Roof, { At.X, Y + 54 }, 404);
	if (Tick(M, P, "Apart", { At.X, Y + 112 }, TEXT("No merging"), D.bApart, [this] { Change([](Tide::Draft& N) { N.bApart = !N.bApart; }); })) Hint = TEXT("Then two towers never become one.");
}

void FTideMaker::TabRules(SMenuScreens& M, FPainter& P, FVector2f At)
{
	constexpr Tide::Dial Order[] = { Tide::Dial::Hard, Tide::Dial::Waves, Tide::Dial::First, Tide::Dial::Lives, Tide::Dial::Coins, Tide::Dial::Pay, Tide::Dial::Health, Tide::Dial::Large, Tide::Dial::Pace };
	float Y = At.Y;
	for (const Tide::Dial Which : Order) { DialRow(M, P, Which, { At.X, Y }, 404); Y += 53; }
	const Tide::Habit& Law_ = Tide::HabitOf(D.Law);
	const bool bFits = Tide::HabitFits(D, D.Law);
	RowOf(M, P, "Law", { At.X, Y }, 404, TEXT("Its own rule"), Uni(Law_.Name), [this, &M](int Way)
	{
		M.Sound(TEXT("ui_click"), 3);
		Change([Way](Tide::Draft& N) { do N.Law = (N.Law + Way + Tide::HabitKinds) % Tide::HabitKinds; while (!Tide::HabitFits(N, N.Law)); });
	}, !D.Law || !bFits);
	if (M.On("Law")) Hint = !D.Law ? FString(TEXT("Rules that some of the other islands have.")) : bFits ? Uni(Law_.Rule.Line) : FString(TEXT("Gold needs a single road, and a view needs hills."));
	Y += 53;
	Y += 8;
	struct FFlag { const TCHAR *Id, *Name, *Does; bool Tide::Draft::*Is; };
	static const FFlag Flags[] = {
		{ TEXT("Nonstop"), TEXT("No breaks between waves"), TEXT("Without breaks the next wave comes whether you're ready or not."), &Tide::Draft::bNonstop },
		{ TEXT("Boxes"), TEXT("Every fifth one hides in a box"), TEXT("In boxes they are hard to see for most towers."), &Tide::Draft::bBoxes },
		{ TEXT("Pure"), TEXT("No help at all"), TEXT("No crates, prizes, races, backwash, selling or lives back."), &Tide::Draft::bPure } };
	for (const FFlag& F : Flags)
	{
		if (Tick(M, P, F.Id, { At.X, Y }, F.Name, D.*F.Is, [this, &F] { Change([&F](Tide::Draft& N) { N.*F.Is = !(N.*F.Is); }); })) Hint = F.Does;
		Y += 58;
	}
	Y += 8;
	Chip(M, P, "UsualRules", { At.X, Y }, { 404, 50 }, TEXT("Everything as usual"), false, [this]
	{
		Change([](Tide::Draft& N) { const Tide::Draft Plain_; for (int I = 0; I < Tide::Dials; ++I) N.Knob[I] = Plain_.Knob[I]; N.Law = 0; N.bNonstop = N.bBoxes = N.bPure = N.bApart = false; });
	}, 23);
	Y += 66;
	P.Text(FString::Printf(TEXT("Starts with %s XP"), *Number(D.Get(Tide::Dial::Coins) ? D.Get(Tide::Dial::Coins) : Tide::UsualCoins(D))), { At.X + 202, Y }, EFont::ExtraBold, 24, Cream, EAlign::Center);
}

// ---------------------------------------------------------------- the other pages

/** What the pages in front of the island share: soft shade for the words, the name in the middle, and the way back. */
void FTideMaker::Head(SMenuScreens& M, FPainter& P, const TCHAR* Words)
{
	MenuKit::ShadeDown(P, { 0, 0 }, { M.W, 150 }, .55f, 0);
	P.Text(Words, { M.W * .5f, 22 }, EFont::Sign, 52, Mustard, EAlign::Center, 6);
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Back);
	M.Button(P, "Back", EPlate::Cream, { 30, 30 }, { 240, 66 }, TEXT("Back"), 26, [this, &M] { Back(M); }, &Key, true, true);
}

/** The picture on a postcard: the drawing in the middle of its own sea. */
void FTideMaker::Photo(const FPainter& P, const Tide::Draft& What, FVector2f Size, float High)
{
	const float Wide = Size.X - 28, Scale = FMath::Min(High / 226, Wide / 318);
	P.Fill({ 14, 14 }, { Wide, High }, Hex(Tide::Islands[Tide::DressOf(What.Look)].Paint.Sea), 7);
	Little(P, What, { 14 + (Wide - 318 * Scale) * .5f, 14 + (High - 226 * Scale) * .5f }, Scale);
}

void FTideMaker::OnCard(const FPainter& P, FVector2f Size, float High) { Photo(P, Tide::Installed(), Size, High); }

void FTideMaker::ShowShelf(SMenuScreens& M, FPainter& P)
{
	const float W = M.W, H = M.H, Age = float(M.Now - M.PageAt);
	const auto Come = [Age](float After, float Long) { return MenuKit::Come(Age, After, Long, FGameSettings::Live.bCalm); };
	Board.Scenery(M, P, Tide::Homemade, false, 0);
	MenuKit::ShadeDown(P, { 0, H - 330 }, { W, 330 }, 0, .6f);
	Head(M, P, TEXT("Your islands"));
	if (SaidFor > 0 || bCopied) Fitted(P, SaidFor > 0 ? Said : FString(TEXT("You've copied an island. Paste it here!")), { W * .5f, 92 }, W - 1240, EFont::ExtraBold, 29, Cream);

	const auto Fresh = [this, &M]
	{
		if (Mine.Num() >= MostMine) { M.Shake("NewIsland"); Say(TEXT("Thirty islands are an ocean. Sink one first.")); return; }
		Tide::Draft New = Tide::Surprise(++Luck * 7919u);
		Mine.Add(New); Edit(Mine.Num() - 1); M.Sound(TEXT("ui_click"), 3); M.Spots.Focus("Canvas");
		Say(TEXT("A new one. Draw over it, or take one of the others on the right."));
	};

	// ---- two planks at the left: how an island gets here
	for (int I = 0; I < 2; ++I)
	{
		const FName Id = I ? FName("PasteCode") : FName("NewIsland");
		const FVector2f At(34 + M.ShakeOf(Id), 128 + I * 112.f), Size(344, 90);
		const bool bOn = M.On(Id);
		const FPainter Q = P.Group(At - FVector2f(0, 400 * (1 - Come(.03f * (1 - I), .4f))), Size, bOn ? 1.04f : 1.f, I ? .7f : -.8f);
		MenuKit::Ropes(Q, 50, 294, I ? -30.f : -34.f, 6);
		if (bOn || (I && bCopied && FMath::Fmod(float(M.Now), .8f) < .4f)) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(EPlate::Navy, { 0, 0 }, Size);
		if (!I) { Q.Fill({ 24, 38 }, { 56, 14 }, Mustard, 6); Q.Fill({ 45, 17 }, { 14, 56 }, Mustard, 6); }
		else
		{
			// A letter in a bottle would be too small to see, so it is only the letter.
			const FPainter Note = Q.Group({ 24, 22 }, { 56, 44 }, 1, -6);
			Note.Outlined({ 0, 0 }, { 56, 44 }, Cream, 6, 4);
			Note.Line({ FVector2f(4, 6), FVector2f(28, 26), FVector2f(52, 6) }, Ink, 4);
		}
		Fitted(Q, I ? TEXT("Paste a code") : TEXT("New island"), { 100, 11 }, 222, EFont::Sign, 29, Mustard, EAlign::Left);
		Fitted(Q, I ? TEXT("From a friend") : FString::Printf(TEXT("%d of %d so far"), Mine.Num(), MostMine), { 100, 51 }, 222, EFont::ExtraBold, 23, Cream, EAlign::Left);
		P.Layer = Q.Layer;
		if (I) M.Add(Id, At, Size, [this, &M] { Paste(M); }, true); else M.Add(Id, At, Size, Fresh, true);
	}

	// ---- one card for each of them, and room for the next one
	const float Pitch = 252, CardY = H - 244;
	const int All = Mine.Num() + (Mine.Num() < MostMine ? 1 : 0), Fit = FMath::Clamp(int((W - 656) / Pitch), 2, 8), Last = FMath::Max(All - Fit, 0);
	if (!M.bPointing) for (int I = 0; I < Mine.Num(); ++I) if (I != Picked && M.On(Numbered(TEXT("Mine"), I))) { Picked = I; Stand(Mine[I]); }
	if (Followed != Picked) { Followed = Picked; FirstCard = FMath::Clamp(FirstCard, Picked - Fit + 1, Picked); }
	if (M.On("NewTile") && !M.bPointing) FirstCard = Last;
	FirstCard = FMath::Clamp(FirstCard, 0, Last);
	for (int K = 0; K < Fit && FirstCard + K < All; ++K)
	{
		const int I = FirstCard + K;
		const bool bMine = Mine.IsValidIndex(I), bHere = bMine && I == Picked;
		const FName Id = bMine ? Numbered(TEXT("Mine"), I) : FName("NewTile");
		const bool bOn = M.On(Id);
		const FVector2f At(34 + K * Pitch, CardY), Size(236, 212);
		const FPainter Q = P.Group(At + FVector2f(0, 300 * (1 - Come(.035f * K, .34f)) - (bOn ? 8 : 0)), Size, bOn ? 1.03f : 1.f, bHere ? 0.f : K % 2 ? 1.f : -1.2f);
		if (bOn) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(bHere ? EPlate::Mustard : EPlate::Cream, { 0, 0 }, Size);
		if (!bMine)
		{
			Q.Fill({ 14, 14 }, { 208, 126 }, WaterLight, 7);
			Q.Fill({ 84, 67 }, { 68, 20 }, Cream, 8); Q.Fill({ 108, 43 }, { 20, 68 }, Cream, 8);
			Fitted(Q, TEXT("Draw a new one"), { 118, 156 }, 198, EFont::Sign, 24, Ink);
			M.Add(Id, At, Size, Fresh, false, .8f);
		}
		else
		{
			Photo(Q, Mine[I], Size, 126);
			if (Mine[I].bProven) { Q.Star({ 204, 32 }, 21, Ink); Q.Star({ 204, 32 }, 15, Mustard); }
			Fitted(Q, Uni(Mine[I].Name), { 118, 145 }, 198, EFont::Sign, 24, Ink);
			Fitted(Q, FString::Printf(TEXT("%s, %d waves"), Grades[FMath::Clamp(Mine[I].Get(Tide::Dial::Hard), 0, 3)], Mine[I].Get(Tide::Dial::Waves)), { 118, 177 }, 198, EFont::ExtraBold, 21, Ink);
			M.Add(Id, At, Size, [this, &M, I]
			{
				M.Sound(TEXT("ui_click"), 3);
				if (Picked != I) { Picked = I; Stand(Mine[I]); }
				else if (M.bPointing) { Edit(I); M.Spots.Focus("Canvas"); }
				else M.Spots.Focus("MakerPlay");
			}, false, .8f);
		}
		P.Layer = Q.Layer;
	}
	for (const int Way : { -1, 1 }) if (Last > 0)
	{
		const bool bMore = Way < 0 ? FirstCard > 0 : FirstCard < Last;
		M.Button(P, Way < 0 ? "ShelfBack" : "ShelfNext", bMore ? EPlate::Teal : EPlate::Off, { 34 + Fit * Pitch - (Way < 0 ? 148.f : 78.f), CardY - 74 }, { 62, 58 }, Way < 0 ? TEXT("<") : TEXT(">"), 32, [this, &M, Way, Fit] { FirstCard += Way * Fit; M.Hop(); }, nullptr, true);
	}
	if (!Mine.IsValidIndex(Picked)) { P.Text(TEXT("No islands yet. The sea is all yours."), { W * .5f, H * .45f }, EFont::Sign, 44, Cream, EAlign::Center, 5); return; }

	// ---- the one that stands there, and what to do with it
	FPainter R = P.Group({ 660 * (1 - Come(.04f, .36f)), 0 }, { W, H });
	const Tide::Draft& Now = Mine[Picked];
	const TArray<FString> More = Special(Now);
	const int Room_ = FMath::Max(3, int((H - 312 - 318) / 36)), Lines = FMath::Min(More.Num(), Room_);
	const FVector2f Box(W - 590, 118), In = Box + FVector2f(34, 22);
	R.Plate(EPlate::Rivets, Box, { 560, 190 + 36.f * FMath::Max(Lines, 1) });
	Fitted(R, Uni(Now.Name), In, 492, EFont::Sign, 50, Mustard, EAlign::Left);
	Fitted(R, InShort(Now), In + FVector2f(0, 70), 492, EFont::ExtraBold, 29, Cream, EAlign::Left);
	Fitted(R, (Now.By.empty() ? FString(TEXT("Made here")) : TEXT("By ") + Uni(Now.By)) + (Now.bProven ? TEXT(", and it has been won") : TEXT(", nobody has won it yet")), In + FVector2f(0, 106), 492, EFont::Bold, 25, Now.bProven ? Green : Foam, EAlign::Left);
	for (int I = 0; I < Lines; ++I)
	{
		const FVector2f A = In + FVector2f(0, 146 + I * 36.f);
		R.Star(A + FVector2f(13, 17), 11, Mustard);
		Fitted(R, I == Room_ - 1 && More.Num() > Room_ ? FString::Printf(TEXT("and %d more surprises"), More.Num() - I) : More[I], A + FVector2f(36, 0), 456, EFont::Bold, 26, Cream, EAlign::Left);
	}
	if (!Lines) Fitted(R, TEXT("Nothing special. Just a nice day at the sea."), In + FVector2f(0, 146), 492, EFont::Bold, 26, Cream, EAlign::Left);

	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	M.Button(R, "Share", EPlate::Teal, { W - 590, H - 290 }, { 180, 62 }, TEXT("Share"), 27, [this, &M] { ShowCode(M); }, nullptr, true);
	M.Button(R, "CopyIt", EPlate::Navy, { W - 400, H - 290 }, { 180, 62 }, TEXT("Copy"), 27, [this, &M]
	{
		if (Mine.Num() >= MostMine) { M.Shake("CopyIt"); return; }
		const Tide::Draft Twin = Mine[Picked]; Mine.Add(Twin); Picked = Mine.Num() - 1; Here = -1; Keep(); M.Sound(TEXT("ui_click"), 3);
	}, nullptr, true);
	M.Button(R, "SinkIt", EPlate::Red, { W - 210, H - 290 }, { 180, 62 }, TEXT("Sink it"), 27, [this, &M]
	{
		SMenuScreens::FAsk Q;
		Q.Title = TEXT("Sink this island?"); Q.Text = FString::Printf(TEXT("%s is gone for good then."), *Uni(Mine[Picked].Name));
		Q.Yes = TEXT("Sink it"); Q.No = TEXT("Keep it");
		Q.OnYes = [this, &M]
		{
			if (!Mine.IsValidIndex(Picked)) return;
			Mine.RemoveAt(Picked); Here = -1; Picked = FMath::Clamp(Picked, 0, FMath::Max(0, Mine.Num() - 1)); Keep();
			if (Mine.IsValidIndex(Picked)) Stand(Mine[Picked]);
			M.Spots.Focus(Mine.Num() ? Numbered(TEXT("Mine"), Picked) : FName("NewIsland"));
		};
		M.Ask(MoveTemp(Q));
	}, nullptr, true);
	// A game that waits here goes on with the big button, and starting over is a button of its own.
	const int Wave = Waits(); const bool bWaits = Wave > 0;
	M.Button(R, "ChangeIt", EPlate::Cream, { W - 590, H - 216 }, { bWaits ? 275.f : 560.f, 72 }, TEXT("Change it"), 30, [this, &M] { Edit(Picked); M.Sound(TEXT("ui_click"), 3); M.Spots.Focus("Canvas"); }, nullptr, true);
	if (bWaits) M.Button(R, "StartOver", EPlate::Cream, { W - 305, H - 216 }, { 275, 72 }, TEXT("Start over"), 30, [this, &M] { Play(M); }, nullptr, true);
	M.Button(R, "MakerPlay", EPlate::Mustard, { W - 590, H - 134 }, { 560, 104 }, bWaits ? FString::Printf(TEXT("Continue wave %d"), Wave) : FString(TEXT("Play")), 42, [this, &M, bWaits]
	{
		if (!bWaits) { Play(M); return; }
		M.Sound(TEXT("ui_click"), 3); if (!Board.Resume()) M.Shake("MakerPlay");
	}, &Key, false);
	P.Layer = R.Layer;
}

void FTideMaker::ShowFriend(SMenuScreens& M, FPainter& P, float X)
{
	if (!FTideBoard::Eye) { P.Fill({ 0, 0 }, { M.W, M.H }, Hex(Tide::Islands[Tide::DressOf(Guest.Look)].Paint.Sea)); Little(P, Guest, { X - 32.6f, -13.7f }, 1 / .215f); P.Layer += 40; } // as large as the board itself
	P.Fill({ 0, 0 }, { M.W, 106 }, Hex(0x0E1B28, .5f));
	M.Button(P, "Back", EPlate::Cream, { X + 26, 19 }, { 158, 74 }, TEXT("Back"), 30, [this, &M] { Back(M); }, nullptr, true);
	P.Text(TEXT("Look what washed up!"), { X + 740, 26 }, EFont::Sign, 48, Mustard, EAlign::Center, 5, 4);
	const FVector2f At(X + 1456, 108);
	P.Plate(EPlate::Navy, At, { 440, 952 });
	const float Mid = At.X + 220;
	Fitted(P, Uni(Guest.Name), { Mid, At.Y + 28 }, 400, EFont::Sign, 46, Mustard);
	P.Text(Guest.By.empty() ? FString(TEXT("Nobody knows who made it")) : TEXT("By ") + Uni(Guest.By), { Mid, At.Y + 92 }, EFont::ExtraBold, 27, Cream, EAlign::Center);
	P.Fill({ At.X + 20, At.Y + 142 }, { 400, 4 }, Hex(0x0E1B28, .6f));
	Fitted(P, InShort(Guest), { Mid, At.Y + 160 }, 400, EFont::ExtraBold, 27, Cream);
	float Y = At.Y + 212;
	const TArray<FString> All = Special(Guest);
	for (int I = 0; I < All.Num() && I < 11; ++I, Y += 38) { P.Star({ At.X + 36, Y + 17 }, 11, Mustard); Fitted(P, I == 10 && All.Num() > 11 ? FString::Printf(TEXT("and %d more surprises"), All.Num() - 10) : All[I], { At.X + 58, Y }, 360, EFont::Bold, 25, Cream, EAlign::Left); }
	if (!All.Num()) P.Wrapped(TEXT("The usual rules. Only the island is new."), { At.X + 24, Y }, 392, EFont::Bold, 26, Cream, 1.12f, EAlign::Center);
	P.Wrapped(Guest.bProven ? TEXT("Whoever made it has won it. So it can be done.") : TEXT("Nobody says that this can be won."), { At.X + 24, At.Y + 656 }, 392, EFont::ExtraBold, 25, Guest.bProven ? Green : Cream, 1.12f, EAlign::Center);
	// A game that waits here goes on with the big button, as on the shelf.
	const int Wave = Waits(); const bool bWaits = Wave > 0;
	if (bWaits) M.Button(P, "StartOver", EPlate::Cream, { At.X + 280, At.Y + 734 }, { 140, 96 }, TEXT("Start over"), 24, [this, &M] { Play(M); }, nullptr, true);
	M.Button(P, "MakerPlay", EPlate::Mustard, { At.X + 20, At.Y + 734 }, { bWaits ? 250.f : 400.f, 96 }, bWaits ? FString::Printf(TEXT("Continue wave %d"), Wave) : FString(TEXT("Play it")), bWaits ? 26 : 42, [this, &M, bWaits]
	{
		if (!bWaits) { Play(M); return; }
		M.Sound(TEXT("ui_click"), 3); if (!Board.Resume()) M.Shake("MakerPlay");
	}, nullptr, true);
	const bool bHave = Mine.ContainsByPredicate([this](const Tide::Draft& One) { return One == Guest; });
	M.Button(P, "KeepIt", bHave ? EPlate::Off : EPlate::Teal, { At.X + 20, At.Y + 844 }, { 400, 86 }, bHave ? TEXT("It's yours now") : TEXT("Keep it"), 32, [this, &M, bHave]
	{
		if (bHave || Mine.Num() >= MostMine) { M.Shake("KeepIt"); return; }
		Mine.Add(Guest); Picked = Mine.Num() - 1; Here = -1; Keep(); M.Sound(TEXT("unlock_new"));
	}, nullptr, true);
}

void FTideMaker::ShowShare(SMenuScreens& M, FPainter& P, float X)
{
	Board.Scenery(M, P, Tide::Homemade, true, .34f);
	Head(M, P, TEXT("It's copied!"));
	const FVector2f At(X + 390, 130), Size(1140, 820);
	P.Plate(EPlate::Rivets, At, Size);
	P.Text(TEXT("Send it to a friend."), { At.X + 570, At.Y + 34 }, EFont::Sign, 50, Mustard, EAlign::Center);
	P.Text(TEXT("They copy it, open Your islands and press Paste a code."), { At.X + 570, At.Y + 108 }, EFont::ExtraBold, 29, Cream, EAlign::Center);
	Little(P, D, { At.X + 60, At.Y + 180 }, 1.1f);
	const float Left = At.X + 446;
	Fitted(P, Uni(D.Name), { Left, At.Y + 180 }, 640, EFont::Sign, 44, Mustard, EAlign::Left);
	P.Text(InShort(D), { Left, At.Y + 240 }, EFont::ExtraBold, 27, Cream);
	P.Text(TEXT("Made by"), { Left, At.Y + 302 }, EFont::ExtraBold, 27, Cream);
	NamePlate(M, P, "MakerBy", 2, { Left + 130, At.Y + 288 }, { 420, 64 });
	P.Wrapped(D.bProven ? TEXT("You've won it, and the code says so.") : TEXT("You haven't won it yet. Win it once, and the code says so."), { Left, At.Y + 372 }, 640, EFont::Bold, 25, D.bProven ? Green : Cream);
	// The code itself, in rows that are easy to check
	P.Fill({ At.X + 60, At.Y + 456 }, { 1020, 220 }, Hex(0x0E1B28, .6f), 16);
	const int Row = Letters.Len() > 260 ? 72 : 48;
	const float Px = Letters.Len() > 260 ? 22 : 32;
	for (int I = 0, N = 0; I < Letters.Len() && N < 7; I += Row, ++N) Fitted(P, N == 6 && I + Row < Letters.Len() ? Letters.Mid(I, Row - 24) + TEXT("...  and the rest") : Letters.Mid(I, Row), { At.X + 570, At.Y + 472 + N * Px * 1.3f }, 990, EFont::Bold, Px, Cream);
	M.Button(P, "CopyCode", EPlate::Teal, { At.X + 60, At.Y + 700 }, { 500, 92 }, TEXT("Copy it again"), 32, [this, &M] { ShowCode(M); M.Spots.Focus("CopyCode"); }, nullptr, true);
	M.Button(P, "Done", EPlate::Mustard, { At.X + 580, At.Y + 700 }, { 500, 92 }, TEXT("Done"), 36, [this, &M] { Back(M); }, nullptr, true);
}

/** The end page has its usual sign, numbers and picture. Only what to press is different. Mid is the middle of the screen, Y where the big signs stand. */
void FTideMaker::Ending(SMenuScreens& M, FPainter& P, float Mid, float Y)
{
	Recognise();
	const bool bWon = Board.Game.State == Tide::Phase::Won, bGuest = Page == EPage::Friend;
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	const FVector2f BigLeft(Mid - 880, Y), BigRight(Mid + 34, Y), LowLeft(Mid - 880, Y + 126), LowRight(Mid + 34, Y + 126), Left(840, 108), Right(816, 108);
	const auto Away = [this, &M](const TCHAR* Spot_) { Board.bSetup = true; Board.View = FTideBoard::EView::Maker; M.PageAt = M.Now; if (Page == EPage::Bench) Settle(); M.Sound(TEXT("ui_click"), 3); M.Spots.Focus(Spot_); };
	const auto Repeat = [this] { EndedBefore = -1; Board.Begin(Tide::Homemade, 0); };
	const auto Tell = [this, &M, Away, bGuest] { if (bGuest) Enter(EPage::Shelf); Away(TEXT("MakerPlay")); if (!bGuest) ShowCode(M); };
	const TCHAR* const There = bGuest ? TEXT("Back to it") : Page == EPage::Shelf ? TEXT("Your islands") : TEXT("Change it");
	const TCHAR* const On = bGuest ? TEXT("Your islands") : TEXT("Share it");
	// Whoever has just won their own island wants to show it. Everybody else wants another go.
	const bool bShow = bWon && !bGuest;
	if (Board.Ended >= 0 && (EndedBefore < 0 || Board.Ended < EndedBefore) && bShow) M.Spots.Focus("ShareWin"); // the page is there now
	EndedBefore = Board.Ended;
	if (bShow) M.Button(P, "ShareWin", EPlate::Mustard, BigRight, Right, On, 46, Tell, &Key, false);
	else M.Button(P, "Again", EPlate::Mustard, BigRight, Right, bWon ? TEXT("Play again") : TEXT("Try again"), 46, Repeat, &Key, false);
	if (bWon)
	{
		M.Button(P, "Endless", EPlate::Cream, BigLeft, Left, TEXT("Keep going, as long as it holds"), 34, [this, &M] { Board.GoOn(M); }, nullptr, true);
		M.Button(P, "Workbench", EPlate::Teal, LowLeft, { 540, 84 }, There, 30, [Away] { Away(TEXT("MakerPlay")); }, nullptr, true);
	}
	else
	{
		M.Button(P, "Workbench", EPlate::Cream, BigLeft, Left, There, 40, [Away] { Away(TEXT("MakerPlay")); }, nullptr, true);
		P.Text(bGuest ? TEXT("Tell your friend that this is not fair.") : TEXT("Too hard? It's your island. Change it."), LowLeft + FVector2f(420, 22), EFont::ExtraBold, 30, Cream, EAlign::Center, 4);
	}
	if (bShow) M.Button(P, "Again", EPlate::Cream, LowRight, { 816, 84 }, TEXT("Play again"), 30, Repeat, nullptr, true);
	else M.Button(P, "ShareWin", EPlate::Cream, LowRight, { 816, 84 }, On, 30, Tell, nullptr, true);
}

void FTideMaker::Paint(SMenuScreens& M, FPainter& P, float X)
{
	EndedBefore = -1;
	Rows.Reset(); Hint.Reset();
	switch (Page)
	{
	case EPage::Shelf: ShowShelf(M, P); break;
	case EPage::Friend: ShowFriend(M, P, X); break;
	case EPage::Share: ShowShare(M, P, X); break;
	default: ShowBench(M, P, X); break;
	}
}

void FTideMaker::Tuning(FTunePage& P)
{
	P.Switch(TEXT("Robots try out the island you draw"), "TideTries", [] { return bTries; }, [](bool V) { bTries = V; }).Starts(1);
	P.Number(TEXT("How many robots"), TEXT(""), "TideRobots", 1, 1, 12, 0, [] { return double(Robots); }, [](double V) { Robots = int(V); if (auto* B = FTideBoard::Live; B && B->Maker) B->Maker->Judges.Restart(); }).Starts(6);
	P.Action(TEXT("Play a surprise island"), [] { if (auto* B = FTideBoard::Live) { static unsigned Next = 100; Tide::Install(Tide::Surprise(++Next)); B->Begin(Tide::Homemade, 0); } });
}

// ---------------------------------------------------------------- what the board asks

bool FTideBoard::Makes(SMenuScreens& M, FKey Key, bool bRepeat) { return bSetup && View == EView::Maker && Maker && Maker->Press(M, Key, bRepeat); }
bool FTideBoard::Makes(SMenuScreens& M, FVector2f Way) { return bSetup && View == EView::Maker && Maker && Maker->Step(M, Way); }
void FTideBoard::MakerPage(SMenuScreens& M, FPainter& P, float X)
{
	if (!Maker) Maker = MakeShared<FTideMaker>(*this);
	Maker->Paint(M, P, X);
}
void FTideBoard::OpenMaker(SMenuScreens& M)
{
	if (!Maker) Maker = MakeShared<FTideMaker>(*this);
	M.Sound(TEXT("ui_click"), 3);
	Maker->Open(M);
}
