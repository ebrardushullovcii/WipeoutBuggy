#include "TuneView.h"
#include "Fingers.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "SignKit.h"
#include "GameSettings.h"
#include "TunePanel.h"

using namespace Sign;

namespace
{
	constexpr float Wide = 730.f, Row = 33.f, Edge = 20.f;
	// Where things sit on a line, from the panel's left edge.
	constexpr float NameWide = 300.f, ValueRight = 402.f, SlideAt = 414.f, SlideWide = 166.f, LessAt = 590.f, MoreAt = 624.f, ResetAt = 662.f, Knob = 28.f;
	// Groups and their pages: the letters, how high one is, and from one row to the next.
	constexpr float ChipPx = 18.f, ChipHigh = 30.f, ChipRow = 35.f;
	const FLinearColor Changed = Hex(0x73E6FF), Quiet = Hex(0xFBF0D0, .55f), Track = Hex(0x3A5672), Dull = Hex(0x8C99A6);

	/** One line, or two when it would get too small to read in one. Rows are 33 high, buttons 28, and two lines of this size stay inside both. */
	constexpr float SmallestAlone = 14.f, BiggestOfTwo = 13.f, Leading = 1.08f;

	/** Where it breaks so that both halves fit, as evenly as it goes. Nowhere: it can't. */
	int32 Halves(const FString& S, float Room, const FSlateFontInfo& F)
	{
		int32 Best = INDEX_NONE;
		float Least = Room;
		for (int32 i = S.Find(TEXT(" ")); i != INDEX_NONE; i = S.Find(TEXT(" "), ESearchCase::CaseSensitive, ESearchDir::FromStart, i + 1))
			if (const float Longer = FMath::Max(Measure(S.Left(i), F).X, Measure(S.Mid(i + 1), F).X); Longer <= Least) { Least = Longer; Best = i; }
		return Best;
	}

	/** How a text is written: how large, and before which letter the second line starts, if there is one. */
	struct FFitted { float Px; int32 Break = INDEX_NONE; };

	/** Into the room it has: smaller first, then in two lines, and smaller still if even those are too long. */
	FFitted FitInto(const FString& S, float Room, float Px)
	{
		constexpr float Tiny = 7.f;
		// Letters come in whole pixels, so half the size isn't exactly half as wide. That's why every size is measured.
		const auto WideAt = [&S](float Size) { return Measure(S, Font(EFont::Bold, Size)).X; };
		const float Is = WideAt(Px);
		if (Is <= Room) return { Px };
		float One = FMath::Min(FMath::CeilToFloat(Px * Room / Is), Px);
		for (; One >= SmallestAlone; One -= .5f) if (WideAt(One) <= Room) return { One };
		for (float Two = FMath::Clamp(FMath::CeilToFloat(Px * Room * 2.f / Is), Tiny, BiggestOfTwo); Two >= Tiny; Two -= .5f)
			if (const int32 Break = Halves(S, Room, Font(EFont::Bold, Two)); Break != INDEX_NONE) return { Two, Break };
		// One long word.
		while (One > Tiny && WideAt(One) > Room) One -= .5f;
		if (WideAt(One) > Room) STuneView::TooLong.Add(S);
		return { One };
	}

