#pragma once

#include "CoreMinimal.h"
#include "CalmScreen.h"
#include "Fingers.h"
#include "EdgeGuide.h"
#include "RaceClub.h"
#include "RaceSettings.h"
#include "PhoneSheet.h"
#include "SignKit.h"
#include "Widgets/SLeafWidget.h"

class ARaceController;
class ARaceDirector;
struct FRacer;

/** Racing, the pause and the result, rebuilt from the art folder's race.html. */
class SRaceScreens : public SLeafWidget
{
public:
	/** F1, on a phone: style points, the last two things that happened, and calls. */
	static inline bool bPhoneMore = true;
	SLATE_BEGIN_ARGS(SRaceScreens) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, ARaceController* InOwner);

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual void Tick(const FGeometry& Geo, const double Time, const float Dt) override;
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;

	bool IsModal() const;
	/** True when the Race Settings Picture tab is open on a phone so the live race stays visible behind it. */
	bool ShowsPicture() const { return Settings.ShowsPicture(); }
	bool Press(const FKey& Key);
	/** The settings page gets every key first while it is open. */
	bool SettingsInput(const FKey& Key, EInputEvent Event) { return Settings.Input(Key, Event); }
	void Step(FVector2f Direction);
	void MouseMoved(FVector2f Design);
	/** A finger on this page, from the controller. A tap points and presses in one go. */
	void Finger(ETouchType::Type Type, FVector2f Pixels);
	void LetGo() { Settings.LetGo(); bFingerMoved = true; }
	/** Where a button of the page that is open is, in pixels. For tests. */
	FVector2f PixelsOf(FName Id) const;
	/** Only what is under the pointer. */
	void Click() { if (Spots.Hover(MouseAt)) Spots.Act(); }
	/** From the F1 menu: where the small map hangs, and how big it is. 1 is as big as it was in the first version, at the top in the middle. */
	enum EMapSpot : int32 { MapRight, MapMiddle, MapNowhere };
	static inline int32 MapSpot = MapRight;
	static inline float MapSize = .7f;
	/** F1: who drives that car, over the cars of an online race. */
	static inline bool bNameTags = true;
	/** F1: the sign at the end says this place, only to look at it. 0 is the real one. */
	static inline int32 ShowPlace = 0;

	/** The hint about looking behind, by its name in the settings file. It comes once, in the first race. */
	static constexpr const TCHAR* BehindHint = TEXT("LookBehind");

	/** A new start: the sign at the end begins with its first page again. */
	void ForgetClub() { ClubSheet = 0; }

	void Paused(bool bAskAgain = false) { PausePage(bAskAgain ? EAsk::Again : EAsk::Nothing); }
	/** Gamepad drift labels shown on "How to race", matching ABuggyPawn::MapKeys. */
	static TArray<FString> DriftPadLabels();

private:
	friend struct FTogetherTest;
	friend class FFingerSettingsTest;
	/** Streaks that run from the middle of the picture to its edges while it goes fast. Under every sign. */
	void SpeedLines(const Sign::FPainter& P) const;
	void Racing(const Sign::FPainter& P) const;
	/** Few signs: each one comes when it changes. The rules are in CalmScreen.h. */
	void RacingCalm(const Sign::FPainter& P) const;
	void Watch();
	void Call(const Sign::FPainter& P) const;
	/** Kevin's "Today: ..." race bonus plate at the start of a race (matching MenuDrivers::Notes in rounds). */
	void DriverNote(const Sign::FPainter& P, float Y, bool bTouch) const;
	void Behind(const Sign::FPainter& P) const;
	/** Seconds since that hint came up, below 0 while it isn't there, and how long the key has been held meanwhile. */
	float BehindFor = -1.f, BehindHeld = 0.f;
	void WrongWay(const Sign::FPainter& P) const;
	void Feed(const Sign::FPainter& P, float Right, float Top, bool bBeside, int32 Most) const;
	void LifeRing(const Sign::FPainter& P) const;
	void BoostBoard(const Sign::FPainter& P) const;
	FCalmScreen Signs;
	float BoostWas = -1.f;
	void PlaceSign(const Sign::FPainter& P) const;
	void TrackSign(const Sign::FPainter& P) const;
	void Points(const Sign::FPainter& P) const;
	void CarCorner(const Sign::FPainter& P) const;
	void Item(const Sign::FPainter& P) const;
	void Edges(const Sign::FPainter& P) const;
	mutable EdgeGuide::FHistory EdgeHistory;
	mutable EdgeGuide::FGlide EdgeGlide;
	void Count(const Sign::FPainter& P) const;
	void Pause(const Sign::FPainter& P) const;
	void Controls(const Sign::FPainter& P, FVector2f At, float Size) const;
	void Result(const Sign::FPainter& P) const;
	/** Only in online races, in RaceTogether.cpp. */
	void ResultTogether(const Sign::FPainter& P) const;
	void NameTags(const Sign::FPainter& P) const;
	static FString FaceOf(const ARaceDirector& Of, const FRacer& X);
	// ---- races of the race club, in RaceClubScreens.cpp
	friend struct FClubShots;
	struct FResultButton { FName Id; FString Text; TFunction<void()> Act; };
	/** Seconds until the last one has to go, or the time trial's clock and how far the ghost is. */
	void ClubHud(const Sign::FPainter& P) const;
	FString ClubHead() const;
	FString ClubWords() const;
	TArray<FResultButton> ClubButtons() const;
	/** The cup's table, and after its last race the podium. */
	void ClubTable(const Sign::FPainter& P) const;
	void TurnClub(int32 Sheet);
	int32 ClubSheet = 0;
	double ClubSheetAt = 0;
	TOptional<FRaceClub::FPrize> ClubPrize;
	void Head(const Sign::FPainter& P, const FRacer& X, FVector2f Middle, float Radius, const FLinearColor& Ring, float Line) const;
	FVector2f OnMap(float S) const;
	/** The small map's sign. Its lines, faces and text shrink less than the sign itself, so they stay readable. */
	struct FMapSign { FVector2f At, Size, Room, RoomAt; float TextAt, Px, Face, Rival, Part; };
	FMapSign MapSign() const;

	TWeakObjectPtr<ARaceController> Owner;
	FVector2f FingerFrom = FVector2f::ZeroVector;
	bool bFingerMoved = false;
	ARaceDirector* Race = nullptr;
	const FRacer* Me = nullptr;
	mutable Sign::FSpots Spots;
	mutable FRaceSettings Settings;
	/** What the pause menu wants to be sure about. */
	enum class EAsk : uint8 { Nothing, Leave, Again } Asking = EAsk::Nothing;
	void PausePage(EAsk To) { Asking = To; Spots.ForgetButtons(); Spots.Focus("Resume"); }
	FVector2f MouseAt = FVector2f(-1.f, -1.f);
	/** Pause, settings and the result on a phone. */
	mutable FPhoneSheet Sheet;
	float W = 1920, H = 1080, Dt = 0, ShownBoost = 0, FrameTime = 1.f / 60.f;
	double Now = 0;
	mutable TArray<FVector2f> Road;
	mutable float RoadSize = 0.f;
	mutable FBox2f MapBox = FBox2f(ForceInit);
};
