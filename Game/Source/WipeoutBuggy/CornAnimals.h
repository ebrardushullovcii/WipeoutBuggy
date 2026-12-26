#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

class ARoundGame;
class FCornField;

/**
 * The farm's animals, only to look at: a crow who works for a newspaper, a hen with arm floaties and a pig on a beach towel. They notice the car and get away from it.
 * They stop nobody, nobody can hurt them, and they give nothing. A handful is alive around the car. Whoever is left behind turns up again ahead of it, out of sight.
 */
class FCornAnimals
{
public:
	void Clear() { All.Reset(); }
	void Step(const ARoundGame& Game, const FCornField& Field, float Dt);
	void Draw(FPropArt& Art);
	/** From the F1 menu: one of each stands ahead of the car. */
	void Bring(const ARoundGame& Game);
	int32 Num() const { return All.Num(); }

private:
	enum class EKind : uint8 { Crow, Hen, Pig, Num };
	enum class EMood : uint8 { Rests, Notices, Leaves };
	struct FAnimal
	{
		EKind Kind = EKind::Crow;
		EMood Mood = EMood::Rests;
		float Clock = 0.f, Yaw = 0.f, Size = 1.f, Turn = 0.f;
		FVector At = FVector::ZeroVector;
		FPropMemo Memo;
	};
	bool FindSpot(const ARoundGame& Game, const FCornField& Field, const FVector& Eye, const FVector2f& Look, FVector2f& Out);

	TArray<FAnimal> All;
	/** Their own dice, so they never change a round that is played again with the same seed. */
	FRandomStream Dice = FRandomStream(4711);
	float Wait = 0.f;
};
