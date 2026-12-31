#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"
#include "GameSettings.h"
#include "InputCoreTypes.h"
#include "SignKit.h"
#include "Widgets/SLeafWidget.h"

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

	/** Driving, building, or nothing of this because a page is open. Fingers that are down let go when it changes. */
	enum class EMode : uint8 { Off, Drive, Build };
	void Show(EMode To);
	EMode Mode() const { return Now; }
	/** False: this finger isn't on anything here. */
	bool Finger(int32 Index, ETouchType::Type Type, FVector2f Pixels);
	void LetGo();
	/** What the stick and the held buttons ask of the car. */
	FBuggyInput Drive() const;
	/** Points the view turned since the last time, like a mouse. */
	FVector2f TakeLook();
	bool Behind() const { return IsDown(EAct::Behind); }

	/** F1, page Fingers. */
	static inline float ButtonSize = 1.f, StickReach = 120.f, SteerCurve = 1.25f, BrakeFrom = .55f, LookTurns = 2.4f, SignSize = .9f;
	static inline bool bAutoGas = true;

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
		FKey Key;
	};
	struct FFinger
	{
		enum EWhat : uint8 { Nothing, Stick, Look, Press } What = Nothing;
		FVector2f From = FVector2f::ZeroVector, At = FVector2f::ZeroVector;
		EAct Act = EAct::Count;
		FKey Key;
	};
	TArray<FButton> Buttons() const;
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
};
