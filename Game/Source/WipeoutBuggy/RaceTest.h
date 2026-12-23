#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RaceTest.generated.h"

class ARaceDirector;
class FJsonValue;

/**
 * Runs races by itself and writes down what happened.
 * -RaceTest=5 -RacePlayer=average|careful|good|none -RaceSeed=1 -RaceTag=name. Results go to Saved/RaceTests.
 * -RaceVideo=file.mp4 -FFmpeg=ffmpeg.exe films it, -RaceFilm=20-60 only those seconds. -RaceShots=12.5+40 saves pictures.
 */
UCLASS()
class ARaceTest : public AActor
{
	GENERATED_BODY()

public:
	ARaceTest();
	void Prepare(ARaceDirector& Race, int32 Races);
	/** -RaceTrip -RaceTest=1 -ProfileDir=<empty folder>: from the coast through the menus' own way into the race, to the finish, and back to the maps. Checks points and unlocks. */
	static void Trip(UWorld* Coast);
	/** -RaceLook -ProfileDir=<empty folder>, on the race level and without -RaceTest: both camera flights, the pause, its settings and the result, each with a picture. */
	static void Look(UWorld* World);
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	void Film();
	void Note();

	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	int32 Wanted = 1, LastLeader = -1, LeadChanges = 0;
	FString Tag = TEXT("last"), Video, FFmpeg, Who;
	TArray<TSharedPtr<FJsonValue>> Report;
	TArray<TSharedPtr<FJsonValue>> Places;
	TArray<TSharedPtr<FJsonValue>> Spread;
	TArray<float> Shots, Sound;
	float NextNote = 0.f, FilmFrom = -100.f, FilmTo = 1e6f, Near = 0.f, NearAll = 0.f;
	double Started = 0.0;
	int32 Frames = 0;
	FString Cues;
	bool bPlaced = false;
	struct FFlight { float S = 0.f, U = 0.f, Speed = 0.f, Air = 0.f; bool bHit = false; };
	TMap<int32, FFlight> Flights;
	FString Air;
	/** When each racer reached every 100 metres. */
	TMap<int32, TArray<float>> Splits;
	FILE* Pipe = nullptr;
};
