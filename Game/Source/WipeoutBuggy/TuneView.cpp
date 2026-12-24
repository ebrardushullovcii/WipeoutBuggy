#include "TuneView.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "SignKit.h"
#include "TunePanel.h"

using namespace Sign;

namespace
{
	constexpr float Wide = 730.f, Row = 33.f, Edge = 20.f;
	// Where things sit on a line, from the panel's left edge.
	constexpr float NameWide = 300.f, ValueRight = 402.f, SlideAt = 414.f, SlideWide = 166.f, LessAt = 590.f, MoreAt = 624.f, ResetAt = 662.f, Knob = 28.f;
	const FLinearColor Changed = Hex(0x73E6FF), Quiet = Hex(0xFBF0D0, .55f), Track = Hex(0x3A5672), Dull = Hex(0x8C99A6);

	void Fit(const FPainter& P, const FString& S, FVector2f At, float Room, float Px, const FLinearColor& C, EAlign Align = EAlign::Left)
	{
		const float Is = Measure(S, Font(EFont::Bold, Px)).X;
		const float Small = Is > Room ? FMath::Max(Px * Room / Is, 11.f) : Px;
		P.Text(S, At + FVector2f(0, (Px - Small) * .6f), EFont::Bold, Small, C, Align);
	}
}

void STuneView::Construct(const FArguments&, UTunePanel* InPanel) { Panel = InPanel; SetVisibility(EVisibility::HitTestInvisible); }

FVector2f STuneView::Local(const FVector2D& Screen) const { return FVector2f(GetTickSpaceGeometry().AbsoluteToLocal(Screen)) / FMath::Max(Scale, .01f); }

FTuneSpot STuneView::Find(const FVector2D& Screen) const
{
	const FVector2f M = Local(Screen);
	// The last one painted lies on top.
	for (int32 i = Spots.Num() - 1; i >= 0; --i)
		if (const FTuneSpot& S = Spots[i]; M.X >= S.At.X && M.Y >= S.At.Y && M.X < S.At.X + S.Size.X && M.Y < S.At.Y + S.Size.Y) return S;
	return {};
}

FVector2f STuneView::Share(const FTuneSpot& Spot, const FVector2D& Screen) const
{
	const FTuneSpot* Now = Spots.FindByPredicate([&Spot](const FTuneSpot& S) { return S.Is(Spot.Part, Spot.Index); });
	const FTuneSpot& S = Now ? *Now : Spot;
	return (Local(Screen) - S.At) / FVector2f(FMath::Max(S.Size.X, 1.f), FMath::Max(S.Size.Y, 1.f));
}

bool STuneView::Middle(ETunePart Part, int32 Index, FVector2D& Screen) const
{
	const FTuneSpot* S = Spots.FindByPredicate([&](const FTuneSpot& O) { return O.Is(Part, Index); });
	if (S) Screen = FVector2D(GetTickSpaceGeometry().LocalToAbsolute((S->At + S->Size * .5f) * Scale));
	return S != nullptr;
}

int32 STuneView::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_STuneView_OnPaint);
	Spots.Reset();
	if (!Panel.IsValid()) return Layer;
	const FVector2f Size(Geo.GetLocalSize());
	Scale = FMath::Max(Size.Y / 1080.f, .1f);
	const FPainter Whole(Out, Geo, Layer, false);
	const FPainter Side = Whole.Group({ Size.X - (Wide + 30.f) * Scale, 30.f * Scale }, { Wide * Scale, 1020.f * Scale }, 1.f);
	FPainter P = Side.Group({ 0, 0 }, { Wide, 1020.f }, Scale, 0.f, { 0, 0 });
	const int32 First = Spots.Num();
	Paint(P, 1020.f);
	// They were noted from the panel's corner. The mouse counts from the corner of the screen.
	const FVector2f Corner(Size.X / Scale - Wide - 30.f, 30.f);
	for (int32 i = First; i < Spots.Num(); ++i) Spots[i].At += Corner;
	return P.Layer + 1;
}

