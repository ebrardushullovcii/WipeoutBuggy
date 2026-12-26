#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "RaceCartWheel.generated.h"

class ARaceDirector;

/**
 * The shopping cart's lost wheel that lies in a race. data/find_spots.csv says where: the row's Map is the course's name in race_tracks.csv. Finds.cpp has the wheels that lie in rounds,
 * and keeps count of all four. Also the cart's receipt, which flutters behind its handle in races as it does in rounds.
 */
UCLASS()
class ARaceCartWheel : public AActor
{
	GENERATED_BODY()

public:
	ARaceCartWheel();
	static void Begin(ARaceDirector* Race);
	/** The one in this race, or null where no wheel lies. */
	static ARaceCartWheel* Get(const UWorld* World);
	virtual void Tick(float Dt) override;

	/** For the F1 menu: everybody is on the move, and you come out of the shortcut's bend with the wheel right ahead. */
	void GoThere();
	bool IsFound() const;
	/** For the F1 menu, until the game closes. Without found it lies there again, and the cart is locked again too. */
	void SetFound(bool bFound);

private:
	void Place(const FVector2f& Map, float Turn);
	void PickUp();
	void Draw(float Dt);

	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	FPropArt Art;
	FPropMemo Wheel, Receipt;
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f, Going = 100.f, Clock = 0.f, Flutter = 0.f, CutS = 0.f, Rolled = 0.f;
	int32 Number = 0, Cut = -1;
	bool bGoThere = false;
};
