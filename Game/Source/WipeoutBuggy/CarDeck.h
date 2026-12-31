#pragma once

#include "CoreMinimal.h"
#include "MapActors.h"
#include "SceneShade.h"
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
	/** The soft shadows under everything here, around the driver. */
	void DrawSpots(const ARaceDirector& Race);
	void Show();
	static bool bEvacuation, bSlide, bFurniture;

private:
	int32 LastRace = -1;
	struct FStands { FTransform At; FVector2D Half; };
	TArray<FStands> Still;
	/** For each car that slides: its middle and lowest point in its own space, and half its size. */
	TArray<FStands> Moving;
	FSceneShade Spots;
	bool bSpots = false;
	void Park();
};
