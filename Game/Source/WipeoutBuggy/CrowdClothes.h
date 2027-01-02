#pragma once

#include "CoreMinimal.h"

class UInstancedStaticMeshComponent;
class UStaticMesh;

/**
 * The basic surfers, breakers, hunters, kites, carriers, small ones, the rubber surfer, the leader and the tough ones' gear dress for the map: desert clothes in Redwater,
 * dam clothes at the Dam, and so on: the coast's model names with Desert, Dam, Ship, Corn, Airport, Ski or Moon behind them. A map whose clothes aren't imported wears the coast's.
 * A boss who comes back halfway in new clothes works the same way: King0Moon is King0 on the moon. He has a switch of his own.
 *
 * Each of them sits on the same bones and takes the place of the coast's model in the same group, so no map draws more groups than before. Without the art everybody wears the coast's, and so does whoever has only half an outfit.
 */
class FCrowdClothes
{
public:
	/** Works live (F1 > Newer enemies). */
	static inline bool bOn = true;
	static void Set(bool bDress);
	/** The same for the bosses who come back in new clothes (F1 > Newer enemies). */
	static inline bool bBosses = true;
	static void SetBosses(bool bDress);

	/** Forgets the last map. Before anybody is loaded, with the names of all looks the crowd's list knows, and which of them are bosses. */
	static void Begin(FName Map, const TArray<FString>& Looks, const TArray<FString>& Bosses);
	/** Road Trip goes from land to land: everybody puts on what people wear there, and nobody is loaded again. None is the coast's. */
	static void Travel(FName Map);
	static bool Travels() { return bTravels; }
	/** How much of the ice blue slowed surfers keep on a trip. Late in one nearly everybody near the car is slowed by something, and together their colors looked washed out. Frozen ones stay as blue as ever. */
	static inline float ColdOnTrips = .2f;
	/** The same in Tower Defense, where a whole road is slowed at once and seen from above. The crew says when that is. */
	static inline float ColdOnBoard = .2f;
	static inline bool bOnBoard = false;
	static float ColdLook() { return bTravels ? ColdOnTrips : bOnBoard ? ColdOnBoard : 1.f; }
	/** The model somebody shows on this map, for the coast's name without the _0 to _3 for how far away it is. */
	static FString For(const FString& Name);
	/** These are clothes from here, and not a look with a place of its own in the crowd's list. */
	static bool IsClothes(const FString& Name) { return !OwnerOf(Name).IsEmpty(); }
	/** Clothes that nobody wears right now: the switch is off, they are for another map, or models are missing. */
	static bool IsLeftOut(const FString& Name);
	/** Whose group this is, so that the switch reaches it. Level is the distance it is for, 0 to 3. */
	static void Keep(UInstancedStaticMeshComponent* Group, const FString& Name, int32 Level);

private:
	/** The coast's name for clothes from here. Empty for everything else. */
	static FString OwnerOf(const FString& Name);
	/** Puts what counts now on everybody who is there. */
	static void Change();
	struct FWorn { TWeakObjectPtr<UInstancedStaticMeshComponent> Group; FString Name; int32 Level = 0; };
	static inline TArray<FWorn> Worn;
	static inline TSet<FString> Known, BossLooks;
	static inline FString Ending;
	static inline bool bTravels = false;
};
