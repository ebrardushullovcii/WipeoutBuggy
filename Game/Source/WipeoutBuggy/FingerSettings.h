#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineBaseTypes.h"
#include "GameSettings.h"
#include "PhoneSheet.h"
#include "SignKit.h"

class STouchControls;

/**
 * The settings for fingers: all five pages, with their lists and questions. There is only this one, so a round, a race and whatever comes next can never show different settings.
 * Whoever shows it keeps the buttons and the number of the page, because the page for keys and gamepads uses the same two, and says with FHost what is different there.
 *   Fill in FHost, Open(), then every picture Paint() and for every finger Finger(). Race screens do exactly that, see RaceSettings.cpp.
 *   The round's menus paint their own sheets, so they call Page() and Top() themselves, see MenuSettings.cpp.
 * A finger scrolls everywhere. A tap counts when it is lifted where it came down, and a slider only follows a finger that goes sideways.
 */
class FFingerSettings
{
public:
	struct FHost
	{
		TFunction<UWorld*()> World;
		/** For "Move the buttons". */
		TFunction<STouchControls*()> Thumbs;
		TFunction<void()> Leave;
		TFunction<void(const TCHAR* Name, int32 Versions)> Say;
		/** The game stands still behind the page, so the picture page leaves room for it. */
		TFunction<bool()> Beside;
		/** What lies behind the pages when it isn't the game. False when there is nothing. */
		TFunction<bool(Sign::FPainter& P)> Behind;
		/** After a setting got a new value. */
		TFunction<void(FName Key)> Changed;
		/** Nobody watches surfers in a race. */
		bool bRace = false;
	};
	/** The page with the picture. */
	static constexpr int32 PicturePage = 3;

	FFingerSettings(Sign::FSpots& InSpots, int32& InTab) : Spots(InSpots), Tab(InTab) {}
	FFingerSettings(const FFingerSettings&) = delete;
	FFingerSettings& operator=(const FFingerSettings&) = delete;

	FHost Host;
	/** Remembers every setting as it is now, for "Back to how it was". */
	void Open(int32 To = 0);
	void Turn(int32 To);
	/** Another page is up, or this one begins at the top again. */
	void Rewind();
	/** A list or a question lies over the page. */
	bool IsCovered() const { return bAsking || !ListOf.IsNone(); }
	/** Puts that away. False when there was nothing. */
	bool Uncover(bool bLoud = false);
	/** The game has to be drawn: it shows beside the page, with every change at once. */
	bool ShowsPicture() const;

	/** How many units high the sheet is, and how wide at least. */
	static FVector2f PageRoom() { return FVector2f(820.f, 1400.f); }
	FVector2f TopRoom() const { return bAsking ? FVector2f(760.f, 1000.f) : FVector2f(860.f, 1160.f); }
	void Page(Sign::FPainter& P, float InW, float InH, double InNow);
	void Top(Sign::FPainter& P, float InW, float InH);
	/** All of it on a whole screen. Sheet is the one a finger has to be measured on afterwards. */
	void Paint(const Sign::FPainter& Screen, FVector2f Full, float ViewScale, FPhoneSheet& Sheet, double InNow, float Dt);

	/** At: on that sheet. Unit: how much of it is one of the 1080 the screen is high. */
	void Finger(ETouchType::Type Type, FVector2f At, float Unit);
	void LetGo() { bDown = bMoved = bSlides = false; Held = nullptr; }

private:
	friend class AMenuTest;
	friend class FFingerSettingsTest;
	struct FSlider { const FSettingRow* Row; FVector2f At, Size; };

	void Rows(Sign::FPainter& P);
	/** Presets, the frames per second, and every single thing with all its steps side by side. */
	void Picture(Sign::FPainter& P);
	void List(Sign::FPainter& P);
	void Question(Sign::FPainter& P);
	void More(Sign::FPainter& P, FVector2f At, float By, float Left, float Right);
	void Button(Sign::FPainter& P, FName Id, Sign::EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, bool bNoDuck = true);
	void Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck = true);
	bool On(FName Id) const { return !bUnder && Spots.Is(Id); }
	void Put(const FSettingRow& Row, int32 To);
	void Slide(float X);
	/** Every row of the page goes to what To says. The preset comes last: every single line before it makes the picture the player's own. */
	void SetAll(TFunctionRef<int32(const FSettingRow&)> To);
	void Ask();
	void Answer(bool bYes);
	TArray<const FSettingRow*> Shown() const;
	void Say(const TCHAR* Name, int32 Versions) const { if (Host.Say) Host.Say(Name, Versions); }
	UWorld* World() const { return Host.World ? Host.World() : nullptr; }

	Sign::FSpots& Spots;
	int32& Tab;
	float W = 1920.f, H = 1080.f, Scroll = 0.f, SliderBottom = 1e9f;
	double Now = 0., AgainAt = -100.;
	TMap<FName, int32> Were;
	FName ListOf, Before;
	bool bAsking = false, bUnder = false;
	TArray<FSlider> Sliders;

	// the finger that is down
	bool bDown = false, bMoved = false, bSlides = false;
	FVector2f From = FVector2f::ZeroVector, Was = FVector2f::ZeroVector;
	const FSettingRow* Held = nullptr;
	FName FocusWas;
};
