#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RaceTrack.generated.h"

class AStaticMeshActor;
class UStaticMesh;

/** A shortcut: a straight, narrow line that leaves the road at one station and joins it again at another. */
USTRUCT(BlueprintType)
struct FRaceCut
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float Start = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float End = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float Length = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FVector> Points;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> Half;
};

/** Where something is, measured along the track. Metres, except the vectors. */
struct FTrackSpot
{
	/** Distance along the main road. On a shortcut it runs evenly from the fork to the join, so positions stay fair. */
	float S = 0.f;
	/** Sideways distance from the middle, positive to the right. */
	float U = 0.f;
	/** Height above the road surface. */
	float Above = 0.f;
	/** Half the width of the road here. */
	float Half = 8.f;
	/** The shortcut it is on, or -1 for the main road, and how far along that shortcut. */
	int32 Cut = -1;
	float CutS = 0.f;
	FVector Dir = FVector::ForwardVector;
	FVector Right = FVector::RightVector;
};

/** The race course as numbers: the driving line, widths, jumps, shortcuts, bridges and markers. Filled in by Tools/build_race.py. */
UCLASS()
class ARaceTrack : public AActor
{
	GENERATED_BODY()

public:
	ARaceTrack();
	virtual void BeginPlay() override;

	/** Its row in race_tracks.csv. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") FName TrackName = "SaltRush";
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float Step = 2.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float First = 0.f;
	/** From the start line's station 0 to the finish, in metres. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float Length = 0.f;
	/** Metres of one lap, or 0 for a race from A to B, and the station where the first lap starts. All laps are one long line, so stations just go on. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float Lap = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float LapFrom = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FVector> Points;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> Half;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> Bank;
	/** Half the width of everything level enough to drive on, much more than the road where jumps come down. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> Shoulder;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FRaceCut> Cuts;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> Lips;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> Gaps;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> Bridges;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<TObjectPtr<AStaticMeshActor>> Spans;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FTransform> Grid;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FVector> Boxes;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TObjectPtr<UStaticMesh> Plate;
	/**
	 * Only on a track that Tools/stretch_race.py made longer: how long it was built, and for every one of Points its station and the middle of the road there as it was built.
	 * What the code and the tables measured on the track as it was built finds its new place with this, see FRaceFeel::Place.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") float BuiltLength = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<float> BuiltStations;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TArray<FVector> BuiltPoints;
	/** Places too far from the road for that, by name. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Race") TMap<FName, FVector> Moved;

	/** A point on the road, or on a shortcut if Cut is given (S then counts from its fork). U is metres to the right. */
	FVector At(float S, float U = 0.f, int32 Cut = -1, FVector* Dir = nullptr) const;
	float HalfAt(float S, int32 Cut = -1) const;
	/** How far from the middle a car may be before it counts as off the course. */
	float EdgeAt(float S) const;
	/** Beside a shortcut, up to so many metres from its edge. A shortcut can run a hundred metres from the road, and somebody who lands next to it is still on their way. */
	bool BesideCut(const FVector& Where, float S, float Room) const;
	/** How sharply the road bends in 1/m. Positive turns right. */
	float BendAt(float S) const;
	/** The fastest a car can be here and still land on the road if a crest throws it into the air, in m/s. */
	float SafeAt(float S) const;
	/** Updates a spot for something that has moved a little since last time. */
	void Follow(const FVector& Where, FTrackSpot& Spot) const;
	/** Finds a spot from nothing. */
	FTrackSpot Find(const FVector& Where) const;
	/** The jump whose gap covers this station, or -1. */
	int32 GapAt(float S, float Slack = 0.f) const;
	/** Metres to the next takeoff, or a big number. */
	float ToLip(float S) const;
	/** How many laps there are and which one this station is in, from 1. */
	int32 Laps() const;
	int32 LapAt(float S) const;
	/** The same place has a station in every lap that comes by. This is the one closest to Here. */
	float SameSpot(float S, float Here) const;
	/** Is it the first shortcut of its lap? */
	bool IsFirstCut(int32 Cut) const;

private:
	float Around(const FVector& Where, float From, float To, float& OutU) const;
	TArray<float> Bend, Safe;
};
