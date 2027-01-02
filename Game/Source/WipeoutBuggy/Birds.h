#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Birds.generated.h"

class APawn;
class ASea;
class UInstancedStaticMeshComponent;

/**
 * The seagulls of a map. They circle over the coast in loose groups, glide down to roofs, posts, beaches and the water,
 * sit and look around, and burst into the air when a car comes close. They find their own places to sit when a level starts.
 * Two draw calls for all of them; the material moves wings and heads.
 */
UCLASS()
class ABirds : public AActor
{
	GENERATED_BODY()

public:
	ABirds();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	/** A loud noise or a fast car: everyone sitting within this many cm takes off. */
	void Scare(const FVector& From, float Reach);
	int32 CountSitting() const;
	/** More or fewer gulls while playing. */
	void SetCount(int32 Many);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Birds") TObjectPtr<UInstancedStaticMeshComponent> Flying;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Birds") TObjectPtr<UInstancedStaticMeshComponent> Sitting;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Birds") int32 Count = 64;
	/** How early they take off from a car. 0 is fearless, 2 twice as shy. For the F1 test menu too. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Birds") float Shy = 1.f;

private:
	enum class EMood : uint8 { Circle, Land, Sit, Burst };
	struct FPerch { FVector At; int32 Group = 0; bool bWater = false; int32 By = -1; bool bSways = false; };
	struct FFlock { FVector Middle; float Radius = 2000.f, Turn = 1.f; double Clock = 0.0; TArray<int32> Perches; };
	struct FBird
	{
		EMood Mood = EMood::Circle;
		int32 Flock = 0, Perch = -1;
		FVector Pos = FVector::ZeroVector, Vel = FVector(800, 0, 0);
		float Yaw = 0.f, Bank = 0.f, Pitch = 0.f, Clock = 0.f, Wait = 5.f, Angle = 0.f, Ring = 1.f, High = 0.f;
		/** Wings: how far they beat, and where in the beat they are. */
		float Beat = 0.f, Phase = 0.f, Pace = 1.f, Size = 1.f, LookAt = 0.f, Nod = 0.f;
	};

	void FindPerches();
	/** Whether somebody could sit there now. Places on the water and on ships only count while it stands as it did at the start. */
	bool Dry(const FPerch& P) const;
	float Began = 0.f;
	struct FGroupState { int32 Shown = 0, Peak = 0; float Quiet = 0.f; double LastUsed = -1.e9; };
	void Fly(FBird& B, const FVector& Want, float Speed, float Agile, float Dt);
	void Leave(FBird& B, const FVector& From);
	static void SyncGroup(UInstancedStaticMeshComponent* Comp, TArray<FTransform>& Transforms, const TArray<float>& CustomData, FGroupState& State, int32 MaxBirds, float Dt);

	TArray<FPerch> Perches;
	TArray<FFlock> Flocks;
	TArray<FBird> Birds;
	TArray<FTransform> UpBuf, DownBuf;
	TArray<float> FlyDataBuf, SitDataBuf;
	TArray<TWeakObjectPtr<APawn>> CachedPawns;
	TWeakObjectPtr<APawn> TickPrereqPawn;
	double PawnRefreshAt = -10.0;
	FGroupState FlyState, SitState;
	UPROPERTY() TObjectPtr<ASea> Sea;
	double Time = 0.0;
	float PhoneDt = 0.f;
	FRandomStream Dice;
};
