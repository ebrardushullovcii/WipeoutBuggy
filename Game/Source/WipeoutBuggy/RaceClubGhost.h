#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "RaceClubGhost.generated.h"

class ARaceDirector;

/**
 * Your best time trial drives along with you, under a bedsheet. Only in time trials: every tenth of a second it writes down where the car is, and a finish that is a record keeps that.
 * One ghost for each course and each length of it, in a file of its own next to the save. Nobody bumps into it.
 */
UCLASS()
class ARaceClubGhost : public AActor
{
	GENERATED_BODY()

public:
	ARaceClubGhost();
	static void Begin(ARaceDirector* Race);
	static ARaceClubGhost* Get(const UWorld* World);
	virtual void Tick(float Dt) override;
	bool HasGhost() const { return Old.Num() > 1; }
	/** How many seconds the player is ahead of the ghost right now. Below 0 is behind. False without a ghost. */
	bool Lead(float& Seconds) const;

	/** Where the car was: in cm on the map, its turn in degrees, and how far along the road. */
	struct FMoment { FVector At = FVector::ZeroVector; FRotator Turn = FRotator::ZeroRotator; float S = 0.f; };
	static constexpr float Every = .1f;
	static FString Pack(const TArray<FMoment>& From);
	static bool Unpack(const FString& Text, TArray<FMoment>& Into);

private:
	void Load();
	void Keep();
	void Draw(float Dt);

	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	FPropArt Art;
	FPropMemo Memo;
	TArray<FMoment> Old, Mine;
	FName OldCar, Sheet;
	int32 Run = -1;
	float Clock = 0.f;
	bool bKept = false;
};
