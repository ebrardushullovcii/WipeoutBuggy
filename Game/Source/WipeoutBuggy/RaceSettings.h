#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineBaseTypes.h"
#include "GameSettings.h"
#include "FingerSettings.h"
#include "SignKit.h"

class ARaceController;

/**
 * The settings page inside the race's pause menu. It looks and works like the one in MenuSettings.cpp, with the same rows, file and buttons,
 * but it belongs to SRaceScreens, or to FTripPages on a road trip, instead of the round's menus. Rows that change nothing there stay out.
 * With fingers a race has the very same page as in a round: FingerSettings.h, with every row.
 */
class FRaceSettings
{
public:
	FRaceSettings();
	~FRaceSettings();
	FRaceSettings(const FRaceSettings&) = delete;
	FRaceSettings& operator=(const FRaceSettings&) = delete;

	bool IsOpen() const { return bOpen; }
	void Open(APlayerController* InOwner, int32 To = 0);
	void Close();
	/** For the F1 menu: pauses the race and opens the page right away. */
	static void OpenNow(ARaceController* C, int32 To = 0);

	/** Every key and mouse button while it's open. True when it was for this page. */
	bool Input(const FKey& K, EInputEvent Event);
	void Step(FVector2f Direction);
	/** In design pixels, like everything here. */
	void MouseMoved(FVector2f At);
	/** Every frame with real seconds, since the race stands still: the clocks of its questions. */
	void Tick(double Time);
	void Paint(Sign::FPainter& P, float InW, float InH, float Dt);

	/** The same for fingers, see FingerSettings.h. */
	void PaintPhone(const Sign::FPainter& Screen, FVector2f Full, float ViewScale, FPhoneSheet& Sheet, float Dt);
	void Finger(ETouchType::Type Type, FVector2f At, float Unit) { Phone.Finger(Type, At, Unit); }
	void LetGo() { Phone.LetGo(); }
	/** The race shows beside the page, with every change at once. */
	bool ShowsPicture() const { return bOpen && Phone.ShowsPicture(); }
	/** Where something on it is. For tests. */
	FVector2f MiddleOf(FName Id) const { return Spots.MiddleOf(Id); }

private:
	friend class FFingerSettingsTest;
	struct FAsk
	{
		FString Title, Text, Yes, No;
		Sign::EPlate YesKind = Sign::EPlate::Red;
		TFunction<void()> OnYes, OnNo;
		/** Answers no by itself after this many seconds. */
		float Seconds = 0.f;
	};
	struct FSlider { const FSettingRow* Row; FVector2f At, Size; };
	struct FArrow { const FSettingRow* Row; int32 Way; FVector2f At, Size; };

	void Press(const FKey& K, bool bRepeat);
	void Click();
	void Turn(int32 To);
	void Ask(FAsk Q);
	void Answer(bool bYes);
	void AskReset();
	/** Only what this page shows. Hidden rows keep what the player picked in the menus. */
	void Reset();
	void TryPicture(const TMap<FName, int32>& New);
	/** What only a race has to do after a setting changed. */
	void Changed(FName Key);
	void Change(const FSettingRow& Row, int32 Way);
	void Put(const FSettingRow& Row, int32 To);
	void Listen(EAct A, int32 Device);
	void Heard(const FKey& K);
	const FSettingRow* RowHere() const;
	TArray<const FSettingRow*> Shown() const;

	void Rows(Sign::FPainter& P, const FSettingRow*& Here);
	void Buttons(Sign::FPainter& P);
	void Preview(Sign::FPainter& P, const FSettingRow* Row) const;
	void Question(Sign::FPainter& P);
	void Listening(Sign::FPainter& P) const;
	void Button(Sign::FPainter& P, FName Id, Sign::EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, const Sign::FKeyName& Key, bool bKeyFirst, bool bNoDuck);
	void Pad(const Sign::FPainter& P, FVector2f At, float Width, const TCHAR* Lit) const;
	void Keyboard(const Sign::FPainter& P, FVector2f At, const FString& Lit) const;
	void Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck = true);
	bool On(FName Id) const { return !bUnder && Spots.Is(Id); }
	void Say(const TCHAR* Name, int32 Versions) const;
	UWorld* World() const;

	/** The one on screen, for the F1 menu. */
	static inline FRaceSettings* One = nullptr;

	TWeakObjectPtr<APlayerController> Owner;
	/** Whether a race is behind it. Road Trip opens the same page, with everything that changes something there. */
	bool bRace = true;
	bool Shows(FName Key) const;
	bool Shows(EAct A) const;
	Sign::FSpots Spots;
	bool bOpen = false, bAsking = false, bUnder = false, bDragging = false, bListening = false;
	int32 ListenDevice = 0;
	EButtonGroup ButtonGroup = EButtonGroup::Drive;
	int32 Page = 0;
	FFingerSettings Phone{ Spots, Page };
	float W = 1920.f, H = 1080.f, Fit = 1.f;
	double Now = 0.0, AskedAt = 0.0, ListenAt = 0.0, ShakeAt = -100.0;
	FAsk Asked;
	FName Before;
	EAct ListenFor = EAct::Boost;
	FString ListenNote;
	FVector2f Mouse = FVector2f(-1.f, -1.f);
	TArray<FSlider> Sliders;
	TArray<FArrow> Arrows;
};
