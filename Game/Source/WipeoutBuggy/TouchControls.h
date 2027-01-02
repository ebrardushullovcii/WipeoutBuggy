#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"
#include "GameSettings.h"
#include "InputCoreTypes.h"
#include "SignKit.h"
#include "Widgets/SLeafWidget.h"

class ABuggyPawn;
class APlayerController;
class ARoundController;
class ARaceController;

/**
 * Two thumbs on a phone: a stick under the left one, big round buttons under the right one, and everything between them turns the camera.
 * A button only presses the action's own key, so a round and a race hear nothing new. The stick goes straight to the car, like keys that are held through a page.
 */
class STouchControls : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(STouchControls) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, APlayerController* InOwner);

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual void Tick(const FGeometry& Geo, const double Time, const float Dt) override;
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;

	/** Off while a page is open. Fingers that are down let go when it changes. */
	enum class EMode : uint8 { Off, Drive };
	void Show(EMode To);
	EMode Mode() const { return Now; }
	/** False: this finger isn't on anything here. */
	bool Finger(int32 Index, ETouchType::Type Type, FVector2f Pixels);
	void LetGo();
	/** Settings, Touch: every button can be dragged to another place. Over everything else, until "Done". */
	void Arrange(bool bOn);
	bool IsArranging() const { return bArranges; }
	void ArrangeFinger(int32 Index, ETouchType::Type Type, FVector2f Pixels);
	/** What the stick and the held buttons ask of the car. */
	FBuggyInput Drive() const;
	/** Points the view turned since the last time, like a mouse. */
	FVector2f TakeLook();
	/** A tap looks back for a moment, holding as long as it lasts. */
	bool Behind() const { return IsDown(EAct::Behind) || FPlatformTime::Seconds() < BehindUntil; }
	/** Settings: every hint and the words on the buttons come once more. */
	static void TellAgain(bool bAgain = true);
	static inline float BackSeconds = 1.3f;
	/** A thumb pushes later than a key that was held all along. With so many seconds left in a jump it still gets its flip, only faster. */
	static inline float FlipLate = 1.25f;
	/** What the buttons cover right now, in pixels of the viewport. Empty while there are none. For signs that keep off them. */
	static const TArray<FBox2f>& Covered() { return Boxes; }
	/** What a hint and the thumb that shows it cover, in the same pixels. Words and arrows keep off them, but no sign moves away for something that is gone in a moment. */
	static const TArray<FBox2f>& CoveredByHint() { return HintBoxes; }

	/** F1, page Fingers. */
	static inline float ButtonSize = 1.f, See = 1.f, StickReach = 135.f, Dead = .1f, SteerCurve = 1.35f, CalmFast = 0.f, StickCatch = 1.7f, Straightens = .3f, BrakeFrom = .6f, LookTurns = 2.4f, SignSize = .9f;
	static inline bool bAutoGas = true;
	/** The camera on a phone looks at where the car will be in so many seconds, and this much of the way into a turn. Never farther than so many metres, or the car would sink under the signs. */
	static inline float AheadSeconds = .42f, AheadTurn = 1.f, AheadMost = 6.5f;
	/** How far to move the point it looks at, in cm. For ABuggyPawn::MoveCamera, once a frame. Nothing without fingers. */
	static FVector LooksAhead(const ABuggyPawn& Car, bool bCut, float Dt);
	/** One millimetre on a 16 Pro Max, in units of the sheet. */
	static constexpr float Mm = 14.8f;

