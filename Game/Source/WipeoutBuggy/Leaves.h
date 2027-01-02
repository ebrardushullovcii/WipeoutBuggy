#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Leaves.generated.h"

class APawn;
class UPuffField;

/** Leaves and petals that fly up when a car drives through plants, and rain down when it bumps into a tree. */
UCLASS()
class ALeaves : public AActor
{
	GENERATED_BODY()

public:
	ALeaves();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	void Burst(const FVector& At, const FVector& Along, int32 Count, bool bPetals, float Spread);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Leaves") TObjectPtr<UPuffField> Green;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Leaves") TObjectPtr<UPuffField> Petals;

private:
	struct FSpot { FVector At; float Reach = 100.f; uint8 Leaves = 4; bool bPetals = false, bTree = false; double Rest = 0.0; };
	static constexpr float Cell = 500.f;
	TMap<FIntPoint, TArray<FSpot>> Spots;
	TMap<TWeakObjectPtr<const AActor>, FVector> LastSpeed;
	TArray<TWeakObjectPtr<APawn>> CachedPawns;
	double PawnRefreshAt = -10.0;
	float SleepAccum = 0.f;
};
