#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

/**
 * The airport's animals, only to look at: pigeons with a neck pillow and hand luggage who have been waiting for their flight for far too long,
 * and moles of the ground crew on a coffee break that never ends. The pigeons fly up when the car comes, the moles duck.
 * They stop nobody and nobody notices them. AirportTrick.cpp runs them, and their places are in data/map_zones.csv.
 */
class FAirportAnimals
{
public:
	/** F1, the airport's page. */
	static inline bool bOn = true;
	/** From how many metres on they mind the car. */
	static inline float Shy = 20.f;
	/** Beyond this nobody sees them, so nothing about them is worked out, in metres. */
	static constexpr float Seen = 170.f;

	/** What they have to know about the map: how high the ground is, and whether somebody has built there. */
	struct FGround
	{
		TFunctionRef<float(const FVector2f&)> High;
		TFunctionRef<bool(const FVector2f&)> IsFree;
	};

	/** Reads their places. Once, when the map opens. */
	void Begin(FName Map);
	void Reset();
	void Keep(struct FMapKeep& K);
	/** Eye is where the camera is. Returns true when pigeons just flew up, and says where. */
	bool Step(float Dt, const FVector& Eye, const FVector& Car, const FGround& Ground, FVector& UpAt, bool bBirds, bool bMoles);
	void Draw(FPropArt& Art);
	/** By hand: everybody flies up or ducks. */
	void Startle() { bStartle = true; }

private:
	struct FPigeon
	{
		FVector At = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector;
		float Yaw = 0.f, Left = 0.f, Whole = 0.f, Clip = 0.f, Size = 1.f;
		enum class EMood : uint8 { Dozes, Walks, Flies } Mood = EMood::Dozes;
		FPropMemo Memo;
	};
	struct FFlock { FVector2f At = FVector2f::ZeroVector; float Reach = 0.f; bool bThere = false; double Look = 0.; TArray<FPigeon> Birds; };
	struct FMole
	{
		FVector At = FVector::ZeroVector;
		float Yaw = 0.f, Clip = 0.f, Waits = 0.f;
		enum class EMood : uint8 { Sips, Ducks, Hides, Rises } Mood = EMood::Sips;
		bool bThere = false;
		double Look = 0.;
		FPropMemo Memo;
	};
	FVector Spot(const FFlock& F, const FGround& Ground);
	TArray<FFlock> Flocks;
	TArray<FMole> Moles;
	FRandomStream Dice;
	double Clock = 0.;
	bool bStartle = false;
};
