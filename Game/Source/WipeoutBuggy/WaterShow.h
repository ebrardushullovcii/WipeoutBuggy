#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "Subsystems/WorldSubsystem.h"
#include "WaterShow.generated.h"

class ABuggyPawn;
class ACrowd;
class AMovingWater;
class ARoundGame;
class FJsonObject;
class UStaticMeshComponent;
struct FSurfer;
struct FWaterRise;

/**
 * What happens around a map's rising water: the storm tide on the coast (StormTide.cpp) and The Drop on Redwater (DropShow.cpp). The water itself is AMovingWater.
 * This is what both share: the round, the car and the water's clock, whoever they hold, solid pieces for the car, and the saved round. The guide is docs/water-shows.md.
 *
 * It moves before the round does. So whoever rides on something of the show is drawn exactly where that thing is.
 */
UCLASS(Abstract)
class AWaterShow : public AActor
{
	GENERATED_BODY()

public:
	AWaterShow();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	/** The show of this map, or null. */
	static AWaterShow* Get(const UWorld* World);
	/** For the saved round. */
	static TSharedRef<FJsonObject> Picture(const ARoundGame& Game);
	static void Load(const ARoundGame& Game, const TSharedPtr<FJsonObject>& From);
	/** Between Begin and End of the round's own props: what a show borrows from them. */
	static void DrawWith(const ARoundGame* Game, FPropArt& Props);

protected:
	virtual void Prepare() {}
	/** Everything as it is at the start of a round. Also when a round is loaded, before Return. */
	virtual void NewRound() {}
	/** The water has just begun to come or to leave. */
	virtual void Turned(bool bNowUp) {}
	/** Every picture, also while the round stands still. Then Dt is 0. */
	virtual void Show(float Dt) {}
	virtual void DrawBorrowed(FPropArt& Props) {}
	/** Only what is different from a fresh round. */
	virtual void Keep(FJsonObject& Into) const {}
	virtual void Return(const FJsonObject& From) {}

	/** A place on the map in metres, in Blender's axes. */
	static FVector Spot(double X, double Y, double Z) { return FVector(X, -Y, Z) * 100.; }
	static float Smooth(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
	/** True in the one picture in which the water's clock passes this second. */
	bool Passes(float Second) const { return Before < Second && T >= Second; }
	/** How many waves until the water comes, 0 while it's the one that is on or comes next. Many when it never does. */
	int32 WavesToGo() const;
	/** Where the water stands, in cm, or the ground where that is higher. */
	double Floor(const FVector& At) const;
	double WaterZ() const;
	void Sound(FName Name, float Volume = 1.f) const;
	void SoundAt(FName Name, const FVector& At, float Volume = 1.f, float Pitch = 1.f) const;
	/** A loop of the sound table, from 0 to 1. It has to be asked for in every picture. */
	void Hum(FName Loop, float Volume);
	/** Quieter with the distance to whoever listens, and silent from so many metres on. */
	float Loudness(const FVector& At, float Metres) const;
	/** Pieces of the map, by the name of their mesh. */
	TArray<UStaticMeshComponent*> MapPieces(TFunctionRef<bool(const FString&)> Match) const;

	/** Something only the wheels feel. It doesn't stop shots, surfers or the camera. */
	UStaticMeshComponent* Solid(const TCHAR* Mesh);
	void Place(UStaticMeshComponent* Piece, const FTransform& At, bool bThere) const;

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ABuggyPawn> Car;
	UPROPERTY() TObjectPtr<AMovingWater> Water;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Solids;
	ACrowd& Crowd() const;
	FPropArt Art;
	const TCHAR* ArtFile = TEXT("");
	/** The table in data with the ways of its waves or boats. Without it, the show stays away. */
	FName PathFile;
	/** The water's clock: seconds since it began to come, or since its wave was beaten. And what that was one picture ago. */
	float T = 1000.f, Before = 1000.f;
	bool bUp = false;
	/** All of its models are there. Otherwise it stays away as a whole, so nothing that nobody sees moves surfers about. */
	bool bHasArt = false;
	/** The round's clock. */
	double Now = 0.;

private:
	bool Find();
	int32 Serial = -1;
	double Seen = -1.;
	TSet<FName> Hums;
	bool bPrepared = false;
	/** The water is taken as it is, without anybody noticing that it turned. */
	bool bAdopts = false;
	/** The round was kept after its wave was beaten and before the show noticed. */
	bool bOwes = false;
};

/** Puts the show on its map before anything there begins to play. Every other map has none. */
UCLASS()
class UWaterShowStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
