#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GarageDoors.h"
#include "TankActor.generated.h"

class ARoundGame;
struct FTowerView;

/** High Tide, the water tank: its four damage states, the water inside, its face, and the drive-thru garage. */
UCLASS()
class ATankActor : public AActor
{
	GENERATED_BODY()

public:
	ATankActor();
	virtual void BeginPlay() override;
	void Reset();
	/** 0 healthy, 1 worried, 2 crying, 3 burst. */
	void SetLook(int32 State);
	void SetGarageBusy(bool bBusy) { bWorking = bBusy; }
	void Animate(float Dt, ARoundGame& Round, const FTowerView* View = nullptr);
	/** Marks the 44 non-animated tank shell pieces Static so VSM keeps them cached instead of redrawing every frame. */
	static inline bool bStaticSplit = true;
	/** From 0 to 1: how afraid it is of who comes up the road. Its eyes jump and the water swashes. Only Tower Defense sets it. */
	float Scared = 0.f;
	void SyncMobility();

private:
	struct FPiece { FString Name, States; int32 Parent = INDEX_NONE; FVector Pivot = FVector::ZeroVector, Size = FVector::OneVector; FQuat Rest = FQuat::Identity; TObjectPtr<USceneComponent> Part; bool bMoves = false; };
	int32 Piece(const TCHAR* Ending) const;
	void Show();

	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
	TArray<FPiece> Pieces;
	int32 Look = 0;
	int32 Wave = INDEX_NONE, Column = INDEX_NONE, Goggles = INDEX_NONE, NeedleL = INDEX_NONE, NeedleR = INDEX_NONE, Blink = INDEX_NONE;
	int32 Doors[4] = { INDEX_NONE, INDEX_NONE, INDEX_NONE, INDEX_NONE }, Brushes[2] = { INDEX_NONE, INDEX_NONE };
	TArray<int32> Eyes, Arms;
	bool bWorking = false, bVisualsInit = false, bWasBusy = false, bWasBlinking = false, bTankCulled = false;
	float Level = 1.f, Face = 0.f, Wobble = 0.f, Busy = 0.f, NextBlink = 3.f;
	float LastColScaleZ = -1.f, LastDial = 1e9f;
	FGarageDoors Gates;
	float LastDoor[2] = { -1.f, -1.f };
	double Clock = 0.0, SeenHit = -100;
};
