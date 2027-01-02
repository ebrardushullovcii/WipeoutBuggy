#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TidePlays.h"
#include "GiftShow.generated.h"

class ABuggyPawn;
class AFxField;
struct FPassportGift;

/**
 * The passport's gifts in the world: whoever rides on the roof, the horn, and the show after a win. One for each world with a car in it, in Wipeout, Survival and Races.
 * The tower defense draws its roof figure itself, because its cars are three times as big, and asks for the show.
 * Nothing here touches the rules: nobody bumps into it and nobody is scared by the horn.
 */
UCLASS()
class AGiftShow : public AActor
{
	GENERATED_BODY()

public:
	AGiftShow();
	/** Makes one as soon as there is a car. From the achievements' desk, every frame. */
	static void Watch(UWorld* World);
	static AGiftShow* Get(const UWorld* World);
	static AGiftShow* Make(UWorld* World);
	/** The horn, and whoever is on the roof does something about it. False when it's still blowing. */
	static bool Honk(UWorld* World);
	/** The chosen show around the car, or around Where with everything Big times as large. */
	void Celebrate();
	void Celebrate(const FVector& Where, float Yaw, float Big);
	bool IsCelebrating() const { return Age >= 0.f; }
	/** How long the show has been on. Below zero when there is none. */
	float SecondsIn() const { return Age; }
	virtual void Tick(float Dt) override;

	/** From the F1 menu. */
	static inline float RoofSize = 1.f, RoofUp = 0.f, ShowSeconds = 9.f;
	/** Goes from 1 to 0 after a honk. Everybody who draws a figure on a roof plays its busy clip with that. */
	static float Busy();
	static inline int32 Honks = 0;

private:
	void DrawRoof(const ABuggyPawn& Car);
	void DrawShow(float Dt);
	/** Somebody has just won here. Once for every game. */
	bool HasWon();

	UPROPERTY() TObjectPtr<AFxField> Fx;
	FTidePlays Plays;
	FPropMemo Roof, Ring[12];
	FName Worn, Show;
	FVector Spot = FVector::ZeroVector;
	float Age = -1.f, Facing = 0.f, Large = 1.f, Next = 0.f, Clock = 0.f;
	/** How far below Spot the ground is. */
	float Low = -55.f;
	/** Seconds until there is nothing left to draw. */
	float Rest = 0.f;
	bool bWon = false, bSet = false, bLooked = false;
};
