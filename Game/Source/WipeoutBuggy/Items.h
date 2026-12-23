#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Items.generated.h"

class ARoundGame;
class UStaticMeshComponent;

/**
 * The two items the car throws, see docs/road-items.md. Aiming and flying are in Items.cpp, and what Grandpa and the goat do on the ground is in ItemActs.cpp.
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
	/** Where the last one of these is, so people fall away from it and not from the car. */
	FVector2f LastAt(int32 Slot) const { const FBox* L = nullptr; for (const FBox& B : Boxes) if (B.bUsed && B.bDown && B.Slot == Slot && (!L || B.Age < L->Age)) L = &B; return L ? FVector2f(L->At.X, L->At.Y) : FVector2f::ZeroVector; }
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
	static inline float ReachScale = 1.f, FlightScale = 1.f, Stick = 6.f, StickSpeed = 25.f, MouseScale = 1.f, AimTime = 1.f, Again = -1.f;
	static inline int32 PerWave = 1;
	/** Off: plain boxes that do nothing, only for trying out how it feels to aim. */
	static inline bool bReal = true;
	static inline float Power[Slots] = { 1.f, 1.f }, PushScale[Slots] = { 1.f, 1.f };
	/** Grandpa shouts this many seconds after he lands, below zero what the data says. He sleeps on when fewer people are near than this. */
	static inline float ShoutAfter = -1.f;
	static inline int32 SleepsBelow = 4;
	static inline float GoatButts = 15.f, GoatSeconds = 30.f, GoatSpeed = 14.f;
	/** How many people each of them has hit in this round. */
	int32 Beaten[Slots] = { 0, 0 };
	static inline bool bLooks = true, bFlipped = false, bShowHits = true, bInGame = true;

private:
	/** What one is doing on the ground. */
	enum class EAct2 : uint8 { Box, Sleep, Shout, Mad, Run, Butt, Leave };
	struct FBox { TObjectPtr<UStaticMeshComponent> Mesh; FVector From, To; float T = 0.f, Flight = 1.f, Arch = 0.f, Age = 0.f, Spin = 0.f; int32 Slot = 0; bool bUsed = false, bDown = false;
		EAct2 Act = EAct2::Box;
		FVector At;
		/** Seconds in this act, and since it landed. */
		float Yaw = 0.f, Clock = 0.f, Life = 0.f;
		/** Grandpa: how long it has been loud around him, and whether that was enough. */
		float Quiet = 0.f; bool bWoken = false; int32 SeenLandings = 0;
		/** The goat: how many he has butted, who is next, how close he got, and who he can't reach. */
		int32 Uses = 0, Prey = INDEX_NONE, Shunned = INDEX_NONE; float Near = 0.f, NoGain = 0.f;
		TMap<int32, double> Butted;
	};
	void Land(FBox& B);
	void Grandpa(FBox& B, float Dt);
	void GoatRuns(FBox& B, float Dt);
	const struct FSurfer* PickPrey(const FBox& B) const;
	void Hit(int32 Slot, struct FSurfer& S, const FVector2f& Way);
	int32 PeopleNear(const FVector& Where, float Metres) const;
	void Gone(FBox& B);
	void Show(FBox& B, float Size, float Tall, float Yaw, float Up = 0.f);
	static float SizeOf(int32 Slot);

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
