#pragma once

#include "CoreMinimal.h"
#include "Endless.h"
#include "PhoneSheet.h"
#include "SignKit.h"
#include "Widgets/SLeafWidget.h"

class ARoundController;
class IInputProcessor;

/**
 * What endless mode shows: the button beside the next wave's sign, the swap screen behind it, and the name of a reaction in big letters.
 * It listens to keys by itself, before the game does, so the controller doesn't have to know about it. While it's open the world stands still.
 */
class SEndlessScreen : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SEndlessScreen) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, ARoundController* InOwner);

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual void Tick(const FGeometry& Geo, const double Time, const float InDt) override;
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;

	void Open(bool bOn);
	bool IsOpen() const { return bOpen; }
	/** Starts and stops hearing keys. */
	void Listen(bool bOn);

	// ---- from the listener. True when it was for this screen, and nobody else gets it.
	bool Press(const FKey& K, bool bRepeat);
	bool Click(const FVector2D& Screen, const FKey& Button);
	void Point(const FVector2D& Screen);
	bool Stick(const FKey& K, float Value);
	/** Open, and no menu on top of it. */
	bool Listens() const;

	/** For the F1 menu too. */
	static FLinearColor StateColor(ESurferState S);
	static const TCHAR* StateName(ESurferState S);
	/** The first free key for it. Players can put their own actions on any key. */
	static FKey OpenKey(bool bGamepad);

private:
	AEndless* Mine() const;
	void PaintButton(const Sign::FPainter& P);
	void PaintShout(const Sign::FPainter& P);
	void PaintSwap(Sign::FPainter& P);
	void PaintCar(Sign::FPainter& P, FVector2f At, FVector2f Size);
	void PaintChoices(Sign::FPainter& P, FVector2f At, FVector2f Size);
	void PaintAbout(Sign::FPainter& P, FName Piece, FVector2f At, FVector2f Size, bool bNew);
	void PaintTowers(Sign::FPainter& P);
	/** A button with a key on it. Returns its width. */
	float Button(const Sign::FPainter& P, FName Id, const FString& Text, const FKey& Key, const FKey& Pad, FVector2f At, Sign::EPlate Kind, TFunction<void()> Do);
	void Chip(const Sign::FPainter& P, ESurferState S, FVector2f At) const;
	static FString TowerPicture(const ATowerActor& T);
	FString NameOf(FName Piece) const;
	/** A finger has no way of only pointing: what can't be taken back shows itself at the first tap and happens at the second. */
	void Tap(bool bFinger);
	void Turn(bool bToTowers);
	void Back();

	TWeakObjectPtr<ARoundController> Owner;
	TSharedPtr<IInputProcessor> Keys;
	ARoundGame* Round = nullptr;
	Sign::FSpots Spots;
	/** On a phone: the open page, and the sign that opens it, which is a button there. */
	mutable FPhoneSheet Sheet;
	mutable FGeometry SignGeo;
	mutable FBox2f SignBox = FBox2f(ForceInit);
	mutable double SignSeen = -1.;
	bool bOpen = false, bTowers = false, bPad = false, bMoving = false, bSure = false, bStickFree = false;
	/** What is about to be replaced, and the chosen tower. */
	FName Picked;
	/** On a phone: the exchange or the place that the last tap showed. */
	FName Tapped;
	TWeakObjectPtr<ATowerActor> Chosen;
	FVector2f Lean = FVector2f::ZeroVector;
	float StepWait = 0.f, W = 1920.f, H = 1080.f, Dt = 0.f;
	double Now = 0, OpenedAt = 0;
};
