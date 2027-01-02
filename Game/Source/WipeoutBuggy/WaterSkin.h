#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "WaterSkin.generated.h"

class ABuggyPawn;
class ADriveMap;
class ASea;
class UBoxComponent;

/**
 * Fast cars surf on water. An invisible floor that only wheels can feel lies as high as the deck of the car's board. It is there while the car is fast enough,
 * and gone when it gets slow. The driving model gets told that the water stands a little higher than that, so the deck counts as water: slippery, and never a safe spot.
 */
UCLASS()
class AWaterSkin : public AActor
{
	GENERATED_BODY()

public:
	AWaterSkin();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override { Raised = 0.f; Super::EndPlay(Reason); }
	virtual void Tick(float Dt) override;

	/** 0 never, 1 only while the lake floods back, 2 everywhere. */
	static inline int32 Mode = 2;
	/** In m/s: it carries from the first speed on, and lets go below the second. */
	static inline float From = 9.f, Until = 7.f;
	static inline bool bBoards = true;

	static AWaterSkin* Get(const UWorld* World);
	/** The lake is back. Now it carries every car, however slow, and lifts it from the ground. */
	void Flood(bool bNow) { bFlood = bNow; }
	bool IsUp() const { return bUp; }
	/** Makes the board and the foam of the player's car now, hidden, so that the first drive onto the water doesn't have to. Their files should be there already. */
	void Ready();
	/** The height of the water for the driving model, in cm. */
	static float LevelFor(const ADriveMap& Map);

private:
	void Draw(float Dt, float Level, float Deck);
	static inline float Raised = 0.f;

	UPROPERTY() TObjectPtr<UBoxComponent> Floor;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	UPROPERTY() TObjectPtr<ADriveMap> Map;
	UPROPERTY() TObjectPtr<ASea> Sea;
	FPropArt Art;
	bool bUp = false, bFlood = false, bArt = false, bSurfs = false;
	/** Where the floor is now. It rises under a car that stands on the ground. */
	float Top = 0.f, Since = 100.f;
	FName CachedCarName, CachedBoardPiece, CachedWakePiece;
	FPropMemo Board, Wake;
};
