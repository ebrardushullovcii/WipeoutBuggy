#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "SceneryCasters.generated.h"

class AActor;
class UInstancedStaticMeshComponent;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * Hidden copies of the scenery that only cast its shadows, as ordinary models instead of Nanite. While they're there, the scenery itself casts none.
 * Unreal 5.9 never draws Nanite into shadows that are kept for several pictures (r.Shadow.CSMShadowDepthReuse), so without them the scenery has no shadows there.
 * All things with the same model are one group, and the ground becomes a light grid. Only worth it with kept shadows. Off unless somebody turns it on.
 *
 * The game's own things that are Nanite get copies too, whenever shadows are kept: the water tank since its lighter paint made it Nanite. It had a shadow
 * there before, so this needs no line to be turned on. The cars are ordinary models at every distance and cast for themselves.
 */
UCLASS()
class USceneryCasters : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** F1 > Light & shadows, or -SpeedOn=SceneryCasters=1. */
	static inline bool bOn = false;
	/** F1 > Light & shadows. Only does something while shadows are kept. */
	static inline bool bOwnThings = true;

	/** True if this one's shadow comes from a hidden copy. */
	bool Replaces(const UStaticMeshComponent& Part) const;

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float Dt) override;
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(USceneryCasters, STATGROUP_Tickables); }

private:
	struct FGroup
	{
		UStaticMesh* Of = nullptr;
		UInstancedStaticMeshComponent* Caster = nullptr;
		TArray<TWeakObjectPtr<UStaticMeshComponent>> Parts;
		TArray<bool> Shown;
		TArray<FTransform> At;
		/** The game's own thing, not scenery. */
		bool bOwn = false;
		bool bMoves = false, bGround = false, bMany = false, bNew = true;
	};

	/** Finds scenery, and the game's own things, that have no copy yet. */
	void Look();
	bool Wants(const UStaticMeshComponent& Part) const;
	/** With a grid if it is ground. */
	void Add(UStaticMeshComponent& Part, UStaticMesh* Grid, bool bOwn = false);
	/** Takes the copies of the scenery away, or those of the game's own things. */
	void Drop(bool bOwnOnes);
	/** False once one of the game's own things wears another model, moves where it stood still, or casts no shadow any more. */
	static bool StillFits(const FGroup& Group);
	UInstancedStaticMeshComponent* MakeCaster(const UStaticMeshComponent& Like, UStaticMesh* Mesh, bool bMoves);
	/** Follows what the group's things do: hidden, gone or moved. */
	void Follow(FGroup& Group);
	/** Takes the copies away, and everything casts its own shadow again. */
	void Clear();

	UPROPERTY() TObjectPtr<AActor> Holder;
	/** The light grids, so that turning this on again doesn't measure the ground again. */
	UPROPERTY() TMap<FName, TObjectPtr<UStaticMesh>> Grounds;
	TArray<FGroup> Groups;
	TArray<FTransform> NowScratch;
	TSet<TWeakObjectPtr<const UStaticMeshComponent>> Replaced;
	float NextLook = 0.f;
	bool bScenery = false, bOwn = false;
};
