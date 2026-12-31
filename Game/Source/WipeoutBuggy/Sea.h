#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Math/Float16Color.h"
#include "Tasks/Task.h"
#include "Sea.generated.h"

class UMaterialInstanceDynamic;
class UPuffField;
class UStaticMeshComponent;
class UTexture2D;

/** Where water falls, so there can be mist and churned foam below it. */
USTRUCT(BlueprintType)
struct FSeaFall
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") FVector Foot = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") FVector Across = FVector::RightVector;
	/** The way the water leaves, away from the cliff. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") FVector Face = FVector::ForwardVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") float Width = 900.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") float Height = 1500.f;
};

/**
 * All the sea around a map. When a level starts it feels out the ground once, so it knows the shoreline, how the rivers run
 * and where waves should break, whatever the map looks like. Around the camera it also keeps a small ripple simulation for wakes.
 * The colors and the foam are in Tools/shaders.
 */
UCLASS()
class ASea : public AActor
{
	GENERATED_BODY()

public:
	ASea();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	static ASea* Get(const UWorld* World);

	/** Something moves through the water: wheels, boards, falling things. Speed in cm/s. */
	void Disturb(const FVector& At, const FVector& Velocity, float Radius = 60.f, float Power = 1.f, float Sixtieths = 1.f);
	/** Throws up water. */
	void Splash(const FVector& At, const FVector& Along, float Power, int32 Count);
	/** Spray for one frame of driving. */
	void Spray(const FVector& At, const FVector& Velocity, float Amount, float Dt);

	// ---- For the F1 test menu. 1 is how the map was made.
	/** How high the waves are. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") float Waves = 1.f;
	/** How clear the water is: 2 lets you see twice as deep. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") float Clear = 1.f;
	/** How far the foam reaches where a flood ends on a slope, compared with how it was made. 0 draws a thin white line, as on the beach. */
	static inline float Softness = 1.f;
	/** A flood on dry land instead of a sea with a beach. Set it before the level starts. */
	bool bFlood = false;
	/** Call after changing Waves, Clear or Softness, or after turning the sun. */
	void Refresh();

	/** Height of the ground in cm above the water, below zero under water. */
	float GroundAt(const FVector& Where) const;
	/** The water rises or falls to this height, in cm. The shoreline follows a moment later. Far below everything means there is no water at all. */
	void SetLevel(float Z);
	/** How far below the first level it feels for the ground. Set it before the level starts, if the water will ever fall that far. */
	float Deepest = 900.f;

	/** Metres to the shoreline, negative on land. */
	float ShoreAt(const FVector& Where) const;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") TObjectPtr<UStaticMeshComponent> Sheet;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") FVector AreaMin = FVector(-30000, -30000, 0);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") FVector AreaMax = FVector(30000, 30000, 0);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Sea") TArray<FSeaFall> Falls;

private:
	void FeelGround();
	void FindShore(const TArray<float>& High, TArray<float>& Out) const;
	void ShowShore();
	void FindFlow(TArray<FVector2f>& Flow) const;
	void MoveWindow(const FVector& Eye);
	void Step();
	void Show();
	int32 Cell(const FVector& Where) const;

	UPROPERTY() TObjectPtr<UPuffField> Drops;
	UPROPERTY() TObjectPtr<UPuffField> Mist;
	UPROPERTY() TObjectPtr<UTexture2D> FloorMap;
	UPROPERTY() TObjectPtr<UTexture2D> RippleMap;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Look;

	// The map of the ground
	int32 W = 0, H = 0;
	float Grain = 125.f; // cm per cell
	TArray<float> Ground, Shore; // ground above the level where it was felt
	TArray<FVector2f> Currents;
	float FeltAt = 0.f, ShoreFor = 0.f;
	double NextShore = 0;
	/** The shoreline of a new level, found on a worker thread while the game goes on. */
	struct FNewShore { TArray<float> Far; FFloat16Color* Picture = nullptr; float Level = 0.f; };
	TSharedPtr<FNewShore> Finding;
	UE::Tasks::TTask<void> FindWork;

	// Ripples around the camera
	static constexpr int32 Side = 192;
	static constexpr float Fine = 33.f; // cm per cell
	struct FPoke { FVector2f At; float Radius, Push, Foam; };
	TArray<float> Now, Before, Foam, NextBuf, SoftBuf;
	TArray<FPoke> Pokes, Doing;
	FVector2f Middle = FVector2f::ZeroVector; // of the water that can have ripples, just ahead of the camera
	bool bStepped = false;
	FIntPoint Corner = FIntPoint(MAX_int32, 0);
	UE::Tasks::TTask<void> Work;
	float Debt = 0.f, Quiet = 100.f, MistDebt = 0.f, DropDebt = 0.f, SprayDebt = 0.f;
	FVector2D LastSheetXY = FVector2D(1e12, 1e12);
	float FallsSleepUntil = -10.f;
};
