#include "MenuKit.h"

namespace MenuKit
{
	void Photo(const FPainter& P, const FString& Name, FVector2f At, FVector2f Size, float Zoom, FVector2f Look, const FLinearColor& Tint)
	{
		if (Size.X <= 1.f || Size.Y <= 1.f) return;
		if (!HasPicture(Name)) { P.Fill(At, Size, Hex(0x5D7387)); return; }
		const FVector2f Real = PictureSize(Name), Start = PictureStart(Name), Span = FVector2f(1.f, 1.f) - Start;
		const float K = FMath::Max(Size.X / FMath::Max(Real.X, 1.f), Size.Y / FMath::Max(Real.Y, 1.f)) * FMath::Max(Zoom, 1.f);
		const FVector2f Part(FMath::Min(Size.X / (Real.X * K), 1.f), FMath::Min(Size.Y / (Real.Y * K), 1.f)), From((1.f - Part.X) * Look.X, (1.f - Part.Y) * Look.Y);
		FSlateBrush Brush = *Picture(Name);
		Brush.SetUVRegion(FBox2f(Start + From * Span, Start + (From + Part) * Span));
		FLinearColor C = Tint; C.A *= P.Fade;
		FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At)), &Brush, ESlateDrawEffect::None, C);
	}

	static void Shade(const FPainter& P, FVector2f At, FVector2f Size, float From, float To, const FLinearColor& Color, bool bDown)
	{
		// Strips that are each a little darker. They lie side by side, so their edges can't add up.
		constexpr int32 N = 40;
		++P.Layer;
		const float Long = bDown ? Size.Y : Size.X;
		for (int32 i = 0; i < N; ++i)
		{
			const float A = FMath::RoundToFloat(Long * i / N), B = FMath::RoundToFloat(Long * (i + 1) / N), T = (i + .5f) / N;
			const FLinearColor C = Color.CopyWithNewOpacity(FMath::Lerp(From, To, T * T * (3.f - 2.f * T)));
			if (bDown) P.FillSame(At + FVector2f(0.f, A), { Size.X, B - A }, C);
			else P.FillSame(At + FVector2f(A, 0.f), { B - A, Size.Y }, C);
		}
	}
	void ShadeDown(const FPainter& P, FVector2f At, FVector2f Size, float From, float To, const FLinearColor& Color) { Shade(P, At, Size, From, To, Color, true); }
	void ShadeAcross(const FPainter& P, FVector2f At, FVector2f Size, float From, float To, const FLinearColor& Color) { Shade(P, At, Size, From, To, Color, false); }

	void FScene::Show(const FString& Name, double Now)
	{
		if (Name == Here) return;
		Was = Here; Here = Name; Since = Was.IsEmpty() ? -100 : Now;
	}

	void FScene::Paint(FPainter& P, FVector2f Screen, double Now, bool bBlurred, float Dim, bool bCalm) const
	{
		P.Fill({ 0, 0 }, Screen, Navy);
		const float T = bCalm ? 0.f : float(FMath::Fmod(Now, 6283.0));
		const float Zoom = 1.06f + .02f * FMath::Sin(T * .11f);
		const FVector2f Look(.5f + .4f * FMath::Sin(T * .07f), .5f + .4f * FMath::Cos(T * .09f));
		const float In = FMath::Clamp(float(Now - Since) / .35f, 0.f, 1.f);
		if (In < 1.f) Photo(P, Was, { 0, 0 }, Screen, Zoom, Look);
		if (!Here.IsEmpty()) Photo(P, Here, { 0, 0 }, Screen, Zoom, Look, FLinearColor(1.f, 1.f, 1.f, EaseOut(In)));
		if (bBlurred)
		{
			const FPaintGeometry G = P.Geo.ToPaintGeometry(Screen, FSlateLayoutTransform());
			const FVector2f Px(G.GetLocalSize() * G.DrawScale);
			FSlateDrawElement::MakePostProcessBlur(P.Out, ++P.Layer, G, FVector4f(31, 9, Px.X, Px.Y), 4);
			++P.Layer;
		}
		if (Dim > 0.f) P.Fill({ 0, 0 }, Screen, Ink.CopyWithNewOpacity(Dim));
	}

	float FSpring::To(float Goal, float Dt, float Stiff, float Damp)
	{
		// In small steps, so a slow frame can't throw it away.
		for (float Left = FMath::Min(Dt, .1f); Left > 0.f; Left -= 1.f / 120.f)
		{
			const float S = FMath::Min(Left, 1.f / 120.f);
			Speed += ((Goal - At) * Stiff - Speed * Damp) * S;
			At += Speed * S;
		}
		return At;
	}

	float Fitted(const FPainter& P, const FString& S, FVector2f At, float Width, EFont Face, float Px, const FLinearColor& Color, EAlign Align, float Outline, float Shadow)
	{
		const float Fits = FMath::Min(Px, Px * Width / FMath::Max(1.f, Measure(S, Font(Face, Px)).X));
		P.Text(S, At + FVector2f(0.f, (Px - Fits) * .6f), Face, Fits, Color, Align, Outline, Shadow);
		return Fits;
	}

	void Ropes(const FPainter& P, float Left, float Right, float Top, float Bottom)
	{
		for (const float X : { Left, Right }) { P.Fill({ X - 7.f, Top - 2.f }, { 14, Bottom - Top }, Ink); P.Fill({ X - 4.5f, Top }, { 9, Bottom - Top }, Hex(0xC99B55)); }
	}

	void Postcard(const FPainter& P, FVector2f Size, float PhotoHigh, const FString& Picture, float Zoom, FVector2f Look, bool bPicked, bool bOpen)
	{
		P.Plate(bPicked ? EPlate::Mustard : EPlate::Cream, { 0, 0 }, Size);
		const FVector2f At(14, 14), Box(Size.X - 28.f, PhotoHigh);
		P.Fill(At - FVector2f(3, 3), Box + FVector2f(6, 6), Ink, 7);
		Photo(P, Picture, At, Box, Zoom, Look, bOpen ? FLinearColor::White : FLinearColor(.3f, .33f, .4f));
	}

	float TagWidth(const FString& Words, bool bIcon, float Px) { return Measure(Words, Font(EFont::ExtraBold, Px)).X + Px * 1.4f + (bIcon ? Px * 1.45f : 0.f); }

	float Tag(const FPainter& P, FVector2f At, const FString& Words, EPlate Kind, const FString& Icon, bool bStar, float Px, EAlign Align)
	{
		const bool bIcon = bStar || !Icon.IsEmpty(), bDark = Kind != EPlate::Mustard && Kind != EPlate::Cream;
		const float Wide = TagWidth(Words, bIcon, Px), High = Px * 1.75f;
		if (Align != EAlign::Left) At.X -= Align == EAlign::Right ? Wide : Wide * .5f;
		const FLinearColor Body = Kind == EPlate::Mustard ? Mustard : Kind == EPlate::Cream ? Cream : Kind == EPlate::Teal ? Teal : Kind == EPlate::Red ? Red : Navy;
		P.Fill(At + FVector2f(-4, -1), { Wide + 8, High + 9 }, Ink, High * .36f);
		P.Fill(At, { Wide, High }, Body, High * .3f);
		const float X = At.X + Px * .7f;
		if (bStar) P.Star({ X + Px * .5f, At.Y + High * .5f }, Px * .5f, bDark ? Mustard : Ink);
		else if (bIcon) P.Standing(Icon, { X - 4.f, At.Y + High * .5f - Px * .6f }, { Px * 1.25f, Px * 1.2f });
		P.Text(Words, { X + (bIcon ? Px * 1.45f : 0.f), At.Y + High * .5f - Px * .62f }, EFont::ExtraBold, Px, bDark ? Cream : Ink);
		return Wide;
	}

	float Purse(const FPainter& P, float Right, float Top, const FString& Icon, const FString& Number, const FString& Above, const FString& Below, TFunction<void(const FPainter&, FVector2f, float)> Draw)
	{
		const float NW = Measure(Number, Font(EFont::Black, 52)).X, WW = FMath::Max(Measure(Above, Font(EFont::ExtraBold, 24)).X, Measure(Below, Font(EFont::ExtraBold, 24)).X), Wide = 16 + 62 + 12 + NW + 12 + WW + 26;
		const FVector2f At(Right - Wide, Top);
		P.Plate(EPlate::Navy, At, { Wide, 82 });
		if (Draw) Draw(P, At + FVector2f(47, 41), 27);
		else P.Standing(Icon, At + FVector2f(14, 9), { 66, 64 });
		P.Text(Number, At + FVector2f(90, 10), EFont::Black, 52);
		P.Text(Above, At + FVector2f(102 + NW, 14), EFont::ExtraBold, 24);
		P.Text(Below, At + FVector2f(102 + NW, 38), EFont::ExtraBold, 24);
		return At.X;
	}

	void Stars(const FPainter& P, FVector2f Middle, float R, int32 Has, int32 Of, bool bOnDark)
	{
		for (int32 i = 0; i < Of; ++i) P.Star(Middle + FVector2f((i - (Of - 1) * .5f) * R * 2.25f, 0.f), R, i < Has ? (bOnDark ? Mustard : Red) : bOnDark ? Ink : Hex(0x0E1B28, .25f));
	}

	void HangingTitle(FPainter& P, float Mid, const FString& Title, const FString& Under, float Age, bool bCalm, float Px)
	{
		const float Words = Measure(Title, Font(EFont::Sign, Px)).X, Line = Under.IsEmpty() ? 0.f : Measure(Under, Font(EFont::ExtraBold, 27)).X;
		const FVector2f Size(FMath::Max(Words, Line) + 96.f, Px * 1.36f + (Under.IsEmpty() ? 14.f : 46.f));
		float Y = 0.f, Angle = 0.f;
		if (!bCalm) Drop(FMath::Clamp(Age / .75f, 0.f, 1.f), Y, Angle);
		const FPainter Q = P.Group({ Mid - Size.X * .5f, 26.f + Y }, Size, 1.f, Angle, { .5f, 0.f });
		Ropes(Q, 54.f, Size.X - 54.f, -400.f, 8.f);
		Q.Plate(EPlate::Navy, { 0, 0 }, Size);
		Q.Text(Title, { Size.X * .5f, 6.f }, EFont::Sign, Px, Mustard, EAlign::Center);
		if (!Under.IsEmpty()) Q.Text(Under, { Size.X * .5f, Px * 1.36f }, EFont::ExtraBold, 27, Cream, EAlign::Center);
		P.Layer = Q.Layer;
	}

	void News(const FPainter& P, FVector2f Middle, int32 Count, double Now, bool bCalm)
	{
		if (Count <= 0) return;
		const float R = 18.f + (bCalm ? 0.f : 1.5f * FMath::Sin(float(FMath::Fmod(Now, 100.0)) * 4.f));
		P.Circle(Middle, R, Red, 3.f, Cream);
		P.Text(FString::FromInt(FMath::Min(Count, 99)), Middle - FVector2f(0, 15), EFont::Black, 25, Cream, EAlign::Center);
	}

	void Step(const FPainter& P, FVector2f At, FVector2f Size, int32 Number, const FString& Words, bool bHere, bool bDone)
	{
		P.Plate(bHere ? EPlate::Mustard : bDone ? EPlate::Teal : EPlate::Navy, At, Size);
		const FString S = Number > 0 ? FString::Printf(TEXT("%d  %s"), Number, *Words) : Words;
		Fitted(P, S, At + FVector2f(Size.X * .5f, Size.Y * .5f - 20.f), Size.X - 36.f, EFont::Sign, 28, bHere ? Ink : Cream, EAlign::Center);
	}
}
