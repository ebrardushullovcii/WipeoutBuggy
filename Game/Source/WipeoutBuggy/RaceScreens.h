#pragma once

#include "CoreMinimal.h"
#include "RaceSettings.h"
#include "SignKit.h"
#include "Widgets/SLeafWidget.h"

class ARaceController;
class ARaceDirector;
struct FRacer;

/** Racing, the pause and the result, rebuilt from the art folder's race.html. */
class SRaceScreens : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SRaceScreens) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, ARaceController* InOwner);

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual void Tick(const FGeometry& Geo, const double Time, const float Dt) override;
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;

	bool IsModal() const;
	bool Press(const FKey& Key);
	/** The settings page gets every key first while it is open. */
	bool SettingsInput(const FKey& Key, EInputEvent Event) { return Settings.Input(Key, Event); }
	void Step(FVector2f Direction);
	void MouseMoved(FVector2f Design);
	/** Only what is under the pointer. */
	void Click() { if (Spots.Hover(MouseAt)) Spots.Act(); }
	void Paused(bool bAskAgain = false) { Asking = bAskAgain ? EAsk::Again : EAsk::Nothing; Spots.Focus("Resume"); }

private:
	void Racing(const Sign::FPainter& P) const;
	void PlaceSign(const Sign::FPainter& P) const;
	void TrackSign(const Sign::FPainter& P) const;
	void Points(const Sign::FPainter& P) const;
	void CarCorner(const Sign::FPainter& P) const;
	void Item(const Sign::FPainter& P) const;
	void Edges(const Sign::FPainter& P) const;
	void Count(const Sign::FPainter& P) const;
	void Pause(const Sign::FPainter& P) const;
	void Result(const Sign::FPainter& P) const;
	void Head(const Sign::FPainter& P, const FRacer& X, FVector2f Middle, float Radius, const FLinearColor& Ring, float Line) const;
	FVector2f OnMap(float S) const;

	TWeakObjectPtr<ARaceController> Owner;
	ARaceDirector* Race = nullptr;
	const FRacer* Me = nullptr;
	mutable Sign::FSpots Spots;
	mutable FRaceSettings Settings;
	/** What the pause menu wants to be sure about. */
	enum class EAsk : uint8 { Nothing, Leave, Again } Asking = EAsk::Nothing;
	FVector2f MouseAt = FVector2f(-1.f, -1.f);
	float W = 1920, H = 1080, Dt = 0, ShownBoost = 0;
	double Now = 0;
	mutable TArray<FVector2f> Road;
	mutable FBox2f MapBox = FBox2f(ForceInit);
};
