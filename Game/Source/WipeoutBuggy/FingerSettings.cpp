// The settings for fingers, in a round, in a race and everywhere else. See FingerSettings.h, and GameSettings.h for the rows.
#include "FingerSettings.h"
#include "Fingers.h"
#include "PhoneHeat.h"
#include "PhoneScreen.h"
#include "TouchControls.h"
#include "WorldOff.h"

using namespace Sign;

namespace FingerSettingsLocal
{
	static const TCHAR* const Names[] = { TEXT("Comfort"), TEXT("Driving"), TEXT("Touch"), TEXT("Picture"), TEXT("Sound") };
	/** Where the rows begin, under the strip with the pages. */
	static constexpr float Begin = 124.f;
	static FName RowId(FName Key) { return FName(*(TEXT("Row_") + Key.ToString())); }
	static FName OptionId(int32 i) { return FName(*FString::Printf(TEXT("Opt_%d"), i)); }
	/** Where a page's rows are: in place of the PC's keys and buttons, a phone has the page for fingers, and that one is the last. */
	static int32 Place(int32 Tab) { return Tab == 2 ? 4 : Tab > 2 ? Tab - 1 : Tab; }
	static int32 ChoiceOf(const FSettingRow& R, int32 V) { return R.Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; }); }
}
using namespace FingerSettingsLocal;

void FFingerSettings::Open(int32 To)
{
	FGameSettings& S = FGameSettings::Get();
	Were.Reset();
	for (const FSettingPage& One : S.Pages()) for (const FSettingRow& R : One.Rows) Were.Add(R.Key, S.Num(R.Key));
	bAsking = false; ListOf = NAME_None;
	Tab = To;
	Rewind();
	Spots.ForgetButtons();
	Spots.Focus(NAME_None);
}

void FFingerSettings::Rewind() { Scroll = 0.f; Sliders.Reset(); LetGo(); }

void FFingerSettings::Turn(int32 To)
{
	Tab = To;
	Rewind();
	Spots.ForgetButtons();
	Spots.Focus(NAME_None);
	Say(TEXT("ui_click"), 3);
}

bool FFingerSettings::Uncover(bool bLoud)
{
	if (!IsCovered()) return false;
	bAsking = false; ListOf = NAME_None;
	Spots.ForgetButtons();
	Spots.Focus(Before);
	if (bLoud) Say(TEXT("ui_back"), 2);
	return true;
}

bool FFingerSettings::ShowsPicture() const { return Tab == PicturePage && (FWorldOff::ForcePhone > 0 || (FPhoneHeat::On() && Fingers::Used())) && Host.Beside && Host.Beside(); }

TArray<const FSettingRow*> FFingerSettings::Shown() const
{
	TArray<const FSettingRow*> All;
	const TArray<FSettingPage>& Pages = FGameSettings::Get().Pages();
	if (Pages.IsValidIndex(Place(Tab))) for (const FSettingRow& R : Pages[Place(Tab)].Rows) if (!FGameSettings::HiddenOnPhone(R.Key)) All.Add(&R);
	return All;
}

// ---------------------------------------------------------------- changing something

void FFingerSettings::Put(const FSettingRow& Row, int32 To)
{
	FGameSettings& S = FGameSettings::Get();
	if (To == S.Num(Row.Key)) return;
	Say(TEXT("ui_hop"), 6);
	S.Set(Row.Key, To, World());
	if (Host.Changed) Host.Changed(Row.Key);
}

void FFingerSettings::Slide(float X)
{
	const FSlider* S = Held ? Sliders.FindByPredicate([this](const FSlider& One) { return One.Row == Held; }) : nullptr;
	if (!S) return;
	const FSettingRow& R = *Held;
	Put(R, FMath::Clamp(FMath::RoundToInt((R.Least + FMath::Clamp((X - S->At.X) / S->Size.X, 0.f, 1.f) * (R.Most - R.Least)) / R.Step) * R.Step, R.Least, R.Most));
}

