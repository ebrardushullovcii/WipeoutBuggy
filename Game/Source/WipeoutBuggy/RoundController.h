#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "RoundController.generated.h"

class ACameraActor;
class ARoundGame;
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
	virtual bool InputKey(const FInputKeyEventArgs& Args) override;

	ARoundGame* GetRound() const { return Round; }
	bool UsingGamepad() const { return bPadNow; }
	/** Screen pixels for one design pixel. The design is 1080 high. */
	float ViewScale() const;
	SRoundScreens* Screens() const { return Panel.Get(); }
	/** A camera that stands somewhere and looks, for tests and films. */
	TOptional<FTransform> Watch;

private:
	void MoveView(float Dt);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ACameraActor> Sky;
	TSharedPtr<SRoundScreens> Panel;
	TSharedPtr<SWidget> Holder;
	bool bPadNow = false, bWasBuilding = false, bWasStopped = false, bWasPicking = false;
	float Lift = 0.f, StepWait = 0.f, Dragged = 0.f;
	bool bDrag = false;
	FVector2D Mouse = FVector2D::ZeroVector;
	FVector SkyAt = FVector::ZeroVector;
	FVector2f SkyShift = FVector2f::ZeroVector;
	float SkyDistance = 11500.f;
};
