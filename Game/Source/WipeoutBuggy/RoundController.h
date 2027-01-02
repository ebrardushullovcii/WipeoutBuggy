#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "HeldKeys.h"
#include "MenuPointer.h"
#include "RoundController.generated.h"

class ACameraActor;
class ARoundGame;
class SInvalidationPanel;
class SMenuScreens;
class SRoundScreens;

/** Keys, mouse and gamepad for a round, its screens, and the camera that lifts up for building. Driving keys stay in BuggyPawn. */
UCLASS()
class ARoundController : public APlayerController
{
	GENERATED_BODY()

public:
	ARoundController();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void PlayerTick(float Dt) override;
	virtual void UpdateHiddenComponents(const FVector& ViewLocation, TSet<FPrimitiveComponentId>& Hidden) override;
	virtual bool InputKey(const FInputKeyEventArgs& Args) override;

	ARoundGame* GetRound() const { return Round; }
	/** F1 can try either interruption without touching the operating system. */
	void PauseForPad();
	void PauseForWindow(const TCHAR* Why = TEXT("was put away in F1"));
	bool UsingGamepad() const { return bPadNow; }
	bool WindowAway() const;
	/** Screen pixels for one design pixel. The design is 1080 high. */
	float ViewScale() const;
	SRoundScreens* Screens() const { return Panel.Get(); }
	/** Title, garage, settings, pause and results. None in test rounds, which start right away. */
	SMenuScreens* Menu() const { return Menus.Get(); }
	/** A camera that stands somewhere and looks, for tests and films. */
	TOptional<FTransform> Watch;
	/** Sync SInvalidationPanel caching on SRoundScreens when HudCache switch changes. */
	void SyncHudCache();

private:
	void MoveView(float Dt);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ACameraActor> Sky;
	TSharedPtr<SRoundScreens> Panel;
	TSharedPtr<SInvalidationPanel> HudCache;
	TSharedPtr<SMenuScreens> Menus;
	TSharedPtr<SWidget> Holder, MenuHolder;
	FDelegateHandle WindowFocus, Pads, Closing;
	/** The last save of a round, once. Before the first actor ends, because a save reads all of them: after ACrowd::EndPlay, the crowd has let go of its bosses. */
	void SaveLast();
	bool bSavedLast = false;
	/** A person plays, so the round waits while the window is away. Never in tests, which run unattended. */
	bool bWatchesWindow = false;
	void ReleaseControls();
	double SeenHit = -100;
	float SeenSpeed = -1.f; // so a saved speed counts from the first frame
	/** The mouse belongs to a menu right now, and not to the driving. */
	bool bMouseInMenus = false;
	bool bPadNow = false, bWasBuilding = false, bWasStopped = false, bWasPicking = false, bStickFree = false, bWasOver = false, bWasWrecked = false, bBoostWas = false;
	float Lift = 0.f, StepWait = 0.f, Dragged = 0.f, BoostRumbleRest = 0.f;
	bool bDrag = false, bFromTray = false;
	FName DragType;
	FHeldKeys Held;
	/** Moves the ring while an item is held: the mouse stays in one place meanwhile, so it never meets the edge of the window. */
	void AimItem(float Dt, bool bMayAim);
	bool bMouseHeld = false;
	/** Tells the car's camera what the mouse, the right stick and its key do, unless something else needs them. */
	void LookAround(bool bMayLook);
	/** The mouse and the right stick turn the view while something is being thrown. */
	bool LooksWhileAiming() const;
	FVector2f Looked = FVector2f::ZeroVector;
	float SeenAim = 1.f;
	FVector2D MouseWas = FVector2D::ZeroVector;
	FMenuPointer Pointer;
	FVector SkyAt = FVector::ZeroVector;
	float SkyDistance = 11500.f, SkyPitch = 68.f;
};