void STuneView::Paint(FPainter& P, float High) const
{
	UTunePanel& T = *Panel;
	const TArray<int32> Shown = T.ShownPages();
	if (!T.Pages.IsValidIndex(T.Page)) return;
	const TArray<FTuneLine>& Lines = T.Pages[T.Page].Lines;

	// ---- how tall: tabs may need several rows, and long pages scroll
	const FSlateFontInfo TabFont = Font(EFont::Bold, 20);
	TArray<FTuneSpot> Tabs;
	FVector2f At(Edge, 16);
	for (const int32 i : Shown)
	{
		const float W = Measure(T.Pages[i].Name, TabFont).X + 22.f;
		if (At.X + W > Wide - 62.f) { At.X = Edge; At.Y += 38.f; }
		Tabs.Add({ ETunePart::Tab, i, At, { W, 32.f } });
		At.X += W + 6.f;
	}
	const float From = At.Y + 46.f, Foot = 112.f;
	const float Fits = FMath::Min(FMath::FloorToFloat((High - From - Foot) / Row), (float)Lines.Num());
	Most = FMath::Max(Lines.Num() - Fits, 0.f);
	if (ToFollow != INDEX_NONE)
	{
		Top = FMath::Clamp(Top, ToFollow - Fits + 1.f, (float)ToFollow);
		ToFollow = INDEX_NONE;
	}
	Top = FMath::Clamp(Top, 0.f, Most);
	const float Tall = From + Fits * Row + Foot;
	Spots.Add({ ETunePart::Panel, 0, { 0, 0 }, { Wide, Tall } });
	P.Fill({ 0, 0 }, { Wide, Tall }, FLinearColor(0.012f, 0.03f, 0.055f, 0.95f), 14);

	// ---- pages
	for (const FTuneSpot& S : Tabs)
	{
		const bool bThis = S.Index == T.Page, bOver = Under.Is(ETunePart::Tab, S.Index);
		P.Fill(S.At, S.Size, bThis ? Mustard : bOver ? NavyLight : Navy, 8);
		P.Text(T.Pages[S.Index].Name, S.At + FVector2f(11, 3), EFont::Bold, 20, bThis ? Ink : Cream);
		Spots.Add(S);
	}
	const auto Button = [&](ETunePart Part, int32 Index, FVector2f Where, FVector2f Size, const FString& Text, float Px, bool bOff = false)
	{
		const bool bOver = !bOff && Under.Is(Part, Index), bDown = Held.Is(Part, Index);
		P.Fill(Where, Size, bDown ? Mustard : bOver ? Hex(0x3B6288) : NavyLight, 7);
		P.Text(Text, Where + FVector2f(Size.X * .5f, Size.Y * .5f - Px * .68f), EFont::Bold, Px, bDown ? Ink : bOff ? Dull : Cream, EAlign::Center);
		Spots.Add({ Part, Index, Where, Size });
	};
	Button(ETunePart::Close, 0, { Wide - 50, 14 }, { 34, 34 }, TEXT("X"), 20);

	// ---- lines
	const int32 Skip = FMath::RoundToInt(Top);
	for (int32 n = 0; n < FMath::RoundToInt(Fits) && Lines.IsValidIndex(Skip + n); ++n)
	{
		const int32 i = Skip + n;
		const FTuneLine& L = Lines[i];
		const float Y = From + n * Row, B = Y + 2.5f;
		const bool bPicked = T.Picked == i, bOff = T.Locked(L), bNew = T.Changed(L);
		const FLinearColor C = bOff ? Dull : bNew ? Changed : Cream;
		Spots.Add({ ETunePart::Row, i, { 6, Y }, { Wide - 26, Row } });
		if (bPicked) P.Fill({ 6, Y }, { Wide - 26, Row }, Hex(0xFDB92A, .2f), 7);
		else if (Under.Index == i && Under.Part >= ETunePart::Row && Under.Part <= ETunePart::Reset) P.Fill({ 6, Y }, { Wide - 26, Row }, FLinearColor(1, 1, 1, .05f), 7);
		const FString Now = L.Text ? L.Text() : FString();
		if (L.Slide)
		{
			Fit(P, L.Name, { Edge, Y + 3 }, NameWide, 19, C);
			Fit(P, Now, { ValueRight, Y + 3 }, 88, 19, C, EAlign::Right);
			const float At01 = FMath::Clamp((float)L.Where(), 0.f, 1.f), Mid = Y + Row * .5f;
			const bool bHot = Under.Is(ETunePart::Slider, i) || Held.Is(ETunePart::Slider, i);
			P.Fill({ SlideAt, Mid - 4 }, { SlideWide, 8 }, Track, 4);
			P.Fill({ SlideAt, Mid - 4 }, { FMath::Max(SlideWide * At01, 6.f), 8 }, bOff ? Dull : bNew ? Changed : Quiet, 4);
			P.Fill({ SlideAt + SlideWide * At01 - 7, Mid - 11 }, { 14, 22 }, bOff ? Dull : bHot ? Mustard : Cream, 5);
			Spots.Add({ ETunePart::Slider, i, { SlideAt, Y }, { SlideWide, Row } });
			Button(ETunePart::Less, i, { LessAt, B }, { Knob, Knob }, TEXT("-"), 21, bOff);
			Button(ETunePart::More, i, { MoreAt, B }, { Knob, Knob }, TEXT("+"), 21, bOff);
		}
		else if (L.bSwitch)
		{
			Fit(P, L.Name, { Edge, Y + 3 }, SlideAt - Edge - 90, 19, C);
			const bool bOn = L.Get() > .5;
			Fit(P, Now, { ValueRight, Y + 3 }, 80, 19, C, EAlign::Right);
			const FVector2f S(58, 26), O(SlideAt, Y + 3.5f);
			P.Fill(O, S, bOn ? Teal : Track, 13);
			P.Fill(O + FVector2f(bOn ? 35.f : 3.f, 3), { 20, 20 }, Under.Is(ETunePart::Value, i) ? Mustard : Cream, 10);
			Spots.Add({ ETunePart::Value, i, O - FVector2f(100, 3.5f), { 164, Row } });
		}
		else if (L.Change)
		{
			// One of several: arrows to both sides, and the name between them takes the next one.
			Fit(P, L.Name.Replace(TEXT(" (Enter)"), TEXT("")), { Edge, Y + 3 }, 258, 19, C);
			// Some also do something with what was picked. Those get a button for it.
			const float Left = 290.f, Right = L.Press ? 552.f : MoreAt + Knob;
			Button(ETunePart::Less, i, { Left, B }, { Knob, Knob }, TEXT("<"), 19, bOff);
			Button(ETunePart::More, i, { Right - Knob, B }, { Knob, Knob }, TEXT(">"), 19, bOff);
			const FVector2f O(Left + Knob + 4, B), S(Right - Left - Knob * 2 - 8, Knob);
			P.Fill(O, S, !L.Press && Under.Is(ETunePart::Value, i) ? Hex(0x3B6288) : Navy, 7);
			Fit(P, Now, { O.X + S.X * .5f, Y + 3 }, S.X - 14, 18, C, EAlign::Center);
			if (L.Press) Button(ETunePart::Value, i, { Right + 6, B }, { MoreAt + Knob - Right - 6, Knob }, TEXT("Do it"), 18);
			else Spots.Add({ ETunePart::Value, i, O, S });
		}
		else if (L.Press)
		{
			Fit(P, L.Name, { Edge, Y + 3 }, SlideAt - Edge - 14, 19, C);
			const FVector2f O(SlideAt, B), S(MoreAt + Knob - SlideAt, Knob);
			const bool bDown = Held.Is(ETunePart::Value, i);
			P.Fill(O, S, bDown ? Mustard : Under.Is(ETunePart::Value, i) ? Hex(0x3B6288) : NavyLight, 7);
			Fit(P, Now == TEXT("Enter") ? FString(TEXT("Do it")) : Now, { O.X + S.X * .5f, Y + 3 }, S.X - 14, 18, bDown ? Ink : Cream, EAlign::Center);
			Spots.Add({ ETunePart::Value, i, O, S });
		}
		else
		{
			Fit(P, L.Name, { Edge, Y + 3 }, NameWide, 19, C);
			Fit(P, Now, { MoreAt + Knob, Y + 3 }, 300, 19, C, EAlign::Right);
		}
		if (bNew && !bOff) 
		{
			// An arrow going round, back to where it started.
			Button(ETunePart::Reset, i, { ResetAt, B }, { Knob, Knob }, FString(), 18);
			const FVector2f O(ResetAt + Knob * .5f, B + Knob * .5f);
			TArray<FVector2f> Arc;
			for (int32 k = 0; k <= 14; ++k) { const float A = FMath::DegreesToRadians(-50.f + 290.f * k / 14); Arc.Add(O + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 7.5f); }
			const FLinearColor Ring = Held.Is(ETunePart::Reset, i) ? Ink : Changed;
			P.Line(Arc, Ring, 2.6f);
			P.Line({ Arc[0] + FVector2f(-6.5f, -1.5f), Arc[0], Arc[0] + FVector2f(1.f, -7.f) }, Ring, 2.6f);
		}

	}
	if (Most > 0.f)
	{
		const float Long = Fits * Row, Part = FMath::Max(Long * Fits / Lines.Num(), 30.f);
		P.Fill({ Wide - 15, From }, { 8, Long }, Track, 4);
		P.Fill({ Wide - 15, From + (Long - Part) * Top / Most }, { 8, Part }, Held.Part == ETunePart::Scroll || Under.Part == ETunePart::Scroll ? Mustard : Quiet, 4);
		Spots.Add({ ETunePart::Scroll, 0, { Wide - 20, From }, { 20, Long } });
	}

	// ---- the bottom
	const float F = From + Fits * Row + 10.f;
	const bool bAny = Lines.ContainsByPredicate([&T](const FTuneLine& L) { return T.Changed(L) && !L.Key.IsNone() && !T.Locked(L) && !L.bKeep; });
	Button(ETunePart::ResetPage, 0, { Wide - 20 - 190, F }, { 190, 32 }, TEXT("Reset this page"), 18, !bAny);
	P.Text(TEXT("Changes save themselves and turn blue. Keep driving with your keys."), { Edge, F + 4 }, EFont::Bold, 14.5f, Quiet);
	P.Text(TEXT("Mouse: click, drag the sliders, wheel to scroll or change a value. Round arrow: reset"), { Edge, F + 44 }, EFont::Bold, 14.5f, Quiet);
	P.Text(TEXT("Keys: arrows, Enter, Tab: next page, Delete: reset a line, Backspace: reset all, F2: next setup, F1: close"), { Edge, F + 66 }, EFont::Bold, 13.f, Quiet);
}
