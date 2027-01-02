#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "LooseThings.generated.h"

class UStaticMeshComponent;

/**
 * Looks after what the car can knock over: buckets, buoys, barrels, cones. Some of them stand a bit in the ground, so at the start of a round all of them used to jump out of it
 * and roll about for a good ten seconds, and the physics had dozens of things to do instead of one car. Now they lie still until something hits them, and whatever got hit rolls out after a while.
 * The camera looks past all of them, standing or flying.
 * It also says whether a picture waits for the physics, which has its own thread.
 */
UCLASS()
class ULooseThings : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(ULooseThings, STATGROUP_Tickables); }

	/** Everything that nobody has hit lies still. For after they were all put back. */
	static void Rest(UWorld* World);
	int32 Awake() const;

	// ---- for the F1 menu
	static inline bool bRest = true;
	/** Off: what hangs in the air when a level opens stays there until something hits it. */
	static inline bool bFall = true;
	/** Off: a picture doesn't start before the physics is done with the one before. When the computer is busy with something else, the whole game stands still for that long. */
	static inline bool bNoWait = true;
	/** After one of these has changed. */
	static void Refresh();

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }

private:
	struct FThing
	{
		TWeakObjectPtr<UStaticMeshComponent> Mesh;
		float Linear = 0.f, Angular = 0.f;
		/** Seconds since something hit it, and how often in a row it hardly moved. */
		float Since = 0.f, Speed = 0.f;
		int32 Calm = 0;
		bool bSlowed = false;
		void Slow(UStaticMeshComponent& M, bool bSlow);
		void Sleep(UStaticMeshComponent& M);
	};
	TArray<FThing> Things;
	/** Whether the ground or another thing holds it up. */
	static bool Stands(UStaticMeshComponent& M);
	/** Lets it rest where it stands, or fall first. */
	static void Settle(FThing& T, UStaticMeshComponent& M);
	float Clock = 0.f;
};
