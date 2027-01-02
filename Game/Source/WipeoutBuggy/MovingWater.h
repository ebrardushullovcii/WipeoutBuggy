#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "WaterClock.h"
#include "MovingWater.generated.h"

class ADriveMap;
class ARoundGame;
class ASea;
class UInstancedStaticMeshComponent;
class UMaterialParameterCollection;
class UStaticMeshComponent;

/** What the F1 menu switches. */
struct FWaterWishes
{
	/** The storm tide and the flood come in their waves. */
	bool bOn = true, bFloat = true;
	/** Compared with how it was made. */
	float Speed = 1.f;
	/** How deep surfers wade before they swim, in metres. */
	float Wade = .9f;
	/** Metres across half of the hole for the Plughole. */
	float HoleSize = 21.f;
};

/**
 * Water that rises and falls during a round: the storm tide on the coast and the flood in Redwater. When and how high is in data/map_events.csv.
 * The giant dam's lake belongs to DamFinale. There this only takes care of what every moving water needs: safe spots, gulls, wet rocks and the hole.
 */
UCLASS()
class AMovingWater : public AActor
{
	GENERATED_BODY()

public:
	AMovingWater();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	static AMovingWater* Get(const UWorld* World);
	static inline FWaterWishes Wish;
	/** The table's line for a map, or null if its water never moves by itself. */
	static FWaterRise* RiseOf(FName Name);

	// ---- for whoever stands, swims or lies around. In cm, and far below everything when it doesn't matter.
	/** A place is only safe above this. While the water rises, it is already the height it is going to reach. */
	static inline float DryZ = -1e9f;
	/** Surfers never sink deeper than this. Only during a storm tide or a flood. */
	static inline float SwimZ = -1e9f;
	/** Geese and everything else that swims well. */
	static inline float GooseZ = -1e9f;
	/** Pieces of the map with this mesh go up and down with the water. */
	static bool Floats(const FString& Mesh);

	/** No water around this point, so the Plughole can swallow it. Call it every frame for as long as the hole should stay open. */
	static void Hole(const UWorld* World, const FVector& At, float Metres = 0.f);

	// ---- for the shows around it: the moon, the drop, waves and boats
	/** This map has a storm tide or a flood. */
	bool HasRise() const { return Rise != nullptr; }
	const FWaterRise* GetRise() const { return Rise; }
	/** Whether it has noticed that this round began. Before that, it stands as it did in the one before. */
	bool InRound(int32 Number) const { return Serial == Number; }
	/** Coming or there. Turns false when its wave is beaten. */
	bool IsUp() const { return Water.bUp; }
	bool IsMoving() const { return Rise && Water.IsMoving(*Rise); }
	/** Since the last wave ended and it began to come, or since its own wave was beaten. On the round's clock, so a pause stops it. */
	float Seconds() const { return Water.Seconds; }
	/** True in the one frame in which that clock passes this second. */
	bool Passes(float Second) const { return Water.Passes(Second); }
	float Metres() const { return Water.Level; }

	// ---- for the F1 menu
	void Try(bool bNowUp);
	/** Any height, until somebody lets the round decide again. */
	void SetHand(float To) { bHand = true; Hand = Rise ? FMath::Max(To, Rise->Low) : To; }
	/** Where the hand put it, or where it is. */
	float Wanted() const { return bHand ? Hand : Water.Level; }
	void LetGo();
	bool IsByHand() const { return bHand; }
	/** The tide itself was called from F1. Independent of the water-height slider. */
	bool IsTestRise() const { return bTestRise; }
	bool bTryHole = false;
	FString Where() const;

private:
	friend class FRoundSave;
	void Decide();
	void HoldSurfers();
	void Publish();
	void ApplyRestored(ARoundGame& InRound);
	void FindFloaters();
	void MoveFloaters();
	int32 NextWave() const;

	/** Pieces that float, all with the same mesh. */
	struct FFloater
	{
		TWeakObjectPtr<UStaticMeshComponent> Mesh;
		/** One for a single piece, or all of its instances. */
		TArray<FTransform> Rest;
		float Draft = 0.f, Bob = 0.f, Shown = 0.f, MinZ = 0.f;
		ECollisionEnabled::Type SavedCol = ECollisionEnabled::NoCollision;
		bool bMoved = false, bPhoneColOff = false;
	};
	TArray<FFloater> Floaters;
	TArray<FTransform> FloaterScratch;

	UPROPERTY() TObjectPtr<ADriveMap> Map;
	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TObjectPtr<ASea> Sea;
	UPROPERTY() TObjectPtr<UMaterialParameterCollection> Look;
	FWaterRise* Rise = nullptr;
	FWaterClock Water;
	int32 Serial = -1, SeenWave = -1;
	bool bWants = false, bHand = false, bWasHigh = false, bTestRise = false;
	float Hand = 0.f, Usual = 0.f, SeenLevel = -1e9f, DryFor = -1e9f;
	/** All the reset points of the map. The ones under water are taken out while it is high. */
	TArray<FTransform> Resets;
	uint64 HoleSeen = 0;
	bool bHole = false;
};

/** Puts moving water on every map, and a sea under the desert, before anything there begins to play. */
UCLASS()
class UWaterStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