private:
	struct FButton
	{
		EAct Act = EAct::Count;
		FVector2f At = FVector2f::ZeroVector;
		float R = 80.f;
		FString Text, Picture;
		FLinearColor Color = Sign::Navy;
		/** A ring around it, from 0 to 1. Below 0 there is none. */
		float Full = -1.f;
		bool bReady = true;
		int32 Count = 0;
		/** Says what it is in every round, not only in the first. */
		bool bWords = false;
		FKey Key;
	};
	struct FFinger
	{
		enum EWhat : uint8 { Nothing, Stick, Look, Press } What = Nothing;
		FVector2f From = FVector2f::ZeroVector, At = FVector2f::ZeroVector;
		/** Where the stick feels the thumb: without its trembling, and without lag when it moves fast. */
		FVector2f Soft = FVector2f::ZeroVector, SoftSpeed = FVector2f::ZeroVector, SoftWas = FVector2f::ZeroVector;
		/** It has been dragged away from where it went down. */
		bool bAway = false;
		/** The system had it at least once. */
		bool bKnown = false;
		/** Absorb the next Moved after a 180-degree landscape flip without snapping camera or steering. */
		bool bRebase = false;
		EAct Act = EAct::Count;
		/** Slid from the boost to the drift, or back: that one counts too. */
		EAct Also = EAct::Count;
		FKey Key;
		double Began = 0.;
	};
	TArray<FButton> Buttons() const;
	/** The same before the player's own places, and all of them while they are being moved. */
	TArray<FButton> UsualButtons() const;
	static int32 PlaceOf(EAct A);
	bool bArranges = false;
	int32 Drags = INDEX_NONE; EAct DragAct = EAct::Count; FVector2f DragBy = FVector2f::ZeroVector, DragAt = FVector2f::ZeroVector;
	void PaintButton(const Sign::FPainter& P, const FButton& B, bool bOn, float Px) const;
	void PaintArrange(const Sign::FPainter& P, float Px) const;
	struct FSign { FVector2f At, Size; };
	FSign DoneSign() const { return { FVector2f(W * .5f + 20.f, H * .5f - 50.f), FVector2f(300.f, 100.f) }; }
	FSign ResetSign() const { return { FVector2f(W * .5f - 320.f, H * .5f - 50.f), FVector2f(300.f, 100.f) }; }
	/** Whatever nobody could guess is said once, with a thumb that shows it: one at a time, and only when it fits. */
	enum EHint : int32 { Steer, Brake, Boost, Drift, Look, Aim, Flip, Hints };
	static const TCHAR* const HintNames[Hints];
	int32 Hint = Hints; float HintFor = 0.f, HintDone = 0.f, HintRest = .5f;
	/** What has happened so far: thrown something, dragged the view. */
	bool bThrew = false; float Looked = 0.f;
	static inline int32 TellNo = 0; int32 SeenTellNo = 0;
	bool MayHint(int32 Which) const;
	double BehindUntil = -1.;
	int32 FlipHints = 0;
	void StepHints(float Dt);
	/** Where the hint's sign stands, and the middle of what its thumb does. False while there is none. */
	struct FHintPlace { FSign Sign; FVector2f Thumb = FVector2f::ZeroVector, Boost = Thumb, Drift = Thumb, Item = Thumb; bool bStick = false, bHeld = false; };
	bool PlaceHint(FHintPlace& Out) const;
	void PaintHint(const Sign::FPainter& P, float Px) const;
	bool LeftHanded() const;
	bool Mirrors(EAct A) const;
	float Reach() const;
	/** It stays in one place and its middle never moves. Otherwise it appears wherever the thumb lands, and comes along. */
	static bool Stays();
	/** Its middle, for one that stays. */
	FVector2f StickHome() const;
	/** Where a thumb that steers can land: the lower part of its side. Whoever holds the phone also touches the glass at its edges and in the upper corners, most of all while pressing its buttons, and that is no steering. */
	bool SteersAt(FVector2f At) const;
	/** Drops fingers the phone no longer knows, so none can go on steering after a lost end. */
	void ForgetGone();
	/** Absorbs 180-degree landscape flips before the next Moved arrives. */
	void SyncOrient();
	float SizeNow() const;
	static bool HasSymbol(EAct A);
	static void Symbol(const Sign::FPainter& P, EAct A, FVector2f At, float R, const FLinearColor& Color, float Px);
	bool bWords = false, bWordsKnown = false, bWordsTold = false;
	/** Vibrates for landings, hits and chests. */
	void Feel(float Dt);
	static inline TArray<FBox2f> Boxes, HintBoxes;
	float Flew = 0.f, FellAt = 0.f;
	int32 SeenRammed = 0; double SeenHit = -100.; float SeenHurt = 99.f; bool bWasPicking = false;
	void Soften(float Dt);
	void Send(const FKey& Key, bool bDown);
	void Release(FFinger& F);
	bool IsDown(EAct A) const;
	ARoundController* InRound() const;
	ARaceController* InRace() const;

	TWeakObjectPtr<APlayerController> Owner;
	EMode Now = EMode::Off;
	TMap<int32, FFinger> Down;
	FVector2f Turned = FVector2f::ZeroVector;
	/** The car waits until somebody touches the screen for the first time. */
	bool bAwake = false;
	/** A quick tap still aims at the nearest crowd first, and throws as soon as it has. */
	FKey ThrowKey;
	float ThrowWait = 0.f;
	float W = 1920.f, H = 1080.f, Scale = 1.f;
	int32 SeenOrient = 0;
};
