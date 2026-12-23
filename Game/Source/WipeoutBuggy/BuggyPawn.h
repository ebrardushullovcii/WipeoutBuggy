#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "BuggySim.h"
#include "BuggyPawn.generated.h"

class ADriveMap;
class UBoxComponent;
class UCameraComponent;
class UCapsuleComponent;
class UEngineSound;
class UInputAction;
class UInputMappingContext;
class UPuffField;
class USkeletalMeshComponent;
class UStaticMeshComponent;
struct FInputActionValue;

/** The player's car: input, camera, tricks, recovery and looks. The driving itself is in BuggySim. */
UCLASS()
class ABuggyPawn : public APawn
{
	GENERATED_BODY()

public:
	ABuggyPawn();

	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void AsyncPhysicsTickActor(float Dt, float SimTime) override;
	virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
	virtual void PawnClientRestart() override;

	const FBuggyState& GetState() const { return State; }
	FVector CameraSpot() const;
	UEngineSound* GetSound() const { return Sound; }
	bool HasDriven() const { return bHasDriven; }
	bool UsingGamepad() const { return bGamepad; }

	/** Fired off a geyser or cannon. Speed in cm/s. */
	void LaunchFrom(const FVector& Speed, const FVector& From);
	/** Puts the car down upright, at rest or already moving. */
	void PlaceAt(const FVector& Where, const FVector& Heading, float Speed = 0.f, bool bCutCamera = true);
	/** Thrown with this speed in cm/s, without any show. */
	void Toss(const FVector& Speed);
	/** Slows the car by a share, down to a least speed in m/s. For running into things. */
	void Bump(float Keep, float Least);
	/** Back to the last good bit of ground. */
	void Recover(const TCHAR* Why = TEXT("asked"));
	void AddBoost(float Amount);

	// ---- For races
	/** Shoves the car by a change of speed in cm/s and, if asked, spins it out. */
	void Knock(const FVector& Push, float SpinSeconds = 0.f, float Side = 1.f);
	/** Decides where the car goes when it needs putting back. Return false to use the normal way. */
	TFunction<bool(const TCHAR* Why)> OnRecover;
	void SetOthers(const TArray<const AActor*>& Racers);
	/** Waiting for the start: the engine revs, the car stays. */
	bool bHold = false;
	const FBuggyInput& GetInput() const { return bAutoDrive ? AutoInput : Wanted; }
	UPuffField* GetPuffs() const { return Puffs; }
	/** Shakes the camera, 0 to 1. */
	void Jolt(float Power) { CamKick = FMath::Max(CamKick, Power); }

	/** Lets a test or a replay drive instead of the player. */
	bool bAutoDrive = false;
	FBuggyInput AutoInput;

	DECLARE_MULTICAST_DELEGATE_TwoParams(FOnBuggyLanded, const FBuggyLanding&, float /*Boost earned*/);
	FOnBuggyLanded OnLanded;
	int32 Recoveries = 0;
	/** Times the car freed itself with a small hop. */
	int32 TotalHops = 0;
	/** What the car last ran into and what last pushed the camera in, for the tests. */
	FString Touched, CamBlock;
	/** Where and why the car had to be put back, in map coordinates. */
	TArray<FString> Troubles;

private:
	UFUNCTION() void HitBody(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
	void Bind();
	void ReadInput(float Dt);
	void HandleLanding(const FBuggyLanding& L);
	void WatchForTrouble(float Dt);
	void MoveParts(float Dt);
	void MakeEffects(float Dt);
	void MoveCamera(float Dt);
	void MakeNoise(float Dt);
	void Burst(const FVector& At, EBuggyGround Ground, int32 Count, float Power);
	static FLinearColor GroundColor(EBuggyGround Ground);

	UPROPERTY() TObjectPtr<UBoxComponent> Hull;
	UPROPERTY() TObjectPtr<UCapsuleComponent> Roof;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Wheels[4];
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Calipers[4];
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Driver;
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	UPROPERTY() TObjectPtr<UPuffField> Puffs;
	UPROPERTY() TObjectPtr<UEngineSound> Sound;
	UPROPERTY() TObjectPtr<ADriveMap> Map;

	UPROPERTY() TObjectPtr<UInputMappingContext> Keys;
	UPROPERTY() TObjectPtr<UInputAction> GasAction;
	UPROPERTY() TObjectPtr<UInputAction> SteerAction;
	UPROPERTY() TObjectPtr<UInputAction> BoostAction;
	UPROPERTY() TObjectPtr<UInputAction> DriftAction;
	UPROPERTY() TObjectPtr<UInputAction> ResetAction;
	UPROPERTY() TObjectPtr<UInputAction> HelpAction;

	// Shared with the physics thread
	FCriticalSection Guard;
	FBuggySim Sim;
	FBuggyInput SharedInput;
	bool bReady = false;

	FBuggyState State;
	FBuggyInput Wanted;
	bool bHasDriven = false;
	bool bGamepad = false;

	struct FSafeSpot { FVector Where; FVector Heading; float Time; };
	TArray<FSafeSpot> Safe;
	float SafeTimer = 0.f, StuckTime = 0.f, LyingTime = 0.f, HardTime = 0.f, LastRecovery = -100.f, HopRest = 0.f;
	int32 Hops = 0;

	float WheelTurn[4] = {};
	float DustDebt = 0.f, FlameDebt = 0.f;
	bool bWasWet = false;

	FVector CamDir = FVector::ForwardVector;
	FVector CamFocus = FVector::ZeroVector;
	float CamAir = 0.f, CamSlope = 0.f, CamBack = 0.f, CamPull = 1.f, CamKick = 0.f, CamClock = 0.f, CamLift = 0.f;
	bool bCutCamera = true;
	TArray<const AActor*> RacersNearby;
};
