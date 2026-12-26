#pragma once

#include "CoreMinimal.h"

class UInstancedStaticMeshComponent;
class UStaticMesh;

/**
 * The basic surfers, breakers, hunters, kites, carriers, small ones, the rubber surfer, the leader and the tough ones' gear dress for the map: desert clothes in Redwater,
 * dam clothes at the Dam, and the coast's everywhere else. The clothes from Tools/build_clothes.py are the coast's model names with Desert or Dam behind them.
 *
 * Each of them sits on the same bones and takes the place of the coast's model in the same group, so no map draws more groups than before. Without the art everybody wears the coast's, and so does whoever has only half an outfit.
 */
class FCrowdClothes
{
public:
	/** Works live (F1 > Newer enemies). */
	static inline bool bOn = true;
	static void Set(bool bDress);

	/** Forgets the last map. Before anybody is loaded, with the names of all looks the crowd's list knows. */
	static void Begin(FName Map, const TArray<FString>& Looks);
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
	struct FWorn { TWeakObjectPtr<UInstancedStaticMeshComponent> Group; FString Name; int32 Level = 0; };
	static inline TArray<FWorn> Worn;
	static inline TSet<FString> Known;
	static inline FString Ending;
};
