#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "Items.generated.h"

class ARoundGame;

/**
 * The two items the car throws, see docs/road-items.md. Aiming and flying are in Items.cpp, what Grandpa and the goat do on the ground is in ItemActs.cpp,
 * and the models, the springboard and the marks for aiming are in ItemArt.cpp.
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
	/** Models, springboard and marks, once per frame after the car has moved. */
	void Draw(float Dt);
	/** What hums right now, and how loud. */
	TMap<FName, float> Loops;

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
	FVector2f LastAt(int32 Slot) const { const FThrown* L = nullptr; for (const FThrown& B : Flying) if (B.bUsed && B.bDown && B.Slot == Slot && (!L || B.Age < L->Age)) L = &B; return L ? FVector2f(L->At.X, L->At.Y) : FVector2f::ZeroVector; }
	/** From 0 to 1 until the next one is ready. */
	float Charge(int32 Slot) const;
	/** Seconds since a new wave filled this one up. */
	float SinceFilled(int32 Slot) const { return FilledFor[Slot]; }
	float Height(const FVector2f& P, float NearZ) const;

	/** The last few landings, for the number that pops up. */
	struct FHit { FVector At; int32 People = 0; float Age = 0.f; int32 Slot = 0; };
	TArray<FHit> Hits;
	int32 Thrown = 0, Refused = 0, RefusedSlot = 0;

	/** For the F1 menu. */
	/** Metres. Below zero means what data/items.csv says. */
	static inline float Reach[Slots] = { -1.f, -1.f }, Ring[Slots] = { -1.f, -1.f };
	static float InData(int32 Slot, FName Column);
	static inline float ReachScale = 1.f, FlightScale = 1.f, Stick = 6.f, StickSpeed = 25.f, MouseScale = 1.f, AimTime = 1.f, Again = -1.f;
	static inline int32 PerWave = 1;
	/** Off: they only lie there for a while, for trying out how it feels to aim. */
	static inline bool bReal = true;
	static inline float Power[Slots] = { 1.f, 1.f }, PushScale[Slots] = { 1.f, 1.f };
	/** Grandpa shouts this many seconds after he lands, below zero what the data says. He sleeps on when fewer people are near than this. */
	static inline float ShoutAfter = -1.f;
	static inline int32 SleepsBelow = 4;
	static inline float GoatAfter = -1.f, GoatButts = 15.f, GoatSeconds = 30.f, GoatSpeed = 14.f;
	/** How many people each of them has hit in this round. */
	int32 Beaten[Slots] = { 0, 0 };
	/** The rope of floats while aiming. Off: lines drawn on the screen. */
	static inline bool bFloats = true, bAlwaysRed = false, bBoard = true;
	static inline float FloatGap = 1.f, FloatSize = 1.f, FloatSpeed = 1.f, ColumnTall = 6.f, HeldSize = .25f, BendMost = 1.f;
	/** Plays one clip after the other on a model in front of the car, or on the springboard. */
	static inline int32 TryClip = 0;
	static TConstArrayView<const TCHAR*> Clips();
	/** The rope is there, so nobody has to draw lines. */
	bool HasFloats() const { return bFloats && Art.Has("Aim_Float"); }
	static inline bool bLooks = true, bFlipped = false, bShowHits = true, bInGame = true;

private:
	friend class FRoundSave;
	/** What one is doing on the ground. */
	enum class EAct2 : uint8 { Dummy, Sleep, Shout, Fold, Mad, Run, Butt, Leave };
	struct FThrown { FVector From, To; FQuat Turn = FQuat::Identity; float T = 0.f, Flight = 1.f, Arch = 0.f, Age = 0.f; int32 Slot = 0; bool bUsed = false, bDown = false;
		EAct2 Act = EAct2::Dummy;
		FVector At;
		/** Seconds in this act, and since it landed. */
		float Yaw = 0.f, Clock = 0.f, Life = 0.f;
		/** Grandpa: how long it has been loud around him, and whether that was enough. */
		float Quiet = 0.f; bool bWoken = false; int32 SeenLandings = 0;
		/** The goat: how many he has butted, who is next, how close he got, who he can't reach, and whether this butt has hit already. */
		int32 Uses = 0, Prey = INDEX_NONE, Shunned = INDEX_NONE; float Near = 0.f, NoGain = 0.f; bool bHit = false;
		TMap<int32, double> Butted;
		/** What Draw shows. */
		FName Clip; float Time = 0.f, Size = 1.f;
		FVector StarAt; float StarAge = 10.f;
		FPropMemo Memo[5];
	};
	/** The goat starts landing this long before he touches the ground. */
	static constexpr float InAir = .1f;
	void Land(FThrown& B);
	void Grandpa(FThrown& B, float Dt);
	void GoatRuns(FThrown& B, float Dt);
	const struct FSurfer* PickPrey(const FThrown& B) const;
	void Hit(int32 Slot, struct FSurfer& S, const FVector2f& Way);
	int32 PeopleNear(const FVector& Where, float Metres) const;
	void Gone(FThrown& B);
	static void Show(FThrown& B, FName Clip, float Time, float Size = 1.f) { B.Clip = Clip; B.Time = Time; B.Size = Size; }

	// ---- ItemArt.cpp
	enum class EBoard : uint8 { Folded, Out, Bent, Fling, Flick, Away };
	void MoveBoard(float Dt);
	/** Lets go of the board. Gives the seconds until the item leaves it. */
	float LetGo(bool bDrop);
	/** Which clip the board plays, and where. */
	FName BoardClip(float& Time) const;
	/** The springboard on this car, and the item's place on it. */
	FTransform BoardAt() const;
	FTransform Seat() const;
	void ReadBoard();
	void DrawModel(int32 Slot, FName Clip, float Time, const FTransform& Where, FPropMemo* Memo);
	void DrawAim();
	void DrawTry(float Dt);
	void Hum();
	float Seconds(FName Clip) const;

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
	/** The yaw of somebody who looks at the camera. */
	float ToCamera() const { const FVector2f D = Ahead(); return FMath::RadiansToDegrees(FMath::Atan2(-D.Y, -D.X)); }

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	TArray<FThrown> Flying;
	float WaterLevel = -100000.f;

	FPropArt Art;
	EBoard Board = EBoard::Folded;
	float BoardTime = 0.f, Bend = 0.f, ArtClock = 0.f, TryClock = 0.f;
	int32 WasTry = 0;
	/** From items.json, for the car it was read for. */
	FName BoardCar, Bars;
	FVector BoardSpot = FVector::ZeroVector;
	float BoardSize = 1.f, BarsWide = 1.f;
	FPropMemo BoardMemo, BarsMemo, HeldMemo[5], TryMemo[5];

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
