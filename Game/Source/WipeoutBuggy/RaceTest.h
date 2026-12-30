#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"
#include "GameFramework/Actor.h"
#include "RaceSight.h"
#include "RaceTest.generated.h"

class ARaceDirector;
class FJsonValue;

/**
 * Runs races by itself and writes down what happened.
 * -RaceTest=5 -RacePlayer=average|careful|good|none -RaceSeed=1 -RaceTag=name. Results go to Saved/RaceTests.
 * -RaceBehind=20-26 looks behind between those seconds.
 * -RaceVideo=file.mp4 -FFmpeg=ffmpeg.exe films it, -RaceFilm=20-60 only those seconds. -RaceShots=12.5+40 saves pictures at those seconds,
 * -RaceFilmAt=230-480 films from one place on the road to another instead, in metres, and then the race is over: for two films of the same stretch, next to each other.
 * <film>.places.csv says where the car was in every picture. -RaceFillAt=300 fills the boost there, once, and holds the button down until it's empty.
 * -RaceSight saves one whenever the player's car is hidden, and how often that was is in the log.
 * -RaceShotsAt=795+905 when the player is that far along the road, and also of every bridge that falls in front of them.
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
	TArray<float> Shots, ShotsAt, Sound;
	/** Which bridges have been photographed, and when the next one is at its best. */
	TSet<int32> SeenFall;
	float FallShot = -1.f;
	void Picture(const FString& Name);
	/** -RaceViews=8.4:4.7+10.4:5.8: every picture from these distances and heights, and one looking behind, right after each other. */
	TArray<FVector2f> Views;
	TArray<TPair<FString, FVector2f>> Queue;
	int32 QueueWait = 0;
	void NextView();
	float NextNote = 0.f, FilmFrom = -100.f, FilmTo = 1e6f, Near = 0.f, NearAll = 0.f;
	double Started = 0.0;
	int32 Frames = 0;
	/** How fast the player and the rivals really go, next to the player's average over the last seconds. */
	float Usual = 0.f;
	TArray<float> AheadOf, BehindOf;
	/** The same while the player drives cleanly, so nobody waits for a mistake: the ones ahead, and the nearest one behind. */
	TArray<float> AheadClean, ChaserClean;
	void NoteSpeeds(float Dt);
	FString Cues;
	bool bPlaced = false, bWeighed = false, bFullBoost = false, bFilmed = false;
	float PlaceFrom = -1.f, PlaceTo = -1.f, FillAt = -1.f;
	FString FilmPlaces;
	bool bNoBoost = false;
	float CrashAt = -1.f, StandAt = -1.f, StandFor = 0.f;
	float StandFrom = -1.f, StandTo = -1.f, BehindFrom = -1.f, BehindTo = -1.f;
	struct FFlight { float S = 0.f, U = 0.f, Speed = 0.f, Air = 0.f; bool bHit = false; };
	TMap<int32, FFlight> Flights;
	FString Air;
	/** When each racer reached every 100 metres. */
	TMap<int32, TArray<float>> Splits;
	/** For how long each rival has been inside the player's car, and how much higher the player's was, times that. */
	TMap<int32, FVector2f> Inside;
	FRaceSight Sight;
	FFilmTape Tape;
};
