#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InstanceDataTypes.h"
#include "TowerParts.generated.h"

class ATowerActor;
class UInstancedStaticMeshComponent;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * One moving part of a tower. It answers like a component of Unreal, but it isn't one: with 45 towers, 3,800 of those had to be told every frame
 * that they moved, and most of them weren't even visible. Now all parts of the same model are one group on the graphics card, whoever's they are,
 * and only the ones that show and really moved are sent.
 * See-through parts and the preview of a tower keep a component of their own, because a group can neither be sorted nor painted over.
 */
class FTowerPart
{
public:
	FTowerPart(ATowerActor& InTower, FTowerPart* InParent, UStaticMesh* InModel, const FTransform& At);
	~FTowerPart() { Drop(); }
	FTowerPart(const FTowerPart&) = delete;
	FTowerPart& operator=(const FTowerPart&) = delete;

	const FTransform& GetRelativeTransform() const { return Local; }
	FVector GetRelativeLocation() const { return Local.GetLocation(); }
	void SetRelativeLocation(const FVector& To) { if (Local.GetLocation() != To) { Local.SetLocation(To); bMoved = true; } }
	void SetRelativeRotation(const FQuat& To) { if (Local.GetRotation() != To) { Local.SetRotation(To); bMoved = true; } }
	void SetRelativeRotation(const FRotator& To) { SetRelativeRotation(To.Quaternion()); }
	void SetRelativeScale3D(const FVector& To) { if (Local.GetScale3D() != To) { Local.SetScale3D(To); bMoved = true; } }
	void SetRelativeTransform(const FTransform& To) { Local = To; bMoved = true; }

	/** Where it is right now, also for hidden ones and before it was drawn. */
	FTransform GetComponentTransform() const;
	/** The same for whatever it hangs on. */
	FTransform GetParentTransform() const;
	FVector GetComponentLocation() const { return GetComponentTransform().GetLocation(); }
	FBoxSphereBounds GetBounds() const;

	void SetVisibility(bool bShow) { bVisible = bShow; }
	void SetHiddenInGame(bool bHide) { bHidden = bHide; }
	bool GetVisibleFlag() const { return bVisible; }
	bool IsVisible() const { return bVisible && !bHidden; }
	UStaticMesh* GetStaticMesh() const { return Model; }
	/** For the preview: painted over with this, and without a shadow. */
	void SetOverlay(UMaterialInterface* Paint, bool bShadow);
	/** A component that goes along with it, for things that hang on it. */
	USceneComponent* Hook();

	/** Draws the parts of one tower. Parents have to come before their children. */
	static void Draw(TArrayView<const TSharedPtr<FTowerPart>> All, const FTransform& Root);
	/** Gives back its place in the group. */
	void Drop();

	/** Off gives every part a component of its own again, only to compare (F1, "Speed test"). */
	static inline bool bGroups = true;

private:
	void Place(const FTransform& Was);
	bool Alone() const;

	ATowerActor& Tower;
	FTowerPart* const Parent;
	UStaticMesh* const Model;
	FTransform Local, World;
	/** Drawn for the first time, so there's no place it came from. */
	bool bFresh = true;
	bool bMoved = true, bVisible = true, bHidden = false;
	/** Shows, or holds something that does. */
	bool bNeeded = false;
	/** World is from before it was hidden. */
	bool bStale = true;
	bool bGoes = false, bSettles = false, bShown = false;
	int32 Slot = INDEX_NONE;
	TWeakObjectPtr<UStaticMeshComponent> Own;
	TWeakObjectPtr<USceneComponent> Hanger;
	TWeakObjectPtr<UMaterialInterface> Overlay;
	bool bShadow = true, bSeeThrough = false;
};

/** Holds the groups that the towers' parts are drawn with, one for every model. */
UCLASS()
class ATowerParts : public AActor
{
	GENERATED_BODY()

public:
	ATowerParts();
	/** Makes it when it isn't there yet, or gives nothing then. */
	static ATowerParts* Get(UWorld* World, bool bMake = true);
	/** Loads it once and keeps it as long as the level runs. */
	UStaticMesh* Load(const FString& Path);

	int32 Take(UStaticMesh* Model, const FTransform& At);
	void Move(UStaticMesh* Model, int32 Slot, const FTransform& To, const FTransform& Was);
	/** Keeps the place, but nobody sees it. */
	void Hide(UStaticMesh* Model, int32 Slot, const FTransform& At);
	void Free(UStaticMesh* Model, int32 Slot, const FTransform& At);

private:
	struct FGroup { UInstancedStaticMeshComponent* Mesh = nullptr; TArray<FPrimitiveInstanceId> Ids; TArray<int32> Empty; };
	TMap<UStaticMesh*, FGroup> Groups;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Meshes;
	UPROPERTY() TMap<FString, TObjectPtr<UStaticMesh>> Models;
};