void FFingerSettings::SetAll(TFunctionRef<int32(const FSettingRow&)> To)
{
	FGameSettings& S = FGameSettings::Get();
	// The page for fingers also has the places of the buttons, which are no rows to see.
	TArray<const FSettingRow*> All;
	if (Tab == 2) { for (const FSettingRow& R : S.Pages()[Place(Tab)].Rows) All.Add(&R); }
	else All = Shown();
	for (const bool bPreset : { false, true })
		for (const FSettingRow* R : All)
			if ((R->Key == "heat") == bPreset) { S.Set(R->Key, To(*R), World(), false); if (Host.Changed) Host.Changed(R->Key); }
	S.Keep();
}

void FFingerSettings::Ask()
{
	bAsking = true;
	Before = Spots.Current;
	Spots.ForgetButtons();
	Spots.Focus("No");
	Say(TEXT("ui_click"), 3);
}

void FFingerSettings::Answer(bool bYes)
{
	if (!bAsking) return;
	Uncover();
	Say(bYes ? TEXT("ui_click") : TEXT("ui_back"), bYes ? 3 : 2);
	if (bYes) SetAll([](const FSettingRow& R) { return R.Default; });
}

// ---------------------------------------------------------------- the finger

void FFingerSettings::Finger(ETouchType::Type Type, FVector2f At, float Unit)
{
	if (Type == ETouchType::Began)
	{
		bDown = true; bMoved = bSlides = false; Held = nullptr;
		From = Was = At; FocusWas = Spots.Current;
		if (Spots.Hover(At) && FocusWas != Spots.Current) Say(TEXT("ui_hop"), 6); // the ring shows what is under the finger
		// The strip at the top and the one at the bottom lie over the rows.
		if (!IsCovered() && At.Y >= Begin - 8.f && At.Y < SliderBottom)
			for (const FSlider& S : Sliders)
				if (At.X > S.At.X - 24.f && At.X < S.At.X + S.Size.X + 24.f && At.Y > S.At.Y - 20.f && At.Y < S.At.Y + S.Size.Y + 20.f) { Held = S.Row; break; }
		return;
	}
	if (!bDown) return;
	const bool bUp = Type == ETouchType::Ended;
	if (bSlides) { Slide(At.X); if (bUp) LetGo(); return; }
	const FVector2f Way = At - From;
	if (!bMoved && Way.Size() > (Held ? 16.f : 26.f) * Unit)
	{
		bMoved = true;
		if (Held && FMath::Abs(Way.X) > FMath::Abs(Way.Y) * 1.3f)
		{
			bSlides = true;
			Spots.Focus(RowId(Held->Key));
			Slide(At.X);
			if (bUp) LetGo();
			return;
		}
		Held = nullptr;
		Spots.Focus(FocusWas);
	}
	if (bMoved && !IsCovered()) Scroll -= At.Y - Was.Y;
	Was = At;
	if (!bUp) return;
	const bool bTap = !bMoved;
	const FSettingRow* Slid = Held;
	LetGo();
	if (!bTap) return;
	if (Slid) { Held = Slid; Spots.Focus(RowId(Slid->Key)); Slide(At.X); Held = nullptr; Fingers::Tick(); return; }
	if (Spots.Hover(At)) { Fingers::Tick(); Spots.Act(); }
	else if (!ListOf.IsNone()) Uncover(true); // beside a list: it goes away
}

// ---------------------------------------------------------------- pieces

void FFingerSettings::Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck)
{
	if (!bUnder) Spots.Add({ Id, At, Size, MoveTemp(Act), bNoDuck });
}

void FFingerSettings::Button(FPainter& P, FName Id, EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, bool bNoDuck)
{
	const bool bOn = On(Id);
	const FPainter B = P.Group(At, Size, bOn ? 1.04f : 1.f);
	if (bOn) B.FocusRing({ 0, 0 }, Size);
	B.Plate(Kind, { 0, 0 }, Size);
	Px = FMath::Min(Px, Px * (Size.X - 44.f) / FMath::Max(Measure(Text, Font(EFont::Sign, Px)).X, 1.f));
	B.Text(Text, { Size.X * .5f, Size.Y * .5f - Px * .70f }, EFont::Sign, Px, Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream, EAlign::Center);
	P.Layer = B.Layer;
	Add(Id, At, Size, MoveTemp(Act), bNoDuck);
}

