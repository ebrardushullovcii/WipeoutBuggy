#pragma once

#include "CoreMinimal.h"
#include "SignKit.h"
#include "Widgets/SLeafWidget.h"

class ADamFinale;

/** What the dam's finale paints over the game: the arrow to the king, the foam that fills the picture, and the two postcards. The parts are from art/map-dam/postcards. */
class SFinaleScreen : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SFinaleScreen) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, ADamFinale* InOf);

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;

	/** Which of the three buttons under the results lies here, or INDEX_NONE. Both in pixels of the window. */
	static int32 ButtonAt(FVector2f Mouse, FVector2f Window);
	/** On the button for skipping, which only a phone has. */
	static bool SkipAt(FVector2f Finger, FVector2f Window);

private:
	void Arrow(const Sign::FPainter& P, FVector2f Size) const;
	void Card(const Sign::FPainter& P, FVector2f Size) const;
	void Results(const Sign::FPainter& P, float T) const;
	void Front(const Sign::FPainter& P, bool bWin) const;
	/** A picture that was made while playing. */
	void Photo(const Sign::FPainter& P, class UTexture2D* Texture, FVector2f At, FVector2f Size, const FLinearColor& Tint) const;

	TWeakObjectPtr<ADamFinale> Of;
	mutable FSlateBrush Brushes[2];
};