	void Fit(const FPainter& P, const FString& S, FVector2f At, float Room, float Px, const FLinearColor& C, EAlign Align = EAlign::Left)
	{
		// The same lines come every frame, and trying sizes takes many measurements.
		static TMap<FString, FFitted> Known;
		FString Key = S;
		Key.AppendChar(TCHAR(FMath::RoundToInt(Room)));
		Key.AppendChar(TCHAR(FMath::RoundToInt(Px * 2.f)));
		const FFitted* Is = Known.Find(Key);
		if (!Is)
		{
			if (Known.Num() >= 1024) Known.Reset();
			Is = &Known.Add(Key, FitInto(S, Room, Px));
		}
		const auto Put = [&](const FString& Part, float Down) { P.Text(Part, At + FVector2f(0, (Px - Is->Px) * .68f + Down), EFont::Bold, Is->Px, C, Align); };
		if (Is->Break == INDEX_NONE) { Put(S, 0.f); return; }
		Put(S.Left(Is->Break), -Is->Px * Leading * .5f);
		Put(S.Mid(Is->Break + 1), Is->Px * Leading * .5f);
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
	if (Fingers::Used() && UTunePanel::bGroups) return PaintFinger(Geo, Out, Layer);
	const FPainter Whole(Out, Geo, Layer, false);
	const float Rim = Fingers::Safe().Right / FMath::Max(Geo.Scale, .01f); // a phone's round corner and camera
	const FPainter Side = Whole.Group({ Size.X - Rim - (Wide + 30.f) * Scale, 30.f * Scale }, { Wide * Scale, 1020.f * Scale }, 1.f);
	FPainter P = Side.Group({ 0, 0 }, { Wide, 1020.f }, Scale, 0.f, { 0, 0 });
	const int32 First = Spots.Num();
	Paint(P, 1020.f);
	// They were noted from the panel's corner. The mouse counts from the corner of the screen.
	const FVector2f Corner((Size.X - Rim) / Scale - Wide - 30.f, 30.f);
	for (int32 i = First; i < Spots.Num(); ++i) Spots[i].At += Corner;
	return P.Layer + 1;
}

// ---------------------------------------------------------------- groups and the search

bool STuneView::ScrollTabs(int32 Rows)
{
	if (TabMost <= 0) return false;
	TabTop = FMath::Clamp(TabTop + Rows, 0, TabMost);
	return true;
}

float STuneView::LayGroups(const TArray<int32>& Shown, float High, TArray<FTuneSpot>& Parts) const
{
	const UTunePanel& T = *Panel;
	Parts.Add({ ETunePart::Search, 0, { Edge, 14 }, { Wide - 62.f - Edge, 34 } });
	const ETuneGroup Mine = T.Pages[T.Page].Group;
	const FSlateFontInfo Face = Font(EFont::Bold, ChipPx);
	FVector2f At(Edge, 56);
	for (uint8 G = 0; G <= (uint8)ETuneGroup::More; ++G)
	{
		if (!Shown.ContainsByPredicate([&T, G](int32 i) { return T.Pages[i].Group == (ETuneGroup)G; })) continue;
		const float W = Measure(FTuneGroups::NameOf((ETuneGroup)G), Face).X + 20.f;
		if (At.X + W > Wide - Edge) { At.X = Edge; At.Y += ChipRow; }
		Parts.Add({ ETunePart::Group, G, At, { W, ChipHigh } });
		At.X += W + 6.f;
	}
	if (T.IsSearching()) { TabMost = 0; return At.Y + ChipRow + 6.f; }

	// The group's pages. A group that outgrows its room scrolls with the wheel.
	const float From = At.Y + ChipRow + 8.f;
	const int32 Room = FMath::Max(FMath::FloorToInt((High / 3.f - From) / ChipRow), 1);
	TArray<FTuneSpot> Tabs;
	int32 RowNow = 0, RowOfPage = 0;
	float X = Edge;
	for (const int32 i : Shown)
	{
		if (T.Pages[i].Group != Mine) continue;
		const float W = Measure(T.Pages[i].Name, Face).X + 20.f;
		if (X + W > Wide - Edge - 8.f && X > Edge) { X = Edge; ++RowNow; }
		Tabs.Add({ ETunePart::Tab, i, { X, (float)RowNow }, { W, ChipHigh } });
		if (i == T.Page) RowOfPage = RowNow;
		X += W + 6.f;
	}
	const int32 Rows = RowNow + 1;
	TabMost = FMath::Max(Rows - Room, 0);
	if (TabSeen != T.Page) { TabSeen = T.Page; TabTop = FMath::Clamp(TabTop, RowOfPage - Room + 1, RowOfPage); }
	TabTop = FMath::Clamp(TabTop, 0, TabMost);
	for (FTuneSpot S : Tabs)
	{
		const int32 InView = FMath::RoundToInt(S.At.Y) - TabTop;
		if (InView < 0 || InView >= Room) continue;
		S.At.Y = From + InView * ChipRow;
		Parts.Add(S);
	}
	return From + FMath::Min(Rows, Room) * ChipRow + 6.f;
}

void STuneView::PaintGroups(FPainter& P, const TArray<FTuneSpot>& Parts) const
{
	const UTunePanel& T = *Panel;
	const bool bFinding = T.IsSearching();
	float First = 0.f, Last = 0.f;
	for (const FTuneSpot& S : Parts)
	{
		const bool bOver = Under.Is(S.Part, S.Index);
		Spots.Add(S);
		if (S.Part == ETunePart::Search)
		{
			P.Fill(S.At, S.Size, bFinding ? Mustard : bOver ? Hex(0x3B6288) : Track, 9);
			P.Fill(S.At + FVector2f(2, 2), S.Size - FVector2f(4, 4), Ink, 8);
			// A small magnifying glass.
			const FVector2f Eye = S.At + FVector2f(19, 15);
			P.Circle(Eye, 6.5f, Ink, 2.4f, bFinding ? Mustard : Quiet);
			P.Line({ Eye + FVector2f(4.8f, 4.8f), Eye + FVector2f(10, 10) }, bFinding ? Mustard : Quiet, 2.8f);
			const FVector2f Where = S.At + FVector2f(38, 5);
			float Wrote = 0.f;
			if (T.Typed.Len() && bFinding) { P.Text(T.Typed, Where, EFont::Bold, 18, Cream); Wrote = Measure(T.Typed, Font(EFont::Bold, 18)).X; }
			else P.Text(bFinding ? TEXT("Type a few letters, like \"height\"") : TEXT("Search all pages and lines (Ctrl+F)"), Where + FVector2f(bFinding ? 8 : 0, 0), EFont::Bold, 18, Quiet);
			if (bFinding && FMath::Frac(FPlatformTime::Seconds()) < .6) P.Fill(Where + FVector2f(Wrote + 2, 1), { 2.5f, 22 }, Mustard);
			continue;
		}
		const bool bGroup = S.Part == ETunePart::Group;
		const bool bThis = !bFinding && (bGroup ? T.Pages[T.Page].Group == (ETuneGroup)S.Index : S.Index == T.Page);
		P.Fill(S.At, S.Size, bThis ? (bGroup ? Teal : Mustard) : bOver ? Hex(0x3B6288) : bGroup ? NavyLight : Navy, bGroup ? 15.f : 7.f);
		P.Text(bGroup ? FString(FTuneGroups::NameOf((ETuneGroup)S.Index)) : T.Pages[S.Index].Name, S.At + FVector2f(10, 3), EFont::Bold, ChipPx, bThis && !bGroup ? Ink : Cream);
		if (!bGroup) { if (First == 0.f) First = S.At.Y; Last = S.At.Y + ChipHigh; }
	}
	if (TabMost > 0 && Last > First)
	{
		const float Long = Last - First, Part = FMath::Max(Long * .25f, Long * Long / (Long + TabMost * ChipRow));
		P.Fill({ Wide - 15, First }, { 8, Long }, Track, 4);
		P.Fill({ Wide - 15, First + (Long - Part) * TabTop / TabMost }, { 8, Part }, Quiet, 4);
	}
}

void STuneView::PaintFound(FPainter& P, const TArray<int32>& Shown, float From, int32 Fits) const
{
	const UTunePanel& T = *Panel;
	const int32 Skip = FMath::RoundToInt(Top);
	for (int32 n = 0; n < Fits && T.Found.IsValidIndex(Skip + n); ++n)
	{
		const int32 i = Skip + n;
		const FTuneFound& F = T.Found[i];
		const FTunePage& Its = T.Pages[F.Page];
		const float Y = From + n * Row;
		Spots.Add({ ETunePart::Found, i, { 6, Y }, { Wide - 26, Row } });
		if (T.PickedFound == i) P.Fill({ 6, Y }, { Wide - 26, Row }, Hex(0xFDB92A, .2f), 7);
		else if (Under.Is(ETunePart::Found, i)) P.Fill({ 6, Y }, { Wide - 26, Row }, FLinearColor(1, 1, 1, .05f), 7);
		if (F.Line == INDEX_NONE)
		{
			const float W = FMath::Min(Measure(Its.Name, Font(EFont::Bold, 18)).X + 22.f, 440.f);
			P.Fill({ Edge, Y + 2.5f }, { W, 28 }, NavyLight, 7);
			Fit(P, Its.Name, { Edge + 11, Y + 4 }, W - 22.f, 18, Cream);
			Fit(P, FTuneGroups::NameOf(Its.Group), { Wide - 30, Y + 5 }, 220, 16, Quiet, EAlign::Right);
			continue;
		}
		const FTuneLine& L = Its.Lines[F.Line];
		const FLinearColor C = T.Locked(L) ? Dull : T.Changed(L) ? Changed : Cream;
		Fit(P, L.Name, { Edge, Y + 3 }, 366, 19, C);
		// Its page may be gone since it was found, and then nobody may ask the line for its value.
		if (L.Text && (L.Change || !L.Press) && Shown.Contains(F.Page)) Fit(P, L.Text(), { 528, Y + 3 }, 130, 18, C, EAlign::Right);
		Fit(P, Its.Name, { Wide - 30, Y + 5 }, 160, 16, Quiet, EAlign::Right);
	}
	if (T.Found.IsEmpty())
	{
		const bool bEmpty = T.Typed.IsEmpty();
		P.Text(bEmpty ? TEXT("The pages you used last will stand here.") : TEXT("Nothing here is called that."), { Edge, From + 4 }, EFont::Bold, 18, Quiet);
	}
	if (T.Elsewhere.Num())
	{
		FString Names = T.Elsewhere[0];
		for (int32 i = 1; i < FMath::Min(T.Elsewhere.Num(), 5); ++i) Names += TEXT(", ") + T.Elsewhere[i];
		if (T.Elsewhere.Num() > 5) Names += FString::Printf(TEXT(" and %d more"), T.Elsewhere.Num() - 5);
		P.Wrapped(TEXT("Also on pages that don't show right now, because they need a round, a race or another map: ") + Names, { Edge, From + Fits * Row + 4 }, Wide - 2 * Edge, EFont::Bold, 14.5f, Quiet);
	}
}

void STuneView::Paint(FPainter& P, float High) const
{
	UTunePanel& T = *Panel;
	const TArray<int32> Shown = T.ShownPages();
	if (!T.Pages.IsValidIndex(T.Page)) return;
	const TArray<FTuneLine>& Lines = T.Pages[T.Page].Lines;
	const TArray<int32> Seen = T.ShownLines(T.Page);

	// ---- how tall: tabs may need several rows, and long pages scroll
	const bool bGroups = UTunePanel::bGroups, bFinding = T.IsSearching();
	const FSlateFontInfo TabFont = Font(EFont::Bold, 20);
	TArray<FTuneSpot> Tabs, Parts;
	FVector2f At(Edge, 16);
	if (!bGroups) for (const int32 i : Shown)
	{
		const float W = Measure(T.Pages[i].Name, TabFont).X + 22.f;
		if (At.X + W > Wide - 62.f) { At.X = Edge; At.Y += 38.f; }
		Tabs.Add({ ETunePart::Tab, i, At, { W, 32.f } });
		At.X += W + 6.f;
	}
	if (!bGroups)
	{
		// There are more pages all the time. Their names take half of the height at most and scroll in there, or no line fits below.
		constexpr float OldRow = 38.f, First = 16.f;
		const auto RowOf = [](const FTuneSpot& S) { return FMath::RoundToInt((S.At.Y - 16.f) / 38.f); };
		const int32 Rows = Tabs.Num() ? RowOf(Tabs.Last()) + 1 : 1, Fit = FMath::Max(FMath::FloorToInt((High * .5f - First) / OldRow), 1);
		TabMost = FMath::Max(Rows - Fit, 0);
		// A number of its own, so switching between the two views looks for the page again.
		if (const int32 Me = -2 - T.Page; TabSeen != Me)
		{
			TabSeen = Me;
			if (const FTuneSpot* Open = Tabs.FindByPredicate([&T](const FTuneSpot& S) { return S.Index == T.Page; })) TabTop = FMath::Clamp(TabTop, RowOf(*Open) - Fit + 1, RowOf(*Open));
		}
		TabTop = FMath::Clamp(TabTop, 0, TabMost);
		Tabs.RemoveAll([&](const FTuneSpot& S) { return RowOf(S) < TabTop || RowOf(S) >= TabTop + Fit; });
		for (FTuneSpot& S : Tabs) S.At.Y -= TabTop * OldRow;
		At.Y = First + (FMath::Min(Rows, Fit) - 1) * OldRow;
	}
	const float From = bGroups ? LayGroups(Shown, High, Parts) : At.Y + 46.f, Foot = 112.f;
	const float Room = FMath::FloorToFloat((High - From - Foot) / Row);
	const int32 Count = bFinding ? T.Found.Num() : Seen.Num();
	// The panel keeps its size while somebody types, so nothing jumps with every letter.
	const float Fits = bFinding ? Room : FMath::Min(Room, (float)Count);
	Most = FMath::Max(Count - Fits, 0.f);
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
	PaintGroups(P, Parts);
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
	if (!bGroups && TabMost > 0)
	{
		const float Begin = 54.f, Long = From - 14.f - Begin, Part = FMath::Max(Long * .25f, Long * Long / (Long + TabMost * 38.f));
		P.Fill({ Wide - 15, Begin }, { 8, Long }, Track, 4);
		P.Fill({ Wide - 15, Begin + (Long - Part) * TabTop / TabMost }, { 8, Part }, Quiet, 4);
	}
	Button(ETunePart::Close, 0, { Wide - 50, 14 }, { 34, 34 }, TEXT("X"), 20);

	// ---- lines
	if (bFinding) PaintFound(P, Shown, From, FMath::RoundToInt(Fits));
	const int32 Skip = FMath::RoundToInt(Top);
	for (int32 n = 0; !bFinding && n < FMath::RoundToInt(Fits) && Seen.IsValidIndex(Skip + n); ++n)
	{
		const int32 i = Seen[Skip + n];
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
			Fit(P, Now, { ValueRight, Y + 3 }, 76, 19, C, EAlign::Right);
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
			Fit(P, Now, { ValueRight, Y + 3 }, 72, 19, C, EAlign::Right);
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
			Fit(P, bPadHints ? L.Name.Replace(TEXT(" (Enter)"), TEXT("")) : L.Name, { Edge, Y + 3 }, SlideAt - Edge - 14, 19, C);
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
		const float Long = Fits * Row, Part = FMath::Max(Long * Fits / Count, 30.f);
		P.Fill({ Wide - 15, From }, { 8, Long }, Track, 4);
		P.Fill({ Wide - 15, From + (Long - Part) * Top / Most }, { 8, Part }, Held.Part == ETunePart::Scroll || Under.Part == ETunePart::Scroll ? Mustard : Quiet, 4);
		Spots.Add({ ETunePart::Scroll, 0, { Wide - 20, From }, { 20, Long } });
	}

	// ---- the bottom
	const float F = From + Fits * Row + 10.f;
	const auto PadKey = [](EAct A) { return FGameSettings::Get().Caption(A,true); };
	if (bFinding)
	{
		Fit(P, bPadHints ? PadKey(EAct::Accept) + TEXT("  Open     ") + PadKey(EAct::Back) + TEXT("  Close F1") :
			FString(TEXT("Arrows to pick or adjust.   Enter  Open     Delete  Reset     Esc  Back")), { Edge, F + 40 }, Wide - 2*Edge, 18, Cream);
		Fit(P, TEXT("Type to search. Esc or a click outside gives the keyboard back to the car."), { Edge, F + 66 }, Wide - 2*Edge, 17, Quiet);
		return;
	}
	const bool bAny = Lines.ContainsByPredicate([&T](const FTuneLine& L) { return T.Shows(L) && T.Changed(L) && !L.Key.IsNone() && !T.Locked(L) && !L.bKeep; });
	Button(ETunePart::ResetPage, 0, { Wide - 20 - 190, F }, { 190, 32 }, TEXT("Reset this page"), 18, !bAny);
	Fit(P, TEXT("Changes save automatically and turn blue."), { Edge, F + 4 }, Wide - 248, 18, Quiet);
	if (bPadHints)
	{
		Fit(P, PadKey(EAct::NavUp) + TEXT(" / ") + PadKey(EAct::NavDown) + TEXT("  Pick     ") + PadKey(EAct::NavLeft) + TEXT(" / ") + PadKey(EAct::NavRight) + TEXT("  Adjust or hold"), { Edge, F + 40 }, Wide - 2*Edge, 17, Cream);
		Fit(P, PadKey(EAct::Previous) + TEXT(" / ") + PadKey(EAct::Next) + TEXT("  Pages       ") + PadKey(EAct::Accept) + TEXT("  Use or toggle       ") + PadKey(EAct::Back) + TEXT("  Close F1"), { Edge, F + 66 }, Wide - 2*Edge, 18, Cream);
	}
	else
	{
		Fit(P, bGroups ? TEXT("Arrows  Adjust     Enter  Use     Tab  Next page     Ctrl+F  Search     F1  Close") :
			TEXT("Arrows  Adjust     Enter  Use     Tab  Next page     F1  Close"), { Edge, F + 40 }, Wide - 2*Edge, 17, Cream);
		Fit(P, TEXT("Wheel  Scroll or adjust     Delete  Reset line     Backspace  Reset all     F2  Setup"), { Edge, F + 66 }, Wide - 2*Edge, 16, Quiet);
	}
}
