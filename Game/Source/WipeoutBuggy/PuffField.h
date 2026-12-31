#pragma once

#include "CoreMinimal.h"
#include "SolidPaint.h"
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
	float Solid = 1.f; // below 1 it is see-through
	float Age = 0.f;
	/** Tumbling, in degrees a second. */
	FRotator Turn = FRotator::ZeroRotator;
};

/** Chunky dust, splash and flame bits in the same faceted style as the map's painted spray. One draw call. */
UCLASS()
class UPuffField : public UInstancedStaticMeshComponent
{
	GENERATED_BODY()

public:
	/** F1 "What costs speed": 0 = draw all puffs, 1 = skip invisible near_fade (<250 cm) & alpha <0.08, 2 = skip alpha <0.16 & close veil. */
	static inline int32 FadeCutMode = 0;
	/** Everything splashes this many times as big. Only Tower Defense changes it, because its camera is hundreds of metres away. */
	static inline float Bigger = 1.f;
	UPuffField();
	virtual bool SetStaticMesh(UStaticMesh* Mesh) override;
	void Prewarm();
	void Add(const FPuff& Puff);
	/** Moves them. Can run several times a frame, the picture is sent once at the end of it. */
	void Advance(float Dt);
	virtual void TickComponent(float Dt, ELevelTick Kind, FActorComponentTickFunction* Me) override;
	virtual FBoxSphereBounds CalcBounds(const FTransform& InBoundTransform) const override;
#if WITH_EDITOR
	virtual bool Modify(bool bAlwaysMarkDirty = true) override;
#endif

private:
	FSolidPaint PaintChoice;
	TArray<FPuff> Puffs;
	/** Kept from frame to frame, so filling them takes no new memory. */
	TArray<FTransform> Where;
	TArray<float> Looks;
	FBoxSphereBounds PuffBounds = FBoxSphereBounds(FVector(0.0, 0.0, -100000.0), FVector::ZeroVector, 0.0f);
	int32 Next = 0, Shown = 0;
	/** When it last showed a puff, in the app's seconds. It hides after FInstancePool::IdleSeconds without one. */
	double LastUsed = -1.e9;
	bool bMoved = false;
	bool bUsePuffBounds = false;
};
