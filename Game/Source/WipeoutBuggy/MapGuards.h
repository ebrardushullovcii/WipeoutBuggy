#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "MapGuards.generated.h"

class UShapeComponent;

/**
 * Smooth, invisible walls at the places on a map or a race course where cars got caught or got out, such as a wall that comes out of the ground at an entrance. Only cars feel them, as at the tank, see TankGuards.h. They come from data/map_guards.csv, so no level has to be imported
 * again. sim/drive reads the same table and shows whether a wall helps: many don't, above all round posts and walls that lean.
 */
UCLASS()
class AMapGuards : public AActor
{
	GENERATED_BODY()

public:
	AMapGuards();
	virtual void BeginPlay() override;

	// ---- for the F1 menu
	static inline bool bOn = true, bShown = false;
	/** After one of these has changed. */
	static void Refresh(UWorld* World);

private:
	void Apply();
	/** From A to B on the side of the car, seen from above. The wall is on the right of this way. All in metres, X east and Y north as in the table. */
	void AddWall(const FVector2D& A, const FVector2D& B, double Depth, double Ground, double Top);
	void AddPost(const FVector2D& At, double Radius, double Ground, double Top);
	void Add(UShapeComponent* Wall, const FVector& At, const FQuat& Turn);
	UPROPERTY() TArray<TObjectPtr<UShapeComponent>> Walls;
};

/** Puts them into any level that has lines in the table. */
UCLASS()
class UMapGuardStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
