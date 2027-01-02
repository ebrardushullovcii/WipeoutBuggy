#pragma once

// What moves around an island of Tower Defense by itself: boats, planes, a saucer, and gulls over the land. None of it touches the game.
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TideLife.generated.h"

class ATideLand;
class UInstancedStaticMeshComponent;

UCLASS()
class ATideLife : public AActor
{
	GENERATED_BODY()

public:
	ATideLife();
	virtual void Tick(float Dt) override;
	/** Everybody of this island, from the table in TideLooks.cpp. Room asks whether a boat fits at a place on the board. */
	void Settle(const ATideLand& Land, TFunctionRef<bool(FVector2D)> Room);
	void Leave();

	/** For the F1 test menu, 1 is how it was made. */
	static inline float Boats = 1.f, Gulls = 1.f, Pace = 1.f;
	static void Again();

private:
	struct FOne { int32 Kind = 0, Index = 0; float At = 0.f, Speed = 0.f, Luck = 0.f; FVector2D Middle, Reach; float Away = 0.f, High = 0.f, Size = 1.f, Turn = 0.f, Bob = 0.f; bool bBoat = false, bGull = false; int32 Foam = -1; };
	UInstancedStaticMeshComponent* Kind(const FString& Path, int32 Floats);
	/** How far out boats go in each direction from the middle of the board, in board units. */
	TArray<float> Lane;
	float Out(float Angle) const;
	FVector2D Lap(const FOne& O, float Angle) const;
	void Move(float Dt);

	TArray<FOne> All;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Kinds;
	TMap<FString, int32> Known;
	double Clock = 0.;
};
