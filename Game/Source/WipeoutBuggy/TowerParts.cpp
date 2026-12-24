#include "TowerParts.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "InstancePool.h"
#include "Materials/MaterialInterface.h"
#include "MaterialShared.h"
#include "TowerActor.h"
#include "UObject/SoftObjectPath.h"

namespace
{
	/** Too small to see. Groups never take one out, because that sorts the others anew. */
	FTransform Tiny(const FTransform& At) { return FTransform(FQuat::Identity, At.GetLocation(), FVector(0.0001)); }

	bool SeeThrough(const UStaticMesh& Model)
	{
		for (const FStaticMaterial& M : Model.GetStaticMaterials()) if (M.MaterialInterface && IsTranslucentBlendMode(*M.MaterialInterface)) return true;
		return false;
	}
}

// ---------------------------------------------------------------- one part

FTowerPart::FTowerPart(ATowerActor& InTower, FTowerPart* InParent, UStaticMesh* InModel, const FTransform& At)
	: Tower(InTower), Parent(InParent), Model(InModel), Local(At), bSeeThrough(InModel && SeeThrough(*InModel)) {}

FTransform FTowerPart::GetParentTransform() const { return Parent ? Parent->GetComponentTransform() : Tower.GetActorTransform(); }
FTransform FTowerPart::GetComponentTransform() const { return Local * GetParentTransform(); }

FBoxSphereBounds FTowerPart::GetBounds() const
{
	const FTransform At = GetComponentTransform();
	return Model ? Model->GetBounds().TransformBy(At) : FBoxSphereBounds(At.GetLocation(), FVector::ZeroVector, 0.f);
}

/** A preview or something see-through. */
bool FTowerPart::Alone() const { return !bGroups || Tower.Index == INDEX_NONE || bSeeThrough; }

void FTowerPart::SetOverlay(UMaterialInterface* Paint, bool bNewShadow)
{
	Overlay = Paint; bShadow = bNewShadow;
	if (UStaticMeshComponent* C = Own.Get()) { C->SetOverlayMaterial(Paint); C->SetCastShadow(bShadow); }
}

USceneComponent* FTowerPart::Hook()
{
	if (USceneComponent* C = Hanger.Get()) return C;
	USceneComponent* C = NewObject<USceneComponent>(&Tower);
	C->SetMobility(EComponentMobility::Movable);
	C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
	C->SetupAttachment(Tower.GetRootComponent());
	C->SetWorldTransform(GetComponentTransform());
	C->RegisterComponent();
	Tower.Keep(C);
	Hanger = C;
	return C;
}

void FTowerPart::Drop()
{
	if (Slot != INDEX_NONE) if (ATowerParts* All = ATowerParts::Get(Tower.GetWorld(), false)) All->Free(Model, Slot, World);
	Slot = INDEX_NONE;
	if (UStaticMeshComponent* C = Own.Get()) { Tower.Forget(C); C->DestroyComponent(); }
	Own = nullptr;
	bShown = false; bFresh = true;
}

/** Shows it where World says. Was is where it was drawn last. */
void FTowerPart::Place(const FTransform& Was)
{
	if (!Alone())
	{
		ATowerParts* All = ATowerParts::Get(Tower.GetWorld());
		if (!All) return;
		if (Slot == INDEX_NONE) Slot = All->Take(Model, World);
		All->Move(Model, Slot, World, Was);
		return;
	}
	UStaticMeshComponent* C = Own.Get();
	if (!C)
	{
		C = NewObject<UStaticMeshComponent>(&Tower);
		C->SetStaticMesh(Model);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetMobility(EComponentMobility::Movable);
		C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
		C->SetupAttachment(Tower.GetRootComponent());
		C->SetOverlayMaterial(Overlay.Get());
		C->SetCastShadow(bShadow);
		C->SetWorldTransform(World);
		C->RegisterComponent();
		Tower.Keep(C);
		Own = C;
		return;
	}
	C->SetWorldTransform(World);
	if (!C->GetVisibleFlag()) C->SetVisibility(true);
}