/** The page goes on below: an arrow on a dark strip of its own, so it never lies on something to tap. */
void FFingerSettings::More(FPainter& P, FVector2f At, float By, float Left, float Right)
{
	const FVector2f Size(220.f, 74.f);
	const float Y = At.Y - 10.f;
	SliderBottom = FMath::Min(SliderBottom, Y);
	P.Fill({ Left, Y }, { Right - Left, H - Y + SheetRim.Bottom }, Ink);
	Add("MoreStrip", { Left, Y }, { Right - Left, H - Y }, [] {});
	Button(P, "MoreDown", EPlate::Mustard, At, Size, FString(), 30, [this, By] { Scroll += By; Say(TEXT("ui_hop"), 2); });
	PhoneArrow(P, At, Size, 1);
}

// ---------------------------------------------------------------- the page

void FFingerSettings::Page(FPainter& P, float InW, float InH, double InNow)
{
	W = InW; H = InH; Now = InNow;
	bUnder = IsCovered();
	Sliders.Reset(); SliderBottom = 1e9f;
	const bool bPicture = Tab == PicturePage && FPhoneHeat::On();
	if (!(Host.Behind && Host.Behind(P)) && !(bPicture && ShowsPicture())) P.Fill({ -SheetRim.Left, -SheetRim.Top }, { W + SheetRim.Left + SheetRim.Right, H + SheetRim.Top + SheetRim.Bottom }, Hex(0x0E1B28, .72f));
	if (bPicture) Picture(P); else Rows(P);
	// The strip with the pages lies over the rows, also for the finger.
	const FVector2f StripAt(-SheetRim.Left, -SheetRim.Top), Strip(W + SheetRim.Left + SheetRim.Right, Begin - 8.f + SheetRim.Top);
	P.Fill(StripAt, Strip, Ink);
	Add("Strip", StripAt, Strip, [] {});
	Button(P, "Leave", EPlate::Cream, { 14, 10 }, { 220, 96 }, TEXT("Back"), 34, [this] { if (Host.Leave) Host.Leave(); });
	const float Wide = (W - 262.f) / 5.f;
	for (int32 i = 0; i < 5; ++i)
		Button(P, FName(*FString::Printf(TEXT("Page%d"), i)), i == Tab ? EPlate::Mustard : EPlate::Navy, { 248 + i * Wide, 10 }, { Wide - 14, 96 }, Names[i], 34, [this, i] { Turn(i); });
	bUnder = false;
}

