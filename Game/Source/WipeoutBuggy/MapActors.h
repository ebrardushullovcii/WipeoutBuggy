#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MapActors.generated.h"

class UStaticMesh;
class ABuggyPawn;

/** Facts about a map that the game needs. Tools/build_map.py places one and fills it in. */
UCLASS()
class ADriveMap : public AActor
{
	GENERATED_BODY()

public:
	ADriveMap();

	/** Leaving this box, or sinking below the depth limit, brings the car back. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") FVector PlayMin = FVector(-10200, -10200, -1000);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") FVector PlayMax = FVector(10200, 10200, 12000);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") float WaterLevel = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") float MaxWaterDepth = 110.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") FTransform Start;
	/** Good places to put the car back, spread over the map. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") TArray<FTransform> Recovery;
};

/** Throws the car into the air along a set launch, like the blowhole under the falls. */
UCLASS()
class AGeyser : public AActor
{
	GENERATED_BODY()

public:
	AGeyser();
	virtual void Tick(float Dt) override;

	/** Outgoing speed in cm/s. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geyser") FVector Launch = FVector(730, 0, 1720);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geyser") float Radius = 235.f;

private:
	float Cooldown = 0.f;
	float Burst = 0.f, Debt = 0.f;
	UPROPERTY() TObjectPtr<class ASea> Sea;
};

/** Holds the map's repeated plants, rocks and props as instances, so thousands cost a handful of draw calls. */
UCLASS()
class AArtInstances : public AActor
{
	GENERATED_BODY()

public:
	AArtInstances();

	UFUNCTION(BlueprintCallable, Category = "Art")
	void AddBatch(UStaticMesh* Mesh, const TArray<FTransform>& Where, FName Collision, float CullDistance, bool bShadow);

	/** How strong the breeze in the plants is. 1 is what the map asks for. For the F1 test menu. */
	void SetWind(float Strength);

	/** For the import: gives a mesh these convex pieces as its only collision. Points of all pieces in a row, Counts says how many each has. */
	UFUNCTION(BlueprintCallable, Category = "Art")
	static void SetHulls(UStaticMesh* Mesh, const TArray<FVector>& Points, const TArray<int32>& Counts);
};
