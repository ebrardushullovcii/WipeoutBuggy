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
 *
 * At the open gate, after winning the map and between two waves, a small sign offers the race and names the key for it. The game goes on meanwhile. See SMenuScreens::OfferRace.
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

	/** The gate of the map that is open, or null if it has none. */
	static UMapGate* Get(const UWorld* World);
	bool IsOpen() const { return bOpen || !bMoves; }
	/** False where it hangs open from the start. */
	bool Moves() const { return bMoves; }

	// ---- for the F1 menu
	/** Off: it stays shut, as it did before. */
	static inline bool bOpens = true;
	/** Opens or closes it right now, until the round is won or a new one starts. */
	void Toggle() { if (bMoves) bByHand = !bOpen; }
	/** Off: the gate opens, but no sign offers the race. */
	static inline bool bOffers = true;
	/** Off: the arrows at the screen's edge stay where they were, and one of them can lie half under the sign. See SRoundScreens::Edges. */
	static inline bool bArrowsMakeRoom = true;
	/** Shows the sign as if the car had just been at the open gate, also before the win. It still waits for the end of a wave. */
	void OfferNow();

	/** Whether the race is on offer right now: the car is at the open gate or was a moment ago, and no wave is running. */
	bool Offers() const;
	/** How much of the sign is there, from 0 to 1. */
	float Sign() const { return SignIn; }

private:
	friend class AMenuTest;
	bool ShouldOpen() const;

	TWeakObjectPtr<AStaticMeshActor> Bar;
	TWeakObjectPtr<ARoundGame> Round;
	FVector Shut = FVector::ZeroVector, Up = FVector::UpVector;
	TOptional<bool> bByHand;
	/** 0 shut, 1 all the way up. */
	float Share = 0.f, Search = 0.f;
	bool bOpen = false, bEarned = false, bMoves = true;
	/** The middle of the gate. */
	FVector Middle = FVector::ZeroVector;
	/** How many more seconds the race is on offer, and how much of the sign is there. */
	float Left = 0.f, SignIn = 0.f, SleepAccum = 0.f;
};
