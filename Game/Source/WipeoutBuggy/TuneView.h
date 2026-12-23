#pragma once

#include "CoreMinimal.h"
#include "Widgets/SLeafWidget.h"

class UTunePanel;
namespace Sign { class FPainter; }

/** What can be under the mouse in the F1 menu. */
enum class ETunePart : uint8 { None, Panel, Tab, Row, Slider, Less, More, Value, Reset, ResetPage, Close, Scroll };

struct FTuneSpot
{
	ETunePart Part = ETunePart::None;
	/** The page for a tab, the line for everything on a line. */
	int32 Index = INDEX_NONE;
	FVector2f At = FVector2f::ZeroVector, Size = FVector2f::ZeroVector;
	bool Is(ETunePart P, int32 I) const { return Part == P && Index == I; }
};

/** Paints the F1 menu on the right side of the screen and remembers where everything is, so the mouse can use it. */
class STuneView : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(STuneView) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&, UTunePanel* InPanel);
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }

	/** What lies under this place on the screen. */
	FTuneSpot Find(const FVector2D& Screen) const;
	/** How far along a spot the mouse is, from 0 to 1, and it goes on past the ends. */
	FVector2f Share(const FTuneSpot& Spot, const FVector2D& Screen) const;
	/** The middle of a spot on the screen, for tests. */
	bool Middle(ETunePart Part, int32 Index, FVector2D& Screen) const;

	void ScrollBy(float Lines) { Top += Lines; }
	void ScrollTo(float Share) { Top = Share * Most; }
	/** Brings a line into view after the arrow keys moved there. */
	void Follow(int32 Line) { ToFollow = Line; }
	void Home() { Top = 0.f; }
	FTuneSpot Under, Held;

private:
	FVector2f Local(const FVector2D& Screen) const;
	void Paint(Sign::FPainter& P, float High) const;

	TWeakObjectPtr<UTunePanel> Panel;
	mutable TArray<FTuneSpot> Spots;
	mutable float Scale = 1.f, Top = 0.f, Most = 0.f;
	mutable int32 ToFollow = INDEX_NONE;
};