/** One wide list with everything a finger needs: the words on the left, a long slider or one big button on the right. */
void FFingerSettings::Rows(FPainter& P)
{
	FGameSettings& S = FGameSettings::Get();
	constexpr float Step = 118.f;
	const TArray<const FSettingRow*> All = Shown();
	const float Most = FMath::Max((All.Num() + (Tab == 2 ? 2 : 1)) * Step - (H - Begin), 0.f);
	Scroll = FMath::Clamp(Scroll, 0.f, Most);
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FSettingRow& R = *All[i];
		const FVector2f A(14, Begin + i * Step - Scroll), Row(W - 28, Step - 10);
		if (A.Y + Row.Y < Begin || A.Y > H + 40.f) continue;
		const FName Id = RowId(R.Key);
		P.Fill(A, Row, Navy, 14);
		if (On(Id)) P.FocusRing(A, Row, 14);
		const int32 V = S.Num(R.Key);
		const TCHAR* What = R.Key == "signs" ? TEXT("Few: your health, and the rest only when it changes.")
			: R.Key == "cam" ? (Host.bRace && V == 2 ? TEXT("There are no surfers to watch in a race, so the view stays behind the car.") : TEXT("Free look: a finger turns the view. Steering never changes."))
			: R.Key == "camflip" ? TEXT("Flipped: moving the finger up looks down.") : R.What;
		const float Right = 640.f, X = A.X + Row.X - Right - 20.f, Room = X - A.X - 56.f;
		P.Text(R.Label, A + FVector2f(26, 10), EFont::ExtraBold, 36, Cream);
		float Px = 27.f;
		if (LineCount(What, Room, Font(EFont::Bold, Px)) > 1) Px = 23.f;
		while (Px > 18.f && LineCount(What, Room, Font(EFont::Bold, Px)) > 2) Px -= 1.f;
		P.Wrapped(What, A + FVector2f(26, LineCount(What, Room, Font(EFont::Bold, Px)) > 1 ? 51 : 58), Room, EFont::Bold, Px, Hex(0xC9D2D6), 1.02f);
		if (R.IsSlider())
		{
			const FVector2f B(X, A.Y + 32), BS(Right - 130, 44);
			const float Share = float(V - R.Least) / (R.Most - R.Least);
			P.Bar(B, BS, Share, Water, 12, true);
			P.Circle({ B.X + BS.X * Share, B.Y + 22 }, 32, Mustard, 5, Ink);
			P.Text(FString::FromInt(V) + R.Unit, { X + Right, A.Y + 32 }, EFont::Black, 38, Cream, EAlign::Right);
			if (!bUnder) Sliders.Add({ &R, B, BS });
			Add(Id, A, Row, [] {});
			continue;
		}
		const int32 I = ChoiceOf(R, V);
		P.Outlined({ X, A.Y + 12 }, { Right, Row.Y - 24 }, R.Options.Num() == 2 && I == 1 ? Teal : NavyLight, 14);
		P.Text(R.Options.IsValidIndex(I) ? R.Options[I].Value : FString(), { X + Right * .5f, A.Y + 29 }, EFont::Black, 38, Cream, EAlign::Center);
		Add(Id, A, Row, [this, &R]
		{
			const int32 Is = FMath::Max(ChoiceOf(R, FGameSettings::Get().Num(R.Key)), 0);
			if (R.Options.Num() <= 2) { Put(R, R.Options[(Is + 1) % R.Options.Num()].Key); return; }
			ListOf = R.Key; Before = Spots.Current;
			Spots.ForgetButtons();
			Spots.Focus(OptionId(Is));
			Say(TEXT("ui_click"), 3);
		});
	}
	const float End = Begin + All.Num() * Step - Scroll;
	if (End < H + 40.f)
	{
		Button(P, "Reset", EPlate::Cream, { 14, End }, { 420, Step - 16 }, TEXT("Reset this page"), 32, [this] { Ask(); });
		if (Tab == 2 && Host.Thumbs && Host.Thumbs()) Button(P, "MoveButtons", EPlate::Mustard, { 454, End }, { W - 468, Step - 16 }, TEXT("Move the buttons"), 36, [this] { if (STouchControls* T = Host.Thumbs()) T->Arrange(true); });
	}
	if (Tab == 2 && End + Step < H + 40.f)
		Button(P, "HintsAgain", EPlate::Navy, { 14, End + Step }, { W - 28, Step - 16 }, Now - AgainAt < 4. ? TEXT("They're coming back!") : TEXT("Show the hints again"), 34, [this] { STouchControls::TellAgain(); AgainAt = Now; Say(TEXT("ui_click"), 3); });
	if (Scroll < Most - 20.f) More(P, { W * .5f - 110, H - 82 }, Step * 4.f, -SheetRim.Left, W + SheetRim.Right);
}

