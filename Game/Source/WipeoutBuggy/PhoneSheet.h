#pragma once

#include "CoreMinimal.h"
#include "Fingers.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "SignKit.h"

/** A page on a phone: inside the round corners, and fewer units high, so everything on it is bigger. */
/** Texts that didn't fit their place on a phone however small they got. For tests. */
inline TSet<FString>& PhoneTooLong() { static TSet<FString> All; return All; }
/** Every text that was written with PhoneText while a test ran, so the test can count them. */
inline TSet<FString>& PhoneSaid() { static TSet<FString> All; return All; }
inline bool PhoneListens() { static const bool b = FParse::Param(FCommandLine::Get(), TEXT("faketouches")); return b; }
/** Words that stay inside their place, whoever's they are: smaller before they'd be cut off at the bottom. Gives back how high they are. */
inline float PhoneText(const Sign::FPainter& P, const FString& S, FVector2f At, float Room, float High, float Px, const FLinearColor& Color, float Lead = 1.1f)
{
	using namespace Sign;
	const auto Tall = [&](float Size) { return (LineCount(S, Room, Font(EFont::Bold, Size)) - 1) * Size * Lead + Size * 1.28f; }; // with what hangs below the last line
	while (Px > 16.f && Tall(Px) > High) Px -= 1.f;
	if (PhoneListens()) { PhoneSaid().Add(S); if (Tall(Px) > High + 1.f) PhoneTooLong().Add(S); }
	P.Wrapped(S, At, Room, EFont::Bold, Px, Color, Lead);
	return Tall(Px);
}

/** One line on a phone for what just happened: a trick, a combo, who was sent flying. High up in the sky, it drops in and goes again. Calm: it's only there. */
inline void PhoneCall(const Sign::FPainter& P, FVector2f Mid, float Room, const FString& Title, const FString& Worth, float Age, float Stay, bool bCalm, const FLinearColor& Color = Sign::Mustard)
{
	using namespace Sign;
	if (Title.IsEmpty() || Age < 0.f || Age >= Stay) return;
	constexpr float Px = 38.f, Small = 31.f;
	const float A = Measure(Title, Font(EFont::Sign, Px)).X, B = Worth.IsEmpty() ? 0.f : Measure(Worth, Font(EFont::Black, Small)).X;
	// What doesn't fit beside each other goes below each other. In one line the long ones got too small to read.
	const bool bTwo = B > 0.f && A + 18.f + B > Room;
	const float Wide = bTwo ? FMath::Max(A, B) : B > 0.f ? A + 18.f + B : A;
	const float K = FMath::Min(1.f, Room / FMath::Max(Wide, 1.f)) * (bCalm ? 1.f : 1.f + .35f * FMath::Square(FMath::Max(1.f - Age / .18f, 0.f)));
	const FPainter Q = P.Group(Mid - FVector2f(Wide * .5f, 0.f), { Wide, bTwo ? 94.f : 52.f }, K, 0.f, { .5f, 0.f }).Faded(FMath::Clamp(FMath::Min(Age * 12.f, (Stay - Age) * 5.f), 0.f, 1.f));
	Q.Text(Title, { bTwo ? (Wide - A) * .5f : 0.f, 0 }, EFont::Sign, Px, Color, EAlign::Left, 5);
	if (B > 0.f) Q.Text(Worth, bTwo ? FVector2f((Wide - B) * .5f, 47.f) : FVector2f(A + 18.f, 5.f), EFont::Black, Small, Cream, EAlign::Left, 5);
	P.Layer = Q.Layer;
}

/** On a button that moves a page along. Way: 0 right, 1 down, 2 left, 3 up. */
inline void PhoneArrow(const Sign::FPainter& P, FVector2f At, FVector2f Size, int32 Way)
{
	const FVector2f Mid = At + Size * .5f, Ahead = Way == 0 ? FVector2f(1, 0) : Way == 1 ? FVector2f(0, 1) : Way == 2 ? FVector2f(-1, 0) : FVector2f(0, -1), Side(-Ahead.Y, Ahead.X);
	const float S = FMath::Min(Size.X, Size.Y) * .24f;
	const TArray<FVector2f> Arrow = { Mid - Ahead * S * .5f + Side * S, Mid + Ahead * S * .6f, Mid - Ahead * S * .5f - Side * S };
	P.Line(Arrow, Sign::Ink, 11);
}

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
