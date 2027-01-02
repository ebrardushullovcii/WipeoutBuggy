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

	/** Name of the map this world shows, as in data/maps.csv. Coast if the level doesn't say. */
	static FName NameOf(const UWorld* World);
	static bool IsDesert(const UWorld* World);
	/** Height of the water, far below everything where there is none. */
	static double WaterAt(const UWorld* World);
	/** Whether this map's level is in the game yet. */
	static bool Exists(FName Map);
	/** Opens another map. bPlay means the new level should start the round right away, without the title. False if it isn't there or already open. */
	static bool Travel(const UWorld* World, FName Map, bool bPlay = false);
	/** Asked once by the menus when a level opens: did somebody travel here to play right away? */
	static bool CameToPlay() { const bool b = bComeToPlay; bComeToPlay = false; return b; }

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") FName MapName = "Coast";
	/** Has the desert's ground, so the F1 menu shows its page. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") bool bDesert = false;

	/** Leaving this box, or sinking below the depth limit, brings the car back. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") FVector PlayMin = FVector(-10200, -10200, -1000);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") FVector PlayMax = FVector(10200, 10200, 12000);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") float WaterLevel = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") float MaxWaterDepth = 110.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") FTransform Start;
	/** Good places to put the car back, spread over the map. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Map") TArray<FTransform> Recovery;

private:
	static inline bool bComeToPlay = false;
};

/** Throws the car into the air along a set launch, like the blowhole under the falls. */
UCLASS()
class AGeyser : public AActor
{
	GENERATED_BODY()

public:
	AGeyser();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	/** Outgoing speed in cm/s. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geyser") FVector Launch = FVector(730, 0, 1720);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geyser") float Radius = 235.f;
	/** A cannon instead of a geyser: it lands the car on this spot after so many seconds, however heavy the car falls. 0 seconds means a geyser. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geyser") FVector Target = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geyser") float Seconds = 0.f;
	/** Where its smoke comes from. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geyser") FVector Muzzle = FVector::ZeroVector;
	/** The speed that takes this car to the target. */
	FVector LaunchFor(const ABuggyPawn* Car) const;

private:
	float Cooldown = 0.f;
	float Burst = 0.f, Debt = 0.f, SleepAccum = 0.f;
	UPROPERTY() TObjectPtr<class ASea> Sea;
	UPROPERTY() TObjectPtr<class UPuffField> Smoke;
	void Puff(int32 Count, float Power);
};

/** Holds the map's repeated plants, rocks and props as instances, so thousands cost a handful of draw calls. */
UCLASS()
class AArtInstances : public AActor
{
	GENERATED_BODY()

public:
	AArtInstances();
	/** Leaves out the painted chests that only show where loot can land in the map's file. The real ones land on the same spots. */
	virtual void PostInitializeComponents() override;

	UFUNCTION(BlueprintCallable, Category = "Art")
	void AddBatch(UStaticMesh* Mesh, const TArray<FTransform>& Where, FName Collision, float CullDistance, bool bShadow);

	/** How strong the breeze in the plants is. 1 is what the map asks for. For the F1 test menu. */
	void SetWind(float Strength);
	/** What it was set to last, for plants that come new. */
	float Wind = 1.f;

	/** Reapplies or resets runtime small/medium scenery cull distances across the world. For the F1 test menu. */
	void ApplyCull();
	/** FPlantDraw has put the same plants into another component. What's remembered about the old one belongs to the new one now. */
	void Swapped(const class UInstancedStaticMeshComponent* Old, class UInstancedStaticMeshComponent* New);
	static void ApplySceneryCull(UWorld* World);

	/** For the import: gives a mesh these convex pieces as its only collision. Points of all pieces in a row, Counts says how many each has. */
	UFUNCTION(BlueprintCallable, Category = "Art")
	static void SetHulls(UStaticMesh* Mesh, const TArray<FVector>& Points, const TArray<int32>& Counts);

private:
	struct FOrigCull
	{
		TWeakObjectPtr<class UInstancedStaticMeshComponent> Comp;
		int32 Start = 0;
		int32 End = 0;
		bool bCastShadow = false;
		float MaxScale = 1.f;
	};
	TArray<FOrigCull> OrigCulls;
};
