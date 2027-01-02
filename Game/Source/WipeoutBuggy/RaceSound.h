#pragma once

#include "CoreMinimal.h"
#include "SoundBoard.h"
#include "RaceSound.generated.h"

class ARaceDirector;

/** The race's sounds and music from the art folder, in the order its sound guide asks for. */
UCLASS()
class URaceSound : public USoundBoard
{
	GENERATED_BODY()

public:
	void Begin(ARaceDirector* InRace);
	/** A sound by its name in sounds.csv. With a place it comes from there. */
	void Say(FName Name, const FVector* At = nullptr, float Volume = 1.f, float Pitch = 1.f);
	void Hush(FName Name, float Seconds);
	/** Stops everything mid-note while the race is paused, and lets it go on from there. The menu's own clicks still sound. */
	void Hold(bool bOn);
	/** Lights, music, motors, whoever rushes past, and the crowds at both ends. */
	void FollowRace(float Dt);
	/** Seconds between two calls about a place won or lost. */
	static inline float PlacePause = 1.5f;
	/** Back to silence for the next start. */
	void Rewind();
	void Finish(bool bWon);
	/** Sounds of the rounds that this race plays as well. Open leaves out every other one. */
	static bool Borrows(FName Track, FName Name);
	/** "dart", "float" or "tug", as the files are named. */
	static const TCHAR* Kind(FName Type);
	/** For films: what loops are playing right now. */
	struct FTone { FString File; float Volume = 0.f, Pitch = 1.f, Pan = 0.f; };
	void Tones(TArray<FTone>& Out) const;

private:
	void Loop2(FName Name, float Want, float Pitch, float Dt, float Rate);

	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Motors;
	UPROPERTY() TObjectPtr<USoundAttenuation> Near;
	TArray<FTone> Motor;
	TArray<float> Passed;
	TMap<FName, float> LoopPitch;
	float Final = -1.f, FinalPitch = 1.f, DoneFor = -1.f, LastClock = -10.f;
	int32 LastPlace = 8;
	float PlaceAt = -10.f, RaceFollowAccum = 0.f;
	bool bCounted = false, bMusic = false;
};
