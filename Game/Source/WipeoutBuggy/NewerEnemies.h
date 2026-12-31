#pragma once

#include "CoreMinimal.h"
#include "ChainRings.h"
#include "EnemyDress.h"

class ACrowd;
class ARoundGame;
class UInstancedStaticMeshComponent;
struct FDamageFrom;
struct FSurfer;

/**
 * The rubber surfer, the leader, the chain and the two steps of tough surfers. They live in the crowd like everyone else, and this knows what is special about them.
 * The crowd owns one of these and asks it in a few places. docs/newer-enemies.md lists them. Every number comes from data/enemies.csv and data/rules.csv.
 */
class FNewerEnemies
{
public:
	~FNewerEnemies();
	/** Keep is the crowd's list of meshes, so nobody throws the gear away. */
	void Setup(ACrowd& InCrowd, ARoundGame& InRound, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep);
	void Detach();
	/** Everyone is gone, and the numbers may have changed. */
	void Clear();

	// ---- asked by the crowd
	void Spawned(FSurfer& S);
	/** Once a step, before anyone moves. */
	void Advance(float Dt);
	/** Moves whoever is busy making a ring. False for everyone else. */
	bool Move(FSurfer& S, float Dt, float Pace, const FVector2f& Away) { return Chains.Move(S, Dt, Pace, Away); }
	/** What is left of some damage. Rubber lets little of a small hit through. */
	float Takes(FSurfer& S, float Damage, const FDamageFrom& From);
	/** Marks damage from burning. Rubber doesn't help against that. */
	static FName Burning();

	// ---- asked by the round
	/** Times the health in enemies.csv. Given is what the wave and the difficulty make of it. Some enemies don't grow with the waves. */
	float Health(FName Enemy, float Given) const;
	/** How many chests this one leaves behind. Roll is a chance from 0 to 1, Share what this wave's surfers are worth. */
	int32 Chests(FSurfer& S, float Roll, float Share) const;
	/** Holds hands around the car right now, so the car can't just push this one over. */
	bool InRing(const FSurfer& S) const { return Chains.InRing(S); }

	FChainRings Chains;
	FEnemyDress Dress;

	/** The crowd's one, for the F1 menu. */
	static FNewerEnemies* Get() { return Current; }
	// ---- from the F1 menu
	static inline bool bRubber = true;
	/** Below 0 the number from rules.csv counts. */
	static inline float ArmorShare = -1.f;
	/** This much of a hit gets through pots and pans when the tower or the weapon has no upgrades. */
	static float ArmorLeast();

private:
	friend class FRoundSave;
	float ThroughArmor(const FDamageFrom& From) const;
	/** Columns of enemies.csv that only matter here. */
	struct FExtra
	{
		float ShrugsOff = 0.f, LeastDamage = 1.f, WaterTaken = 1.f;
		bool bGrows = true;
	};
	void Load();
	TMap<FName, FExtra> Extras;
	/** Leaders who reached the tank. Their chest is gone. */
	TSet<int32> Robbed;
	double NextLook = 0;

	ACrowd* Crowd = nullptr;
	ARoundGame* Round = nullptr;
	static inline FNewerEnemies* Current = nullptr;
};
