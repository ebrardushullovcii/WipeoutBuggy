#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "RaceController.generated.h"

class ARaceDirector;
class SRaceScreens;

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

	ARaceDirector* GetRace() const;
	bool UsingGamepad() const { return bPadNow; }
	/** The pause menu is open. */
	bool IsStopped() const { return bStopped; }
	/** Seconds of the 3, 2, 1 that are left after a pause. */
	float ResumeLeft() const { return Resume; }
	void Stop(bool bOn);
	void Again();
	/** After a win: straight into the map it opened, or to the menus if that map isn't in the game yet. */
	void GoOn();
	/** Back to the menus: the maps or the garage. */
	void Leave(bool bGarage = false);

private:
	TSharedPtr<SRaceScreens> Panel;
	TSharedPtr<SWidget> Holder;
	bool bPadNow = false, bStopped = false;
	float Resume = 0.f, StepWait = 0.f;
	FVector2D Mouse = FVector2D::ZeroVector;
};
