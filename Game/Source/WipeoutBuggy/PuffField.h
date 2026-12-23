#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "PuffField.generated.h"

struct FPuff
{
	FVector Pos = FVector::ZeroVector;
	FVector Vel = FVector::ZeroVector;
	FRotator Rot = FRotator::ZeroRotator;
	FLinearColor Color = FLinearColor::White;
	float Size = 20.f; // cm across
	float Grow = 1.f;  // size at the end of its life, relative to the start
	float Life = 1.f;
	float Gravity = 0.f;
	float Drag = 1.f;
	float Glow = 0.f;
	float Age = 0.f;
};

/** Chunky dust, splash and flame bits in the same faceted style as the map's painted spray. One draw call. */
UCLASS()
class UPuffField : public UInstancedStaticMeshComponent
{
	GENERATED_BODY()

public:
	UPuffField();
	void Add(const FPuff& Puff);
	void Advance(float Dt);

private:
	TArray<FPuff> Puffs;
	int32 Next = 0;
};
