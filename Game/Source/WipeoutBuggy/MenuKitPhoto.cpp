// The two things in MenuKit that talk to Slate itself. The browser version of Tower Defense has its own (harness/tideweb/TideWeb.cpp).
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

	void Blur(const FPainter& P, FVector2f Screen)
	{
		const FPaintGeometry G = P.Geo.ToPaintGeometry(Screen, FSlateLayoutTransform());
		const FVector2f Px(G.GetLocalSize() * G.DrawScale);
		FSlateDrawElement::MakePostProcessBlur(P.Out, ++P.Layer, G, FVector4f(31, 9, Px.X, Px.Y), 4);
		++P.Layer;
	}
}
