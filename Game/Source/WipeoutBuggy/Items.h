#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Items.generated.h"

class ARoundGame;
class UStaticMeshComponent;

/**
 * The two items the car throws, see docs/road-items.md. So far only the first step: aiming, and a plain box that flies and lands.
 * The car itself never notices any of it.
 */
UCLASS()
class AItemThrower : public AActor
{
	GENERATED_BODY()

public:
	static constexpr int32 Slots = 2;

	AItemThrower();
	void Setup(ARoundGame* InRound);
	/** A new round. */
	void Reset();
	/** A new wave: everything is ready again. */
	void Fill();

	// ---- the two buttons
	void Press(int32 Slot, const FKey& Key);
	void Release(int32 Slot, const FKey& Key);
	/** Puts the item back. Everything that stops the game does this too. */
	void Cancel() { Held = INDEX_NONE; }
	/** Once per frame, in real seconds. Nudge moves the ring over the ground, in cm to the right and away from you. */
	void Aim(const FVector2f& Nudge, float Dt);
	/** What's in the air, what's lying around, and what gets ready again. */
	void Advance(float Dt);

	bool IsHeld() const { return Held != INDEX_NONE; }
	bool IsAiming() const { return bAiming && IsHeld(); }
	/** The mouse only moves the ring when nobody holds a gamepad. */
	bool HeldByPad() const { return HeldKey.IsGamepadKey(); }
	int32 HeldSlot() const { return Held; }
	const FVector& Spot() const { return At; }
	/** Nothing can stand where the ring wanted to be, so it moved to the closest place that's fine. */
	bool IsBlocked() const { return bBlocked; }
	/** Where the item sits before it flies. */
	FVector Hand() const;
	float ArchTo(const FVector& To) const;
	static float ReachOf(int32 Slot) { return (Reach[Slot] >= 0.f ? Reach[Slot] : InData(Slot, "Reach")) * ReachScale; }
	static float RingOf(int32 Slot) { return Ring[Slot] >= 0.f ? Ring[Slot] : InData(Slot, "Ring"); }
	int32 Left(int32 Slot) const { return Count[Slot]; }
	/** From 0 to 1 until the next one is ready. */
	float Charge(int32 Slot) const;
	/** Seconds since a new wave filled this one up. */
	float SinceFilled(int32 Slot) const { return FilledFor[Slot]; }
	float Height(const FVector2f& P, float NearZ) const;

	/** The last few landings, for the number that pops up. */
	struct FHit { FVector At; int32 People = 0; float Age = 0.f; int32 Slot = 0; };
	TArray<FHit> Hits;
	int32 Thrown = 0, Refused = 0, RefusedSlot = 0;
	/** How far the last one landed from the ring, in cm. For tests. */
	float LastMiss = -1.f;

	/** For the F1 menu. */
	/** Metres. Below zero means what data/items.csv says. */
	static inline float Reach[Slots] = { -1.f, -1.f }, Ring[Slots] = { -1.f, -1.f };
	static float InData(int32 Slot, FName Column);
	static inline float ReachScale = 1.f, FlightScale = 1.f, Stick = 6.f, StickSpeed = 25.f, MouseScale = 1.f, AimTime = 1.f, Again = 3.f;
	static inline int32 PerWave = 1;
	static inline bool bLooks = true, bFlipped = false, bShowHits = true, bInGame = true;

private:
	struct FBox { TObjectPtr<UStaticMeshComponent> Mesh; FVector From, To; float T = 0.f, Flight = 1.f, Arch = 0.f, Age = 0.f, Spin = 0.f; int32 Slot = 0; bool bUsed = false, bDown = false; };

	bool MayThrow() const;
	void Throw(int32 Slot, const FVector& To, bool bDrop);
	/** Sticks the ring to the thickest crowd ahead. False when there's none within reach. */
	bool LookForCrowd();
	void StickTo(int32 Surfer, const FVector2f& Offset);
	const struct FSurfer* Anchored() const;
	/** The closest place where something can stand. */
	FVector Stand(const FVector2f& Want, bool& bMoved) const;
	FVector2f CarAt() const;
	/** Which way the camera looks, flat. */
	FVector2f Ahead() const;
	void Place(FBox& B, const FVector& Where, float Size);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Meshes;
	TArray<FBox> Boxes;
	float WaterLevel = -100000.f;

	int32 Held = INDEX_NONE;
	FKey HeldKey;
	bool bAiming = false, bBlocked = false, bByHand = false, bWasAhead = false;
	float HoldTime = 0.f, Still = 0.f, LookWait = 0.f;
	/** The surfer the ring sticks to and how far beside them it is. Without one, the ring moves along with the car: Free is to the right and ahead. */
	int32 Anchor = INDEX_NONE;
	FVector2f Beside = FVector2f::ZeroVector, Free = FVector2f::ZeroVector, Blend = FVector2f::ZeroVector, Point = FVector2f::ZeroVector;
	FVector At = FVector::ZeroVector;

	int32 Count[Slots] = { 1, 1 };
	float Wait[Slots] = { 0.f, 0.f }, FilledFor[Slots] = { 100.f, 100.f };
};
