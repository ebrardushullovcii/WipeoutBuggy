#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "MapGate.generated.h"

class ARoundGame;
class AStaticMeshActor;

/**
 * The barrier in front of the race to the next map. It goes up when you win the map and stays up through the endless waves. A new round closes it.
 *
 * Every map's art has it as a piece of its own that can move, called LOCK. It is looked for once, when the map opens.
 * On the ship, the dam and the moon it is where the race from the map before comes in. That barrier always hangs open, so nothing moves there.
 */
UCLASS()
class UMapGate : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual void Tick(float Dt) override;
	virtual bool IsTickable() const override { return Bar.IsValid(); }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UMapGate, STATGROUP_Tickables); }
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }

	/** The gate of the map that is open, or null if it has none that moves. */
	static UMapGate* Get(const UWorld* World);
	bool IsOpen() const { return bOpen; }

	// ---- for the F1 menu
	/** Off: it stays shut, as it did before. */
	static inline bool bOpens = true;
	/** Opens or closes it right now, until the round is won or a new one starts. */
	void Toggle() { bByHand = !bOpen; }

private:
	bool ShouldOpen() const;

	TWeakObjectPtr<AStaticMeshActor> Bar;
	TWeakObjectPtr<ARoundGame> Round;
	FVector Shut = FVector::ZeroVector, Up = FVector::UpVector;
	TOptional<bool> bByHand;
	/** 0 shut, 1 all the way up. */
	float Share = 0.f, Search = 0.f;
	bool bOpen = false, bEarned = false;
};
