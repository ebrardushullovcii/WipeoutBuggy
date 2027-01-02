// The F1 menu for fingers. First every page as a big tile, then a page with tall lines. Dragging scrolls. Only a tap on a button or pulling a slider sideways changes something,
// so nobody changes a number by scrolling over it. With a mouse or a gamepad TuneView.cpp does all this.
#include "TuneView.h"
#include "Fingers.h"
#include "PhoneHeat.h"
#include "SignKit.h"
#include "TunePanel.h"

using namespace Sign;

namespace
{
	constexpr float PanelBroad = 1180.f, SideGap = 24.f, HeadHigh = 124.f, SlideRow = 196.f, PlainRow = 126.f, KeyHigh = 108.f, TileHigh = 108.f;
	const FLinearColor NewColor = Hex(0x73E6FF), SoftColor = Hex(0xFBF0D0, .6f), RailColor = Hex(0x3A5672), OffColor = Hex(0x8C99A6), DeepColor(0.012f, 0.03f, 0.055f, 0.96f);

	/** Smaller if it has to be, and in two lines before it gets too small to read. Mid is the middle of its height. */
	void FingerWords(const FPainter& P, const FString& S, FVector2f Mid, float Room, float Px, const FLinearColor& C, EAlign Align = EAlign::Left)
	{
		const float Is = Measure(S, Font(EFont::Bold, Px)).X;
		if (Is > Room * 1.25f && S.Contains(TEXT(" ")))
		{
			float Two = Px * .84f;
			while (Two > 17.f && LineCount(S, Room, Font(EFont::Bold, Two)) > 2) Two -= 1.f;
			const int32 Lines = FMath::Min(LineCount(S, Room, Font(EFont::Bold, Two)), 3);
			P.Wrapped(S, { Mid.X - (Align == EAlign::Center ? Room * .5f : Align == EAlign::Right ? Room : 0.f), Mid.Y - Two * (Lines * .55f + .12f) }, Room, EFont::Bold, Two, C, 1.1f, Align);
			return;
		}
		const float Fits = Px * FMath::Min(1.f, Room / FMath::Max(Is, 1.f));
		P.Text(S, { Mid.X, Mid.Y - Fits * .68f }, EFont::Bold, Fits, C, Align);
	}
}

