#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DriveGameMode.h"
#include "TideDefense.h"
#include "TideWorld.generated.h"

class ACameraActor;
class ATideCrew;
class ATideLand;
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

	// For F1
	static inline float Pitch = 56.f, Fov = 24.f, Near = 1.f;
	static inline bool bRings = true;
	/** So many health bars at once. The toughest keep theirs. */
	static inline int32 MostBars = 8;
	static inline float Shakes = 1.f;

private:
	friend struct FTideSight;
	/** Puts the camera where the whole island fills the room the panels leave. */
	void Look(float Wide, float Tall, bool bPicking, float Dt);
	void Rings(const FTideBoard& Board);

	UPROPERTY() TObjectPtr<ACameraActor> Eye;
	UPROPERTY() TObjectPtr<AActor> Land;
	UPROPERTY() TObjectPtr<AActor> Crew;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Discs;
	TSharedPtr<struct FTideSight> Sight;
	int32 Shown = -1;
	/** The towers the low plants have made room for. */
	TMap<unsigned, FVector2D> Stood;
	uint32 ShownGame = 0;
	float ShownTime = 0;
	FVector4f Framed = FVector4f(0, 0, 0, 0);
	float FramedTall = 0;
	bool bPicked = false;
	FVector Stand = FVector::ZeroVector, Steady = FVector::ZeroVector;
};
