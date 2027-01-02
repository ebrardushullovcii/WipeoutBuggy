#pragma once

#include "CollisionQueryParams.h"
#include "Components/PrimitiveComponent.h"
#include "Subsystems/WorldSubsystem.h"
#include "InTheWay.generated.h"

class ARoundGame;
class ATowerActor;
class UInstancedStaticMeshComponent;

/**
 * Big things the camera ended up inside of get out of its way.
 *
 * Towers: the camera never bumps into them, on purpose, because walls around every tower would push it about all round long. So it could sit in the middle of a Giant Fan's pinwheels.
 * Now a tower between the camera and the car, or one that fills the picture from close by, turns see-through with the pattern of dots that trees and houses have, all of it, and comes back when the
 * camera is past. It keeps its size and never disappears: while the player builds it is solid, and while they aim half of it stays. TowerFade.h has the paints. Without them, or with that switched
 * off, it gets small and stays solid, like weapons in the way.
 *
 * Big map pieces without a wall, like a parked plane's tail or a line of pennants: they turn see-through the way houses do. They don't push the camera, because a jump through them only takes a moment.
 *
 * Towers are looked at a few times a second, not in every picture. The map pieces are found by the looks the camera takes for the houses anyway.
 */
UCLASS()
class UInTheWay : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual void Tick(float Dt) override;
	/** The world stands still while the player builds, and that is when towers have to be solid. */
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UInTheWay, STATGROUP_Tickables); }

	/** A map piece the camera looks through and that never pushes it. */
	static bool IsLight(const UPrimitiveComponent* C) { return C && C->ComponentHasTag(Light); }
	/** For a look that should pass these pieces as if they weren't there. */
	static void LookPast(const UWorld* World, FCollisionQueryParams& Q);
	/** Signs of the map between the lens and the car, found by their size and place. On an iPhone one covered the whole car, although the looks for walls should have found it. Arches stay out: one drives through those. */
	static void Signs(const UWorld* World, const FVector& Eye, const FVector& Car, float Side, TSet<class UStaticMeshComponent*>& Out);
	/** After the F1 switch for the map pieces changed. */
	static void Apply();
	/** Counts how many of this map's big wall-less pieces have a live camera-findable physics body. False while bPieces is off or the subsystem isn't ready. */
	static bool CountFindable(const UWorld* World, int32& OutTotal, int32& OutFindable);

	// ---- for the F1 menu
	static inline bool bTowers = true;
	/** See-through instead of small. */
	static inline bool bFade = true;
	/** How much of a tower in the way is still seen, and at least how much while the player aims. */
	static inline float TowerSeen = 0.2f, SeenAiming = 0.5f;
	/** How much of its size a tower in front of the camera keeps. */
	static inline float TowerSize = 0.35f;
	static inline bool bPieces = true;
	/** Shown there: towers that are small right now, and the pieces of this map the camera looks through. */
	static inline int32 SmallNow = 0, FadedNow = 0, PiecesHere = 0;
	/** What looking for towers in the way costs, in thousandths of a millisecond per picture, over the last pictures. */
	static inline float Cost = 0.f;

private:
	static inline const FName Fades = "Fades", Light = "Light";
	struct FSmall
	{
		TWeakObjectPtr<ATowerActor> Tower;
		float Hold = 0.f, Seen = 1.f;
	};
	TArray<FSmall> Small;
	TArray<TWeakObjectPtr<UInstancedStaticMeshComponent>> Pieces;
	TWeakObjectPtr<ARoundGame> Round;
	float Wait = 0.f, Search = 0.f;
	/** Towers near the camera get their see-through twins ready, a few parts at a time, before they are in the way. How far each one is. */
	TMap<TWeakObjectPtr<ATowerActor>, int32> Warm;

	void Follow(float Dt);
	void Look(float Dt);

	void Mark();
};
