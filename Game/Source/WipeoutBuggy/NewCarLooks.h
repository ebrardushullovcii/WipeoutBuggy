#pragma once

#include "CarModels.h"

class ABuggyPawn;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

/** What the tricks want to see on the car. They say what, and FNewCarLooks moves it there. There is only one car like this in a round: the player's. */
struct FNewCarMoves
{
	// ---- lawnmower: how far the deck is down and the flap open, how full the bag is, all from 0 to 1, and a burp that goes from 1 to 0
	float Deck = 0.f, Flap = 0.f, Bag = 0.f, Burp = 0.f;
	// ---- bumper car: where the last bump came from as the car sees it (X ahead, Y right), seconds since then, and seconds into Ding Ding. Below 0 is never
	FVector2f BumpFrom = FVector2f(1, 0);
	float Bump = -1.f, Ding = -1.f, DingLong = 4.f;
	// ---- swan: the wings from folded to open, and whether they flap
	float Wings = 0.f;
	// ---- dragster: the umbrella from closed to open, and whether the wind has turned it inside out
	float Umbrella = 0.f;
	bool bInsideOut = false;
	// ---- limo: how much of the carpet is still on its roll
	float Roll = 1.f;

	static FNewCarMoves& Get() { static FNewCarMoves Is; return Is; }
	static void Forget() { const float Bag = Get().Bag; Get() = FNewCarMoves(); Get().Bag = Bag; }
};

/** For the F1 menu: holds a part where somebody wants to look at it, whatever the car is doing. */
struct FNewCarTry
{
	/** The bumper car's ring from 0 to 1: front, back, left, right, puffed up. Then its pole: how far it leans in degrees, and which way, 0 is ahead and 90 is right. */
	static inline float Ring[5] = {}, PoleLean = 0.f, PoleWay = 0.f;
	static inline bool bBulbs = true, bRacks = false, bBoard = false, bGhost = false;
	/** Without the board under it, or on the lily pad like every other car on its own board. And the star in the limo's hot tub. */
	static inline bool bLilyPad = false, bFamous = true;
	/** The swan's face: 0 whatever fits, 1 insulted, 2 eyes shut, 3 shocked, 4 honk. */
	static inline int32 Face = 0;
	/** The lawnmower's deck and bag, the swan's wings, the dragster's umbrella, how far that is blown inside out, its nose, mouth and hat, the limo's carpet, all from 0 to 1. */
	static inline float Deck = 0.f, Bag = 0.f, Wings = 0.f, Umbrella = 0.f, Blown = 0.f, Nose = 0.f, Mouth = 0.f, Hat = 0.f, Unrolled = 0.f;
	/** How wild all of it moves by itself: engine, gnome, neck, flags, water. */
	static inline float Wild = 1.f;
	/** How many degrees the dragster's nose comes up while it boosts, and how high the swan flaps, and how fast it pedals. */
	static inline float NoseUp = 8.f, Flap = 1.f, Pedals = 1.f;
};

/**
 * The parts that only one of the five newest cars has. The real ones come from the car's folder and stand where Data/cars/<Car>.json says.
 * Until a model is imported, plain shapes in the right size stand in for it, wheels included. All of it hangs on the car's body, so giant mode,
 * wheelies and spins work by themselves.
 */
struct FNewCarLooks
{
	/** For the end of ABuggyPawn::WearShape. Empty for every other car. */
	static void Wear(TSharedPtr<FNewCarLooks>& Mine, ABuggyPawn& Car, bool bPortrait = false);
	/** For ABuggyPawn::MoveParts, after the body and the wheels: how far each wheel is above its place at rest in cm, and how far it has turned. */
	void Move(ABuggyPawn& Car, float Dt, const float (&Up)[4], const float (&Turned)[4]);
	/** Carry the body's axes along with a moving part, removing its pivot and initial turn exactly once. */
	FTransform OnPart(FName Name, const FTransform& Body) const;
	/** Shows a rack of a car for as long as a weapon stands on it. Named like in the art. */
	void ShowRacks(const TArray<FString>& Names) { Racks = Names; }
	/** True while plain shapes stand in for the car. */
	bool IsPlain() const { return bPlain; }
	~FNewCarLooks();

private:
	struct FPart
	{
		FName Name, Parent;
		/** In the art's axes, in metres, at rest. Not compared to the parent. */
		FVector At = FVector::ZeroVector;
		/** How it is turned at rest, in the space of the car's body. Also not compared to the parent. */
		FQuat Rest = FQuat::Identity;
		TWeakObjectPtr<USceneComponent> Is;
		bool bReal = false;
	};
	FPart* Find(FName Name) { return Parts.FindByPredicate([Name](const FPart& P) { return P.Name == Name; }); }
	/** Turns, moves (in cm) and scales a part about its own pivot. Quiet when this car has none by that name. */
	void Set(FName Name, const FQuat& Turn, const FVector& Off = FVector::ZeroVector, const FVector& Scale = FVector::OneVector);

	/** The same for a part that knows its whole turn, seen from its parent. It stays where it hangs. */
	void SetWhole(FName Name, const FQuat& Turn, const FVector& Off = FVector::ZeroVector);
	/** Where a part hangs on its parent. */
	FVector Hangs(const FPart& P);

	void MoveMower(ABuggyPawn& Car, float Dt);
	void MoveBumper(ABuggyPawn& Car, float Dt);
	void MoveSwan(ABuggyPawn& Car, float Dt);
	void MoveDragster(ABuggyPawn& Car, float Dt);
	void MoveLimo(ABuggyPawn& Car, float Dt);
	/** The five that are at home somewhere. In HomeCarLooks.cpp. */
	void MoveHome(ABuggyPawn& Car, float Dt);
	/** The two trucks. In TruckLooks.cpp. */
	void MoveTowTruck(ABuggyPawn& Car, float Dt);
	void MoveIceCream(ABuggyPawn& Car, float Dt);
	/** Swaps a flat digit for another one. */
	void ShowDigit(FName Name, int32 Digit);

	FName Car;
	TArray<FPart> Parts;
	TWeakObjectPtr<USceneComponent> Wheel[4];
	TArray<TPair<TWeakObjectPtr<UMaterialInstanceDynamic>, float>> Bulbs[2];
	TArray<FString> Racks;
	bool bPlain = false;
	/** The swan: how hard it flaps from 0 to 1, where in the beat it is, how far the pedals are, how far it looks to the right, and seconds until it blinks. */
	float Beat = 0.f, Beats = 0.f, Pedal = 0.f, Look = 0.f, Blink = 3.f;
	/** The dragster: how far its umbrella is inside out and its mouth open, from 0 to 1, how high the hat is off the engine in cm, how fast that goes up, and how fast the car did. */
	float Blown = 0.f, Mouth = 0.f, Hat = 0.f, HatSpeed = 0.f, WasRising = 0.f;
	float Clock = 0.f, Spun = 0.f;
	/** The tow truck's hook, in degrees back and to the left, and how fast it swings. And what the ice cream truck's sign shows on its way to the real number. */
	FVector2f Hook = FVector2f::ZeroVector, HookSpeed = FVector2f::ZeroVector;
	float Shown = 0.f;
	/** Values on their way to where they should be. */
	float Deck = 0.f, Flap = 0.f, Bag = 0.f, Wings = 0.f, Umbrella = 0.f, Nose = 0.f, Roll = 1.f;
	/** What hangs loose lags behind the car: the push it felt, in the car's axes, and how fast that changes. */
	FVector2f Sway = FVector2f::ZeroVector, SwaySpeed = FVector2f::ZeroVector, WasFast = FVector2f::ZeroVector;
};