int32 STuneView::PaintFinger(const FGeometry& Geo, FSlateWindowElementList& Out, int32 Layer) const
{
	UTunePanel& T = *Panel;
	const FVector2f Size(Geo.GetLocalSize());
	const float Rim = Fingers::Safe().Right / FMath::Max(Geo.Scale, .01f), High = 1080.f;
	const FPainter Whole(Out, Geo, Layer, false);
	FPainter P = Whole.Group({ Size.X - Rim - PanelBroad * Scale, 0 }, { PanelBroad, High }, Scale, 0.f, { 0, 0 });
	const int32 First = Spots.Num();
	Spots.Add({ ETunePart::Panel, 0, { 0, 0 }, { PanelBroad, High } });
	P.Fill({ 0, 0 }, { PanelBroad, High }, DeepColor);
	const TArray<int32> Shown = T.ShownPages();
	if (!Shown.Contains(T.Page)) bHome = true;
	float Y = HeadHigh + 10.f - Roll;
	const float Start = Y;
	const auto Seen = [&](float At, float Tall) { return At + Tall > HeadHigh && At < High; };
	const auto Press = [&](ETunePart Part, int32 Index, FVector2f At, FVector2f Box, const FString& Text, float Px, const FLinearColor& Color, bool bOff = false)
	{
		const bool bDown = Under.Is(Part, Index);
		P.Fill(At, Box, bDown ? Mustard : Color, 14);
		if (Text.Len()) FingerWords(P, Text, At + Box * .5f, Box.X - 24.f, Px, bDown ? Ink : bOff ? OffColor : Cream, EAlign::Center);
		Spots.Add({ Part, Index, At, Box });
	};

	if (bHome)
	{
		constexpr int32 Across = 3;
		constexpr float Gap = 12.f;
		const float TileWide = (PanelBroad - SideGap * 2.f - Gap * (Across - 1)) / Across;
		const auto Tiles = [&](const TCHAR* Title, const TArray<int32>& Of, const FLinearColor& Color)
		{
			if (Of.IsEmpty()) return;
			if (Seen(Y, 60.f)) P.Text(Title, { SideGap, Y + 8.f }, EFont::Sign, 36, Mustard);
			Y += 64.f;
			for (int32 n = 0; n < Of.Num(); ++n)
			{
				const FVector2f At(SideGap + n % Across * (TileWide + Gap), Y + n / Across * (TileHigh + Gap));
				if (Seen(At.Y, TileHigh)) Press(ETunePart::Tab, Of[n], At, { TileWide, TileHigh }, T.Pages[Of[n]].Name, 32, Color);
			}
			Y += FMath::DivideAndRoundUp(Of.Num(), Across) * (TileHigh + Gap) + 14.f;
		};
		TArray<int32> Last;
		for (const FString& Its : T.Recent) if (const int32 i = T.Pages.IndexOfByPredicate([&Its](const FTunePage& One) { return One.Name == Its; }); Shown.Contains(i) && Last.Num() < 3) Last.Add(i);
		Tiles(TEXT("Used last"), Last, Teal);
		for (uint8 G = 0; G <= uint8(ETuneGroup::More); ++G)
		{
			TArray<int32> Of;
			for (const int32 i : Shown) if (T.Pages[i].Group == ETuneGroup(G)) Of.Add(i);
			Tiles(FTuneGroups::NameOf(ETuneGroup(G)), Of, NavyLight);
		}
	}
	else
	{
		const TArray<FTuneLine>& Lines = T.Pages[T.Page].Lines;
		bool bAny = false;
		for (const int32 i : T.ShownLines(T.Page))
		{
			const FTuneLine& L = Lines[i];
			const bool bOff = T.Locked(L), bNew = T.Changed(L), bBack = bNew && !bOff && L.Set && L.Default.IsSet() && !L.bCareful;
			bAny |= bBack && !L.bKeep && !L.Key.IsNone();
			const float Tall = L.Slide ? SlideRow : PlainRow, A = Y;
			Y += Tall;
			if (!Seen(A, Tall)) continue;
			P.Fill({ 12, A }, { PanelBroad - 24, Tall - 8 }, Navy, 14);
			const FLinearColor C = bOff ? OffColor : bNew ? NewColor : Cream;
			const FString Now = L.Text ? L.Text() : FString();
			constexpr float BackWide = 190.f;
			const float Right = PanelBroad - SideGap - BackWide - 14.f; // the place for going back stays free, so nothing jumps
			if (bBack) Press(ETunePart::Reset, i, { PanelBroad - SideGap - BackWide, A + 5 }, { BackWide, L.Slide ? 72.f : KeyHigh }, TEXT("Put back"), 29, RailColor);
			if (L.Slide)
			{
				FingerWords(P, L.Name, { SideGap + 8, A + 40 }, Right - SideGap - 230.f, 34, C);
				FingerWords(P, Now, { Right, A + 40 }, 210, 38, C, EAlign::Right);
				const float B = A + 78.f, From = SideGap + KeyHigh + 44.f, Long = PanelBroad - 2.f * From, Mid = B + KeyHigh * .5f, Is = FMath::Clamp(float(L.Where()), 0.f, 1.f);
				const bool bHeld = Under.Is(ETunePart::Slider, i);
				P.Fill({ From, Mid - 11 }, { Long, 22 }, RailColor, 11);
				P.Fill({ From, Mid - 11 }, { FMath::Max(Long * Is, 12.f), 22 }, bOff ? OffColor : bNew ? NewColor : SoftColor, 11);
				P.Circle({ From + Long * Is, Mid }, bHeld ? 37.f : 31.f, bOff ? OffColor : Mustard, 5, Ink);
				Spots.Add({ ETunePart::Slider, i, { From - 36, B }, { Long + 72, KeyHigh } });
				Press(ETunePart::Less, i, { SideGap, B }, { KeyHigh, KeyHigh }, TEXT("-"), 60, NavyLight, bOff);
				Press(ETunePart::More, i, { PanelBroad - SideGap - KeyHigh, B }, { KeyHigh, KeyHigh }, TEXT("+"), 60, NavyLight, bOff);
				continue;
			}
			const float Mid = A + 5.f + KeyHigh * .5f, From = PanelBroad * .44f;
			if (!L.Change && !L.Press)
			{
				FingerWords(P, L.Name, { SideGap + 8, Mid }, From - SideGap - 30.f, 33, C);
				FingerWords(P, Now, { PanelBroad - SideGap - 10, Mid }, PanelBroad - From - SideGap - 20.f, 32, C, EAlign::Right);
				continue;
			}
			FingerWords(P, L.Name.Replace(TEXT(" (Enter)"), TEXT("")), { SideGap + 8, Mid }, From - SideGap - 30.f, 33, C);
			if (L.bSwitch)
			{
				const bool bOn = L.Get() > .5;
				const FVector2f S(150, 76), O(Right - S.X, Mid - 38);
				P.Fill(O, S, bOn ? Teal : RailColor, 38);
				P.Circle(O + FVector2f(bOn ? S.X - 38.f : 38.f, 38), 30, Cream);
				FingerWords(P, Now, { O.X - 24, Mid }, O.X - From - 30.f, 34, C, EAlign::Right);
				Spots.Add({ ETunePart::Value, i, { From, A + 5 }, { Right - From, KeyHigh } });
			}
			else if (L.Change)
			{
				const float Do = L.Press ? 130.f : 0.f, End = Right - (L.Press ? Do + 10.f : 0.f);
				Press(ETunePart::Less, i, { From, A + 5 }, { 84, KeyHigh }, TEXT("<"), 46, NavyLight, bOff);
				Press(ETunePart::More, i, { End - 84, A + 5 }, { 84, KeyHigh }, TEXT(">"), 46, NavyLight, bOff);
				FingerWords(P, Now, { (From + End) * .5f, Mid }, End - From - 184.f, 31, C, EAlign::Center);
				if (L.Press) Press(ETunePart::Value, i, { End + 10, A + 5 }, { Do, KeyHigh }, TEXT("Do it"), 30, Teal);
			}
			else Press(ETunePart::Value, i, { From, A + 5 }, { Right - From, KeyHigh }, Now.IsEmpty() || Now == TEXT("Enter") ? FString(TEXT("Do it")) : Now, 32, Teal);
		}
		if (bAny)
		{
			if (Seen(Y + 8.f, KeyHigh)) Press(ETunePart::ResetPage, 0, { SideGap, Y + 8.f }, { PanelBroad - SideGap * 2.f, KeyHigh }, TEXT("Put everything on this page back"), 33, RailColor);
			Y += KeyHigh + 16.f;
		}
	}
	RollMost = FMath::Max(Y - Start - (High - HeadHigh) + 84.f, 0.f);
	Roll = FMath::Clamp(Roll, 0.f, RollMost);
	if (RollMost > 0.f)
	{
		// How far down it is.
		const float Room = High - HeadHigh - 24.f, Part = FMath::Max(Room * (High - HeadHigh) / (High - HeadHigh + RollMost), 60.f);
		P.Fill({ PanelBroad - 9, HeadHigh + 12.f + (Room - Part) * Roll / RollMost }, { 6, Part }, SoftColor, 3);
	}

	// ---- the top lies over whatever scrolls below it
	P.Fill({ 0, 0 }, { PanelBroad, HeadHigh }, Ink);
	Spots.Add({ ETunePart::Panel, 1, { 0, 0 }, { PanelBroad, HeadHigh } });
	if (!bHome) Press(ETunePart::Search, 0, { SideGap, 8 }, { 250, KeyHigh }, TEXT("All pages"), 34, Teal);
	const float TitleX = bHome ? SideGap + 8.f : SideGap + 280.f, TitleRoom = PanelBroad - SideGap - 150.f - TitleX;
	const FString Title = bHome ? FString(TEXT("F1 menu")) : T.Pages[T.Page].Name;
	const float TitlePx = 46.f * FMath::Min(1.f, TitleRoom / FMath::Max(Measure(Title, Font(EFont::Sign, 46)).X, 1.f));
	P.Text(Title, { TitleX, HeadHigh * .5f - TitlePx * .68f }, EFont::Sign, TitlePx, Mustard);
	Press(ETunePart::Close, 0, { PanelBroad - SideGap - 130, 8 }, { 130, KeyHigh }, TEXT("X"), 44, NavyLight);

	const FVector2f Corner((Size.X - Rim) / Scale - PanelBroad, 0.f);
	for (int32 i = First; i < Spots.Num(); ++i) Spots[i].At += Corner;
	return P.Layer + 1;
}

