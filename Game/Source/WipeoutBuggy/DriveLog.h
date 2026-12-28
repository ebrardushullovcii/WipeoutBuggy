#pragma once

#include "CoreMinimal.h"

class ABuggyPawn;
class ARoundGame;

/**
 * Plays a round again that a person has played: the car follows the way from the play log second by second, the towers stand and grow where and when they did, and the car carries what its
 * chests brought. The surfers are new, so it shows what this version puts around somebody who drives like that. Nobody reacts to them, and nothing runs out.
 * -RoundTest=idle -DriveLog=<file.jsonl>, and the counts for each second land in Saved/RoundTests/<tag>_seconds.json.
 */
class FDriveLog
{
public:
	bool Load(const FString& File);
	bool IsOn() const { return Waves.Num() > 0; }
	void Step(ARoundGame& Game, ABuggyPawn& Car, float Dt);
	void Save(const FString& File) const;

private:
	struct FEvent { int32 Wave = 0; float Second = 0.f; FName Tower; int32 A = 0, B = 0; FVector2f At = FVector2f::ZeroVector; FString Took; bool bBuilt = false, bDone = false; };
	/** Where the car was in this wave and how fast, so many seconds after its start. After its end he drives the same way back, in case this wave lasts longer. */
	FVector2f Way(int32 Wave, float Second) const;
	void Do(ARoundGame& Game, const FEvent& E) const;
	void Count(const ARoundGame& Game, const ABuggyPawn& Car);

	TMap<int32, TArray<FVector2f>> Waves;
	TArray<FEvent> Events;
	FVector2f Here = FVector2f::ZeroVector, Heading = FVector2f(1.f, 0.f);
	int32 First = -1;
	bool bPlaced = false;
	float NextCount = 0.f, Played = 0.f;
	TArray<TArray<float>> Rows;
};
