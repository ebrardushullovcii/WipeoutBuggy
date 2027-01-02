#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DriveGameMode.h"
#include "TideDefense.h"
#include "TideWorld.generated.h"

class ACameraActor;
class ADirectionalLight;
class ASkyLight;
class ATideCrew;
class ATideLand;
class ATideRace;
class UInstancedStaticMeshComponent;
struct FTideBoard;

/**
 * Tower Defense in the real game: an island of its own, seen from above, with the towers, surfers, plants, water and light of the maps.
 * The rules know nothing of it. They run on a board of 1920 by 1080, and everything here only shows what they say.
 */
namespace Tide
{
	/** Centimetres for one unit of the board. At this size the game's towers, palms and houses fit as they are. */
	constexpr float Cm = 12.f;
	/** The middle of the board is the middle of the world. The board's right is +Y and its top is +X. */
	inline FVector Place(Point P, double Up = 0) { return FVector((540. - P.Y) * Cm, (P.X - 740.) * Cm, Up); }
	inline Point Board(const FVector& At) { return { float(At.Y / Cm + 740.), float(540. - At.X / Cm) }; }
	/** The one level all islands share. */
	inline const FName Level("Tide");
	bool InLevel(const UWorld* World);
}

/** The level of Tower Defense: no car, and the island instead of a map. */
UCLASS()
class ATideGameMode : public ADriveGameMode
{
	GENERATED_BODY()

public:
	virtual void InitGame(const FString& MapName, const FString& Options, FString& Error) override;
	virtual void StartPlay() override;
	virtual void RestartPlayer(AController*) override {}
};

/** Holds the island together: which one stands there, the camera above it, and the rings on the ground. */
UCLASS()
class ATideWorld : public AActor
{
	GENERATED_BODY()

public:
	ATideWorld();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	static ATideWorld* Get(const UWorld* World);

	/** Height of the ground there, in cm. */
	double Height(Tide::Point At) const;
	/** Takes the plants, stones and small things off the way of a race, and puts them back when it's empty. */
	void Sweep(const std::vector<Tide::Point>& Way);

	// For F1
	static inline float Pitch = 40.f, Fov = 36.f, Near = 1.f;
	/** While somebody chooses an island, the camera drifts a little to and fro, in metres. What is near then moves past what is far. */
	static inline float Drift = 9.f;
	static inline bool bRings = true;
	/** So many health bars at once. The toughest keep theirs. */
	static inline int32 MostBars = 8;
	static inline bool bFaces = true;
	/** Small faces over the surfers who do more than walk: who makes the others faster, heals them, or goes for a tower, the tank or the car. */
	static inline bool bTrouble = true;
	static inline float Shakes = 1.f, PadShakes = 1.f;
	/** How hard it shook when the pad was last told. */
	float Felt = 0.f;
	/** The camera behind the driver's car: how far behind and above in metres, and how wide it sees. */
	static inline float BehindBy = 29.f, AboveBy = 18.f, WheelFov = 74.f;
	/** A low sun makes long shadows, and those make everything look solid. Degrees above the sea, 0 keeps the map's own, and degrees to turn it. Then how bright it and the sky are. */
	/** How much of that: 0 keeps the sun where it is. */
	static inline float DayPart = 1.f;
	static inline float SunHigh = 30.f, SunTurn = 0.f, SunPart = 1.25f, SkyPart = .7f;

private:
	friend struct FTideSight;
	/** Puts the camera where the whole island fills the room the panels leave. */
	void Look(float Wide, float Tall, bool bPicking, float Dt);
	void Rings(const FTideBoard& Board);
	/** The island brings the light of its map, and this turns it into morning or evening. */
	void Shine(bool bNew);
	/** The sun wanders on after each wave, and nearly touches the sea in the last one. */
	void Pass(const FTideBoard& B, float Dt, bool bNew);
	float Hour = 0.f;
	/** 0 to 1: the camera goes to the tank for the end of a game. */
	float Finale = 0.f;
	/** How much of the drift there is right now. */
	float Drifts = 0.f;
	FRotator OwnSun = FRotator::ZeroRotator;
	FVector2f OwnLight = FVector2f(1, 1);
	FVector4f Lit = FVector4f(-1, 0, 0, 0);
	TWeakObjectPtr<ADirectionalLight> SunLight;
	TWeakObjectPtr<ASkyLight> SkyLight;

	UPROPERTY() TObjectPtr<ACameraActor> Eye;
	UPROPERTY() TObjectPtr<AActor> Land;
	TArray<FVector2D> Swept;
	/** Stones of the cliffs that stuck out into the way. */
	struct FAside { TWeakObjectPtr<class UInstancedStaticMeshComponent> In; int32 Index; FTransform Was; };
	TArray<FAside> Cleared;
	UPROPERTY() TObjectPtr<AActor> Crew;
	/** The races between the waves, see TideRaceWorld.h. */
	UPROPERTY() TObjectPtr<ATideRace> Race;
	/** The level's round never begins, so it has no sounds of its own. */
	UPROPERTY() TObjectPtr<class USoundBoard> Ears;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Discs;
	TSharedPtr<struct FTideSight> Sight;
	int32 Shown = -1, ShownGround = -1, ShownWalk = -1, Awaited = -1;
	/** So long has a drawn island been waiting for a quiet moment. */
	float Settles = 0;
	/** The towers the low plants have made room for. */
	TMap<unsigned, FVector2D> Stood;
	uint32 ShownGame = 0;
	double ShownTime = 0;
	int32 FramedFor = -1, FramedGround = -1;
	/** The mouse wheel brings the camera nearer to what is under the mouse, and back. */
	void Approach(FTideBoard& Board);
	/** Down behind the car while the player drives, and up again. 0 is above the island, 1 behind the car. */
	void Follow(bool bWheel, float Dt);
	float Down = 0, Swing = 0, Wider = 0;
	FVector Behind = FVector::ZeroVector;
	/** How much of the way to its place the camera behind the car has, 1 where no rock is in between. */
	float Boom = 1.f, Rise = 0.f;
	float Closer = 1;
	FVector Aside = FVector::ZeroVector;
	FVector4f Framed = FVector4f(0, 0, 0, 0);
	float FramedTall = 0, FramedSide = 0;
	bool bPicked = false;
	FVector Stand = FVector::ZeroVector, Steady = FVector::ZeroVector;
};
