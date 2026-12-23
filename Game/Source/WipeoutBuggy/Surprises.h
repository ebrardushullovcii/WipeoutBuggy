#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RunawayChest.h"
#include "TankHats.h"
#include "Surprises.generated.h"

class ARoundGame;
class FJsonObject;
struct FChest;

/**
 * Surprises in a round: the treasure chest that runs away, and the hats the water tank wears. docs/more-surprises.md is the plan, docs/surprises-code.md says where the game calls all this.
 * Every number is in data/surprises.csv. A model that isn't imported yet keeps its surprise away, and nothing else changes.
 */
UCLASS()
class ASurprises : public AActor
{
	GENERATED_BODY()

public:
	ASurprises();
	static ASurprises* Of(const ARoundGame* Game);
	void Setup(ARoundGame* InRound) { Round = InRound; }
	/** Called by the round, so pausing stops it. */
	void Advance(float Dt);
	/** Shows everything, also while paused. */
	void Draw(FPropArt& Art);

	// ---- small questions from the rest of the game, all in one place. None of them minds a round without surprises
	/** For ALootField::Advance, before it looks which chest the car touches. */
	static void Watch(const ARoundGame* Game, TArray<FChest>& Boxes);
	/** For the end of ALootField::Close. */
	static void PickDone(const ARoundGame* Game);
	/** What the sign over the cards says, or nothing for the usual one. */
	static const TCHAR* Header(const ARoundGame& Game);
	/** Where an arrow should point. False without one. */
	static bool Arrow(const ARoundGame* Game, FVector& At);
	/** For the saved round. */
	static TSharedRef<FJsonObject> Picture(const ARoundGame& Game);
	static void Load(const ARoundGame& Game, const TSharedPtr<FJsonObject>& From);

	/** A number from data/surprises.csv, or what the F1 menu made of it. */
	static float Num(FName Name);
	static void SetNum(FName Name, float To);

	FRunawayChest Chest;
	FTankHats Hats;

private:
	void NewRound();

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	FRandomStream Dice;
	int32 Serial = -1;
	static inline TMap<FName, float> Changed;
};
