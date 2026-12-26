#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TrapTest.generated.h"

class ABuggyPawn;
class ADriveMap;
class ARaceDirector;
class ARaceTrack;

/** -TrapTest=<tag> runs one level. Tools/trap_test.py queues the levels and the offscreen photographs. */
UCLASS()
class ATrapTest : public AActor
{
	GENERATED_BODY()

public:
	ATrapTest();
	virtual void Tick(float Dt) override;

private:
	struct FSite
	{
		FVector Floor, Heading;
	};
	struct FAttempt
	{
		ABuggyPawn* Car = nullptr;
		int32 Site = -1, Angle = 0, Resets = 0;
		float Time = 0.f, Approach = 0.f;
		FVector Anchor = FVector::ZeroVector, Stuck = FVector::ZeroVector;
		FRotator Pose = FRotator::ZeroRotator;
		TArray<FString> Contacts;
		bool bLeft = false, bResetting = false;
		uint32 Steps = 0;
		float ResetDistance[2] = {};
	};

	UPROPERTY() TObjectPtr<ADriveMap> Field;
	UPROPERTY() TObjectPtr<ARaceTrack> Track;
	UPROPERTY() TObjectPtr<ARaceDirector> Director;
	UPROPERTY() TArray<TObjectPtr<ABuggyPawn>> Cars;
	UPROPERTY() TArray<TObjectPtr<UPrimitiveComponent>> Walls;
	TArray<FSite> Sites;
	TSet<FIntVector> Seen;
	TArray<FAttempt> Trials;
	TArray<const AActor*> Ignore;
	FString Folder, Level, Rows;
	int32 Next = 0, Completed = 0, Skipped = 0, Lost = 0, Traps = 0;
	bool bStarted = false, bPhotos = false;
	TArray<FString> Pictures;
	int32 Picture = 0, Frames = 0;

	bool Prepare();
	void Survey();
	void Sample(const FVector& Point, const FVector& Direction, bool bLookAround);
	bool Clear(const FVector& At, const FQuat& Turn, const ABuggyPawn& Car) const;
	void Start(FAttempt& Trial);
	void Drive(FAttempt& Trial, float Dt);
	void ResetCar(FAttempt& Trial);
	void Record(FAttempt& Trial, const TCHAR* Result);
	void Finish(bool bValid);
	void Photograph();
	UFUNCTION() void Contact(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
};
