#pragma once

#include "CoreMinimal.h"
#include "SignKit.h"

/**
 * What the pages around Tower Defense, Road Trip and the races are made of, so that they look like the main game's own: a full picture of the place behind everything,
 * postcards to choose from, signs on ropes, and one big mustard sign for going on. It only paints. Whoever uses it keeps their own buttons and keys.
 * The browser version of Tower Defense uses this file too, so it knows nothing but SignKit.
 */
namespace MenuKit
{
	using namespace Sign;

	/** A picture that fills a box like a wallpaper. Zoom from 1 up shows less of it, and Look says which part: 0 is left or top, 1 is right or bottom. */
	void Photo(const FPainter& P, const FString& Name, FVector2f At, FVector2f Size, float Zoom = 1.f, FVector2f Look = FVector2f(.5f, .5f), const FLinearColor& Tint = FLinearColor::White);

	/** Everything painted so far gets soft. */
	void Blur(const FPainter& P, FVector2f Screen);

	/** Darker towards one side, so that words can be read on a picture. */
	void ShadeDown(const FPainter& P, FVector2f At, FVector2f Size, float From, float To, const FLinearColor& Color = Ink);
	void ShadeAcross(const FPainter& P, FVector2f At, FVector2f Size, float From, float To, const FLinearColor& Color = Ink);

	/** The picture behind a page. A new one fades in over the last one, and it never stands quite still. */
	struct FScene
	{
		/** Call it every frame with what should be there. */
		void Show(const FString& Name, double Now);
		void Paint(FPainter& P, FVector2f Screen, double Now, bool bBlurred, float Dim, bool bCalm) const;
		const FString& Name() const { return Here; }
	private:
		FString Here, Was;
		double Since = -100;
	};

	/** Something that moves towards where it should be, and arrives with a small bounce. */
	struct FSpring
	{
		float At = 0.f, Speed = 0.f;
		float To(float Goal, float Dt, float Stiff = 220.f, float Damp = 20.f);
	};

	/** How fast things arrive on these pages. 1 is usual, and F1 can slow it down to look at it. */
	extern float Pace;

	/** How far something has arrived, from 0 to 1. Age is how long the page has been open. */
	inline float Come(float Age, float After, float Long, bool bCalm) { return bCalm ? 1.f : EaseOut(FMath::Clamp((Age * Pace - After) / Long, 0.f, 1.f)); }

	/** As large as it fits, and never larger than Px. Returns the size it took. */
	float Fitted(const FPainter& P, const FString& S, FVector2f At, float Width, EFont Face, float Px, const FLinearColor& Color = Cream, EAlign Align = EAlign::Left, float Outline = 0.f, float Shadow = 0.f);

	/** Two ropes from above, to the upper edge of a sign. */
	void Ropes(const FPainter& P, float Left, float Right, float Top, float Bottom);

	/** A postcard: a picture with a white edge and its name in big letters below. Returns where the words begin. */
	void Postcard(const FPainter& P, FVector2f Size, float PhotoHigh, const FString& Picture, float Zoom, FVector2f Look, bool bPicked, bool bOpen = true);

	/** A small sign that sticks to something: an optional star, bolt or any other picture in front of a few words. Returns its width. */
	float Tag(const FPainter& P, FVector2f At, const FString& Words, EPlate Kind = EPlate::Navy, const FString& Icon = FString(), bool bStar = false, float Px = 26.f, EAlign Align = EAlign::Left);
	float TagWidth(const FString& Words, bool bIcon, float Px = 26.f);

	/** What one owns, in the corner at the upper right: the picture, a number, and what it is called. Returns its left edge. */
	float Purse(const FPainter& P, float Right, float Top, const FString& Icon, const FString& Number, const FString& Above, const FString& Below, TFunction<void(const FPainter&, FVector2f, float)> Draw = nullptr);

	/** Three stars in a row, or as many as there are. */
	void Stars(const FPainter& P, FVector2f Middle, float R, int32 Has, int32 Of = 3, bool bOnDark = true);

	/** The name of a page, on a sign that drops in on its ropes. Age is how long the page has been open. */
	void HangingTitle(FPainter& P, float Mid, const FString& Title, const FString& Under, float Age, bool bCalm, float Px = 58.f);

	/** A red dot with a number, for what is new. */
	void News(const FPainter& P, FVector2f Middle, int32 Count, double Now, bool bCalm);

	/** The steps of getting ready: done ones are teal with a check, the one that is open is mustard. */
	void Step(const FPainter& P, FVector2f At, FVector2f Size, int32 Number, const FString& Words, bool bHere, bool bDone);
}
