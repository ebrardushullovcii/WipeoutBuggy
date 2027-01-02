#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

class ARoundGame;
class FJsonObject;

/**
 * The little ones of Dustin the XP vacuum. Where he comes twice a round and empties the whole map, they are what a player finds all the time: one stands somewhere
 * beside a road, late in a round two far apart. Drive over it, and every star within a wide circle flies to the car. It never brings back what has already faded.
 * One that has nothing around it stays and waits. Their numbers start with Little in data/surprises.csv.
 */
class FLittleDustins
{
public:
	struct FOne { FVector At = FVector::ZeroVector; double GroundZ = 0.; float Left = 0.f, Age = 0.f, Yaw = 0.f, Gone = -1.f; FPropMemo Memo; };

	void Reset(FRandomStream& Luck);
	/** On the round's clock, so a pause stops them. */
	void Advance(ARoundGame& Game, float Dt);
	/** Every frame, also while paused. */
	void Draw(ARoundGame& Game, FPropArt& Art);
	/** Those that can be driven over right now. */
	void Each(TFunctionRef<void(const FOne&)> Do) const { for (const FOne& O : All) if (O.Gone < 0.f && O.Age >= FallSeconds) Do(O); }
	/** How many stars lie in reach of it. */
	static int32 Around(const ARoundGame& Game, const FVector& At);
	void Save(FJsonObject& Into) const;
	void Load(const FJsonObject& From);

	// ---- for the F1 menu
	static inline bool bOn = true;
	void PutAhead(ARoundGame& Game);
	void PutSomewhere(ARoundGame& Game) { Come(Game); }
	void TakeAway() { All.Reset(); }
	FString Told(const ARoundGame& Game) const;

	/** Of this round: how many came, how many were driven over, and the stars and XP they pulled in. */
	int32 Came = 0, Taken = 0, Stars = 0;
	float Pulled = 0.f;

private:
	static constexpr float FallSeconds = .6f, SuckSeconds = 1.3f, LeaveSeconds = .5f;
	void Plan(const ARoundGame& Game);
	bool Come(ARoundGame& Game);
	void Suck(ARoundGame& Game, FOne& One);

	TArray<FOne> All;
	/** Seconds until each of those that still come in this wave. */
	TArray<float> Due;
	/** Where the last ones stood, so the next one stands somewhere else. */
	TArray<FVector2f> Lately;
	float Credit = 0.f;
	int32 Rolled = 0;
	FRandomStream Dice;
};
