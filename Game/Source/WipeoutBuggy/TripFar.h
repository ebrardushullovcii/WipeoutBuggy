#pragma once

#include "Async/Future.h"
#include "EndlessLand.h"

class AActor;
class UMaterialInterface;
class UProceduralMeshComponent;

/**
 * The land beyond the last tile: the same hills and colours in big triangles, out to where the haze is thick. What stands there stands on something, and you see the next land long before you reach it.
 * One mesh around the car, made by a worker and laid down again whenever the car reaches another tile. Nothing drives on it.
 */
class FTripFar
{
public:
	explicit FTripFar(AActor& InOwner) : Owner(InOwner) {}
	/** Around the tile with this middle, in cm. It leaves out a square of Hole tiles to each side, where the real land lies. */
	void Follow(TSharedPtr<const FEndlessLand> Land, const FVector2D& Middle, int32 Hole, UMaterialInterface* Paint);
	/** The land changed, so the old one goes at once. */
	void Drop();

	struct FSheet
	{
		FVector2D Middle = FVector2D::ZeroVector;
		TArray<FVector> Points, Normals;
		TArray<FColor> Paint;
		TArray<FVector2D> Look[4];
		TArray<int32> Triangles;
	};
	static FSheet Make(const FEndlessLand& Land, const FVector2D& Middle, int32 Hole);

private:
	AActor& Owner;
	TWeakObjectPtr<UProceduralMeshComponent> Mesh;
	TFuture<FSheet> Job;
	FVector2D Wanted = FVector2D(1e12, 1e12), Shown = Wanted, Making = Wanted;
};