void FFingerSettings::Picture(FPainter& P)
{
	FGameSettings& S = FGameSettings::Get();
	constexpr float Step = 126.f, Presets = 206.f;
	const bool bBeside = ShowsPicture(); // the game stands still behind it, and every change shows there at once
	const float PW = bBeside ? FMath::Min(W * .62f, 1000.f) : W - 28.f, X0 = bBeside ? 8.f : 14.f;
	TArray<const FSettingRow*> All = Shown();
	All.RemoveAll([](const FSettingRow* R) { return R->Key == "heat"; });
	constexpr float PaceMore = 40.f; // the line about frames per second has the most to say
	const float Most = FMath::Max(Presets + All.Num() * Step + PaceMore + 112.f - (H - Begin), 0.f);
	Scroll = FMath::Clamp(Scroll, 0.f, Most);
	if (bBeside)
	{
		P.Fill({ -SheetRim.Left, Begin - 8.f }, { SheetRim.Left + X0 + PW + 12.f, H - Begin + 8.f + SheetRim.Bottom }, Hex(0x0E1B28, .9f));
		P.Text(TEXT("This is your picture now"), { (X0 + PW + 12.f + W) * .5f, H - 54.f }, EFont::ExtraBold, 29, Cream, EAlign::Center, 5);
	}
	const auto Small = [&P](const FString& Words, FVector2f At, float Room, float Px, int32 Lines, const FLinearColor& C)
	{
		while (Px > 18.f && LineCount(Words, Room, Font(EFont::Bold, Px)) > Lines) Px -= 1.f;
		P.Wrapped(Words, At, Room, EFont::Bold, Px, C, 1.06f);
	};
	// All choices of one line, side by side. One tap picks.
	const auto Choices = [&](const FSettingRow& R, FVector2f At, FVector2f Size, float Px)
	{
		TArray<const TPair<int32, FString>*> Can;
		for (const auto& O : R.Options) if (R.Key != "pace" || O.Key != 3 || FPhoneHeat::MostFrames() >= 120) Can.Add(&O);
		const int32 Is = S.Num(R.Key);
		const float Cell = Size.X / FMath::Max(Can.Num(), 1);
		for (int32 i = 0; i < Can.Num(); ++i)
		{
			const FVector2f A = At + FVector2f(i * Cell, 0), Box(Cell - 8.f, Size.Y);
			const bool bIs = Can[i]->Key == Is;
			const FName Id(*FString::Printf(TEXT("Seg_%s_%d"), *R.Key.ToString(), Can[i]->Key));
			if (On(Id)) P.FocusRing(A, Box, 12);
			P.Outlined(A, Box, bIs ? Mustard : NavyLight, 12, 3);
			const float K = FMath::Min(1.f, (Box.X - 14.f) / FMath::Max(Measure(Can[i]->Value, Font(EFont::Black, Px)).X, 1.f));
			P.Text(Can[i]->Value, A + FVector2f(Box.X * .5f, Box.Y * .5f - Px * K * .68f), EFont::Black, Px * K, bIs ? Ink : Cream, EAlign::Center);
			Add(Id, A, Box, [this, &R, To = Can[i]->Key] { Put(R, To); });
		}
	};

	// ---- the presets
	float Y = Begin - Scroll;
	if (const FSettingRow* Heat = S.Row("heat"); Heat && Y + Presets > Begin)
	{
		static const TCHAR* const Means[] = { TEXT("The simplest picture. The phone stays cool and the battery lasts longest."), TEXT("A good picture that a phone can keep up for a long time."), TEXT("As rich as your phone can show it. How smooth it moves is the line below."), TEXT("Your own mix from the lines below.") };
		Choices(*Heat, { X0, Y + 4.f }, { PW + 8.f, 92.f }, 34);
		Small(Means[FMath::Clamp(S.Num("heat"), 0, 3)], { X0 + 10.f, Y + 106.f }, PW - 20.f, 27, 1, Cream);
		Small(FPhoneHeat::Words(), { X0 + 10.f, Y + 142.f }, PW - 20.f, 25, 2, Mustard);
	}
	Y += Presets;

	for (const FSettingRow* One : All)
	{
		const FSettingRow& R = *One;
		const float Extra = R.Key == "pace" ? PaceMore : 0.f;
		const FVector2f A(X0, Y), Row(PW, Step - 10.f + Extra);
		Y += Step + Extra;
		if (A.Y + Row.Y < Begin || A.Y > H + 40.f) continue;
		P.Fill(A, Row, Navy, 14);
		const float Words = Row.X * .40f - 30.f, X = A.X + Row.X * .40f, Right = Row.X * .60f - 12.f;
		const float K = FMath::Min(1.f, Words / FMath::Max(Measure(R.Label, Font(EFont::ExtraBold, 33)).X, 1.f));
		P.Text(R.Label, A + FVector2f(20, 8), EFont::ExtraBold, 33 * K, Cream);
		const int32 V = S.Num(R.Key);
		FString What = R.What;
		if (R.Key == "pace" && V == 3 && FPhoneScreen::Failed()) What = FString::Printf(TEXT("No 120: %s. So you get 60, and it tries again by itself."), FPhoneScreen::Why());
		else if (R.Key == "pace")
			What = (V == 3 ? (FPhoneHeat::bBetween120 ? TEXT("Extra smooth. Needs a bit more battery than 60. ") : TEXT("Smoothest in races. In big waves it can drop, and your phone gets warm faster. ")) : V == 1 ? TEXT("Always smooth, even when warm. ") : V == 2 ? TEXT("Saves the most battery. ") : TEXT("Less when the phone gets warm. ")) + FString(TEXT("Now: ")) + FPhoneHeat::Why() + TEXT(".");
		// What the chosen step costs, measured on the Mac on 1 January 2027: of about 3.8 W for the whole phone, Full sharpness takes up to 1 W more than Medium, High 0.3 W, and the farthest two things 0.1 W.
		if (FGameSettings::IsPhonePicture(R.Key) && R.Key != "pic_crowd")
			What += R.Key == "pic_sharp" ? (V >= 3 ? TEXT(" Costs a lot of battery.") : V == 2 ? TEXT(" Costs some battery.") : V == 1 ? TEXT("") : TEXT(" Saves battery."))
				: (R.Key == "pic_far" && V >= 3) || (R.Key == "pic_shadows" && V >= 2) ? TEXT(" Costs a little battery.")
				: R.Key == "pic_far" || R.Key == "pic_shadows" ? TEXT("") : TEXT(" Costs no battery.");
		Small(What, A + FVector2f(20, 51), Words, 24, Extra > 0.f ? 4 : 2, Hex(0xC9D2D6));
		if (!R.IsSlider()) { Choices(R, { X, A.Y + 14.f }, { Right + 8.f, Row.Y - 28.f }, 31); continue; }
		const FVector2f B(X + 20.f, A.Y + 36), BS(Right - 150, 44);
		const float Share = float(V - R.Least) / (R.Most - R.Least);
		P.Bar(B, BS, Share, Water, 12, true);
		P.Circle({ B.X + BS.X * Share, B.Y + 22 }, 32, Mustard, 5, Ink);
		P.Text(FString::FromInt(V) + R.Unit, { X + Right, A.Y + 36 }, EFont::Black, 34, Cream, EAlign::Right);
		if (!bUnder) Sliders.Add({ &R, B, BS });
		Add(RowId(R.Key), A, Row, [] {});
	}

	// ---- back
	if (Y < H + 40.f)
	{
		bool bNew = false;
		for (const FSettingRow* R : Shown()) if (const int32* Old = Were.Find(R->Key)) bNew |= *Old != S.Num(R->Key);
		const float Half = (PW - 12.f) * .5f;
		Button(P, "Undo", bNew ? EPlate::Mustard : EPlate::Off, { X0, Y }, { Half, 96 }, TEXT("Back to how it was"), 31, [this, bNew]
		{
			if (!bNew) return;
			SetAll([this](const FSettingRow& R) { const int32* Old = Were.Find(R.Key); return Old ? *Old : FGameSettings::Get().Num(R.Key); });
			Say(TEXT("ui_back"), 2);
		});
		Button(P, "Reset", EPlate::Cream, { X0 + Half + 12.f, Y }, { Half, 96 }, TEXT("As the game came"), 31, [this] { SetAll([](const FSettingRow& R) { return R.Default; }); Say(TEXT("ui_back"), 2); });
	}
	if (Scroll < Most - 20.f) More(P, { X0 + PW * .5f - 110, H - 82 }, Step * 4.f, -SheetRim.Left, bBeside ? X0 + PW + 12.f : W + SheetRim.Right);
}

