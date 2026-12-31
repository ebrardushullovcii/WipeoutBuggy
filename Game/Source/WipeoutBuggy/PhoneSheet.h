#pragma once

#include "CoreMinimal.h"
#include "Fingers.h"
#include "SignKit.h"

/** A page on a phone: inside the round corners, and fewer units high, so everything on it is bigger. */
struct FPhoneSheet
{
	FVector2f At = FVector2f::ZeroVector, Size = FVector2f(1920, 1080);
	float Fit = 1.f;

	/** Screen: the widget's own size. ViewScale: pixels for one of its units. The page is never narrower than Least. */
	FPhoneSheet() = default;
	FPhoneSheet(FVector2f Screen, float ViewScale, float High, float Least)
	{
		const FMargin S = Fingers::Safe();
		const float K = FMath::Max(ViewScale, .01f);
		At = FVector2f(S.Left, S.Top) / K;
		const FVector2f Room = Screen - At - FVector2f(S.Right, S.Bottom * .5f) / K; // the bar at the bottom needs only half of that
		Fit = FMath::Max(FMath::Min(Room.Y / High, Room.X / Least), .01f);
		Size = Room / Fit;
		Around = FMargin(At.X, At.Y, S.Right / K, S.Bottom * .5f / K);
	}
	Sign::FPainter Painter(const Sign::FPainter& Screen) const
	{
		Sign::FPainter P = Screen;
		P.Geo = Screen.Geo.MakeChild(Size, FSlateLayoutTransform(Fit, At)); // a real scale, so letters stay sharp
		Sign::SheetSize = Size;
		Sign::SheetRim = FMargin(Around.Left / Fit, Around.Top / Fit, Around.Right / Fit, Around.Bottom / Fit);
		return P;
	}
	static void Done() { Sign::SheetSize = FVector2f::ZeroVector; Sign::SheetRim = FMargin(0.f); }
	/** From the widget's units to the page's. */
	FVector2f Point(FVector2f Design) const { return (Design - At) / Fit; }

private:
	FMargin Around = FMargin(0.f);
};