FVector2D STuneView::Pixels(const FVector2D& Share) const
{
	const FGeometry& Geo = GetTickSpaceGeometry();
	return FVector2D(Geo.LocalToAbsolute(FVector2f(Share) * FVector2f(Geo.GetLocalSize())));
}

// ---------------------------------------------------------------- what a finger does

bool UTunePanel::Finger(ETouchType::Type Type, int32 Index, const FVector2D& At)
{
	if (!bOpen || !Panel || !Pages.IsValidIndex(Page)) { Hand.Index = INDEX_NONE; return false; }
	const double Now = FPlatformTime::Seconds();
	const FVector2f Here = Panel->Local(At);
	if (Type == ETouchType::Began)
	{
		const FTuneSpot S = Panel->Find(At);
		if (S.Part == ETunePart::None) return false; // beside the menu it's the game's
		if (Hand.Index != INDEX_NONE && Hand.Index != Index && !Fingers::IsTouchActive(Hand.Index)) { Panel->Held = Panel->Under = {}; Hand.Index = INDEX_NONE; }
		if (Hand.Index != INDEX_NONE && Hand.Index != Index) return true;
		Fingers::Note(false);
		FPhoneHeat::Busy();
		Panel->bPadHints = false;
		Hand = { Index, Here, Here, S, Now, Now };
		// A finger that stops a rolling list only stops it, except on fixed header buttons (X / All pages).
		Hand.bMoved = FMath::Abs(Panel->Flow) > 60.f && S.Part != ETunePart::Close && S.Part != ETunePart::Search;
		Panel->Flow = 0.f;
		if (Hand.bMoved) return true;
		Panel->Under = S;
		if (S.Part == ETunePart::Slider && Pages[Page].Lines.IsValidIndex(S.Index)) Hand.Value = float(Pages[Page].Lines[S.Index].Where());
		if (S.Part == ETunePart::Less || S.Part == ETunePart::More) { Panel->Held = S; NextStep = Now + .45; } // held down it goes on by itself
		return true;
	}
	if (Index != Hand.Index) return Type != ETouchType::Ended && Panel->Find(At).Part != ETunePart::None;
	FPhoneHeat::Busy();
	TArray<FTuneLine>& Lines = Pages[Page].Lines;
	const int32 Line = Hand.Spot.Index;
	if (Type != ETouchType::Ended)
	{
		const FVector2f Way = Here - Hand.From;
		if (!Hand.bMoved && Way.Size() > 16.f)
		{
			Hand.bMoved = true;
			Hand.bSlides = Hand.Spot.Part == ETunePart::Slider && FMath::Abs(Way.X) > FMath::Abs(Way.Y) * 1.3f && Lines.IsValidIndex(Line);
			if (Hand.bSlides && Locked(Lines[Line])) { Say(TEXT("Only today's version of a car can be changed")); Hand.bSlides = false; }
			if (Hand.bSlides) Tell(Lines[Line]); else Panel->Under = {};
			Panel->Held = {};
			Hand.From = Hand.Was = Here; // from here on, so nothing jumps
			Hand.WasAt = Now;
		}
		if (!Hand.bMoved) return true;
		if (Hand.bSlides)
		{
			Lines[Line].Slide(FMath::Clamp(Hand.Value + (Here.X - Hand.From.X) / FMath::Max(Hand.Spot.Size.X - 72.f, 1.f), 0.f, 1.f));
			bUnsaved = true;
			return true;
		}
		const float Step = Hand.Was.Y - Here.Y, Took = FMath::Max(float(Now - Hand.WasAt), .004f);
		Panel->Roll = FMath::Clamp(Panel->Roll + Step, 0.f, Panel->RollMost);
		if (Step != 0.f || Took > .05f) { Panel->FlowNext = FMath::Lerp(Panel->FlowNext, FMath::Clamp(Step / Took, -6000.f, 6000.f), .5f); Hand.WasAt = Now; }
		Hand.Was = Here;
		return true;
	}
	const FTuneSpot S = Hand.Spot;
	const bool bTap = !Hand.bMoved && !((S.Part == ETunePart::Less || S.Part == ETunePart::More) && Now - Hand.Since > .45);
	if (Hand.bMoved && !Hand.bSlides && Now - Hand.WasAt < .08) Panel->Flow = Panel->FlowNext;
	Panel->FlowNext = 0.f;
	Panel->Held = Panel->Under = {};
	Hand.Index = INDEX_NONE;
	if (bUnsaved) { bUnsaved = false; Save(); }
	if (!bTap) return true;
	if (S.Part != ETunePart::Panel && S.Part != ETunePart::Slider) Fingers::Tick();
	if (S.Part >= ETunePart::Row && S.Part <= ETunePart::Reset) Picked = S.Index;
	switch (S.Part)
	{
	case ETunePart::Search: STuneView::bHome = true; Panel->Roll = STuneView::HomeRoll; break;
	case ETunePart::Tab: STuneView::HomeRoll = Panel->Roll; STuneView::bHome = false; Panel->Roll = 0.f; Use(S.Index); Page = S.Index; Picked = 0; break;
	case ETunePart::Less: case ETunePart::More: ChangeLine(S.Index, S.Part == ETunePart::More ? 1 : -1); break;
	case ETunePart::Value:
		if (!Lines.IsValidIndex(S.Index)) break;
		if (Lines[S.Index].Press) { Tell(Lines[S.Index]); const TFunction<void()> Do = Lines[S.Index].Press; Do(); } else ChangeLine(S.Index, 1);
		break;
	case ETunePart::Reset: ResetLine(S.Index); break;
	case ETunePart::ResetPage:
		for (FTuneLine& L : Lines) if (!L.bKeep && !Locked(L) && Shows(L)) Reset(L);
		Save();
		Say(FString::Printf(TEXT("%s is back to default"), *Pages[Page].Name));
		break;
	case ETunePart::Close: Open(false); break;
	default: break;
	}
	return true;
}

/** The list rolls on after a quick flick, and gets slower. */
void UTunePanel::RollOn(float Dt)
{
	if (!Panel || Panel->Flow == 0.f) return;
	FPhoneHeat::Busy(.3);
	Panel->Roll += Panel->Flow * Dt;
	Panel->Flow *= FMath::Exp(-2.6f * Dt);
	if (FMath::Abs(Panel->Flow) < 25.f || Panel->Roll <= 0.f || Panel->Roll >= Panel->RollMost) Panel->Flow = 0.f;
	Panel->Roll = FMath::Clamp(Panel->Roll, 0.f, Panel->RollMost);
}

void UTunePanel::PretendFinger(ETouchType::Type Type, int32 Index, const FVector2D& Share, bool& bTaken)
{
	bTaken = bOpen && Panel && Finger(Type, Index, Panel->Pixels(Share));
}