// ---------------------------------------------------------------- what lies over it

void FFingerSettings::Top(FPainter& P, float InW, float InH)
{
	W = InW; H = InH;
	P.Fill({ -SheetRim.Left, -SheetRim.Top }, { W + SheetRim.Left + SheetRim.Right, H + SheetRim.Top + SheetRim.Bottom }, Hex(0x0E1B28, .62f));
	if (bAsking) Question(P); else if (!ListOf.IsNone()) List(P);
}

void FFingerSettings::List(FPainter& P)
{
	const FSettingRow* R = FGameSettings::Get().Row(ListOf);
	if (!R) { ListOf = NAME_None; return; }
	const int32 Many = R->Options.Num(), Columns = Many > 20 ? 3 : Many > 8 ? 2 : 1, Lines = FMath::DivideAndRoundUp(Many, Columns);
	const float Wide = Columns > 1 ? 340.f : 460.f, High = FMath::Min(112.f, (H - 260.f) / Lines);
	const FVector2f Size(FMath::Max(Columns * Wide + 80.f, 560.f), Lines * High + 240.f), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	const float Px = FMath::Min(48.f, 48.f * (Size.X - 70.f) / FMath::Max(Measure(R->Label, Font(EFont::Sign, 48)).X, 1.f));
	P.Text(R->Label, { At.X + Size.X * .5f, At.Y + 32 + (48.f - Px) * .7f }, EFont::Sign, Px, Mustard, EAlign::Center);
	const float Left = At.X + (Size.X - Columns * Wide) * .5f;
	const int32 V = FGameSettings::Get().Num(R->Key);
	for (int32 i = 0; i < Many; ++i)
	{
		const FName Id = OptionId(i);
		const FVector2f C(Left + i / Lines * Wide + 7, At.Y + 112 + i % Lines * High + 5), Box(Wide - 14, High - 10);
		const bool bHere = R->Options[i].Key == V;
		if (On(Id)) P.FocusRing(C, Box, 12, Cream);
		P.Outlined(C, Box, bHere ? Mustard : NavyLight, 12);
		P.Text(R->Options[i].Value, C + FVector2f(Box.X * .5f, Box.Y * .5f - 21), EFont::Black, 32, bHere ? Ink : Cream, EAlign::Center);
		Add(Id, C, Box, [this, R, To = R->Options[i].Key] { Uncover(); Put(*R, To); });
	}
	Button(P, "CloseList", EPlate::Cream, { At.X + Size.X * .5f - 115, At.Y + Size.Y - 100 }, { 230, 68 }, TEXT("Back"), 28, [this] { Uncover(true); });
}

