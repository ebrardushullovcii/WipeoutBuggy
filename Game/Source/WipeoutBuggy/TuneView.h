#pragma once

#include "CoreMinimal.h"
#include "Widgets/SLeafWidget.h"

class UTunePanel;
namespace Sign { class FPainter; }

/** What can be under the mouse in the F1 menu. */
enum class ETunePart : uint8 { None, Panel, Tab, Row, Slider, Less, More, Value, Reset, ResetPage, Close, Scroll, Group, Search, Found };

struct FTuneSpot
{
	ETunePart Part = ETunePart::None;
	/** The page for a tab, the group for a group, the place in the list for something found, the line for everything on a line. */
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

	/** For fingers, see TuneFinger.cpp: all pages as tiles, or the lines of one. How far it is rolled down, and how fast it still rolls. */
	static inline bool bHome = true;
	static inline float HomeRoll = 0.f;
	mutable float Roll = 0.f, RollMost = 0.f;
	float Flow = 0.f, FlowNext = 0.f;
	FVector2f Local(const FVector2D& Screen) const;
	/** A place as a share of the picture, in pixels of the screen. */
	FVector2D Pixels(const FVector2D& Share) const;

	void ScrollBy(float Lines) { Top += Lines; }
	void ScrollTo(float Share) { Top = Share * Most; }
	/** Only if a group has more pages than there is room for. Says whether it could. */
	bool ScrollTabs(int32 Rows);
	/** Brings a line into view after the arrow keys moved there. */
	void Follow(int32 Line) { ToFollow = Line; }
	void Home() { Top = 0.f; }
	/** Texts that were wider than their room however small they got. For tests. */
	static inline TSet<FString> TooLong;
	FTuneSpot Under, Held;
	/** Last input on this panel, used by the footer and for repeated numerical steps. */
	bool bPadHints = false, bPadSearch = false;
	FKey PadDirection;
	double PadSince = 0., SaveAfter = 0.;
	int32 PadPage = INDEX_NONE, PadLine = INDEX_NONE;

private:
	friend class AMenuTest;
	int32 PaintFinger(const FGeometry& Geo, FSlateWindowElementList& Out, int32 Layer) const;
	void Paint(Sign::FPainter& P, float High) const;
	/** Places the search field, the groups and the pages of the chosen one, and returns where the lines may start. Never more than a third of the panel. */
	float LayGroups(const TArray<int32>& Shown, float High, TArray<FTuneSpot>& Parts) const;
	void PaintGroups(Sign::FPainter& P, const TArray<FTuneSpot>& Parts) const;
	void PaintFound(Sign::FPainter& P, const TArray<int32>& Shown, float From, int32 Fits) const;

	TWeakObjectPtr<UTunePanel> Panel;
	mutable TArray<FTuneSpot> Spots;
	mutable float Scale = 1.f, Top = 0.f, Most = 0.f;
	mutable int32 ToFollow = INDEX_NONE;
	/** For a group with more pages than fit: the first row of them that shows, how many more there are, and the page that was brought into view. */
	mutable int32 TabTop = 0, TabMost = 0, TabSeen = INDEX_NONE;
};
