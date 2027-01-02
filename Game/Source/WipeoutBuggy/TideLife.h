#pragma once

// What moves around an island of Tower Defense by itself: boats, planes, a saucer, and gulls over the land. None of it touches the game.
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TideLife.generated.h"

class ATideLand;
class UInstancedStaticMeshComponent;
class UStaticMesh;

UCLASS()
class ATideLife : public AActor
{
	GENERATED_BODY()

public:
	ATideLife();
	virtual void Tick(float Dt) override;
	/** Everybody of this island, from the table in TideLooks.cpp. Room asks whether a boat fits at a place on the board. */
	void Settle(const ATideLand& Land, TFunctionRef<bool(FVector2D)> Room, TFunctionRef<UStaticMesh*(const FString&)> Model);
	void Leave();

	/** For the F1 test menu, 1 is how it was made. */
	static inline float Boats = 1.f, Gulls = 1.f, Pace = 1.f, Horizon = 1.f;
	static void Again();

private:
	struct FOne { int32 Kind = 0, Index = 0; float At = 0.f, Speed = 0.f, Luck = 0.f; FVector2D Middle, Reach; float Away = 0.f, High = 0.f, Size = 1.f, Turn = 0.f, Bob = 0.f; bool bBoat = false, bGull = false; int32 Foam = -1; };
	/** Where its models come from while everybody moves in: the land, which also cuts stones. */
	const TFunctionRef<UStaticMesh*(const FString&)>* Shape = nullptr;
	UInstancedStaticMeshComponent* Kind(const FString& Path, int32 Floats);
	/** How far out boats go in each direction from the middle of the board, in board units. */
	TArray<float> Lane;
	float Out(float Angle) const;
	FVector2D Lap(const FOne& O, float Angle) const;
	void Move(float Dt);

	/** Clouds and far islands, which turn very slowly around everything (clouds) or stay where they are. */
	void Horizons(int32 Map, TFunctionRef<UStaticMesh*(const FString&)> Model);
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Sky;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Coast;
	TArray<FOne> All;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Kinds;
	TMap<FString, int32> Known;
	double Clock = 0.;
};
