#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "HeldKeys.h"
#include "MenuPointer.h"
#include "RaceController.generated.h"

class ARaceDirector;
class SRaceScreens;
class STouchControls;

/** The race's screens, its pause, and the keys for both. Driving keys stay in BuggyPawn. */
UCLASS()
class ARaceController : public APlayerController
{
	GENERATED_BODY()

public:
	ARaceController();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void PlayerTick(float Dt) override;
	virtual bool InputKey(const FInputKeyEventArgs& Args) override;
	virtual bool InputTouch(const FTouchId TouchId, const ETouchType::Type Type, const FVector2D& At, const float Force, const uint64 Timestamp) override;

	ARaceDirector* GetRace() const;
	/** F1 can try either interruption without touching the operating system. */
	void PauseForPad();
	void PauseForWindow(const TCHAR* Why = TEXT("was put away in F1"));
	void PhoneLeaves(bool bGone);
	void PhoneSaves();
	/** Nothing waits under Continue any more. Practice from a report leaves it as it is. */
	void ForgetResume();
	bool UsingGamepad() const { return bPadNow; }
	/** The pause menu is open. */
	bool IsStopped() const { return bStopped; }
	/** The buttons for thumbs, for the page that moves them. */
	STouchControls* Thumbs() const { return Touch.Get(); }
	/** The race screens widget (pause, settings, result). */
	SRaceScreens* Screens() const { return Panel.Get(); }
	bool LostPad() const { return bPadGone; }
	/** Somebody drives, so the mouse and the right stick may turn the view. */
	bool MayLook() const;
	/** Seconds of the 3, 2, 1 that are left after a pause. */
	float ResumeLeft() const { return Resume; }
	/** bAskAgain opens the pause with the question whether to start over. */
	void Stop(bool bOn, bool bAskAgain = false);
	void Again();
	/** Another race of the race club, from the sign at the end. */
	void GoClub(const struct FRaceStart& Race);
	/** In a cup only some races may be driven again, and then it says so with -1 when there are none left. Anywhere else it is always 99. */
	int32 AgainLeft() const;
	/** Back to the menus: the maps and races, or the garage. */
	void Leave(bool bGarage = false);
	/** From an online race: to the lobby with everybody, or away from them. */
	void LeaveTogether(bool bToLobby);
	/** The host starts the same course once more, and everybody comes along. */
	void AgainTogether();

private:
	friend struct FTogetherTest;
	TSharedPtr<SRaceScreens> Panel;
	TSharedPtr<SWidget> Holder;
	FDelegateHandle WindowFocus, Pads, Deactivates, Leaves;
	/** Only with a touch screen, see TouchControls.h. The number is the finger that chooses on a page. */
	TSharedPtr<STouchControls> Touch;
	TSharedPtr<SWidget> TouchHolder;
	int32 PageFinger = INDEX_NONE;
	/** A person plays, so the race waits while the window is away. Never in tests, which run unattended. */
	bool bWatchesWindow = false;
	void ReleaseControls();
	bool bPadGone = false;
	FHeldKeys Held;
	/** How far the mouse has moved since the last look around, see DriveCamera.h. */
	FVector2f Looked = FVector2f::ZeroVector;
	void LookAround(bool bMayLook);
	bool bPadNow = false, bStopped = false, bStickFree = false, bRecordedRaceResume = false, bBoostWas = false, bWasDone = false;
	/** The mouse belongs to a menu right now, and not to the driving. */
	bool bMouseInMenus = false;
	float Resume = 0.f, StepWait = 0.f, BoostRumbleRest = 0.f;
	TWeakObjectPtr<class ABuggyPawn> BoundCar;
	void BindCarRumble();
	FMenuPointer Pointer;
};