void FTowerPart::Draw(TArrayView<const TSharedPtr<FTowerPart>> All, const FTransform& Root)
{
	for (const TSharedPtr<FTowerPart>& P : All) P->bNeeded = P->IsVisible() || P->Hanger.IsValid();
	for (int32 i = All.Num() - 1; i >= 0; --i) if (All[i]->bNeeded && All[i]->Parent) All[i]->Parent->bNeeded = true;
	for (const TSharedPtr<FTowerPart>& Each : All)
	{
		FTowerPart& P = *Each;
		const bool bShow = P.Model && P.IsVisible();
		if (!bShow && P.bShown)
		{
			P.bShown = false; P.bFresh = true;
			if (P.Slot != INDEX_NONE) { if (ATowerParts* Groups = ATowerParts::Get(P.Tower.GetWorld(), false)) Groups->Hide(P.Model, P.Slot, P.World); }
			else if (UStaticMeshComponent* C = P.Own.Get()) C->SetVisibility(false);
		}
		// Nobody sees it and nothing hangs on it, so it only has to know where it is once it's needed again.
		if (!P.bNeeded) { P.bStale = true; P.bGoes = false; continue; }

		const FTransform Was = P.World;
		const FTransform Now = P.Local * (P.Parent ? P.Parent->World : Root);
		// Whoever stands still costs nothing more than this.
		P.bGoes = P.bStale || !Now.Equals(Was, 1e-6);
		if (P.bGoes) P.World = Now;
		P.bStale = false;
		if (P.bGoes) if (USceneComponent* C = P.Hanger.Get()) C->SetWorldTransform(P.World);
		if (!bShow) continue;
		if (P.bShown && (P.Slot != INDEX_NONE) == P.Alone()) P.Drop(); // the switch in the F1 menu
		if (!P.bShown || P.bGoes) { P.Place(P.bFresh ? P.World : Was); P.bSettles = !P.bFresh; }
		// One more time where it stopped, or the picture smears as if it still moved.
		else if (P.bSettles) { P.bSettles = false; if (P.Slot != INDEX_NONE) P.Place(P.World); }
		P.bShown = true; P.bFresh = false;
	}
}

// ---------------------------------------------------------------- the groups

ATowerParts::ATowerParts() { RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }

ATowerParts* ATowerParts::Get(UWorld* World, bool bMake)
{
	static TWeakObjectPtr<ATowerParts> Last;
	if (ATowerParts* Is = Last.Get(); Is && Is->GetWorld() == World) return Is;
	if (!bMake || !World || World->bIsTearingDown) return nullptr;
	Last = World->SpawnActor<ATowerParts>();
	return Last.Get();
}

UStaticMesh* ATowerParts::Load(const FString& Path)
{
	if (const TObjectPtr<UStaticMesh>* Is = Models.Find(Path)) return *Is;
	return Models.Add(Path, Cast<UStaticMesh>(FSoftObjectPath(Path).TryLoad()));
}

int32 ATowerParts::Take(UStaticMesh* Model, const FTransform& At)
{
	FGroup& G = Groups.FindOrAdd(Model);
	if (!G.Mesh) { G.Mesh = FInstancePool::Make(this, Model, 0, true); Meshes.Add(G.Mesh); }
	if (G.Empty.IsEmpty())
	{
		// The list on the graphics card is made anew every time it grows, so it grows by a few at once.
		TArray<FTransform> More;
		More.Init(Tiny(At), FMath::Max(8, G.Mesh->GetInstanceCount() / 2));
		const int32 First = G.Mesh->GetInstanceCount();
		G.Ids.Append(G.Mesh->AddInstancesById(More, false, false));
		for (int32 i = More.Num() - 1; i >= 0; --i) G.Empty.Add(First + i);
	}
	return G.Empty.Pop(EAllowShrinking::No);
}

void ATowerParts::Move(UStaticMesh* Model, int32 Slot, const FTransform& To, const FTransform& Was)
{
	const FGroup* G = Groups.Find(Model);
	if (!G || !G->Mesh || !G->Ids.IsValidIndex(Slot)) return;
	G->Mesh->UpdateInstanceTransformById(G->Ids[Slot], To, false, true);
	G->Mesh->SetPreviousTransformById(G->Ids[Slot], Was, false);
}

void ATowerParts::Hide(UStaticMesh* Model, int32 Slot, const FTransform& At) { const FTransform Gone = Tiny(At); Move(Model, Slot, Gone, Gone); }

void ATowerParts::Free(UStaticMesh* Model, int32 Slot, const FTransform& At)
{
	Hide(Model, Slot, At);
	if (FGroup* G = Groups.Find(Model)) G->Empty.Add(Slot);
}