void FFingerSettings::Question(FPainter& P)
{
	const FString Title = FString::Printf(TEXT("Reset “%s”?"), Names[FMath::Clamp(Tab, 0, 4)]), Text = TEXT("Everything on this page goes back to how it came. The other pages stay.");
	constexpr float Leading = 1.22f;
	const float TextH = 16.f + LineCount(Text, 760, Font(EFont::Bold, 32)) * 32.f * Leading;
	const FVector2f Size(920, 42 + 64 + TextH + 70 + 92 + 46), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	const float Px = FMath::Min(60.f, 60.f * 816.f / FMath::Max(Measure(Title, Font(EFont::Sign, 60)).X, 1.f));
	P.Text(Title, { At.X + 460, At.Y + 36 }, EFont::Sign, Px, Mustard, EAlign::Center);
	P.Wrapped(Text, { At.X + 80, At.Y + 122 }, 760, EFont::Bold, 32, Cream, Leading, EAlign::Center);
	const float Y = At.Y + 42 + 64 + TextH + 70;
	Button(P, "No", EPlate::Mustard, { At.X + 52, Y }, { 396, 92 }, TEXT("Leave it"), 32, [this] { Answer(false); }, false);
	Button(P, "Yes", EPlate::Red, { At.X + 472, Y }, { 396, 92 }, TEXT("Reset"), 32, [this] { Answer(true); }, false);
}

// ---------------------------------------------------------------- on a screen of its own

void FFingerSettings::Paint(const FPainter& Screen, FVector2f Full, float ViewScale, FPhoneSheet& Sheet, double InNow, float Dt)
{
	Spots.Begin();
	const FVector2f Room = PageRoom();
	Sheet = FPhoneSheet(Full, ViewScale, Room.X, Room.Y);
	FPainter P = Sheet.Painter(Screen);
	const double Time = FGameSettings::Live.bCalm ? 0. : InNow;
	Page(P, Sheet.Size.X, Sheet.Size.Y, InNow);
	if (FGameSettings::Get().bUnsaved)
	{
		P.Plate(EPlate::Red, { W * .5f - 420.f, H - 84.f }, { 840.f, 72.f });
		P.Text(TEXT("Can't save. Check the free space on your phone."), { W * .5f, H - 67.f }, EFont::Bold, 28, Cream, EAlign::Center);
	}
	if (IsCovered())
	{
		const FVector2f Over = TopRoom();
		Sheet = FPhoneSheet(Full, ViewScale, Over.X, Over.Y);
		FPainter Q = Sheet.Painter(Screen);
		Q.Layer = P.Layer + 1;
		Top(Q, Sheet.Size.X, Sheet.Size.Y);
		Spots.End();
		Spots.DrawDuck(Q, Dt, Time);
		P.Layer = Q.Layer;
	}
	else Spots.End();
	Screen.Layer = P.Layer;
	FPhoneSheet::Done();
}
