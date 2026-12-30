#pragma once

#include "CoreMinimal.h"
#include "MapActors.h"
#include "CarDeck.generated.h"

class AStaticMeshActor;
class ARaceDirector;

/** One parked car, with the pitch and bank at every metre down its sloping bay. */
USTRUCT(BlueprintType)
struct FParkingBay
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TObjectPtr<AStaticMeshActor> Car = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FTransform> Path;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float Station = 0.f;

	float Travel = 0.f;
	float Speed = 0.f;
};

/** The long car deck on Abandon Ship. Both sets of scenery are purely decorative. */
UCLASS()
class ACarDeck : public AArtInstances
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TObjectPtr<AArtInstances> OldParking;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FParkingBay> Bays;

	virtual void BeginPlay() override;
	void Roll(const ARaceDirector& Race, float Dt, float Lean);
	void Show();
	static bool bEvacuation, bSlide, bFurniture;

private:
	int32 LastRace = -1;
	void Park();
};
