// Things of a map that never stop a car, but fly away when it hits them: fences, flags, signs. Any map can use it, see SkiTrick.cpp.
#pragma once
#include "CoreMinimal.h"

class ABuggyPawn;
class FTunePage;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;
class UWorld;

/**
 * They stay in the map's own batches, so thousands of them cost nothing extra. Only what flies right now is a part of its own, at most twelve, without a shadow.
 * No physics engine: each one is thrown, bounces, falls flat, lies there, and stands up again when the car is far away.
 */
class FLooseThings
{
public:
	/** One kind. The name is that of its mesh, or how it begins. Post: only the post in the middle counts, not the cloth or the disc beside it. */
	struct FKind { const TCHAR* Name; bool bPost = false; };

	/** Finds them in the level. Once, when it opens. */
	void Begin(UWorld* World, TConstArrayView<FKind> Kinds);
	/** Once a frame. Hit gets where it was, how fast the car drives in cm/s, and the name of the mesh. */
	void Step(float Dt, const ABuggyPawn* Car, TFunctionRef<void(const FVector&, const FVector&, const FString&)> Hit);
	/** Everything stands where it belongs again. */
	void Reset();
	int32 Num() const { return Things.Num(); }
	int32 Away() const { return Out.Num(); }

	/** Three lines for a page of the F1 menu. */
	static void Lines(FTunePage& P);
	static inline double Far = 100, Back = 45;
	static inline bool bOn = true;

private:
	struct FThing
	{
		TWeakObjectPtr<UInstancedStaticMeshComponent> Batch;
		int32 Index = 0;
		FTransform Home;
		/** Its box, in its own axes and in cm. */
		FBox Box;
		bool bPost = false;
	};
	struct FFlight
	{
		int32 Thing = INDEX_NONE, Part = INDEX_NONE;
		FVector At, Vel, Spin;
		FQuat Turn;
		float Age = 0.f, Lies = 0.f;
	};
	void Throw(int32 Thing, const FVector& From, const FVector& Fast);
	void Fly(FFlight& F, float Dt);
	void Show(int32 Thing, bool bThere);
	void PutAway(FFlight& F);

	TWeakObjectPtr<UWorld> World;
	TArray<FThing> Things;
	/** Which ones stand near, by squares of 8 m. */
	TMultiMap<FIntPoint, int32> Near;
	TArray<FFlight> Out;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Parts;
	FRandomStream Dice{ 7 };
};
