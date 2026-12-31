#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "SceneShade.h"
#include "RaceSpectators.generated.h"

class ARaceDirector;
class ARaceTrack;

/** A little show beside one stretch of a longer race. All the models are drawn
 * through the prop pools. None is a racer, a collision body or an item. */
UCLASS()
class ARaceSpectators : public AActor
{
	GENERATED_BODY()

public:
	ARaceSpectators();
	static void Begin(ARaceDirector* Director);
	virtual void Tick(float Dt) override;

private:
	UPROPERTY() TObjectPtr<ARaceDirector> Race;
	TWeakObjectPtr<const ARaceTrack> Course;
	FPropArt Art;
	FSceneShade Spots;
	FPropMemo Memo[8];
	int32 Scene = INDEX_NONE, Run = INDEX_NONE;
	bool bDrew = false;
	float Started[2] = { -1.f, -1.f };
	TArray<FTransform> Feet;
	bool Prepare();
	bool Foot(float Station, float Side, bool bFaceRoad);
	void Penguins(float Here, float Clock);
	void Pigeons(float Here, float Clock);
	void Dolphins(float Here, float Clock);
	void Crabs(float Here, float Clock);
};
