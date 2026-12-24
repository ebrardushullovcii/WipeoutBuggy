#pragma once

#include "CoreMinimal.h"

class ABuggyPawn;
class ARoundGame;

/**
 * Things that must always be true in a round, whoever plays. Ask once a second. Each broken rule comes back once per round, in words.
 * To add one, write it into Check() in RoundRules.cpp.
 */
class FRoundRules
{
public:
	void Reset() { *this = FRoundRules(); }
	/** Seconds since the last question, in the round's time. */
	TArray<FString> Check(const ARoundGame& Round, const ABuggyPawn& Car, float Seconds);

private:
	struct FStill { FVector2f At = FVector2f::ZeroVector; float Time = 0.f; };
	TSet<FName> Said;
	TMap<int32, FStill> Still;
	float Empty = 0.f, Off = 0.f;
};
